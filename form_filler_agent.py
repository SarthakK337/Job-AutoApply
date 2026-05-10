import os
import time
import json
import fitz  # PyMuPDF
import io
import re
from PIL import Image
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
import google.generativeai as genai

load_dotenv()

# --- Configuration ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# The URL of the job application or form
TARGET_URL = "https://jobs.lever.co/dozee/2a9098f6-4001-4e82-ba11-20c77ab838ec/apply?source=LinkedIn" 

# --- Path to your resume PDF (using a raw string 'r' for Windows paths) ---
RESUME_PATH = os.getenv("RESUME_PATH", r"D:\Sarthak\Sarthak_Khokhar_Resume.pdf")

# --- Directory to save screenshots of each step ---
SCREENSHOT_DIR = "automation_steps"
if not os.path.exists(SCREENSHOT_DIR):
    os.makedirs(SCREENSHOT_DIR)
    print(f"Created directory: {SCREENSHOT_DIR}")

# --- Initialize Gemini AI ---
try:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.5-flash')
    print("Gemini AI model initialized successfully.")
except Exception as e:
    print(f"Error initializing Gemini AI: {e}")
    exit()

def extract_text_from_pdf(pdf_path):
    """Extracts all text from a given PDF file."""
    if not os.path.exists(pdf_path):
        print(f"Error: Resume file not found at {pdf_path}")
        return None
    try:
        with fitz.open(pdf_path) as doc:
            text = "".join(page.get_text() for page in doc)
        print("Successfully extracted text from resume.")
        return text
    except Exception as e:
        print(f"Could not read PDF file: {e}")
        return None

# --- UPDATED: Takes a screenshot of the current visible viewport ---
def take_viewport_screenshot(driver, file_path):
    """Takes a screenshot of the visible part of the browser and saves it."""
    print("Taking viewport screenshot...")
    png_data = driver.get_screenshot_as_png()
    image = Image.open(io.BytesIO(png_data))
    image.save(file_path)
    print(f"Viewport screenshot saved to {file_path}")
    return file_path

# --- UPDATED: Gemini prompt now includes a 'SCROLL' action ---
def get_next_action_from_gemini(image_path, resume_context):
    """Asks Gemini for the next action based on the current viewport."""
    print("Asking Gemini for the next action...")
    try:
        image = Image.open(image_path)
        
        prompt = f"""
        You are an autonomous AI agent filling out a job application.
        Analyze the visible area of the screen (the viewport screenshot) and the resume to determine the single next logical action.
        Your response MUST be a single JSON object.

        Your action options are:
        - "TYPE": To enter text into a field.
        - "CLICK": To click a button, checkbox, or dropdown.
        - "UPLOAD": To handle a resume upload field.
        - "SCROLL": If there are no more actions to take in the CURRENT view, and the page looks like it continues below.
        - "FINISH": If the form is complete (e.g., you see a "thank you" or "application submitted" message).

        The JSON must have these keys:
        - "action": One of the options above.
        - "x", "y": Coordinates for the action (not needed for "SCROLL" or "FINISH").
        - "text": The text to type (for "TYPE" action), generated from the resume.
        
        Resume context:
        ---RESUME---
        {resume_context}
        ---END RESUME---
        
        Analyze the viewport and provide the next action as a JSON object.
        """
        
        response = model.generate_content([prompt, image])
        response_text = response.text.strip()
        
        print(f"Gemini Raw Response: {response_text}")

        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            return json.loads(json_str)
        else:
            print("Error: Could not find a valid JSON object in Gemini's response.")
            return None

    except Exception as e:
        print(f"An error occurred during Gemini analysis: {e}")
        return None

def click_at_coordinates(driver, x, y):
    """Simulates a mouse click at absolute coordinates in the viewport."""
    try:
        ActionChains(driver)\
            .move_to_element_with_offset(driver.find_element(By.TAG_NAME, 'body'), 0, 0)\
            .move_by_offset(x, y)\
            .click()\
            .perform()
        print(f"Clicked at coordinates: ({x}, {y})")
    except Exception as e:
        print(f"Error clicking at coordinates: {e}")

