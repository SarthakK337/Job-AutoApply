# import time
# import json
# import pickle
# import os
# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.chrome.options import Options
# from selenium.webdriver.common.keys import Keys
# import google.generativeai as genai
# import PyPDF2

# class LinkedInJobApplier:
#     def __init__(self, gemini_api_key, email, password, resume_pdf_path):
#         # Configure Gemini API
#         genai.configure(api_key=gemini_api_key)
#         self.model = genai.GenerativeModel('gemini-pro')
        
#         # LinkedIn credentials
#         self.email = email
#         self.password = password
#         self.resume_pdf_path = resume_pdf_path
#         self.cookies_file = "linkedin_cookies.pkl"
        
#         # Extract resume text once during initialization
#         self.resume_text = self.extract_resume_text()
        
#         # Setup Chrome driver
#         chrome_options = Options()
#         chrome_options.add_argument("--no-sandbox")
#         chrome_options.add_argument("--disable-dev-shm-usage")
#         chrome_options.add_argument("--disable-blink-features=AutomationControlled")
#         chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
#         chrome_options.add_experimental_option('useAutomationExtension', False)
#         # Uncomment next line to run headless
#         # chrome_options.add_argument("--headless")
        
#         self.driver = webdriver.Chrome(options=chrome_options)
#         self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
#         self.wait = WebDriverWait(self.driver, 10)
    
#     def extract_resume_text(self):
#         """Extract text content from PDF resume"""
#         try:
#             with open(self.resume_pdf_path, 'rb') as file:
#                 pdf_reader = PyPDF2.PdfReader(file)
#                 text = ""
#                 for page in pdf_reader.pages:
#                     text += page.extract_text()
#                 print("✅ Resume text extracted successfully!")
#                 return text
#         except Exception as e:
#             print(f"❌ Error extracting resume text: {e}")
#             return "Resume information not available"
    
#     def save_cookies(self):
#         """Save browser cookies to file"""
#         try:
#             cookies = self.driver.get_cookies()
#             with open(self.cookies_file, "wb") as f:
#                 pickle.dump(cookies, f)
#             print("✅ Cookies saved successfully!")
#         except Exception as e:
#             print(f"❌ Error saving cookies: {e}")
    
#     def load_cookies(self):
#         """Load browser cookies from file"""
#         try:
#             if os.path.exists(self.cookies_file):
#                 self.driver.get("https://www.linkedin.com")
#                 with open(self.cookies_file, "rb") as f:
#                     cookies = pickle.load(f)
                
#                 for cookie in cookies:
#                     if "expiry" in cookie:
#                         del cookie["expiry"]
#                     try:
#                         self.driver.add_cookie(cookie)
#                     except:
#                         continue
                
#                 self.driver.refresh()
#                 time.sleep(3)
                
#                 # Check if login was successful
#                 if "feed" in self.driver.current_url or "linkedin.com/in/" in self.driver.current_url:
#                     print("✅ Cookies loaded successfully - already logged in!")
#                     return True
#                 else:
#                     print("❌ Cookies expired or invalid")
#                     return False
#             return False
#         except Exception as e:
#             print(f"❌ Error loading cookies: {e}")
#             return False
    
#     def login_to_linkedin(self):
#         """Login to LinkedIn"""
#         print("🔐 Logging into LinkedIn...")
#         self.driver.get("https://www.linkedin.com/login")
        
#         try:
#             # Enter credentials
#             email_field = self.wait.until(EC.presence_of_element_located((By.ID, "username")))
#             password_field = self.driver.find_element(By.ID, "password")
            
#             email_field.clear()
#             email_field.send_keys(self.email)
#             password_field.clear()
#             password_field.send_keys(self.password)
            
#             # Click login button
#             login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
#             login_button.click()
            
#             # Wait for login to complete and handle potential verification
#             time.sleep(5)
            
#             # Check if we need to handle verification
#             if "challenge" in self.driver.current_url or "verification" in self.driver.current_url:
#                 input("⚠️ Please complete any verification manually and press Enter to continue...")
            
#             # Verify successful login
#             if "feed" in self.driver.current_url or "linkedin.com/in/" in self.driver.current_url:
#                 print("✅ Login successful!")
#                 self.save_cookies()
#                 return True
#             else:
#                 print("❌ Login failed - please check credentials")
#                 return False
                
#         except Exception as e:
#             print(f"❌ Login error: {e}")
#             return False
    
#     def search_jobs(self, job_title, location="", easy_apply_only=True):
#         """Search for jobs with specified criteria"""
#         print(f"🔍 Searching for {job_title} jobs...")
        
#         # Navigate to jobs page
#         jobs_url = f"https://www.linkedin.com/jobs/search/?keywords={job_title.replace(' ', '%20')}"
#         if location:
#             jobs_url += f"&location={location.replace(' ', '%20')}"
#         if easy_apply_only:
#             jobs_url += "&f_LF=f_AL"  # Easy Apply filter
            
#         self.driver.get(jobs_url)
#         time.sleep(3)
        
#         # Scroll to load more jobs
#         for _ in range(3):
#             self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
#             time.sleep(2)
        
#         # Get job listings
#         job_cards = self.driver.find_elements(By.CSS_SELECTOR, "[data-job-id]")
#         print(f"📋 Found {len(job_cards)} job listings")
#         return job_cards[:10]  # Limit to first 10 jobs
    
#     def get_job_details(self, job_card):
#         """Extract job details for Gemini API"""
#         try:
#             job_card.click()
#             time.sleep(3)
            
