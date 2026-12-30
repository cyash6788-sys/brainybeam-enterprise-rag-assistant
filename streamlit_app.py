"""
Enterprise Intelligent Knowledge Assistant — Streamlit Frontend
Adaptive Dark & Light theme using Beige, Obsidian Black, and Ember Orange.
Typography: Fraunces (display) · DM Sans (UI/body) · IBM Plex Mono (code/data).
"""
from __future__ import annotations

import base64
import csv
import datetime
import html
import io
import json
import os
import re
import time

import pandas as pd
import requests
import streamlit as st
from jose import jwt as jose_jwt
from streamlit.errors import StreamlitSecretNotFoundError

from app.config import get_settings
from app.reporting import build_report_docx

# ── Configuration ─────────────────────────────────────────────────────────────
API_BASE = os.getenv("API_BASE", "").strip()
if not API_BASE:
    try:
        API_BASE = st.secrets.get("api_base", "http://localhost:8000")
    except (StreamlitSecretNotFoundError, OSError):
        API_BASE = "http://localhost:8000"
API_BASE = API_BASE.rstrip("/")

LF_BASE = "http://localhost:3000"
PROJECT_ID = "cmq3yj7310006mr07xfhwo85r"
try:
    LF_BASE = st.secrets.get("langfuse_url", LF_BASE)
    PROJECT_ID = st.secrets.get("langfuse_project_id", PROJECT_ID)
except (StreamlitSecretNotFoundError, OSError):
    pass

PROMPT_CARDS = [
    {
        "key": "card_pto",
        "tag": "HR Policy",
        "title": "Leave & PTO rules",
        "hint": "Check carryover days & eligibility",
        "prompt": "What is the PTO policy?",
    },
    {
        "key": "card_sec",
        "tag": "Security",
        "title": "Controls & credentials",
        "hint": "Key rotation & access standards",
        "prompt": "What are the security requirements?",
    },
    {
        "key": "card_inc",
        "tag": "Incidents",
        "title": "Escalation SLAs",
        "hint": "Sev-1 response & reporting steps",
        "prompt": "What is the incident escalation process?",
    },
    {
        "key": "card_rbac",
        "tag": "Governance",
        "title": "Classification & RBAC",
        "hint": "Who can read each document tier",
        "prompt": "What are the data classification and RBAC rules?",
    },
]

PIPELINE_STAGES = [
    ("route", "Understand", "Pick best search"),
    ("retrieve", "Find", "Keyword + meaning"),
    ("rerank", "Rank", "Best matches first"),
    ("generate", "Write", "Cited answer"),
    ("ground", "Verify", "Check facts"),
]

# ── Page Config (first Streamlit call) ────────────────────────────────────────
st.set_page_config(
    page_title="Enterprise Intelligent Knowledge Assistant",
    page_icon=":material/neurology:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session State ─────────────────────────────────────────────────────────────
st.session_state.setdefault("chat_messages", [])
st.session_state.setdefault("ingestion_complete", False)
st.session_state.setdefault("conversation_id", None)
st.session_state.setdefault("jwt_token", "")
st.session_state.setdefault("pending_question", None)
st.session_state.setdefault("agent_result", None)
st.session_state.setdefault("feedback_csv_data", None)
st.session_state.setdefault("feedback_summary", None)
st.session_state.setdefault("last_jobs", [])
st.session_state.setdefault("retrieval_top_k", 4)
st.session_state.setdefault("retrieval_mode", "auto")
st.session_state.setdefault("auto_monitor", False)
st.session_state.setdefault("last_pipeline_stage", "idle")
st.session_state.setdefault("theme_override", "Auto")


def _resolve_theme_mode() -> str:
    """Resolve active UI mode ('dark' | 'light') respecting device preference + manual toggle."""
    choice = st.session_state.get("theme_override", "Auto")
    if choice in ("Dark", "Light"):
        return choice.lower()
    try:
        device_type = getattr(getattr(st, "context", None), "theme", None)
        t_val = getattr(device_type, "type", None) if device_type else None
        if t_val in ("dark", "light"):
            return t_val
    except Exception:
        pass
    return "light"


def _theme_tokens(mode: str) -> dict[str, str]:
    if mode == "dark":
        return {
            "bg": "#0E0D0B",
            "surface": "#171512",
            "surface_2": "#221E1A",
            "border": "#312B24",
            "border_hi": "#4D4235",
            "text": "#EFE5D4",
            "muted": "#B8AC99",
            "accent": "#F26419",
            "accent_hi": "#FF823D",
            "accent_ink": "#0E0D0B",
            "accent_soft": "rgba(242, 100, 25, 0.16)",
            "accent_glow": "rgba(242, 100, 25, 0.28)",
            "sb_bg": "#EAE0CE",
            "sb_surface": "#DFD3BC",
            "sb_border": "#C9BA9E",
            "sb_text": "#141311",
            "sb_muted": "#5C5244",
            "sb_card_bg": "#141311",
            "sb_card_text": "#EFE5D4",
            "sb_card_muted": "#B8AC99",
            "sb_card_code": "#28241E",
            "sb_input_bg": "#FAF4E8",
            "sb_input_text": "#141311",
            "sb_btn_bg": "#DFD3BC",
            "sb_btn_text": "#141311",
            "sb_btn_border": "#BCA98B",
            "hero_a": "#1A1713",
            "hero_b": "#0E0D0B",
            "hero_orb": "rgba(242, 100, 25, 0.24)",
            "hero_ring": "rgba(239, 229, 212, 0.16)",
            "pill_bg": "#EFE5D4",
            "pill_ink": "#0E0D0B",
            "tab_active_bg": "#EFE5D4",
            "tab_active_ink": "#0E0D0B",
            "sheen": "rgba(239, 229, 212, 0.11)",
            "shadow": "rgba(0, 0, 0, 0.65)",
            "marquee_bg": "#141210",
            "chip_bg": "#221E1A",
            "chip_ink": "#EFE5D4",
            "chip_hi_bg": "#EFE5D4",
            "chip_hi_ink": "#0E0D0B",
            "chip_or_bg": "rgba(242, 100, 25, 0.18)",
            "chip_or_ink": "#FFB082",
            "track": "#29241E",
            "primary_a": "#FF7C35",
            "primary_b": "#DF5512",
            "primary_hover_a": "#FF9557",
            "primary_hover_b": "#F26419",
            "dropzone_bg": "#141210",
            "ring_border": "#4D4235",
            "card_bar_done": "#EFE5D4",
            "step_done_bg": "#EFE5D4",
            "step_done_ink": "#0E0D0B",
        }
    return {
        "bg": "#F4ECE0",
        "surface": "#FAF5EC",
        "surface_2": "#EAE0CE",
        "border": "#D1C2A8",
        "border_hi": "#BFA988",
        "text": "#141311",
        "muted": "#5A5146",
        "accent": "#C9470A",
        "accent_hi": "#E8641E",
        "accent_ink": "#FAF5EC",
        "accent_soft": "rgba(201, 71, 10, 0.11)",
        "accent_glow": "rgba(232, 100, 30, 0.22)",
        "sb_bg": "#141311",
        "sb_surface": "#201E1A",
        "sb_border": "#2E2A24",
        "sb_text": "#F4ECE0",
        "sb_muted": "#B8AC99",
        "sb_card_bg": "#211E1A",
        "sb_card_text": "#F4ECE0",
        "sb_card_muted": "#B8AC99",
        "sb_card_code": "#2E2922",
        "sb_input_bg": "#1D1B17",
        "sb_input_text": "#F4ECE0",
        "sb_btn_bg": "#211E1A",
        "sb_btn_text": "#F4ECE0",
        "sb_btn_border": "#3A342B",
        "hero_a": "#FCF8F2",
        "hero_b": "#ECE1CF",
        "hero_orb": "rgba(232, 100, 30, 0.18)",
        "hero_ring": "rgba(20, 19, 17, 0.13)",
        "pill_bg": "#141311",
        "pill_ink": "#F4ECE0",
        "tab_active_bg": "#141311",
        "tab_active_ink": "#F4ECE0",
        "sheen": "rgba(255, 255, 255, 0.42)",
        "shadow": "rgba(20, 19, 17, 0.20)",
        "marquee_bg": "#141311",
        "chip_bg": "#EAE0CE",
        "chip_ink": "#141311",
        "chip_hi_bg": "#141311",
        "chip_hi_ink": "#F4ECE0",
        "chip_or_bg": "rgba(201, 71, 10, 0.12)",
        "chip_or_ink": "#852D05",
        "track": "#E0D3BC",
        "primary_a": "#D4520F",
        "primary_b": "#B33E08",
        "primary_hover_a": "#E8641E",
        "primary_hover_b": "#C9470A",
        "dropzone_bg": "#FAF5EC",
        "ring_border": "#BFA988",
        "card_bar_done": "#141311",
        "step_done_bg": "#141311",
        "step_done_ink": "#F4ECE0",
    }


def _inject_theme_and_motion(mode: str) -> None:
    t = _theme_tokens(mode)
    st.html(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=DM+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root {{
  --ek-bg: {t['bg']};
  --ek-surface: {t['surface']};
  --ek-surface-2: {t['surface_2']};
  --ek-border: {t['border']};
  --ek-border-hi: {t['border_hi']};
  --ek-text: {t['text']};
  --ek-muted: {t['muted']};
  --ek-accent: {t['accent']};
  --ek-accent-hi: {t['accent_hi']};
  --ek-accent-ink: {t['accent_ink']};
  --ek-accent-soft: {t['accent_soft']};
  --ek-accent-glow: {t['accent_glow']};
  --ek-shadow: {t['shadow']};
  --ek-ease: cubic-bezier(0.22, 1, 0.36, 1);
  --ek-spring: cubic-bezier(0.34, 1.56, 0.64, 1);
  --ek-font-display: "Fraunces", Georgia, serif;
  --ek-font-body: "DM Sans", -apple-system, BlinkMacSystemFont, sans-serif;
  --ek-font-mono: "IBM Plex Mono", monospace;
}}

/* ── Global Smooth Theme Cross-Fade ── */
[data-testid="stAppViewContainer"],
[data-testid="stHeader"],
[data-testid="stMain"],
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div {{
  transition: background-color 360ms var(--ek-ease), color 300ms var(--ek-ease), border-color 300ms var(--ek-ease) !important;
}}
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {{
  background-color: var(--ek-bg) !important;
  color: var(--ek-text) !important;
  font-family: var(--ek-font-body) !important;
}}
[data-testid="stHeader"] {{
  background-color: transparent !important;
}}
/* ── Scoped Typography (NEVER override Material Symbols icon spans!) ── */
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] [data-testid="stHeadingWithActionElements"] {{
  font-family: var(--ek-font-display) !important;
  color: var(--ek-text) !important;
  letter-spacing: -0.02em;
}}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] li,
[data-testid="stMain"] label {{
  color: var(--ek-text);
  font-family: var(--ek-font-body);
}}
[data-testid="stMain"] [data-testid="stCaptionContainer"] p,
[data-testid="stMain"] .stCaption {{
  color: var(--ek-muted) !important;
}}
[data-testid="stIconMaterial"],
[class*="material-symbols"] {{
  font-family: "Material Symbols Rounded", "Material Symbols Outlined" !important;
  font-weight: normal !important;
  font-style: normal !important;
  letter-spacing: normal !important;
  text-transform: none !important;
  line-height: 1 !important;
  white-space: nowrap !important;
}}

