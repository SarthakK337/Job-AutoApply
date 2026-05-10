import asyncio
from linkedin_jobs_scraper import LinkedinScraper
from linkedin_jobs_scraper.events import Events, EventData
from linkedin_jobs_scraper.query import Query, QueryOptions, QueryFilters

# Simple job scraper - gets job data easily
scraper = LinkedinScraper(
    chrome_executable_path=None,  # Will find Chrome automatically
    chrome_options=None,
    headless=True,
    max_workers=1,
    slow_mo=1,
)

# Define what jobs to search for
queries = [
    Query(
        query='product analyst',
        options=QueryOptions(
            locations=['Remote', 'india'],
            apply_link=False,  # Only get Easy Apply jobs
            limit=10
        )
    )
]

# Event handler for when jobs are found
def on_data(data: EventData):
    print(f"Job: {data.title}")
    print(f"Company: {data.company}")
    print(f"Apply URL: {data.apply_link}")
    print("---")

# Set up event listener
scraper.on(Events.DATA, on_data)

# Run the scraper
asyncio.run(scraper.run(queries))
