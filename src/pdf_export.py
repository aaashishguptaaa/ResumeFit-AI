"""Formatted PDF summary export using FPDF."""

from __future__ import annotations

import re
from typing import Any

from fpdf import FPDF


def _safe_latin1(text: str) -> str:
    return text.encode("latin-1", "replace").decode("latin-1")


def _write_markdown_block(pdf: FPDF, markdown_text: str) -> None:
    for raw_line in markdown_text.splitlines():
        line = _safe_latin1(raw_line).strip()
        if not line:
            pdf.ln(2)
            continue

        if line.startswith("#"):
            title = re.sub(r"\*\*(.*?)\*\*", r"\1", line.lstrip("#").strip())
            pdf.ln(3)
            pdf.set_font("Arial", "B", 12)
            pdf.set_text_color(49, 46, 129)
            pdf.multi_cell(0, 6, txt=title)
            pdf.set_text_color(15, 23, 42)
            continue

        cleaned = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
        if cleaned.startswith(("- ", "* ")):
            pdf.set_font("Arial", "", 10)
            pdf.multi_cell(0, 5.5, txt=f"  - {cleaned[2:]}")
        else:
            pdf.set_font("Arial", "", 10)
            pdf.multi_cell(0, 5.5, txt=cleaned)


def build_pdf_report(
    role_result: dict[str, Any],
    ats_result: dict[str, Any],
    roadmap_text: str,
) -> bytes:
    """Create a downloadable PDF summary with ATS score, skill match, and roadmap."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Header bar
    pdf.set_fill_color(15, 23, 42)
    pdf.rect(0, 0, 210, 32, "F")
    pdf.set_xy(14, 9)
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(248, 250, 252)
    pdf.cell(0, 8, txt="ResumeFit AI - Analysis Report", ln=1)
    pdf.set_x(14)
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 6, txt=f"Target Role: {_safe_latin1(role_result['role'])}", ln=1)

    pdf.set_y(42)
    pdf.set_text_color(15, 23, 42)

    # Metrics summary
    pdf.set_font("Arial", "B", 13)
    pdf.cell(0, 8, txt="Score Summary", ln=1)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 7, txt=f"Weighted Role Match: {role_result['match_score']:.1f}%", ln=1)
    pdf.cell(0, 7, txt=f"ATS Readiness Score: {ats_result['total_score']}/100", ln=1)
    pdf.ln(4)

    # Required & preferred breakdown
    sections = [
        ("Required Skills Matched", role_result["required_matched"], "None detected."),
        ("Required Skills Missing (Priority)", role_result["required_missing"], "None missing."),
        ("Preferred Skills Matched", role_result["preferred_matched"], "None detected."),
        ("Preferred Skills Missing (Bonus)", role_result["preferred_missing"], "None missing."),
    ]
    for title, items, empty_text in sections:
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(49, 46, 129)
        pdf.cell(0, 7, txt=title, ln=1)
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(15, 23, 42)
        body = ", ".join(items) if items else empty_text
        pdf.multi_cell(0, 5.5, txt=_safe_latin1(body))
        pdf.ln(3)

    # ATS Checklist
    pdf.set_font("Arial", "B", 13)
    pdf.cell(0, 8, txt="ATS Readiness Checklist", ln=1)
    for check in ats_result["checks"]:
        status = "PASS" if check["passed"] else "IMPROVE"
        pdf.set_font("Arial", "B", 10)
        pdf.cell(0, 6, txt=_safe_latin1(f"[{status}] {check['category']}: {check['earned']}/{check['max']}"), ln=1)
        pdf.set_font("Arial", "", 9.5)
        pdf.multi_cell(0, 5, txt=_safe_latin1(f"   {check['tip']}"))
        pdf.ln(1)

    # Roadmap page
    if roadmap_text and roadmap_text.strip():
        pdf.add_page()
        pdf.set_font("Arial", "B", 14)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 8, txt="4-Week Personalized Learning Roadmap", ln=1)
        pdf.ln(3)
        _write_markdown_block(pdf, roadmap_text)

    return pdf.output(dest="S").encode("latin-1", "replace")