/* ── Inverted Sidebar Rail (high-contrast across both modes) ── */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div {{
  background-color: {t['sb_bg']} !important;
  border-right: 1px solid {t['sb_border']} !important;
  color: {t['sb_text']} !important;
}}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li,
section[data-testid="stSidebar"] label {{
  color: {t['sb_text']} !important;
  font-family: var(--ek-font-body);
}}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
  color: {t['sb_muted']} !important;
  font-weight: 700;
  text-transform: uppercase;
  font-size: 0.68rem !important;
  letter-spacing: 0.1em;
}}
section[data-testid="stSidebar"] textarea {{
  background: {t['sb_input_bg']} !important;
  color: {t['sb_input_text']} !important;
  border: 1px solid {t['sb_btn_border']} !important;
  font-family: var(--ek-font-mono) !important;
  font-size: 0.78rem !important;
}}
section[data-testid="stSidebar"] textarea::placeholder {{
  color: {t['sb_muted']} !important;
  opacity: 0.85 !important;
}}
/* Sidebar code block (API URL) */
section[data-testid="stSidebar"] [data-testid="stCode"],
section[data-testid="stSidebar"] [data-testid="stCode"] pre,
section[data-testid="stSidebar"] [data-testid="stCode"] code {{
  background: {t['sb_card_bg']} !important;
  color: {t['sb_card_text']} !important;
  border: 1px solid {t['sb_border']} !important;
  font-family: var(--ek-font-mono) !important;
}}
section[data-testid="stSidebar"] [data-testid="stCode"] button,
section[data-testid="stSidebar"] [data-testid="stCode"] svg {{
  color: {t['sb_card_text']} !important;
  fill: {t['sb_card_text']} !important;
}}
/* Sidebar segmented control (Auto / Light / Dark toggle) */
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button,
section[data-testid="stSidebar"] [role="radiogroup"] button {{
  background: {t['sb_btn_bg']} !important;
  color: {t['sb_btn_text']} !important;
  border: 1px solid {t['sb_btn_border']} !important;
  font-family: var(--ek-font-body) !important;
  font-weight: 600 !important;
}}
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button p,
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button span:not([data-testid="stIconMaterial"]) {{
  color: {t['sb_btn_text']} !important;
}}
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button:hover {{
  border-color: var(--ek-accent) !important;
}}
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button[aria-pressed="true"],
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button[data-selected="true"],
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button[kind="segmented_controlActive"] {{
  background: {t['sb_card_bg']} !important;
  border-color: #F26419 !important;
  color: {t['sb_card_text']} !important;
}}
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button[aria-pressed="true"] p,
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button[aria-pressed="true"] span:not([data-testid="stIconMaterial"]),
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button[kind="segmented_controlActive"] p,
section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button[kind="segmented_controlActive"] span:not([data-testid="stIconMaterial"]) {{
  color: {t['sb_card_text']} !important;
}}
/* Sidebar expander (Tips & shortcuts) */
section[data-testid="stSidebar"] [data-testid="stExpander"] details {{
  background: {t['sb_btn_bg']} !important;
  border: 1px solid {t['sb_btn_border']} !important;
  border-radius: 11px !important;
}}
section[data-testid="stSidebar"] [data-testid="stExpander"] summary,
section[data-testid="stSidebar"] [data-testid="stExpander"] summary p {{
  color: {t['sb_btn_text']} !important;
}}
section[data-testid="stSidebar"] [data-testid="stExpander"] summary [data-testid="stIconMaterial"],
section[data-testid="stSidebar"] [data-testid="stExpander"] summary svg {{
  color: {t['sb_btn_text']} !important;
  fill: {t['sb_btn_text']} !important;
}}
/* Sidebar buttons */
section[data-testid="stSidebar"] .stButton > button[kind="secondary"],
section[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-secondary"] {{
  background: {t['sb_btn_bg']} !important;
  border: 1px solid {t['sb_btn_border']} !important;
  color: {t['sb_btn_text']} !important;
}}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] p,
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] span:not([data-testid="stIconMaterial"]),
section[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-secondary"] p,
section[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-secondary"] span:not([data-testid="stIconMaterial"]) {{
  color: {t['sb_btn_text']} !important;
}}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] [data-testid="stIconMaterial"],
section[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-secondary"] [data-testid="stIconMaterial"] {{
  color: {t['sb_btn_text']} !important;
}}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover,
section[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-secondary"]:hover {{
  border-color: var(--ek-accent) !important;
  transform: translate3d(0, -1.5px, 0);
}}
/* Sidebar toggle switch label */
section[data-testid="stSidebar"] [data-testid="stToggle"] label,
section[data-testid="stSidebar"] [data-testid="stToggle"] p {{
  color: {t['sb_text']} !important;
}}

/* ── Keyframes ── */
@keyframes ekFadeUp {{
  from {{ opacity: 0; transform: translate3d(0, 18px, 0); }}
  to   {{ opacity: 1; transform: translate3d(0, 0, 0); }}
}}
@keyframes ekPopIn {{
  from {{ opacity: 0; transform: translate3d(0, 8px, 0) scale(0.975); }}
  to   {{ opacity: 1; transform: translate3d(0, 0, 0) scale(1); }}
}}
@keyframes ekAurora {{
  0%, 100% {{ transform: translate3d(-4%, -2%, 0) scale(1); opacity: 0.78; }}
  50%      {{ transform: translate3d(6%, 5%, 0) scale(1.16); opacity: 1; }}
}}
@keyframes ekSweep {{
  0%   {{ background-position: 0% 50%; }}
  50%  {{ background-position: 100% 50%; }}
  100% {{ background-position: 0% 50%; }}
}}
@keyframes ekOrbitCW {{
  from {{ transform: rotate(0deg); }}
  to   {{ transform: rotate(360deg); }}
}}
@keyframes ekOrbitCCW {{
  from {{ transform: rotate(360deg); }}
  to   {{ transform: rotate(0deg); }}
}}
@keyframes ekMarquee {{
  from {{ transform: translate3d(0, 0, 0); }}
  to   {{ transform: translate3d(-50%, 0, 0); }}
}}
@keyframes ekPulseOrange {{
  0%, 100% {{ transform: scale(1); box-shadow: 0 0 0 0 rgba(242, 100, 25, 0.58); }}
  50%      {{ transform: scale(1.15); box-shadow: 0 0 0 8px rgba(242, 100, 25, 0); }}
}}
@keyframes ekPulseGreen {{
  0%, 100% {{ box-shadow: 0 0 0 0 rgba(63, 185, 120, 0.58); }}
  50%      {{ box-shadow: 0 0 0 8px rgba(63, 185, 120, 0); }}
}}
@keyframes ekFlow {{
  0%   {{ background-position: 0% 0%; }}
  100% {{ background-position: 200% 0%; }}
}}
@keyframes ekGrowBar {{
  from {{ transform: scaleX(0); }}
  to   {{ transform: scaleX(1); }}
}}
@keyframes ekBounce {{
  0%, 80%, 100% {{ transform: translateY(0) scale(0.84); opacity: 0.36; }}
  40% {{ transform: translateY(-5px) scale(1.1); opacity: 1; }}
}}
@keyframes ekGlowBorder {{
  0%, 100% {{ border-color: rgba(242, 100, 25, 0.35); }}
  50%      {{ border-color: rgba(255, 130, 61, 0.95); }}
}}

/* ── Main Layout ── */
[data-testid="stMain"] .block-container,
.main .block-container {{
  padding-top: 1.15rem;
  padding-bottom: 3rem;
  max-width: 1320px;
}}

