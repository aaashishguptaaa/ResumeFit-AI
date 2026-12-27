"""Custom CSS animations and reusable HTML UI components for ResumeFit AI."""

from __future__ import annotations

import html
from typing import Any

import streamlit as st

APP_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

:root {
    --bg-base: #070b14;
    --card-bg: rgba(15, 23, 42, 0.72);
    --card-border: rgba(148, 163, 184, 0.16);
    --card-hover: rgba(56, 189, 248, 0.45);
    --text-main: #f8fafc;
    --text-muted: #94a3b8;
    --cyan: #22d3ee;
    --indigo: #6366f1;
    --violet: #a855f7;
    --emerald: #10b981;
    --amber: #f59e0b;
    --rose: #fb7185;
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 10% 8%, rgba(34, 211, 238, 0.15), transparent 34%),
        radial-gradient(circle at 86% 12%, rgba(99, 102, 241, 0.18), transparent 36%),
        radial-gradient(circle at 50% 92%, rgba(168, 85, 247, 0.12), transparent 40%),
        var(--bg-base);
    color: var(--text-main);
    overflow-x: hidden;
}

.stApp::before {
    content: "";
    position: fixed;
    inset: -15%;
    background:
        radial-gradient(circle at 28% 32%, rgba(34, 211, 238, 0.055), transparent 28%),
        radial-gradient(circle at 72% 68%, rgba(168, 85, 247, 0.06), transparent 32%);
    animation: auroraFloat 18s ease-in-out infinite alternate;
    pointer-events: none;
    z-index: 0;
}

.main .block-container {
    max-width: 1220px;
    padding-top: 1.8rem;
    padding-bottom: 4rem;
    position: relative;
    z-index: 1;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(9, 14, 26, 0.97) 0%, rgba(7, 11, 20, 0.99) 100%);
    border-right: 1px solid var(--card-border);
}

div[data-testid="stFileUploader"] {
    background: rgba(15, 23, 42, 0.65);
    border: 1px dashed rgba(34, 211, 238, 0.45);
    border-radius: 14px;
    padding: 0.7rem;
    transition: border-color 0.25s ease, box-shadow 0.25s ease, transform 0.25s ease;
}

div[data-testid="stFileUploader"]:hover {
    border-color: var(--indigo);
    box-shadow: 0 0 24px rgba(99, 102, 241, 0.2);
    transform: translateY(-1px);
}

@keyframes auroraFloat {
    0% { transform: translate(0, 0) scale(1); }
    100% { transform: translate(2.5%, -2%) scale(1.06); }
}

@keyframes riseIn {
    0% { opacity: 0; transform: translateY(16px); }
    100% { opacity: 1; transform: translateY(0); }
}

@keyframes titleFlow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes livePulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.65); }
    50% { box-shadow: 0 0 0 7px rgba(16, 185, 129, 0); }
}

@keyframes fillBar {
    from { width: 0%; }
}

@keyframes strokeIn {
    from { stroke-dashoffset: 339.29; }
}

/* Sidebar Brand */
.brand-row {
    display: flex;
    align-items: center;
    gap: 11px;
    padding-bottom: 1rem;
    margin-bottom: 1rem;
    border-bottom: 1px solid var(--card-border);
}

.brand-mark {
    width: 38px;
    height: 38px;
    border-radius: 11px;
    background: linear-gradient(135deg, var(--cyan), var(--indigo), var(--violet));
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 0.95rem;
    color: #070b14;
    box-shadow: 0 8px 22px rgba(99, 102, 241, 0.35);
}

.brand-name {
    font-size: 1.05rem;
    font-weight: 800;
    color: var(--text-main);
    line-height: 1.1;
}

.brand-tag {
    font-size: 0.72rem;
    color: #64748b;
}

/* Hero Banner */
.hero-box {
    padding: 2rem 2.2rem;
    border-radius: 22px;
    background: linear-gradient(135deg, rgba(15, 23, 42, 0.88), rgba(24, 24, 62, 0.62));
    border: 1px solid rgba(99, 102, 241, 0.28);
    box-shadow: 0 24px 64px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(14px);
    margin-bottom: 1.4rem;
    animation: riseIn 0.6s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.hero-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 5px 13px;
    border-radius: 999px;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.32);
    color: #6ee7b7;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    margin-bottom: 0.9rem;
}

.pulse-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--emerald);
    animation: livePulse 2s infinite;
}

