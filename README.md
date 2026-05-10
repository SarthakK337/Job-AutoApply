# Job-AutoApply

AI-powered job application automation. Finds jobs with visa sponsorship, generates tailored resumes, writes cover letters, and fills application forms using Gemini Vision + browser automation.

---

## Pipeline

```
1. Discover jobs     →  Job Spy/main.py        (Indeed, LinkedIn, Glassdoor via JobSpy)
                        main3.py               (LinkedIn scraper)
2. Filter visa       →  Job Spy/isVisa.py      (Gemini classifies each job)
3. Find contacts     →  Job Spy/email_finder.py (CEO / HR emails via Gemini Search)
4. Cover letter      →  Job Spy/Coverlatter.py  (Gemini 2.5 Flash, per-job)
5. Build resume      →  pdf.py                 (HTML → PDF via Playwright)
                        company_resume/        (company-specific variants)
6. Fill & submit     →  browser-use/web-ui/    (Gradio UI, recommended)
                        form_filler_agent.py   (vision-based, standalone)
```

---

## Quick Start

### 1. Clone & set up environment

```bash
git clone <repo-url>
cd AutoApply
cp .env.example .env
# Fill in your GEMINI_API_KEY / GOOGLE_API_KEY in .env
```

### 2. Install dependencies

Each sub-project has its own venv. For the main scripts:

```bash
python -m venv .venv
.venv\Scripts\activate      # Windows
pip install selenium playwright google-generativeai pandas pillow pymupdf webdriver-manager python-dotenv
playwright install chromium
```

For the browser-use web UI (recommended):

```bash
cd browser-use/web-ui
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install
```

### 3. Run

**Web UI (recommended — supports all LLMs, visual monitoring):**
```bash
cd browser-use/web-ui
python webui.py
# Open http://localhost:7788
```

**Vision-based form filler (standalone):**
```bash
python form_filler_agent.py
# Edit TARGET_URL and RESUME_PATH at the top of the file first
```

**Job scraper:**
```bash
cd "Job Spy"
python main.py        # scrapes multi-site, outputs CSV
python isVisa.py      # adds visa sponsorship column
python email_finder.py
python Coverlatter.py
```

---

## Project Structure

```
AutoApply/
├── form_filler_agent.py    Vision-based form filler (Gemini + Selenium)
├── main.py                 Form field extractor & classifier
├── main3.py                LinkedIn job scraper
├── pdf.py                  Resume HTML → PDF generator (Playwright)
├── resume.html             Resume template
├── utils.py / utils_form.py / utils_genai.py   Shared utilities
│
├── Job Spy/                Full pipeline: scrape → filter → email → cover letter
├── browser-use/web-ui/     Gradio web UI — most complete, multi-LLM
├── company_resume/         Company-specific resume variants (Bolt, CRED, Meta, Zomato…)
├── linkedin-auto-apply3/   Chrome extension (in progress)
│
├── version1/               Legacy (superseded)
└── v3/                     Legacy (superseded)
```

---

## Environment Variables

Copy `.env.example` to `.env` and fill in your keys. At minimum you need:

| Variable | Used by |
|---|---|
| `GEMINI_API_KEY` | `form_filler_agent.py`, `Job Spy/` scripts |
| `GOOGLE_API_KEY` | `browser-use/web-ui/`, `utils_genai.py` |
| `OPENAI_API_KEY` | `browser-use/web-ui/` (OpenRouter supported) |
| `RESUME_PATH` | `form_filler_agent.py` |

See `.env.example` for the full list including browser and optional LLM provider settings.

---

## Stack

- **AI:** Google Gemini 2.0 / 2.5 Flash
- **Browser automation:** Playwright, Selenium, [browser-use](https://github.com/browser-use/browser-use)
- **Job scraping:** [JobSpy](https://github.com/Bunsly/JobSpy), linkedin-jobs-scraper
- **Web UI:** Gradio
- **PDF generation:** Playwright (HTML → PDF)

