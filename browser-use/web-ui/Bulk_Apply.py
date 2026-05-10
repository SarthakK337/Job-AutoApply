# import os
# import asyncio
# import textwrap
# import pandas as pd
# from dotenv import load_dotenv
# from pathlib import Path
# from browser_use import Agent, Controller
# from browser_use.browser.browser import Browser, BrowserConfig
# from langchain_google_genai import ChatGoogleGenerativeAI

# # Load environment variables
# load_dotenv()

# # 1. LLM instance (Gemini 2.0 Flash)
# llm = ChatGoogleGenerativeAI(
#     model="gemini-2.0-flash",
#     google_api_key=os.environ["GOOGLE_API_KEY"],
#     temperature=0.2,
# )

# # 2. Load job links from CSV
# try:
#     job_df = pd.read_csv(r"D:\AutoApply\JobSpy\US\jobs_with_cover_letters.csv")
#     print(f"Loaded {len(job_df)} job applications from CSV")
# except FileNotFoundError:
#     print("Error: 'job_link.csv' not found. Please ensure the file is in the correct directory.")
#     exit()

# # 3. Browser Configuration for CDP connection
# BROWSER_CFG = {
#     "headless": False,
#     "browser_type": "chromium",
#     "cdp_url": "http://localhost:9222",
# }

# # Custom controller and browser setup
# controller = Controller()
# RESUME_PATH = Path(r"D:\Sarthak\Sarthak_Khokhar_Resume.pdf").resolve()

# async def apply_to_job(job_url, cover_letter_text, job_index):
#     """
#     Apply to a single job with timeout handling - each in a NEW TAB
#     """
#     print(f"--- Starting application {job_index + 1} for: {job_url} ---")

#     # Create a FRESH browser connection for each job to ensure new tab
#     browser = Browser(
#         config=BrowserConfig(
#             headless=BROWSER_CFG["headless"],
#             browser_type=BROWSER_CFG["browser_type"],
#             cdp_url=BROWSER_CFG["cdp_url"],
#         )
#     )

#     # Create optimized task prompt with anti-infinite loop logic and efficiency focus
#     task_prompt = textwrap.dedent(f"""
#     You are an EFFICIENT automated job application assistant. SPEED and COMPLETION are priorities.

#     ===== CRITICAL: NEW TAB CREATION (DO THIS FIRST) =====
#     You MUST create a new tab using ONE of these methods (try in order until one works):

#     METHOD 1 - JavaScript (PRIMARY):
#     - Execute JavaScript: window.open('about:blank', '_blank');
#     - Switch to that new tab
#     - Navigate to: {job_url}

#     METHOD 2 - Keyboard Shortcut (BACKUP):
#     - Press Ctrl+T to open new tab
#     - Wait 2 seconds for tab to open
#     - Navigate to: {job_url}

#     ===== ANTI-INFINITE LOOP RULES (CRITICAL) =====
#     🚨 TIMING CONSTRAINTS:
#     - Spend MAX 30 seconds per form field
#     - If a field doesn't respond in 3 attempts (max 10 seconds per attempt), SKIP IT
#     - Never spend more than 2 minutes on any single section
#     - Total form filling time: MAX 8 minutes
#     - If stuck anywhere for more than 30 seconds, move to next field immediately

#     🚨 RETRY LOGIC FOR EACH FIELD:
#     - Attempt 1: Try to fill the field normally
#     - Attempt 2: Clear field first, then fill
#     - Attempt 3: Try different interaction method (click, tab, then type)
#     - After 3 attempts: SKIP and move to next field
#     - Log skipped fields mentally but continue

#     🚨 EFFICIENCY PRIORITIES:
#     1. Fill ALL required fields first (marked with * or red indicators)
#     2. Skip any field that seems problematic after 2 attempts
#     3. Only fill optional fields if time permits and they're easy
#     4. Focus on TEXT FIELDS and SIMPLE DROPDOWNS only
#     5. Skip complex widgets immediately (date pickers, sliders, etc.)

#     ===== FORM EXPLORATION (MAX 2 MINUTES) =====
#     STEP 1: QUICK SCAN (30 seconds max)
#     - Scroll from top to bottom ONCE quickly
#     - Identify required fields (*, red text, "required" labels)
#     - Locate submit button
#     - Return to top immediately

#     ===== SYSTEMATIC FORM FILLING (MAX 8 MINUTES) =====
#     STEP 2: REQUIRED FIELDS ONLY (First 5 minutes)
#     Fill ONLY required fields with this data:

