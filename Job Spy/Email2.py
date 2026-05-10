# import asyncio
# from crawl4ai import AsyncWebCrawler
# import re

# async def simple_email_finder(website_url):
#     """Simple email finder without LLM"""
    
#     async with AsyncWebCrawler(verbose=True) as crawler:
#         # Crawl the website
#         result = await crawler.arun(url=website_url)
        
#         # Extract emails using regex
#         email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
#         emails = re.findall(email_pattern, result.markdown)
        
#         # Filter out common non-useful emails
#         filtered_emails = []
#         skip_prefixes = ['noreply', 'no-reply', 'support', 'webmaster']
        
#         for email in set(emails):
#             if not any(prefix in email.lower() for prefix in skip_prefixes):
#                 filtered_emails.append(email)
        
#         return filtered_emails

# # Usage
# def find_company_emails(website):
#     """Find emails from company website"""
#     emails = asyncio.run(simple_email_finder(website))
#     return emails

# # Example usage
# if __name__ == "__main__":
#     website = "https://www.tylertech.com/careers"
#     emails = find_company_emails(website)
    
#     print("Found emails:")
#     for email in emails:
#         print(f"  📧 {email}")


import asyncio
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, LLMConfig, LLMExtractionStrategy
import re
import json

class SimpleEmailExtractor:
    def __init__(self, gemini_api_key=None):
        self.api_key = gemini_api_key
        
    async def extract_emails_regex_only(self, website_url):
        """Simple regex extraction - most reliable method"""
        
        async with AsyncWebCrawler() as crawler:
            result = await crawler.arun(url=website_url)
            
            if result.success:
                # Extract emails using regex from both markdown and raw HTML
                text_to_search = result.markdown + " " + result.cleaned_html
                email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
                emails = re.findall(email_pattern, text_to_search)
                
                # Clean and filter emails
                unique_emails = list(set(emails))
                filtered_emails = []
                
                skip_patterns = ['noreply', 'no-reply', 'support', 'webmaster', 'admin', 'automated', 'donotreply']
                
                for email in unique_emails:
                    email_lower = email.lower()
                    if not any(skip in email_lower for skip in skip_patterns):
                        filtered_emails.append(email)
                
                return filtered_emails
            else:
                return []
    
    async def extract_emails_with_gemini_fixed(self, website_url):
        """Fixed Gemini extraction with better instructions"""
        if not self.api_key:
            return await self.extract_emails_regex_only(website_url)
            
        # Configure Gemini LLM
        llm_config = LLMConfig(
            provider="gemini/gemini-2.0-flash",
            api_token=self.api_key
        )
        
        # Create extraction strategy with clearer instructions
        strategy = LLMExtractionStrategy(
            llm_config=llm_config,
            # instruction="""
            # Extract ONLY email addresses from this webpage. 
            
            # Rules:
            # 1. Return ONLY the email addresses, nothing else
            # 2. One email per line
            # 3. No explanations, no formatting, no additional text
            # 4. Skip noreply, support, admin, webmaster emails
            # 5. Focus on contact, jobs, hr, recruitment emails
            
            # Example output format:
            # contact@company.com
            # jobs@company.com
            # hr@company.com
            # """
            instruction="""Extract apply links only from this webpage."""
        )
        
        config = CrawlerRunConfig(extraction_strategy=strategy)
        
        async with AsyncWebCrawler() as crawler:
            result = await crawler.arun(url=website_url, config=config)
            
            if result.success and result.extracted_content:
                # Try to parse if it's JSON, otherwise treat as plain text
                try:
                    if isinstance(result.extracted_content, str):
                        # If it's a string, extract emails from it
                        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
                        emails = re.findall(email_pattern, result.extracted_content)
                        return list(set(emails))
                    elif isinstance(result.extracted_content, list):
                        # If it's a list, extract emails from all content
                        all_text = ""
                        for item in result.extracted_content:
                            if isinstance(item, dict) and 'content' in item:
                                if isinstance(item['content'], list):
                                    all_text += " ".join(item['content'])
                                else:
                                    all_text += str(item['content'])
                            else:
                                all_text += str(item)
                        
                        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
                        emails = re.findall(email_pattern, all_text)
                        return list(set(emails))
                except:
                    pass
                
                # Fallback to regex extraction
                return await self.extract_emails_regex_only(website_url)
            else:
                return await self.extract_emails_regex_only(website_url)

# Simple usage functions
def find_emails(website_url, gemini_api_key=None):
    """Find emails from website - works with or without API key"""
    extractor = SimpleEmailExtractor(gemini_api_key)
    
    if gemini_api_key:
        return asyncio.run(extractor.extract_emails_with_gemini_fixed(website_url))
    else:
        return asyncio.run(extractor.extract_emails_regex_only(website_url))

# Super simple one-liner version
async def get_emails_simple(website_url):
    """Simplest possible email extractor"""
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url=website_url)
        
        if result.success:
            # Get all text content
            all_text = result.markdown + " " + result.cleaned_html
            
            # Find emails
            emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', all_text)
            
            # Filter out unwanted emails
            good_emails = []
            bad_words = ['noreply', 'no-reply', 'support', 'webmaster', 'admin']
            
            for email in set(emails):
                if not any(bad in email.lower() for bad in bad_words):
                    good_emails.append(email)
            
            return good_emails
        return []

# Easy to use function
def extract_company_emails(website_url):
    """Extract emails from company website"""
    return asyncio.run(get_emails_simple(website_url))

# Usage Example
if __name__ == "__main__":
    website = "https://www.linkedin.com/jobs/search/?alertAction=viewjobs&currentJobId=4292421121&distance=25&f_TPR=a1756397322-&geoId=101282230&keywords=analyst&origin=JOB_ALERT_IN_APP_NOTIFICATION&originToLandingJobPostings=4292421121%2C4292680546%2C4292398659%2C4279485911%2C4268692100%2C4292199633&savedSearchId=1739836037&sortBy=R"
    
    print("🔍 Extracting emails from:", website)
    
    # Method 1: Simple regex (always works)
    emails = extract_company_emails(website)
    print("\n📧 Found emails:")
    for email in emails:
        print(f"  • {email}")
    
    # Method 2: With Gemini (optional)
    GEMINI_API_KEY = "AIzaSyAf9409HgxovmioSdvchRU7WD5tenNYYW0"
    emails_with_ai = find_emails(website, GEMINI_API_KEY)
    print("\n🤖 Gemini found:")
    for email in emails_with_ai:
        print(f"  • {email}")
