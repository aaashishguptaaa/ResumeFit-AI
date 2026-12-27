# ResumeFit AI

**ResumeFit AI** is an interactive resume analysis, ATS readiness scoring, and career coaching web app built with **Streamlit**, **Plotly**, and **Google Gemini**.

## Features

- **Multi-Format Parsing** — Reads `PDF`, `DOCX` (including tables), and `TXT` resumes in memory.
- **Alias-Aware Skill Engine** — Detects skills across 7 categories with synonym normalization (for example, `k8s` -> `Kubernetes`, `js` -> `JavaScript`, `postgres` -> `PostgreSQL`).
- **Weighted Role Matching** — Ranks 11 career tracks (plus an optional pasted job description) using a 75% required / 25% preferred weighted score.
- **100-Point ATS Readiness Checker** — Evaluates contact details, core headings, measurable metrics, action verbs, skill coverage, and document length.
- **Animated Dashboard UI** — Midnight glassmorphic theme with ambient aurora backdrop, animated SVG score gauges, radar and donut charts, and interactive skill badges.
- **4-Week Gemini Study Roadmap** — Generates a focused week-by-week project plan for closing missing required and preferred skills.
- **PDF Report Export** — Exports a formatted summary report including match score, ATS checklist, skill gaps, and generated roadmap.
- **AI Resume Coach** — Multi-turn Gemini chat grounded in your resume, ATS score, and target role with one-click starter prompts.

## Project Structure

```text
ResumeFit-AI/
├── app.py                   # Streamlit dashboard & tab navigation
├── requirements.txt         # Python dependencies
├── Dockerfile               # Container deployment config
├── .streamlit/
│   └── config.toml          # Custom dark theme configuration
├── data/
│   ├── careers.json         # Career track definitions (required & preferred skills)
│   └── skills_catalog.json  # Categorized skill taxonomy with aliases
└── src/
    ├── __init__.py
    ├── ats_scorer.py        # 100-point ATS readiness audit engine
    ├── document_reader.py   # PDF, DOCX, and TXT parser + structural signals
    ├── gemini_client.py     # Direct google-genai roadmap & coaching client
    ├── pdf_export.py        # Styled FPDF report generator
    ├── skill_engine.py      # Alias-aware extraction & weighted scoring
    └── styles.py            # Custom CSS animations & reusable HTML components
```

## Run Locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Start the app:

```bash
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Open [share.streamlit.io](https://share.streamlit.io) and select your repository, branch `main`, and main file `app.py`.
3. Under **Advanced settings**, choose Python **3.11** and add your secret:

```toml
GEMINI_API_KEY = "your_gemini_api_key_here"
```

4. Click **Deploy**.
