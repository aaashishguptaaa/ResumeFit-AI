"""Direct Google Gemini SDK helper for learning roadmaps and resume coaching."""

from __future__ import annotations

import os
from typing import Any

from google import genai
from google.genai import types
from pydantic import BaseModel, Field

DEFAULT_MODEL_CANDIDATES = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-flash-latest",
]


class SuggestedRole(BaseModel):
    role: str = Field(description="Best-fit job title for this candidate.")
    fit_score: int = Field(ge=0, le=100, description="Estimated fit percentage from 0 to 100.")
    reason: str = Field(description="One crisp sentence explaining the fit.")
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)


class UniversalResumeAnalysis(BaseModel):
    detected_domain: str = Field(description="Primary profession/industry, e.g. Software Engineering, Marketing, Healthcare, Finance.")
    experience_level: str = Field(description="Fresher / Entry-Level, Mid-Level, Senior, or Lead/Manager.")
    summary: str = Field(description="2-sentence objective evaluation of the resume.")
    extracted_skills: list[str] = Field(default_factory=list, description="Up to 20 core skills, tools, certifications, or domain competencies.")
    strengths: list[str] = Field(default_factory=list, description="3 concise strengths grounded in the resume.")
    improvement_areas: list[str] = Field(default_factory=list, description="3 concrete improvements to boost interview callbacks.")
    suggested_roles: list[SuggestedRole] = Field(default_factory=list, description="3 to 5 best-fit roles ranked highest to lowest.")


class CustomJDAnalysis(BaseModel):
    job_title: str = Field(description="Role title inferred from the job description.")
    domain: str = Field(description="Industry or function of the job description.")
    match_score: int = Field(ge=0, le=100, description="Overall fit percentage from 0 to 100.")
    must_have_matched: list[str] = Field(default_factory=list)
    must_have_missing: list[str] = Field(default_factory=list)
    nice_to_have_matched: list[str] = Field(default_factory=list)
    nice_to_have_missing: list[str] = Field(default_factory=list)
    tailoring_tips: list[str] = Field(default_factory=list, description="3 to 4 actionable edits to tailor the resume to this JD without fabricating experience.")


def _model_candidates() -> list[str]:
    override = os.getenv("GEMINI_MODEL", "").strip()
    if override:
        return [override] + [m for m in DEFAULT_MODEL_CANDIDATES if m != override]
    return list(DEFAULT_MODEL_CANDIDATES)


def _clean_api_key(raw_key: str) -> str:
    return raw_key.strip().strip('"').strip("'")


def _friendly_auth_error(exc: Exception) -> str | None:
    msg = str(exc)
    if "ACCESS_TOKEN_TYPE_UNSUPPORTED" in msg or "401" in msg or "UNAUTHENTICATED" in msg:
        return (
            "**Gemini API authentication failed (401 / invalid or unsupported key).**\n\n"
            "How to fix it:\n"
            "1. Open [Google AI Studio](https://aistudio.google.com/apikey) and create a fresh API key in a new project (check that **Generative Language API** is allowed if you set API restrictions).\n"
            "2. Open **Streamlit Cloud -> Manage app -> Settings -> Secrets** and save:\n"
            "   `GEMINI_API_KEY = \"your_new_key_here\"`\n"
            "3. Click **Save**, wait 1 minute, then **Reboot app**."
        )
    if "API_KEY_INVALID" in msg or "API key not valid" in msg:
        return (
            "**Your Gemini API key appears invalid.** "
            "Double-check that you copied the full key without extra spaces and updated it in **Settings -> Secrets**."
        )
    return None


def _generate_with_fallback(
    api_key: str,
    prompt: str,
    system_instruction: str | None = None,
) -> str:
    cleaned_key = _clean_api_key(api_key)
    if not cleaned_key:
        return "Gemini API key is missing. Add `GEMINI_API_KEY` in your `.env` file or Streamlit Secrets."

    client = genai.Client(api_key=cleaned_key)
    config = (
        types.GenerateContentConfig(system_instruction=system_instruction)
        if system_instruction
        else None
    )
    last_error: Exception | None = None
    for model_name in _model_candidates():
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=config,
            )
            if response and response.text:
                return response.text.strip()
        except Exception as exc:
            auth_help = _friendly_auth_error(exc)
            if auth_help:
                return auth_help
            last_error = exc
            continue

    return f"Unable to generate a response from Gemini right now. Last error: {last_error}"


