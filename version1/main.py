from utils_form import extract_form_elements
from utils_genai import classify_elements
from utils import save_to_csv

if __name__ == "__main__":
    # url = input("Enter form URL: ").strip()
    url = 'https://jobs.ashbyhq.com/atlan/bc2d3b7c-d21d-463a-b400-ca1c83b893cb/application?utm_source=LinkedInJobBoard'.strip()

    raw_elements = extract_form_elements(url)

    structured = classify_elements(raw_elements)

    save_to_csv(structured)

    print("✅ Analysis complete. Results saved to form_elements.csv")