# --- UPDATED: The main agent loop now implements the human-like scroll logic ---
def main():
    """Main function to run the autonomous form-filling agent."""
    if "YOUR_GEMINI_API_KEY" in GEMINI_API_KEY:
        print("Please replace 'YOUR_GEMINI_API_KEY' with your actual Gemini API key.")
        return

    resume_text = extract_text_from_pdf(RESUME_PATH)
    if not resume_text:
        return

    print("Initializing Selenium WebDriver...")
    try:
        driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()))
        driver.get(TARGET_URL)
        driver.maximize_window()
        print(f"Browser opened and navigated to: {TARGET_URL}")
        time.sleep(3)
    except Exception as e:
        print(f"Error initializing WebDriver: {e}")
        return

    try:
        step_counter = 1
        max_steps = 30  # Increased safety limit for more complex forms

        while step_counter <= max_steps:
            print(f"\n--- Step {step_counter} ---")
            
            screenshot_path = os.path.join(SCREENSHOT_DIR, f"step_{step_counter}_viewport.png")
            take_viewport_screenshot(driver, screenshot_path)
            
            action_data = get_next_action_from_gemini(screenshot_path, resume_text)
            
            if not action_data or 'action' not in action_data:
                print("Could not determine next action. Stopping.")
                break

            action = action_data.get('action', '').upper()
            
            if action == "FINISH":
                print("Gemini reports the form is complete. Automation finished successfully!")
                break
            
            elif action == "SCROLL":
                print("Action: SCROLL. Moving down the page.")
                last_scroll_height = driver.execute_script("return window.pageYOffset;")
                driver.execute_script("window.scrollBy(0, window.innerHeight * 0.8);") # Scroll 80% of viewport
                time.sleep(1)
                new_scroll_height = driver.execute_script("return window.pageYOffset;")
                if new_scroll_height == last_scroll_height:
                    print("Reached the bottom of the page. Re-analyzing for a submit button.")
                    # If we can't scroll further, the next loop iteration will force Gemini
                    # to find a final action (like "submit") on the current screen.

            elif action in ["CLICK", "TYPE", "UPLOAD"]:
                x, y = action_data.get('x'), action_data.get('y')
                if x is None or y is None:
                    print(f"Action '{action}' received without coordinates. Stopping.")
                    break
                
                if action == "CLICK":
                    click_at_coordinates(driver, x, y)
                
                elif action == "TYPE":
                    text_to_type = action_data.get('text', '')
                    print(f"Action: TYPE -> '{text_to_type[:70]}...'")
                    click_at_coordinates(driver, x, y)
                    time.sleep(0.5)
                    ActionChains(driver).send_keys(text_to_type).perform()
                
                elif action == "UPLOAD":
                    print(f"Action: UPLOAD -> Attempting to upload resume...")
                    try:
                        file_input = driver.find_element(By.CSS_SELECTOR, 'input[type="file"]')
                        file_input.send_keys(RESUME_PATH)
                        print(f"Successfully uploaded resume using direct input.")
                    except Exception:
                        print("Could not find direct file input. Clicking coordinates as fallback.")
                        click_at_coordinates(driver, x, y)
            
            else:
                print(f"Unknown action: '{action}'. Stopping.")
                break
            
            step_counter += 1
            time.sleep(3) # Wait for page to update after action

        if step_counter > max_steps:
            print("Reached maximum steps. Halting to prevent infinite loop.")

    except Exception as e:
        print(f"\nAn unhandled error occurred during the automation loop: {e}")
    finally:
        input("\nAutomation process has ended. Press Enter to close the browser...")
        if 'driver' in locals():
            driver.quit()
            print("Browser closed.")

if __name__ == "__main__":
    main()