#     PERSONAL DATA:
#     - First Name: Sarthak
#     - Last Name: Khokhar
#     - Email: khokhar.sarthak.k1412@gmail.com
#     - Phone: +91-8849256374
#     - Location/City: Bangalore
#     - Country: India
#     - LinkedIn: https://linkedin.com/in/sarthak-khokhar
#     - GitHub: https://github.com/SarthakK337
#     - Portfolio: https://kaggle.com/sarthakkhokhar

#     WORK EXPERIENCE:
#     - Current Role: Senior Business Analyst at Start.io (October 2023 - Present)
#     - Previous Role: Senior Business Analyst / Team Lead at Kantar (October 2021 - October 2023)

#     EDUCATION:
#     - Degree: Bachelor of Engineering
#     - Institution: Institute of Infrastructure, Technology, Research, and Management
#     - Graduation Year: 2021
#     - Field: Engineering

#     FORM HANDLING WITH RETRY LOGIC:
#     1. Text Fields: 
#        - Try typing directly
#        - If fails: clear and retype
#        - If still fails: skip after 3rd attempt
    
#     2. Dropdowns (only simple ones):
#        - Try clicking and selecting
#        - If fails: try typing to search
#        - If still fails: skip after 3rd attempt
    
#     3. File Uploads (if required):
#        - Resume: Type path "D:\Sarthak\Sarthak_Khokhar_Resume.pdf"
#        - If upload fails after 2 attempts, skip
    
#     4. Quick Fills:
#        - Salary: "Negotiable" (only if required)
#        - References: "Available upon request" (only if required)
#        - Start Date: "Flexible" (only if required)

#     STEP 3: OPTIONAL FIELDS (Only if time remaining - max 3 minutes)
#     - Cover Letter: "{cover_letter_text}" (only if easy text area)
#     - Additional info fields (only if simple text input)

#     ===== FINAL SUBMISSION (MAX 1 MINUTE) =====
#     STEP 4: QUICK SUBMIT
#     - Scroll to bottom quickly
#     - Find submit button immediately
#     - Complete CAPTCHA if present (max 30 seconds attempt)
#     - Click submit
#     - DO NOT close tab - leave open

#     ===== CRITICAL SUCCESS METRICS =====
#     ✅ SUCCESS = Filling required fields + submitting (even if some optional fields skipped)
#     ❌ FAILURE = Getting stuck in infinite loops or taking too long
#     🎯 GOAL = Complete application in under 10 minutes total

#     ===== EMERGENCY SKIP CONDITIONS =====
#     Skip immediately if:
#     - Field doesn't respond after 10 seconds
#     - Form seems broken or unresponsive
#     - Complex multi-step wizards appear
#     - Page becomes unresponsive
#     - Any single field takes more than 30 seconds

#     Remember: SPEED + REQUIRED FIELDS + SUBMIT = SUCCESS
#     Don't aim for perfection - aim for completion!
#     """)

#     # Create agent with proper parameters
#     agent = Agent(
#         task=task_prompt,
#         llm=llm,
#         controller=controller,
#         browser=browser,
#     )

#     try:
#         # Run with asyncio timeout for 13 minutes
#         await asyncio.wait_for(agent.run(), timeout=13 * 60)
#         print(f"✅ Completed application {job_index + 1} successfully")
#         print(f"🔗 Should be in new tab: {job_url}")
#         return True
#     except asyncio.TimeoutError:
#         print(f"⏰ Timeout reached for application {job_index + 1} after 13 minutes")
#         print("📋 Tab left open for manual review")
#         return False
#     except Exception as e:
#         print(f"❌ Error in application {job_index + 1}: {str(e)}")
#         print("📋 Tab left open for manual review")
#         return False

# async def main():
#     """
#     Main function to iterate through all job applications
#     """
#     successful_applications = 0
#     total_applications = len(job_df)
    
#     print(f"🚀 Starting EFFICIENT job applications for {total_applications} positions...")
#     print("⚡ Focus: Speed + Required fields + Submit = Success")
#     print("📑 Each application will open in a SEPARATE NEW TAB")
#     print("🔄 Max 3 attempts per field, then move on")
#     print("🛑 Press Ctrl+C to stop (all tabs will remain open)")
    
#     for index, row in job_df.iterrows():
#         job_url = row['job_url_direct']
#         cover_letter_text = row.get('cover_latter', 'Default cover letter text here')
        
