"""Direct Google Gemini SDK helper for learning roadmaps and resume coaching."""

from __future__ import annotations

import os
from typing import Any

from google import genai

DEFAULT_MODEL_CANDIDATES = [
    "gemini-3.5-flash",
    "gemini-2.5-flash",
    "gemini-flash-latest",
]


def _model_candidates() -> list[str]:
    override = os.getenv("GEMINI_MODEL", "").strip()
    if override:
        return [override] + [m for m in DEFAULT_MODEL_CANDIDATES if m != override]
    return list(DEFAULT_MODEL_CANDIDATES)


def _generate_with_fallback(api_key: str, prompt: str) -> str:
    if not api_key:
        return "Gemini API key is missing. Add `GEMINI_API_KEY` in your `.env` file or Streamlit Secrets."

    client = genai.Client(api_key=api_key)
    last_error: Exception | None = None
    for model_name in _model_candidates():
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
            )
            if response and response.text:
                return response.text.strip()
        except Exception as exc:
            last_error = exc
            continue

    return f"Unable to generate a response from Gemini right now. Last error: {last_error}"


def build_study_roadmap(
    role_name: str,
    required_missing: list[str],
    preferred_missing: list[str],
    api_key: str,
) -> str:
    """Generate a tailored 4-week learning roadmap focusing on missing skills."""
    if not required_missing and not preferred_missing:
        return "You already match all required and preferred skills tracked for this role! Focus on deepening system design, portfolio projects, and interview storytelling."

    req_str = ", ".join(required_missing) if required_missing else "None"
    pref_str = ", ".join(preferred_missing) if preferred_missing else "None"

    prompt = f"""You are a pragmatic senior engineering mentor.
Create a focused 4-week study roadmap for a candidate aiming for: {role_name}.

Priority gaps (Required skills missing): {req_str}
Bonus gaps (Preferred skills missing): {pref_str}

Format cleanly in Markdown with:
- A brief 2-sentence overview of learning strategy.
- **Week 1** through **Week 4**, each containing:
  - **Focus:** main topics/skills
  - **Hands-on Task:** one small, concrete deliverable or mini-project
  - **Proof for Resume:** one example bullet point they can add after finishing it
Keep it concise, practical, and free of fluff."""
    return _generate_with_fallback(api_key, prompt)


def ask_resume_coach(
    user_question: str,
    history: list[dict[str, str]],
    resume_text: str,
    role_result: dict[str, Any],
    ats_result: dict[str, Any],
    roadmap_text: str,
    api_key: str,
) -> str:
    """Answer a multi-turn coaching question using full resume and ATS context."""
    transcript_lines = []
    for msg in history[-8:]:
        speaker = "Candidate" if msg["role"] == "user" else "Coach"
        transcript_lines.append(f"{speaker}: {msg['content']}")
    transcript = "\n".join(transcript_lines) if transcript_lines else "No prior messages."

    prompt = f"""You are ResumeFit AI, a crisp, practical technical resume coach.

TARGET ROLE: {role_result['role']}
WEIGHTED MATCH SCORE: {role_result['match_score']}%
ATS READINESS SCORE: {ats_result['total_score']}/100
REQUIRED SKILLS MATCHED: {', '.join(role_result['required_matched']) or 'None'}
REQUIRED SKILLS MISSING: {', '.join(role_result['required_missing']) or 'None'}
PREFERRED SKILLS MISSING: {', '.join(role_result['preferred_missing']) or 'None'}

GENERATED ROADMAP (if available):
{(roadmap_text or 'Not generated yet.')[:1800]}

RESUME TEXT EXCERPT:
\"\"\"
{resume_text[:4000]}
\"\"\"

RECENT CONVERSATION:
{transcript}

CANDIDATE QUESTION:
{user_question}

INSTRUCTIONS:
- Be specific, direct, and grounded in the candidate's actual resume text.
- When rewriting bullets, use strong action verbs + realistic measurable placeholders (e.g., [X%]).
- Never fabricate fake work experience.
- Use clean Markdown formatting with short bullets."""
    return _generate_with_fallback(api_key, prompt)