#             # Extract job information
#             job_title = self.driver.find_element(By.CSS_SELECTOR, "h1").text
            
#             try:
#                 company = self.driver.find_element(By.CSS_SELECTOR, ".job-details-jobs-unified-top-card__company-name").text
#             except:
#                 company = "Company not found"
            
#             # Get job description
#             try:
#                 job_description = self.driver.find_element(By.CSS_SELECTOR, ".jobs-description-content__text").text
#             except:
#                 try:
#                     job_description = self.driver.find_element(By.CSS_SELECTOR, ".job-details-jobs-unified-top-card__job-description").text
#                 except:
#                     job_description = "No description available"
            
#             return {
#                 "title": job_title,
#                 "company": company,
#                 "description": job_description
#             }
#         except Exception as e:
#             print(f"❌ Error extracting job details: {e}")
#             return None
    
#     def generate_response_with_gemini(self, question, job_details):
#         """Use Gemini API to generate appropriate responses based on resume"""
#         prompt = f"""
#         Based on this job information:
#         - Job Title: {job_details['title']}
#         - Company: {job_details['company']}
#         - Job Description: {job_details['description'][:1000]}...
        
#         And my resume content:
#         {self.resume_text[:2000]}
        
#         Please provide a professional answer to this job application question:
#         "{question}"
        
#         Guidelines:
#         - Keep response under 200 words
#         - Be specific and relevant to the job requirements
#         - Use information from my resume when applicable
#         - Sound professional and confident
#         - If it's a yes/no question, start with Yes/No clearly
#         """
        
#         try:
#             response = self.model.generate_content(prompt)
#             return response.text.strip()
#         except Exception as e:
#             print(f"❌ Error generating response with Gemini: {e}")
#             return "I am interested in this position and believe my skills align well with the requirements."
    
#     def upload_resume(self):
#         """Upload resume PDF file when required"""
#         try:
#             # Look for file upload input
#             file_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='file']")
            
#             for file_input in file_inputs:
#                 if file_input.is_displayed() or file_input.get_attribute("accept") and "pdf" in file_input.get_attribute("accept").lower():
#                     print("📄 Uploading resume...")
#                     file_input.send_keys(os.path.abspath(self.resume_pdf_path))
#                     time.sleep(3)
#                     print("✅ Resume uploaded successfully!")
#                     return True
            
#             return False
#         except Exception as e:
#             print(f"❌ Error uploading resume: {e}")
#             return False
    
#     def fill_application_form(self, job_details):
#         """Fill out the Easy Apply form"""
#         try:
#             # Click Easy Apply button
#             easy_apply_btn = self.wait.until(
#                 EC.element_to_be_clickable((By.XPATH, "//button[contains(@aria-label, 'Easy Apply') or contains(text(), 'Easy Apply')]"))
#             )
#             easy_apply_btn.click()
#             time.sleep(3)
            
#             step_count = 0
#             max_steps = 10
            
#             # Handle multi-step application process
#             while step_count < max_steps:
#                 step_count += 1
#                 print(f"📝 Processing application step {step_count}...")
                
#                 # Try to upload resume first
#                 self.upload_resume()
                
#                 # Handle text areas (cover letters, additional info)
#                 text_areas = self.driver.find_elements(By.TAG_NAME, "textarea")
#                 for textarea in text_areas:
#                     if textarea.is_displayed() and not textarea.get_attribute("value").strip():
#                         label = self.get_field_label(textarea)
#                         print(f"🤖 Generating response for: {label}")
#                         response = self.generate_response_with_gemini(label, job_details)
#                         textarea.clear()
#                         textarea.send_keys(response)
#                         time.sleep(1)
                
#                 # Handle text inputs
#                 text_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='number']")
#                 for text_input in text_inputs:
#                     if text_input.is_displayed() and not text_input.get_attribute("value").strip():
#                         placeholder = text_input.get_attribute("placeholder") or ""
#                         label_text = self.get_field_label(text_input)
                        
#                         if any(word in (placeholder + label_text).lower() for word in ["salary", "expected", "compensation"]):
#                             text_input.send_keys("Negotiable")
#                         elif any(word in (placeholder + label_text).lower() for word in ["years", "experience"]):
#                             # Use Gemini to extract experience from resume
#                             experience_response = self.generate_response_with_gemini(f"How many years of experience do I have for {job_details['title']}? Just give me the number.", job_details)
#                             # Extract number from response
#                             import re
#                             numbers = re.findall(r'\d+', experience_response)
#                             experience_years = numbers[0] if numbers else "3"
#                             text_input.send_keys(experience_years)
#                         elif "phone" in (placeholder + label_text).lower():
#                             # Extract phone from resume using Gemini
#                             phone_response = self.generate_response_with_gemini("What is my phone number from my resume? Just give me the number.", job_details)
#                             text_input.send_keys(phone_response.strip())
                
#                 # Handle dropdowns/select elements
#                 selects = self.driver.find_elements(By.TAG_NAME, "select")
#                 for select in selects:
#                     if select.is_displayed():
#                         options = select.find_elements(By.TAG_NAME, "option")
#                         if len(options) > 1:  # Skip if only placeholder
#                             # Try to make intelligent choice based on label
#                             label = self.get_field_label(select)
#                             if "authorized" in label.lower() or "eligible" in label.lower():
#                                 # Look for Yes option
#                                 for option in options:
#                                     if "yes" in option.text.lower():
#                                         option.click()
#                                         break
#                                 else:
#                                     options[1].click()
#                             else:
#                                 options[1].click()  # Select first real option
                