#         print(f"\n" + "="*60)
#         print(f"📋 Processing Job {index + 1} of {total_applications}")
#         print(f"🔗 URL: {job_url}")
#         print(f"📄 Cover Letter Preview: {cover_letter_text[:50]}...")
#         print(f"⏱️ Target: Complete in under 10 minutes")
#         print("="*60)
        
#         # Apply to job with timeout handling
#         start_time = asyncio.get_event_loop().time()
#         success = await apply_to_job(job_url, cover_letter_text, index)
#         end_time = asyncio.get_event_loop().time()
        
#         duration = end_time - start_time
        
#         if success:
#             successful_applications += 1
#             print(f"✅ Job {index + 1} completed in {duration:.1f} seconds")
#         else:
#             print(f"❌ Job {index + 1} failed/timed out in {duration:.1f} seconds")
        
#         # Shorter delay for efficiency
#         if index < total_applications - 1:
#             print(f"⏳ Waiting 10 seconds before next application...")
#             await asyncio.sleep(10)
    
#     print(f"\n" + "="*60)
#     print(f"📊 FINAL EFFICIENCY REPORT")
#     print(f"="*60)
#     print(f"📋 Total applications processed: {total_applications}")
#     print(f"✅ Successfully completed: {successful_applications}")
#     print(f"❌ Failed or timed out: {total_applications - successful_applications}")
#     print(f"📈 Success rate: {(successful_applications/total_applications)*100:.1f}%")
#     print(f"🌐 All applications in separate tabs for manual review")
#     print(f"="*60)

# if __name__ == "__main__":
#     print("🔧 SETUP CHECKLIST:")
#     print("1. ✅ Start Chrome with: chrome --remote-debugging-port=9222")
#     print("2. ✅ Verify Chrome running at: http://localhost:9222")
#     print("3. ✅ Keep Chrome window open during automation")
#     print("4. ⚡ EFFICIENCY MODE: Max 3 attempts per field")
#     print("\n🚀 Starting SPEED-FOCUSED job application automation...")
    
#     try:
#         asyncio.run(main())
#     except KeyboardInterrupt:
#         print("\n🛑 Script stopped by user")
#         print("✅ All Chrome tabs remain open for manual review")
#     except Exception as e:
#         print(f"❌ Unexpected error: {e}")
#         print("✅ All Chrome tabs remain open for manual review")
#     finally:
#         print("\n🎯 EFFICIENCY AUTOMATION COMPLETED!")
#         print("📋 Check tabs in Chrome - focus on required fields completion")
#         print("🔧 Complete any missed required fields manually")
#         print("⚡ Optional fields can be added manually if needed")

import os
import asyncio
import textwrap
import pandas as pd
from dotenv import load_dotenv
from pathlib import Path
from browser_use import Agent, Controller
from browser_use.browser.browser import Browser, BrowserConfig
from langchain_openai import ChatOpenAI  # CHANGED: use OpenRouter via ChatOpenAI

# Load environment variables
load_dotenv()