/* ── Hero Stage ── */
.ek-hero {{
  position: relative;
  overflow: hidden;
  background: radial-gradient(circle at 86% 18%, {t['hero_orb']}, transparent 45%),
              linear-gradient(135deg, {t['hero_a']} 0%, {t['hero_b']} 100%);
  border: 1px solid var(--ek-border-hi);
  border-radius: 22px;
  padding: 1.55rem 1.85rem;
  margin-bottom: 0.65rem;
  box-shadow: 0 20px 44px -26px var(--ek-shadow);
  animation: ekFadeUp 0.55s var(--ek-ease) both;
}}
.ek-hero::before {{
  content: "";
  position: absolute;
  inset: -45% -18% auto auto;
  width: 420px;
  height: 420px;
  border-radius: 50%;
  background: radial-gradient(circle, {t['hero_orb']} 0%, transparent 68%);
  pointer-events: none;
  animation: ekAurora 11s ease-in-out infinite;
}}
.ek-hero::after {{
  content: "";
  position: absolute;
  inset: auto 0 0 0;
  height: 3.5px;
  background: linear-gradient(90deg, var(--ek-text) 0%, var(--ek-accent) 42%, var(--ek-accent-hi) 68%, var(--ek-text) 100%);
  background-size: 240% 100%;
  animation: ekSweep 6s linear infinite;
}}
.ek-orbit {{
  position: absolute;
  right: -48px;
  top: -54px;
  width: 220px;
  height: 220px;
  border-radius: 50%;
  border: 1.5px solid {t['hero_ring']};
  pointer-events: none;
  animation: ekOrbitCW 28s linear infinite;
}}
.ek-orbit::before {{
  content: "";
  position: absolute;
  inset: 26px;
  border-radius: 50%;
  border: 1.5px dashed rgba(242, 100, 25, 0.36);
  animation: ekOrbitCCW 18s linear infinite;
}}
.ek-orbit::after {{
  content: "";
  position: absolute;
  top: -5px;
  left: 50%;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--ek-accent-hi);
  box-shadow: 0 0 14px var(--ek-accent);
}}
.ek-hero-row {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-end;
  gap: 1.1rem;
  position: relative;
  z-index: 1;
}}
.ek-eyebrow {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 0.24rem 0.72rem;
  border-radius: 999px;
  background: var(--ek-accent-soft);
  border: 1px solid rgba(242, 100, 25, 0.32);
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ek-text);
  margin-bottom: 0.65rem;
}}
.ek-hero-title {{
  font-family: var(--ek-font-display) !important;
  font-size: clamp(1.8rem, 3.1vw, 2.55rem);
  font-weight: 600;
  letter-spacing: -0.03em;
  color: var(--ek-text);
  line-height: 1.06;
  margin: 0 0 0.45rem 0;
  font-variation-settings: "opsz" 72;
}}
.ek-hero-title em {{
  font-style: italic;
  color: var(--ek-accent);
}}
.ek-hero-sub {{
  font-family: var(--ek-font-body);
  font-size: 0.96rem;
  color: var(--ek-muted);
  max-width: 64ch;
  margin: 0;
  line-height: 1.5;
}}
.ek-status-pill {{
  display: inline-flex;
  align-items: center;
  gap: 9px;
  background: {t['pill_bg']};
  color: {t['pill_ink']};
  border-radius: 999px;
  padding: 0.5rem 1.05rem;
  font-size: 0.8rem;
  font-weight: 700;
  white-space: nowrap;
  box-shadow: 0 10px 22px -12px var(--ek-shadow);
  transition: transform 250ms var(--ek-spring), box-shadow 250ms var(--ek-ease);
}}
.ek-status-pill:hover {{
  transform: translateY(-3px) scale(1.04);
  box-shadow: 0 14px 26px -10px var(--ek-accent-glow);
}}
.ek-dot {{
  width: 9px;
  height: 9px;
  border-radius: 50%;
  display: inline-block;
  flex-shrink: 0;
}}
.ek-dot-online  {{ background: #269B5C; animation: ekPulseGreen 2.1s ease-in-out infinite; }}
.ek-dot-warn    {{ background: #F26419; animation: ekPulseOrange 1.8s ease-in-out infinite; }}
.ek-dot-offline {{ background: #C9473A; }}

/* ── At-a-Glance Readiness Strip (instant comprehension) ── */
.ek-ready-strip {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 0.6rem;
  margin: 0.1rem 0 0.7rem 0;
  animation: ekFadeUp 0.58s var(--ek-ease) 0.06s both;
}}
.ek-ready-item {{
  display: flex;
  align-items: center;
  gap: 10px;
  background: var(--ek-surface);
  border: 1px solid var(--ek-border);
  border-radius: 13px;
  padding: 0.62rem 0.85rem;
  transition: transform 240ms var(--ek-spring), border-color 220ms var(--ek-ease), box-shadow 220ms var(--ek-ease);
}}
.ek-ready-item:hover {{
  transform: translate3d(0, -3px, 0);
  border-color: var(--ek-accent);
  box-shadow: 0 12px 24px -16px var(--ek-accent-glow);
}}
.ek-rbadge {{
  width: 28px;
  height: 28px;
  border-radius: 9px;
  display: grid;
  place-items: center;
  font-family: var(--ek-font-mono);
  font-size: 0.76rem;
  font-weight: 700;
  flex-shrink: 0;
  transition: transform 260ms var(--ek-spring);
}}
.ek-ready-item:hover .ek-rbadge {{ transform: rotate(-6deg) scale(1.1); }}
.ek-rbadge-ok   {{ background: {t['chip_hi_bg']}; color: {t['chip_hi_ink']}; }}
.ek-rbadge-todo {{ background: var(--ek-accent); color: var(--ek-accent-ink); }}
.ek-rtitle {{
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--ek-text);
  line-height: 1.18;
}}
.ek-rsub {{
  font-size: 0.72rem;
  color: var(--ek-muted);
}}

/* ── Capability Marquee (pauses on hover) ── */
.ek-marquee {{
  overflow: hidden;
  border-radius: 11px;
  border: 1px solid var(--ek-border);
  background: {t['marquee_bg']};
  padding: 0.44rem 0;
  margin-bottom: 0.85rem;
  mask-image: linear-gradient(90deg, transparent, #000 7%, #000 93%, transparent);
  -webkit-mask-image: linear-gradient(90deg, transparent, #000 7%, #000 93%, transparent);
}}
.ek-marquee-track {{
  display: flex;
  width: max-content;
  gap: 1.8rem;
  animation: ekMarquee 32s linear infinite;
}}
.ek-marquee:hover .ek-marquee-track {{ animation-play-state: paused; }}
.ek-m-item {{
  font-family: var(--ek-font-mono) !important;
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  color: #EFE5D4 !important;
  white-space: nowrap;
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
}}
.ek-m-dot {{
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #F26419;
}}

/* ── Sidebar Brand & Session Card ── */
.ek-brand {{
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 0.15rem 0 0.85rem 0;
  margin-bottom: 0.6rem;
  border-bottom: 1.5px solid {t['sb_border']};
  animation: ekFadeUp 0.4s var(--ek-ease) both;
}}
.ek-monogram {{
  width: 40px;
  height: 40px;
  border-radius: 11px;
  background: {t['sb_card_bg']};
  color: {t['sb_card_text']};
  border: 2px solid #F26419;
  display: grid;
  place-items: center;
  font-family: var(--ek-font-display);
  font-weight: 700;
  font-size: 1.05rem;
  transition: transform 280ms var(--ek-spring), background-color 220ms var(--ek-ease);
}}
.ek-brand:hover .ek-monogram {{
  transform: rotate(-8deg) scale(1.08);
  background: #F26419;
  color: #0E0D0B;
}}
.ek-brand-name {{
  font-family: var(--ek-font-display);
  font-weight: 600;
  font-size: 1rem;
  color: {t['sb_text']};
  line-height: 1.15;
}}
.ek-brand-sub {{
  font-size: 0.72rem;
  color: {t['sb_muted']};
}}
.ek-sb-card {{
  background: {t['sb_card_bg']};
  border: 1px solid {t['sb_border']};
  border-left: 3px solid #F26419;
  border-radius: 12px;
  padding: 0.74rem 0.88rem;
  margin: 0.5rem 0 0.8rem 0;
  font-size: 0.79rem;
  color: {t['sb_card_text']};
  transition: transform 220ms var(--ek-spring), box-shadow 220ms var(--ek-ease);
}}
.ek-sb-card:hover {{
  transform: translate3d(3px, -1px, 0);
  box-shadow: 0 10px 20px -12px rgba(0, 0, 0, 0.55);
}}
.ek-sb-label {{
  font-size: 0.64rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: {t['sb_card_muted']};
  margin-bottom: 0.25rem;
}}

/* ── Staggered KPI Cards with Sheen Sweep ── */
[data-testid="stMetric"] {{
  position: relative;
  overflow: hidden;
  background: var(--ek-surface) !important;
  border: 1px solid var(--ek-border) !important;
  border-radius: 15px !important;
  padding: 0.9rem 1.05rem !important;
  transition: transform 280ms var(--ek-spring), border-color 220ms var(--ek-ease), box-shadow 260ms var(--ek-ease);
  animation: ekFadeUp 0.55s var(--ek-ease) both;
}}
[data-testid="column"]:nth-child(1) [data-testid="stMetric"] {{ animation-delay: 0.04s; }}
[data-testid="column"]:nth-child(2) [data-testid="stMetric"] {{ animation-delay: 0.11s; }}
[data-testid="column"]:nth-child(3) [data-testid="stMetric"] {{ animation-delay: 0.18s; }}
[data-testid="column"]:nth-child(4) [data-testid="stMetric"] {{ animation-delay: 0.25s; }}
[data-testid="stMetric"]::before {{
  content: "";
  position: absolute;
  top: 0;
  left: -120%;
  width: 65%;
  height: 100%;
  background: linear-gradient(110deg, transparent, {t['sheen']}, transparent);
  transform: skewX(-18deg);
  transition: left 620ms var(--ek-ease);
  pointer-events: none;
}}
[data-testid="stMetric"]:hover::before {{ left: 165%; }}
[data-testid="stMetric"]:hover {{
  transform: translate3d(0, -4px, 0) scale(1.018);
  border-color: var(--ek-accent) !important;
  box-shadow: 0 16px 32px -18px var(--ek-accent-glow);
}}
[data-testid="stMetricLabel"] p {{
  font-size: 0.71rem !important;
  font-weight: 700 !important;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--ek-muted) !important;
}}
[data-testid="stMetricValue"] {{
  font-family: var(--ek-font-display) !important;
  font-weight: 600 !important;
  color: var(--ek-text) !important;
}}
[data-testid="stMetricDelta"] {{
  background: var(--ek-accent-soft) !important;
  border: 1px solid rgba(242, 100, 25, 0.34) !important;
  border-radius: 999px !important;
  padding: 0.14rem 0.58rem !important;
  width: fit-content !important;
  margin-top: 0.25rem !important;
}}
[data-testid="stMetricDelta"] > div,
[data-testid="stMetricDelta"] span,
[data-testid="stMetricDelta"] p {{
  background: transparent !important;
  color: var(--ek-text) !important;
  font-family: var(--ek-font-mono) !important;
  font-size: 0.71rem !important;
  font-weight: 600 !important;
}}
[data-testid="stMetricDelta"] svg {{
  fill: var(--ek-accent) !important;
  color: var(--ek-accent) !important;
}}

/* ── Bordered Containers & Interactive Cards ── */
[data-testid="stVerticalBlockBorderWrapper"] {{
  background: var(--ek-surface);
  border-color: var(--ek-border) !important;
  border-radius: 16px !important;
  transition: border-color 240ms var(--ek-ease), transform 240ms var(--ek-spring), box-shadow 240ms var(--ek-ease);
}}
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"]:hover {{
  border-color: var(--ek-border-hi) !important;
}}

/* ── Tactile Spring Buttons + Liquid Light Sweep ── */
.stButton > button,
.stDownloadButton > button {{
  position: relative;
  overflow: hidden;
  font-family: var(--ek-font-body) !important;
  font-weight: 600 !important;
  transition: transform 240ms var(--ek-spring), box-shadow 220ms var(--ek-ease),
              border-color 220ms var(--ek-ease), background-color 220ms var(--ek-ease),
              color 180ms var(--ek-ease) !important;
}}
.stButton > button::after,
.stDownloadButton > button::after {{
  content: "";
  position: absolute;
  top: 0;
  left: -130%;
  width: 60%;
  height: 100%;
  background: linear-gradient(105deg, transparent, rgba(255, 255, 255, 0.25), transparent);
  transform: skewX(-20deg);
  transition: left 560ms var(--ek-ease);
  pointer-events: none;
}}
.stButton > button:hover::after,
.stDownloadButton > button:hover::after {{ left: 165%; }}
.stButton > button:hover,
.stDownloadButton > button:hover {{
  transform: translate3d(0, -2px, 0);
  box-shadow: 0 10px 22px -12px var(--ek-accent-glow);
}}
.stButton > button:active,
.stDownloadButton > button:active {{
  transform: translate3d(0, 0, 0) scale(0.965);
}}
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"],
.stDownloadButton > button[kind="primary"],
.stDownloadButton > button[data-testid="stBaseButton-primary"] {{
  background: linear-gradient(135deg, {t['primary_a']} 0%, {t['primary_b']} 100%) !important;
  border-color: {t['primary_b']} !important;
  color: var(--ek-accent-ink) !important;
}}
.stButton > button[kind="primary"] p,
.stButton > button[kind="primary"] span:not([data-testid="stIconMaterial"]),
.stButton > button[kind="primary"] [data-testid="stIconMaterial"],
.stButton > button[data-testid="stBaseButton-primary"] p,
.stButton > button[data-testid="stBaseButton-primary"] span:not([data-testid="stIconMaterial"]),
.stButton > button[data-testid="stBaseButton-primary"] [data-testid="stIconMaterial"],
.stDownloadButton > button[kind="primary"] p,
.stDownloadButton > button[kind="primary"] [data-testid="stIconMaterial"],
.stDownloadButton > button[data-testid="stBaseButton-primary"] p {{
  color: var(--ek-accent-ink) !important;
}}
.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover {{
  background: linear-gradient(135deg, {t['primary_hover_a']} 0%, {t['primary_hover_b']} 100%) !important;
  box-shadow: 0 12px 28px -10px var(--ek-accent-glow) !important;
}}
[data-testid="stMain"] .stButton > button[kind="secondary"],
[data-testid="stMain"] .stButton > button[data-testid="stBaseButton-secondary"],
[data-testid="stMain"] .stDownloadButton > button[kind="secondary"] {{
  background: var(--ek-surface-2) !important;
  border-color: var(--ek-border-hi) !important;
  color: var(--ek-text) !important;
}}
[data-testid="stMain"] .stButton > button[kind="secondary"]:hover,
[data-testid="stMain"] .stButton > button[data-testid="stBaseButton-secondary"]:hover,
[data-testid="stMain"] .stDownloadButton > button[kind="secondary"]:hover {{
  border-color: var(--ek-accent) !important;
  color: var(--ek-text) !important;
}}

/* ── Tabs: Pill Highlight + Sliding Ember Bar ── */
[data-baseweb="tab-list"] {{
  gap: 0.45rem !important;
  border-bottom: 1.5px solid var(--ek-border) !important;
  padding: 0.2rem 0 0.25rem 0;
}}
[data-baseweb="tab"] {{
  border-radius: 10px !important;
  padding: 0.56rem 1.05rem !important;
  font-family: var(--ek-font-display) !important;
  font-weight: 600 !important;
  font-size: 0.9rem !important;
  color: var(--ek-muted) !important;
  transition: color 200ms var(--ek-ease), background-color 200ms var(--ek-ease), transform 220ms var(--ek-spring) !important;
}}
[data-baseweb="tab"]:hover {{
  color: var(--ek-text) !important;
  background: var(--ek-accent-soft) !important;
  transform: translateY(-1.5px);
}}
[data-baseweb="tab"][aria-selected="true"] {{
  background: {t['tab_active_bg']} !important;
}}
[data-baseweb="tab"][aria-selected="true"] p,
[data-baseweb="tab"][aria-selected="true"] span {{
  color: {t['tab_active_ink']} !important;
}}
[data-baseweb="tab-highlight"] {{
  background-color: var(--ek-accent-hi) !important;
  height: 3.5px !important;
  border-radius: 3px;
  box-shadow: 0 0 12px var(--ek-accent-glow);
  transition: transform 320ms var(--ek-ease), width 320ms var(--ek-ease) !important;
}}

/* ── Expander Hover Accent Slide ── */
[data-testid="stExpander"] details {{
  background: var(--ek-surface) !important;
  border: 1px solid var(--ek-border) !important;
  border-left: 3px solid transparent !important;
  border-radius: 12px !important;
  transition: border-color 220ms var(--ek-ease), box-shadow 220ms var(--ek-ease);
}}
[data-testid="stExpander"] details:hover,
[data-testid="stExpander"] details[open] {{
  border-left-color: var(--ek-accent) !important;
  border-color: var(--ek-border-hi) !important;
}}

/* ── Living 5-Stage Pipeline Strip ── */
.ek-pipeline {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.35rem;
  background: var(--ek-surface);
  border: 1px solid var(--ek-border);
  border-radius: 15px;
  padding: 0.65rem 0.9rem;
  margin: 0.4rem 0 0.9rem 0;
  overflow-x: auto;
}}
.ek-pnode {{
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0.38rem 0.72rem;
  border-radius: 999px;
  background: var(--ek-surface-2);
  border: 1px solid var(--ek-border);
  white-space: nowrap;
  transition: transform 240ms var(--ek-spring), border-color 220ms var(--ek-ease), box-shadow 220ms var(--ek-ease);
}}
.ek-pnode:hover {{
  transform: translateY(-2.5px) scale(1.03);
  border-color: var(--ek-accent);
  box-shadow: 0 8px 18px -12px var(--ek-accent-glow);
}}
.ek-pnode.active {{
  background: var(--ek-accent-soft);
  border-color: var(--ek-accent-hi);
  animation: ekGlowBorder 1.3s ease-in-out infinite;
}}
.ek-pnode.done {{
  background: {t['step_done_bg']};
  border-color: {t['step_done_bg']};
}}
.ek-pnum {{
  width: 21px;
  height: 21px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  font-family: var(--ek-font-mono);
  font-size: 0.68rem;
  font-weight: 700;
  background: var(--ek-bg);
  color: var(--ek-text);
}}
.ek-pnode.active .ek-pnum {{ background: var(--ek-accent); color: var(--ek-accent-ink); }}
.ek-pnode.done .ek-pnum   {{ background: var(--ek-accent); color: var(--ek-accent-ink); }}
.ek-ptitle {{
  font-family: var(--ek-font-display);
  font-size: 0.79rem;
  font-weight: 600;
  color: var(--ek-text);
}}
.ek-pnode.done .ek-ptitle {{ color: {t['step_done_ink']}; }}
.ek-psub {{
  font-size: 0.67rem;
  color: var(--ek-muted);
}}
.ek-pnode.done .ek-psub {{ color: {t['step_done_ink']}; opacity: 0.78; }}
.ek-pconn {{
  flex: 1;
  min-width: 14px;
  height: 2.5px;
  border-radius: 3px;
  background: linear-gradient(90deg, var(--ek-border), var(--ek-accent), var(--ek-text), var(--ek-border));
  background-size: 200% 100%;
  opacity: 0.48;
}}
.ek-pconn.flowing {{
  opacity: 1;
  animation: ekFlow 1.15s linear infinite;
}}

/* ── Upload Dropzone Pulse ── */
[data-testid="stFileUploaderDropzone"] {{
  background: {t['dropzone_bg']} !important;
  border: 1.5px dashed {t['ring_border']} !important;
  border-radius: 14px !important;
  transition: border-color 240ms var(--ek-ease), background-color 240ms var(--ek-ease), transform 240ms var(--ek-spring) !important;
}}
[data-testid="stFileUploaderDropzone"]:hover {{
  border-color: var(--ek-accent) !important;
  background: var(--ek-accent-soft) !important;
  transform: scale(1.01);
}}
[data-testid="stFileUploaderDropzone"] button {{
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
  gap: 0.45rem !important;
  white-space: nowrap !important;
  background: var(--ek-surface-2) !important;
  color: var(--ek-text) !important;
  border: 1px solid var(--ek-border-hi) !important;
  border-radius: 10px !important;
  padding: 0.4rem 0.95rem !important;
  font-weight: 600 !important;
  overflow: visible !important;
}}
[data-testid="stFileUploaderDropzone"] button::after {{
  display: none !important;
}}
[data-testid="stFileUploaderDropzone"] button:hover {{
  border-color: var(--ek-accent) !important;
  background: var(--ek-accent-soft) !important;
}}
[data-testid="stFileUploaderDropzone"] small,
[data-testid="stFileUploaderDropzoneInstructions"] span:not([data-testid="stIconMaterial"]) {{
  color: var(--ek-muted) !important;
}}
[data-testid="stFileUploaderDropzone"] [data-testid="stIconMaterial"],
[data-testid="stFileUploaderDropzone"] svg {{
  color: var(--ek-text) !important;
  fill: currentColor !important;
}}

/* ── Chat & Welcome ── */
[data-testid="stChatMessage"] {{
  background: var(--ek-surface) !important;
  border: 1px solid var(--ek-border) !important;
  border-radius: 16px !important;
  padding: 0.95rem 1.15rem !important;
  margin-bottom: 0.75rem;
  animation: ekPopIn 0.36s var(--ek-ease) both;
  transition: border-color 220ms var(--ek-ease), box-shadow 220ms var(--ek-ease);
}}
[data-testid="stChatMessage"]:hover {{
  border-color: var(--ek-border-hi) !important;
  box-shadow: 0 10px 24px -18px var(--ek-shadow);
}}
.ek-welcome {{
  background: radial-gradient(circle at 50% 0%, var(--ek-accent-soft), transparent 62%), var(--ek-surface);
  border: 1px solid var(--ek-border-hi);
  border-radius: 18px;
  padding: 1.45rem 1.65rem;
  margin: 0.3rem 0 0.9rem 0;
  text-align: center;
  animation: ekFadeUp 0.48s var(--ek-ease) both;
}}
.ek-welcome h3 {{
  font-family: var(--ek-font-display);
  color: var(--ek-text);
  margin: 0 0 0.3rem 0;
  font-size: 1.32rem;
}}
.ek-welcome p {{
  color: var(--ek-muted);
  margin: 0 auto;
  max-width: 58ch;
  font-size: 0.91rem;
}}

/* ── Source Evidence Card ── */
.ek-src-card {{
  background: var(--ek-surface-2);
  border: 1px solid var(--ek-border);
  border-left: 3.5px solid var(--ek-accent);
  border-radius: 12px;
  padding: 0.78rem 0.98rem;
  margin-bottom: 0.58rem;
  transition: transform 240ms var(--ek-spring), border-color 220ms var(--ek-ease), box-shadow 220ms var(--ek-ease);
}}
.ek-src-card:hover {{
  transform: translate3d(5px, -1.5px, 0);
  border-color: var(--ek-accent);
  box-shadow: 0 12px 24px -16px var(--ek-accent-glow);
}}
.ek-src-head {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.3rem;
}}
.ek-src-title {{
  font-weight: 600;
  font-size: 0.9rem;
  color: var(--ek-text);
  font-family: var(--ek-font-display);
}}
.ek-chip {{
  display: inline-block;
  font-size: 0.71rem;
  font-weight: 600;
  font-family: var(--ek-font-mono) !important;
  padding: 0.16rem 0.56rem;
  border-radius: 999px;
  background: {t['chip_bg']} !important;
  color: {t['chip_ink']} !important;
  border: 1px solid var(--ek-border-hi);
}}
.ek-chip-orange {{
  background: {t['chip_or_bg']} !important;
  color: {t['chip_or_ink']} !important;
  border-color: rgba(242, 100, 25, 0.42);
}}
.ek-chip-hi {{
  background: {t['chip_hi_bg']} !important;
  color: {t['chip_hi_ink']} !important;
  border-color: {t['chip_hi_bg']};
}}
.ek-score-track {{
  height: 5px;
  width: 100%;
  background: {t['track']};
  border-radius: 999px;
  overflow: hidden;
  margin: 0.42rem 0;
}}
.ek-score-fill {{
  height: 100%;
  border-radius: 999px;
  transform-origin: left center;
  background: linear-gradient(90deg, var(--ek-text) 0%, var(--ek-accent) 55%, var(--ek-accent-hi) 100%);
  animation: ekGrowBar 0.72s var(--ek-ease) both;
}}
.ek-src-excerpt {{
  font-size: 0.83rem;
  color: var(--ek-muted);
  line-height: 1.5;
  margin-top: 0.25rem;
}}

/* ── Streaming Pulse ── */
.ek-thinking {{
  display: inline-flex;
  align-items: center;
  gap: 9px;
  color: var(--ek-text);
  font-size: 0.84rem;
  font-weight: 600;
  margin-bottom: 0.35rem;
}}
.ek-dots {{ display: inline-flex; gap: 4px; }}
.ek-dots i {{
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--ek-accent);
  display: inline-block;
  animation: ekBounce 1.15s ease-in-out infinite;
}}
.ek-dots i:nth-child(2) {{ animation-delay: 0.16s; background: var(--ek-text); }}
.ek-dots i:nth-child(3) {{ animation-delay: 0.32s; background: var(--ek-accent-hi); }}

