"""Heuristic ATS readiness scoring (0-100) with actionable checklist."""

from __future__ import annotations

from typing import Any


def compute_ats_score(signals: dict[str, Any], total_skills: int) -> dict[str, Any]:
    """Compute a transparent 100-point ATS readiness breakdown."""
    checks: list[dict[str, Any]] = []
    score = 0

    # 1. Contact details (20 pts)
    contact_pts = 0
    if signals.get("email_found"):
        contact_pts += 7
    if signals.get("phone_found"):
        contact_pts += 5
    if signals.get("linkedin_found"):
        contact_pts += 4
    if signals.get("portfolio_found") or signals.get("github_found"):
        contact_pts += 4
    score += contact_pts
    checks.append({
        "category": "Contact & Links",
        "earned": contact_pts,
        "max": 20,
        "passed": contact_pts >= 16,
        "tip": (
            "Great—your core contact details and profile links are visible."
            if contact_pts >= 16
            else "Include email, phone, LinkedIn, and a portfolio/GitHub/website URL in plain text."
        ),
    })

    # 2. Core sections (25 pts)
    sections = signals.get("sections_present", {})
    present_count = sum(1 for v in sections.values() if v)
    section_pts = present_count * 5
    score += section_pts
    missing_sections = [k for k, v in sections.items() if not v]
    checks.append({
        "category": "Core Sections",
        "earned": section_pts,
        "max": 25,
        "passed": len(missing_sections) == 0,
        "tip": (
            "All standard ATS sections detected."
            if not missing_sections
            else f"Add clear headings for: {', '.join(missing_sections)}."
        ),
    })

    # 3. Quantified achievements (20 pts)
    quant_count = int(signals.get("quantified_metrics_count", 0))
    quant_pts = min(quant_count * 4, 20)
    score += quant_pts
    checks.append({
        "category": "Measurable Impact",
        "earned": quant_pts,
        "max": 20,
        "passed": quant_count >= 4,
        "tip": (
            f"Found {quant_count} measurable impact metrics."
            if quant_count >= 4
            else "Add numbers, percentages, budgets, revenue, leads, or volume figures to bullet points."
        ),
    })

    # 4. Action verbs (15 pts)
    verb_count = len(signals.get("action_verbs_found", []))
    verb_pts = min(verb_count * 2, 15)
    score += verb_pts
    checks.append({
        "category": "Action Verbs",
        "earned": verb_pts,
        "max": 15,
        "passed": verb_count >= 6,
        "tip": (
            f"Strong phrasing with {verb_count} action verbs detected."
            if verb_count >= 6
            else "Start bullets with strong verbs like Managed, Built, Led, Delivered, Grew, or Optimized."
        ),
    })

    # 5. Skill density (10 pts)
    skill_pts = min(total_skills, 10)
    score += skill_pts
    checks.append({
        "category": "Skill Coverage",
        "earned": skill_pts,
        "max": 10,
        "passed": total_skills >= 8,
        "tip": (
            f"Detected {total_skills} distinct role-relevant skills."
            if total_skills >= 8
            else "List more specific tools, methodologies, or competencies relevant to your target role."
        ),
    })

    # 6. Ideal length (10 pts)
    word_count = int(signals.get("word_count", 0))
    if 280 <= word_count <= 950:
        len_pts = 10
        len_tip = f"Good length ({word_count} words)—concise and scannable."
        len_ok = True
    elif 180 <= word_count <= 1200:
        len_pts = 6
        len_tip = f"Acceptable length ({word_count} words). Aim for 300–900 words for optimal readability."
        len_ok = False
    else:
        len_pts = 3
        len_tip = f"Resume length ({word_count} words) is outside the typical 300–900 word sweet spot."
        len_ok = False
    score += len_pts
    checks.append({
        "category": "Document Length",
        "earned": len_pts,
        "max": 10,
        "passed": len_ok,
        "tip": len_tip,
    })

    return {
        "total_score": min(score, 100),
        "checks": checks,
    }
