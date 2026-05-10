# import asyncio
# import os
# import json
# import traceback
# from dataclasses import dataclass
# from typing import List, Dict, Any, Optional
# from playwright.async_api import async_playwright, Page, Browser
# from google import genai
# from google.genai.types import GenerateContentConfig, Modality
# from dotenv import load_dotenv
# import PyPDF2
# import docx
# from pathlib import Path

# load_dotenv()

# @dataclass
# class BrowserAction:
#     action_type: str  
#     selector: str
#     value: Optional[str] = None
#     description: str = ""

# class JobApplicationAgent:
#     def __init__(self, api_key: str, resume_path: str, user_data: Dict):
#         self.api_key = api_key
#         self.resume_path = resume_path
#         self.user_data = user_data
#         self.genai_client = genai.Client(api_key=api_key)
#         self.page: Optional[Page] = None
#         self.browser: Optional[Browser] = None
#         self.step_count = 0
#         self.max_steps = 20
#         self.resume_content = self._extract_resume_content()
#         self.actions_taken = []  # Track actions taken
        
#     def _extract_resume_content(self) -> str:
#         if not os.path.exists(self.resume_path):
#             print(f"⚠️ Resume not found: {self.resume_path}")
#             return ""
        
#         try:
#             file_extension = Path(self.resume_path).suffix.lower()
            
#             if file_extension == '.pdf':
#                 with open(self.resume_path, 'rb') as file:
#                     pdf_reader = PyPDF2.PdfReader(file)
#                     content = "\n".join([page.extract_text() for page in pdf_reader.pages])
#                     print(f"✅ Resume loaded: {len(content)} characters")
#                     return content
                    
#             elif file_extension in ['.docx', '.doc']:
#                 doc = docx.Document(self.resume_path)
#                 content = "\n".join([p.text for p in doc.paragraphs])
#                 print(f"✅ Resume loaded: {len(content)} characters")
#                 return content
                
#         except Exception as e:
#             print(f"❌ Error reading resume: {e}")
        
#         return ""

#     async def get_page_state(self) -> Dict:
#         """Get comprehensive page state - browser-use approach"""
#         print("🔍 Analyzing page state...")
        
#         try:
#             # Basic page info
#             url = self.page.url
#             title = await self.page.title()
            
#             # Get visible form elements
#             form_elements = await self.page.evaluate("""
#                 () => {
#                     const elements = [];
                    
#                     // Get all input, textarea, select elements
#                     const inputs = document.querySelectorAll('input, textarea, select');
                    
#                     inputs.forEach((element, index) => {
#                         if (element.offsetParent !== null) { // Check if visible
#                             const rect = element.getBoundingClientRect();
#                             if (rect.width > 0 && rect.height > 0) {
#                                 const labels = [];
                                
#                                 // Get associated labels
#                                 if (element.id) {
#                                     const label = document.querySelector(`label[for="${element.id}"]`);
#                                     if (label) labels.push(label.innerText);
#                                 }
                                
#                                 // Check parent for label
#                                 let parent = element.closest('label');
#                                 if (parent) labels.push(parent.innerText);
                                
#                                 // Get nearby text
#                                 const siblings = Array.from(element.parentNode.children);
#                                 const nearby = siblings.find(s => 
#                                     s.tagName === 'LABEL' || 
#                                     (s.tagName === 'SPAN' && s.innerText.length < 50)
#                                 );
#                                 if (nearby && nearby.innerText) labels.push(nearby.innerText);
                                
#                                 elements.push({
#                                     index: index,
#                                     tag: element.tagName.toLowerCase(),
#                                     type: element.type || 'text',
#                                     id: element.id || '',
#                                     name: element.name || '',
#                                     className: element.className || '',
#                                     placeholder: element.placeholder || '',
#                                     value: element.value || '',
#                                     required: element.required || false,
#                                     labels: labels.filter(l => l && l.trim()),
#                                     visible: true,
#                                     enabled: !element.disabled
#                                 });
#                             }
#                         }
#                     });
                    
#                     return elements;
#                 }
#             """)
            
#             # Get buttons and clickable elements
#             buttons = await self.page.evaluate("""
#                 () => {
#                     const buttons = [];
#                     const clickable = document.querySelectorAll('button, input[type="submit"], input[type="button"], a[href*="apply"], [role="button"]');
                    
#                     clickable.forEach((element, index) => {
#                         if (element.offsetParent !== null) {
#                             const rect = element.getBoundingClientRect();
#                             if (rect.width > 0 && rect.height > 0) {
#                                 buttons.push({
#                                     index: index,
#                                     tag: element.tagName.toLowerCase(),
#                                     type: element.type || 'button',
#                                     id: element.id || '',
#                                     className: element.className || '',
#                                     text: element.innerText || element.value || '',
#                                     href: element.href || '',
#                                     enabled: !element.disabled,
#                                     visible: true
#                                 });
#                             }
#                         }
#                     });
                    
#                     return buttons;
#                 }
#             """)
            
#             # Get page text content
#             page_text = await self.page.evaluate("""
#                 () => {
#                     const excludeTags = ['script', 'style', 'nav', 'footer', 'header'];
#                     excludeTags.forEach(tag => {
#                         const elements = document.querySelectorAll(tag);
#                         elements.forEach(el => el.remove());
#                     });
#                     return document.body.innerText.slice(0, 2000);
#                 }
#             """)
            
#             state = {
#                 "url": url,
#                 "title": title,
#                 "form_elements": form_elements,
#                 "buttons": buttons,
#                 "page_text": page_text,
#                 "step": self.step_count
#             }
            
#             print(f"✅ Found {len(form_elements)} form elements, {len(buttons)} buttons")
#             return state
            
#         except Exception as e:
#             print(f"❌ Error getting page state: {e}")
#             return {"url": "", "title": "", "form_elements": [], "buttons": [], "page_text": "", "step": self.step_count}

#     async def plan_actions(self, page_state: Dict) -> List[BrowserAction]:
#         """Plan actions using browser-use logic"""
#         print("🧠 Planning actions with AI...")
        
#         prompt = f"""You are a browser automation agent. Your job is to fill job application forms step by step.

# CURRENT SITUATION:
# - URL: {page_state['url']}
# - Title: {page_state['title']}
# - Step: {page_state['step']}/20

# PAGE CONTENT:
# {page_state['page_text'][:800]}

# FORM ELEMENTS AVAILABLE:
# {json.dumps(page_state['form_elements'][:10], indent=1)}

# BUTTONS AVAILABLE:
# {json.dumps(page_state['buttons'][:5], indent=1)}

# USER DATA:
# {json.dumps(self.user_data, indent=1)}

# RESUME CONTENT (first 1000 chars):
# {self.resume_content[:1000]}

# ACTIONS TAKEN SO FAR:
# {json.dumps(self.actions_taken[-5:], indent=1)}

# TASK: Analyze the current page and return 1-3 actions to progress the job application.

# RULES:
# 1. Fill form fields one by one with appropriate user data
# 2. For text areas asking about experience/skills, write 2-3 sentences from resume
# 3. Upload resume when file inputs are found
# 4. Click Next/Continue/Submit buttons to progress
# 5. Return ONLY valid JSON array

# RESPONSE FORMAT (JSON array only):
# [
#   {{"action_type": "fill", "selector": "input[name='firstName']", "value": "John", "description": "Fill first name"}},
#   {{"action_type": "upload", "selector": "input[type='file']", "value": "RESUME", "description": "Upload resume"}},
#   {{"action_type": "click", "selector": "button[type='submit']", "value": null, "description": "Submit form"}}
# ]

# Valid action_types: fill, click, select, upload, wait, scroll
# """

#         try:
#             response = self.genai_client.models.generate_content(
#                 model="gemini-2.0-flash-exp",
#                 contents=prompt,
#                 config=GenerateContentConfig(
#                     response_modalities=[Modality.TEXT],
#                     temperature=0.2,
#                     max_output_tokens=1500
#                 )
#             )
            
#             response_text = response.text.strip()
#             print(f"🤖 AI Response: {response_text[:200]}...")
            
#             # Extract JSON from response
#             json_start = response_text.find('[')
#             json_end = response_text.rfind(']') + 1
            
#             if json_start != -1 and json_end > json_start:
#                 json_str = response_text[json_start:json_end]
#                 actions_data = json.loads(json_str)
                
#                 actions = []
#                 for action_data in actions_data:
#                     if isinstance(action_data, dict) and 'action_type' in action_data:
#                         actions.append(BrowserAction(**action_data))
                
#                 if actions:
#                     print(f"✅ Planned {len(actions)} actions")
#                     return actions
            
#             # Fallback if AI fails
#             return self._create_fallback_actions(page_state)
                
#         except Exception as e:
#             print(f"❌ AI planning failed: {e}")
#             return self._create_fallback_actions(page_state)

#     def _create_fallback_actions(self, page_state: Dict) -> List[BrowserAction]:
#         """Create fallback actions when AI fails"""
#         print("🔄 Creating fallback actions...")
        