/* ── Step Chips (Tab 4) ── */
.ek-steps {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.55rem;
  margin: 0.25rem 0 0.9rem 0;
}}
.ek-step-chip {{
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 0.38rem 0.82rem;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 600;
  border: 1px solid var(--ek-border);
  background: var(--ek-surface);
  color: var(--ek-muted);
  transition: transform 220ms var(--ek-spring), border-color 220ms var(--ek-ease);
}}
.ek-step-chip:hover {{ transform: translateY(-2px); border-color: var(--ek-accent); }}
.ek-step-chip.active {{ background: var(--ek-accent); border-color: var(--ek-accent); color: var(--ek-accent-ink); }}
.ek-step-chip.done   {{ background: {t['step_done_bg']}; border-color: {t['step_done_bg']}; color: {t['step_done_ink']}; }}

.ek-formats {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.42rem;
  margin: 0.35rem 0 0.7rem 0;
}}

/* Inputs & focus halos */
[data-testid="stMain"] input,
[data-testid="stMain"] textarea,
[data-testid="stMain"] [data-baseweb="select"] > div {{
  background-color: var(--ek-surface-2) !important;
  color: var(--ek-text) !important;
  border-color: var(--ek-border) !important;
}}
textarea:focus, input:focus, [data-testid="stChatInputTextArea"]:focus {{
  border-color: var(--ek-accent) !important;
  box-shadow: 0 0 0 3px var(--ek-accent-glow) !important;
}}

