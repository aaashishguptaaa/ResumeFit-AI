# ResumeFit AI

<p align="center">
  <strong>Interactive resume analysis, 100-point ATS readiness scoring, weighted career matching, and Gemini-powered coaching.</strong>
</p>

<p align="center">
  <a href="https://resumefit-ai-j9cugrzcekiltbhfkebp4d.streamlit.app/">
    <img src="https://img.shields.io/badge/Live%20Demo-Streamlit%20App-6366f1?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live Demo" />
  </a>
  <a href="https://github.com/aaashishguptaaa/ResumeFit-AI/actions/workflows/ci.yml">
    <img src="https://github.com/aaashishguptaaa/ResumeFit-AI/actions/workflows/ci.yml/badge.svg" alt="CI Status" />
  </a>
  <img src="https://img.shields.io/badge/Python-3.11-22d3ee?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11" />
  <img src="https://img.shields.io/badge/Powered%20by-Google%20Gemini-a855f7?style=for-the-badge&logo=googlegemini&logoColor=white" alt="Google Gemini" />
</p>

**Live Demo:** [https://resumefit-ai-j9cugrzcekiltbhfkebp4d.streamlit.app/](https://resumefit-ai-j9cugrzcekiltbhfkebp4d.streamlit.app/)

---

## Overview

**ResumeFit AI** evaluates resumes from **any profession**—tech, product, design, finance, marketing, sales, HR, operations, core engineering, healthcare, education, and more. Upload a `PDF`, `DOCX`, or `TXT` resume (and optionally paste any target job description) to get weighted role matches, a fair 100-point ATS audit, structured Gemini AI analysis, skill gap visuals, a tailored 4-week study roadmap, a downloadable PDF report, and a context-aware AI resume coach.

All resume parsing runs **in memory** for the active session and is never stored in a database.

---

## Key Features

| Module | What It Does |
| :--- | :--- |
| **Multi-Format Parser** | Extracts text and embedded profile hyperlinks from `PDF`, `DOCX` (including tables), and `TXT` files with whitespace normalization. |
| **Alias-Aware Skill Engine** | Matches **156 canonical skills across 13 categories** (tech + non-tech), resolving synonyms (`k8s` → `Kubernetes`, `ga4` → `Google Analytics`) and preventing false positives (`C`, `Go`, URLs). |
| **Weighted Role Matching** | Ranks **24 career tracks** across tech, business, finance, marketing, design, HR, ops, engineering, healthcare & education (plus any pasted custom JD) using **75% required / 25% preferred** scoring. |
| **Universal AI Analyzer** | Uses **Gemini + Pydantic structured JSON** to analyze resumes from *any* profession and score exact must-have vs nice-to-have fit against any pasted job description. |
| **Safe Live Jobs Discovery** | Generates one-click pre-filtered links for **LinkedIn, Naukri, Indeed, Internshala, Wellfound & Google Jobs**, plus ranks live open listings from **Remotive & Arbeitnow** public APIs (no scraping). |
| **Fair 100-Point ATS Checker** | Audits contact & portfolio/GitHub links, core/equivalent headings, universal impact metrics (`$`, `₹`, `€`, `£`, `%`, leads, revenue, patients), action verbs, skills, and length. |
| **Interactive Visuals** | Midnight glassmorphic UI with animated SVG gauges, progress bars, Plotly comparison bars, radar chart, and skill donut chart. |
| **4-Week Gemini Roadmap** | Generates a concrete weekly study plan with hands-on tasks and sample resume bullets for missing skills, stored per role. |
| **PDF Report Export** | Builds a cached, formatted PDF summarizing role fit, required/preferred gaps, ATS checklist, and generated roadmap. |
| **AI Resume Coach** | Multi-turn coaching chat grounded in your resume, ATS results, and target role, complete with one-click starter prompts. |

---

## How It Works

```text
Upload Resume (PDF / DOCX / TXT) + Optional Job Description
                           │
                           ▼
        src/document_reader.py  ──► Text & Structural Signals
                           │
              ┌────────────┴────────────┐
              ▼                         ▼
    src/skill_engine.py        src/ats_scorer.py
(156 Skills + 24 Role Fits)   (100-Point ATS Audit)
              │                         │
              └────────────┬────────────┘
                           ▼
             app.py (7-Tab Animated Dashboard)
Role Matches · Universal AI · ATS · Skill Gaps · Live Jobs · Roadmap · Coach
              │                         │
              ▼                         ▼
     src/gemini_client.py       src/pdf_export.py
   (4-Week Plan & AI Chat)    (Downloadable PDF Report)
```

---

## ATS Scoring Rubric (100 Points)

| Category | Max Points | Evaluated Signals |
| :--- | :---: | :--- |
| **Contact & Links** | 20 | Email, phone number, LinkedIn, and Portfolio/GitHub/website link visibility |
| **Core Sections** | 25 | Summary/Profile, Experience, Education, Projects/Highlights/Certifications, and Skills headings |
| **Measurable Impact** | 20 | Universal quantified metrics (`%`, `$`, `₹`, `€`, `£`, leads, revenue, patients, users, etc.) |
| **Action Verbs** | 15 | Strong action verbs across tech, business, finance, marketing, HR, healthcare & education |
| **Skill Coverage** | 10 | Distinct role-relevant skills detected from the catalog |
| **Document Length** | 10 | Optimal scannable word count range (280–950 words) |

---

## Project Structure

```text
ResumeFit-AI/
├── app.py                   # Streamlit dashboard & 5-tab navigation
├── requirements.txt         # Lean Python dependencies
├── Dockerfile               # Python 3.11 container configuration
├── .streamlit/
│   └── config.toml          # Midnight dark theme palette
├── data/
│   ├── careers.json         # 11 career track definitions (required & preferred skills)
│   └── skills_catalog.json  # 80 canonical skills with synonym aliases
└── src/
    ├── __init__.py
    ├── ats_scorer.py        # 100-point ATS readiness scoring engine
    ├── document_reader.py   # PDF, DOCX, and TXT parser + hyperlink/signal extractor
    ├── gemini_client.py     # Direct google-genai client with Pydantic structured output
    ├── job_finder.py        # Safe portal deep links + Remotive/Arbeitnow API ranking
    ├── pdf_export.py        # Styled FPDF report generator
    ├── skill_engine.py      # Alias-aware extraction & weighted scoring
    └── styles.py            # Glassmorphic CSS, animations, and reusable UI widgets
```

---

## Configuration

| Variable | Required | Description |
| :--- | :---: | :--- |
| `GEMINI_API_KEY` | For Roadmap & AI Coach | Your Google AI Studio Gemini API key. |
| `GEMINI_MODEL` | Optional | Override the default model fallback chain (`gemini-3.5-flash` → `gemini-2.5-flash` → `gemini-flash-latest`). |

> **Tip:** Role matching, ATS scoring, skill gap visuals, and PDF export work even without a Gemini API key.

---

## Run Locally

```bash
git clone https://github.com/aaashishguptaaa/ResumeFit-AI.git
cd ResumeFit-AI

python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate # macOS / Linux

pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Launch the app:

```bash
streamlit run app.py
```

---

## Run with Docker

```bash
docker build -t resumefit-ai .
docker run -p 8501:8501 --env-file .env resumefit-ai
```

Then open [http://localhost:8501](http://localhost:8501).

---

## Deploy on Streamlit Community Cloud

1. Open [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
2. Select repository `aaashishguptaaa/ResumeFit-AI`, branch `main`, and main file `app.py`.
3. Under **Advanced settings**, choose Python **3.11** and add your secret:

```toml
GEMINI_API_KEY = "your_gemini_api_key_here"
```

4. Click **Save** and **Deploy**.

---

## Tech Stack

- **Frontend:** Streamlit, Custom CSS animations, Plotly
- **Parsing & Scoring:** `pypdf`, `python-docx`, `pandas`, Python `re`
- **AI Engine:** `google-genai` (Google Gemini), `pydantic` (structured JSON schemas)
- **Reporting & Testing:** `fpdf`, `pytest`, GitHub Actions CI