.hero-heading {
    margin: 0 0 0.6rem 0;
    font-size: clamp(2.1rem, 4.2vw, 3.15rem);
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.08;
    background: linear-gradient(90deg, #f8fafc 0%, #67e8f9 32%, #818cf8 66%, #c084fc 100%);
    background-size: 200% auto;
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    animation: titleFlow 6s ease infinite;
}

.hero-desc {
    margin: 0;
    color: #cbd5e1;
    font-size: 1.02rem;
    line-height: 1.65;
    max-width: 740px;
}

/* Landing grids */
.grid-3 {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1rem;
    margin-bottom: 1.25rem;
}

.grid-4 {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.9rem;
    margin-bottom: 1.3rem;
}

.glass-tile {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 16px;
    padding: 1.2rem 1.3rem;
    backdrop-filter: blur(12px);
    animation: riseIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
    transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
    height: 100%;
}

.glass-tile:hover {
    transform: translateY(-4px);
    border-color: var(--card-hover);
    box-shadow: 0 14px 36px rgba(34, 211, 238, 0.12);
}

.d1 { animation-delay: 0.06s; }
.d2 { animation-delay: 0.12s; }
.d3 { animation-delay: 0.18s; }
.d4 { animation-delay: 0.24s; }

.tile-icon {
    width: 40px;
    height: 40px;
    border-radius: 11px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 1.15rem;
    background: linear-gradient(135deg, rgba(34, 211, 238, 0.16), rgba(99, 102, 241, 0.22));
    border: 1px solid rgba(99, 102, 241, 0.28);
    margin-bottom: 0.8rem;
}

.tile-title {
    margin: 0 0 0.3rem 0;
    font-size: 1rem;
    font-weight: 700;
    color: var(--text-main);
}

.tile-text {
    margin: 0;
    font-size: 0.87rem;
    color: var(--text-muted);
    line-height: 1.55;
}

.kpi-tag {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: var(--text-muted);
    margin-bottom: 0.35rem;
}

.kpi-num {
    font-size: 1.55rem;
    font-weight: 800;
    color: var(--text-main);
    line-height: 1.15;
}

.kpi-num.grad {
    background: linear-gradient(90deg, #67e8f9, #818cf8);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}

.kpi-note {
    font-size: 0.77rem;
    color: #64748b;
    margin-top: 0.22rem;
}

/* Flow strip */
.flow-strip {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1rem;
    padding: 1.1rem 1.35rem;
    border-radius: 16px;
    background: rgba(15, 23, 42, 0.55);
    border: 1px solid var(--card-border);
    animation: riseIn 0.65s ease 0.2s both;
}

.flow-item {
    display: flex;
    align-items: flex-start;
    gap: 12px;
}

.flow-idx {
    flex-shrink: 0;
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background: linear-gradient(135deg, var(--cyan), var(--indigo));
    color: #070b14;
    font-weight: 800;
    font-size: 0.8rem;
    display: flex;
    align-items: center;
    justify-content: center;
}

/* Role Cards */
.role-row {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 14px;
    padding: 0.95rem 1.1rem;
    margin-bottom: 0.72rem;
    animation: riseIn 0.45s ease both;
    transition: transform 0.2s ease, border-color 0.2s ease;
}

.role-row:hover {
    transform: translateX(4px);
    border-color: var(--cyan);
}

.role-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    margin-bottom: 0.5rem;
}

.role-badge {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    color: #67e8f9;
    background: rgba(34, 211, 238, 0.12);
    border: 1px solid rgba(34, 211, 238, 0.28);
    padding: 2px 7px;
    border-radius: 6px;
}

.role-title {
    font-size: 0.96rem;
    font-weight: 700;
    color: var(--text-main);
    margin-left: 7px;
}

.role-pct {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.92rem;
    font-weight: 700;
    color: #a5b4fc;
}

.bar-bg {
    width: 100%;
    height: 8px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.14);
    overflow: hidden;
}

.bar-fg {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, var(--cyan), var(--indigo), var(--violet));
    animation: fillBar 0.95s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.role-sub {
    margin-top: 0.45rem;
    font-size: 0.76rem;
    color: var(--text-muted);
}

/* Gauge Ring */
.ring-panel {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 16px;
    padding: 1.35rem;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    animation: riseIn 0.55s ease both;
}

.ring-wrap {
    position: relative;
    width: 150px;
    height: 150px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.ring-svg {
    width: 150px;
    height: 150px;
    transform: rotate(-90deg);
}

.ring-track {
    fill: none;
    stroke: rgba(148, 163, 184, 0.16);
    stroke-width: 11;
}

.ring-val {
    fill: none;
    stroke-width: 11;
    stroke-linecap: round;
    stroke-dasharray: 339.29;
    animation: strokeIn 1.15s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.ring-text {
    position: absolute;
    text-align: center;
}

.ring-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.7rem;
    font-weight: 800;
    color: var(--text-main);
    line-height: 1;
}

.ring-lbl {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-top: 4px;
}

/* Skill Badges */
.cat-panel {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 14px;
    padding: 0.95rem 1.1rem;
    margin-bottom: 0.72rem;
    animation: riseIn 0.45s ease both;
}

.cat-head {
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: #93c5fd;
    margin-bottom: 0.55rem;
}

.badges {
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
}

.badge {
    display: inline-flex;
    align-items: center;
    padding: 5px 11px;
    border-radius: 999px;
    font-size: 0.79rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
    transition: transform 0.16s ease;
}

.badge:hover { transform: translateY(-2px); }

.b-neutral { background: rgba(99, 102, 241, 0.15); border: 1px solid rgba(99, 102, 241, 0.36); color: #c7d2fe; }
.b-ok { background: rgba(16, 185, 129, 0.14); border: 1px solid rgba(16, 185, 129, 0.4); color: #6ee7b7; }
.b-req { background: rgba(251, 113, 133, 0.13); border: 1px solid rgba(251, 113, 133, 0.38); color: #fda4af; }
.b-pref { background: rgba(245, 158, 11, 0.13); border: 1px solid rgba(245, 158, 11, 0.36); color: #fcd34d; }

/* ATS check cards */
.ats-row {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 13px;
    padding: 0.85rem 1.05rem;
    margin-bottom: 0.65rem;
    animation: riseIn 0.45s ease both;
}

.ats-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.3rem;
}

.ats-title { font-weight: 700; font-size: 0.92rem; color: var(--text-main); }
.ats-score { font-family: 'JetBrains Mono', monospace; font-size: 0.84rem; font-weight: 700; }
.ats-pass { color: #34d399; }
.ats-warn { color: #fbbf24; }
.ats-tip { font-size: 0.82rem; color: var(--text-muted); margin: 0; }

/* Roadmap header */
.plan-banner {
    background: linear-gradient(135deg, rgba(34, 211, 238, 0.12), rgba(99, 102, 241, 0.16));
    border: 1px solid rgba(99, 102, 241, 0.32);
    border-radius: 14px;
    padding: 1rem 1.25rem;
    margin-bottom: 1rem;
    animation: riseIn 0.5s ease both;
}

/* Tabs & Buttons */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(15, 23, 42, 0.68);
    padding: 6px;
    border-radius: 14px;
    border: 1px solid var(--card-border);
    margin-bottom: 1.2rem;
}

.stTabs [data-baseweb="tab"] {
    height: 43px;
    padding: 0 16px;
    border-radius: 10px;
    color: #94a3b8;
    font-weight: 600;
    font-size: 0.89rem;
    border: none;
    background: transparent;
    transition: all 0.2s ease;
}

.stTabs [data-baseweb="tab"]:hover {
    color: #f8fafc;
    background: rgba(148, 163, 184, 0.08);
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(34, 211, 238, 0.2), rgba(99, 102, 241, 0.3)) !important;
    color: #f8fafc !important;
    box-shadow: inset 0 0 0 1px rgba(129, 140, 248, 0.45);
}

.stButton > button,
.stDownloadButton > button {
    border-radius: 11px;
    font-weight: 600;
    background: linear-gradient(135deg, #2563eb 0%, #6366f1 55%, #8b5cf6 100%);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.14);
    box-shadow: 0 6px 20px rgba(99, 102, 241, 0.26);
    transition: transform 0.18s ease, box-shadow 0.18s ease, filter 0.18s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 26px rgba(99, 102, 241, 0.42);
    filter: brightness(1.08);
    color: #ffffff;
}

div[data-testid="stChatMessage"] {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid var(--card-border);
    border-radius: 14px;
    padding: 0.85rem 1rem;
    margin-bottom: 0.6rem;
    animation: riseIn 0.32s ease both;
}

@media (max-width: 900px) {
    .grid-3, .flow-strip { grid-template-columns: 1fr; }
    .grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
"""


def inject_theme() -> None:
    st.markdown(APP_CSS, unsafe_allow_html=True)


def render_brand() -> None:
    st.markdown(
        """
<div class="brand-row">
<div class="brand-mark">RF</div>
<div>
<div class="brand-name">ResumeFit AI</div>
<div class="brand-tag">Smart Career Studio</div>
</div>
</div>
""",
        unsafe_allow_html=True,
    )


def render_hero() -> None:
    st.markdown(
        """
<div class="hero-box">
<div class="hero-pill"><span class="pulse-dot"></span>Live AI Analysis Engine</div>
<h1 class="hero-heading">ResumeFit AI</h1>
<p class="hero-desc">Score your resume for ATS readiness, match against weighted industry role profiles, uncover required vs preferred skill gaps, and build a 4-week study roadmap with Gemini AI.</p>
</div>
""",
        unsafe_allow_html=True,
    )


def render_welcome_cards() -> None:
    st.markdown(
        """
<div class="grid-3">
<div class="glass-tile d1">
<div class="tile-icon">&#127919;</div>
<h3 class="tile-title">Weighted Role Matching</h3>
<p class="tile-text">Alias-aware skill extraction scores required skills (75%) and preferred skills (25%) across 11 tech career tracks plus custom JDs.</p>
</div>
<div class="glass-tile d2">
<div class="tile-icon">&#9989;</div>
<h3 class="tile-title">100-Point ATS Checker</h3>
<p class="tile-text">Audits contact details, core resume headings, measurable impact metrics, action verbs, and document length with actionable fixes.</p>
</div>
<div class="glass-tile d3">
<div class="tile-icon">&#129302;</div>
<h3 class="tile-title">Gemini Roadmap &amp; Coach</h3>
<p class="tile-text">Generates a concrete 4-week project plan, downloadable PDF report, and multi-turn resume coaching grounded in your text.</p>
</div>
</div>

<div class="flow-strip">
<div class="flow-item">
<div class="flow-idx">1</div>
<div>
<p class="tile-title" style="font-size:0.9rem;">Upload Resume</p>
<p class="tile-text" style="font-size:0.8rem;">PDF, DOCX, or TXT processed strictly in memory.</p>
</div>
</div>
<div class="flow-item">
<div class="flow-idx">2</div>
<div>
<p class="tile-title" style="font-size:0.9rem;">Inspect Scores &amp; Gaps</p>
<p class="tile-text" style="font-size:0.8rem;">View role match gauges, ATS audit, and radar charts.</p>
</div>
</div>
<div class="flow-item">
<div class="flow-idx">3</div>
<div>
<p class="tile-title" style="font-size:0.9rem;">Build &amp; Refine</p>
<p class="tile-text" style="font-size:0.8rem;">Generate a 4-week roadmap and sharpen bullets with AI.</p>
</div>
</div>
</div>
""",
        unsafe_allow_html=True,
    )


def render_kpis(skill_count: int, best_role: str, match_score: float, ats_score: int) -> None:
    st.markdown(
        f"""
<div class="grid-4">
<div class="glass-tile d1">
<div class="kpi-tag">Top Match Role</div>
<div class="kpi-num" style="font-size:1.15rem;">{html.escape(best_role)}</div>
<div class="kpi-note">Weighted skill fit</div>
</div>
<div class="glass-tile d2">
<div class="kpi-tag">Match Score</div>
<div class="kpi-num grad">{match_score:.1f}%</div>
<div class="kpi-note">Required + preferred</div>
</div>
<div class="glass-tile d3">
<div class="kpi-tag">ATS Readiness</div>
<div class="kpi-num grad">{ats_score}/100</div>
<div class="kpi-note">Format &amp; content audit</div>
</div>
<div class="glass-tile d4">
<div class="kpi-tag">Skills Detected</div>
<div class="kpi-num">{skill_count}</div>
<div class="kpi-note">Alias-normalized catalog</div>
</div>
</div>
""",
        unsafe_allow_html=True,
    )


def render_role_list(roles: list[dict[str, Any]]) -> None:
    chunks = []
    for idx, role in enumerate(roles, start=1):
        delay = min(idx * 0.07, 0.42)
        score = float(role["match_score"])
        chunks.append(
            f"""<div class="role-row" style="animation-delay:{delay:.2f}s;">
<div class="role-head">
<div>
<span class="role-badge">#{idx}</span>
<span class="role-title">{html.escape(role['role'])}</span>
</div>
<span class="role-pct">{score:.1f}%</span>
</div>
<div class="bar-bg">
<div class="bar-fg" style="width:{max(min(score, 100.0), 0.0):.1f}%; animation-delay:{delay + 0.08:.2f}s;"></div>
</div>
<div class="role-sub">{len(role['required_matched'])}/{len(role['required_matched']) + len(role['required_missing'])} required &middot; {len(role['preferred_matched'])}/{len(role['preferred_matched']) + len(role['preferred_missing'])} preferred</div>
</div>"""
        )
    st.markdown("\n".join(chunks), unsafe_allow_html=True)


def render_ring_gauge(value: float, caption: str, subtitle: str, grad_id: str = "g1", c1: str = "#22d3ee", c2: str = "#a855f7") -> None:
    clamped = max(min(float(value), 100.0), 0.0)
    circumference = 339.29
    offset = circumference * (1.0 - clamped / 100.0)
    st.markdown(
        f"""
<div class="ring-panel">
<div class="ring-wrap">
<svg class="ring-svg" viewBox="0 0 128 128">
<defs>
<linearGradient id="{html.escape(grad_id)}" x1="0%" y1="0%" x2="100%" y2="0%">
<stop offset="0%" stop-color="{c1}" />
<stop offset="100%" stop-color="{c2}" />
</linearGradient>
</defs>
<circle class="ring-track" cx="64" cy="64" r="54"></circle>
<circle class="ring-val" cx="64" cy="64" r="54" stroke="url(#{html.escape(grad_id)})" style="stroke-dashoffset:{offset:.2f};"></circle>
</svg>
<div class="ring-text">
<div class="ring-num">{clamped:.0f}%</div>
<div class="ring-lbl">{html.escape(subtitle)}</div>
</div>
</div>
<div style="margin-top:0.7rem; font-size:0.9rem; font-weight:700; color:#e2e8f0; text-align:center;">
{html.escape(caption)}
</div>
</div>
""",
        unsafe_allow_html=True,
    )


def render_skill_groups(categorized: dict[str, list[str]]) -> None:
    blocks = []
    for idx, (cat, items) in enumerate(categorized.items()):
        delay = min(idx * 0.05, 0.35)
        badges = "".join(f'<span class="badge b-neutral">{html.escape(item)}</span>' for item in items)
        blocks.append(
            f"""<div class="cat-panel" style="animation-delay:{delay:.2f}s;">
<div class="cat-head">{html.escape(cat)} ({len(items)})</div>
<div class="badges">{badges}</div>
</div>"""
        )
    st.markdown("\n".join(blocks), unsafe_allow_html=True)


def render_badges(items: list[str], kind: str = "ok", empty_text: str = "None.") -> None:
    if not items:
        st.caption(empty_text)
        return
    cls_map = {"ok": "b-ok", "req": "b-req", "pref": "b-pref", "neutral": "b-neutral"}
    prefix_map = {"ok": "✓ ", "req": "! ", "pref": "+ ", "neutral": ""}
    cls = cls_map.get(kind, "b-neutral")
    prefix = prefix_map.get(kind, "")
    html_badges = "".join(f'<span class="badge {cls}">{prefix}{html.escape(item)}</span>' for item in items)
    st.markdown(f'<div class="badges">{html_badges}</div>', unsafe_allow_html=True)


def render_ats_checks(checks: list[dict[str, Any]]) -> None:
    blocks = []
    for idx, item in enumerate(checks):
        delay = min(idx * 0.06, 0.36)
        status_cls = "ats-pass" if item["passed"] else "ats-warn"
        status_lbl = "PASS" if item["passed"] else "IMPROVE"
        blocks.append(
            f"""<div class="ats-row" style="animation-delay:{delay:.2f}s;">
<div class="ats-top">
<span class="ats-title">{html.escape(item['category'])}</span>
<span class="ats-score {status_cls}">{status_lbl} &middot; {item['earned']}/{item['max']}</span>
</div>
<p class="ats-tip">{html.escape(item['tip'])}</p>
</div>"""
        )
    st.markdown("\n".join(blocks), unsafe_allow_html=True)