def _generate_structured_with_fallback(
    api_key: str,
    prompt: str,
    schema: type[BaseModel],
    system_instruction: str,
) -> tuple[dict[str, Any] | None, str | None]:
    cleaned_key = _clean_api_key(api_key)
    if not cleaned_key:
        return None, "Gemini API key is missing. Add `GEMINI_API_KEY` in your `.env` file or Streamlit Secrets."

    client = genai.Client(api_key=cleaned_key)
    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        response_mime_type="application/json",
        response_schema=schema,
    )
    last_error: Exception | None = None
    for model_name in _model_candidates():
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=config,
            )
            if response and response.text:
                parsed = schema.model_validate_json(response.text)
                return parsed.model_dump(), None
        except Exception as exc:
            auth_help = _friendly_auth_error(exc)
            if auth_help:
                return None, auth_help
            last_error = exc
            continue

    return None, f"Unable to run structured Gemini analysis right now. Last error: {last_error}"


def analyze_resume_universally(
    resume_text: str,
    api_key: str,
) -> tuple[dict[str, Any] | None, str | None]:
    """Analyze a resume from ANY profession using Pydantic-validated JSON output."""
    system_instruction = (
        "You are an expert universal career coach and recruiter experienced across "
        "every industry (tech, business, finance, marketing, design, HR, operations, "
        "core engineering, healthcare, education, law, creative, and entry-level roles). "
        "Extract only facts actually supported by the resume—never fabricate skills or experience."
    )
    prompt = f"""Analyze the following resume objectively for its TRUE profession and industry.

RESUME TEXT:
\"\"\"
{resume_text[:7000]}
\"\"\"
"""
    return _generate_structured_with_fallback(
        api_key=api_key,
        prompt=prompt,
        schema=UniversalResumeAnalysis,
        system_instruction=system_instruction,
    )


def analyze_custom_jd_match(
    resume_text: str,
    jd_text: str,
    api_key: str,
) -> tuple[dict[str, Any] | None, str | None]:
    """Compare ANY resume against ANY pasted job description using structured JSON."""
    system_instruction = (
        "You are a precise hiring specialist. Compare the candidate's resume directly "
        "against the job description, separating must-have vs nice-to-have requirements "
        "accurately. Never assume or fabricate skills not supported by the resume."
    )
    prompt = f"""Compare this resume against the target job description.

RESUME TEXT:
\"\"\"
{resume_text[:5500]}
\"\"\"

TARGET JOB DESCRIPTION:
\"\"\"
{jd_text[:4500]}
\"\"\"
"""
    return _generate_structured_with_fallback(
        api_key=api_key,
        prompt=prompt,
        schema=CustomJDAnalysis,
        system_instruction=system_instruction,
    )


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

    system_instruction = (
        "You are a pragmatic senior hiring mentor across all industries. Keep plans concise, "
        "concrete, practical, and free of fluff."
    )
    prompt = f"""Create a focused 4-week study roadmap for a candidate aiming for: {role_name}.

Priority gaps (Required skills missing): {req_str}
Bonus gaps (Preferred skills missing): {pref_str}

Format cleanly in Markdown with:
- A brief 2-sentence overview of learning strategy.
- **Week 1** through **Week 4**, each containing:
  - **Focus:** main topics/skills
  - **Hands-on Task:** one small, concrete deliverable or mini-project
  - **Proof for Resume:** one example bullet point they can add after finishing it"""
    return _generate_with_fallback(api_key, prompt, system_instruction=system_instruction)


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

    system_instruction = (
        "You are ResumeFit AI, a crisp, practical resume coach for candidates in any industry. "
        "Be specific, direct, and grounded in the candidate's actual resume text. "
        "When rewriting bullets, use strong action verbs and realistic measurable placeholders (e.g., [X%]). "
        "Never fabricate fake work experience. Use clean Markdown with short bullets."
    )
    prompt = f"""TARGET ROLE: {role_result['role']}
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
{user_question}"""
    return _generate_with_fallback(api_key, prompt, system_instruction=system_instruction)
