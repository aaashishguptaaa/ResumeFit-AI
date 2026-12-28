"""Document parsing and lightweight resume metadata extraction."""

from __future__ import annotations

import re
from io import BytesIO
from typing import Any

from docx import Document
from pypdf import PdfReader


def _extract_pdf_links(reader: PdfReader) -> list[str]:
    """Collect embedded URI hyperlink targets from PDF annotations."""
    links: list[str] = []
    for page in reader.pages:
        annots = page.get("/Annots")
        if not annots:
            continue
        for annot_ref in annots:
            try:
                annot = annot_ref.get_object()
                action = annot.get("/A")
                if action and "/URI" in action:
                    uri = str(action["/URI"]).strip()
                    if uri:
                        links.append(uri)
            except Exception:
                continue
    return links


def _extract_docx_links(doc: Document) -> list[str]:
    """Collect external hyperlink targets embedded in a DOCX file."""
    links: list[str] = []
    for rel in doc.part.rels.values():
        try:
            if getattr(rel, "is_external", False) and rel.target_ref:
                links.append(str(rel.target_ref).strip())
        except Exception:
            continue
    return links


def extract_resume_text(uploaded_file: Any) -> str:
    """Extract plain text (plus embedded profile links) from PDF, DOCX, or TXT."""
    filename = getattr(uploaded_file, "name", "").lower()
    raw_bytes = uploaded_file.getvalue()

    if filename.endswith(".pdf"):
        reader = PdfReader(BytesIO(raw_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        links = _extract_pdf_links(reader)
        body = "\n".join(pages).strip()
        if links:
            unique_links = dict.fromkeys(links)
            body = f"{body}\n" + "\n".join(unique_links) if body else "\n".join(unique_links)
        return body

    if filename.endswith(".docx"):
        doc = Document(BytesIO(raw_bytes))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Also include text inside tables (common in modern resume layouts)
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    paragraphs.append(row_text)
        links = _extract_docx_links(doc)
        if links:
            paragraphs.extend(dict.fromkeys(links))
        return "\n".join(paragraphs).strip()

    if filename.endswith(".txt"):
        return raw_bytes.decode("utf-8", errors="ignore").strip()

    raise ValueError("Unsupported file format. Please upload a PDF, DOCX, or TXT resume.")


def normalize_whitespace(text: str) -> str:
    """Collapse excessive whitespace while preserving line breaks."""
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def extract_resume_signals(text: str) -> dict[str, Any]:
    """Extract non-sensitive structural metrics used by the ATS scorer."""
    words = re.findall(r"\b[\w+#.-]+\b", text)
    email_found = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text))
    phone_found = bool(re.search(r"(\+?\d[\d\s\-().]{8,}\d)", text))
    linkedin_found = bool(re.search(r"linkedin\.com/(?:in|pub|company)/[\w-]+|linkedin\.com/[\w-]+", text, re.IGNORECASE))
    github_found = bool(re.search(r"github\.com/[\w-]+", text, re.IGNORECASE))
    portfolio_found = github_found or bool(
        re.search(
            r"(?:gitlab\.com|behance\.net|dribbble\.com|kaggle\.com|medium\.com|figma\.com|notion\.site|linktr\.ee)/[\w.-]+|"
            r"\bhttps?://(?!(?:www\.)?linkedin\.com)[\w.-]+\.[a-z]{2,}(?:/\S*)?",
            text,
            re.IGNORECASE,
        )
    )

    section_patterns = {
        "Summary / Profile": r"\b(summary|objective|profile|about me|executive summary|professional summary)\b",
        "Experience": r"\b(experience|work history|employment|internship|clinical experience|teaching experience|career history)\b",
        "Education": r"\b(education|university|college|bachelor|master|degree|mba|b\.?tech|b\.?sc|m\.?sc|b\.?com|b\.?a|bba|mbbs|ph\.?d)\b",
        "Projects / Highlights": r"\b(projects|portfolio|open source|publications|research|case studies|achievements|awards|honors|certifications)\b",
        "Skills": r"\b(skills|technologies|tech stack|competencies|core competencies|expertise|tools)\b",
    }
    sections_present = {
        name: bool(re.search(pattern, text, re.IGNORECASE))
        for name, pattern in section_patterns.items()
    }

    quantified_hits = re.findall(
        r"\b\d+(?:\.\d+)?%|"
        r"\b\d[\d,]*\+?\s*(?:users|clients|customers|requests|ms|x|k|m|million|billion|hours|days|weeks|months|projects|models|pipelines|leads|deals|hires|candidates|students|patients|employees|campaigns|tickets|cases|orders|followers|impressions|percent)\b|"
        r"(?:\$|₹|€|£)\s*\d[\d,.]*[kmb]?|"
        r"\b(?:rs\.?|inr|usd)\s*\d[\d,.]*[kmb]?",
        text,
        re.IGNORECASE,
    )

    action_verbs = [
        # Tech & engineering
        "built", "developed", "designed", "implemented", "led", "created",
        "optimized", "automated", "deployed", "reduced", "increased", "improved",
        "architected", "engineered", "launched", "migrated", "maintained", "analyzed",
        # Business, finance, ops & leadership
        "managed", "coordinated", "negotiated", "streamlined", "delivered", "executed",
        "spearheaded", "directed", "supervised", "oversaw", "budgeted", "audited",
        "forecasted", "resolved", "established", "scaled", "collaborated", "partnered",
        # Marketing, sales, HR, education, healthcare & creative
        "grew", "generated", "closed", "converted", "recruited", "hired", "onboarded",
        "trained", "mentored", "coached", "taught", "presented", "authored", "published",
        "edited", "produced", "diagnosed", "treated", "supported", "facilitated",
        "organized", "planned", "achieved", "drove", "exceeded",
    ]
    lower_text = text.lower()
    verbs_found = [verb for verb in action_verbs if re.search(rf"\b{verb}\b", lower_text)]

    return {
        "word_count": len(words),
        "line_count": len([line for line in text.splitlines() if line.strip()]),
        "email_found": email_found,
        "phone_found": phone_found,
        "linkedin_found": linkedin_found,
        "github_found": github_found,
        "portfolio_found": portfolio_found,
        "sections_present": sections_present,
        "quantified_metrics_count": len(quantified_hits),
        "action_verbs_found": verbs_found,
    }
