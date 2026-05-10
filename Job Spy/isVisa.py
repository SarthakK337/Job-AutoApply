import pandas as pd
import requests
from google import generativeai as genai
import time
import os
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')

def extract_job_description(url):
    """
    Attempts to extract job description from a URL.
    This is a simplified function; sophisticated scraping might be needed for complex sites.
    """
    if not url or not isinstance(url, str):
        return "Job description not available - Invalid URL"
    try:
        response = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()  # Raise an exception for bad status codes
        # A more robust solution would involve using libraries like BeautifulSoup
        # to parse HTML and find the relevant job description text.
        # For this example, we take a large chunk of text, hoping it contains the description.
        return response.text[:4000]
    except requests.exceptions.RequestException as e:
        print(f"Could not fetch URL {url}: {e}")
        return "Job description not available - Request failed"

def check_visa_sponsorship(job_description, company_name="", job_title="", max_retries=3):
    """
    Uses Gemini to check if a job description mentions visa sponsorship.
    Returns 'yes' or 'no'.
    """
    prompt = f"""
    Analyze the following job description for the position of '{job_title}' at '{company_name}'. 
    Does the text explicitly mention visa sponsorship (e.g., "visa sponsorship available," "we sponsor visas," "H1B," etc.) 
    OR does it explicitly state that it does NOT offer sponsorship (e.g., "sponsorship not available," "must have work authorization")?

    Based on the text, answer with only the word 'yes' if sponsorship is mentioned as available, or 'no' if it is not mentioned or explicitly denied. Do not provide any other text or explanation.

    Job Description:
    ---
    {job_description}
    ---
    """
    
    for attempt in range(max_retries):
        try:
            response = model.generate_content(prompt)
            # Clean up the response to be strictly 'yes' or 'no'
            answer = response.text.strip().lower()
            if 'yes' in answer:
                return 'yes'
            else:
                return 'no'
        except Exception as e:
            print(f"Gemini API call failed on attempt {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2)  # Wait before retrying
            else:
                return 'no' # Default to 'no' after all retries fail
    return 'no'

def add_visa_sponsorship_column(df):
    """
    Processes the DataFrame to add a column indicating visa sponsorship.
    """
    visa_status_list = []
    total_jobs = len(df)
    
    for index, row in df.iterrows():
        print(f"Processing job {index + 1}/{total_jobs}: {row.get('job_title', 'N/A')} at {row.get('company', 'N/A')}")
        
        company = row.get('company', "")
        title = row.get('job_title', "")
        
        # Try to get job description from 'description' column first, then URLs
        job_description = row.get('description', '')

        if not job_description or len(job_description) < 100: # If description is short or missing
            # Try to extract job description from direct URL first, then Indeed URL
            job_description_from_url = extract_job_description(row.get('job_url_direct'))
            if "not available" in job_description_from_url:
                job_description_from_url = extract_job_description(row.get('job_url'))
            job_description = job_description_from_url

        # Check for visa sponsorship
        visa_status = check_visa_sponsorship(job_description, company, title)
        visa_status_list.append(visa_status)
        print(f" -> Visa Sponsorship: {visa_status.upper()}")
        
        # Add a delay to respect API rate limits
        time.sleep(2)
    
    df['isVisa'] = visa_status_list
    return df

# --- Main Execution ---

# Load your CSV data
# Make sure the path to your CSV file is correct
input_csv_path = "analyst_jobs_UK_visa_final.csv"
output_csv_path = "analyst_jobs_UK_visa_final_isvisa.csv"

try:
    df = pd.read_csv(input_csv_path)

    # Make sure required columns exist, fill with empty strings if not
    for col in ['company', 'job_title', 'description', 'job_url_direct', 'job_url']:
        if col not in df.columns:
            df[col] = ''
            
    # Process the data to add the 'isVisa' column
    df_with_visa = add_visa_sponsorship_column(df)
    
    # Save the updated DataFrame to a new CSV file
    df_with_visa.to_csv(output_csv_path, index=False)

    print("\nProcessing complete.")
    print(f"Output saved to: {output_csv_path}")
    print("\nFinal DataFrame structure with 'isVisa' column:")
    print(df_with_visa[['company', 'job_title', 'isVisa']].head())

except FileNotFoundError:
    print(f"Error: The file was not found at {input_csv_path}")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
