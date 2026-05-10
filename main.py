from utils_form import extract_form_elements
from utils_genai import classify_elements
from utils import save_to_csv

def post_process_classifications(structured):
    # Map specific fields based on known patterns
    field_mappings = {
        "71a7436d-976f-4428-94f1-c9ce0bbbb799": "Phone",
        "aa95f5dd-db42-4913-8b8d-14a7026add26": "LinkedIn Profile",
        "d24e761f-3a52-4b87-bc98-35f4b56cd93a": "Recent Employer",
        "affa49e0-ac13-4980-b839-086d873eb16d": "Work Eligibility",
        "6d89ae5b-1aa4-40a2-86f9-b1f34ce3cb13": "Visa Sponsorship",
        "2573cd57-95a0-42f7-9a12-49cc33af38db": "Source of Opportunity",
        "55279a53-3b5f-4b13-9df4-9e96e676de2a": "Privacy Policy Acknowledgement"
    }

    for item in structured:
        # Apply known field mappings
        if item.get('name') in field_mappings:
            item['label'] = field_mappings[item['name']]
        
        # Force specific types based on context
        if "compensation expectations" in item['label'].lower():
            item['type'] = "text"
            item['notes'] = "Include currency"
            
        if "sigma" in item['label'].lower():
            item['type'] = "select"
            item['options'] = ["Beginner", "Intermediate", "Advanced"]

    return structured

if __name__ == "__main__":
    # url = 'https://jobs.ashbyhq.com/atlan/bc2d3b7c-d21d-463a-b400-ca1c83b893cb/application?utm_source=LinkedInJobBoard'
    url = 'https://www.comeet.com/jobs/monday/41.00B/data-analyst/6E.15B'
    raw_elements = extract_form_elements(url)
    structured = classify_elements(raw_elements)
    # processed = post_process_classifications(structured)
    save_to_csv(structured, "form_fields.csv")
    print("✅ Analysis complete. Results saved to form_elements.csv")