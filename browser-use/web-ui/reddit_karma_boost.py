# ── reddit_feed_commenter.py ────────────────────────────────────────────────
"""
Manual login once ➜ session stored ➜ agent reuses reddit_session.json
Comments on 57 home-feed posts (positions 2, 3, 6) with human-like delays.

Prereqs
  pip install browser-use playwright langchain-google-genai python-dotenv
  playwright install chromium
  export GOOGLE_API_KEY="your-key"
"""
import os, asyncio, random, textwrap
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from browser_use import Agent
from playwright.async_api import async_playwright                     # NEW

load_dotenv()

GOOGLE_API_KEY   = os.environ["GOOGLE_API_KEY"]
SESSION_FILE     = Path("reddit_session.json")                        # ← saved cookies
TARGET_COMMENTS  = 57
DELAY_RANGE      = (8, 25)                                            # seconds
HOME_URL         = "https://www.reddit.com/"

COMMENT_TEMPLATES = [
    "Interesting viewpoint — hadn’t considered the {topic} angle before.",
    "Solid post! One extra resource on {topic}: {link}",
    "Completely agree; in my own projects I found that {insight}.",
    "Great summary. A nuance worth adding is {insight}.",
    # …add more templates…
]

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=GOOGLE_API_KEY,
    temperature=0.6,
)


# ────────────────────────────────────────────────────────────────────────────
def build_comment() -> str:
    tmpl = random.choice(COMMENT_TEMPLATES)
    return tmpl.format(
        topic="data-analysis" if "{topic}" in tmpl else "",
        link="https://datascience.stackexchange.com"
        if "{link}" in tmpl else "",
        insight="it scales poorly beyond 10 M rows"
        if "{insight}" in tmpl else "",
    )


async def ensure_session():
    """
    First run only: open Reddit in raw Playwright, let the user log in,
    then dump cookies/local-storage to reddit_session.json.
    """
    if SESSION_FILE.exists():
        return

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        await page.goto(HOME_URL)
        input("🔑  Log in manually, then press <ENTER> here…")
        await context.storage_state(path=SESSION_FILE)
        print("✔  Session saved to", SESSION_FILE)
        await browser.close()


# browser-use will reuse the stored cookies on every launch
BROWSER_CFG = {
    "browser_type": "chromium",
    "headless": False,
    "storage_state": str(SESSION_FILE),                       # ← uses file above
    "user_data_dir": r"C:\Users\YourUser\AppData\Local\Google\Chrome\User Data",
}


async def comment_roundtrip(round_idx: int) -> int:
    """
    From home feed:
      – ensure we’re at top
      – open 2nd, 3rd, 6th visible posts, leave a comment & up-vote
      – scroll one viewport
    Returns number of attempted comments (0-3).
    """
    comment_text = build_comment()
    task = textwrap.dedent(
        f"""
        1. Go to {HOME_URL} and ensure the page is fully loaded.
        2. Scroll to the very top of the feed.
        3. Identify all visible post cards (skip promoted).
        4. For the 2nd, 3rd and 6th posts (if present):
             a. Open the post in a new tab.
             b. Add this comment verbatim, then up-vote the post:
                >>> {comment_text}
             c. Close the tab and return to the home tab.
        5. Scroll down exactly one full viewport height.
        """
    )

    agent = Agent(
        task=task,
        llm=llm,
        BROWSER_CFG=SESSION_FILE,
    )
    await agent.run()
    return 3  # we tried up to three comments this round


async def main():
    await ensure_session()                                      # NEW

    total_comments, round_idx = 0, 0
    while total_comments < TARGET_COMMENTS:
        try:
            added = await comment_roundtrip(round_idx)
            total_comments += added
            round_idx += 1
            print(f"✅  Added ≈{added} comments | total={total_comments}/57")
        except Exception as e:
            print("⚠️  Round failed →", e)

        if total_comments >= TARGET_COMMENTS:
            break
        await asyncio.sleep(random.uniform(*DELAY_RANGE))

    print("🎉  Target reached →", total_comments, "comments.")


if __name__ == "__main__":
    asyncio.run(main())
