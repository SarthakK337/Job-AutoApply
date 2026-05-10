import logging
import csv
from linkedin_jobs_scraper import LinkedinScraper
from linkedin_jobs_scraper.events import Events, EventData
from linkedin_jobs_scraper.query import Query, QueryOptions
from linkedin_jobs_scraper.filters import TimeFilters, ExperienceLevelFilters

# --- Configuration ---
# Set up logging to see the scraper's progress
logging.basicConfig(level=logging.INFO)

# Define the job titles and European countries to search
JOB_TITLES = ["Data Analyst", "Business Analyst", "Product Analyst"]
LOCATIONS = ["Germany", "Netherlands", "France", "Spain", "Ireland", "Sweden"]

# --- File Handling ---
# Prepare a CSV file to store the results
output_filename = "linkedin_visa_sponsorship_jobs.csv"
csv_header = [
    "job_id", "title", "company", "place", "date", "link", "apply_link", "description"
]

with open(output_filename, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(csv_header)

# --- Event Handlers ---
# This function will be called for each job successfully scraped
def on_data(data: EventData):
    """Save scraped job data to the CSV file."""
    # Check for visa sponsorship keywords in the job description
    description_lower = data.description.lower()
    if "visa" in description_lower or "sponsorship" in description_lower:
        with open(output_filename, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([
                data.job_id,
                data.title,
                data.company,
                data.place,
                data.date,
                data.link,
                data.apply_link,
                data.description.strip()
            ])
        print(f"[VISA SPONSORSHIP FOUND] Saved job: {data.title} at {data.company}")

# This function will be called if an error occurs
def on_error(error):
    """Log any errors that occur during scraping."""
    print(f"[ERROR] {error}")

# This function will be called when the scraper finishes
def on_end():
    """Notify when the scraping process is complete."""
    print("[END] All scraping queries have been completed.")

# --- Scraper Initialization ---
scraper = LinkedinScraper(
    chrome_executable_path=None,  # Use None to allow the library to auto-detect
    headless=True,
    max_workers=1,  # Use 1 worker to avoid being rate-limited
    slow_mo=1.2,  # Add a delay between requests to appear more human-like
)

# Add the event listeners
scraper.on(Events.DATA, on_data)
scraper.on(Events.ERROR, on_error)
scraper.on(Events.END, on_end)

# --- Main Execution ---
if __name__ == "__main__":
    queries = []
    # Create a query for each job title and location combination
    for title in JOB_TITLES:
        for location in LOCATIONS:
            # The search query includes "visa sponsorship" to help filter results
            query_text = f'"{title}" visa sponsorship'
            
            queries.append(
                Query(
                    query=query_text,
                    options=QueryOptions(
                        locations=[location],
                        apply_link=True,  # Try to get the direct apply link
                        skip_promoted_jobs=True,
                        limit=1000,  # Limit results per query to keep it focused
                        # filters=
                    )
                )
            )

    print(f"Starting to scrape for {len(queries)} queries...")
    scraper.run(queries)

