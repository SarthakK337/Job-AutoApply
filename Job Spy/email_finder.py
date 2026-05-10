# import requests

# def find_emails_with_deepseek(api_key, company, job_title, location=None):
#     """Simple function to find emails using DeepSeek"""
    
#     url = "https://openrouter.ai/api/v1/chat/completions"
    
#     location_part = f" in {location}" if location else ""
    
#     prompt = f"""gassing game: email addresses for {job_title} at {company}{location_part}.

# Provide:
# 1. the email domain (e.g., @microsoft.com).
# 2. provide name of CEO and HR head, analytics Head.
# 3. all Potential email addresses of CEO, HR head and analytics Head.
# 4. take refrence from https://contactout.com/ for finding  potential email addresses.
# """

#     data = {
#         "model": "deepseek/deepseek-chat-v3.1:free",
#         "messages": [{"role": "user", "content": prompt}],
#         "max_tokens": 800
#     }
    
#     headers = {
#         "Authorization": f"Bearer {api_key}",
#         "Content-Type": "application/json"
#     }
    
#     try:
#         response = requests.post(url, headers=headers, json=data)
#         if response.status_code == 200:
#             return response.json()['choices'][0]['message']['content']
#         else:
#             return f"Error: {response.status_code}"
#     except Exception as e:
#         return f"Failed: {e}"

# # Usage
# API_KEY = os.getenv("OPENAI_API_KEY")
# result = find_emails_with_deepseek(API_KEY, "Microsoft", "Software Recruiter", "Seattle")
# print(result)


# --------------------------------------------------------
# 1) EXACT import style you asked for
# 2) Client instantiated as  genai.Client(...)
# 3) Search feature turned on (enable_search=True)
# 4) Prompt wording exactly as supplied
# --------------------------------------------------------


##################################################################################
# ---------- user-adjustable inputs ----------
job_title     = "Data Analyst, Forecasting"
company       = "Teladoc Health"
location_part = "New York, NY, US"          # e.g., " in London"; keep empty if not needed
# -------------------------------------------


# 1. Import the necessary library
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# 2. Configure your API key
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 3. Enable the Google Search tool
search_tool = types.Tool(google_search=types.GoogleSearch())
config = types.GenerateContentConfig(tools=[search_tool])

# 4. Define your prompt
prompt = """gassing game: email addresses for itc infotech, India.
Provide:
1. the email domain (e.g., @microsoft.com).
2. provide name of:
    a. CEO
    b. HR head 
    c. analytics Head
    d. analytics team lead
3. take reference from https://contactout.com/ for finding potential email addresses patten and provide all combination based on it.all possible Potential email addresses of CEO, HR head and analytics Head.
"""

prompt3 = f"""Find email addresses for {company}{location_part}.
Provide:
1. the email domain (e.g., @microsoft.com).
2. search and provide email addresses of any person or email so I can send my job application.
Also, give me reference links.
"""

prompt4=f"""Provide: Find email addresses for {company}{location_part}.
1. the email domain (e.g., @microsoft.com).
2. search and provide email addresses of any person or email so I can send my job application.
3. check on linkedin if necessary. but you have to provide proper email address. I lose my job and I really need a job now to sevive. (I am thinking to suicide if I dont get job suicide).
bassically, I just need one proper email address. otherwise If my email get bounce my PI might bolck or go to spam folder.
So, please provide me one or two proper email address. not costomer support or helpdesk email address. other wise it might not reach to relavent person.
"""


prompt7=f'''Find the official, publicly listed careers or recruiting email address for {company} for roles in {location_part}. Use web browsing. Provide the exact email(s).'''

# 5. Make the API call - JUST PASS THE PROMPT STRING DIRECTLY
response = client.models.generate_content(
    model="gemini-2.0-flash",
    contents=prompt7,  # <-- The SDK handles the rest!
    config=config,
)

# 6. Print the result
print(response.text)