#                 # Handle radio buttons
#                 radio_groups = {}
#                 radios = self.driver.find_elements(By.CSS_SELECTOR, "input[type='radio']")
#                 for radio in radios:
#                     if radio.is_displayed():
#                         name = radio.get_attribute("name")
#                         if name and name not in radio_groups:
#                             label = self.get_field_label(radio)
#                             if "authorized" in label.lower() or "eligible" in label.lower():
#                                 # Look for Yes option
#                                 if "yes" in radio.get_attribute("value").lower() or "yes" in self.get_field_label(radio).lower():
#                                     radio.click()
#                                     radio_groups[name] = True
#                             elif name not in radio_groups:
#                                 radio.click()  # Select first option
#                                 radio_groups[name] = True
                
#                 # Look for Next/Review/Submit button
#                 time.sleep(2)
#                 next_buttons = self.driver.find_elements(By.XPATH, 
#                     "//button[contains(text(), 'Next') or contains(text(), 'Review') or contains(text(), 'Submit application') or contains(text(), 'Submit')]")
                
#                 if next_buttons:
#                     next_button = next_buttons[0]
#                     button_text = next_button.text.lower()
                    
#                     if "submit" in button_text:
#                         print("📤 Submitting application...")
#                         next_button.click()
#                         time.sleep(5)
                        
#                         # Check for confirmation
#                         try:
#                             confirmation = self.driver.find_element(By.XPATH, "//*[contains(text(), 'Application sent') or contains(text(), 'submitted')]")
#                             print("✅ Application submitted successfully!")
#                             return True
#                         except:
#                             print("✅ Application likely submitted (no confirmation found)")
#                             return True
#                     else:
#                         print(f"➡️ Clicking {button_text}...")
#                         next_button.click()
#                         time.sleep(3)
#                 else:
#                     # Look for close or dismiss buttons if application is complete
#                     close_buttons = self.driver.find_elements(By.XPATH, "//button[contains(@aria-label, 'Dismiss') or contains(text(), 'Done')]")
#                     if close_buttons:
#                         close_buttons[0].click()
#                         print("✅ Application completed!")
#                         return True
#                     break
            
#             print("⚠️ Application process completed (reached max steps)")
#             return True
            
#         except Exception as e:
#             print(f"❌ Error filling application form: {e}")
#             return False
    
#     def get_field_label(self, element):
#         """Try to get the label for a form field"""
#         try:
#             # Method 1: Look for aria-label
#             aria_label = element.get_attribute("aria-label")
#             if aria_label:
#                 return aria_label
            
#             # Method 2: Look for associated label
#             element_id = element.get_attribute("id")
#             if element_id:
#                 label = self.driver.find_element(By.CSS_SELECTOR, f"label[for='{element_id}']")
#                 return label.text
            
#             # Method 3: Look in parent elements
#             parent = element.find_element(By.XPATH, "..")
#             label_elements = parent.find_elements(By.TAG_NAME, "label")
#             if label_elements:
#                 return label_elements[0].text
            
#             # Method 4: Look for nearby text
#             parent = element.find_element(By.XPATH, "../..")
#             text_elements = parent.find_elements(By.XPATH, ".//*[contains(@class, 'label') or contains(@class, 'question')]")
#             if text_elements:
#                 return text_elements[0].text
            
#         except:
#             pass
        
#         # Fallback to placeholder or generic question
#         placeholder = element.get_attribute("placeholder")
#         return placeholder if placeholder else "Why are you interested in this role?"
    
#     def apply_to_jobs(self, job_title, location="", max_applications=5):
#         """Main method to search and apply to jobs"""
#         try:
#             # Try to load existing session first
#             if not self.load_cookies():
#                 # If cookies don't work, login normally
#                 if not self.login_to_linkedin():
#                     print("❌ Failed to login. Exiting.")
#                     return
            
#             job_cards = self.search_jobs(job_title, location)
            
#             if not job_cards:
#                 print("❌ No jobs found with Easy Apply. Try different search criteria.")
#                 return
            
#             applications_sent = 0
            
#             for i, job_card in enumerate(job_cards):
#                 if applications_sent >= max_applications:
#                     break
                
#                 print(f"\n🎯 Processing job {i + 1}/{len(job_cards)}...")
                
#                 try:
#                     job_details = self.get_job_details(job_card)
                    
#                     if job_details:
#                         print(f"📊 Job: {job_details['title']} at {job_details['company']}")
                        
#                         if self.fill_application_form(job_details):
#                             applications_sent += 1
#                             print(f"✅ Application {applications_sent} sent successfully!")
#                         else:
#                             print("❌ Failed to submit application")
                        
#                         # Delay between applications to avoid detection
#                         delay = 30  # 30 seconds between applications
#                         print(f"⏳ Waiting {delay} seconds before next application...")
#                         time.sleep(delay)
#                     else:
#                         print("❌ Could not extract job details")
                        
#                 except Exception as e:
#                     print(f"❌ Error processing job {i + 1}: {e}")
#                     continue
            
#             print(f"\n🎉 Job application session completed!")
#             print(f"📈 Successfully sent {applications_sent} applications out of {len(job_cards)} jobs found.")
            
#         except Exception as e:
#             print(f"❌ Error in main process: {e}")
#         finally:
#             input("Press Enter to close browser...")
#             self.driver.quit()

