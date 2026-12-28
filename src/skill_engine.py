"""Alias-aware skill extraction and weighted career role matching."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

REQUIRED_WEIGHT = 0.75
PREFERRED_WEIGHT = 0.25

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_skills_catalog(path: Path | None = None) -> dict[str, dict[str, list[str]]]:
    target = path or (DATA_DIR / "skills_catalog.json")
    with target.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_careers(path: Path | None = None) -> list[dict[str, Any]]:
    target = path or (DATA_DIR / "careers.json")
    with target.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _alias_pattern(alias: str) -> re.Pattern[str]:
    """Build a safe boundary pattern that handles symbols like C++, C#, and .NET."""
    escaped = re.escape(alias.strip().lower())
    return re.compile(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])", re.IGNORECASE)


_URL_OR_EMAIL_RE = re.compile(
    r"https?://\S+|www\.\S+|[\w.+-]+@[\w-]+\.[\w.-]+|(?:linkedin|github|gitlab)\.com/\S+",
    re.IGNORECASE,
)

# Case-sensitive rules for short tokens that would otherwise create heavy false positives.
_CONTEXT_PATTERNS: dict[str, re.Pattern[str]] = {
    "C": re.compile(
        r"(?:(?<![A-Za-z0-9.])C(?=\s*(?:[,/|;&)]|$))|(?<=[,/|(&]\s)C(?![A-Za-z0-9+.#]))"
    ),
    "Go": re.compile(
        r"(?<![A-Za-z0-9.])Go(?![A-Za-z0-9-])(?!\s+(?:to|for|with|beyond|above|into|live|through|ahead|back|down|up|over|out|away|on|in|at|from|and\s+beyond)\b)"
    ),
}


def strip_urls_and_emails(text: str) -> str:
    """Remove URLs and emails so usernames/domains don't pollute skill extraction."""
    return _URL_OR_EMAIL_RE.sub(" ", text)


def extract_skills_from_text(
    text: str,
    catalog: dict[str, dict[str, list[str]]],
) -> dict[str, list[str]]:
    """Return canonical skill names grouped by category."""
    found_by_category: dict[str, list[str]] = {}
    if not text or not text.strip():
        return found_by_category

    sanitized_text = strip_urls_and_emails(text)
    lower_text = sanitized_text.lower()
    for category, skills in catalog.items():
        matched: list[str] = []
        for canonical_name, aliases in skills.items():
            found = False
            for alias in aliases:
                if _alias_pattern(alias).search(lower_text):
                    found = True
                    break
            if not found and canonical_name in _CONTEXT_PATTERNS:
                if _CONTEXT_PATTERNS[canonical_name].search(sanitized_text):
                    found = True
            if found:
                matched.append(canonical_name)
        if matched:
            found_by_category[category] = sorted(matched)
    return found_by_category


def flatten_skills(categorized_skills: dict[str, list[str]]) -> list[str]:
    unique = {skill for group in categorized_skills.values() for skill in group}
    return sorted(unique)


def score_role(candidate_skills: set[str], role: dict[str, Any]) -> dict[str, Any]:
    """Calculate weighted match score giving higher priority to required skills."""
    required = list(role.get("required", []))
    preferred = list(role.get("preferred", []))

    req_matched = [s for s in required if s in candidate_skills]
    req_missing = [s for s in required if s not in candidate_skills]
    pref_matched = [s for s in preferred if s in candidate_skills]
    pref_missing = [s for s in preferred if s not in candidate_skills]

    req_ratio = (len(req_matched) / len(required)) if required else 1.0
    pref_ratio = (len(pref_matched) / len(preferred)) if preferred else 1.0

    if preferred:
        weighted = (req_ratio * REQUIRED_WEIGHT + pref_ratio * PREFERRED_WEIGHT) * 100.0
    else:
        weighted = req_ratio * 100.0

    return {
        "role": role["role"],
        "summary": role.get("summary", ""),
        "match_score": round(weighted, 1),
        "required_matched": req_matched,
        "required_missing": req_missing,
        "preferred_matched": pref_matched,
        "preferred_missing": pref_missing,
        "found_skills": req_matched + pref_matched,
        "missing_skills": req_missing + pref_missing,
    }


def match_careers(
    candidate_skills: list[str],
    careers: list[dict[str, Any]],
    custom_jd_text: str = "",
    catalog: dict[str, dict[str, list[str]]] | None = None,
) -> list[dict[str, Any]]:
    """Rank all career tracks (plus an optional pasted custom job description)."""
    candidate_set = set(candidate_skills)
    all_roles = list(careers)

    if custom_jd_text.strip() and catalog:
        jd_cats = extract_skills_from_text(custom_jd_text, catalog)
        jd_skills = flatten_skills(jd_cats)
        if jd_skills:
            all_roles.insert(
                0,
                {
                    "role": "Custom Target Job",
                    "summary": "Dynamically built from the job description you pasted in the sidebar.",
                    "required": jd_skills,
                    "preferred": [],
                },
            )

    scored = [score_role(candidate_set, role) for role in all_roles]
    scored.sort(key=lambda item: (item["match_score"], len(item["required_matched"])), reverse=True)
    return scored