@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }}
}}
</style>
"""
    )


# ── Helpers & Cached API Calls ────────────────────────────────────────────────
def _auth_headers() -> dict[str, str]:
    token = st.session_state.jwt_token.strip()
    return {"Authorization": f"Bearer {token}"} if token else {}


def _generate_local_token() -> str:
    settings = get_settings()
    payload = {
        "sub": "ui-user",
        "domain": "all",
        "actions": [
            "read:public",
            "read:internal",
            "read:confidential",
            "read:restricted",
        ],
        "exp": datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=8),
    }
    return jose_jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def _decode_token_preview(token: str) -> dict | None:
    if not token:
        return None
    try:
        return jose_jwt.get_unverified_claims(token.strip())
    except Exception:
        return None


@st.cache_data(ttl=8, show_spinner=False)
def _fetch_health(api_base: str) -> tuple[bool, dict, str]:
    try:
        r = requests.get(f"{api_base}/health", timeout=2)
        data = r.json()
        ok = r.ok and data.get("status") == "ok"
        return ok, data, ""
    except Exception as exc:
        return False, {}, str(exc)[:60]


@st.cache_data(ttl=10, show_spinner=False)
def _fetch_documents(api_base: str) -> tuple[list[dict], str]:
    try:
        r = requests.get(f"{api_base}/documents", timeout=8)
        r.raise_for_status()
        payload = r.json()
        return (payload if isinstance(payload, list) else []), ""
    except Exception as exc:
        return [], str(exc)


def _invalidate_api_caches() -> None:
    _fetch_health.clear()
    _fetch_documents.clear()


def _infer_stage_from_step(step_text: str) -> str:
    low = step_text.lower()
    if "ground" in low or "verify" in low:
        return "ground"
    if "generat" in low or "answer" in low or "draft" in low:
        return "generate"
    if "rerank" in low or "cross" in low:
        return "rerank"
    if "retriev" in low or "search" in low or "bm25" in low or "chunk" in low:
        return "retrieve"
    return "route"


def _render_pipeline_strip(active_stage: str = "idle", completed: bool = False) -> str:
    order = [k for k, _, _ in PIPELINE_STAGES]
    active_idx = order.index(active_stage) if active_stage in order else -1
    parts: list[str] = ['<div class="ek-pipeline">']
    for i, (key, title, sub) in enumerate(PIPELINE_STAGES):
        if completed or (active_idx >= 0 and i < active_idx):
            cls = "done"
        elif i == active_idx:
            cls = "active"
        else:
            cls = ""
        parts.append(
            f'<div class="ek-pnode {cls}">'
            f'<span class="ek-pnum">{i + 1}</span>'
            f'<div><div class="ek-ptitle">{html.escape(title)}</div>'
            f'<div class="ek-psub">{html.escape(sub)}</div></div>'
            f"</div>"
        )
        if i < len(PIPELINE_STAGES) - 1:
            flowing = "flowing" if (completed or (active_idx >= 0 and i <= active_idx)) else ""
            parts.append(f'<div class="ek-pconn {flowing}"></div>')
    parts.append("</div>")
    return "".join(parts)


def _render_grounded_badge(grounded: bool) -> None:
    if grounded:
        st.badge("Verified from sources", color="green", icon=":material/verified:")
    else:
        st.badge("Needs review", color="orange", icon=":material/warning:")


def _render_source_evidence(sources: list[dict], title: str = "Source evidence") -> None:
    if not sources:
        return
    with st.expander(f"{title} ({len(sources)})", expanded=False, icon=":material/menu_book:"):
        for s in sources:
            src = html.escape(str(s.get("source", "unknown")))
            page = s.get("page")
            page_txt = f"p.{page}" if page is not None else "n/a"
            ctype = html.escape(str(s.get("content_type") or "text"))
            score = s.get("score")
            score_num = float(score) if isinstance(score, (int, float)) else None
            score_txt = f"{score_num:.3f}" if score_num is not None else "n/a"
            pct = max(5, min(100, int((score_num or 0.0) * 100))) if score_num is not None else 0
            excerpt = html.escape(str(s.get("excerpt") or ""))
            excerpt_html = f'<div class="ek-src-excerpt">{excerpt}</div>' if excerpt else ""
            bar_html = (
                f'<div class="ek-score-track"><div class="ek-score-fill" style="width:{pct}%;"></div></div>'
                if score_num is not None
                else ""
            )
            st.html(
                f"""
<div class="ek-src-card">
  <div class="ek-src-head">
    <span class="ek-src-title">{src}</span>
    <span>
      <span class="ek-chip ek-chip-hi">{html.escape(page_txt)}</span>
      <span class="ek-chip ek-chip-orange">{ctype}</span>
      <span class="ek-chip">match {html.escape(score_txt)}</span>
    </span>
  </div>
  {bar_html}
  {excerpt_html}
</div>
"""
            )


def _submit_feedback(
    question: str,
    answer: str,
    sources: list[dict],
    rating: str,
    comment: str | None,
) -> bool:
    try:
        resp = requests.post(
            f"{API_BASE}/feedback",
            json={
                "question": question,
                "answer": answer,
                "sources": sources,
                "rating": rating,
                "comment": comment.strip() if comment and comment.strip() else None,
                "conversation_id": st.session_state.conversation_id,
            },
            headers=_auth_headers(),
            timeout=15,
        )
        resp.raise_for_status()
        st.toast("Feedback saved — thank you!", icon=":material/check_circle:")
        return True
    except Exception as exc:
        st.error(f"Could not submit feedback: {exc}")
        return False


def _feedback_rows_to_csv(rows: list[dict]) -> str:
    output = io.StringIO()
    fieldnames = [
        "feedback_id",
        "conversation_id",
        "rating",
        "failure_mode",
        "question",
        "answer",
        "comment",
        "sources",
        "created_at",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        writer.writerow(
            {
                "feedback_id": row.get("feedback_id", ""),
                "conversation_id": row.get("conversation_id", ""),
                "rating": row.get("rating", ""),
                "failure_mode": row.get("failure_mode", ""),
                "question": row.get("question", ""),
                "answer": row.get("answer", ""),
                "comment": row.get("comment", ""),
                "sources": json.dumps(row.get("sources", [])),
                "created_at": row.get("created_at", ""),
            }
        )
    return output.getvalue()


@st.dialog("Clear conversation history?")
def _confirm_clear_chat() -> None:
    st.write("This clears the current browser chat. Saved PostgreSQL history remains available for audit.")
    col_a, col_b = st.columns(2)
    if col_a.button("Cancel", width="stretch"):
        st.rerun()
    if col_b.button("Clear chat", type="primary", width="stretch"):
        st.session_state.chat_messages = []
        st.session_state.conversation_id = None
        st.session_state.last_pipeline_stage = "idle"
        st.toast("Conversation cleared", icon=":material/delete_sweep:")
        st.rerun()


@st.dialog("Flush entire answer cache?")
def _confirm_flush_all_cache() -> None:
    st.write("Every cached answer will be cleared. The next question will run fresh retrieval and generation.")
    col_a, col_b = st.columns(2)
    if col_a.button("Cancel", width="stretch"):
        st.rerun()
    if col_b.button("Flush all", type="primary", width="stretch"):
        try:
            resp = requests.delete(
                f"{API_BASE}/cache?expired_only=false",
                headers=_auth_headers(),
                timeout=10,
            )
            resp.raise_for_status()
            st.toast("Cache flushed", icon=":material/cleaning_services:")
            st.rerun()
        except Exception as exc:
            st.error(f"Flush failed: {exc}")


@st.fragment(run_every="15s")
def _live_pulse_badge() -> None:
    ok, data, _ = _fetch_health(API_BASE)
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    if ok:
        st.caption(f":green[:material/sensors:] Live · DB `{data.get('db', 'ok')}` · {ts}")
    else:
        st.caption(f":orange[:material/sensors_off:] Offline · checked {ts}")


# ── Sidebar: Theme Toggle, Auth & Live Controls ───────────────────────────────
with st.sidebar:
    st.html(
        """
<div class="ek-brand">
  <div class="ek-monogram">EK</div>
  <div>
    <div class="ek-brand-name">Knowledge Assistant</div>
    <div class="ek-brand-sub">Enterprise AI Workspace</div>
  </div>
</div>
"""
    )

    st.caption("Appearance")
    selected_theme = st.segmented_control(
        "Theme mode",
        options=["Auto", "Light", "Dark"],
        default=st.session_state.theme_override,
        label_visibility="collapsed",
        width="stretch",
        help="Auto follows your device Dark/Light mode; Light & Dark use the same Beige, Black & Orange palette.",
    )
    if selected_theme and selected_theme != st.session_state.theme_override:
        st.session_state.theme_override = selected_theme
        st.rerun()

    active_mode = _resolve_theme_mode()
    st.html(
        f'<div style="font-size:0.72rem; opacity:0.78; margin:-0.25rem 0 0.7rem 0;">'
        f'Active: <strong>{active_mode.capitalize()}</strong> '
        f'({"device auto" if st.session_state.theme_override == "Auto" else "manual"})'
        f'</div>'
    )

    st.caption("Access token")
    if st.button("Auto-generate token", icon=":material/key:", type="primary", width="stretch"):
        try:
            st.session_state.jwt_token = _generate_local_token()
            st.toast("8-hour access token ready!", icon=":material/verified_user:")
            st.rerun()
        except Exception as exc:
            st.error(f"Could not generate token: {exc}")

    token_input = st.text_area(
        "JWT Token",
        value=st.session_state.jwt_token,
        height=76,
        placeholder="Paste JWT or click Auto-generate...",
        label_visibility="collapsed",
    )
    if token_input != st.session_state.jwt_token:
        st.session_state.jwt_token = token_input

    claims = _decode_token_preview(st.session_state.jwt_token)
    if claims:
        sub = html.escape(str(claims.get("sub", "unknown")))
        dom = html.escape(str(claims.get("domain", "default")))
        exp_ts = claims.get("exp")
        if isinstance(exp_ts, (int, float)):
            exp_dt = datetime.datetime.fromtimestamp(exp_ts, tz=datetime.UTC)
            rem = exp_dt - datetime.datetime.now(datetime.UTC)
            exp_str = f"{max(0, int(rem.total_seconds() // 60))} min left" if rem.total_seconds() > 0 else "Expired"
        else:
            exp_str = "No expiry"
        st.html(
            f"""
