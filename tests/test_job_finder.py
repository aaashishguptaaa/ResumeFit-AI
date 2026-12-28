"""Unit tests for safe job portal deep links, normalization, and match ranking."""

from src.job_finder import (
    _strip_html,
    build_portal_links,
    normalize_arbeitnow_jobs,
    normalize_remotive_jobs,
    score_live_jobs,
)
from src.skill_engine import load_skills_catalog


def test_strip_html_cleans_markup_and_entities() -> None:
    raw = "<p>Build <b>REST APIs</b> &amp; Python services.</p>"
    assert _strip_html(raw) == "Build REST APIs & Python services."


def test_build_portal_links_generates_expected_urls() -> None:
    links = build_portal_links(
        role_name="Software Engineer Intern",
        location="Bengaluru",
        remote_only=True,
        top_skills=["Python", "Docker"],
    )
    by_name = {item["portal"]: item["url"] for item in links}
    assert set(by_name.keys()) == {
        "LinkedIn Jobs",
        "Naukri.com",
        "Indeed",
        "Internshala",
        "Wellfound",
        "Google Jobs",
    }
    assert "f_WT=2" in by_name["LinkedIn Jobs"]
    assert "Bengaluru" in by_name["LinkedIn Jobs"]
    assert "naukri.com/software-engineer-intern-jobs-in-bengaluru" in by_name["Naukri.com"]
    assert "wfhType=2" in by_name["Naukri.com"]
    assert "in.indeed.com" in by_name["Indeed"]
    assert "internshala.com/internships/keywords-software-engineer-intern/" in by_name["Internshala"]
    assert "wellfound.com/jobs?query=" in by_name["Wellfound"]
    assert "ibp=htl;jobs" in by_name["Google Jobs"]


def test_build_portal_links_uses_global_indeed_and_jobs_path() -> None:
    links = build_portal_links(role_name="Digital Marketing Specialist", location="London")
    by_name = {item["portal"]: item["url"] for item in links}
    assert "www.indeed.com" in by_name["Indeed"]
    assert "internshala.com/jobs/keywords-digital-marketing-specialist/" in by_name["Internshala"]


def test_normalize_remotive_and_arbeitnow_payloads() -> None:
    remotive_payload = {
        "jobs": [
            {
                "title": "Backend Engineer",
                "company_name": "Acme Corp",
                "candidate_required_location": "Worldwide",
                "salary": "$90k-$120k",
                "job_type": "full_time",
                "publication_date": "2026-12-01T10:00:00",
                "tags": ["python", "docker"],
                "description": "<p>Python, FastAPI, Docker, PostgreSQL.</p>",
                "url": "https://remotive.com/job/123",
            }
        ]
    }
    rem_jobs = normalize_remotive_jobs(remotive_payload)
    assert len(rem_jobs) == 1
    assert rem_jobs[0]["source"] == "Remotive"
    assert rem_jobs[0]["job_type"] == "Full Time"
    assert rem_jobs[0]["posted_at"] == "2026-12-01"
    assert "<p>" not in rem_jobs[0]["description"]

    arbeitnow_payload = {
        "data": [
            {
                "title": "Data Analyst",
                "company_name": "MetricLab",
                "location": "Berlin",
                "remote": False,
                "job_types": ["full-time"],
                "tags": ["sql"],
                "description": "<div>SQL, Pandas, Excel</div>",
                "url": "https://www.arbeitnow.com/job/456",
            }
        ]
    }
    arb_jobs = normalize_arbeitnow_jobs(arbeitnow_payload)
    assert len(arb_jobs) == 1
    assert arb_jobs[0]["source"] == "Arbeitnow"
    assert arb_jobs[0]["remote"] is False


def test_score_live_jobs_ranks_and_deduplicates() -> None:
    catalog = load_skills_catalog()
    raw_jobs = [
        {
            "title": "Python Backend Engineer",
            "company": "Alpha",
            "location": "Remote",
            "remote": True,
            "salary": "",
            "job_type": "Full Time",
            "posted_at": "",
            "tags": ["python"],
            "description": "Python, FastAPI, Docker, PostgreSQL",
            "summary_snippet": "Python...",
            "url": "https://example.com/1",
            "source": "Remotive",
        },
        # Duplicate entry should be removed
        {
            "title": "Python Backend Engineer",
            "company": "Alpha",
            "location": "Remote",
            "remote": True,
            "salary": "",
            "job_type": "Full Time",
            "posted_at": "",
            "tags": ["python"],
            "description": "Python, FastAPI, Docker, PostgreSQL",
            "summary_snippet": "Python...",
            "url": "https://example.com/1-dup",
            "source": "Arbeitnow",
        },
        {
            "title": "Graphic Designer",
            "company": "Beta",
            "location": "Berlin",
            "remote": False,
            "salary": "",
            "job_type": "Full Time",
            "posted_at": "",
            "tags": ["design"],
            "description": "Adobe Photoshop, Illustrator, InDesign",
            "summary_snippet": "Photoshop...",
            "url": "https://example.com/2",
            "source": "Arbeitnow",
        },
    ]

    ranked = score_live_jobs(
        jobs=raw_jobs,
        candidate_skills=["Python", "FastAPI", "Docker", "PostgreSQL"],
        target_role="Backend Engineer",
        catalog=catalog,
    )
    assert len(ranked) == 2
    assert ranked[0]["company"] == "Alpha"
    assert ranked[0]["match_score"] == 100.0
    assert ranked[1]["company"] == "Beta"
    assert ranked[1]["match_score"] == 0.0

    remote_only = score_live_jobs(
        jobs=raw_jobs,
        candidate_skills=["Python"],
        target_role="Backend Engineer",
        catalog=catalog,
        remote_only=True,
    )
    assert len(remote_only) == 1
    assert remote_only[0]["company"] == "Alpha"
