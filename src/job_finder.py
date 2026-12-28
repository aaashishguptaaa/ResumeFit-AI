"""Safe, legal job discovery using deep links and official public job board APIs."""

from __future__ import annotations

import html
import json
import re
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote_plus
from urllib.request import Request, urlopen

from src.skill_engine import extract_skills_from_text, flatten_skills

REMOTIVE_API_URL = "https://remotive.com/api/remote-jobs"
ARBEITNOW_API_URL = "https://www.arbeitnow.com/api/job-board-api"
USER_AGENT = "ResumeFit-AI/1.0 (https://github.com/aaashishguptaaa/ResumeFit-AI)"

_INDIA_CITY_TOKENS = (
    "india", "bengaluru", "bangalore", "mumbai", "delhi", "new delhi",
    "noida", "gurgaon", "gurugram", "hyderabad", "pune", "chennai",
    "kolkata", "jaipur", "ahmedabad", "kochi", "indore", "chandigarh",
)
_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")
_STOPWORDS = {"and", "or", "for", "the", "of", "in", "to", "a", "an", "with", "senior", "junior"}


def _slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "jobs"


def _strip_html(raw_html: str) -> str:
    if not raw_html:
        return ""
    unescaped = html.unescape(raw_html)
    text = _TAG_RE.sub(" ", unescaped)
    return _WS_RE.sub(" ", text).strip()


def _is_india_location(location: str) -> bool:
    low = location.strip().lower()
    return any(tok in low for tok in _INDIA_CITY_TOKENS)


def build_portal_links(
    role_name: str,
    location: str = "",
    remote_only: bool = False,
    top_skills: list[str] | None = None,
) -> list[dict[str, str]]:
    """Build pre-filtered, one-click search URLs for major job portals (zero scraping)."""
    clean_role = role_name.strip() or "Software Engineer"
    clean_loc = location.strip()
    role_slug = _slugify(clean_role)
    encoded_role = quote_plus(clean_role)
    encoded_loc = quote_plus(clean_loc) if clean_loc else ""

    # LinkedIn Jobs
    linkedin_url = f"https://www.linkedin.com/jobs/search/?keywords={encoded_role}"
    if clean_loc:
        linkedin_url += f"&location={encoded_loc}"
    if remote_only:
        linkedin_url += "&f_WT=2"

    # Naukri.com
    naukri_path = f"{role_slug}-jobs"
    if clean_loc and clean_loc.lower() != "remote":
        naukri_path += f"-in-{_slugify(clean_loc)}"
    naukri_url = f"https://www.naukri.com/{naukri_path}?k={encoded_role}"
    if remote_only:
        naukri_url += "&wfhType=2"

    # Indeed (auto-select India domain when relevant)
    indeed_host = "https://in.indeed.com" if _is_india_location(clean_loc) else "https://www.indeed.com"
    indeed_loc = "Remote" if (remote_only and not clean_loc) else clean_loc
    indeed_url = f"{indeed_host}/jobs?q={encoded_role}"
    if indeed_loc:
        indeed_url += f"&l={quote_plus(indeed_loc)}"

    # Wellfound (startup jobs)
    wellfound_url = f"https://wellfound.com/jobs?query={encoded_role}"

    # Internshala (routes intern queries straight to /internships/)
    is_intern = "intern" in clean_role.lower()
    internshala_section = "internships" if is_intern else "jobs"
    internshala_url = f"https://internshala.com/{internshala_section}/keywords-{role_slug}/"

    # Google Jobs aggregator (surfaces LinkedIn, Naukri, Indeed, Glassdoor)
    google_parts = [clean_role]
    if remote_only:
        google_parts.append("remote")
    if clean_loc:
        google_parts.append(f"in {clean_loc}")
    google_parts.append("jobs")
    google_url = f"https://www.google.com/search?q={quote_plus(' '.join(google_parts))}&ibp=htl;jobs"

    skill_note = ""
    if top_skills:
        skill_note = f" (matches {', '.join(top_skills[:3])})"

    return [
        {
            "portal": "LinkedIn Jobs",
            "tag": "Global & India",
            "desc": f"Pre-filtered {clean_role} roles on LinkedIn{skill_note}.",
            "url": linkedin_url,
        },
        {
            "portal": "Naukri.com",
            "tag": "India Top Board",
            "desc": f"Live {clean_role} openings across India on Naukri.",
            "url": naukri_url,
        },
        {
            "portal": "Indeed",
            "tag": "Wide Coverage",
            "desc": f"Direct listings on {'in.indeed.com' if 'in.indeed' in indeed_host else 'indeed.com'}.",
            "url": indeed_url,
        },
        {
            "portal": "Internshala",
            "tag": "Intern & Fresher",
            "desc": f"Curated {'internships' if is_intern else 'entry-level jobs'} for students & freshers.",
            "url": internshala_url,
        },
        {
            "portal": "Wellfound",
            "tag": "Startups",
            "desc": f"Fast-growing startup {clean_role} openings.",
            "url": wellfound_url,
        },
        {
            "portal": "Google Jobs",
            "tag": "All Portals",
            "desc": "Unified search across LinkedIn, Naukri, Indeed & Glassdoor.",
            "url": google_url,
        },
    ]


def _fetch_json(url: str, timeout: int = 8) -> dict[str, Any]:
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="ignore")
    return json.loads(raw)


