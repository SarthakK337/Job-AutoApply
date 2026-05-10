import json
import os
import time
from dotenv import load_dotenv

# from google import genai
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
# client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))


model = genai.GenerativeModel("gemini-2.0-flash")
# response = model.generate_content("Tell me a joke")
# print(response.text)


def classify_elements(extracted, retries=2):
    details = "\n".join(
        f"- tag: {e['tag']}, type: {e['type']}, class: {e['class']}, "
        f"label: {e['label']}, name: {e['name']}, options: {e['options']}, "
        f"xpath: {e['xpath']}, role: {e['role']}"
        for e in extracted
    )

    prompt = (
        "SPECIAL CONTEXT: This is a job application form for Atlan's Senior Data Analyst position. "
        "Key fields to recognize:\n"
        "1. Custom dropdown for 'How did you learn about this opportunity?' with options: Company Website, LinkedIn, etc.\n"
        "2. Yes/No toggles for work eligibility and visa questions\n"
        "3. File uploads for resume and cover letter\n"
        "4. AI-related questions about projects and tools\n\n"
        "Analyze these elements and classify:\n" + details + "\n\n"
        "Respond with JSON array containing:\n"
        "- label: Clear field purpose (e.g., 'Full Name', 'Visa Sponsorship')\n"
        "- type: One of [text, file, select, radio, checkbox, button, longtext]\n"
        "- options: For selects/radios (e.g., ['Yes', 'No'])\n"
        "- xpath: Element's XPath\n"
        "Important patterns:\n"
        "- Elements with 'ValueSelectField' in class are dropdowns\n"
        "- Elements with 'BooleanField' in class are yes/no\n"
        "- Buttons with 'Upload' text are file inputs\n"
        "- Textareas with 'rows=4' are longtext\n"
    )

    # ... rest of the function remains same ...
    # prompt = (
    #     "Given the following form elements, identify:\n"
    #     "  1. All input fields asking for user info (e.g., name, phone, email, experience).\n"
    #     "  2. File upload fields.\n"
    #     "  3. Dropdowns and their options.\n"
    #     "  4. Yes/No or acknowledge checkboxes/radios.\n"
    #     "  5. Important buttons (e.g., Submit, Next).\n\n"
    #     "**Respond ONLY with a JSON array**; each item should have:\n"
    #     "  - label: short description\n"
    #     "  - type: one of [text, file, select, radio, checkbox, button]\n"
    #     "  - options: array of option labels (empty if N/A)\n"
    #     "  - xpath: element XPath\n\n"
    #     "Elements:\n" + details
    # )

    # prompt = (
    #     "Elements:\n" + details + "\n"
    #     "Analyze the Elements given above. These are extracted from a job application form. From this information, please identify:\n"
    #     "  1. All input fields asking for user info (e.g., name, phone, email, experience).\n"
    #     "  2. File upload fields.\n"
    #     "  3. Dropdowns and their options.\n"
    #     "  4. Yes/No or acknowledge checkboxes/radios.\n"
    #     "  5. Important buttons (e.g., Submit, Next).\n\n"
    #     "**Respond ONLY with a JSON array**; Based on info analyzed above, prepare and give following information :\n"
    #     "  - Input label: short description\n"
    #     "  - type of input: one of [text, file, select, radio, checkbox, button]\n"
    #     "  - options provided: array of option labels, in case of choice of options provided to be selected in the input (empty if N/A)\n"
    #     "  - xpath: element XPath\n\n"
    #     " The values in the output columns should contain meaningful values in the context of a job application form \n."
    #     " Avoid filling junk values (for example: 'affa49e0-ac13-4980-b839-086d873eb16d') in any filed which does not comply with the given context of a job application "
        
    # )

    for i in range(retries + 1):
        # resp = client.models.generate_content(
        #     model="gemini-2.0-flash",
        #     contents=prompt
        # ).text.strip()

        resp = model.generate_content(
            contents=prompt
        ).text.strip()

        # try direct parse
        try:
            return json.loads(resp)
        except json.JSONDecodeError:
            # try slicing out first [...last]
            start = resp.find("[")
            end = resp.rfind("]") + 1
            if start != -1 and end != -1:
                try:
                    return json.loads(resp[start:end])
                except json.JSONDecodeError:
                    pass
        print(f"[Parse attempt {i+1} failed]\nRaw response:\n{resp}\n")
        time.sleep(1)

    raise RuntimeError("Could not parse JSON from model response.")