<div class="ek-sb-card">
  <div class="ek-sb-label">Signed in</div>
  <div><strong>{sub}</strong> · <code>{dom}</code></div>
  <div style="margin-top:4px; color:#FF9354; font-size:0.73rem;">● {html.escape(exp_str)}</div>
</div>
"""
        )
    else:
        st.html(
            """
<div class="ek-sb-card">
  <div class="ek-sb-label">Step 1 required</div>
  <div>Click <strong>Auto-generate token</strong> above to unlock uploads, chat &amp; reports.</div>
</div>
"""
        )

    st.caption("Live connection")
    st.code(API_BASE, language=None)
    st.session_state.auto_monitor = st.toggle(
        "Live 15s heartbeat",
        value=bool(st.session_state.auto_monitor),
        help="Checks API health every 15 seconds without reloading the whole page.",
    )
    if st.session_state.auto_monitor:
        _live_pulse_badge()

    if st.button("Refresh live data", icon=":material/refresh:", width="stretch"):
        _invalidate_api_caches()
        st.toast("Live data refreshed", icon=":material/sync:")
        st.rerun()

    with st.expander("Tips & shortcuts", icon=":material/tips_and_updates:"):
        st.markdown(
            "- `Enter` sends your question\n"
            "- `Shift + Enter` adds a new line\n"
            "- Switch **Auto / Light / Dark** anytime\n"
            "- Hover the ribbon below the title to pause\n"
            "- Accepted files: `.pdf .docx .md .txt .csv`"
        )

    st.space("small")
    st.caption("Parul University · Brainybeam")


# ── Inject Resolved Adaptive Palette & Motion System ──────────────────────────
_inject_theme_and_motion(active_mode)

# ── Fetch Cached Live State ───────────────────────────────────────────────────
api_ok, health_data, health_err = _fetch_health(API_BASE)
docs_cache, docs_err = _fetch_documents(API_BASE)

if api_ok:
    dot_cls = "ek-dot-online"
    pill_text = f"Live · DB {health_data.get('db', 'ok')}"
    api_status_label = "Online"
    api_delta = f"DB: {health_data.get('db', 'ok')}"
elif health_data:
    dot_cls = "ek-dot-warn"
    pill_text = f"Degraded · {health_data.get('status', '?')}"
    api_status_label = "Degraded"
    api_delta = f"DB: {health_data.get('db', '?')}"
else:
    dot_cls = "ek-dot-offline"
    pill_text = "API offline · preview ready"
    api_status_label = "Offline"
    api_delta = "Start API on :8000"

embedding_label = str(
    health_data.get("embedding_model", "sentence-transformers/all-MiniLM-L6-v2")
).split("/")[-1]
chat_model_label = str(health_data.get("chat_model", "gpt-4o-mini"))
indexed_count = len(docs_cache)
has_token = bool(claims)

# ── Hero Banner ───────────────────────────────────────────────────────────────
st.html(
    f"""
<div class="ek-hero">
  <div class="ek-orbit"></div>
  <div class="ek-hero-row">
    <div>
      <div class="ek-eyebrow">
        <span class="ek-dot ek-dot-warn"></span>
        Enterprise RAG · Cited Answers · Bounded Agents
      </div>
      <h1 class="ek-hero-title">Ask your <em>enterprise</em> knowledge, effortlessly.</h1>
      <p class="ek-hero-sub">
        Find exact answers with source page citations, compare policies side-by-side, and export executive Word reports — all role-filtered and verified before display.
      </p>
    </div>
    <div class="ek-status-pill">
      <span class="ek-dot {dot_cls}"></span>
      {html.escape(pill_text)}
    </div>
  </div>
</div>
"""
)

# ── At-a-Glance Readiness Strip (instant first-glance onboarding) ─────────────
r1_cls, r1_icon, r1_sub = ("ek-rbadge-ok", "✓", "Access token active") if has_token else ("ek-rbadge-todo", "1", "Click Auto-generate in sidebar")
r2_cls, r2_icon, r2_sub = ("ek-rbadge-ok", "✓", f"{indexed_count} file(s) searchable") if indexed_count > 0 else ("ek-rbadge-todo", "2", "Upload files or load samples")
r3_cls, r3_icon, r3_sub = ("ek-rbadge-ok", "✓", "API ready for live answers") if api_ok else ("ek-rbadge-todo", "3", "Start FastAPI server (:8000)")

st.html(
    f"""
<div class="ek-ready-strip">
  <div class="ek-ready-item">
    <div class="ek-rbadge {r1_cls}">{r1_icon}</div>
    <div><div class="ek-rtitle">Authentication</div><div class="ek-rsub">{html.escape(r1_sub)}</div></div>
  </div>
  <div class="ek-ready-item">
    <div class="ek-rbadge {r2_cls}">{r2_icon}</div>
    <div><div class="ek-rtitle">Knowledge Base</div><div class="ek-rsub">{html.escape(r2_sub)}</div></div>
  </div>
  <div class="ek-ready-item">
    <div class="ek-rbadge {r3_cls}">{r3_icon}</div>
    <div><div class="ek-rtitle">Live Engine</div><div class="ek-rsub">{html.escape(r3_sub)}</div></div>
  </div>
</div>
"""
)

# ── Scrolling Capability Marquee (hover to pause) ─────────────────────────────
marquee_items = [
    "KEYWORD + MEANING HYBRID SEARCH",
    "LOCAL 384-DIM EMBEDDINGS",
    "CROSS-ENCODER RERANKING",
    "ROLE-BASED SQL FILTERING",
    "TABLES KEPT INTACT",
    "LIVE STREAMED ANSWERS",
    "SUMMARIZE · COMPARE · REPORT",
    "POWER BI FEEDBACK EXPORT",
]
spans = "".join(
    f'<span class="ek-m-item"><span class="ek-m-dot"></span>{item}</span>'
    for item in marquee_items * 2
)
st.html(f'<div class="ek-marquee" title="Hover to pause"><div class="ek-marquee-track">{spans}</div></div>')

# ── KPI Strip ─────────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.metric("API health", api_status_label, delta=api_delta)
with k2:
    st.metric("Searchable docs", indexed_count, delta="pgvector HNSW" if not docs_err else "Offline")
with k3:
    st.metric("Embedding model", "384-dim", delta=embedding_label)
with k4:
    st.metric("Answer engine", chat_model_label, delta="Max 4 reasoning steps")

st.space("small")

# ── Main Tabs (exact 5 labels preserved for AppTest contract) ─────────────────
tab_upload, tab_documents, tab_ask, tab_agent, tab_settings = st.tabs(
    [
        "Upload Documents",
        "Document Library",
        "Ask Questions",
        "Summarize, Compare & Report",
        "Settings & Debug",
    ]
)

# ==============================================================================
# TAB 1: UPLOAD DOCUMENTS
# ==============================================================================
with tab_upload:
    col_u1, col_u2 = st.columns([3, 2], gap="medium")

    with col_u1:
        with st.container(border=True):
            st.subheader("Add files to your knowledge base")
            st.caption("Tables stay intact, headings & page numbers are kept, and duplicate files are skipped automatically.")
            st.html(
                """
<div class="ek-formats">
  <span class="ek-chip ek-chip-orange">.pdf</span>
  <span class="ek-chip ek-chip-orange">.docx</span>
  <span class="ek-chip ek-chip-hi">.md</span>
  <span class="ek-chip">.txt</span>
  <span class="ek-chip">.csv</span>
</div>
"""
            )

            uploaded_files = st.file_uploader(
                "Drag and drop files here",
                type=["pdf", "txt", "md", "docx", "csv"],
                accept_multiple_files=True,
                label_visibility="collapsed",
            )

            if uploaded_files:
                total_kb = sum(len(f.getvalue()) for f in uploaded_files) / 1024.0
                st.caption(f"Ready to upload **{len(uploaded_files)}** file(s) · **{total_kb:.1f} KB**")
                for f in uploaded_files:
                    size_kb = len(f.getvalue()) / 1024.0
                    st.markdown(f"- :material/description: **{f.name}** ({size_kb:.1f} KB)")

                if st.button("Upload & Index Files", key="upload_btn", type="primary", icon=":material/upload_file:", width="stretch"):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    results_box = st.container()

                    for i, uploaded_file in enumerate(uploaded_files):
                        files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                        try:
                            status_text.caption(f"Uploading **{uploaded_file.name}**…")
                            resp = requests.post(
                                f"{API_BASE}/documents/upload",
                                files=files,
                                headers=_auth_headers(),
                                timeout=60,
                            )
                            resp.raise_for_status()
                            result = resp.json()
                            st.session_state.last_jobs.insert(
                                0,
                                {
                                    "file": uploaded_file.name,
                                    "job_id": result.get("job_id", ""),
                                    "status": result.get("status", "queued"),
                                },
                            )
                            with results_box:
                                with st.expander(uploaded_file.name, expanded=True, icon=":material/task_alt:"):
                                    st.markdown(f"**Job ID:** `{result.get('job_id', '')}` · **Status:** `{result.get('status', '')}`")
                            progress_bar.progress((i + 1) / len(uploaded_files))
                            st.session_state.ingestion_complete = True
                        except Exception as exc:
                            st.error(f"Failed to upload {uploaded_file.name}: {exc}")

                    _invalidate_api_caches()
                    status_text.caption("Upload finished.")
                    st.toast("Files queued for indexing!", icon=":material/check_circle:")

    with col_u2:
        with st.container(border=True):
            st.subheader("Quick-start sample docs")
            st.caption("Load 6 ready-made HR, security, support, and incident-response files in one click.")
            if st.button("Ingest Sample Documents", icon=":material/dataset:", type="primary", width="stretch"):
                with st.spinner("Loading sample documents…"):
                    try:
                        resp = requests.post(
                            f"{API_BASE}/documents/ingest-samples",
                            headers=_auth_headers(),
                            timeout=120,
                        )
                        resp.raise_for_status()
                        result = resp.json()
                        _invalidate_api_caches()
                        st.session_state.ingestion_complete = True
                        st.success(f"Indexed {result.get('chunks_indexed', 0)} searchable chunks.")
                        st.toast("Sample library ready!", icon=":material/verified:")
                    except Exception as exc:
                        st.error(f"Ingestion failed: {exc}")

        if st.session_state.last_jobs:
            with st.container(border=True):
                st.markdown("**Recent uploads**")
                if st.button("Check progress", icon=":material/sync:", width="stretch"):
                    updated = []
                    for job in st.session_state.last_jobs[:5]:
                        try:
                            sr = requests.get(f"{API_BASE}/documents/status/{job['job_id']}", timeout=5)
                            if sr.ok:
                                job = {**job, "status": sr.json().get("status", job["status"])}
                        except Exception:
                            pass
                        updated.append(job)
                    st.session_state.last_jobs = updated
                for job in st.session_state.last_jobs[:5]:
                    st.caption(f"• **{job['file']}** — `{job['status']}` (`{job['job_id'][:10]}…`)")


# ==============================================================================
# TAB 2: DOCUMENT LIBRARY
# ==============================================================================
with tab_documents:
    hdr_l, hdr_r = st.columns([4, 1], vertical_alignment="center")
    with hdr_l:
        st.subheader("Document library")
    with hdr_r:
        if st.button("Refresh", icon=":material/refresh:", width="stretch"):
            _invalidate_api_caches()
            st.rerun()

    if docs_err:
        st.warning(f"Backend unreachable — start FastAPI on `{API_BASE}` to browse indexed files. ({docs_err[:80]})")
    elif docs_cache:
        total_chunks = sum(int(d.get("chunks_count") or 0) for d in docs_cache)
        departments = sorted({str(d.get("department", "general")) for d in docs_cache})
        levels = sorted({str(d.get("access_level", "internal")) for d in docs_cache})

        m1, m2, m3 = st.columns(3)
        m1.metric("Documents", len(docs_cache))
        m2.metric("Searchable chunks", total_chunks)
        m3.metric("Departments", len(departments))

        df_all = pd.DataFrame(docs_cache)
        if {"department", "chunks_count"}.issubset(df_all.columns):
            with st.container(border=True):
                st.caption("Chunks by department")
                dept_summary = (
                    df_all.groupby("department", as_index=False)["chunks_count"]
                    .sum()
                    .sort_values("chunks_count", ascending=False)
                )
                st.bar_chart(dept_summary, x="department", y="chunks_count", height=180)

        f_col1, f_col2, f_col3 = st.columns([2, 1, 1])
        search_q = f_col1.text_input("Filter by filename", placeholder="Search filename…", label_visibility="collapsed")
        dept_filter = f_col2.selectbox("Department", ["All"] + departments, label_visibility="collapsed")
        lvl_filter = f_col3.selectbox("Access level", ["All"] + levels, label_visibility="collapsed")

        filtered_docs = [
            d
            for d in docs_cache
            if (not search_q or search_q.lower() in str(d.get("source", "")).lower())
            and (dept_filter == "All" or str(d.get("department", "general")) == dept_filter)
            and (lvl_filter == "All" or str(d.get("access_level", "internal")) == lvl_filter)
        ]
        st.caption(f"Showing **{len(filtered_docs)}** of **{len(docs_cache)}** files")

        if filtered_docs:
            df = pd.DataFrame(filtered_docs)
            max_chunks = max(int(d.get("chunks_count") or 1) for d in filtered_docs)
            col_cfg = {}
            if "chunks_count" in df.columns:
                col_cfg["chunks_count"] = st.column_config.ProgressColumn(
                    "Chunks", format="%d", min_value=0, max_value=max(max_chunks, 1)
                )
            st.dataframe(df, width="stretch", hide_index=True, column_config=col_cfg)

            for doc in filtered_docs:
                label = (
                    f"{doc.get('source', 'unknown')} — "
                    f"{doc.get('department', 'general')} / {doc.get('access_level', 'internal')} "
                    f"({doc.get('chunks_count', 0)} chunks)"
                )
                with st.expander(label, expanded=False, icon=":material/article:"):
                    st.json(doc)
        else:
            st.info("No files match your filters.")
    else:
        st.html(
            """