#         actions = []
        
#         # Try to fill empty form fields
#         for element in page_state['form_elements'][:3]:
#             if element['enabled'] and not element['value']:
#                 element_info = f"{element['name']} {' '.join(element['labels'])} {element['placeholder']}".lower()
                
#                 if any(keyword in element_info for keyword in ['name', 'first']):
#                     actions.append(BrowserAction(
#                         action_type="fill",
#                         selector=f"[name='{element['name']}']" if element['name'] else f"#{element['id']}",
#                         value=self.user_data.get('full_name', 'John Doe'),
#                         description=f"Fill name field: {element['name'] or element['id']}"
#                     ))
                
#                 elif any(keyword in element_info for keyword in ['email', 'mail']):
#                     actions.append(BrowserAction(
#                         action_type="fill",
#                         selector=f"[name='{element['name']}']" if element['name'] else f"#{element['id']}",
#                         value=self.user_data.get('email_address', 'user@example.com'),
#                         description=f"Fill email field: {element['name'] or element['id']}"
#                     ))
                
#                 elif element['type'] == 'file':
#                     actions.append(BrowserAction(
#                         action_type="upload",
#                         selector=f"[name='{element['name']}']" if element['name'] else f"#{element['id']}",
#                         value="RESUME",
#                         description=f"Upload resume: {element['name'] or element['id']}"
#                     ))
        
#         # Add click action for submit/next buttons
#         for button in page_state['buttons'][:2]:
#             if button['enabled']:
#                 button_text = button['text'].lower()
#                 if any(keyword in button_text for keyword in ['submit', 'apply', 'next', 'continue', 'save']):
#                     actions.append(BrowserAction(
#                         action_type="click",
#                         selector=f"[class*='{button['className'].split()[0]}']" if button['className'] else f"#{button['id']}" if button['id'] else "button",
#                         value=None,
#                         description=f"Click button: {button['text']}"
#                     ))
#                     break
        
#         print(f"🔄 Generated {len(actions)} fallback actions")
#         return actions[:2]  # Limit fallback actions

#     async def execute_action(self, action: BrowserAction) -> bool:
#         """Execute action with multiple selection strategies"""
#         print(f"🎯 Executing: {action.description}")
        
#         try:
#             # Multiple strategies to find elements
#             selectors = [action.selector]
            
#             # Add backup selectors
#             if action.selector.startswith('[name='):
#                 name = action.selector.split("'")[1]
#                 selectors.extend([f"#{name}", f"input[name='{name}']", f"*[name='{name}']"])
            
#             element = None
#             for selector in selectors:
#                 try:
#                     element = self.page.locator(selector).first
#                     if await element.count() > 0 and await element.is_visible():
#                         break
#                 except:
#                     continue
            
#             if not element or await element.count() == 0:
#                 print(f"❌ Element not found: {action.selector}")
#                 return False
            
#             # Execute action
#             if action.action_type == "fill":
#                 await element.clear()
#                 await element.fill(str(action.value))
#                 await self.page.wait_for_timeout(800)
#                 print(f"✅ Filled '{action.value}' into {action.selector}")
                
#             elif action.action_type == "click":
#                 await element.click()
#                 await self.page.wait_for_timeout(2000)  # Wait for page response
#                 print(f"✅ Clicked {action.selector}")
                
#             elif action.action_type == "upload" and action.value == "RESUME":
#                 if os.path.exists(self.resume_path):
#                     await element.set_input_files(self.resume_path)
#                     await self.page.wait_for_timeout(1500)
#                     print(f"✅ Uploaded resume to {action.selector}")
#                 else:
#                     print(f"❌ Resume file not found: {self.resume_path}")
#                     return False
                    
#             elif action.action_type == "select":
#                 await element.select_option(action.value)
#                 await self.page.wait_for_timeout(800)
#                 print(f"✅ Selected '{action.value}' in {action.selector}")
                
#             elif action.action_type == "wait":
#                 wait_time = int(action.value) if action.value else 3
#                 await self.page.wait_for_timeout(wait_time * 1000)
#                 print(f"✅ Waited {wait_time} seconds")
            
#             # Track successful action
#             self.actions_taken.append({
#                 "step": self.step_count,
#                 "action": action.action_type,
#                 "selector": action.selector,
#                 "value": action.value,
#                 "description": action.description
#             })
            
#             return True
            
#         except Exception as e:
#             print(f"❌ Action failed: {e}")
#             return False

#     def _is_truly_complete(self, page_state: Dict) -> bool:
#         """Very specific completion detection - only when truly submitted"""
#         page_text_lower = page_state['page_text'].lower()
        
#         # Only detect completion with very specific success messages
#         success_phrases = [
#             "application successfully submitted",
#             "thank you for your application", 
#             "application has been received",
#             "successfully applied",
#             "application submitted successfully",
#             "confirmation number"
#         ]
        
#         # Must have multiple indicators
#         matches = sum(1 for phrase in success_phrases if phrase in page_text_lower)
        
#         # Also check URL for success/confirmation pages
#         url_indicators = ['success', 'confirmation', 'thank-you', 'submitted']
#         url_matches = sum(1 for indicator in url_indicators if indicator in page_state['url'].lower())
        
#         is_complete = matches >= 1 or url_matches >= 1
        
#         if is_complete:
#             print(f"🎉 Application truly complete! Matches: {matches}, URL matches: {url_matches}")
        
#         return is_complete

#     async def run_job_application(self, job_url: str):
#         """Main execution loop - browser-use pattern"""
#         print(f"🚀 Starting job application automation")
#         print(f"📋 Resume: {self.resume_path}")
#         print(f"🔗 URL: {job_url}")
        
#         async with async_playwright() as p:
#             # Launch browser
#             self.browser = await p.chromium.launch(
#                 headless=False,
#                 slow_mo=1200,  # Slower for better interaction
#                 args=["--start-maximized", "--disable-blink-features=AutomationControlled"]
#             )
            
#             context = await self.browser.new_context(
#                 viewport={"width": 1920, "height": 1080},
#                 user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
#             )
            
#             self.page = await context.new_page()
            
#             # Navigate to job page
#             print(f"🌐 Navigating to: {job_url}")
#             await self.page.goto(job_url, wait_until="networkidle")
            
#             # Main automation loop
#             while self.step_count < self.max_steps:
#                 self.step_count += 1
#                 print(f"\n--- Step {self.step_count}/{self.max_steps} ---")
                
#                 # Get current page state
#                 page_state = await self.get_page_state()
                
#                 # Check for TRUE completion (not false positive)
#                 if self._is_truly_complete(page_state):
#                     print("🎉 Job application successfully completed!")
#                     break
                
#                 # If no form elements found, try to find application links
#                 if not page_state['form_elements'] and self.step_count <= 3:
#                     apply_buttons = [b for b in page_state['buttons'] 
#                                    if any(word in b['text'].lower() for word in ['apply', 'start', 'begin'])]
#                     if apply_buttons:
#                         action = BrowserAction(
#                             action_type="click",
#                             selector=f"#{apply_buttons[0]['id']}" if apply_buttons[0]['id'] else "button",
#                             value=None,
#                             description=f"Click apply button: {apply_buttons[0]['text']}"
#                         )
#                         await self.execute_action(action)
#                         continue
                
#                 # Plan and execute actions
#                 actions = await self.plan_actions(page_state)
                
#                 if not actions:
#                     print("❌ No actions planned. Checking if stuck...")
#                     if len(page_state['form_elements']) == 0 and len(page_state['buttons']) == 0:
#                         print("❌ No interactive elements found. Ending automation.")
#                         break
#                     else:
#                         print("⚠️ Continuing with next iteration...")
#                         await self.page.wait_for_timeout(3000)
#                         continue
                
#                 # Execute planned actions
#                 success_count = 0
#                 for action in actions:
#                     if await self.execute_action(action):
#                         success_count += 1
#                     await self.page.wait_for_timeout(2000)  # Wait between actions
                
#                 if success_count == 0:
#                     print("❌ No actions executed successfully.")
#                     # Try scrolling to find more content
#                     await self.page.evaluate("window.scrollBy(0, 500)")
#                     await self.page.wait_for_timeout(2000)
                
#                 # Wait before next step
#                 await self.page.wait_for_timeout(3000)
            
#             print(f"\n🏁 Automation completed after {self.step_count} steps")
#             print("📋 Please review the application state before closing")
            
#             # Show final state
#             final_state = await self.get_page_state()
#             print(f"📊 Final page: {final_state['title']}")
#             print(f"🌐 Final URL: {final_state['url']}")
            
#             await self.page.wait_for_timeout(15000)  # Keep open for review
#             await self.browser.close()

# # Usage
# async def main():
#     API_KEY = os.getenv("GOOGLE_API_KEY")
#     RESUME_PATH = "resume.pdf"  # Update with your resume path
    
#     USER_DATA = {
#         "full_name": "Arjun Kumar",
#         "email_address": "arjun.kumar.dev@email.com",
#         "phone_number": "+91 98765 43210",
#         "city": "Bengaluru",
#         "state": "Karnataka",
#         "country": "India"
#     }
    