# 1. LLM instance (DeepSeek via OpenRouter)
llm = ChatOpenAI(
    model="deepseek/deepseek-chat-v3.1:free",
    openai_api_key=os.getenv("OPENAI_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    temperature=0.2,
)

# 2. Load job links from CSV
try:
    job_df = pd.read_csv(r"D:\AutoApply\Job Spy\US\jobs_with_cover_letters.csv")
    print(f"Loaded {len(job_df)} job applications from CSV")
except FileNotFoundError:
    print("Error: 'job_link.csv' not found. Please ensure the file is in the correct directory.")
    exit()

# 3. Browser Configuration for CDP connection
BROWSER_CFG = {
    "headless": False,
    "browser_type": "chromium",
    "cdp_url": "http://localhost:9222",
}

# Custom controller and browser setup
controller = Controller()
RESUME_PATH = Path(r"D:\Sarthak\Sarthak_Khokhar_Resume.pdf").resolve()

async def apply_to_job(job_url, cover_letter_text, job_index):
    """
    Apply to a single job with timeout handling - each in a NEW TAB
    """
    print(f"--- Starting application {job_index + 1} for: {job_url} ---")
    # Create a FRESH browser connection for each job to ensure new tab
    browser = Browser(
        config=BrowserConfig(
            headless=BROWSER_CFG["headless"],
            browser_type=BROWSER_CFG["browser_type"],
            cdp_url=BROWSER_CFG["cdp_url"],
        )
    )
    # Create optimized task prompt with anti-infinite loop logic and efficiency focus
    task_prompt = textwrap.dedent(f"""
    You are an EFFICIENT automated job application assistant. SPEED and COMPLETION are priorities.
    ===== CRITICAL: NEW TAB CREATION (DO THIS FIRST) =====
    You MUST create a new tab using ONE of these methods (try in order until one works):
    METHOD 1 - JavaScript (PRIMARY):
    - Execute JavaScript: window.open('about:blank', '_blank');
    - Switch to that new tab
    - Navigate to: {job_url}
    METHOD 2 - Keyboard Shortcut (BACKUP):
    - Press Ctrl+T to open new tab
    - Wait 2 seconds for tab to open
    - Navigate to: {job_url}
    ===== ANTI-INFINITE LOOP RULES (CRITICAL) =====
    🚨 TIMING CONSTRAINTS:
    - Spend MAX 30 seconds per form field
    - If a field doesn't respond in 3 attempts (max 10 seconds per attempt), SKIP IT
    - Never spend more than 2 minutes on any single section
    - Total form filling time: MAX 8 minutes
    - If stuck anywhere for more than 30 seconds, move to next field immediately
    🚨 RETRY LOGIC FOR EACH FIELD:
    - Attempt 1: Try to fill the field normally
    - Attempt 2: Clear field first, then fill
    - Attempt 3: Try different interaction method (click, tab, then type)
    - After 3 attempts: SKIP and move to next field
    - Log skipped fields mentally but continue
    🚨 EFFICIENCY PRIORITIES:
    1. Fill ALL required fields first (marked with * or red indicators)
    2. Skip any field that seems problematic after 2 attempts
    3. Only fill optional fields if time permits and they're easy
    4. Focus on TEXT FIELDS and SIMPLE DROPDOWNS only
    5. Skip complex widgets immediately (date pickers, sliders, etc.)
    ===== FORM EXPLORATION (MAX 2 MINUTES) =====
    STEP 1: QUICK SCAN (30 seconds max)
    - Scroll from top to bottom ONCE quickly
    - Identify required fields (*, red text, "required" labels)
    - Locate submit button
    - Return to top immediately
    ===== SYSTEMATIC FORM FILLING (MAX 8 MINUTES) =====
    STEP 2: REQUIRED FIELDS ONLY (First 5 minutes)
    Fill ONLY required fields with this data:
    PERSONAL DATA:
    - First Name: Sarthak
    - Last Name: Khokhar
    - Email: khokhar.sarthak.k1412@gmail.com
    - Phone: +91-8849256374
    - Location/City: Bangalore
    - Country: India
    - LinkedIn: https://linkedin.com/in/sarthak-khokhar
    - GitHub: https://github.com/SarthakK337
    - Portfolio: https://kaggle.com/sarthakkhokhar
    WORK EXPERIENCE:
    - Current Role: Senior Business Analyst at Start.io (October 2023 - Present)
    - Previous Role: Senior Business Analyst / Team Lead at Kantar (October 2021 - October 2023)
    EDUCATION:
    - Degree: Bachelor of Engineering
    - Institution: Institute of Infrastructure, Technology, Research, and Management
    - Graduation Year: 2021
    - Field: Engineering
    FORM HANDLING WITH RETRY LOGIC:
    1. Text Fields: 
       - Try typing directly
       - If fails: clear and retype
       - If still fails: skip after 3rd attempt
    
    2. Dropdowns (only simple ones):
       - Try clicking and selecting
       - If fails: try typing to search
       - If still fails: skip after 3rd attempt
    
    3. File Uploads (if required):
       - Resume: Type path "D:\Sarthak\Sarthak_Khokhar_Resume.pdf"
       - If upload fails after 2 attempts, skip
    
    4. Quick Fills:
       - Salary: "Negotiable" (only if required)
       - References: "Available upon request" (only if required)
       - Start Date: "Flexible" (only if required)
    STEP 3: OPTIONAL FIELDS (Only if time remaining - max 3 minutes)
    - Cover Letter: "{cover_letter_text}" (only if easy text area)
    - Additional info fields (only if simple text input)
    ===== FINAL SUBMISSION (MAX 1 MINUTE) =====
    STEP 4: QUICK SUBMIT
    - Scroll to bottom quickly
    - Find submit button immediately
    - Complete CAPTCHA if present (max 30 seconds attempt)
    - Click submit
    - DO NOT close tab - leave open
    ===== CRITICAL SUCCESS METRICS =====
    ✅ SUCCESS = Filling required fields + submitting (even if some optional fields skipped)
    ❌ FAILURE = Getting stuck in infinite loops or taking too long
    🎯 GOAL = Complete application in under 10 minutes total
    ===== EMERGENCY SKIP CONDITIONS =====
    Skip immediately if:
    - Field doesn't respond after 10 seconds
    - Form seems broken or unresponsive
    - Complex multi-step wizards appear
    - Page becomes unresponsive
    - Any single field takes more than 30 seconds
    Remember: SPEED + REQUIRED FIELDS + SUBMIT = SUCCESS
    Don't aim for perfection - aim for completion!
    """)
    # Create agent with proper parameters
    agent = Agent(
        task=task_prompt,
        llm=llm,
        controller=controller,
        browser=browser,
    )
    try:
        # Run with asyncio timeout for 13 minutes
        await asyncio.wait_for(agent.run(), timeout=13 * 60)
        print(f"✅ Completed application {job_index + 1} successfully")
        print(f"🔗 Should be in new tab: {job_url}")
        return True
    except asyncio.TimeoutError:
        print(f"⏰ Timeout reached for application {job_index + 1} after 13 minutes")
        print("📋 Tab left open for manual review")
        return False
    except Exception as e:
        print(f"❌ Error in application {job_index + 1}: {str(e)}")
        print("📋 Tab left open for manual review")
        return False

async def main():
    """
    Main function to iterate through all job applications
    """
    successful_applications = 0
    total_applications = len(job_df)
    
    print(f"🚀 Starting EFFICIENT job applications for {total_applications} positions...")
    print("⚡ Focus: Speed + Required fields + Submit = Success")
    print("📑 Each application will open in a SEPARATE NEW TAB")
    print("🔄 Max 3 attempts per field, then move on")
    print("🛑 Press Ctrl+C to stop (all tabs will remain open)")
    
    for index, row in job_df.iterrows():
        job_url = row['job_url_direct']
        cover_letter_text = row.get('cover_latter', 'Default cover letter text here')
        
        print(f"\n" + "="*60)
        print(f"📋 Processing Job {index + 1} of {total_applications}")
        print(f"🔗 URL: {job_url}")
        print(f"📄 Cover Letter Preview: {cover_letter_text[:50]}...")
        print(f"⏱️ Target: Complete in under 10 minutes")
        print("="*60)
        
        # Apply to job with timeout handling
        start_time = asyncio.get_event_loop().time()
        success = await apply_to_job(job_url, cover_letter_text, index)
        end_time = asyncio.get_event_loop().time()
        
        duration = end_time - start_time
        
        if success:
            successful_applications += 1
            print(f"✅ Job {index + 1} completed in {duration:.1f} seconds")
        else:
            print(f"❌ Job {index + 1} failed/timed out in {duration:.1f} seconds")
        
        # Shorter delay for efficiency
        if index < total_applications - 1:
            print(f"⏳ Waiting 10 seconds before next application...")
            await asyncio.sleep(10)
    
    print(f"\n" + "="*60)
    print(f"📊 FINAL EFFICIENCY REPORT")
    print(f"="*60)
    print(f"📋 Total applications processed: {total_applications}")
    print(f"✅ Successfully completed: {successful_applications}")
    print(f"❌ Failed or timed out: {total_applications - successful_applications}")
    print(f"📈 Success rate: {(successful_applications/total_applications)*100:.1f}%")
    print(f"🌐 All applications in separate tabs for manual review")
    print(f"="*60)

if __name__ == "__main__":
    print("🔧 SETUP CHECKLIST:")
    print("1. ✅ Start Chrome with: chrome --remote-debugging-port=9222")
    print("2. ✅ Verify Chrome running at: http://localhost:9222")
    print("3. ✅ Keep Chrome window open during automation")
    print("4. ⚡ EFFICIENCY MODE: Max 3 attempts per field")
    print("\n🚀 Starting SPEED-FOCUSED job application automation...")
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Script stopped by user")
        print("✅ All Chrome tabs remain open for manual review")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        print("✅ All Chrome tabs remain open for manual review")
    finally:
        print("\n🎯 EFFICIENCY AUTOMATION COMPLETED!")
        print("📋 Check tabs in Chrome - focus on required fields completion")
        print("🔧 Complete any missed required fields manually")
        print("⚡ Optional fields can be added manually if needed")
