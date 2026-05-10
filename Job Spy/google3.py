"""
google_jobs_finder.py

End-to-end Google Jobs fetcher that:
1) Proposes precise Google Jobs queries with Gemini 2.0 Flash,
2) Validates them via JobSpy's Google scraper,
3) Falls back to Playwright to read the exact query text from the Google Jobs UI,
4) Returns a clean DataFrame and the working query string.

Requires:
  pip install -U python-jobspy google-genai playwright pandas
  playwright install

Notes:
- JobSpy's Google integration only uses `google_search_term` for filtering.
- Keep queries very close to what the Google Jobs UI shows after filters.
"""

import os
import re
import csv
import time
from dotenv import load_dotenv

load_dotenv()
import random
import asyncio
import pandas as pd
from typing import List, Optional, Tuple

from jobspy import scrape_jobs
# Google Generative AI SDK (AI Studio / Vertex AI)
from google import genai
from google.genai import types
# Playwright for UI fallback
from playwright.async_api import async_playwright

# ----------------------------
# Configuration
# ----------------------------
GEMINI_MODEL = "gemini-2.0-flash"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
RESULTS_WANTED = 30  # per-site per call
VALIDATION_MIN_ROWS = 12  # accept only if > ~10 to avoid weak cursors
SLEEP_RANGE_SEC = (2, 4)  # short delay between attempts

VISA_TERMS = [
    "visa sponsorship", "work permit", "work visa", "sponsorship",
    "sponsor visa", "relocation assistance", "relocation support"
]

# ----------------------------
# Gemini helpers
# ----------------------------
def _gemini_client() -> Optional[genai.Client]:
    if not GEMINI_API_KEY:
        return None
    return genai.Client(api_key=GEMINI_API_KEY)

def propose_google_queries(role: str, country: str, hours_old: int, add_visa_terms: bool=True, k:int=5) -> List[str]:
    """
    Ask Gemini 2.0 Flash for highly specific Google Jobs query strings that mirror the UI phrasing.
    """
    client = _gemini_client()
    if client is None:
        return []

    visa_hint = ""
    if add_visa_terms:
        visa_hint = " Include visa-related words only if they commonly appear in job postings, not as forced tokens."

    prompt = f"""
Generate {k} concise Google Jobs query strings exactly as they would appear inside the Google Jobs search box.
Context:
- role: "{role}"
- country: "{country}"
- recency window: last {hours_old} hours (express naturally if supported by the UI)
Guidelines:
- Prefer simple, UI-like phrasing that Google Jobs recognizes (avoid punctuation that the UI wouldn't show).
- Include location within the phrase naturally (e.g., '{role} jobs in {country}').
- If the UI tends to show 'since yesterday' or 'past week', prefer those over odd phrasings.
- Keep each query on its own line and do not add quotes around it.{visa_hint}
    """.strip()

    resp = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(max_output_tokens=512),
    )
    text = (resp.text or "").strip()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    # De-duplicate while preserving order
    seen = set()
    uniq = []
    for q in lines:
        if q not in seen:
            uniq.append(q); seen.add(q)
    return uniq[:k]

# ----------------------------
# JobSpy validation
# ----------------------------
def try_jobspy_google(query: str, verbose:int=1) -> Optional[pd.DataFrame]:
    """
    Test a single google_search_term via JobSpy. Returns a DataFrame or None.
    """
    try:
        df = scrape_jobs(
            site_name=["google"],
            google_search_term=query,
            results_wanted=RESULTS_WANTED,
            verbose=verbose
        )
        return df
    except Exception:
        return None

def acceptable(df: Optional[pd.DataFrame]) -> bool:
    if df is None or df.empty:
        return False
    return len(df) >= VALIDATION_MIN_ROWS

