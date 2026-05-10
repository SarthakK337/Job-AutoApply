import pandas as pd
import requests
from google import generativeai as genai
import time
from io import StringIO
import os
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

def create_enhanced_cover_letter_prompt(job_description, company_name="", job_title=""):
    """
    Creates an enhanced prompt for Gemini to generate personalized cover letters
    """
    
    prompt = f"""
You are an expert career consultant and professional writer specializing in creating compelling, personalized email for data professionals. Create a highly personalized, engaging cover letter based on the following information.

**CANDIDATE PROFILE:**
- **Name:** Sarthak Khokhar
- **Email:** khokhar.sarthak.k1412@gmail.com  
- **Phone:** +91-8849256374
- **Location:** Bangalore, India (Open to remote work globally)
- **LinkedIn:** https://linkedin.com/in/sarthak-khokhar
- **GitHub:** https://github.com/SarthakK337
- **Portfolio:** https://kaggle.com/sarthakkhokhar

**PROFESSIONAL EXPERIENCE:**
- **Current Role:** Senior Business Analyst at Start.io (US-based startup)
- **Duration:** October 2023 - Present
- **Previous Role:** Senior Business Analyst / Team Lead at Kantar
- **Duration:** October 2021 - October 2023
- **Total Experience:** 4 years in data and product analysis
- **Current Compensation:** $28,600/year
- **Work Style:** Currently working remotely with US-based team

**EDUCATION:**
- **Degree:** Bachelor of Engineering (2021)
- **Institution:** Institute of Infrastructure, Technology, Research, and Management

**KEY MESSAGE TO CONVEY:**
"I bring 4 years of specialized experience in data and product analysis, currently contributing to a US-based startup's success through remote collaboration. With my proven track record at Start.io and previous leadership experience at Kantar, I'm seeking new opportunities that align with my expertise. My current compensation is $28,600/year, and I excel in remote work environments, making me an ideal candidate for global opportunities."

**JOB DETAILS:**
Company: {company_name}
Position: {job_title}

**JOB DESCRIPTION:**
{job_description}

**WRITING INSTRUCTIONS:**
1. **Tone & Style:** Professional yet personable, confident without being arrogant, enthusiastic but not overly eager
2. **Structure:** Follow standard cover letter format (greeting, compelling opening, body paragraphs highlighting relevant experience, closing with call to action)
3. **Personalization:** Reference specific requirements from the job description and explain how candidate's experience directly addresses them
4. **Unique Value Proposition:** Emphasize remote work expertise, cross-cultural collaboration skills, and proven results in US startup environment
5. **Length:** 250-400 words maximum
6. **Key Themes to Weave In:**
   - Data-driven decision making expertise
   - Product analysis and business intelligence skills
   - Remote collaboration and cross-timezone work experience
   - Leadership capabilities demonstrated at Kantar
   - Startup agility and scale-up experience at Start.io
   - Technical proficiency (infer from GitHub/Kaggle presence)
   - Cultural adaptability and global mindset
7. make sure in output just provide email, no other text (MUST)

**SPECIFIC REQUIREMENTS:**
- Start with a compelling hook that connects candidate's experience to company's needs
- Include 2-3 specific examples of relevant achievements or skills
- Address any location/remote work considerations positively
- End with a confident, professional call to action
- Avoid generic phrases and clichés
- Make every sentence add value and demonstrate fit
- make it sound like a human wrote it, not AI
- make sure in output just provide email, no other text (MUST)

Generate a email letter that would make hiring managers excited to interview this candidate. Focus on quality over quantity, ensuring each paragraph serves a clear purpose in building the case for why Sarthak is the ideal candidate for this role.
"""

    prompt2 = f"""
Role: Expert career consultant for data professionals.
Task: Write a concise, human-sounding email cover letter (120–160 words).

Inputs:
- Candidate:
  Name: Sarthak Khokhar
  Email: khokhar.sarthak.k1412@gmail.com
  Phone: +91-8849256374
  Location: Bangalore, India (open to global remote)
  LinkedIn: https://linkedin.com/in/sarthak-khokhar
  GitHub: https://github.com/SarthakK337
  Portfolio: https://kaggle.com/sarthakkhokhar
  Experience: 4 yrs data/product analysis; Senior BA @ Start.io (Oct 2023–present, remote US team);
             Senior BA/Team Lead @ Kantar (Oct 2021–Oct 2023); B.E. 2021 IITRAM; Comp: $28,600/yr
- Job:
  Company: {company_name}
  Role: {job_title}
  Description: {job_description}

Requirements:
- Tone: professional, personable, confident
- Hook: tie Sarthak’s recent impact to company needs
- Include 2–3 concrete, relevant achievements/skills
- Emphasize: data-driven decisions; product/BI; remote cross-timezone collaboration;
             leadership (Kantar); startup agility (Start.io); technical (GitHub/Kaggle); global mindset
- Note Bangalore location + openness to remote
- Close with a clear interview CTA
- Structure: greeting; 2–3 short body paragraphs; closing + signature (contact + links)
- Output only the email content. No extra text.
"""
    prompt3 = f"""
Role: Expert career consultant for data professionals.
Task: Write a concise, human-sounding email letter (130–180 words). provide me final email that I can send to recruiter directly. (MUST)

Inputs:
- Candidate:
  Name: Sarthak Khokhar
  Email: sarthak.k1412@gmail.com
  Phone: +91-8849256374
  Experience: 4 yrs data/product analysis; currently Senior BA @ Start.io (remote US team);
             previously Senior BA/Team Lead @ Kantar.
- Job:
  Company: {company_name}
  Role: {job_title}
  Description: {job_description}

Requirements:
- Tone: professional, confident, direct.
- Hook: Start by connecting my 4 years of data/product analysis to the {job_title} role.
- Body Paragraph 1: **MUST EMPHASIZE:** My current role at Start.io New yourk based start-up proves my ability to drive success for a US-based startup while collaborating remotely from India across different time zones. Frame this as a key strength for a global team like yours at {company_name}.
- Body Paragraph 2: Mention 1-2 specific achievements (e.g., from Kantar leadership or Start.io's agile environment) that match the {job_description}.
- Closing Paragraph: State my enthusiasm for the role. **For transparency, include my current compensation of $28,600/year.** End with a clear call to action for an interview.
- Structure: greeting; 2–3 short body paragraphs; closing + signature with contact info.
- Output only the email content. No extra text.
- provide me final email that I can send to recruiter directly. (MUST)
"""

    
    return prompt3