<div class="ek-welcome">
  <h3>Your library is empty</h3>
  <p>Open <strong>Upload Documents</strong> to drop in PDF, Word, Markdown, text, or CSV files — or load the 6 starter samples in one click.</p>
</div>
"""
        )


# ==============================================================================
# TAB 3: ASK QUESTIONS
# ==============================================================================
with tab_ask:
    ctrl_l, ctrl_m, ctrl_r = st.columns([2, 2, 1], vertical_alignment="center")
    with ctrl_l:
        st.subheader("Ask a question")
    with ctrl_m:
        with st.popover("Search settings", icon=":material/tune:", width="stretch"):
            st.session_state.retrieval_top_k = st.slider(
                "Passages to check (top-K)", min_value=1, max_value=10, value=int(st.session_state.retrieval_top_k)
            )
            st.session_state.retrieval_mode = st.segmented_control(
                "Search style",
                options=["auto", "hybrid", "semantic"],
                default=st.session_state.retrieval_mode,
            ) or "auto"
    with ctrl_r:
        if st.button("New chat", icon=":material/add_comment:", width="stretch"):
            if st.session_state.chat_messages:
                _confirm_clear_chat()
            else:
                st.session_state.conversation_id = None
                st.session_state.last_pipeline_stage = "idle"
                st.rerun()

    pipeline_ph = st.empty()
    pipeline_completed = bool(st.session_state.chat_messages) and st.session_state.last_pipeline_stage == "done"
    pipeline_ph.html(
        _render_pipeline_strip(
            active_stage=st.session_state.last_pipeline_stage if not pipeline_completed else "ground",
            completed=pipeline_completed,
        )
    )

    if st.session_state.conversation_id:
        turns = len([m for m in st.session_state.chat_messages if m["role"] == "user"])
        st.caption(
            f"Active chat `{st.session_state.conversation_id}` · "
            f"{turns} turn(s) · style `{st.session_state.retrieval_mode}` · top-{st.session_state.retrieval_top_k}"
        )

    if not st.session_state.chat_messages:
        st.html(
            """
<div class="ek-welcome">
  <h3>Start with a quick question</h3>
  <p>Pick a card below or type your own question — watch every step light up live above as your cited answer streams in.</p>
</div>
"""
        )
        r1 = st.columns(2, gap="small")
        r2 = st.columns(2, gap="small")
        for slot, card in zip([r1[0], r1[1], r2[0], r2[1]], PROMPT_CARDS):
            with slot:
                with st.container(border=True):
                    st.caption(f":orange[**{card['tag']}**] · {card['hint']}")
                    st.markdown(f"**{card['title']}**")
                    if st.button(
                        card["prompt"],
                        key=card["key"],
                        icon=":material/arrow_forward:",
                        width="stretch",
                    ):
                        st.session_state.pending_question = card["prompt"]
                        st.rerun()

    last_user_question = ""
    for idx, msg in enumerate(st.session_state.chat_messages):
        if msg["role"] == "user":
            last_user_question = msg["content"]
            with st.chat_message("user", avatar=":material/person:"):
                st.markdown(msg["content"])
        else:
            linked_question = msg.get("question") or last_user_question
            with st.chat_message("assistant", avatar=":material/neurology:"):
                with st.container(horizontal=True):
                    _render_grounded_badge(bool(msg.get("grounded", False)))
                    if msg.get("cached"):
                        st.badge("Instant cache", color="gray", icon=":material/bolt:")
                    if msg.get("latency_s") is not None:
                        st.caption(f"{msg['latency_s']:.2f}s")
                    if msg.get("token_count"):
                        st.caption(f"· {msg['token_count']} words")

                st.markdown(msg["content"])
                _render_source_evidence(msg.get("sources") or [])

                with st.expander("Copy clean markdown", expanded=False, icon=":material/content_copy:"):
                    st.code(msg["content"], language="markdown")

                with st.container(border=True):
                    fb_col1, fb_col2, fb_col3 = st.columns([4, 1, 1], vertical_alignment="center")
                    comment_val = fb_col1.text_input(
                        "Feedback comment",
                        key=f"fb_comment_{idx}",
                        placeholder="Add an optional note about this answer…",
                        label_visibility="collapsed",
                    )
                    if fb_col2.button(":material/thumb_up:", key=f"fb_pos_{idx}", width="stretch", help="Helpful"):
                        if _submit_feedback(linked_question, msg["content"], msg.get("sources") or [], "positive", comment_val):
                            msg["feedback_rating"] = "positive"
                    if fb_col3.button(":material/thumb_down:", key=f"fb_neg_{idx}", width="stretch", help="Needs improvement"):
                        if _submit_feedback(linked_question, msg["content"], msg.get("sources") or [], "negative", comment_val):
                            msg["feedback_rating"] = "negative"
                    if msg.get("feedback_rating"):
                        st.caption(f"Saved rating: **{msg['feedback_rating']}**")

    user_input = st.chat_input("Ask anything about your documents…")
    if st.session_state.pending_question:
        user_input = st.session_state.pending_question
        st.session_state.pending_question = None

    if user_input:
        with st.chat_message("user", avatar=":material/person:"):
            st.markdown(user_input)
        st.session_state.chat_messages.append({"role": "user", "content": user_input})

        payload = {
            "question": user_input,
            "top_k": int(st.session_state.retrieval_top_k),
            "search_mode": st.session_state.retrieval_mode,
        }
        if st.session_state.conversation_id:
            payload["conversation_id"] = st.session_state.conversation_id

        with st.chat_message("assistant", avatar=":material/neurology:"):
            status_ph = st.empty()
            answer_ph = st.empty()
            pipeline_ph.html(_render_pipeline_strip("route", completed=False))
            status_ph.html(
                '<div class="ek-thinking"><span class="ek-dots"><i></i><i></i><i></i></span> Understanding question &amp; searching documents…</div>'
            )
            answer_tokens: list[str] = []
            sources: list[dict] = []
            cached = False
            grounded = False
            t0 = time.perf_counter()

            try:
                with requests.post(
                    f"{API_BASE}/ask/stream",
                    json=payload,
                    headers={**_auth_headers(), "Accept": "text/event-stream"},
                    stream=True,
                    timeout=120,
                ) as resp:
                    resp.raise_for_status()
                    for raw_line in resp.iter_lines():
                        if not raw_line:
                            continue
                        line = raw_line.decode("utf-8") if isinstance(raw_line, bytes) else raw_line
                        if not line.startswith("data:"):
                            continue
                        event = json.loads(line[5:].strip())
                        etype = event.get("type")

                        if etype == "step":
                            raw_step = str(event.get("text", ""))
                            pipeline_ph.html(_render_pipeline_strip(_infer_stage_from_step(raw_step), completed=False))
                            status_ph.html(
                                f'<div class="ek-thinking"><span class="ek-dots"><i></i><i></i><i></i></span> {html.escape(raw_step)}</div>'
                            )
                        elif etype == "token":
                            if len(answer_tokens) == 0:
                                pipeline_ph.html(_render_pipeline_strip("generate", completed=False))
                            answer_tokens.append(event.get("text", ""))
                            answer_ph.markdown(f"{''.join(answer_tokens)} :orange[▍]")
                        elif etype == "done":
                            pipeline_ph.html(_render_pipeline_strip("ground", completed=True))
                            status_ph.empty()
                            sources = event.get("sources", [])
                            cached = bool(event.get("cached", False))
                            grounded = bool(event.get("grounded", False))
                            if event.get("conversation_id"):
                                st.session_state.conversation_id = event["conversation_id"]
                        elif etype == "error":
                            status_ph.empty()
                            st.error(event.get("text", "Unknown error"))
            except Exception as exc:
                status_ph.empty()
                st.error(f"Error: {exc}")

            elapsed = time.perf_counter() - t0
            full_answer = "".join(answer_tokens) or "No answer generated"
            st.session_state.last_pipeline_stage = "done"
            st.session_state.chat_messages.append(
                {
                    "role": "assistant",
                    "question": user_input,
                    "content": full_answer,
                    "sources": sources,
                    "cached": cached,
                    "grounded": grounded,
                    "latency_s": elapsed,
                    "token_count": len(full_answer.split()),
                }
            )
            st.rerun()


# ==============================================================================
# TAB 4: SUMMARIZE, COMPARE & REPORT
# ==============================================================================
with tab_agent:
    st.subheader("Summarize, compare & draft reports")
    st.caption("Pick documents below to create an executive summary, conflict table, or downloadable Word report — max 4 safe reasoning steps.")

    available_sources = sorted({str(d.get("source", "")) for d in docs_cache if d.get("source")})
    step1_cls = "done" if available_sources else "active"
    step2_cls = "active" if not st.session_state.agent_result else "done"
    step3_cls = "done" if st.session_state.agent_result else ""
    st.html(
        f"""
