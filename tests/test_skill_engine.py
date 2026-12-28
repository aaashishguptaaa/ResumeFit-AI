"""Unit tests for alias-aware skill extraction and weighted career matching."""

from src.sample_resumes import SAMPLE_RESUMES
from src.skill_engine import (
    extract_skills_from_text,
    flatten_skills,
    load_careers,
    load_skills_catalog,
    match_careers,
    score_role,
)


def _skills(text: str) -> set[str]:
    catalog = load_skills_catalog()
    return set(flatten_skills(extract_skills_from_text(text, catalog)))


def test_catalog_and_careers_load() -> None:
    catalog = load_skills_catalog()
    careers = load_careers()
    assert len(catalog) >= 7
    assert len(careers) >= 11
    all_catalog_skills = {skill for group in catalog.values() for skill in group}
    for career in careers:
        for req in career["required"] + career["preferred"]:
            assert req in all_catalog_skills, f"Missing '{req}' from catalog for {career['role']}"


def test_no_false_positive_for_c_and_go() -> None:
    text = (
        "B.Sc. in Computer Science. Grade C in elective. "
        "We go live every Friday and love go-to-market strategy."
    )
    found = _skills(text)
    assert "C" not in found
    assert "Go" not in found


def test_positive_matches_for_c_cpp_csharp_dotnet_and_go() -> None:
    text = "Languages: C, C++, C#, Go, Python. Built services with .NET and Golang."
    found = _skills(text)
    assert {"C", "C++", "C#", ".NET", "Go", "Python"}.issubset(found)


def test_urls_and_emails_do_not_pollute_skills() -> None:
    text = "Contact: react.dev@example.com | github.com/aws-docker-user | linkedin.com/in/python"
    found = _skills(text)
    assert "Git" not in found
    assert "React" not in found
    assert "AWS" not in found
    assert "Docker" not in found
    assert "Python" not in found


def test_oauth_jwt_does_not_match_generic_authentication() -> None:
    found = _skills("Implemented user authentication and password reset.")
    assert "OAuth / JWT" not in found

    found_real = _skills("Implemented OAuth2 and JWT access tokens.")
    assert "OAuth / JWT" in found_real


def test_sample_resumes_rank_expected_roles_first() -> None:
    catalog = load_skills_catalog()
    careers = load_careers()

    fs_skills = flatten_skills(extract_skills_from_text(SAMPLE_RESUMES["Full-Stack Developer (Sample)"], catalog))
    fs_ranked = match_careers(fs_skills, careers)
    assert fs_ranked[0]["role"] == "Full-Stack Developer"

    ml_skills = flatten_skills(extract_skills_from_text(SAMPLE_RESUMES["AI / ML Engineer (Sample)"], catalog))
    ml_ranked = match_careers(ml_skills, careers)
    assert ml_ranked[0]["role"] == "AI / ML Engineer"

    mkt_skills = flatten_skills(extract_skills_from_text(SAMPLE_RESUMES["Digital Marketing Specialist (Sample)"], catalog))
    mkt_ranked = match_careers(mkt_skills, careers)
    assert mkt_ranked[0]["role"] == "Digital Marketing Specialist"


def test_non_tech_domain_skills_detected() -> None:
    finance_found = _skills("CPA with Financial Modeling, SAP, Tally, Auditing, and Microsoft Excel.")
    assert {"Financial Modeling", "SAP", "Tally", "Auditing", "Microsoft Excel"}.issubset(finance_found)

    hr_found = _skills("Managed Talent Acquisition, Recruitment, Onboarding, and Payroll.")
    assert {"Talent Acquisition", "Recruitment", "Onboarding", "Payroll"}.issubset(hr_found)

    eng_found = _skills("Mechanical design using AutoCAD, SolidWorks, ANSYS, and MATLAB.")
    assert {"AutoCAD", "SolidWorks", "ANSYS", "MATLAB"}.issubset(eng_found)

    health_found = _skills("Experienced in Patient Care, Clinical Documentation, HIPAA, and EHR.")
    assert {"Patient Care", "Clinical Documentation", "HIPAA", "EHR / EMR"}.issubset(health_found)


def test_weighted_scoring_prioritizes_required_skills() -> None:
    role = {
        "role": "Test Role",
        "required": ["Python", "SQL"],
        "preferred": ["Docker", "AWS"],
    }
    res = score_role({"Python", "SQL"}, role)
    assert res["match_score"] == 75.0
    assert res["required_missing"] == []
    assert res["preferred_missing"] == ["Docker", "AWS"]

    res_pref_only = score_role({"Docker", "AWS"}, role)
    assert res_pref_only["match_score"] == 25.0


def test_custom_jd_injected_into_matches() -> None:
    catalog = load_skills_catalog()
    careers = load_careers()
    ranked = match_careers(
        ["Python", "FastAPI", "Docker"],
        careers,
        custom_jd_text="Seeking engineer with Python, FastAPI, and Docker.",
        catalog=catalog,
    )
    custom = next(r for r in ranked if r["role"] == "Custom Target Job")
    assert custom["match_score"] == 100.0
