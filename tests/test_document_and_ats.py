"""Unit tests for document parsing and ATS scoring."""

from io import BytesIO

import pytest

from src.ats_scorer import compute_ats_score
from src.document_reader import extract_resume_signals, extract_resume_text, normalize_whitespace
from src.sample_resumes import SAMPLE_RESUMES


class _DummyUpload(BytesIO):
    def __init__(self, name: str, data: bytes) -> None:
        super().__init__(data)
        self.name = name


def test_extract_txt_resume() -> None:
    sample = "Alex Dev\nPython, Docker\n"
    upload = _DummyUpload("resume.txt", sample.encode("utf-8"))
    assert extract_resume_text(upload) == sample.strip()


def test_unsupported_format_raises() -> None:
    upload = _DummyUpload("resume.png", b"fake")
    with pytest.raises(ValueError):
        extract_resume_text(upload)


def test_normalize_whitespace() -> None:
    raw = "  Python   Developer  \n\n\t Built   APIs  "
    assert normalize_whitespace(raw) == "Python Developer\nBuilt APIs"


def test_profile_links_require_real_urls() -> None:
    bare = "I have a LinkedIn and GitHub profile."
    sig_bare = extract_resume_signals(bare)
    assert sig_bare["linkedin_found"] is False
    assert sig_bare["github_found"] is False

    real = "linkedin.com/in/alex-dev | github.com/alex-dev"
    sig_real = extract_resume_signals(real)
    assert sig_real["linkedin_found"] is True
    assert sig_real["github_found"] is True


def test_ats_score_range_and_rubric_totals() -> None:
    signals = extract_resume_signals(SAMPLE_RESUMES["Full-Stack Developer (Sample)"])
    result = compute_ats_score(signals, total_skills=18)
    assert 0 <= result["total_score"] <= 100
    assert sum(check["max"] for check in result["checks"]) == 100
    assert result["total_score"] >= 80


def test_non_tech_resume_gets_fair_ats_score_without_github() -> None:
    signals = extract_resume_signals(SAMPLE_RESUMES["Digital Marketing Specialist (Sample)"])
    assert signals["github_found"] is False
    assert signals["portfolio_found"] is True
    assert signals["quantified_metrics_count"] >= 4
    result = compute_ats_score(signals, total_skills=14)
    contact_check = next(c for c in result["checks"] if c["category"] == "Contact & Links")
    assert contact_check["earned"] == 20
    assert result["total_score"] >= 85


def test_universal_currencies_and_portfolio_links() -> None:
    text = (
        "Managed ₹12L budget, €50k ad spend, and £30k revenue across 200+ leads. "
        "Portfolio: behance.net/priyadesign"
    )
    signals = extract_resume_signals(text)
    assert signals["portfolio_found"] is True
    assert signals["quantified_metrics_count"] >= 4
    assert "managed" in signals["action_verbs_found"]