def normalize_remotive_jobs(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Normalize Remotive API payload into a unified job schema."""
    normalized: list[dict[str, Any]] = []
    for item in payload.get("jobs", []):
        title = str(item.get("title", "")).strip()
        company = str(item.get("company_name", "")).strip()
        url = str(item.get("url", "")).strip()
        if not title or not url:
            continue
        desc_text = _strip_html(str(item.get("description", "")))
        tags = [str(t).strip() for t in item.get("tags", []) if str(t).strip()]
        normalized.append({
            "title": title,
            "company": company or "Unknown Company",
            "location": str(item.get("candidate_required_location", "")).strip() or "Remote",
            "remote": True,
            "salary": str(item.get("salary", "")).strip(),
            "job_type": str(item.get("job_type", "")).replace("_", " ").title().strip(),
            "posted_at": str(item.get("publication_date", ""))[:10],
            "tags": tags[:10],
            "description": desc_text,
            "summary_snippet": desc_text[:360] + ("..." if len(desc_text) > 360 else ""),
            "url": url,
            "source": "Remotive",
        })
    return normalized


def normalize_arbeitnow_jobs(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Normalize Arbeitnow API payload into a unified job schema."""
    normalized: list[dict[str, Any]] = []
    for item in payload.get("data", []):
        title = str(item.get("title", "")).strip()
        company = str(item.get("company_name", "")).strip()
        url = str(item.get("url", "")).strip()
        if not title or not url:
            continue
        desc_text = _strip_html(str(item.get("description", "")))
        tags = [str(t).strip() for t in item.get("tags", []) if str(t).strip()]
        job_types = [str(t).strip() for t in item.get("job_types", []) if str(t).strip()]
        normalized.append({
            "title": title,
            "company": company or "Unknown Company",
            "location": str(item.get("location", "")).strip() or ("Remote" if item.get("remote") else "See listing"),
            "remote": bool(item.get("remote", False)),
            "salary": "",
            "job_type": ", ".join(job_types),
            "posted_at": "",
            "tags": tags[:10],
            "description": desc_text,
            "summary_snippet": desc_text[:360] + ("..." if len(desc_text) > 360 else ""),
            "url": url,
            "source": "Arbeitnow",
        })
    return normalized


def fetch_live_jobs(query: str, timeout: int = 8) -> tuple[list[dict[str, Any]], list[str]]:
    """Fetch public job listings from Remotive and Arbeitnow with graceful error handling."""
    jobs: list[dict[str, Any]] = []
    errors: list[str] = []
    clean_query = query.strip()

    try:
        remotive_url = f"{REMOTIVE_API_URL}?search={quote_plus(clean_query)}&limit=30"
        jobs.extend(normalize_remotive_jobs(_fetch_json(remotive_url, timeout=timeout)))
    except (URLError, HTTPError, TimeoutError, ValueError, OSError) as exc:
        errors.append(f"Remotive API unavailable: {exc}")

    try:
        jobs.extend(normalize_arbeitnow_jobs(_fetch_json(ARBEITNOW_API_URL, timeout=timeout)))
    except (URLError, HTTPError, TimeoutError, ValueError, OSError) as exc:
        errors.append(f"Arbeitnow API unavailable: {exc}")

    return jobs, errors


def _title_tokens(text: str) -> set[str]:
    return {
        tok for tok in re.findall(r"[a-z0-9]+", text.lower())
        if len(tok) >= 2 and tok not in _STOPWORDS
    }


def score_live_jobs(
    jobs: list[dict[str, Any]],
    candidate_skills: list[str],
    target_role: str,
    catalog: dict[str, dict[str, list[str]]],
    location_filter: str = "",
    remote_only: bool = False,
) -> list[dict[str, Any]]:
    """Deduplicate, filter, and rank live jobs by resume skill overlap & title fit."""
    candidate_set = set(candidate_skills)
    target_tokens = _title_tokens(target_role)
    loc_low = location_filter.strip().lower()
    seen: set[tuple[str, str]] = set()
    scored_jobs: list[dict[str, Any]] = []

    for job in jobs:
        if remote_only and not job.get("remote") and "remote" not in job.get("location", "").lower():
            continue
        if loc_low and loc_low != "remote":
            haystack_loc = f"{job.get('location', '')} {job.get('title', '')}".lower()
            if loc_low not in haystack_loc and not (job.get("remote") and "worldwide" in haystack_loc):
                continue

        dedup_key = (job.get("company", "").lower(), job.get("title", "").lower())
        if dedup_key in seen:
            continue
        seen.add(dedup_key)

        combined_text = f"{job.get('title', '')}\n{' '.join(job.get('tags', []))}\n{job.get('description', '')}"
        jd_skills = flatten_skills(extract_skills_from_text(combined_text, catalog))
        matched = sorted(s for s in jd_skills if s in candidate_set)
        missing = sorted(s for s in jd_skills if s not in candidate_set)

        job_title_tokens = _title_tokens(f"{job.get('title', '')} {' '.join(job.get('tags', []))}")
        title_overlap = (
            len(target_tokens & job_title_tokens) / len(target_tokens)
            if target_tokens
            else 0.0
        )

        if jd_skills:
            skill_ratio = len(matched) / len(jd_skills)
            score = round((skill_ratio * 0.78 + title_overlap * 0.22) * 100.0, 1)
        else:
            score = round(title_overlap * 100.0, 1)

        enriched = dict(job)
        enriched["match_score"] = min(score, 100.0)
        enriched["matched_skills"] = matched
        enriched["missing_skills"] = missing
        enriched["jd_skill_count"] = len(jd_skills)
        scored_jobs.append(enriched)

    scored_jobs.sort(
        key=lambda item: (item["match_score"], len(item["matched_skills"]), item["source"] == "Remotive"),
        reverse=True,
    )
    return scored_jobs