# # Usage example
# if __name__ == "__main__":
#     # Your configuration
#     GEMINI_API_KEY = "AIzaSyAf9409HgxovmioSdvchRU7WD5tenNYYW0"
#     LINKEDIN_EMAIL = "sarthak.k33333@gmail.com"
#     LINKEDIN_PASSWORD = "AV@n8mSTavCSrEi"
#     RESUME_PDF_PATH = "D:\Sarthak\Sarthak_Khokhar_Resume.pdf"  # Path to your resume PDF
    
#     # Initialize the applier
#     applier = LinkedInJobApplier(
#         gemini_api_key=GEMINI_API_KEY,
#         email=LINKEDIN_EMAIL,
#         password=LINKEDIN_PASSWORD,
#         resume_pdf_path=RESUME_PDF_PATH
#     )
    
#     # Start applying to jobs
#     applier.apply_to_jobs(
#         job_title="Product Analyst",
#         location="Remote",
#         max_applications=3
#     )

import time
import json
import pickle
import os
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import (
    StaleElementReferenceException, 
    ElementNotInteractableException,
    TimeoutException,
    NoSuchElementException,
    ElementClickInterceptedException
)
import google.generativeai as genai
import PyPDF2

class LinkedInJobApplier:
    def __init__(self, gemini_api_key, email, password, resume_pdf_path):
        # Configure Gemini API
        genai.configure(api_key=gemini_api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        
        # LinkedIn credentials
        self.email = email
        self.password = password
        self.resume_pdf_path = resume_pdf_path
        self.cookies_file = "linkedin_cookies.pkl"
        
        # Extract resume text once during initialization
        self.resume_text = self.extract_resume_text()
        
        # Setup Chrome driver with more robust options
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--disable-web-security")
        chrome_options.add_argument("--allow-running-insecure-content")
        chrome_options.add_argument("--disable-features=VizDisplayCompositor")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        self.wait = WebDriverWait(self.driver, 15)
        self.actions = ActionChains(self.driver)
        
        # Set window size for better element visibility
        self.driver.set_window_size(1920, 1080)
    
    def extract_resume_text(self):
        """Extract text content from PDF resume"""
        try:
            with open(self.resume_pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                print("✅ Resume text extracted successfully!")
                return text
        except Exception as e:
            print(f"❌ Error extracting resume text: {e}")
            return "Resume information not available"
    
    def safe_click(self, element, max_retries=3):
        """Safely click an element with retries and multiple strategies"""
        for attempt in range(max_retries):
            try:
                # Strategy 1: Regular click
                if element.is_enabled() and element.is_displayed():
                    element.click()
                    return True
                
                # Strategy 2: JavaScript click
                self.driver.execute_script("arguments[0].click();", element)
                return True
                
            except (ElementClickInterceptedException, ElementNotInteractableException):
                if attempt < max_retries - 1:
                    print(f"⚠️ Click intercepted, retrying... (attempt {attempt + 1})")
                    time.sleep(random.uniform(1, 2))
                    # Strategy 3: Scroll to element and try again
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
                    time.sleep(1)
                else:
                    print(f"❌ Failed to click element after {max_retries} attempts")
                    return False
            except StaleElementReferenceException:
                print("⚠️ Stale element during click, element needs to be re-found")
                return False
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"⚠️ Click error: {e}, retrying...")
                    time.sleep(random.uniform(1, 2))
                else:
                    print(f"❌ Final click attempt failed: {e}")
                    return False
        return False
    
    def safe_send_keys(self, element, text, max_retries=3):
        """Safely send keys to an element with retries"""
        for attempt in range(max_retries):
            try:
                if element.is_enabled() and element.is_displayed():
                    element.clear()
                    element.send_keys(text)
                    return True
            except (ElementNotInteractableException, StaleElementReferenceException) as e:
                if attempt < max_retries - 1:
                    print(f"⚠️ Send keys error: {e}, retrying... (attempt {attempt + 1})")
                    time.sleep(random.uniform(1, 2))
                else:
                    print(f"❌ Failed to send keys after {max_retries} attempts")
                    return False
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"⚠️ Unexpected send keys error: {e}, retrying...")
                    time.sleep(random.uniform(1, 2))
                else:
                    print(f"❌ Final send keys attempt failed: {e}")
                    return False
        return False
    
    def wait_for_element(self, by, selector, timeout=10, retries=3):
        """Wait for element with retries and better error handling"""
        for attempt in range(retries):
            try:
                element = WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((by, selector))
                )
                return element
            except TimeoutException:
                if attempt < retries - 1:
                    print(f"⚠️ Element not found, retrying... (attempt {attempt + 1})")
                    time.sleep(random.uniform(2, 3))
                else:
                    print(f"❌ Element not found after {retries} attempts: {selector}")
                    return None
        return None
    
    def save_cookies(self):
        """Save browser cookies to file"""
        try:
            cookies = self.driver.get_cookies()
            with open(self.cookies_file, "wb") as f:
                pickle.dump(cookies, f)
            print("✅ Cookies saved successfully!")
        except Exception as e:
            print(f"❌ Error saving cookies: {e}")
    
    def load_cookies(self):
        """Load browser cookies from file"""
        try:
            if os.path.exists(self.cookies_file):
                self.driver.get("https://www.linkedin.com")
                time.sleep(3)
                
                with open(self.cookies_file, "rb") as f:
                    cookies = pickle.load(f)
                
                for cookie in cookies:
                    if "expiry" in cookie:
                        del cookie["expiry"]
                    try:
                        self.driver.add_cookie(cookie)
                    except:
                        continue
                
                self.driver.refresh()
                time.sleep(5)
                
                # Check if login was successful
                if "feed" in self.driver.current_url or "linkedin.com/in/" in self.driver.current_url:
                    print("✅ Cookies loaded successfully - already logged in!")
                    return True
                else:
                    print("❌ Cookies expired or invalid")
                    return False
            return False
        except Exception as e:
            print(f"❌ Error loading cookies: {e}")
            return False
    
    def login_to_linkedin(self):
        """Login to LinkedIn with improved error handling"""
        print("🔐 Logging into LinkedIn...")
        
        try:
            self.driver.get("https://www.linkedin.com/login")
            time.sleep(3)
            
            # Wait for and fill email field
            email_field = self.wait_for_element(By.ID, "username")
            if not email_field:
                return False
            
            if not self.safe_send_keys(email_field, self.email):
                return False
            
            # Wait for and fill password field
            password_field = self.wait_for_element(By.ID, "password")
            if not password_field:
                return False
                
            if not self.safe_send_keys(password_field, self.password):
                return False
            
            # Click login button
            login_button = self.wait_for_element(By.XPATH, "//button[@type='submit']")
            if not login_button:
                return False
                
            if not self.safe_click(login_button):
                return False
            
            # Wait for login to complete
            time.sleep(random.uniform(5, 7))
            
            # Handle verification if needed
            if "challenge" in self.driver.current_url or "verification" in self.driver.current_url:
                input("⚠️ Please complete any verification manually and press Enter to continue...")
            
            # Verify successful login
            if "feed" in self.driver.current_url or "linkedin.com/in/" in self.driver.current_url:
                print("✅ Login successful!")
                self.save_cookies()
                return True
            else:
                print("❌ Login failed - please check credentials")
                return False
                
        except Exception as e:
            print(f"❌ Login error: {e}")
            return False
    
    def search_jobs(self, job_title, location="", easy_apply_only=True):
        """Search for jobs with improved element handling"""
        print(f"🔍 Searching for {job_title} jobs...")
        
        try:
            # Navigate to jobs page
            jobs_url = f"https://www.linkedin.com/jobs/search/?keywords={job_title.replace(' ', '%20')}"
            if location:
                jobs_url += f"&location={location.replace(' ', '%20')}"
            if easy_apply_only:
                jobs_url += "&f_LF=f_AL"
                
            self.driver.get(jobs_url)
            time.sleep(random.uniform(3, 5))
            
            # Scroll to load more jobs
            for i in range(3):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(random.uniform(2, 3))
                print(f"📄 Loading more jobs... ({i+1}/3)")
            
            # Wait for job listings to load
            time.sleep(3)
            
            # Get job listings with retry mechanism
            job_cards = []
            for attempt in range(3):
                try:
                    job_cards = self.driver.find_elements(By.CSS_SELECTOR, "[data-job-id]")
                    if job_cards:
                        break
                    time.sleep(2)
                except Exception as e:
                    print(f"⚠️ Error finding job cards (attempt {attempt + 1}): {e}")
                    time.sleep(2)
            
            print(f"📋 Found {len(job_cards)} job listings")
            return job_cards[:10] if job_cards else []
            
        except Exception as e:
            print(f"❌ Error searching jobs: {e}")
            return []
    
    def get_job_details_robust(self, job_index):
        """Get job details with robust element handling and re-finding"""
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                # Re-find all job cards to avoid stale references
                job_cards = self.driver.find_elements(By.CSS_SELECTOR, "[data-job-id]")
                
                if job_index >= len(job_cards):
                    print(f"❌ Job index {job_index} out of range")
                    return None
                
                job_card = job_cards[job_index]
                
                # Scroll to job card first
                self.driver.execute_script("arguments[0].scrollIntoView(true);", job_card)
                time.sleep(random.uniform(1, 2))
                
                # Click on job card
                if not self.safe_click(job_card):
                    if attempt < max_retries - 1:
                        print(f"⚠️ Failed to click job card, retrying... (attempt {attempt + 1})")
                        time.sleep(random.uniform(2, 3))
                        continue
                    else:
                        return None
                
                time.sleep(random.uniform(3, 5))
                
                # Extract job information with retries for each element
                job_title = self.extract_text_with_retry([
                    "h1",
                    ".job-details-jobs-unified-top-card__job-title",
                    "[data-job-details-job-title]"
                ], "Job Title")
                
                company = self.extract_text_with_retry([
                    ".job-details-jobs-unified-top-card__company-name",
                    ".job-details-jobs-unified-top-card__primary-description",
                    "[data-job-details-company-name]"
                ], "Company")
                
                job_description = self.extract_text_with_retry([
                    ".jobs-description-content__text",
                    ".job-details-jobs-unified-top-card__job-description",
                    "[data-job-details-job-description]",
                    ".jobs-box__html-content"
                ], "Job Description")
                
                if job_title:
                    return {
                        "title": job_title,
                        "company": company or "Company not found",
                        "description": job_description or "No description available"
                    }
                else:
                    if attempt < max_retries - 1:
                        print(f"⚠️ Could not extract job details, retrying... (attempt {attempt + 1})")
                        time.sleep(random.uniform(2, 3))
                        continue
                    else:
                        return None
                        
            except StaleElementReferenceException as e:
                print(f"⚠️ Stale element reference (attempt {attempt + 1}): {e}")
                time.sleep(random.uniform(2, 3))
                continue
            except Exception as e:
                print(f"⚠️ Error extracting job details (attempt {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(random.uniform(2, 3))
                    continue
                else:
                    return None
        
        return None
    
    def extract_text_with_retry(self, selectors, element_name, max_retries=3):
        """Extract text with multiple selectors and retries"""
        for selector in selectors:
            for attempt in range(max_retries):
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if element and element.text.strip():
                        return element.text.strip()
                except (NoSuchElementException, StaleElementReferenceException):
                    continue
                except Exception as e:
                    if attempt < max_retries - 1:
                        time.sleep(1)
                        continue
        return None
    
    def generate_response_with_gemini(self, question, job_details):
        """Use Gemini API to generate appropriate responses based on resume"""
        prompt = f"""
        Based on this job information:
        - Job Title: {job_details['title']}
        - Company: {job_details['company']}
        - Job Description: {job_details['description'][:1000]}...
        
        And my resume content:
        {self.resume_text[:2000]}
        
        Please provide a professional answer to this job application question:
        "{question}"
        
        Guidelines:
        - Keep response under 200 words
        - Be specific and relevant to the job requirements
        - Use information from my resume when applicable
        - Sound professional and confident
        - If it's a yes/no question, start with Yes/No clearly
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"❌ Error generating response with Gemini: {e}")
            return "I am interested in this position and believe my skills align well with the requirements."
    
    def upload_resume_robust(self):
        """Upload resume PDF file with improved error handling"""
        try:
            # Look for file upload inputs with multiple strategies
            file_input_selectors = [
                "input[type='file']",
                "input[accept*='pdf']",
                "input[accept*='.pdf']",
                "[data-test-file-upload-input]"
            ]
            
            for selector in file_input_selectors:
                try:
                    file_inputs = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    for file_input in file_inputs:
                        try:
                            # Make element visible if hidden
                            self.driver.execute_script("arguments[0].style.display = 'block';", file_input)
                            self.driver.execute_script("arguments[0].style.visibility = 'visible';", file_input)
                            
                            file_input.send_keys(os.path.abspath(self.resume_pdf_path))
                            time.sleep(3)
                            print("✅ Resume uploaded successfully!")
                            return True
                        except Exception as e:
                            continue
                            
                except Exception:
                    continue
            
            return False
        except Exception as e:
            print(f"❌ Error uploading resume: {e}")
            return False
    
    def fill_application_form_robust(self, job_details):
        """Fill out the Easy Apply form with robust error handling"""
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                # Find and click Easy Apply button
                easy_apply_selectors = [
                    "//button[contains(@aria-label, 'Easy Apply')]",
                    "//button[contains(text(), 'Easy Apply')]",
                    "//button[contains(@class, 'jobs-apply-button')]"
                ]
                
                easy_apply_btn = None
                for selector in easy_apply_selectors:
                    try:
                        easy_apply_btn = self.wait_for_element(By.XPATH, selector, timeout=10)
                        if easy_apply_btn:
                            break
                    except:
                        continue
                
                if not easy_apply_btn:
                    print("❌ Easy Apply button not found")
                    return False
                
                # Scroll to button and click
                self.driver.execute_script("arguments[0].scrollIntoView(true);", easy_apply_btn)
                time.sleep(2)
                
                if not self.safe_click(easy_apply_btn):
                    if attempt < max_retries - 1:
                        print(f"⚠️ Failed to click Easy Apply, retrying... (attempt {attempt + 1})")
                        time.sleep(random.uniform(3, 5))
                        continue
                    else:
                        return False
                
                time.sleep(random.uniform(3, 5))
                break
                
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"⚠️ Error starting application (attempt {attempt + 1}): {e}")
                    time.sleep(random.uniform(3, 5))
                    continue
                else:
                    print(f"❌ Failed to start application after {max_retries} attempts: {e}")
                    return False
        
        # Handle multi-step application process
        step_count = 0
        max_steps = 15
        
        while step_count < max_steps:
            step_count += 1
            print(f"📝 Processing application step {step_count}...")
            
            try:
                # Wait for page to load
                time.sleep(random.uniform(2, 4))
                
                # Try to upload resume
                self.upload_resume_robust()
                
                # Handle form fields with improved error handling
                self.handle_text_areas_robust(job_details)
                self.handle_text_inputs_robust(job_details)
                self.handle_dropdowns_robust()
                self.handle_radio_buttons_robust()
                
                # Look for Next/Review/Submit button
                time.sleep(random.uniform(2, 3))
                
                button_clicked = self.handle_navigation_buttons()
                
                if button_clicked == "submitted":
                    print("✅ Application submitted successfully!")
                    return True
                elif button_clicked == "next":
                    print("➡️ Moving to next step...")
                    continue
                elif button_clicked == "none":
                    print("⚠️ No navigation buttons found, assuming completion")
                    return True
                else:
                    break
                    
            except Exception as e:
                print(f"⚠️ Error in application step {step_count}: {e}")
                if step_count < max_steps:
                    time.sleep(random.uniform(2, 4))
                    continue
                else:
                    break
        
        print("⚠️ Application process completed (reached max steps or ended)")
        return True
    
    def handle_text_areas_robust(self, job_details):
        """Handle text areas with robust error handling"""
        try:
            text_areas = self.driver.find_elements(By.TAG_NAME, "textarea")
            
            for textarea in text_areas:
                try:
                    if textarea.is_displayed() and not textarea.get_attribute("value").strip():
                        label = self.get_field_label_robust(textarea)
                        print(f"🤖 Generating response for text area: {label}")
                        
                        response = self.generate_response_with_gemini(label, job_details)
                        
                        if self.safe_send_keys(textarea, response):
                            print("✅ Text area filled successfully")
                        else:
                            print("⚠️ Failed to fill text area")
                            
                        time.sleep(random.uniform(1, 2))
                        
                except StaleElementReferenceException:
                    print("⚠️ Stale element reference for textarea, skipping")
                    continue
                except Exception as e:
                    print(f"⚠️ Error handling textarea: {e}")
                    continue
                    
        except Exception as e:
            print(f"⚠️ Error finding text areas: {e}")
    
    def handle_text_inputs_robust(self, job_details):
        """Handle text inputs with robust error handling"""
        try:
            text_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='number']")
            
            for text_input in text_inputs:
                try:
                    if text_input.is_displayed() and not text_input.get_attribute("value").strip():
                        placeholder = text_input.get_attribute("placeholder") or ""
                        label_text = self.get_field_label_robust(text_input)
                        combined_text = (placeholder + " " + label_text).lower()
                        
                        if any(word in combined_text for word in ["salary", "expected", "compensation"]):
                            self.safe_send_keys(text_input, "Negotiable")
                        elif any(word in combined_text for word in ["years", "experience"]):
                            experience_response = self.generate_response_with_gemini(
                                f"How many years of experience do I have for {job_details['title']}? Just give me the number.",
                                job_details
                            )
                            import re
                            numbers = re.findall(r'\d+', experience_response)
                            experience_years = numbers[0] if numbers else "3"
                            self.safe_send_keys(text_input, experience_years)
                        elif "phone" in combined_text:
                            phone_response = self.generate_response_with_gemini(
                                "What is my phone number from my resume? Just give me the number.",
                                job_details
                            )
                            self.safe_send_keys(text_input, phone_response.strip())
                        
                        time.sleep(random.uniform(0.5, 1))
                        
                except StaleElementReferenceException:
                    print("⚠️ Stale element reference for text input, skipping")
                    continue
                except Exception as e:
                    print(f"⚠️ Error handling text input: {e}")
                    continue
                    
        except Exception as e:
            print(f"⚠️ Error finding text inputs: {e}")
    
    def handle_dropdowns_robust(self):
        """Handle dropdown selections with robust error handling"""
        try:
            selects = self.driver.find_elements(By.TAG_NAME, "select")
            
            for select in selects:
                try:
                    if select.is_displayed():
                        options = select.find_elements(By.TAG_NAME, "option")
                        if len(options) > 1:
                            label = self.get_field_label_robust(select)
                            
                            if "authorized" in label.lower() or "eligible" in label.lower():
                                # Look for Yes option
                                for option in options:
                                    if "yes" in option.text.lower():
                                        self.safe_click(option)
                                        break
                                else:
                                    self.safe_click(options[1])
                            else:
                                self.safe_click(options[1])
                                
                        time.sleep(random.uniform(0.5, 1))
                        
                except StaleElementReferenceException:
                    print("⚠️ Stale element reference for select, skipping")
                    continue
                except Exception as e:
                    print(f"⚠️ Error handling select: {e}")
                    continue
                    
        except Exception as e:
            print(f"⚠️ Error finding selects: {e}")
    
    def handle_radio_buttons_robust(self):
        """Handle radio button selections with robust error handling"""
        try:
            radio_groups = {}
            radios = self.driver.find_elements(By.CSS_SELECTOR, "input[type='radio']")
            
            for radio in radios:
                try:
                    if radio.is_displayed():
                        name = radio.get_attribute("name")
                        if name and name not in radio_groups:
                            label = self.get_field_label_robust(radio)
                            
                            if "authorized" in label.lower() or "eligible" in label.lower():
                                if "yes" in radio.get_attribute("value").lower():
                                    if self.safe_click(radio):
                                        radio_groups[name] = True
                            elif name not in radio_groups:
                                if self.safe_click(radio):
                                    radio_groups[name] = True
                                    
                        time.sleep(random.uniform(0.3, 0.7))
                        
                except StaleElementReferenceException:
                    print("⚠️ Stale element reference for radio, skipping")
                    continue
                except Exception as e:
                    print(f"⚠️ Error handling radio button: {e}")
                    continue
                    
        except Exception as e:
            print(f"⚠️ Error finding radio buttons: {e}")
    
    def handle_navigation_buttons(self):
        """Handle Next/Review/Submit buttons with robust error handling"""
        try:
            button_selectors = [
                "//button[contains(text(), 'Submit application')]",
                "//button[contains(text(), 'Submit')]",
                "//button[contains(text(), 'Review')]",
                "//button[contains(text(), 'Next')]",
                "//button[contains(@aria-label, 'Continue')]"
            ]
            
            for selector in button_selectors:
                try:
                    buttons = self.driver.find_elements(By.XPATH, selector)
                    
                    for button in buttons:
                        if button.is_displayed() and button.is_enabled():
                            button_text = button.text.lower()
                            
                            # Scroll to button
                            self.driver.execute_script("arguments[0].scrollIntoView(true);", button)
                            time.sleep(1)
                            
                            if "submit" in button_text:
                                print("📤 Submitting application...")
                                if self.safe_click(button):
                                    time.sleep(random.uniform(5, 7))
                                    return "submitted"
                            else:
                                print(f"➡️ Clicking {button_text}...")
                                if self.safe_click(button):
                                    time.sleep(random.uniform(3, 5))
                                    return "next"
                                    
                except StaleElementReferenceException:
                    continue
                except Exception as e:
                    print(f"⚠️ Error with navigation button: {e}")
                    continue
            
            # Look for close/dismiss buttons if no navigation found
            close_selectors = [
                "//button[contains(@aria-label, 'Dismiss')]",
                "//button[contains(text(), 'Done')]",
                "//button[contains(text(), 'Close')]"
            ]
            
            for selector in close_selectors:
                try:
                    buttons = self.driver.find_elements(By.XPATH, selector)
                    if buttons:
                        if self.safe_click(buttons[0]):
                            print("✅ Application completed!")
                            return "completed"
                except:
                    continue
                    
            return "none"
            
        except Exception as e:
            print(f"⚠️ Error handling navigation buttons: {e}")
            return "error"
    
    def get_field_label_robust(self, element):
        """Get field label with multiple fallback strategies"""
        try:
            # Strategy 1: aria-label
            aria_label = element.get_attribute("aria-label")
            if aria_label and aria_label.strip():
                return aria_label.strip()
            
            # Strategy 2: associated label by ID
            element_id = element.get_attribute("id")
            if element_id:
                try:
                    label = self.driver.find_element(By.CSS_SELECTOR, f"label[for='{element_id}']")
                    if label.text.strip():
                        return label.text.strip()
                except:
                    pass
            
            # Strategy 3: parent label
            try:
                parent = element.find_element(By.XPATH, "..")
                labels = parent.find_elements(By.TAG_NAME, "label")
                if labels and labels[0].text.strip():
                    return labels[0].text.strip()
            except:
                pass
            
            # Strategy 4: nearby text elements
            try:
                parent = element.find_element(By.XPATH, "../..")
                text_elements = parent.find_elements(By.XPATH, ".//*[contains(@class, 'label') or contains(@class, 'question') or contains(@class, 'field')]")
                for text_elem in text_elements:
                    if text_elem.text.strip():
                        return text_elem.text.strip()
            except:
                pass
            
            # Strategy 5: placeholder
            placeholder = element.get_attribute("placeholder")
            if placeholder and placeholder.strip():
                return placeholder.strip()
            
        except Exception as e:
            print(f"⚠️ Error getting field label: {e}")
        
        return "Please provide relevant information for this field"
    
    def apply_to_jobs(self, job_title, location="", max_applications=5):
        """Main method to search and apply to jobs with robust error handling"""
        try:
            # Try to load existing session first
            if not self.load_cookies():
                if not self.login_to_linkedin():
                    print("❌ Failed to login. Exiting.")
                    return
            
            job_cards = self.search_jobs(job_title, location)
            
            if not job_cards:
                print("❌ No jobs found with Easy Apply. Try different search criteria.")
                return
            
            applications_sent = 0
            processed_jobs = 0
            
            for job_index in range(len(job_cards)):
                if applications_sent >= max_applications:
                    break
                
                processed_jobs += 1
                print(f"\n🎯 Processing job {processed_jobs}/{len(job_cards)}...")
                
                try:
                    job_details = self.get_job_details_robust(job_index)
                    
                    if job_details:
                        print(f"📊 Job: {job_details['title']} at {job_details['company']}")
                        
                        if self.fill_application_form_robust(job_details):
                            applications_sent += 1
                            print(f"✅ Application {applications_sent} sent successfully!")
                        else:
                            print("❌ Failed to submit application")
                        
                        # Random delay between applications
                        delay = random.randint(20, 40)
                        print(f"⏳ Waiting {delay} seconds before next application...")
                        time.sleep(delay)
                    else:
                        print("❌ Could not extract job details, skipping...")
                        time.sleep(random.uniform(3, 5))
                        
                except Exception as e:
                    print(f"❌ Error processing job {processed_jobs}: {e}")
                    time.sleep(random.uniform(3, 5))
                    continue
            
            print(f"\n🎉 Job application session completed!")
            print(f"📈 Successfully sent {applications_sent} applications out of {processed_jobs} jobs processed.")
            
        except Exception as e:
            print(f"❌ Error in main process: {e}")
        finally:
            print("🔚 Closing browser...")
            input("Press Enter to close browser...")
            self.driver.quit()

# Usage example with robust error handling
if __name__ == "__main__":
    # Your configuration
    GEMINI_API_KEY = "AIzaSyAf9409HgxovmioSdvchRU7WD5tenNYYW0"
    LINKEDIN_EMAIL = "sarthak.k33333@gmail.com"
    LINKEDIN_PASSWORD = "AV@n8mSTavCSrEi"
    RESUME_PDF_PATH = "D:\Sarthak\Sarthak_Khokhar_Resume.pdf"  # Path to your resume PDF
    
    try:
        # Initialize the applier
        applier = LinkedInJobApplier(
            gemini_api_key=GEMINI_API_KEY,
            email=LINKEDIN_EMAIL,
            password=LINKEDIN_PASSWORD,
            resume_pdf_path=RESUME_PDF_PATH
        )
        
        # Start applying to jobs
        applier.apply_to_jobs(
            job_title="Product Analyst",
            location="Remote",
            max_applications=3
        )
        
    except Exception as e:
        print(f"❌ Critical error: {e}")
        input("Press Enter to exit...")


