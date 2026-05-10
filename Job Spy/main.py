import csv
import time
import random
import pandas as pd
from jobspy import scrape_jobs

# ----------------------------
# Config — tune as needed
# ----------------------------

# Analyst role variants to widen the net
JOB_TITLES = [
    "data analyst",
    "business analyst",
    "product analyst",
    "business intelligence analyst", 
    "data scientist",
    "systems analyst",
    "business systems analyst",
    "operations analyst",
    "research analyst",
    "marketing analyst",
    "financial analyst",
    # "product manager",
    "product owner",
    "functional analyst",
    "process analyst",
    "it business analyst",
    "business process analyst",
    "analytics specialist",
    "data specialist",
    # "business consultant",
    # "management analyst",
    "strategy analyst",
    "insights analyst",
    # "reporting analyst"
]


# Visa/sponsorship keywords (used both in search_term and downstream filtering)
VISA_KEYWORDS = [
    # "visa","sponsorship",
    # "work", "permit",
    # "work", "visa",
    # "sponsorship",
    # "sponsor", "visa",
    # "relocation", "assistance",
    # "relocation", "support",
    "a"
]

# Major European markets that often sponsor (exact names for Indeed’s country_indeed)
COUNTRIES = [
    "Germany", 
    # "Netherlands", "Ireland", "France", "Sweden",
    # "Denmark", "Spain", "Italy", "Poland", "Portugal",
    # "Belgium", "Austria", "Finland", "Norway", "Switzerland", "UK", 
    # "US", 
    # "Canada", 
    # "Austalia",
    # "UAE"
    # 'India'
]

# Sites to target (Google is omitted to keep quality high and because it requires very specific syntax)
SITES = ["indeed", "linkedin"]

# Per-call retrieval; applied per site (e.g., 60 per site = up to 120 per call)
RESULTS_WANTED_PER_CALL = 60

# How fresh (in hours) — applies to Indeed/LinkedIn (be mindful of mutual exclusivity rules)
HOURS_OLD = 24  # last 14 days

# Target total unique roles
TARGET_UNIQUE = 100000

# Delay window to reduce blocking; add proxies if you scale more aggressively
SLEEP_RANGE_SEC = (12, 25)

# Optional: define proxies to rotate (format: 'user:pass@host:port')
PROXIES = None  # e.g., ["user:pass@1.2.3.4:9000", "user:pass@5.6.7.8:9000"]


# ----------------------------
# Helpers
# ----------------------------

def build_search_term(title: str) -> str:
    """
    Build a boolean query emphasizing the exact title + visa terms
    Use quotes and OR to guide Indeed/LinkedIn search semantics.
    """
    visa_part = " OR ".join([f'"{v}"' for v in VISA_KEYWORDS])
    # Exclude senior/irrelevant where possible
    negatives = '-senior -director -principal -lead -freelance -contractor -volunteer'
    return f'"{title}" ({visa_part}) {negatives}'


def has_visa_language(df: pd.DataFrame) -> pd.DataFrame:
    """
    Filter down to rows that mention visa-related language in title or description.
    Not all sites return full descriptions, but this boosts precision.
    """
    if df is None or df.empty:
        return df
    fields = []
    # Normalize missing columns
    for col in ["title", "description"]:
        if col not in df.columns:
            df[col] = ""
        fields.append(col)
    pattern = "|".join([r"\b" + k.replace(" ", r"\s+") + r"\b" for k in VISA_KEYWORDS])
    mask = (df["title"].str.contains(pattern, case=False, regex=True, na=False)) | \
           (df["description"].str.contains(pattern, case=False, regex=True, na=False))
    return df.loc[mask]


def scrape_one_combo(country: str, title: str) -> pd.DataFrame:
    """
    Scrape a single (country, title) combination from Indeed + LinkedIn,
    respecting platform-specific parameters.
    """
    term = build_search_term(title)
    df = scrape_jobs(
        site_name=SITES,
        search_term=term,
        location=country,                   # LinkedIn uses location directly
        results_wanted=RESULTS_WANTED_PER_CALL,  # per site
        hours_old=HOURS_OLD,                # choose hours_old (can't combine w/ easy_apply on LI)
        country_indeed=country,             # required for Indeed
        linkedin_fetch_description=True,    # get direct job url + more context
        verbose=1,
        proxies=PROXIES,
    )
    if df is None or df.empty:
        return df
    # Annotate provenance
    df["search_country"] = country
    df["search_title"] = title
    return df


# ----------------------------
# Main Orchestration
# ----------------------------

def main():
    all_rows = []

    # Iterate through countries & titles until reaching the target
    for country in COUNTRIES:
        for title in JOB_TITLES:
            print(f"\n=== Searching {title} in {country} ===")
            try:
                chunk = scrape_one_combo(country, title)
            except Exception as e:
                print(f"Error scraping {title} in {country}: {e}")
                chunk = None

            if chunk is not None and not chunk.empty:
                # Filter for visa terms
                chunk = has_visa_language(chunk)
                if not chunk.empty:
                    all_rows.append(chunk)
                    # Combine + de-duplicate by job URL
                    big = pd.concat(all_rows, ignore_index=True)
                    big.drop_duplicates(subset=["job_url"], keep="first", inplace=True)

                    current_count = len(big)
                    print(f"Collected unique jobs so far: {current_count}")

                    # Periodic checkpoint saves
                    if current_count % 200 <  len(chunk):
                        big.to_csv(
                            f"analyst_jobs_{country}_visa_checkpoint.csv",
                            quoting=csv.QUOTE_NONNUMERIC,
                            escapechar="\\",
                            index=False,
                        )

                    if current_count >= TARGET_UNIQUE:
                        big.to_csv(
                            f"analyst_jobs_{country}_visa_final.csv",
                            quoting=csv.QUOTE_NONNUMERIC,
                            escapechar="\\",
                            index=False,
                        )
                        print(f"\nReached target of {TARGET_UNIQUE}+ unique jobs. Saved to analyst_jobs_{country}_visa_final.csv")
                        return
                else:
                    print("No visa-sponsorship language detected in this batch.")
            else:
                print("No results returned for this combination.")

            # Respectful delay to reduce rate limiting
            delay = random.uniform(*SLEEP_RANGE_SEC)
            print(f"Sleeping for {delay:.1f}s to avoid blocks...")
            time.sleep(delay)

    # Save whatever we have if target not met
    if all_rows:
        big = pd.concat(all_rows, ignore_index=True)
        big.drop_duplicates(subset=["job_url"], keep="first", inplace=True)
        big.to_csv(
            f"analyst_jobs_{country}_visa_final.csv",
            quoting=csv.QUOTE_NONNUMERIC,
            escapechar="\\",
            index=False,
        )
        print(f"\nCompleted all combos. Found {len(big)} unique jobs. Saved to analyst_jobs_{country}_visa_final.csv")
    else:
        print("\nNo jobs found across all combinations.")

if __name__ == "__main__":
    main()