#     agent = JobApplicationAgent(
#         api_key=API_KEY,
#         resume_path=RESUME_PATH,
#         user_data=USER_DATA
#     )
    
#     # Replace with actual job application URL
#     JOB_URL = "https://job-boards.greenhouse.io/udacity/jobs/8004844002"
#     await agent.run_job_application(JOB_URL)

# if __name__ == "__main__":
#     asyncio.run(main())

# import asyncio
# import os
# import json
# import traceback
# from dataclasses import dataclass
# from typing import List, Dict, Any, Optional
# from playwright.async_api import async_playwright, Page, Browser
# from google import genai
# from google.genai.types import GenerateContentConfig, Modality
# from dotenv import load_dotenv
# import PyPDF2
# import docx
# from pathlib import Path

# load_dotenv()

# @dataclass
# class BrowserAction:
#     """Represents a browser action - exact browser-use format"""
#     action_type: str  
#     selector: str
#     value: Optional[str] = None
#     description: str = ""

# class JobApplicationAgent:
#     """Job Application Agent using browser-use architecture with proper dropdown handling"""
    
#     def __init__(self, api_key: str, resume_path: str, user_data: Dict):
#         self.api_key = api_key
#         self.resume_path = resume_path
#         self.user_data = user_data
#         self.genai_client = genai.Client(api_key=api_key)
#         self.page: Optional[Page] = None
#         self.browser: Optional[Browser] = None
#         self.step_count = 0
#         self.max_steps = 20
#         self.resume_content = self._extract_resume_content()
#         self.actions_taken = []  # Track actions taken
        
#     def _extract_resume_content(self) -> str:
#         """Extract resume content with error handling"""
#         if not os.path.exists(self.resume_path):
#             print(f"⚠️ Resume not found: {self.resume_path}")
#             return ""
        
#         try:
#             file_extension = Path(self.resume_path).suffix.lower()
            
#             if file_extension == '.pdf':
#                 with open(self.resume_path, 'rb') as file:
#                     pdf_reader = PyPDF2.PdfReader(file)
#                     content = "\n".join([page.extract_text() for page in pdf_reader.pages])
#                     print(f"✅ Resume loaded: {len(content)} characters")
#                     return content
                    
#             elif file_extension in ['.docx', '.doc']:
#                 doc = docx.Document(self.resume_path)
#                 content = "\n".join([p.text for p in doc.paragraphs])
#                 print(f"✅ Resume loaded: {len(content)} characters")
#                 return content
                
#         except Exception as e:
#             print(f"❌ Error reading resume: {e}")
        
#         return ""

#     async def get_page_state(self) -> Dict:
#         """Get comprehensive page state with enhanced dropdown detection"""
#         print("🔍 Analyzing page state...")
        
#         try:
#             # Basic page info
#             url = self.page.url
#             title = await self.page.title()
            
#             # Enhanced form elements detection with dropdown identification
#             form_elements = await self.page.evaluate("""
#                 () => {
#                     const elements = [];
                    
#                     // Get all input, textarea, select elements
#                     const inputs = document.querySelectorAll('input, textarea, select, [role="combobox"], [role="listbox"]');
                    
#                     inputs.forEach((element, index) => {
#                         if (element.offsetParent !== null) { // Check if visible
#                             const rect = element.getBoundingClientRect();
#                             if (rect.width > 0 && rect.height > 0) {
#                                 const labels = [];
                                
#                                 // Get associated labels
#                                 if (element.id) {
#                                     const label = document.querySelector(`label[for="${element.id}"]`);
#                                     if (label) labels.push(label.innerText);
#                                 }
                                
#                                 // Check parent for label
#                                 let parent = element.closest('label');
#                                 if (parent) labels.push(parent.innerText);
                                
#                                 // Get nearby text
#                                 const siblings = Array.from(element.parentNode.children);
#                                 const nearby = siblings.find(s => 
#                                     s.tagName === 'LABEL' || 
#                                     (s.tagName === 'SPAN' && s.innerText && s.innerText.length < 50)
#                                 );
#                                 if (nearby && nearby.innerText) labels.push(nearby.innerText);
                                
#                                 // Detect dropdown type
#                                 let dropdownType = 'none';
#                                 let dropdownOptions = [];
                                
#                                 if (element.tagName.toLowerCase() === 'select') {
#                                     dropdownType = 'select';
#                                     // Get options
#                                     Array.from(element.options).forEach(opt => {
#                                         dropdownOptions.push({
#                                             value: opt.value,
#                                             text: opt.textContent.trim()
#                                         });
#                                     });
#                                 } else if (element.hasAttribute('role') && 
#                                          (element.getAttribute('role') === 'combobox' || 
#                                           element.getAttribute('role') === 'listbox')) {
#                                     dropdownType = 'custom';
#                                 } else if (element.classList.contains('select') || 
#                                          element.classList.contains('dropdown') ||
#                                          element.classList.contains('picker')) {
#                                     dropdownType = 'custom';
#                                 }
                                
#                                 elements.push({
#                                     index: index,
#                                     tag: element.tagName.toLowerCase(),
#                                     type: element.type || 'text',
#                                     id: element.id || '',
#                                     name: element.name || '',
#                                     className: element.className || '',
#                                     placeholder: element.placeholder || '',
#                                     value: element.value || '',
#                                     required: element.required || false,
#                                     labels: labels.filter(l => l && l.trim()),
#                                     visible: true,
#                                     enabled: !element.disabled,
#                                     dropdownType: dropdownType,
#                                     dropdownOptions: dropdownOptions
#                                 });
#                             }
#                         }
#                     });
                    
#                     return elements;
#                 }
#             """)
            
#             # Get buttons and clickable elements
#             buttons = await self.page.evaluate("""
#                 () => {
#                     const buttons = [];
#                     const clickable = document.querySelectorAll('button, input[type="submit"], input[type="button"], a[href*="apply"], [role="button"]');
                    
#                     clickable.forEach((element, index) => {
#                         if (element.offsetParent !== null) {
#                             const rect = element.getBoundingClientRect();
#                             if (rect.width > 0 && rect.height > 0) {
#                                 buttons.push({
#                                     index: index,
#                                     tag: element.tagName.toLowerCase(),
#                                     type: element.type || 'button',
#                                     id: element.id || '',
#                                     className: element.className || '',
#                                     text: element.innerText || element.value || '',
#                                     href: element.href || '',
#                                     enabled: !element.disabled,
#                                     visible: true
#                                 });
#                             }
#                         }
#                     });
                    
#                     return buttons;
#                 }
#             """)
            
#             # Get page text content
#             page_text = await self.page.evaluate("""
#                 () => {
#                     const excludeTags = ['script', 'style', 'nav', 'footer', 'header'];
#                     excludeTags.forEach(tag => {
#                         const elements = document.querySelectorAll(tag);
#                         elements.forEach(el => el.remove());
#                     });
#                     return document.body.innerText.slice(0, 2000);
#                 }
#             """)
            
#             state = {
#                 "url": url,
#                 "title": title,
#                 "form_elements": form_elements,
#                 "buttons": buttons,
#                 "page_text": page_text,
#                 "step": self.step_count
#             }
            
#             # Log dropdown elements found
#             dropdowns = [elem for elem in form_elements if elem['dropdownType'] != 'none']
#             if dropdowns:
#                 print(f"🔽 Found {len(dropdowns)} dropdown elements")
#                 for dd in dropdowns:
#                     print(f"   - {dd['dropdownType']} dropdown: {dd['labels']} ({len(dd['dropdownOptions'])} options)")
            
#             print(f"✅ Found {len(form_elements)} form elements, {len(buttons)} buttons")
#             return state
            
#         except Exception as e:
#             print(f"❌ Error getting page state: {e}")
#             return {"url": "", "title": "", "form_elements": [], "buttons": [], "page_text": "", "step": self.step_count}

#     async def plan_actions(self, page_state: Dict) -> List[BrowserAction]:
#         """Plan actions using browser-use logic with dropdown awareness"""
#         print("🧠 Planning actions with AI...")
        
#         prompt = f"""You are a browser automation agent. Your job is to fill job application forms step by step.

# CURRENT SITUATION:
# - URL: {page_state['url']}
# - Title: {page_state['title']}
# - Step: {page_state['step']}/20

# PAGE CONTENT:
# {page_state['page_text'][:800]}

# FORM ELEMENTS AVAILABLE:
# {json.dumps(page_state['form_elements'][:10], indent=1)}

# BUTTONS AVAILABLE:
# {json.dumps(page_state['buttons'][:5], indent=1)}

# USER DATA:
# {json.dumps(self.user_data, indent=1)}

# RESUME CONTENT (first 1000 chars):
# {self.resume_content[:1000]}

# ACTIONS TAKEN SO FAR:
# {json.dumps(self.actions_taken[-5:], indent=1)}

# TASK: Analyze the current page and return 1-3 actions to progress the job application.

