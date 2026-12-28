"""ResumeFit AI — Interactive resume analyzer, ATS checker, and AI career coach."""

from __future__ import annotations

import html
import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

from src.ats_scorer import compute_ats_score
from src.document_reader import extract_resume_signals, extract_resume_text, normalize_whitespace
from src.gemini_client import (
    analyze_custom_jd_match,
    analyze_resume_universally,
    ask_resume_coach,
    build_study_roadmap,
)
from src.job_finder import build_portal_links, fetch_live_jobs, score_live_jobs
from src.pdf_export import build_pdf_report
from src.sample_resumes import SAMPLE_RESUMES
from src.skill_engine import (
    extract_skills_from_text,
    flatten_skills,
    load_careers,
    load_skills_catalog,
    match_careers,
)
from src.styles import (
    inject_theme,
    render_ats_checks,
    render_badges,
    render_brand,
    render_footer,
    render_hero,
    render_kpis,
    render_ring_gauge,
    render_role_list,
    render_sample_banner,
    render_signal_matrix,
    render_skill_groups,
    render_spotlight,
    render_welcome_cards,
)

load_dotenv()


@st.cache_data(show_spinner=False)
def get_skills_catalog() -> dict[str, dict[str, list[str]]]:
    return load_skills_catalog()


@st.cache_data(show_spinner=False)
def get_careers_data() -> list[dict]:
    return load_careers()


@st.cache_data(show_spinner=False)
def get_pdf_bytes(role_result: dict, ats_result: dict, roadmap_text: str) -> bytes:
    return build_pdf_report(role_result, ats_result, roadmap_text)


@st.cache_data(show_spinner=False, ttl=600)
def get_live_jobs_cached(query: str) -> tuple[list[dict], list[str]]:
    return fetch_live_jobs(query)


def _reset_session_outputs() -> None:
    st.session_state.pop("rf_chat", None)
    st.session_state.pop("rf_roadmaps", None)
    st.session_state.pop("rf_universal_ai", None)
    st.session_state.pop("rf_jd_ai", None)
    st.session_state.pop("rf_live_jobs", None)
    st.session_state.pop("rf_live_jobs_errors", None)
    st.session_state.pop("focus_role_select", None)


def resolve_gemini_key() -> str:
    env_val = os.getenv("GEMINI_API_KEY", "").strip()
    if env_val:
        return env_val
    try:
        return str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception:
        return ""


