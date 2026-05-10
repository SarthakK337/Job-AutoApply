# import pandas as pd
# import re
# from google import genai
# from google.genai import types
# import os
# import sys
# import time

# # 1. Configure your API key
# # Replace with your actual API key
# GEMINI_API_KEY ="AIzaSyAf9409HgxovmioSdvchRU7WD5tenNYYW0"
# try:
#     genai.configure(api_key=GEMINI_API_KEY)
# except Exception as e:
#     print(f"API Key configuration failed. Using a mock function. Error: {e}")


# # 2. Function to get email from Gemini API
# def get_recruiter_email(company, location_part):
#     """
#     Calls the Gemini API to find the recruiting email for a company.
#     """
#     # Define the prompt using the company and location
#     prompt = f'''Find the official, publicly listed careers or recruiting email address for {company} for roles in {location_part}. Use web browsing. Provide the exact email(s).
#     1. don't provide probable email address. (MUST) 
#     2. provide only official email address which is publicly listed on web.'''

#     try:
#         # 3. Configure the model and tools
#         client = genai.Client(api_key=GEMINI_API_KEY)
#         search_tool = types.Tool(google_search=types.GoogleSearch())
#         config = types.GenerateContentConfig(tools=[search_tool])
        
#         # 4. Make the API call
#         response = client.models.generate_content(
#             model="gemini-2.0-flash",  # Using a recommended model
#             contents=prompt,
#             config=config,
#         )
#         return response.text
#     except Exception as e:
#         print(f"API call failed for {company}. Returning mock data. Error: {e}")
#         # Mock response for demonstration if API call fails
#         # return f"For {company}, please send applications to careers@{company.lower().replace(' ', '')}.com or recruiting@{company.lower().replace(' ', '')}.net."


# # 5. Function to extract emails using regex
# def extract_emails(text):
#     """
#     Extracts all email addresses from a given string of text.
#     """
#     if not isinstance(text, str):
#         return []
#     # Regex to find email patterns
#     email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
#     emails = re.findall(email_pattern, text)
#     return emails


# # --- Main Script ---

# # 6. Read the input CSV file
# # To run this, create a CSV file named 'input.csv' with 'company' and 'location' columns
# df = pd.read_csv(r'D:\AutoApply\Job Spy\US\analyst_jobs_Austalia_visa_final.csv')
# print("Successfully read input.csv")


# # List to store the extracted emails
# recruiter_emails = []

# # 7. Process each row in the DataFrame
# print("Starting to process companies...")
# for index, row in df.iterrows():
#     company_name = row['company']
#     location = row['location']
    
#     print(f"Processing: {company_name} in {location}...")
    
#     # Get the text containing potential emails
#     api_output = get_recruiter_email(company_name, location)
    
#     # Extract emails from the text
#     emails_found = extract_emails(api_output)
    
#     # Join multiple emails into a single string, separated by a comma
#     recruiter_emails.append(", ".join(emails_found))

# # 8. Add the new column with the extracted emails to the DataFrame
# df['recruiter_email'] = recruiter_emails

# # 9. Save the updated DataFrame to a new CSV file
# output_filename = r'D:\AutoApply\Job Spy\US\output_with_emails.csv'
# df.to_csv(output_filename, index=False)

# print(f"\nProcessing complete. Results saved to {output_filename}.")
# print("\nFinal DataFrame:")
# print(df)



import pandas as pd
import re
from google import genai
from google.genai import types
import os
import time

# 1. Configure your API key
# Replace with your actual API key
GEMINI_API_KEY = "AIzaSyB_dWxlgOJIfHh1eZipzvDB1ahFGa2VxjA"
try:
    genai.configure(api_key=GEMINI_API_KEY)
except Exception as e:
    print(f"API Key configuration failed. Ensure the 'google-generativeai' library is installed. Error: {e}")

# 2. Function to get email from Gemini API
def get_recruiter_email(company, location_part):
    """
    Calls the Gemini API to find the recruiting email for a company.
    """
    # Define the prompt using the company and location
    prompt = f'''Find the official, publicly listed careers or recruiting email address for {company} for roles in {location_part}. Use web browsing. Provide the exact email(s).
    1. don't provide probable email address. (MUST) 
    2. provide only official email address which is publicly listed on web.'''

    try:
        # 3. Configure the model and tools
        client = genai.Client(api_key=GEMINI_API_KEY)
        search_tool = types.Tool(google_search=types.GoogleSearch())
        config = types.GenerateContentConfig(tools=[search_tool])
        
        # 4. Make the API call
        response = client.models.generate_content(
            model="gemini-2.0-flash",  # Using a recommended model
            contents=prompt,
            config=config,
        )
        return response.text
    except Exception as e:
        print(f"API call failed for {company}. Error: {e}")
        return None  # Return None on failure

# 5. Function to extract emails using regex
def extract_emails(text):
    """
    Extracts all email addresses from a given string of text.
    """
    if not isinstance(text, str):
        return []
    # Regex to find email patterns
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    emails = re.findall(email_pattern, text)
    return emails

# --- Main Script ---

# 6. Define file paths
input_filename = r'D:\AutoApply\Job Spy\analyst_jobs_Germany_visa_final.csv'
output_filename = r'D:\AutoApply\Job Spy\Germany_output_with_emails.csv'

# Try to read the output file to resume, otherwise read the input file
try:
    df = pd.read_csv(output_filename)
    print(f"Successfully loaded existing data from {output_filename}.")
except FileNotFoundError:
    print(f"{output_filename} not found. Reading fresh data from {input_filename}.")
    df = pd.read_csv(input_filename)
    # Ensure the recruiter_email column exists
    df['recruiter_email'] = ''

# Ensure the 'recruiter_email' column exists and is of string type for consistency
if 'recruiter_email' not in df.columns:
    df['recruiter_email'] = ''
df['recruiter_email'] = df['recruiter_email'].astype(str).fillna('')


# 7. Process each row in the DataFrame
print("Starting to process companies...")
for index, row in df.iterrows():
    
    # Check if the email already exists and is not empty
    if row['recruiter_email'].strip() != "":
        print(f"Skipping '{row['company']}' as email already exists: {row['recruiter_email']}")
        continue

    company_name = row['company']
    location = row['location']
    
    print(f"Processing: {company_name} in {location}...")
    
    # Get the text containing potential emails
    api_output = get_recruiter_email(company_name, location)
    
    # Extract emails from the text
    emails_found = extract_emails(api_output)
    
    # Join multiple emails into a single string, separated by a comma
    df.at[index, 'recruiter_email'] = ", ".join(emails_found)

    # 8. Save the updated DataFrame to the CSV file in real-time
    df.to_csv(output_filename, index=False)
    
    # 9. Add a sleep timer after every 5 iterations (and if it's not the last item)
    if (index + 1) % 5 == 0 and (index + 1) < len(df):
        print("--- Pausing for 30 seconds to avoid rate limits ---")
        time.sleep(30)

print(f"\nProcessing complete. Final results saved to {output_filename}.")
print("\nFinal DataFrame:")
print(df)