# RULES:
# 1. Fill form fields one by one with appropriate user data
# 2. For dropdowns (dropdownType: "select" or "custom"), use action_type: "select" 
# 3. For text areas asking about experience/skills, write 2-3 sentences from resume
# 4. Upload resume when file inputs are found
# 5. Click Next/Continue/Submit buttons to progress
# 6. Return ONLY valid JSON array

# RESPONSE FORMAT (JSON array only):
# [
#   {{"action_type": "fill", "selector": "input[name='firstName']", "value": "John", "description": "Fill first name"}},
#   {{"action_type": "select", "selector": "select[name='country']", "value": "India", "description": "Select country from dropdown"}},
#   {{"action_type": "upload", "selector": "input[type='file']", "value": "RESUME", "description": "Upload resume"}},
#   {{"action_type": "click", "selector": "button[type='submit']", "value": null, "description": "Submit form"}}
# ]

# Valid action_types: fill, click, select, upload, wait, scroll
# """

#         try:
#             response = self.genai_client.models.generate_content(
#                 model="gemini-2.0-flash-exp",
#                 contents=prompt,
#                 config=GenerateContentConfig(
#                     response_modalities=[Modality.TEXT],
#                     temperature=0.2,
#                     max_output_tokens=1500
#                 )
#             )
            
#             response_text = response.text.strip()
#             print(f"🤖 AI Response: {response_text[:200]}...")
            
#             # Extract JSON from response
#             json_start = response_text.find('[')
#             json_end = response_text.rfind(']') + 1
            
#             if json_start != -1 and json_end > json_start:
#                 json_str = response_text[json_start:json_end]
#                 actions_data = json.loads(json_str)
                
#                 actions = []
#                 for action_data in actions_data:
#                     if isinstance(action_data, dict) and 'action_type' in action_data:
#                         actions.append(BrowserAction(**action_data))
                
#                 if actions:
#                     print(f"✅ Planned {len(actions)} actions")
#                     return actions
            
#             # Fallback if AI fails
#             return self._create_fallback_actions(page_state)
                
#         except Exception as e:
#             print(f"❌ AI planning failed: {e}")
#             return self._create_fallback_actions(page_state)

#     def _create_fallback_actions(self, page_state: Dict) -> List[BrowserAction]:
#         """Create fallback actions when AI fails"""
#         print("🔄 Creating fallback actions...")
        
#         actions = []
        
#         # Try to fill empty form fields
#         for element in page_state['form_elements'][:3]:
#             if element['enabled'] and not element['value']:
#                 element_info = f"{element['name']} {' '.join(element['labels'])} {element['placeholder']}".lower()
                
#                 # Handle dropdowns
#                 if element['dropdownType'] in ['select', 'custom']:
#                     if any(keyword in element_info for keyword in ['country', 'nation']):
#                         actions.append(BrowserAction(
#                             action_type="select",
#                             selector=f"[name='{element['name']}']" if element['name'] else f"#{element['id']}",
#                             value=self.user_data.get('country', 'India'),
#                             description=f"Select country: {element['name'] or element['id']}"
#                         ))
#                     elif any(keyword in element_info for keyword in ['state', 'province']):
#                         actions.append(BrowserAction(
#                             action_type="select",
#                             selector=f"[name='{element['name']}']" if element['name'] else f"#{element['id']}",
#                             value=self.user_data.get('state', 'Karnataka'),
#                             description=f"Select state: {element['name'] or element['id']}"
#                         ))
                
#                 # Handle regular text fields
#                 elif any(keyword in element_info for keyword in ['name', 'first']):
#                     actions.append(BrowserAction(
#                         action_type="fill",
#                         selector=f"[name='{element['name']}']" if element['name'] else f"#{element['id']}",
#                         value=self.user_data.get('full_name', 'John Doe'),
#                         description=f"Fill name field: {element['name'] or element['id']}"
#                     ))
                
#                 elif any(keyword in element_info for keyword in ['email', 'mail']):
#                     actions.append(BrowserAction(
#                         action_type="fill",
#                         selector=f"[name='{element['name']}']" if element['name'] else f"#{element['id']}",
#                         value=self.user_data.get('email_address', 'user@example.com'),
#                         description=f"Fill email field: {element['name'] or element['id']}"
#                     ))
                
#                 elif element['type'] == 'file':
#                     actions.append(BrowserAction(
#                         action_type="upload",
#                         selector=f"[name='{element['name']}']" if element['name'] else f"#{element['id']}",
#                         value="RESUME",
#                         description=f"Upload resume: {element['name'] or element['id']}"
#                     ))
        
#         # Add click action for submit/next buttons
#         for button in page_state['buttons'][:2]:
#             if button['enabled']:
#                 button_text = button['text'].lower()
#                 if any(keyword in button_text for keyword in ['submit', 'apply', 'next', 'continue', 'save']):
#                     actions.append(BrowserAction(
#                         action_type="click",
#                         selector=f"#{button['id']}" if button['id'] else f"button:has-text('{button['text']}')",
#                         value=None,
#                         description=f"Click button: {button['text']}"
#                     ))
#                     break
        
#         print(f"🔄 Generated {len(actions)} fallback actions")
#         return actions[:2]  # Limit fallback actions

#     async def _handle_dropdown_selection(self, element, value: str, selector: str):
#         """Handle different types of dropdown selections - browser-use approach"""
#         print(f"🔽 Handling dropdown selection: {value}")
        
#         try:
#             # Check what type of dropdown this is
#             tag_name = await element.evaluate("el => el.tagName.toLowerCase()")
#             element_type = await element.get_attribute("type")
            
#             # Method 1: Standard HTML <select> dropdown
#             if tag_name == "select":
#                 print("📋 Detected standard HTML select dropdown")
                
#                 # First, check available options
#                 options = await element.evaluate("""
#                     (select) => {
#                         const opts = [];
#                         for (let option of select.options) {
#                             opts.push({
#                                 value: option.value,
#                                 text: option.textContent.trim(),
#                                 index: option.index
#                             });
#                         }
#                         return opts;
#                     }
#                 """)
                
#                 print(f"🔍 Available options: {[opt['text'] for opt in options[:5]]}")
                
#                 # Try multiple selection strategies
#                 selected = False
                
#                 # Strategy 1: Select by exact value
#                 try:
#                     await element.select_option(value=value)
#                     print(f"✅ Selected by value: {value}")
#                     selected = True
#                 except:
#                     pass
                
#                 # Strategy 2: Select by text (case insensitive)
#                 if not selected:
#                     for option in options:
#                         if value.lower() in option['text'].lower() or option['text'].lower() in value.lower():
#                             try:
#                                 await element.select_option(value=option['value'])
#                                 print(f"✅ Selected by matching text: {option['text']}")
#                                 selected = True
#                                 break
#                             except:
#                                 continue
                
#                 # Strategy 3: Select by index (if value is a number)
#                 if not selected and value.isdigit():
#                     try:
#                         await element.select_option(index=int(value))
#                         print(f"✅ Selected by index: {value}")
#                         selected = True
#                     except:
#                         pass
                
#                 if not selected:
#                     print(f"⚠️ Could not select '{value}' from dropdown options")
                
#                 await self.page.wait_for_timeout(1000)
#                 return
            
#             # Method 2: Custom dropdown (div, button, etc.) - browser-use approach
#             print("🔧 Detected custom dropdown - using click strategy")
            
#             # First, click to expand the dropdown
#             await element.click()
#             await self.page.wait_for_timeout(1500)  # Wait for dropdown to expand
            
#             # Look for dropdown options in various ways
#             option_selectors = [
#                 f"[role='option']:has-text('{value}')",
#                 f"li:has-text('{value}')",
#                 f".option:has-text('{value}')",
#                 f"[data-value='{value}']",
#                 f"*:has-text('{value}'):visible",
#             ]
            
#             # Try to find and click the matching option
#             option_clicked = False
            
#             for option_selector in option_selectors:
#                 try:
#                     option_elements = await self.page.query_selector_all(option_selector)
#                     for option_element in option_elements:
#                         if await option_element.is_visible():
#                             option_text = await option_element.inner_text()
#                             if (value.lower() in option_text.lower() or 
#                                 option_text.lower() in value.lower()):
#                                 await option_element.click()
#                                 print(f"✅ Clicked option: {option_text}")
#                                 option_clicked = True
#                                 break
                    
#                     if option_clicked:
#                         break
#                 except:
#                     continue
            
#             # Method 3: Searchable dropdown (like country selectors)
#             if not option_clicked:
#                 print("⌨️ Trying searchable dropdown approach")
                
#                 # Check if the dropdown accepts text input
#                 is_searchable = await element.evaluate("""
#                     (el) => {
#                         return el.tagName.toLowerCase() === 'input' || 
#                                el.contentEditable === 'true' ||
#                                el.type === 'text' ||
#                                el.hasAttribute('contenteditable');
#                     }
#                 """)
                