# ----------------------------
# Playwright UI fallback
# ----------------------------
async def _read_jobs_query_from_ui(role: str, country: str) -> Optional[str]:
    """
    Open Google Jobs UI for 'role jobs in country' and attempt to read back the search box value.
    Selectors may change; keep this as a resilient best-effort fallback.
    """
    # Seed URL to open the Jobs widget
    seed = f"https://www.google.com/search?q={role.replace(' ', '+')}+jobs+in+{country}&ibp=htl;jobs"
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # headful reduces bot friction
        page = await browser.new_page()
        await page.goto(seed, wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)

        # Handle possible consent dialog quickly
        try:
            agree = page.get_by_role("button", name=re.compile("agree|accept|consent", re.I))
            if await agree.count() > 0:
                await agree.first.click()
                await page.wait_for_timeout(1000)
        except Exception:
            pass

        # Try common textbox selectors for Google Jobs search
        candidates = [
            "input[aria-label='Search for jobs']",
            "input[role='combobox']",
            "input[aria-label*='Search']",
        ]
        value = None
        for sel in candidates:
            try:
                box = page.locator(sel)
                if await box.count() > 0:
                    v = await box.first.input_value()
                    if v and len(v) > 3:
                        value = v
                        break
            except Exception:
                continue

        await browser.close()
        return value

def derive_query_from_ui(role: str, country: str) -> Optional[str]:
    try:
        return asyncio.run(_read_jobs_query_from_ui(role, country))
    except Exception:
        return None

# ----------------------------
# Public API
# ----------------------------
def get_working_google_query(
    role: str,
    country: str,
    hours_old: int = 168,
    use_gemini: bool = True,
    attempts_per_stage: int = 5,
) -> Optional[str]:
    """
    1) Try Gemini-proposed queries and validate via JobSpy,
    2) Fall back to reading the query from the Google Jobs UI via Playwright,
    3) Return the first validated query string or None.
    """
    # Stage 1: Gemini proposals
    if use_gemini:
        proposals = propose_google_queries(role, country, hours_old) or []
        for q in proposals[:attempts_per_stage]:
            df = try_jobspy_google(q)
            if acceptable(df):
                return q
            time.sleep(random.uniform(*SLEEP_RANGE_SEC))

    # Stage 2: UI-derived query
    ui_q = derive_query_from_ui(role, country)
    if ui_q:
        df = try_jobspy_google(ui_q)
        if acceptable(df):
            return ui_q

    return None

def fetch_google_jobs(
    role: str,
    country: str,
    hours_old: int = 168,
    results_wanted: int = RESULTS_WANTED,
    use_gemini: bool = True,
    verbose:int = 1
) -> Tuple[pd.DataFrame, Optional[str]]:
    """
    Obtain a working google_search_term, fetch jobs via JobSpy, and return (DataFrame, query_used).
    """
    q = get_working_google_query(role, country, hours_old, use_gemini=use_gemini)
    if not q:
        return pd.DataFrame(), None

    df = scrape_jobs(
        site_name=["google"],
        google_search_term=q,
        results_wanted=results_wanted,
        verbose=verbose
    ) or pd.DataFrame()

    # Best-effort cleanup & dedupe
    if not df.empty:
        keep_cols = [c for c in df.columns if c in {
            "title","company","job_url","location","date_posted","description","site"
        }]
        if keep_cols:
            df = df[keep_cols]
        df.drop_duplicates(subset=["job_url"], inplace=True, ignore_index=True)

    return df, q

if __name__ == "__main__":
    # Example run
    role = "data analyst"
    country = "Germany"
    hours_old = 168  # past week
    df, q = fetch_google_jobs(role, country, hours_old=hours_old, use_gemini=True)
    print("Query used:", q)
    print("Rows:", 0 if df is None else len(df))
    if df is not None and not df.empty:
        df.to_csv("google_jobs_results.csv", quoting=csv.QUOTE_NONNUMERIC, escapechar="\\", index=False)
        print("Saved to google_jobs_results.csv")