<div class="ek-steps">
  <span class="ek-step-chip {step1_cls}">1 · Choose files</span>
  <span class="ek-step-chip {step2_cls}">2 · Pick an action</span>
  <span class="ek-step-chip {step3_cls}">3 · Review &amp; download</span>
</div>
"""
    )

    with st.container(border=True):
        sel_col, btn_col = st.columns([4, 1], vertical_alignment="bottom")
        selected_sources = sel_col.multiselect(
            "Select indexed documents",
            options=available_sources,
            placeholder="Pick one or more documents…",
            key="agent_selected_sources",
        )
        if btn_col.button("Reload list", icon=":material/refresh:", width="stretch"):
            _invalidate_api_caches()
            st.rerun()

        action_mode = st.segmented_control(
            "What would you like to generate?",
            options=["Summarize Selected", "Compare Selected", "Draft Report"],
            default="Summarize Selected",
            key="agent_action_mode",
        ) or "Summarize Selected"

        if action_mode == "Summarize Selected":
            focus = st.text_input(
                "Optional focus area",
                placeholder="e.g., PTO carryover rules and eligibility",
                key="agent_summarize_focus",
            )
            if st.button("Generate summary", icon=":material/summarize:", disabled=len(selected_sources) < 1, type="primary"):
                with st.status("Building grounded summary…", expanded=True) as status:
                    st.write("Reading authorized passages & extracting key points…")
                    try:
                        resp = requests.post(
                            f"{API_BASE}/documents/summarize",
                            json={"sources": selected_sources, "focus": focus or None},
                            headers=_auth_headers(),
                            timeout=120,
                        )
                        resp.raise_for_status()
                        st.session_state.agent_result = resp.json()
                        status.update(label="Summary ready!", state="complete", expanded=False)
                        st.toast("Summary complete!", icon=":material/check_circle:")
                    except Exception as exc:
                        status.update(label="Summarization failed", state="error")
                        st.error(f"Summarization failed: {exc}")

        elif action_mode == "Compare Selected":
            if len(selected_sources) < 2:
                st.caption(":orange[:material/info:] Select at least **2 documents** to compare side-by-side.")
            aspect = st.text_input(
                "Optional comparison focus",
                placeholder="e.g., Security controls and escalation SLAs",
                key="agent_compare_aspect",
            )
            if st.button("Compare documents", icon=":material/compare_arrows:", disabled=len(selected_sources) < 2, type="primary"):
                with st.status("Comparing documents…", expanded=True) as status:
                    st.write("Aligning sections & flagging differences or conflicts…")
                    try:
                        resp = requests.post(
                            f"{API_BASE}/documents/compare",
                            json={"sources": selected_sources, "aspect": aspect or None},
                            headers=_auth_headers(),
                            timeout=120,
                        )
                        resp.raise_for_status()
                        st.session_state.agent_result = resp.json()
                        status.update(label="Comparison complete!", state="complete", expanded=False)
                        st.toast("Comparison ready!", icon=":material/check_circle:")
                    except Exception as exc:
                        status.update(label="Comparison failed", state="error")
                        st.error(f"Comparison failed: {exc}")

        else:
            report_title = st.text_input(
                "Report title",
                value="Enterprise Knowledge Synthesis Report",
                key="agent_report_title",
            )
            instructions = st.text_area(
                "Optional instructions",
                placeholder="e.g., Highlight policy conflicts, key findings, and recommendations.",
                key="agent_report_instructions",
            )
            if st.button("Draft Word report", icon=":material/description:", disabled=len(selected_sources) < 1 or not report_title.strip(), type="primary"):
                with st.status("Drafting report & building .docx…", expanded=True) as status:
                    st.write("Synthesizing sections & attaching traceable citations…")
                    try:
                        resp = requests.post(
                            f"{API_BASE}/documents/draft-report",
                            json={
                                "sources": selected_sources,
                                "title": report_title.strip(),
                                "instructions": instructions or None,
                                "export_docx": True,
                            },
                            headers=_auth_headers(),
                            timeout=120,
                        )
                        resp.raise_for_status()
                        st.session_state.agent_result = resp.json()
                        status.update(label="Report drafted!", state="complete", expanded=False)
                        st.toast("Word report ready!", icon=":material/check_circle:")
                    except Exception as exc:
                        status.update(label="Report drafting failed", state="error")
                        st.error(f"Report drafting failed: {exc}")

    agent_res = st.session_state.agent_result
    if agent_res:
        with st.container(border=True):
            _render_grounded_badge(bool(agent_res.get("grounded", False)))
            st.markdown(agent_res.get("answer", ""))

            workflow_steps = agent_res.get("workflow_steps") or []
            if workflow_steps:
                with st.expander(f"How this was generated ({len(workflow_steps)} steps)", expanded=False, icon=":material/account_tree:"):
                    for step_idx, step_txt in enumerate(workflow_steps, start=1):
                        st.markdown(f"`{step_idx}.` {step_txt}")

            citations = agent_res.get("citations") or agent_res.get("sources") or []
            _render_source_evidence(citations, title="Source citations")

            md_content = agent_res.get("answer", "")
            raw_title = (
                (agent_res.get("structured_output") or {}).get("title")
                or agent_res.get("task_type")
                or "knowledge_report"
            )
            slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(raw_title)).strip("_").lower() or "report"

            if agent_res.get("docx_base64"):
                docx_bytes = base64.b64decode(agent_res["docx_base64"])
                docx_name = agent_res.get("docx_filename") or f"{slug}.docx"
            else:
                docx_bytes = build_report_docx(title=str(raw_title), markdown_text=md_content, citations=citations)
                docx_name = f"{slug}.docx"

            dl_col1, dl_col2 = st.columns(2)
            with dl_col1:
                st.download_button(
                    "Download Markdown (.md)",
                    data=md_content,
                    file_name=f"{slug}.md",
                    mime="text/markdown",
                    icon=":material/download:",
                    width="stretch",
                )
            with dl_col2:
                st.download_button(
                    "Download Word Report (.docx)",
                    data=docx_bytes,
                    file_name=docx_name,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    icon=":material/description:",
                    type="primary",
                    width="stretch",
                )


# ==============================================================================
# TAB 5: SETTINGS & DEBUG
# ==============================================================================
with tab_settings:
    st.subheader("Settings & diagnostics")

    cfg_col, cache_col = st.columns(2, gap="medium")
    with cfg_col:
        with st.container(border=True):
            st.markdown("**Service endpoints**")
            st.code(f"API Base: {API_BASE}\nLangfuse: {LF_BASE}\nProject:  {PROJECT_ID}", language=None)
            st.caption(f"Health: `{api_status_label}`" + (f" · {health_err}" if health_err else ""))

    with cache_col:
        with st.container(border=True):
            st.markdown("**Answer cache**")
            btn_c1, btn_c2, btn_c3 = st.columns(3)
            if btn_c1.button("Stats", icon=":material/query_stats:", width="stretch"):
                try:
                    resp = requests.get(f"{API_BASE}/cache/stats", headers=_auth_headers(), timeout=10)
                    resp.raise_for_status()
                    st.json(resp.json())
                except Exception as exc:
                    st.error(str(exc))
            if btn_c2.button("Clear expired", icon=":material/auto_delete:", width="stretch"):
                try:
                    resp = requests.delete(f"{API_BASE}/cache?expired_only=true", headers=_auth_headers(), timeout=10)
                    resp.raise_for_status()
                    st.toast("Expired cache entries cleared", icon=":material/check_circle:")
                    st.caption(str(resp.json()))
                except Exception as exc:
                    st.error(str(exc))
            if btn_c3.button("Flush all", icon=":material/delete_forever:", width="stretch"):
                _confirm_flush_all_cache()

    st.space("small")
    with st.container(border=True):
        st.subheader("Feedback & Power BI export")
        fb_l, fb_r = st.columns([2, 1], gap="medium")
        with fb_l:
            if st.button("Load feedback summary", icon=":material/analytics:", type="primary"):
                try:
                    fb_resp = requests.get(f"{API_BASE}/feedback/summary", headers=_auth_headers(), timeout=10)
                    fb_resp.raise_for_status()
                    st.session_state.feedback_summary = fb_resp.json()
                except Exception as exc:
                    st.error(f"Could not fetch feedback summary: {exc}")

            summary = st.session_state.feedback_summary
            if summary:
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Total", summary.get("total", 0))
                m2.metric("Positive", summary.get("positive", 0))
                m3.metric("Negative", summary.get("negative", 0))
                pos_rate = summary.get("positive_rate")
                m4.metric("Positive rate", f"{pos_rate * 100:.1f}%" if isinstance(pos_rate, (int, float)) else "N/A")
                if summary.get("failure_breakdown"):
                    fb_df = pd.DataFrame(
                        [{"failure_mode": k, "count": v} for k, v in summary["failure_breakdown"].items()]
                    )
                    st.bar_chart(fb_df, x="failure_mode", y="count", height=180)
                if summary.get("top_flagged_questions"):
                    st.caption("Top flagged questions")
                    st.dataframe(summary["top_flagged_questions"], width="stretch", hide_index=True)

        with fb_r:
            if st.button("Prepare CSV export", icon=":material/table_view:", width="stretch"):
                try:
                    logs_resp = requests.get(f"{API_BASE}/feedback", headers=_auth_headers(), timeout=15)
                    logs_resp.raise_for_status()
                    st.session_state.feedback_csv_data = _feedback_rows_to_csv(logs_resp.json())
                    st.toast("CSV ready for Power BI!", icon=":material/download_done:")
                except Exception as exc:
                    st.error(f"Could not export feedback logs: {exc}")

            if st.session_state.feedback_csv_data:
                st.download_button(
                    "Download user_feedback.csv",
                    data=st.session_state.feedback_csv_data,
                    file_name="user_feedback.csv",
                    mime="text/csv",
                    icon=":material/download:",
                    type="primary",
                    width="stretch",
                )

    st.space("small")
    with st.container(border=True):
        tog_col, clr_col = st.columns([2, 1], vertical_alignment="center")
        show_debug = tog_col.toggle("Inspect stored vector chunks")
        if clr_col.button("Clear chat history", icon=":material/delete_sweep:", width="stretch"):
            _confirm_clear_chat()

        if show_debug:
            try:
                resp = requests.get(f"{API_BASE}/debug/chunks?limit=50", headers=_auth_headers(), timeout=30)
                resp.raise_for_status()
                chunks = resp.json()
                st.caption(f"Showing first 10 of **{len(chunks)}** fetched chunks")
                for chunk in chunks[:10]:
                    with st.expander(f"Chunk {str(chunk.get('id', ''))[:20]}…"):
                        st.write(str(chunk.get("text", ""))[:320])
            except Exception as exc:
                st.error(str(exc))
