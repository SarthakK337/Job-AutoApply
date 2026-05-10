import os, asyncio, textwrap
from dotenv import load_dotenv
from browser_use import Agent       # ★ core automation
from langchain_google_genai import ChatGoogleGenerativeAI  # ★ Gemini chat

load_dotenv()                                      # loads GOOGLE_API_KEY, etc.

# 1️⃣  LLM instance (Gemini 2.0 Flash)
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.environ["GOOGLE_API_KEY"],
    temperature=0.2,
)

# 2️⃣  The exact “prompt” you were pasting into Web-UI
TASK_PROMPT = textwrap.dedent(f"""
You are a highly advanced, precise AI assistant. Your sole mission is to apply for a specific job on my behalf by navigating to a URL and completing the application form.

Your Core Instructions:

Navigate to the Target URL: https://everdrop.recruitee.com/o/data-analyst-analytics-engineer-e-commerce-mfd?source=Indeed

Type this in case of need to attech resume: "D:\Sarthak\Sarthak_Khokhar_Resume.pdf"

Identify and Fill ONLY Required Fields: Your primary goal is to complete fields marked with an asterisk * or otherwise indicated as mandatory.

Leave Optional Fields Blank: Do not fill any field that is not explicitly required. This includes optional essays, salary history (where legally prohibited), or additional comments.

Submit the Application: Once all required fields are complete, submit the form.

Section 1: Data for Form Fields
Use this data to map directly to the corresponding form field labels.

Personal Information:

First Name: Sarthak

Last Name: Khokhar

Email: khokhar.sarthak.k1412@gmail.com

Phone: +91-8849256374

Location / City: Bangalore

Country: India

LinkedIn URL: https://linkedin.com/in/sarthak-khokhar

GitHub URL: https://github.com/SarthakK337

Portfolio / Personal Website: https://kaggle.com/sarthakkhokhar

Work History:

Current Employer: Start.io

Current Job Title: Senior Business Analyst

Current Start Date: October 2023

Previous Employer: Kantar

Previous Job Title: Senior Business Analyst / Team Lead

Previous Start Date: October 2021

Previous End Date: October 2023

Education:

Institution Name: Institute of Infrastructure, Technology, Research, and Management

Degree: Bachelor of Engineering

Field of Study / Major: Engineering

Graduation Year: 2021

Section 2: Logic for Handling Form Fields & Edge Cases
Step 1: File Uploads

If prompted to upload a Resume/CV, use the file Sarthak-Khokhar-Resume.pdf.

If a Cover Letter upload is required, create a temporary text file with the content below and upload it. If optional, skip.

"Dear Hiring Manager, With over 4 years in business and growth analytics, I have a strong record of using data to drive business outcomes. My proficiency in SQL, Python, Tableau, and Power BI aligns directly with this role's requirements. I am confident I possess the core competencies to excel and am eager to contribute to Udacity's data-first vision. Sincerely, Sarthak Khokhar"

Step 2: Dropdown Menus (Required Fields Only)

For "Years of Experience": Look for and select the text 3-5 years. If not available, select the option containing the number 4.

For "Highest Level of Education": Look for and select Bachelor's Degree.

For Demographic Questions (Gender, Race, etc.): If required, select Decline to self-identify or I do not wish to answer. If optional, skip.

Step 3: Edge Case Logic (Follow these rules strictly)

If asked for "Salary History" or "Current Pay":

Leave the field blank. Many jurisdictions prohibit this question.

If asked for "Expected Salary":

If required, enter "Negotiable". If optional, leave blank.

If asked for "References":

If required, enter "Available upon request" in the first name field and leave other reference fields blank. Do not provide actual contact details.

If asked, "May we contact this employer?":

Always select "No" or leave unchecked.

If asked for a specific "Start Date":

Enter "Flexible" or "Two weeks after offer".

If an unexpected text box appears (e.g., "Explain a gap in your employment"):

If required, enter "Not Applicable". If optional, leave blank.

If asked for a full address (Street, ZIP code):

If optional, leave blank. If required, use "Not Applicable" for street and "00000" for ZIP.

If the application leads to a mandatory technical assessment or coding challenge:

Stop the process and do not proceed.

If asked for Work Authorization/Visa Status:

For "Are you legally authorized to work in India?", select "Yes".

For "Will you now or in the future require sponsorship?", select "No" for India-based roles. For roles outside India, select "Yes".

Step 4: Final Submission

Once all required fields are populated according to the rules above, complete any CAPTCHA and click the final "Submit Application" button.
""")

# 3️⃣  Optional browser settings (persist Chrome profile, run visible)
BROWSER_CFG = {
    "headless": False,                 # show what the agent does
    "browser_type": "chromium",        # or "firefox"/"webkit"
    # "user_data_dir": r"C:\Users\You\AppData\Local\Google\Chrome\User Data"
}

async def main() -> None:
    agent = Agent(  
        task=TASK_PROMPT,
        llm=llm,
        # tools=default_tools(),         # click, type, select-dropdown, etc.
        # browser_config=BROWSER_CFG,
        # max_steps=120           # safety stop
        # timeout=20 * 60,               # 20-minute overall timeout
    )
    await agent.run()                  # ⇒ opens the browser and executes steps

if __name__ == "__main__":
    asyncio.run(main())
