import os
import re
import csv
import logging
from datetime import datetime
from threading import Timer

from linkedin_jobs_scraper import LinkedinScraper
from linkedin_jobs_scraper.events import Events, EventData
from linkedin_jobs_scraper.query import Query, QueryOptions, QueryFilters
from linkedin_jobs_scraper.filters import (
    RelevanceFilters,
    TimeFilters,
    OnSiteOrRemoteFilters,
    ExperienceLevelFilters,
)

# --- Config (start simple) ---
QUERY_TERM = "Product Analyst"
LOCATIONS = ["Berlin, Germany"]  # start with one
TOTAL_LIMIT = 7
APPLY_LINK = True
SKIP_PROMOTED = True
TIME_FILTER = TimeFilters.MONTH
EXPERIENCE = None  # don't restrict initiallya
REMOTE = None      # don't restrict initially
SLOW_MO = 0.5
MAX_WORKERS = 1
RUN_TIMEOUT_SEC = 240  # hard stop after 4 minutes

ts = datetime.now().strftime("%Y%m%d_%H%M")
OUT_ALL = f"jobs_all_{ts}.csv"
OUT_VISA = f"jobs_visa_{ts}.csv"

VISA_PATTERNS = [
    r"\bvisa sponsorship\b",
    r"\bwork visa\b",
    r"\bvisa support\b",
    r"\bblue card\b",
    r"\brelocation\b",
    r"\brelocation assistance\b",
    r"\bvisa assistance\b",
    r"\bsponsor(ing|ship)?\s+visa\b",
    r"\barbeitserlaubnis\b",
    r"\bvisum\b",
    r"\bvisa-?unterstützung\b",
]
visa_re = re.compile("|".join(VISA_PATTERNS), re.IGNORECASE)

collected = []
finished = False

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

def on_data(data: EventData):
    # Capture broadly: any "analyst" in title
    title = data.title or ""
    if not re.search(r"\banalyst\b", title, re.IGNORECASE):
        return

    insights_text = " | ".join(data.insights) if isinstance(data.insights, list) else str(data.insights or "")
    desc = data.description or ""
    row = {
        "title": title,
        "company": data.company or "",
        "place": data.place or "",
        "date": data.date.format() if data.date else "",
        "link": data.link or "",
        "apply_link": data.apply_link or "",
        "insights": insights_text,
        "description": desc[:4000],  # keep CSV manageable
    }
    collected.append(row)
    logging.info(f"Collected: {row['title']} @ {row['company']} | {row['place']}")

def on_error(error):
    logging.error(f"ERROR: {error}")

def write_csvs():
    # Dedup by link
    seen = set()
    deduped = []
    for r in collected:
        if r["link"] and r["link"] not in seen:
            deduped.append(r)
            seen.add(r["link"])

    # Write all
    fields = ["title", "company", "place", "date", "link", "apply_link", "insights", "description"]
    with open(OUT_ALL, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(deduped)

    # Visa-filtered
    visa_rows = []
    for r in deduped:
        text = (r.get("description") or "") + "\n" + (r.get("insights") or "")
        if visa_re.search(text):
            visa_rows.append(r)

    with open(OUT_VISA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(visa_rows)

    logging.info(f"Wrote {len(deduped)} rows to {OUT_ALL} and {len(visa_rows)} visa-flagged rows to {OUT_VISA}")

def on_end():
    global finished
    finished = True
    logging.info("Scrape finished. Writing CSVs...")
    write_csvs()

def abort_run(scraper):
    # Safety guard if something hangs
    global finished
    if not finished:
        logging.warning("Timeout reached. Forcing write of collected rows so far.")
        write_csvs()
        try:
            scraper.shutdown()
        except Exception:
            pass

def main():
    scraper = LinkedinScraper(
        headless=True,
        max_workers=MAX_WORKERS,
        slow_mo=SLOW_MO,
        page_load_timeout=45,
        # You can add proxy=... if needed
    )

    scraper.on(Events.DATA, on_data)
    scraper.on(Events.ERROR, on_error)
    scraper.on(Events.END, on_end)

    # Split limit across locations (here just one)
    per_query = TOTAL_LIMIT // len(LOCATIONS)
    per_query = max(10, per_query)  # ensure enough pages per location

    queries = []
    for loc in LOCATIONS:
        queries.append(
            Query(
                query=QUERY_TERM,
                options=QueryOptions(
                    locations=[loc],
                    apply_link=APPLY_LINK,
                    skip_promoted_jobs=SKIP_PROMOTED,
                    limit=per_query,
                    filters=QueryFilters(
                        relevance=RelevanceFilters.RECENT,
                        time=TIME_FILTER,
                        # Start without extra constraints; add later after verifying data flow
                        experience=EXPERIENCE,
                        on_site_or_remote=REMOTE,
                    ),
                ),
            )
        )

    # Hard timeout safety
    Timer(RUN_TIMEOUT_SEC, abort_run, args=(scraper,)).start()

    scraper.run(queries)

if __name__ == "__main__":
    # Strongly recommended:
    # os.environ["LI_AT_COOKIE"] = "<your li_at cookie>"
    main()
