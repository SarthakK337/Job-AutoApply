import pandas as pd
import requests
from google import  genai
import time
from io import StringIO
import os
from google.genai.types import GenerateContentConfig, Modality

# Configure Gemini
GEMINI_API_KEY = "AIzaSyAf9409HgxovmioSdvchRU7WD5tenNYYW0"
genai_client = genai.Client(api_key=GEMINI_API_KEY)

def create_enhanced_cover_letter_prompt(job_description, company_name, job_title):
    """
    Creates an enhanced prompt for Gemini to generate personalized cover letters
    """
    
    prompt = f"""
You are an expert career consultant and professional writer specializing in creating compelling, personalized cover letters for data professionals. Create a highly personalized, engaging cover letter based on the following information.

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
5. **Length:** 150-250 words.
6. **Key Themes to Weave In:**
   - Data-driven decision making expertise
   - Product analysis and business intelligence skills
   - Remote collaboration and cross-timezone work experience
   - Leadership capabilities demonstrated at Kantar
   - Startup agility and scale-up experience at Start.io
   - Technical proficiency (infer from GitHub/Kaggle presence)
   - Cultural adaptability and global mindset
   - do not incluse any variables in the cover letter. 
7. in output give the cover letter only without any other text. (MUST FOLLOW THIS)
8. Give me final cover letter without any other text. so, I will directally share with hiring manager.(MUST FOLLOW THIS)

**SPECIFIC REQUIREMENTS:**
- Start with a compelling hook that connects candidate's experience to company's needs
- Include 2-3 specific examples of relevant achievements or skills
- Address any location/remote work considerations positively
- End with a confident, professional call to action
- Avoid generic phrases and clichés
- Make every sentence add value and demonstrate fit
- in output give the cover letter only without any other text.(MUST FOLLOW THIS)
- Give me final cover letter without any other text. so, I will directally share with hiring manager.(MUST FOLLOW THIS)

Generate a cover letter that would make hiring managers excited to interview this candidate. Focus on quality over quantity, ensuring each paragraph serves a clear purpose in building the case for why Sarthak is the ideal candidate for this role.
"""
    
    return prompt


def generate_cover_letter(job_description, company_name, job_title, max_retries=3):
    """
    Generates cover letter using Gemini with retry logic
    """
    prompt = create_enhanced_cover_letter_prompt(job_description, company_name, job_title)
    
    for attempt in range(max_retries):
        try:
            response = genai_client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=prompt,
            config=GenerateContentConfig(response_modalities=[Modality.TEXT]))
            return response.candidates[0].content.parts[0].text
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
        
        
        job_description=row['description']
        company_name=row['company']
        job_title=row['title']

        # Generate cover letter
        cover_letter = generate_cover_letter(job_description,company_name, job_title)
        cover_letters.append(cover_letter)
        
        # Add delay to respect API limits
        time.sleep(1)
    
    df['cover_letter'] = cover_letters
    return df

# Load your CSV data
df = pd.read_csv("Job_7.csv")

# Process the data (uncomment when ready to run with actual API key)
df_with_letters = process_job_data_with_cover_letters(df)
df_with_letters.to_csv("jobs_with_cover_letters.csv", index=False)

print("DataFrame structure:")
print(df.head())