st.set_page_config(
    page_title="ResumeFit AI — Career Match & ATS Studio",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

with st.sidebar:
    render_brand()
    st.markdown("#### Upload Resume")
    uploaded = st.file_uploader(
        "Upload PDF, DOCX, or TXT",
        type=["pdf", "docx", "txt"],
        label_visibility="collapsed",
    )

    if uploaded:
        st.session_state["active_sample"] = None

    st.markdown("#### Or Try a Sample")
    sample_names = list(SAMPLE_RESUMES.keys())
    for s_name in sample_names:
        short_label = s_name.replace(" (Sample)", "")
        if st.button(f"Try {short_label}", use_container_width=True, key=f"sb_{s_name}"):
            st.session_state["active_sample"] = s_name
            _reset_session_outputs()
            st.rerun()

    st.divider()
    st.markdown("#### Target Job Description")
    custom_jd = st.text_area(
        "Optional: paste a job post to score directly",
        height=125,
        placeholder="Paste requirements or tech stack from a job listing...",
    )

    if st.session_state.get("active_sample") and not uploaded:
        if st.button("Exit Sample Mode", use_container_width=True):
            st.session_state["active_sample"] = None
            _reset_session_outputs()
            st.rerun()

    st.divider()
    st.caption(
        "Privacy: Resumes are parsed strictly in memory for your current session and are never stored."
    )

# Resolve active resume source
active_sample = st.session_state.get("active_sample")
has_resume = bool(uploaded or active_sample)

render_hero(show_preview=not has_resume)

if not has_resume:
    render_welcome_cards()
    st.markdown("#### Preview instantly with a built-in sample")
    demo_cols = st.columns(len(SAMPLE_RESUMES))
    for col, s_name in zip(demo_cols, SAMPLE_RESUMES.keys()):
        with col:
            if st.button(f"Load {s_name}", use_container_width=True, key=f"hero_{s_name}"):
                st.session_state["active_sample"] = s_name
                _reset_session_outputs()
                st.rerun()
    render_footer()
    st.stop()

source_id = f"upload:{uploaded.name}:{uploaded.size}" if uploaded else f"sample:{active_sample}"
if st.session_state.get("rf_source_id") != source_id:
    _reset_session_outputs()
    st.session_state["rf_source_id"] = source_id

if active_sample and not uploaded:
    render_sample_banner(active_sample)

with st.spinner("Analyzing resume structure, skills, and role fit..."):
    try:
        raw_text = extract_resume_text(uploaded) if uploaded else SAMPLE_RESUMES[active_sample]
        clean_text = normalize_whitespace(raw_text)
        catalog = get_skills_catalog()
        careers = get_careers_data()
    except Exception as exc:
        st.error(f"Could not read your resume: {exc}")
        st.stop()

    if not clean_text:
        st.warning(
            "No readable text was found in this document. If this is a scanned or image-based PDF, "
            "please export it as a text-based PDF, DOCX, or TXT file."
        )
        render_footer()
        st.stop()

    categorized_skills = extract_skills_from_text(clean_text, catalog)
    all_skills = flatten_skills(categorized_skills)
    signals = extract_resume_signals(clean_text)
    ats_result = compute_ats_score(signals, len(all_skills))
    ranked_roles = match_careers(all_skills, careers, custom_jd_text=custom_jd, catalog=catalog)

if not all_skills:
    st.info(
        "No skills matched the built-in catalog for this profession yet—your full **ATS audit**, "
        "**AI Coach**, and **Universal AI** analyzer (open the **Universal AI** tab!) still work for any field."
    )

top_roles = ranked_roles[:5]
best_role = top_roles[0]
runner_up = top_roles[1] if len(top_roles) > 1 else None

render_kpis(
    skill_count=len(all_skills),
    best_role=best_role["role"] if all_skills else "Use Universal AI",
    match_score=best_role["match_score"],
    ats_score=ats_result["total_score"],
)

if all_skills:
    render_spotlight(best_role, runner_up)

role_map = {r["role"]: r for r in ranked_roles}
selected_role_name = st.selectbox(
    "Focus role for deep dive, roadmap, and coaching:",
    options=list(role_map.keys()),
    key="focus_role_select",
)
focus_role = role_map[selected_role_name]

tab_roles, tab_universal, tab_ats, tab_gaps, tab_jobs, tab_plan, tab_coach = st.tabs(
    [
        "Role Matches",
        "Universal AI",
        "ATS Checker",
        "Skill Gaps",
        "Live Jobs",
        "4-Week Roadmap",
        "AI Coach",
    ]
)

with tab_roles:
    left, right = st.columns([1.05, 1.15], gap="large")
    with left:
        st.markdown("#### Top Ranked Career Tracks")
        render_role_list(top_roles)

    with right:
        st.markdown("#### Match Score Overview")
        df_roles = pd.DataFrame({
            "Role": [r["role"] for r in top_roles],
            "Score": [r["match_score"] for r in top_roles],
        })
        bar_fig = px.bar(
            df_roles,
            x="Score",
            y="Role",
            orientation="h",
            color="Score",
            color_continuous_scale=["#22d3ee", "#6366f1", "#a855f7"],
            range_x=[0, 100],
            text_auto=".1f",
        )
        bar_fig.update_traces(textposition="outside", textfont=dict(color="#e2e8f0", size=12))
        bar_fig.update_layout(
            yaxis={"categoryorder": "total ascending", "tickfont": {"color": "#cbd5e1"}},
            xaxis={"gridcolor": "rgba(148,163,184,0.12)", "tickfont": {"color": "#94a3b8"}, "title": "Weighted Match (%)"},
            coloraxis_showscale=False,
            margin=dict(l=0, r=30, t=10, b=10),
            height=290,
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Plus Jakarta Sans, sans-serif", color="#e2e8f0"),
        )
        st.plotly_chart(bar_fig, use_container_width=True)

        if len(top_roles) >= 3:
            labels = [r["role"] for r in top_roles]
            values = [r["match_score"] for r in top_roles]
            radar_fig = go.Figure(
                go.Scatterpolar(
                    r=values + [values[0]],
                    theta=labels + [labels[0]],
                    fill="toself",
                    fillcolor="rgba(99, 102, 241, 0.24)",
                    line=dict(color="#22d3ee", width=2.5),
                    marker=dict(color="#a855f7", size=7),
                )
            )
            radar_fig.update_layout(
                polar=dict(
                    bgcolor="rgba(13, 20, 36, 0.55)",
                    radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(148,163,184,0.15)", tickfont=dict(color="#94a3b8", size=10)),
                    angularaxis=dict(gridcolor="rgba(148,163,184,0.15)", tickfont=dict(color="#cbd5e1", size=11)),
                ),
                showlegend=False,
                margin=dict(l=30, r=30, t=22, b=18),
                height=290,
                paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(radar_fig, use_container_width=True)

    st.divider()
    st.markdown("#### Extracted Skills by Category")
    if categorized_skills:
        render_skill_groups(categorized_skills)
    else:
        st.caption("No catalog skills matched. Open the **Universal AI** tab to extract skills for any profession with Gemini.")

with tab_universal:
    st.markdown(
        """
<div class="plan-banner">
<div style="font-size:0.75rem; font-weight:700; text-transform:uppercase; letter-spacing:0.08em; color:#67e8f9;">
Universal Structured AI Analyzer &middot; Any Profession &middot; Any JD
</div>
<div style="font-size:1.05rem; font-weight:700; color:#f8fafc; margin-top:4px;">
Works for tech, business, finance, marketing, design, HR, core engineering, healthcare, law, teaching &amp; more.
</div>
</div>
""",
        unsafe_allow_html=True,
    )

    u_col1, u_col2 = st.columns(2)
    with u_col1:
        if st.button("Analyze Resume (Any Field)", use_container_width=True, key="btn_universal_ai"):
            with st.spinner("Running Pydantic-validated Gemini analysis..."):
                data, err = analyze_resume_universally(clean_text, resolve_gemini_key())
                if err:
                    st.error(err)
                else:
                    st.session_state["rf_universal_ai"] = data
                    st.toast("Universal AI analysis ready!", icon="✨")
    with u_col2:
        if st.button(
            "Score Exact Fit vs Pasted JD",
            use_container_width=True,
            disabled=not bool(custom_jd.strip()),
            key="btn_jd_ai",
        ):
            with st.spinner("Comparing resume against target JD with Gemini..."):
                data, err = analyze_custom_jd_match(clean_text, custom_jd, resolve_gemini_key())
                if err:
                    st.error(err)
                else:
                    st.session_state["rf_jd_ai"] = data
                    st.toast("JD fit report ready!", icon="🎯")
        if not custom_jd.strip():
            st.caption("Paste a target job description in the sidebar to enable exact JD matching.")

    jd_ai = st.session_state.get("rf_jd_ai")
    if jd_ai:
        st.divider()
        st.markdown(f"#### Custom JD Fit: {jd_ai['job_title']} ({jd_ai['domain']})")
        j_left, j_right = st.columns([0.85, 1.45], gap="large")
        with j_left:
            render_ring_gauge(
                value=jd_ai["match_score"],
                caption=jd_ai["job_title"],
                subtitle="JD Fit",
                grad_id="jdAiRing",
                c1="#22d3ee",
                c2="#a855f7",
            )
        with j_right:
            st.markdown("**Must-Have Matched**")
            render_badges(jd_ai.get("must_have_matched", []), kind="ok", empty_text="None detected.")
            st.markdown("**Must-Have Missing**")
            render_badges(jd_ai.get("must_have_missing", []), kind="req", empty_text="All must-haves covered!")
            st.markdown("**Nice-to-Have Matched**")
            render_badges(jd_ai.get("nice_to_have_matched", []), kind="ok", empty_text="None detected.")
            st.markdown("**Nice-to-Have Missing**")
            render_badges(jd_ai.get("nice_to_have_missing", []), kind="pref", empty_text="All nice-to-haves covered!")
        if jd_ai.get("tailoring_tips"):
            st.markdown("##### Tailoring Recommendations")
            for tip in jd_ai["tailoring_tips"]:
                st.markdown(f"- {tip}")

    uni = st.session_state.get("rf_universal_ai")
    if uni:
        st.divider()
        st.markdown(f"#### Detected Profile: **{uni['detected_domain']}** · {uni['experience_level']}")
        st.write(uni["summary"])

        if uni.get("extracted_skills"):
            st.markdown("##### AI-Extracted Skills & Competencies")
            render_badges(uni["extracted_skills"], kind="neutral", empty_text="None extracted.")

        s_col, i_col = st.columns(2, gap="large")
        with s_col:
            st.markdown("##### Key Strengths")
            for item in uni.get("strengths", []):
                st.markdown(f"- {item}")
        with i_col:
            st.markdown("##### Highest-Impact Improvements")
            for item in uni.get("improvement_areas", []):
                st.markdown(f"- {item}")

        if uni.get("suggested_roles"):
            st.markdown("##### Best-Fit Roles Suggested by AI")
            for idx, sr in enumerate(uni["suggested_roles"], start=1):
                with st.container(border=True):
                    st.markdown(f"**#{idx} {sr['role']}** — **{sr['fit_score']}% fit**")
                    st.caption(sr["reason"])
                    if sr.get("matched_skills"):
                        render_badges(sr["matched_skills"], kind="ok")
                    if sr.get("missing_skills"):
                        render_badges(sr["missing_skills"], kind="req")

with tab_ats:
    g_col, c_col = st.columns([0.9, 1.4], gap="large")
    with g_col:
        render_ring_gauge(
            value=ats_result["total_score"],
            caption="Overall ATS Readiness",
            subtitle="Score",
            grad_id="atsRing",
            c1="#10b981",
            c2="#22d3ee",
            suffix="/100",
        )
        render_signal_matrix(signals)
        st.caption(
            f"Word count: **{signals['word_count']}** · Metrics found: **{signals['quantified_metrics_count']}** · Action verbs: **{len(signals['action_verbs_found'])}**"
        )
    with c_col:
        st.markdown("#### Checklist Breakdown")
        render_ats_checks(ats_result["checks"])

with tab_gaps:
    st.caption(focus_role["summary"])
    g1, g2 = st.columns([0.9, 1.3], gap="large")
    with g1:
        render_ring_gauge(
            value=focus_role["match_score"],
            caption=focus_role["role"],
            subtitle="Fit",
            grad_id="fitRing",
            c1="#22d3ee",
            c2="#a855f7",
        )
    with g2:
        counts = [
            len(focus_role["required_matched"]),
            len(focus_role["required_missing"]),
            len(focus_role["preferred_matched"]),
            len(focus_role["preferred_missing"]),
        ]
        donut_fig = go.Figure(
            data=[
                go.Pie(
                    labels=["Required Matched", "Required Missing", "Preferred Matched", "Preferred Missing"],
                    values=counts if sum(counts) else [1, 0, 0, 0],
                    hole=0.62,
                    marker=dict(colors=["#10b981", "#fb7185", "#22d3ee", "#f59e0b"]),
                    textinfo="percent",
                    textfont=dict(color="#f8fafc", size=11),
                )
            ]
        )
        donut_fig.update_layout(
            legend=dict(orientation="h", yanchor="bottom", y=-0.16, xanchor="center", x=0.5, font=dict(color="#cbd5e1")),
            margin=dict(l=0, r=0, t=8, b=36),
            height=250,
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(donut_fig, use_container_width=True)

    st.divider()
    col_req, col_pref = st.columns(2, gap="large")
    with col_req:
        st.markdown("#### Required Skills Matched")
        render_badges(focus_role["required_matched"], kind="ok", empty_text="No required skills matched yet.")
        st.markdown("#### Required Skills Missing (Priority)")
        render_badges(focus_role["required_missing"], kind="req", empty_text="You cover all required skills!")
    with col_pref:
        st.markdown("#### Preferred Skills Matched")
        render_badges(focus_role["preferred_matched"], kind="ok", empty_text="No preferred skills matched yet.")
        st.markdown("#### Preferred Skills Missing (Bonus)")
        render_badges(focus_role["preferred_missing"], kind="pref", empty_text="You cover all preferred skills!")

    all_missing = focus_role["required_missing"] + focus_role["preferred_missing"]
    if all_missing:
        st.markdown("##### Quick-copy missing keywords")
        st.code(", ".join(all_missing), language="text")

with tab_jobs:
    st.markdown(
        """
<div class="plan-banner">
<div style="font-size:0.75rem; font-weight:700; text-transform:uppercase; letter-spacing:0.08em; color:#67e8f9;">
Safe Job Discovery &middot; Official Public APIs &amp; Pre-Filtered Portal Links
</div>
<div style="font-size:1.05rem; font-weight:700; color:#f8fafc; margin-top:4px;">
Jump straight into matching roles on LinkedIn, Naukri, Indeed, Internshala &amp; Wellfound—or rank live open listings by your resume fit.
</div>
</div>
""",
        unsafe_allow_html=True,
    )

    jf_c1, jf_c2, jf_c3 = st.columns([1.4, 1.0, 0.7])
    with jf_c1:
        job_query = st.text_input(
            "Target role or keyword",
            value=focus_role["role"],
            placeholder="e.g. Software Engineer Intern, Data Analyst, Digital Marketing",
            key="live_job_query",
        )
    with jf_c2:
        job_location = st.text_input(
            "City / Country (optional)",
            value="",
            placeholder="e.g. Bengaluru, India, Remote",
            key="live_job_location",
        )
    with jf_c3:
        st.markdown("<div style='height:1.75rem;'></div>", unsafe_allow_html=True)
        remote_only = st.checkbox("Remote only", value=False, key="live_job_remote")

    st.markdown("#### Instant Search on Major Job Portals")
    portal_links = build_portal_links(
        role_name=job_query or focus_role["role"],
        location=job_location,
        remote_only=remote_only,
        top_skills=all_skills,
    )
    row1 = st.columns(3, gap="medium")
    row2 = st.columns(3, gap="medium")
    for col, link in zip(row1 + row2, portal_links):
        with col:
            with st.container(border=True):
                st.markdown(f"**{link['portal']}** · `{link['tag']}`")
                st.caption(link["desc"])
                st.link_button(f"Open {link['portal']} ↗", link["url"], use_container_width=True)

    st.divider()
    st.markdown("#### Live Open Jobs (Ranked by Your Resume Match)")
    st.caption(
        "Fetches live public listings from **Remotive** & **Arbeitnow** (no login or scraping, cached for 10 min) "
        "and scores every description against your extracted skills."
    )
    if st.button("Fetch & Rank Live Jobs", use_container_width=True, key="btn_fetch_live_jobs"):
        with st.spinner("Fetching live listings and scoring against your resume..."):
            raw_jobs, fetch_errors = get_live_jobs_cached(job_query or focus_role["role"])
            ranked_jobs = score_live_jobs(
                jobs=raw_jobs,
                candidate_skills=all_skills,
                target_role=job_query or focus_role["role"],
                catalog=catalog,
                location_filter=job_location,
                remote_only=remote_only,
            )
            st.session_state["rf_live_jobs"] = ranked_jobs
            st.session_state["rf_live_jobs_errors"] = fetch_errors
            if ranked_jobs:
                st.toast(f"Ranked {len(ranked_jobs)} live jobs!", icon="🎯")

    for err_msg in st.session_state.get("rf_live_jobs_errors", []):
        st.warning(err_msg)

    live_jobs = st.session_state.get("rf_live_jobs")
    if live_jobs is not None:
        if not live_jobs:
            st.info(
                "No live API listings matched those exact filters right now. Try broadening the keyword, "
                "clearing the city filter, or using the LinkedIn / Naukri / Internshala buttons above."
            )
        else:
            st.caption(f"Showing top **{min(len(live_jobs), 15)}** of **{len(live_jobs)}** matched listings.")
            for job in live_jobs[:15]:
                with st.container(border=True):
                    top_l, top_r = st.columns([3.2, 1.0])
                    with top_l:
                        meta_parts = [job["company"], job["location"], job["source"]]
                        if job.get("job_type"):
                            meta_parts.append(job["job_type"])
                        if job.get("salary"):
                            meta_parts.append(job["salary"])
                        st.markdown(f"**{job['title']}**")
                        st.caption(" · ".join(meta_parts))
                    with top_r:
                        st.markdown(
                            f"<div style='text-align:right; font-family:JetBrains Mono,monospace; "
                            f"font-size:1.15rem; font-weight:800; color:#67e8f9;'>{job['match_score']:.1f}% fit</div>",
                            unsafe_allow_html=True,
                        )
                        st.link_button("View / Apply ↗", job["url"], use_container_width=True)

                    if job.get("matched_skills"):
                        render_badges(job["matched_skills"][:8], kind="ok")
                    if job.get("missing_skills"):
                        render_badges(job["missing_skills"][:6], kind="req")
                    if job.get("summary_snippet"):
                        with st.expander("Preview job description"):
                            st.write(job["summary_snippet"])

with tab_plan:
    st.markdown(
        f"""
<div class="plan-banner">
<div style="font-size:0.75rem; font-weight:700; text-transform:uppercase; letter-spacing:0.08em; color:#67e8f9;">
Gemini 4-Week Study Plan
</div>
<div style="font-size:1.15rem; font-weight:700; color:#f8fafc; margin-top:4px;">
{html.escape(focus_role['role'])} &middot; {len(focus_role['required_missing'])} required &amp; {len(focus_role['preferred_missing'])} preferred gaps
</div>
</div>
""",
        unsafe_allow_html=True,
    )

    roadmaps_by_role = st.session_state.setdefault("rf_roadmaps", {})
    btn_col1, btn_col2 = st.columns([1, 1])
    with btn_col1:
        if st.button("Generate 4-Week Roadmap", use_container_width=True):
            with st.spinner("Building your tailored roadmap with Gemini..."):
                plan_md = build_study_roadmap(
                    role_name=focus_role["role"],
                    required_missing=focus_role["required_missing"],
                    preferred_missing=focus_role["preferred_missing"],
                    api_key=resolve_gemini_key(),
                )
                roadmaps_by_role[focus_role["role"]] = plan_md
                st.toast("4-week roadmap ready!", icon="✨")

    active_roadmap = roadmaps_by_role.get(focus_role["role"], "")
    with btn_col2:
        pdf_bytes = get_pdf_bytes(focus_role, ats_result, active_roadmap)
        st.download_button(
            label="Download PDF Analysis Report",
            data=pdf_bytes,
            file_name=f"resumefit_{focus_role['role'].lower().replace(' ', '_').replace('/', '_')}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    if active_roadmap:
        with st.container(border=True):
            st.markdown(active_roadmap)

with tab_coach:
    h_col, clr_col = st.columns([4, 1])
    with h_col:
        st.markdown("#### AI Resume Coach")
        st.caption("Ask for bullet rewrites, ATS fixes, missing-skill priorities, or interview prep based on your resume.")
    with clr_col:
        if st.button("Clear chat", use_container_width=True):
            st.session_state.pop("rf_chat", None)
            st.rerun()

    chip_cols = st.columns(4)
    starters = [
        ("Improve ATS score", "Based on my ATS audit, give me the top 3 concrete edits to raise my score."),
        ("Rewrite bullets", f"Rewrite 3 bullet points from my resume for {focus_role['role']} with strong verbs and metric placeholders."),
        ("Prioritize gaps", f"Which missing skills for {focus_role['role']} should I learn first and how can I prove them in a project?"),
        ("Interview prep", f"Generate 5 tailored technical interview questions for {focus_role['role']} based on my resume."),
    ]
    picked_prompt = None
    for col, (label, prompt) in zip(chip_cols, starters):
        with col:
            if st.button(label, use_container_width=True, key=f"starter_{label}"):
                picked_prompt = prompt

    if "rf_chat" not in st.session_state:
        st.session_state["rf_chat"] = [
            {
                "role": "assistant",
                "content": (
                    f"Welcome to **ResumeFit AI**! I have analyzed your resume for **{focus_role['role']}** "
                    f"(Match: **{focus_role['match_score']:.1f}%**, ATS: **{ats_result['total_score']}/100**). "
                    "Click a quick prompt above or ask anything below."
                ),
            }
        ]

    for message in st.session_state["rf_chat"]:
        st.chat_message(message["role"]).write(message["content"])

    typed = st.chat_input("Ask how to strengthen your resume...")
    query = picked_prompt or typed

    if query:
        st.session_state["rf_chat"].append({"role": "user", "content": query})
        with st.spinner("Thinking..."):
            answer = ask_resume_coach(
                user_question=query,
                history=st.session_state["rf_chat"][:-1],
                resume_text=clean_text,
                role_result=focus_role,
                ats_result=ats_result,
                roadmap_text=st.session_state.get("rf_roadmaps", {}).get(focus_role["role"], ""),
                api_key=resolve_gemini_key(),
            )
        st.session_state["rf_chat"].append({"role": "assistant", "content": answer})
        st.rerun()

render_footer()