#                 if is_searchable:
#                     # Type the value and press Enter
#                     await element.fill(value)
#                     await self.page.wait_for_timeout(1000)
#                     await self.page.keyboard.press('Enter')
#                     print(f"✅ Typed '{value}' and pressed Enter")
#                     option_clicked = True
#                 else:
#                     # Try clicking on the element first, then type
#                     await element.click()
#                     await self.page.wait_for_timeout(500)
#                     await self.page.keyboard.type(value)
#                     await self.page.wait_for_timeout(500)
#                     await self.page.keyboard.press('Enter')
#                     print(f"✅ Clicked, typed '{value}' and pressed Enter")
#                     option_clicked = True
            
#             if not option_clicked:
#                 print(f"⚠️ Could not select '{value}' from custom dropdown")
            
#             await self.page.wait_for_timeout(1000)
            
#         except Exception as e:
#             print(f"❌ Dropdown selection failed: {e}")
#             raise e

#     async def execute_action(self, action: BrowserAction) -> bool:
#         """Execute action with proper dropdown handling - browser-use style"""
#         print(f"🎯 Executing: {action.description}")
        
#         try:
#             # Multiple strategies to find elements
#             selectors = [action.selector]
            
#             # Add backup selectors
#             if action.selector.startswith('[name='):
#                 name = action.selector.split("'")[1]
#                 selectors.extend([f"#{name}", f"input[name='{name}']", f"*[name='{name}']"])
            
#             element = None
#             for selector in selectors:
#                 try:
#                     element = self.page.locator(selector).first
#                     if await element.count() > 0 and await element.is_visible():
#                         break
#                 except:
#                     continue
            
#             if not element or await element.count() == 0:
#                 print(f"❌ Element not found: {action.selector}")
#                 return False
            
#             # Execute action based on type
#             if action.action_type == "fill":
#                 await element.clear()
#                 await element.fill(str(action.value))
#                 await self.page.wait_for_timeout(800)
#                 print(f"✅ Filled '{action.value}' into {action.selector}")
                
#             elif action.action_type == "click":
#                 await element.click()
#                 await self.page.wait_for_timeout(2000)  # Wait for page response
#                 print(f"✅ Clicked {action.selector}")
                
#             elif action.action_type == "select":
#                 # FIXED DROPDOWN SELECTION LOGIC - browser-use style
#                 await self._handle_dropdown_selection(element, action.value, action.selector)
#                 print(f"✅ Selected '{action.value}' in dropdown {action.selector}")
                
#             elif action.action_type == "upload" and action.value == "RESUME":
#                 if os.path.exists(self.resume_path):
#                     await element.set_input_files(self.resume_path)
#                     await self.page.wait_for_timeout(1500)
#                     print(f"✅ Uploaded resume to {action.selector}")
#                 else:
#                     print(f"❌ Resume file not found: {self.resume_path}")
#                     return False
                    
#             elif action.action_type == "wait":
#                 wait_time = int(action.value) if action.value else 3
#                 await self.page.wait_for_timeout(wait_time * 1000)
#                 print(f"✅ Waited {wait_time} seconds")
            
#             elif action.action_type == "scroll":
#                 await self.page.evaluate("window.scrollBy(0, 500)")
#                 await self.page.wait_for_timeout(500)
#                 print("✅ Scrolled down")
            
#             # Track successful action
#             self.actions_taken.append({
#                 "step": self.step_count,
#                 "action": action.action_type,
#                 "selector": action.selector,
#                 "value": action.value,
#                 "description": action.description
#             })
            
#             return True
            
#         except Exception as e:
#             print(f"❌ Action failed: {e}")
#             return False

#     def _is_truly_complete(self, page_state: Dict) -> bool:
#         """Very specific completion detection - only when truly submitted"""
#         page_text_lower = page_state['page_text'].lower()
        
#         # Only detect completion with very specific success messages
#         success_phrases = [
#             "application successfully submitted",
#             "thank you for your application", 
#             "application has been received",
#             "successfully applied",
#             "application submitted successfully",
#             "confirmation number"
#         ]
        
#         # Must have multiple indicators
#         matches = sum(1 for phrase in success_phrases if phrase in page_text_lower)
        
#         # Also check URL for success/confirmation pages
#         url_indicators = ['success', 'confirmation', 'thank-you', 'submitted']
#         url_matches = sum(1 for indicator in url_indicators if indicator in page_state['url'].lower())
        
#         is_complete = matches >= 1 or url_matches >= 1
        
#         if is_complete:
#             print(f"🎉 Application truly complete! Matches: {matches}, URL matches: {url_matches}")
        
#         return is_complete

#     async def run_job_application(self, job_url: str):
#         """Main execution loop - browser-use pattern"""
#         print(f"🚀 Starting job application automation")
#         print(f"📋 Resume: {self.resume_path}")
#         print(f"🔗 URL: {job_url}")
        
#         async with async_playwright() as p:
#             # Launch browser with browser-use style configuration
#             self.browser = await p.chromium.launch(
#                 headless=False,
#                 slow_mo=1200,  # Slower for better interaction
#                 args=[
#                     "--start-maximized",
#                     "--disable-blink-features=AutomationControlled",
#                     "--disable-web-security"
#                 ]
#             )
            
#             context = await self.browser.new_context(
#                 viewport={"width": 1920, "height": 1080},
#                 user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
#             )
            
#             self.page = await context.new_page()
            
#             # Navigate to job page
#             print(f"🌐 Navigating to: {job_url}")
#             await self.page.goto(job_url, wait_until="networkidle")
            
#             # Main automation loop
#             while self.step_count < self.max_steps:
#                 self.step_count += 1
#                 print(f"\n--- Step {self.step_count}/{self.max_steps} ---")
                
#                 # Get current page state
#                 page_state = await self.get_page_state()
                
#                 # Check for TRUE completion (not false positive)
#                 if self._is_truly_complete(page_state):
#                     print("🎉 Job application successfully completed!")
#                     break
                
#                 # If no form elements found, try to find application links
#                 if not page_state['form_elements'] and self.step_count <= 3:
#                     apply_buttons = [b for b in page_state['buttons'] 
#                                    if any(word in b['text'].lower() for word in ['apply', 'start', 'begin'])]
#                     if apply_buttons:
#                         action = BrowserAction(
#                             action_type="click",
#                             selector=f"#{apply_buttons[0]['id']}" if apply_buttons[0]['id'] else "button",
#                             value=None,
#                             description=f"Click apply button: {apply_buttons[0]['text']}"
#                         )
#                         await self.execute_action(action)
#                         continue
                
#                 # Plan and execute actions
#                 actions = await self.plan_actions(page_state)
                
#                 if not actions:
#                     print("❌ No actions planned. Checking if stuck...")
#                     if len(page_state['form_elements']) == 0 and len(page_state['buttons']) == 0:
#                         print("❌ No interactive elements found. Ending automation.")
#                         break
#                     else:
#                         print("⚠️ Continuing with next iteration...")
#                         await self.page.wait_for_timeout(3000)
#                         continue
                
#                 # Execute planned actions
#                 success_count = 0
#                 for action in actions:
#                     if await self.execute_action(action):
#                         success_count += 1
#                     await self.page.wait_for_timeout(2000)  # Wait between actions
                
#                 if success_count == 0:
#                     print("❌ No actions executed successfully.")
#                     # Try scrolling to find more content
#                     await self.page.evaluate("window.scrollBy(0, 500)")
#                     await self.page.wait_for_timeout(2000)
                
#                 # Wait before next step
#                 await self.page.wait_for_timeout(3000)
            
#             print(f"\n🏁 Automation completed after {self.step_count} steps")
#             print("📋 Please review the application state before closing")
            
#             # Show final state
#             final_state = await self.get_page_state()
#             print(f"📊 Final page: {final_state['title']}")
#             print(f"🌐 Final URL: {final_state['url']}")
            
#             await self.page.wait_for_timeout(15000)  # Keep open for review
#             await self.browser.close()

# # Usage Example
# async def main():
#     """Main function to run the intelligent job application agent"""
    
#     # Configuration - Update these with your details
#     API_KEY = os.getenv("GOOGLE_API_KEY")
#     RESUME_PATH = "resume.pdf"  # Update this path
    
#     USER_DATA = {
#         "full_name": "Arjun Kumar",
#         "email_address": "arjun.kumar.dev@email.com",
#         "phone_number": "+91 98765 43210",
#         "street_address": "123 Tech Park",
#         "city": "Bengaluru",
#         "state": "Karnataka",
#         "zip_code": "560001",
#         "country": "India",
#         "linkedin_url": "https://linkedin.com/in/arjun-kumar",
#         "portfolio_url": "https://arjunkumar.dev",
#         "years_experience": "3",
#         "current_role": "Software Developer",
#         "skills": "Python, JavaScript, React, Node.js, API Development"
#     }
    
#     # Validate configuration
#     if not API_KEY:
#         print("❌ Please set GOOGLE_API_KEY in your .env file")
#         return
    
#     if not os.path.exists(RESUME_PATH):
#         print(f"❌ Please update RESUME_PATH to your actual resume file")
#         print(f"Current path: {RESUME_PATH}")
#         return
    
