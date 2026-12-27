"""Document parsing and lightweight resume metadata extraction."""

from __future__ import annotations

import re
from io import BytesIO
from typing import Any

from docx import Document
from pypdf import PdfReader


def extract_resume_text(uploaded_file: Any) -> str:
    """Extract plain text from an uploaded PDF, DOCX, or TXT file."""
    filename = getattr(uploaded_file, "name", "").lower()
    raw_bytes = uploaded_file.getvalue()

    if filename.endswith(".pdf"):
        reader = PdfReader(BytesIO(raw_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()

    if filename.endswith(".docx"):
        doc = Document(BytesIO(raw_bytes))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Also include text inside tables (common in modern resume layouts)
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    paragraphs.append(row_text)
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
    linkedin_found = bool(re.search(r"linkedin\.com/in/|linkedin", text, re.IGNORECASE))
    github_found = bool(re.search(r"github\.com/|github", text, re.IGNORECASE))

    section_patterns = {
        "Summary / Profile": r"\b(summary|objective|profile|about me)\b",
        "Experience": r"\b(experience|work history|employment|internship)\b",
        "Education": r"\b(education|university|bachelor|master|degree|b\.?tech|b\.?sc|m\.?sc)\b",
        "Projects": r"\b(projects|portfolio|open source)\b",
        "Skills": r"\b(skills|technologies|tech stack|competencies)\b",
    }
    sections_present = {
        name: bool(re.search(pattern, text, re.IGNORECASE))
        for name, pattern in section_patterns.items()
    }

    quantified_hits = re.findall(r"\b\d+(?:\.\d+)?%|\b\d+\+?\s*(?:users|clients|requests|ms|x|k|m|million|hours|days|projects|models|pipelines)\b|\$\d+", text, re.IGNORECASE)

    action_verbs = [
        "built", "developed", "designed", "implemented", "led", "created",
        "optimized", "automated", "deployed", "reduced", "increased", "improved",
        "architected", "engineered", "launched", "migrated", "maintained", "analyzed",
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
        "sections_present": sections_present,
        "quantified_metrics_count": len(quantified_hits),
        "action_verbs_found": verbs_found,
    }