def extract_job_description(url):
    """
    Attempts to extract job description from URL
    In practice, you might need more sophisticated scraping
    """
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            # This is a simplified extraction - you'd need more sophisticated parsing
            return response.text[:2000]  # First 2000 chars as fallback
    except:
        pass
    return "Job description not available - please manually add job details"

def generate_cover_letter(job_description, company_name="", job_title="", max_retries=3):
    """
    Generates cover letter using Gemini with retry logic
    """
    prompt = create_enhanced_cover_letter_prompt(job_description, company_name, job_title)
    
    for attempt in range(max_retries):
        try:
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {str(e)}")
            if attempt < max_retries - 1:
                time.sleep(2)  # Wait before retry
            else:
                return f"Error generating cover letter: {str(e)}"

def process_job_data_with_cover_letters(df):
    """
    Process the dataframe and add cover letters
    """
    cover_letters = []
    
    for index, row in df.iterrows():
        print(f"Processing job {index + 1}/{len(df)}: {row['id']}")
        
        # Try to extract job description from direct URL first, then Indeed URL
        job_description = extract_job_description(row['job_url_direct'])
        if "not available" in job_description:
            job_description = extract_job_description(row['job_url'])
        
        # Generate cover letter
        cover_letter = generate_cover_letter(job_description)
        cover_letters.append(cover_letter)
        
        # Add delay to respect API limits
        time.sleep(3)
    
    df['cover_letter'] = cover_letters
    return df

# Load your CSV data
INPUT_CSV  = os.getenv("JOBS_INPUT_CSV",  "output_with_emails1.csv")
OUTPUT_CSV = os.getenv("JOBS_OUTPUT_CSV", "jobs_with_cover_letters.csv")

df = pd.read_csv(INPUT_CSV)

# Process the data (uncomment when ready to run with actual API key)
df_with_letters = process_job_data_with_cover_letters(df)
df_with_letters.to_csv(OUTPUT_CSV, index=False)

print("DataFrame structure:")
print(df.head())