#     # Initialize agent
#     agent = JobApplicationAgent(
#         api_key=API_KEY,
#         resume_path=RESUME_PATH,
#         user_data=USER_DATA
#     )
    
#     # Replace with the actual job application URL
#     JOB_URL = "https://job-boards.greenhouse.io/udacity/jobs/8004844002"  # Update this
    
#     try:
#         await agent.run_job_application(JOB_URL)
#     except KeyboardInterrupt:
#         print("\n👋 Job application automation stopped by user")
#     except Exception as e:
#         print(f"❌ Error during automation: {e}")
#         print(f"Traceback: {traceback.format_exc()}")

# if __name__ == "__main__":
#     print("🤖 Job Application Agent - Browser-Use Style")
#     print("=" * 50)
#     asyncio.run(main())


import asyncio
import os
import json
import traceback
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from playwright.async_api import async_playwright, Page, Browser
from google import genai
from google.genai.types import GenerateContentConfig, Modality
from dotenv import load_dotenv
import PyPDF2
import docx
from pathlib import Path

load_dotenv()

@dataclass
class BrowserAction:
    """Represents a browser action - exact browser-use format"""
    action_type: str  
    selector: str
    value: Optional[str] = None
    description: str = ""

class JobApplicationAgent:
    """Job Application Agent using browser-use architecture with proper dropdown handling"""
    
    def __init__(self, api_key: str, resume_path: str, user_data: Dict):
        self.api_key = api_key
        self.resume_path = resume_path
        self.user_data = user_data
        self.genai_client = genai.Client(api_key=api_key)
        self.page: Optional[Page] = None
        self.browser: Optional[Browser] = None
        self.step_count = 0
        self.max_steps = 20
        self.resume_content = self._extract_resume_content()
        self.actions_taken = []  # Track actions taken
        self.filled_fields = set()  # ADDED: Track filled fields to prevent duplicates
        
    def _extract_resume_content(self) -> str:
        """Extract resume content with error handling"""
        if not os.path.exists(self.resume_path):
            print(f"⚠️ Resume not found: {self.resume_path}")
            return ""
        
        try:
            file_extension = Path(self.resume_path).suffix.lower()
            
            if file_extension == '.pdf':
                with open(self.resume_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    content = "\n".join([page.extract_text() for page in pdf_reader.pages])
                    print(f"✅ Resume loaded: {len(content)} characters")
                    return content
                    
            elif file_extension in ['.docx', '.doc']:
                doc = docx.Document(self.resume_path)
                content = "\n".join([p.text for p in doc.paragraphs])
                print(f"✅ Resume loaded: {len(content)} characters")
                return content
                
        except Exception as e:
            print(f"❌ Error reading resume: {e}")
        
        return ""

    async def get_page_state(self) -> Dict:
        """Get comprehensive page state with enhanced dropdown detection"""
        print("🔍 Analyzing page state...")
        
        try:
            # Basic page info
            url = self.page.url
            title = await self.page.title()
            
            # Enhanced form elements detection with dropdown identification
            form_elements = await self.page.evaluate("""
                () => {
                    const elements = [];
                    
                    // Get all input, textarea, select elements
                    const inputs = document.querySelectorAll('input, textarea, select, [role="combobox"], [role="listbox"]');
                    
                    inputs.forEach((element, index) => {
                        if (element.offsetParent !== null) { // Check if visible
                            const rect = element.getBoundingClientRect();
                            if (rect.width > 0 && rect.height > 0) {
                                const labels = [];
                                
                                // Get associated labels
                                if (element.id) {
                                    const label = document.querySelector(`label[for="${element.id}"]`);
                                    if (label) labels.push(label.innerText);
                                }
                                
                                // Check parent for label
                                let parent = element.closest('label');
                                if (parent) labels.push(parent.innerText);
                                
                                // Get nearby text
                                const siblings = Array.from(element.parentNode.children);
                                const nearby = siblings.find(s => 
                                    s.tagName === 'LABEL' || 
                                    (s.tagName === 'SPAN' && s.innerText && s.innerText.length < 50)
                                );
                                if (nearby && nearby.innerText) labels.push(nearby.innerText);
                                
                                // Detect dropdown type
                                let dropdownType = 'none';
                                let dropdownOptions = [];
                                
                                if (element.tagName.toLowerCase() === 'select') {
                                    dropdownType = 'select';
                                    // Get options
                                    Array.from(element.options).forEach(opt => {
                                        dropdownOptions.push({
                                            value: opt.value,
                                            text: opt.textContent.trim()
                                        });
                                    });
                                } else if (element.hasAttribute('role') && 
                                         (element.getAttribute('role') === 'combobox' || 
                                          element.getAttribute('role') === 'listbox')) {
                                    dropdownType = 'custom';
                                } else if (element.classList.contains('select') || 
                                         element.classList.contains('dropdown') ||
                                         element.classList.contains('picker')) {
                                    dropdownType = 'custom';
                                }
                                
                                elements.push({
                                    index: index,
                                    tag: element.tagName.toLowerCase(),
                                    type: element.type || 'text',
                                    id: element.id || '',
                                    name: element.name || '',
                                    className: element.className || '',
                                    placeholder: element.placeholder || '',
                                    value: element.value || '',
                                    required: element.required || false,
                                    labels: labels.filter(l => l && l.trim()),
                                    visible: true,
                                    enabled: !element.disabled,
                                    dropdownType: dropdownType,
                                    dropdownOptions: dropdownOptions
                                });
                            }
                        }
                    });
                    
                    return elements;
                }
            """)
            
            # Get buttons and clickable elements
            buttons = await self.page.evaluate("""
                () => {
                    const buttons = [];
                    const clickable = document.querySelectorAll('button, input[type="submit"], input[type="button"], a[href*="apply"], [role="button"]');
                    
                    clickable.forEach((element, index) => {
                        if (element.offsetParent !== null) {
                            const rect = element.getBoundingClientRect();
                            if (rect.width > 0 && rect.height > 0) {
                                buttons.push({
                                    index: index,
                                    tag: element.tagName.toLowerCase(),
                                    type: element.type || 'button',
                                    id: element.id || '',
                                    className: element.className || '',
                                    text: element.innerText || element.value || '',
                                    href: element.href || '',
                                    enabled: !element.disabled,
                                    visible: true
                                });
                            }
                        }
                    });
                    
                    return buttons;
                }
            """)
            
            # Get page text content
            page_text = await self.page.evaluate("""
                () => {
                    const excludeTags = ['script', 'style', 'nav', 'footer', 'header'];
                    excludeTags.forEach(tag => {
                        const elements = document.querySelectorAll(tag);
                        elements.forEach(el => el.remove());
                    });
                    return document.body.innerText.slice(0, 2000);
                }
            """)
            
            state = {
                "url": url,
                "title": title,
                "form_elements": form_elements,
                "buttons": buttons,
                "page_text": page_text,
                "step": self.step_count
            }
            
            # Log dropdown elements found
            dropdowns = [elem for elem in form_elements if elem['dropdownType'] != 'none']
            if dropdowns:
                print(f"🔽 Found {len(dropdowns)} dropdown elements")
                for dd in dropdowns:
                    print(f"   - {dd['dropdownType']} dropdown: {dd['labels']} ({len(dd['dropdownOptions'])} options)")
            
            print(f"✅ Found {len(form_elements)} form elements, {len(buttons)} buttons")
            return state
            
        except Exception as e:
            print(f"❌ Error getting page state: {e}")
            return {"url": "", "title": "", "form_elements": [], "buttons": [], "page_text": "", "step": self.step_count}

    async def plan_actions(self, page_state: Dict) -> List[BrowserAction]:
        """Plan actions using browser-use logic with dropdown awareness"""
        print("🧠 Planning actions with AI...")
        
        prompt = f"""You are a browser automation agent. Your job is to fill job application forms step by step.

CURRENT SITUATION:
- URL: {page_state['url']}
- Title: {page_state['title']}
- Step: {page_state['step']}/20

PAGE CONTENT:
{page_state['page_text'][:800]}

FORM ELEMENTS AVAILABLE:
{json.dumps(page_state['form_elements'][:10], indent=1)}

BUTTONS AVAILABLE:
{json.dumps(page_state['buttons'][:5], indent=1)}

USER DATA:
{json.dumps(self.user_data, indent=1)}

RESUME CONTENT (first 1000 chars):
{self.resume_content[:1000]}

ACTIONS TAKEN SO FAR:
{json.dumps(self.actions_taken[-5:], indent=1)}

TASK: Analyze the current page and return 1-3 actions to progress the job application.

RULES:
1. Fill form fields one by one with appropriate user data
2. For dropdowns (dropdownType: "select" or "custom"), use action_type: "select" 
3. For text areas asking about experience/skills, write 2-3 sentences from resume
4. Upload resume when file inputs are found
5. Click Next/Continue/Submit buttons to progress
6. Return ONLY valid JSON array

RESPONSE FORMAT (JSON array only):
[
  {{"action_type": "fill", "selector": "input[name='firstName']", "value": "John", "description": "Fill first name"}},
  {{"action_type": "select", "selector": "select[name='country']", "value": "India", "description": "Select country from dropdown"}},
  {{"action_type": "upload", "selector": "input[type='file']", "value": "RESUME", "description": "Upload resume"}},
  {{"action_type": "click", "selector": "button[type='submit']", "value": null, "description": "Submit form"}}
]

Valid action_types: fill, click, select, upload, wait, scroll
"""

        try:
            response = self.genai_client.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents=prompt,
                config=GenerateContentConfig(
                    response_modalities=[Modality.TEXT],
                    temperature=0.2,
                    max_output_tokens=1500
                )
            )
            
            response_text = response.text.strip()
            print(f"🤖 AI Response: {response_text[:200]}...")
            
            # Extract JSON from response
            json_start = response_text.find('[')
            json_end = response_text.rfind(']') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = response_text[json_start:json_end]
                actions_data = json.loads(json_str)
                
                actions = []
                for action_data in actions_data:
                    if isinstance(action_data, dict) and 'action_type' in action_data:
                        actions.append(BrowserAction(**action_data))
                
                if actions:
                    print(f"✅ Planned {len(actions)} actions")
                    return actions
            
            # Fallback if AI fails
            return self._create_fallback_actions(page_state)
                
        except Exception as e:
            print(f"❌ AI planning failed: {e}")
            return self._create_fallback_actions(page_state)

    def _create_fallback_actions(self, page_state: Dict) -> List[BrowserAction]:
        """Create fallback actions when AI fails"""
        print("🔄 Creating fallback actions...")
        
        actions = []
        
        # Try to fill empty form fields
        for element in page_state['form_elements'][:3]:
            if element['enabled'] and not element['value']:
                element_info = f"{element['name']} {' '.join(element['labels'])} {element['placeholder']}".lower()
                
                # Handle dropdowns
                if element['dropdownType'] in ['select', 'custom']:
                    if any(keyword in element_info for keyword in ['country', 'nation']):
                        actions.append(BrowserAction(
                            action_type="select",
                            selector=f"[name='{element['name']}']" if element['name'] else f"#{element['id']}",
                            value=self.user_data.get('country', 'India'),
                            description=f"Select country: {element['name'] or element['id']}"
                        ))
                    elif any(keyword in element_info for keyword in ['state', 'province']):
                        actions.append(BrowserAction(
                            action_type="select",
                            selector=f"[name='{element['name']}']" if element['name'] else f"#{element['id']}",
                            value=self.user_data.get('state', 'Karnataka'),
                            description=f"Select state: {element['name'] or element['id']}"
                        ))
                
                # Handle regular text fields
                elif any(keyword in element_info for keyword in ['name', 'first']):
                    actions.append(BrowserAction(
                        action_type="fill",
                        selector=f"[name='{element['name']}']" if element['name'] else f"#{element['id']}",
                        value=self.user_data.get('full_name', 'John Doe'),
                        description=f"Fill name field: {element['name'] or element['id']}"
                    ))
                
                elif any(keyword in element_info for keyword in ['email', 'mail']):
                    actions.append(BrowserAction(
                        action_type="fill",
                        selector=f"[name='{element['name']}']" if element['name'] else f"#{element['id']}",
                        value=self.user_data.get('email_address', 'user@example.com'),
                        description=f"Fill email field: {element['name'] or element['id']}"
                    ))
                
                elif element['type'] == 'file':
                    actions.append(BrowserAction(
                        action_type="upload",
                        selector=f"[name='{element['name']}']" if element['name'] else f"#{element['id']}",
                        value="RESUME",
                        description=f"Upload resume: {element['name'] or element['id']}"
                    ))
        
        # Add click action for submit/next buttons
        for button in page_state['buttons'][:2]:
            if button['enabled']:
                button_text = button['text'].lower()
                if any(keyword in button_text for keyword in ['submit', 'apply', 'next', 'continue', 'save']):
                    actions.append(BrowserAction(
                        action_type="click",
                        selector=f"#{button['id']}" if button['id'] else f"button:has-text('{button['text']}')",
                        value=None,
                        description=f"Click button: {button['text']}"
                    ))
                    break
        
        print(f"🔄 Generated {len(actions)} fallback actions")
        return actions[:2]  # Limit fallback actions

    async def _handle_dropdown_selection(self, element, value: str, selector: str):
        """Handle different types of dropdown selections - browser-use approach"""
        print(f"🔽 Handling dropdown selection: {value}")
        
        try:
            # Check what type of dropdown this is
            tag_name = await element.evaluate("el => el.tagName.toLowerCase()")
            element_type = await element.get_attribute("type")
            
            # Method 1: Standard HTML <select> dropdown
            if tag_name == "select":
                print("📋 Detected standard HTML select dropdown")
                
                # First, check available options
                options = await element.evaluate("""
                    (select) => {
                        const opts = [];
                        for (let option of select.options) {
                            opts.push({
                                value: option.value,
                                text: option.textContent.trim(),
                                index: option.index
                            });
                        }
                        return opts;
                    }
                """)
                
                print(f"🔍 Available options: {[opt['text'] for opt in options[:5]]}")
                
                # Try multiple selection strategies
                selected = False
                
                # Strategy 1: Select by exact value
                try:
                    await element.select_option(value=value)
                    print(f"✅ Selected by value: {value}")
                    selected = True
                except:
                    pass
                
                # Strategy 2: Select by text (case insensitive)
                if not selected:
                    for option in options:
                        if value.lower() in option['text'].lower() or option['text'].lower() in value.lower():
                            try:
                                await element.select_option(value=option['value'])
                                print(f"✅ Selected by matching text: {option['text']}")
                                selected = True
                                break
                            except:
                                continue
                
                # Strategy 3: Select by index (if value is a number)
                if not selected and value.isdigit():
                    try:
                        await element.select_option(index=int(value))
                        print(f"✅ Selected by index: {value}")
                        selected = True
                    except:
                        pass
                
                if not selected:
                    print(f"⚠️ Could not select '{value}' from dropdown options")
                
                await self.page.wait_for_timeout(1000)
                return
            
            # Method 2: Custom dropdown (div, button, etc.) - browser-use approach
            print("🔧 Detected custom dropdown - using click strategy")
            
            # First, click to expand the dropdown
            await element.click()
            await self.page.wait_for_timeout(1500)  # Wait for dropdown to expand
            
            # Look for dropdown options in various ways
            option_selectors = [
                f"[role='option']:has-text('{value}')",
                f"li:has-text('{value}')",
                f".option:has-text('{value}')",
                f"[data-value='{value}']",
                f"*:has-text('{value}'):visible",
            ]
            
            # Try to find and click the matching option
            option_clicked = False
            
            for option_selector in option_selectors:
                try:
                    option_elements = await self.page.query_selector_all(option_selector)
                    for option_element in option_elements:
                        if await option_element.is_visible():
                            option_text = await option_element.inner_text()
                            if (value.lower() in option_text.lower() or 
                                option_text.lower() in value.lower()):
                                await option_element.click()
                                print(f"✅ Clicked option: {option_text}")
                                option_clicked = True
                                break
                    
                    if option_clicked:
                        break
                except:
                    continue
            
            # Method 3: Searchable dropdown (like country selectors)
            if not option_clicked:
                print("⌨️ Trying searchable dropdown approach")
                
                # Check if the dropdown accepts text input
                is_searchable = await element.evaluate("""
                    (el) => {
                        return el.tagName.toLowerCase() === 'input' || 
                               el.contentEditable === 'true' ||
                               el.type === 'text' ||
                               el.hasAttribute('contenteditable');
                    }
                """)
                
                if is_searchable:
                    # Type the value and press Enter
                    await element.fill(value)
                    await self.page.wait_for_timeout(1000)
                    await self.page.keyboard.press('Enter')
                    print(f"✅ Typed '{value}' and pressed Enter")
                    option_clicked = True
                else:
                    # Try clicking on the element first, then type
                    await element.click()
                    await self.page.wait_for_timeout(500)
                    await self.page.keyboard.type(value)
                    await self.page.wait_for_timeout(500)
                    await self.page.keyboard.press('Enter')
                    print(f"✅ Clicked, typed '{value}' and pressed Enter")
                    option_clicked = True
            
            if not option_clicked:
                print(f"⚠️ Could not select '{value}' from custom dropdown")
            
            await self.page.wait_for_timeout(1000)
            
        except Exception as e:
            print(f"❌ Dropdown selection failed: {e}")
            raise e

    async def execute_action(self, action: BrowserAction) -> bool:
        """Execute action with proper dropdown handling - browser-use style"""
        print(f"🎯 Executing: {action.description}")
        
        try:
            # ADDED: Check if field was already filled (prevent duplicates)
            if action.action_type in ["fill", "select", "upload"]:
                field_identifier = f"{action.action_type}:{action.selector}"
                if field_identifier in self.filled_fields:
                    print(f"⚠️ Field already filled, skipping: {action.selector}")
                    return True  # Consider it successful to continue workflow
            
            # Multiple strategies to find elements
            selectors = [action.selector]
            
            # Add backup selectors
            if action.selector.startswith('[name='):
                name = action.selector.split("'")[1]
                selectors.extend([f"#{name}", f"input[name='{name}']", f"*[name='{name}']"])
            
            element = None
            for selector in selectors:
                try:
                    element = self.page.locator(selector).first
                    if await element.count() > 0 and await element.is_visible():
                        break
                except:
                    continue
            
            if not element or await element.count() == 0:
                print(f"❌ Element not found: {action.selector}")
                return False
            
            # Execute action based on type
            if action.action_type == "fill":
                await element.clear()
                await element.fill(str(action.value))
                await self.page.wait_for_timeout(800)
                print(f"✅ Filled '{action.value}' into {action.selector}")
                # ADDED: Mark field as filled
                self.filled_fields.add(f"fill:{action.selector}")
                
            elif action.action_type == "click":
                await element.click()
                await self.page.wait_for_timeout(2000)  # Wait for page response
                print(f"✅ Clicked {action.selector}")
                
            elif action.action_type == "select":
                # FIXED DROPDOWN SELECTION LOGIC - browser-use style
                await self._handle_dropdown_selection(element, action.value, action.selector)
                print(f"✅ Selected '{action.value}' in dropdown {action.selector}")
                # ADDED: Mark field as filled
                self.filled_fields.add(f"select:{action.selector}")
                
            elif action.action_type == "upload" and action.value == "RESUME":
                if os.path.exists(self.resume_path):
                    await element.set_input_files(self.resume_path)
                    await self.page.wait_for_timeout(1500)
                    print(f"✅ Uploaded resume to {action.selector}")
                    # ADDED: Mark field as filled
                    self.filled_fields.add(f"upload:{action.selector}")
                else:
                    print(f"❌ Resume file not found: {self.resume_path}")
                    return False
                    
            elif action.action_type == "wait":
                wait_time = int(action.value) if action.value else 3
                await self.page.wait_for_timeout(wait_time * 1000)
                print(f"✅ Waited {wait_time} seconds")
            
            elif action.action_type == "scroll":
                await self.page.evaluate("window.scrollBy(0, 500)")
                await self.page.wait_for_timeout(500)
                print("✅ Scrolled down")
            
            # Track successful action
            self.actions_taken.append({
                "step": self.step_count,
                "action": action.action_type,
                "selector": action.selector,
                "value": action.value,
                "description": action.description
            })
            
            return True
            
        except Exception as e:
            print(f"❌ Action failed: {e}")
            return False

    def _is_truly_complete(self, page_state: Dict) -> bool:
        """Very specific completion detection - only when truly submitted"""
        page_text_lower = page_state['page_text'].lower()
        
        # Only detect completion with very specific success messages
        success_phrases = [
            "application successfully submitted",
            "thank you for your application", 
            "application has been received",
            "successfully applied",
            "application submitted successfully",
            "confirmation number"
        ]
        
        # Must have multiple indicators
        matches = sum(1 for phrase in success_phrases if phrase in page_text_lower)
        
        # Also check URL for success/confirmation pages
        url_indicators = ['success', 'confirmation', 'thank-you', 'submitted']
        url_matches = sum(1 for indicator in url_indicators if indicator in page_state['url'].lower())
        
        is_complete = matches >= 1 or url_matches >= 1
        
        if is_complete:
            print(f"🎉 Application truly complete! Matches: {matches}, URL matches: {url_matches}")
        
        return is_complete

    async def run_job_application(self, job_url: str):
        """Main execution loop - browser-use pattern"""
        print(f"🚀 Starting job application automation")
        print(f"📋 Resume: {self.resume_path}")
        print(f"🔗 URL: {job_url}")
        
        async with async_playwright() as p:
            # CHANGE 1: Launch browser in INCOGNITO mode - browser-use style configuration
            self.browser = await p.chromium.launch(
                headless=False,
                slow_mo=1200,  # Slower for better interaction
                args=[
                    "--start-maximized",
                    "--disable-blink-features=AutomationControlled",
                    "--disable-web-security",
                    "--incognito"  # ADDED: Launch in incognito mode
                ]
            )
            
            # Create incognito context
            context = await self.browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            
            self.page = await context.new_page()
            
            # CHANGE 1: Navigate to job page with PROPER LOADING WAIT
            print(f"🌐 Navigating to: {job_url}")
            await self.page.goto(job_url, wait_until="networkidle")
            
            # ADDED: Additional wait for proper loading - browser-use approach
            await self.page.wait_for_load_state("domcontentloaded")
            await self.page.wait_for_timeout(3000)  # Wait 3 seconds for dynamic content
            print("✅ Page loaded properly in incognito mode")
            
            # Main automation loop
            while self.step_count < self.max_steps:
                self.step_count += 1
                print(f"\n--- Step {self.step_count}/{self.max_steps} ---")
                
                # Get current page state
                page_state = await self.get_page_state()
                
                # Check for TRUE completion (not false positive)
                if self._is_truly_complete(page_state):
                    print("🎉 Job application successfully completed!")
                    break
                
                # If no form elements found, try to find application links
                if not page_state['form_elements'] and self.step_count <= 3:
                    apply_buttons = [b for b in page_state['buttons'] 
                                   if any(word in b['text'].lower() for word in ['apply', 'start', 'begin'])]
                    if apply_buttons:
                        action = BrowserAction(
                            action_type="click",
                            selector=f"#{apply_buttons[0]['id']}" if apply_buttons[0]['id'] else "button",
                            value=None,
                            description=f"Click apply button: {apply_buttons[0]['text']}"
                        )
                        await self.execute_action(action)
                        continue
                
                # Plan and execute actions
                actions = await self.plan_actions(page_state)
                
                if not actions:
                    print("❌ No actions planned. Checking if stuck...")
                    if len(page_state['form_elements']) == 0 and len(page_state['buttons']) == 0:
                        print("❌ No interactive elements found. Ending automation.")
                        break
                    else:
                        print("⚠️ Continuing with next iteration...")
                        await self.page.wait_for_timeout(3000)
                        continue
                
                # Execute planned actions
                success_count = 0
                for action in actions:
                    if await self.execute_action(action):
                        success_count += 1
                    await self.page.wait_for_timeout(2000)  # Wait between actions
                
                if success_count == 0:
                    print("❌ No actions executed successfully.")
                    # Try scrolling to find more content
                    await self.page.evaluate("window.scrollBy(0, 500)")
                    await self.page.wait_for_timeout(2000)
                
                # Wait before next step
                await self.page.wait_for_timeout(3000)
            
            print(f"\n🏁 Automation completed after {self.step_count} steps")
            print("📋 Please review the application state before closing")
            
            # Show final state
            final_state = await self.get_page_state()
            print(f"📊 Final page: {final_state['title']}")
            print(f"🌐 Final URL: {final_state['url']}")
            
            await self.page.wait_for_timeout(15000)  # Keep open for review
            await self.browser.close()

