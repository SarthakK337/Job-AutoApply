import json
import os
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
    # Build prompt with all details
    details = "\n".join(
        f"- tag: {e['tag']}, type: {e['type']}, label: \"{e['label']}\", name: \"{e['name']}\", options: {e['options']}, xpath: {e['xpath']}"
        for e in extracted
    )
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

    prompt = (
        "Elements:\n" + details + "\n"
        "Analyze the Elements given above. These are extracted from a job application form. From this information, please identify:\n"
        "  1. All input fields asking for user info (e.g., name, phone, email, experience).\n"
        "  2. File upload fields.\n"
        "  3. Dropdowns and their options.\n"
        "  4. Yes/No or acknowledge checkboxes/radios.\n"
        "  5. Important buttons (e.g., Submit, Next).\n\n"
        "**Respond ONLY with a JSON array**; Based on info analyzed above, prepare and give following information :\n"
        "  - Input label: short description\n"
        "  - type of input: one of [text, file, select, radio, checkbox, button]\n"
        "  - options provided: array of option labels, in case of choice of options provided to be selected in the input (empty if N/A)\n"
        "  - xpath: element XPath\n\n"
        " The values in the output columns should contain meaningful values in the context of a job application form \n."
        " Avoid filling junk values (for example: 'affa49e0-ac13-4980-b839-086d873eb16d') in any filed which does not comply with the given context of a job application "
        
    )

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