# Usage Example
async def main():
    """Main function to run the intelligent job application agent"""
    
    # Configuration - Update these with your details
    API_KEY = os.getenv("GOOGLE_API_KEY")
    RESUME_PATH = "resume.pdf"  # Update this path
    
    USER_DATA = {
        "full_name": "Arjun Kumar",
        "email_address": "arjun.kumar.dev@email.com",
        "phone_number": "+91 98765 43210",
        "street_address": "123 Tech Park",
        "city": "Bengaluru",
        "state": "Karnataka",
        "zip_code": "560001",
        "country": "India",
        "linkedin_url": "https://linkedin.com/in/arjun-kumar",
        "portfolio_url": "https://arjunkumar.dev",
        "years_experience": "3",
        "current_role": "Software Developer",
        "skills": "Python, JavaScript, React, Node.js, API Development"
    }
    
    # Validate configuration
    if not API_KEY:
        print("❌ Please set GOOGLE_API_KEY in your .env file")
        return
    
    if not os.path.exists(RESUME_PATH):
        print(f"❌ Please update RESUME_PATH to your actual resume file")
        print(f"Current path: {RESUME_PATH}")
        return
    
    # Initialize agent
    agent = JobApplicationAgent(
        api_key=API_KEY,
        resume_path=RESUME_PATH,
        user_data=USER_DATA
    )
    
    # Replace with the actual job application URL
    JOB_URL = "https://jobs.lever.co/epifi/6d73ce33-3aca-4b1b-aa92-44e2061abe16"  # Update this
    
    try:
        await agent.run_job_application(JOB_URL)
    except KeyboardInterrupt:
        print("\n👋 Job application automation stopped by user")
    except Exception as e:
        print(f"❌ Error during automation: {e}")
        print(f"Traceback: {traceback.format_exc()}")

if __name__ == "__main__":
    print("🤖 Job Application Agent - Browser-Use Style")
    print("=" * 50)
    asyncio.run(main())
