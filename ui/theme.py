# -*- coding: utf-8 -*-
"""
Design token + CSS global untuk EWS Kelulusan Fasilkom UNEJ.

Arah visual: "Lembar pemantauan" — kertas arsip, tinta gelap, satu aksen hijau
klinis, angka monospace, garis rambut, dan pita rentang acuan. Semua override
elemen Streamlit dikumpulkan di berkas ini supaya selector DOM tidak tersebar
di halaman. Token Python (SERIES, RISK_COLORS, ...) dipakai grafik Altair.
"""

from __future__ import annotations

import streamlit as st

# ---------------------------------------------------------------------------
# Token Python (cermin tema terang — jaga tetap sinkron dengan CSS di bawah)
# ---------------------------------------------------------------------------
INK = "#1B1D1A"
MUTED = "#57574F"
DIM = "#7C7A6E"
LINE = "#D8D4C8"
SURFACE = "#FFFDF7"
BG = "#F7F5EF"
ACCENT = "#0F6B5C"

# Seri grafik dipilih agar tetap terbaca di kertas terang maupun gelap.
SERIES = ["#1B8A7A", "#C25B75", "#6C70C4", "#B57A22"]
RISK_COLORS = {"Safe": "#2F8F66", "Warning": "#C28A1E", "High Risk": "#C94D5C"}
RISK_ORDER = ["Safe", "Warning", "High Risk"]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700&family=Spline+Sans+Mono:wght@400;500;600&display=swap');

:root{
    --bg:#F7F5EF;
    --surface:#FFFDF7;
    --surface-2:#EFECE2;
    --line:#D8D4C8;
    --line-strong:#B9B4A5;
    --line-soft:rgba(27,29,26,.08);
    --text:#1B1D1A;
    --muted:#57574F;
    --dim:#7C7A6E;
    --accent:#0F6B5C;
    --accent-ink:#FFFFFF;
    --accent-soft:rgba(15,107,92,.09);
    --safe:#2F6B4F;
    --safe-soft:rgba(47,107,79,.10);
    --warn:#9A6414;
    --warn-soft:rgba(154,100,20,.11);
    --high:#A8323F;
    --high-soft:rgba(168,50,63,.10);
    --radius:10px;
    --radius-sm:8px;
    --sans:'Archivo', 'Segoe UI', system-ui, sans-serif;
    --mono:'Spline Sans Mono', 'Cascadia Mono', Consolas, monospace;
}

html, body, .stApp, [data-testid="stAppViewContainer"]{
    background-color:var(--bg);
    color:var(--text);
    font-family:var(--sans);
    -webkit-font-smoothing:antialiased;
}
.stApp p, .stApp li, .stApp label, .stApp button,
.stApp input, .stApp textarea, .stApp select, .stApp summary,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stWidgetLabel"],
.stApp [data-baseweb="tab"],
.stApp [data-baseweb="select"] div,
.stApp [data-baseweb="input"] div,
.stApp [data-testid="stExpander"] summary{
    font-family:var(--sans);
}
::selection{ background:rgba(15,107,92,.18); color:var(--text); }
a{ color:var(--accent); }
hr{ border-color:var(--line); margin:1rem 0; }
h1,h2,h3{ font-family:var(--sans); letter-spacing:-.02em; color:var(--text); }

/* ---------- layout ---------- */
.block-container{
    max-width:1440px !important;
    padding-top:2.1rem !important;
    padding-left:2.5rem !important;
    padding-right:2.5rem !important;
}
header[data-testid="stHeader"]{
    background:transparent;
    height:2.2rem;
}
[data-testid="stToolbarActions"], [data-testid="stMainMenu"], [data-testid="stStatusWidget"],
[data-testid="stAppDeployButton"]{
    display:none !important;
}
[data-testid="stExpandSidebarButton"]{
    display:inline-flex !important;
    border:1px solid var(--line) !important;
    background:var(--surface) !important;
    border-radius:var(--radius-sm) !important;
}
[data-testid="stExpandSidebarButton"] svg{ color:var(--text) !important; fill:var(--text) !important; }
section[data-testid="stSidebar"][aria-expanded="false"]{ display:none !important; }
section[data-testid="stSidebar"][aria-expanded="false"] ~ div .block-container{
    max-width:100% !important;
    padding-left:2.5rem !important;
    padding-right:2.5rem !important;
}

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"]{
    background:var(--surface);
    border-right:1px solid var(--line);
    min-width:252px;
}
section[data-testid="stSidebar"] > div{ padding-top:1.15rem; }
section[data-testid="stSidebar"] *{ color:var(--text); }
section[data-testid="stSidebar"] code{
    background:var(--surface-2) !important;
    color:var(--accent) !important;
    font-family:var(--mono) !important;
}
section[data-testid="stSidebar"] [role="radiogroup"]{ gap:4px; }
section[data-testid="stSidebar"] [role="radiogroup"] > label{
    display:flex; align-items:center; min-height:36px; padding:7px 10px;
    border:1px solid transparent; border-radius:var(--radius-sm);
    background:transparent;
    transition:background .14s ease, border-color .14s ease;
}
section[data-testid="stSidebar"] [role="radiogroup"] > label:hover{
    background:var(--surface-2); border-color:var(--line);
}
section[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked){
    background:var(--accent-soft); border-color:rgba(15,107,92,.32);
}
section[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) p{
    color:var(--accent) !important; font-weight:600;
}
section[data-testid="stSidebar"] [role="radiogroup"] > label p{
    font-size:12.5px !important; color:var(--muted) !important; line-height:1.3;
}
section[data-testid="stSidebar"] [role="radiogroup"] > label > div:first-child{
    border-color:var(--line-strong) !important; background:transparent !important;
}
section[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) > div:first-child{
    border-color:var(--accent) !important; background:var(--accent) !important;
}

.ews-brand{ display:flex; align-items:center; gap:.7rem; padding:.1rem 0 .15rem; }
.ews-brand-mark{
    width:36px; height:36px; flex:0 0 36px; border-radius:8px;
    background:var(--text); color:var(--bg) !important;
    font-family:var(--mono); font-size:9px; font-weight:600;
    letter-spacing:.04em; display:flex; align-items:center; justify-content:center;
}
.ews-brand-title{ font-weight:600; color:var(--text) !important; font-size:.93rem; line-height:1.15; }
.ews-brand-sub{ font-size:11px; color:var(--dim) !important; margin-top:2px; font-family:var(--mono); }

/* ---------- topbar ---------- */
.ews-topbar{
    display:flex; align-items:flex-end; justify-content:space-between; gap:20px;
    padding:0 0 14px; border-bottom:1.5px solid var(--text); margin-bottom:20px;
}
.ews-topbar-left{ display:flex; align-items:center; gap:12px; flex:0 0 auto; min-width:0; }
.ews-topbar-mark{
    width:34px; height:34px; flex:0 0 34px; border-radius:8px;
    background:var(--text); color:var(--bg);
    font-family:var(--mono); font-size:8.5px; font-weight:600;
    letter-spacing:.04em; display:flex; align-items:center; justify-content:center;
}
.ews-topbar-title{ display:block; font-size:19px; font-weight:600; color:var(--text); line-height:1.2; letter-spacing:-.015em; }
.ews-topbar-kicker{ display:block; margin-top:3px; font-size:11px; font-weight:400; color:var(--muted); font-family:var(--mono); }
.ews-topbar-right{ display:flex; align-items:center; gap:7px; flex-wrap:wrap; justify-content:flex-end; padding-bottom:2px; }
.ews-chip{
    display:inline-flex; align-items:center; gap:6px; height:26px; padding:0 9px;
    border:1px solid var(--line); border-radius:6px; background:var(--surface);
    font-family:var(--mono); font-size:10px; color:var(--dim); white-space:nowrap;
}
.ews-chip b{ color:var(--text); font-weight:500; }
.ews-live{ display:inline-flex; align-items:center; gap:6px; font-size:10px; color:var(--muted); font-family:var(--mono); }
.ews-live i{ width:6px; height:6px; border-radius:50%; background:var(--safe); display:block; }

/* ---------- section & panel ---------- */
.ews-section{
    display:flex; align-items:baseline; justify-content:space-between; gap:12px;
    font-size:13px; font-weight:600; color:var(--text);
    padding-bottom:8px; margin:22px 0 12px; border-bottom:1px solid var(--line);
}
.ews-section small{ font-family:var(--mono); font-size:10.5px; color:var(--dim); font-weight:400; }
.ews-panel-head{
    display:flex; align-items:baseline; justify-content:space-between; gap:10px;
    padding-bottom:10px; margin-bottom:8px; border-bottom:1px solid var(--line-soft);
}
.ews-panel-title{ font-size:12.5px; font-weight:600; color:var(--text); }
.ews-panel-meta{ font-family:var(--mono); font-size:10.5px; color:var(--dim); white-space:nowrap; }
.ews-panel-sub{ font-size:12px; color:var(--muted); margin:2px 0 8px; line-height:1.55; }

/* ---------- cards ---------- */
div[class*="st-key-ews-card-"]{
    background:var(--surface) !important;
    border:1px solid var(--line) !important;
    border-radius:var(--radius) !important;
    padding:14px 16px 13px !important;
    box-shadow:none !important;
}
div[class*="st-key-ews-card-"] > div{ gap:.25rem; }
.ews-kpi{
    position:relative; display:flex; flex-direction:column;
    background:var(--surface); border:1px solid var(--line);
    border-radius:var(--radius); padding:13px 15px 12px; min-height:104px; overflow:hidden;
}
.ews-kpi-label{
    font-size:11px; font-weight:500; color:var(--muted);
    display:flex; align-items:center; justify-content:space-between; gap:8px;
    white-space:nowrap; min-width:0;
}
.ews-kpi-label > span:first-child{ overflow:hidden; text-overflow:ellipsis; }
.ews-kpi-value{
    font-family:var(--mono); font-variant-numeric:tabular-nums;
    font-size:27px; line-height:1.05; font-weight:500; letter-spacing:-.02em;
    color:var(--text); margin-top:9px; white-space:nowrap;
}
.ews-kpi-value .unit{ font-size:12px; color:var(--muted); margin-left:2px; letter-spacing:0; }
.ews-kpi-foot{
    display:flex; align-items:baseline; gap:7px; margin-top:6px;
    font-size:11px; color:var(--dim); white-space:nowrap; min-width:0;
}
.ews-kpi-foot > span:last-child{ overflow:hidden; text-overflow:ellipsis; }
.ews-kpi-delta{ font-family:var(--mono); font-size:10.5px; font-weight:500; }
.ews-kpi-delta.good{ color:var(--safe); }
.ews-kpi-delta.bad{ color:var(--high); }
.ews-kpi-delta.neutral{ color:var(--muted); }

/* ---------- measurement strip (signature) ---------- */
.ews-measure-grid{
    display:grid; grid-template-columns:repeat(5, minmax(0, 1fr));
    border:1px solid var(--line); border-radius:var(--radius);
    background:var(--surface); overflow:hidden;
}
.ews-measure{
    position:relative; padding:13px 15px 12px; min-width:0;
    border-right:1px solid var(--line);
}
.ews-measure:last-child{ border-right:none; }
.ews-measure-top{ display:flex; align-items:baseline; justify-content:space-between; gap:8px; }
.ews-measure-label{ font-size:11px; font-weight:500; color:var(--muted); overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.ews-measure-tag{ font-family:var(--mono); font-size:9.5px; color:var(--dim); white-space:nowrap; }
.ews-measure-value{
    margin-top:7px; font-family:var(--mono); font-variant-numeric:tabular-nums;
    font-size:26px; line-height:1.05; font-weight:500; letter-spacing:-.02em; color:var(--text);
    white-space:nowrap;
}
.ews-measure-value .unit{ font-size:11.5px; color:var(--muted); margin-left:3px; letter-spacing:0; }
.ews-measure-track{
    position:relative; height:4px; margin-top:11px; border-radius:2px;
    background:var(--surface-2); overflow:visible;
}
.ews-measure-track > span{ position:absolute; inset:0 auto 0 0; background:var(--accent); border-radius:2px; opacity:.55; }
.ews-measure-track > i{
    position:absolute; top:-3px; width:2px; height:10px; background:var(--accent);
    transform:translateX(-1px);
}
.ews-measure-foot{
    display:flex; justify-content:space-between; gap:8px; margin-top:6px;
    font-family:var(--mono); font-size:9.5px; color:var(--dim); white-space:nowrap;
}
.ews-measure-foot b{ color:var(--accent); font-weight:500; }
@media (max-width:1150px){
    .ews-measure-grid{ grid-template-columns:repeat(3, minmax(0, 1fr)); }
    .ews-measure:nth-child(3){ border-right:none; }
    .ews-measure:nth-child(-n+3){ border-bottom:1px solid var(--line); }
}
@media (max-width:640px){
    .ews-measure-grid{ grid-template-columns:repeat(2, minmax(0, 1fr)); }
    .ews-measure{ border-right:1px solid var(--line); border-bottom:1px solid var(--line); }
    .ews-measure:nth-child(2n){ border-right:none; }
    .ews-measure:last-child{ border-bottom:none; }
}

/* ---------- badge / pills / legend / callout / note ---------- */
.ews-badge{
    display:inline-flex; align-items:center; gap:7px;
    padding:5px 10px; border-radius:6px; font-weight:600; font-size:12px;
    border:1px solid transparent;
}
.ews-badge i{ display:block; width:7px; height:7px; border-radius:50%; background:currentColor; }
.ews-badge-safe    { background:var(--safe-soft); border-color:rgba(47,107,79,.32); color:var(--safe); }
.ews-badge-warning { background:var(--warn-soft); border-color:rgba(154,100,20,.32); color:var(--warn); }
.ews-badge-risk    { background:var(--high-soft); border-color:rgba(168,50,63,.32); color:var(--high); }
.ews-pill{
    display:inline-flex; align-items:center; gap:6px; height:22px; padding:0 8px;
    border-radius:5px; font-family:var(--mono); font-size:10.5px; font-weight:500;
    border:1px solid var(--line); background:var(--surface); color:var(--muted);
}
.ews-pill.high{ color:var(--high); border-color:rgba(168,50,63,.30); background:var(--high-soft); }
.ews-pill.warn{ color:var(--warn); border-color:rgba(154,100,20,.30); background:var(--warn-soft); }
.ews-pill.safe{ color:var(--safe); border-color:rgba(47,107,79,.30); background:var(--safe-soft); }
.ews-legend{ display:flex; flex-wrap:wrap; align-items:center; gap:6px 14px; margin:2px 0 10px; font-size:10.5px; color:var(--muted); }
.ews-legend span{ display:inline-flex; align-items:center; gap:6px; }
.ews-legend i{ display:block; width:9px; height:9px; border-radius:2px; }
.ews-callout{
    display:inline-flex; align-items:center; gap:7px;
    border:1px solid var(--line); background:var(--surface-2);
    border-radius:6px; padding:5px 9px; font-size:10.5px; color:var(--muted);
    font-family:var(--mono);
}
.ews-callout b{ color:var(--text); font-weight:500; }
.ews-note{
    background:var(--surface-2); border:1px solid var(--line);
    padding:11px 13px; border-radius:var(--radius-sm); font-size:12.5px; color:var(--muted); line-height:1.65;
}
.ews-note b{ color:var(--text); }
.ews-empty{
    text-align:center; padding:1.8rem 1.25rem; border:1px dashed var(--line-strong);
    border-radius:var(--radius); background:transparent;
}
.ews-empty-icon{ display:none; }
.ews-empty-title{ font-weight:600; color:var(--text); font-size:13px; }
.ews-empty-msg{ color:var(--dim); font-size:12px; margin-top:.3rem; max-width:48ch; margin-inline:auto; line-height:1.6; }
.ews-step{ display:flex; align-items:center; gap:9px; margin:4px 0 8px; }
.ews-step-num{
    display:inline-flex; align-items:center; justify-content:center;
    width:22px; height:22px; border-radius:50%;
    background:var(--text); color:var(--bg);
    font-family:var(--mono); font-size:10px; font-weight:600;
}
.ews-step-title{ font-size:12.5px; font-weight:600; color:var(--text); }

/* ---------- metrics (Streamlit) ---------- */
div[data-testid="stMetric"]{
    background:var(--surface); border:1px solid var(--line); border-radius:var(--radius);
    padding:10px 12px;
}
div[data-testid="stMetricLabel"] p{
    font-size:11px !important; font-weight:500 !important; color:var(--muted) !important;
}
div[data-testid="stMetricValue"]{
    font-family:var(--mono) !important; font-variant-numeric:tabular-nums;
    font-size:21px !important; font-weight:500 !important; color:var(--text) !important; letter-spacing:-.02em;
}
div[data-testid="stMetricDelta"]{ font-family:var(--mono); font-size:10.5px !important; }

/* ---------- tabs: index-sheet underline ---------- */
[data-baseweb="tab-list"]{
    gap:2px; border-bottom:1px solid var(--line); padding-bottom:0; margin-bottom:10px;
    background:transparent;
}
[data-baseweb="tab"]{
    border-radius:0 !important; padding:9px 13px !important;
    background:transparent !important; color:var(--muted) !important;
    font-size:12.5px !important; font-weight:500 !important;
    border-bottom:2px solid transparent !important;
    transition:color .14s ease, border-color .14s ease;
}
[data-baseweb="tab"]:hover{ color:var(--text) !important; }
[aria-selected="true"][data-baseweb="tab"]{
    background:transparent !important; color:var(--text) !important;
    border-bottom-color:var(--accent) !important; font-weight:600 !important;
}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"]{ display:none !important; }

/* ---------- inputs & controls ---------- */
[data-testid="stWidgetLabel"] p{
    font-size:12px !important; font-weight:500 !important; color:var(--muted) !important;
}
[data-baseweb="select"] > div,
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"]{
    background:var(--surface) !important;
    border-color:var(--line-strong) !important;
    border-radius:var(--radius-sm) !important;
    color:var(--text) !important;
}
[data-baseweb="select"] span, [data-baseweb="select"] input,
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea{
    color:var(--text) !important;
}
[data-baseweb="select"] svg{ color:var(--muted) !important; fill:var(--muted) !important; }
[data-baseweb="select"] > div:focus-within,
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within{
    border-color:var(--accent) !important;
    box-shadow:0 0 0 2px rgba(15,107,92,.16) !important;
}
[data-baseweb="tag"]{
    background:var(--surface-2) !important; border:1px solid var(--line) !important;
    border-radius:5px !important;
}
[data-baseweb="tag"] span{ color:var(--text) !important; font-size:10.5px !important; }
[data-baseweb="tag"] svg{ fill:var(--muted) !important; }
[data-testid="stNumberInput"] button{
    background:var(--surface-2) !important; color:var(--text) !important; border-color:var(--line) !important;
}
[data-testid="stNumberInput"] button svg{ color:var(--text) !important; fill:var(--text) !important; }
[data-testid="stSlider"] [role="slider"]{
    border-color:var(--accent) !important; background:var(--surface) !important;
}
[data-testid="stSlider"] [data-baseweb="slider"] div[role="progressbar"]{ background:var(--accent) !important; }
[data-testid="stSlider"] [data-testid="stThumbValue"]{ color:var(--accent) !important; font-family:var(--mono); font-size:11px !important; }
[data-testid="stToggle"] label span{ background:var(--surface-2) !important; }
[data-testid="stTooltipIcon"] button{ color:var(--dim) !important; background:transparent !important; }
[data-testid="stTooltipIcon"] button svg{ color:var(--dim) !important; }
[data-testid="stCheckbox"] label span{ border-color:var(--line-strong) !important; }
[data-testid="stCheckbox"] label span[aria-checked="true"]{ background:var(--accent) !important; border-color:var(--accent) !important; }

/* radio utama: baris lembar ukur */
[data-testid="stRadio"] [role="radiogroup"]{ gap:6px; }
[data-testid="stRadio"] [role="radiogroup"] > label{
    padding:8px 11px; border:1px solid var(--line); border-radius:var(--radius-sm);
    background:var(--surface);
}
[data-testid="stRadio"] [role="radiogroup"] > label:hover{ border-color:var(--line-strong); }
[data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked){
    border-color:var(--accent); background:var(--accent-soft);
}
[data-testid="stRadio"] [role="radiogroup"] > label p{ color:var(--muted) !important; font-size:12.5px !important; }
[data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) p{ color:var(--text) !important; }

/* ---------- buttons ---------- */
.stButton > button, .stDownloadButton > button, [data-testid="stBaseButton-secondary"]{
    border-radius:var(--radius-sm) !important; font-weight:500 !important; font-size:12.5px !important;
    border:1px solid var(--line-strong) !important; background:var(--surface) !important; color:var(--text) !important;
    transition:border-color .14s ease, color .14s ease, background .14s ease !important;
}
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stBaseButton-secondary"]:hover{
    border-color:var(--accent) !important; color:var(--accent) !important; background:var(--surface) !important;
}
.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"]{
    background:var(--accent) !important; border:1px solid var(--accent) !important;
    color:var(--accent-ink) !important; font-weight:600 !important; border-radius:var(--radius-sm) !important;
}
.stButton > button[kind="primary"] p,
.stButton > button[kind="primary"] div,
.stButton > button[kind="primary"] span{ color:var(--accent-ink) !important; }
.stButton > button[kind="primary"]:not(:disabled):hover{ filter:brightness(1.08); }
.stButton > button:focus-visible, .stDownloadButton > button:focus-visible{
    outline:2px solid var(--accent) !important; outline-offset:2px;
}
.stButton > button:disabled, [data-testid="stBaseButton-primary"]:disabled{
    opacity:.5 !important;
}

/* ---------- alerts ---------- */
[data-testid="stAlert"]{
    border-radius:var(--radius-sm); border:1px solid var(--line);
    background:var(--surface-2);
    font-size:12.5px;
}
[data-testid="stAlert"] p{ font-size:12.5px; line-height:1.55; }

/* ---------- expander, table, progress ---------- */
[data-testid="stExpander"]{
    border:1px solid var(--line) !important; border-radius:var(--radius) !important;
    background:var(--surface) !important;
}
[data-testid="stExpander"] summary{ font-weight:500; font-size:12.5px; }
[data-testid="stExpander"] summary:hover{ color:var(--accent); }
[data-testid="stDataFrame"]{
    border:1px solid var(--line); border-radius:var(--radius); overflow:hidden;
}
[data-testid="stDataFrame"] *{ font-family:var(--sans); }
div[data-testid="stProgress"] div[role="progressbar"] > div{ background:var(--accent); }
[data-testid="stCaptionContainer"] p{ color:var(--muted) !important; font-size:11.5px; line-height:1.55; }
[data-testid="stCustomComponentV1"] iframe{
    border-radius:var(--radius); border:1px solid var(--line); background:var(--surface);
}

/* ---------- portal quiz ---------- */
div[class*="st-key-ews-card-vark-form"]{ padding:18px 18px 14px !important; }
div[class*="st-key-vark_choice_"]{ width:100% !important; align-self:stretch !important; }
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"],
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"]{ width:100% !important; }
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"]{ gap:6px; }
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"] > label{ width:100% !important; box-sizing:border-box; }
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"] > label{
    padding:11px 13px !important; align-items:flex-start !important;
    border:1px solid var(--line); border-radius:var(--radius-sm); background:var(--surface);
    transition:background .14s ease, border-color .14s ease;
}
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"] > label:hover{
    background:var(--surface-2); border-color:var(--line-strong);
}
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked){
    background:var(--accent-soft); border-color:var(--accent);
}
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"] > label p{
    font-size:12.5px !important; line-height:1.45 !important; color:var(--muted) !important;
}
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) p{
    color:var(--text) !important;
}
.ews-quiz-kicker{ color:var(--accent); font-family:var(--mono); font-size:10.5px; font-weight:600; margin-bottom:8px; }
.ews-quiz-kicker span{ color:var(--dim); margin:0 5px; }
.ews-quiz-question{ color:var(--text); font-size:19px; font-weight:600; line-height:1.35; max-width:720px; letter-spacing:-.01em; }
.ews-quiz-progress-label{ color:var(--muted); font-family:var(--mono); font-size:10.5px; text-align:right; padding-top:7px; }
.ews-quiz-awaiting{
    border:1px solid var(--line); background:var(--surface-2);
    color:var(--muted); font-size:12px; line-height:1.55; margin:14px 0 4px; padding:10px 12px;
    border-radius:var(--radius-sm);
}
.ews-quiz-awaiting b{ color:var(--text); }

/* ---------- evaluation / confusion matrix ---------- */
.ews-eval-eyebrow{ color:var(--muted); font-family:var(--mono); font-size:10.5px; font-weight:500; margin-bottom:6px; }
.ews-eval-model{ color:var(--text); font-size:18px; font-weight:600; line-height:1.25; }
.ews-eval-context{ color:var(--muted); font-size:11.5px; margin-top:5px; }
.ews-cm-grid{
    display:grid; grid-template-columns:1.05fr 1fr 1fr; gap:1px; margin-top:10px;
    overflow:hidden; border:1px solid var(--line); border-radius:var(--radius); background:var(--line);
}
.ews-cm-grid > div{ min-height:62px; background:var(--surface); padding:8px 7px; }
.ews-cm-corner{ background:var(--surface-2) !important; }
.ews-cm-cell{ text-align:center; }
.ews-cm-cell b{ display:block; font-family:var(--mono); font-size:18px; font-weight:500; color:var(--text); }
.ews-cm-cell small{ color:var(--muted); font-size:8.5px; }
.ews-cm-correct{ background:var(--safe-soft) !important; }
.ews-cm-alert{ background:var(--warn-soft) !important; }
.ews-cm-miss{ background:var(--high-soft) !important; }
.ews-cm-axis{ display:flex; align-items:center; justify-content:center; font-family:var(--mono); font-size:9.5px; color:var(--dim); text-align:center; }
.ews-cm-row-axis{ font-size:9px; }
.ews-cm-legend{ display:flex; flex-wrap:wrap; gap:10px; margin-top:9px; font-size:10.5px; color:var(--muted); }
.ews-cm-legend span{ display:inline-flex; align-items:center; gap:5px; }
.ews-dot{ width:7px; height:7px; border-radius:50%; display:inline-block; }
.ews-dot-good{ background:var(--safe); }
.ews-dot-warn{ background:var(--warn); }
.ews-dot-miss{ background:var(--high); }
.ews-cm-foot{ margin-top:8px; font-size:10.5px; color:var(--dim); font-family:var(--mono); }

/* ==========================================================================
   HALAMAN FORMULIR RESPONDEN (?form=1) — lembar survei, scoped ke .ews-form-page
   ========================================================================== */
body:has(.ews-form-page) .stApp{ background-color:var(--bg) !important; }
body:has(.ews-form-page) .block-container{
    max-width:980px !important; padding-top:2.8rem !important; padding-bottom:4.2rem !important;
}
body:has(.ews-form-page) [data-testid="stHorizontalBlock"]{ gap:14px !important; }
body:has(.ews-form-page) .stButton{ margin-top:8px; }
body:has(.ews-form-page) .stButton > button{
    min-height:44px; border-radius:var(--radius-sm) !important; font-size:12.5px !important;
    font-weight:500 !important;
    transition:border-color .14s ease, color .14s ease, background .14s ease;
}
body:has(.ews-form-page) .stButton > button:not([kind="primary"]){
    background:var(--surface) !important; border:1px solid var(--line-strong) !important; color:var(--text) !important;
}
body:has(.ews-form-page) .stButton > button:not([kind="primary"]):hover{ border-color:var(--accent) !important; color:var(--accent) !important; }
body:has(.ews-form-page) .stButton > button[kind="primary"]{
    background:var(--accent) !important; border:1px solid var(--accent) !important;
    color:var(--accent-ink) !important; font-weight:600 !important;
}
body:has(.ews-form-page) .stButton > button[kind="primary"] p,
body:has(.ews-form-page) .stButton > button[kind="primary"] div,
body:has(.ews-form-page) .stButton > button[kind="primary"] span{ color:var(--accent-ink) !important; }
body:has(.ews-form-page) .stButton > button[kind="primary"]:not(:disabled):hover{ filter:brightness(1.08); }
body:has(.ews-form-page) .stButton > button:disabled{ opacity:.5 !important; }
body:has(.ews-form-page) .stButton > button:focus-visible{ outline:2px solid var(--accent); outline-offset:2px; }
body:has(.ews-form-page) [data-testid="stCaptionContainer"] p{ color:var(--dim) !important; font-size:11px !important; }
body:has(.ews-form-page) [data-testid="stAlert"]{ border-radius:var(--radius-sm); }
body:has(.ews-form-page) [data-testid="stMetric"]{
    padding:12px 14px; border-radius:var(--radius-sm); background:var(--surface); border:1px solid var(--line);
}
body:has(.ews-form-page) [data-testid="stMetricLabel"] p{
    font-family:var(--mono) !important; font-size:10px !important; color:var(--muted) !important;
}
body:has(.ews-form-page) [data-testid="stMetricValue"]{
    font-family:var(--mono) !important; font-size:20px !important; color:var(--text) !important;
}

.rf-head{
    display:flex; align-items:center; justify-content:space-between; gap:16px;
    padding-bottom:18px; margin-bottom:22px; border-bottom:1.5px solid var(--text);
}
.rf-brand{ display:flex; align-items:center; gap:13px; min-width:0; }
.rf-mark{
    display:grid; place-items:center; width:44px; height:44px; flex:0 0 44px;
    border-radius:8px; background:var(--text); color:var(--bg);
    font-family:var(--mono); font-size:10.5px; font-weight:600; letter-spacing:.04em;
}
.rf-brandtext{ display:flex; flex-direction:column; gap:3px; min-width:0; }
.rf-title{ font-size:18px; font-weight:600; line-height:1.15; color:var(--text); letter-spacing:-.015em; }
.rf-kicker{ font-family:var(--mono); font-size:10px; font-weight:400; color:var(--muted); }
.rf-headmeta{ display:flex; align-items:center; gap:10px; margin-left:auto; flex:0 0 auto; }
.rf-duration{ font-family:var(--mono); font-size:10.5px; color:var(--dim); white-space:nowrap; }
.rf-meta{
    font-family:var(--mono); font-size:10.5px; color:var(--muted); white-space:nowrap;
    background:var(--surface); border:1px solid var(--line); border-radius:6px; padding:5px 10px;
}
.rf-meta b{ color:var(--text); font-weight:500; }

/* stepper */
.rf-steps{ position:relative; display:grid; grid-template-columns:repeat(6, 1fr); gap:4px; margin:0 0 28px; }
.rf-steps-track{ position:absolute; top:12px; left:8.33%; right:8.33%; height:1px; overflow:hidden; background:var(--line); }
.rf-steps-track i{ display:block; height:100%; background:var(--accent); transition:width .3s ease; }
.rf-step{ position:relative; z-index:1; display:flex; flex-direction:column; align-items:center; gap:6px; min-width:0; text-align:center; }
.rf-step-node{
    display:grid; place-items:center; width:25px; height:25px; border-radius:50%;
    background:var(--surface); border:1px solid var(--line-strong); color:var(--dim);
    font-family:var(--mono); font-size:9px; font-weight:600;
    transition:color .16s ease, background .16s ease, border-color .16s ease;
}
.rf-step-label{
    max-width:100%; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;
    font-family:var(--mono); font-size:10px; color:var(--dim); transition:color .16s ease;
}
.rf-step.is-done .rf-step-node{ background:var(--surface-2); border-color:var(--line-strong); color:var(--text); }
.rf-step.is-done .rf-step-label{ color:var(--muted); }
.rf-step.is-active .rf-step-node{ background:var(--accent); border-color:var(--accent); color:var(--accent-ink); }
.rf-step.is-active .rf-step-label{ color:var(--text); font-weight:600; }

/* lead */
.rf-lead{ margin-bottom:20px; }
.rf-lead h1{
    margin:0 0 10px; font-family:var(--sans); font-size:34px; font-weight:600;
    line-height:1.1; letter-spacing:-.025em; color:var(--text); text-wrap:balance;
}
.rf-lead-meta{
    display:inline-flex; align-items:center; gap:8px; margin:0 0 10px;
    font-family:var(--mono); font-size:10px; color:var(--muted);
}
.rf-lead-meta b{ color:var(--accent); font-weight:600; }
.rf-lead p{ max-width:64ch; margin:0; color:var(--muted); font-size:13px; line-height:1.68; }

/* form card */
body:has(.ews-form-page) div[class*="st-key-ews-card-form-"],
body:has(.ews-form-page) div[class*="st-key-ews-card-vark-form"]{
    padding:26px 30px !important; border-radius:var(--radius) !important;
    background:var(--surface) !important; border:1px solid var(--line) !important;
}
body:has(.ews-form-page) [data-testid="stMarkdownContainer"] p{ line-height:1.65; }
body:has(.ews-form-page) [data-testid="stWidgetLabel"] p{
    font-family:var(--mono) !important; font-size:10px !important; font-weight:500 !important;
    color:var(--muted) !important;
}
body:has(.ews-form-page) [data-baseweb="input"],
body:has(.ews-form-page) [data-baseweb="base-input"],
body:has(.ews-form-page) [data-baseweb="select"] > div,
body:has(.ews-form-page) [data-baseweb="textarea"]{
    background:var(--bg) !important; border-color:var(--line-strong) !important;
    border-radius:var(--radius-sm) !important;
}
body:has(.ews-form-page) [data-baseweb="input"] input,
body:has(.ews-form-page) [data-baseweb="select"] span,
body:has(.ews-form-page) [data-baseweb="select"] input,
body:has(.ews-form-page) [data-baseweb="textarea"] textarea{ color:var(--text) !important; }
body:has(.ews-form-page) [data-baseweb="input"]:focus-within,
body:has(.ews-form-page) [data-baseweb="select"] > div:focus-within,
body:has(.ews-form-page) [data-baseweb="textarea"]:focus-within{
    border-color:var(--accent) !important; box-shadow:0 0 0 2px rgba(15,107,92,.16) !important;
}
body:has(.ews-form-page) [data-testid="stSlider"] [role="slider"]{
    width:15px !important; height:15px !important; background:var(--surface) !important;
    border:2px solid var(--accent) !important;
}
body:has(.ews-form-page) [data-testid="stSlider"] [data-baseweb="slider"] div[role="progressbar"]{ background:var(--accent) !important; }
body:has(.ews-form-page) [data-testid="stSlider"] [data-testid="stThumbValue"]{ color:var(--accent) !important; }

/* field group */
.rf-group{ display:flex; align-items:baseline; gap:10px; padding-bottom:9px; margin:0 0 16px; border-bottom:1px solid var(--line); }
.rf-group:not(:first-child){ margin-top:22px; }
.rf-group span{ font-family:var(--mono); font-size:10px; color:var(--accent); }
.rf-group b{ font-size:12px; font-weight:600; color:var(--text); }
.rf-group i{ margin-left:auto; font-style:normal; font-size:10.5px; color:var(--dim); font-family:var(--mono); white-space:nowrap; }
.rf-note{ margin:15px 0 0; padding-top:12px; border-top:1px solid var(--line-soft); font-size:11px; line-height:1.6; color:var(--dim); }

/* consent facts */
.rf-facts{ display:grid; grid-template-columns:repeat(3, minmax(0, 1fr)); gap:9px; margin-bottom:22px; }
.rf-facts > div{ padding:11px 13px; border-radius:var(--radius-sm); background:var(--bg); border:1px solid var(--line); }
.rf-facts span{ display:block; margin-bottom:4px; font-family:var(--mono); font-size:9.5px; color:var(--muted); }
.rf-facts b{ color:var(--text); font-size:12.5px; font-weight:600; }
.rf-facts-side{ grid-template-columns:1fr; gap:8px; margin-bottom:16px; }
.rf-facts-side > div{ padding:9px 12px; }
.rf-side-title{ margin:0 0 8px; font-size:12px; font-weight:600; color:var(--text); }
.rf-copy h3{ margin:0 0 7px; font-size:12px; font-weight:600; color:var(--text); }
.rf-copy p{ margin:0 0 20px; max-width:64ch; color:var(--muted); font-size:13px; line-height:1.72; }
.rf-list{ display:grid; gap:9px; margin:0; padding:0; list-style:none; }
.rf-list li{ position:relative; padding-left:24px; color:var(--muted); font-size:12.5px; line-height:1.6; }
.rf-list li::before{
    position:absolute; left:0; top:2px; display:grid; place-items:center;
    width:15px; height:15px; content:"✓"; border-radius:50%; color:var(--accent);
    background:var(--accent-soft); border:1px solid rgba(15,107,92,.25); font-size:8px;
}
.rf-list b{ color:var(--text); font-weight:600; }

/* form radio options: A/B/C/D sheet */
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"]{ gap:8px; counter-reset:rfopt; }
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label{
    counter-increment:rfopt; position:relative; box-sizing:border-box;
    width:100%; min-height:0 !important; align-items:center !important;
    padding:14px 50px 14px 54px !important; overflow:hidden;
    border:1px solid var(--line) !important; border-radius:var(--radius-sm) !important;
    background:var(--bg) !important;
    transition:background .14s ease, border-color .14s ease;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label > div:first-child{ display:none !important; }
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label::before{
    content:counter(rfopt, upper-alpha); position:absolute; left:14px; top:50%;
    transform:translateY(-50%); display:grid; place-items:center;
    width:25px; height:25px; border-radius:6px; border:1px solid var(--line-strong);
    background:var(--surface); color:var(--muted);
    font-family:var(--mono); font-size:10px; font-weight:600;
    transition:color .14s ease, background .14s ease, border-color .14s ease;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label::after{
    content:""; position:absolute; right:17px; top:50%; width:14px; height:14px;
    transform:translateY(-50%) scale(.72); border-radius:50%;
    border:1px solid var(--line-strong); background:transparent;
    transition:background .14s ease, border-color .14s ease, transform .14s ease;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:hover{
    background:var(--surface-2) !important; border-color:var(--line-strong) !important;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked){
    background:var(--accent-soft) !important; border-color:var(--accent) !important;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked)::before{
    background:var(--accent); border-color:var(--accent); color:var(--accent-ink);
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked)::after{
    background:var(--accent); border-color:var(--accent); transform:translateY(-50%) scale(1);
    box-shadow:inset 0 0 0 3px var(--surface);
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:has(input:focus-visible){
    outline:none !important; box-shadow:0 0 0 2px var(--accent);
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label p{
    font-size:12.5px !important; line-height:1.5 !important; color:var(--muted) !important;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) p{
    color:var(--text) !important; font-weight:500 !important;
}
body:has(.ews-form-page) div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"]{ margin:2px 0; }
body:has(.ews-form-page) div[class*="st-key-rf_aktivitas"] [role="radiogroup"]{
    display:grid !important; grid-template-columns:1fr 1fr; gap:8px !important;
}
body:has(.ews-form-page) div[class*="st-key-rf_aktivitas"] [role="radiogroup"] > label{ margin:0 !important; }

/* quiz header */
.rf-qhead{ display:flex; align-items:center; gap:16px; margin:0 0 18px; }
.rf-qprog{ flex:1; height:3px; overflow:hidden; border-radius:2px; background:var(--line); }
.rf-qprog > span{ display:block; height:100%; background:var(--accent); transition:width .3s ease; }
.rf-qcount{ flex:0 0 auto; font-family:var(--mono); font-size:10.5px; color:var(--dim); white-space:nowrap; }
.rf-qcount b{ color:var(--text); font-weight:600; }
.rf-qcount span{ display:block; margin-top:2px; text-align:right; color:var(--dim); font-size:9.5px; }
.rf-qno{ float:right; margin:-6px -2px 0 16px; font-family:var(--mono); font-size:48px; line-height:.8; color:var(--line-strong); font-weight:500; }
.rf-qkicker{ margin:0 0 8px; font-family:var(--mono); font-size:10px; font-weight:500; color:var(--muted); }
.rf-question{ max-width:660px; margin:0 0 18px; font-size:19px; font-weight:600; line-height:1.35; color:var(--text); letter-spacing:-.01em; }

/* review */
.rf-review-head{
    display:flex; align-items:center; justify-content:space-between; gap:14px;
    margin:0 0 12px; padding-bottom:11px; border-bottom:1px solid var(--line);
}
.rf-review-head span{ font-size:12px; font-weight:600; color:var(--text); }
.rf-review-head b{ font-family:var(--mono); font-size:10.5px; font-weight:500; color:var(--accent); }
.rf-review{ display:grid; grid-template-columns:1fr 1fr; gap:0 30px; }
.rf-review-row{
    display:flex; align-items:baseline; justify-content:space-between; gap:16px;
    padding:10px 0; border-bottom:1px solid var(--line-soft);
}
.rf-review-row span{ font-family:var(--mono); font-size:10px; color:var(--dim); }
.rf-review-row b{ color:var(--text); font-size:12px; font-weight:500; text-align:right; overflow-wrap:anywhere; }
.rf-review-vark{
    display:flex; flex-wrap:wrap; align-items:center; gap:6px 14px;
    margin-top:20px; padding:14px 16px; border-radius:var(--radius-sm);
    background:var(--bg); border:1px solid var(--line);
}
.rf-review-vark span{ font-family:var(--mono); font-size:10px; color:var(--muted); }
.rf-review-vark b{ color:var(--text); font-size:14px; font-weight:600; }
.rf-vark-scores{ margin-left:auto; font-family:var(--mono); font-size:10.5px; color:var(--accent); }

/* done */
.rf-done{ padding:14px 6px 8px; text-align:center; }
.rf-done-seal{
    display:grid; place-items:center; width:46px; height:46px; margin:0 auto 18px;
    border-radius:50%; color:var(--accent-ink); font-size:17px; font-weight:600;
    background:var(--accent); border:1px solid var(--accent);
}
.rf-done-kicker{ margin-bottom:10px; color:var(--muted); font-family:var(--mono); font-size:10.5px; font-weight:500; }
.rf-done h2{
    margin:0 auto 10px; max-width:20ch; font-family:var(--sans);
    font-size:34px; font-weight:600; line-height:1.1; letter-spacing:-.02em; color:var(--text);
}
.rf-done p{ max-width:54ch; margin:0 auto; color:var(--muted); font-size:13px; line-height:1.68; }
.rf-codebox{
    display:inline-flex; flex-direction:column; gap:4px; margin:20px 0 18px;
    padding:11px 22px; border-radius:var(--radius-sm); text-align:left;
    background:var(--bg); border:1px solid var(--line);
}
.rf-codebox span{ font-family:var(--mono); font-size:10px; color:var(--muted); }
.rf-code{ color:var(--accent); font-family:var(--mono); font-size:21px; font-weight:600; }
.rf-done .rf-done-note{ margin-top:6px; font-size:10.5px; color:var(--dim); }

@media (max-width:700px){
    .block-container{ padding-left:1.1rem !important; padding-right:1.1rem !important; }
    body:has(.ews-form-page) .block-container{ padding-top:2rem !important; padding-bottom:2.8rem !important; }
    body:has(.ews-form-page) [data-testid="stHorizontalBlock"]{ gap:10px !important; }
    .rf-head{ gap:10px; padding-bottom:14px; margin-bottom:18px; }
    .rf-mark{ width:38px; height:38px; flex-basis:38px; }
    .rf-title{ font-size:15px; }
    .rf-headmeta{ gap:0; }
    .rf-duration{ display:none; }
    .rf-meta{ padding:5px 8px; font-size:9.5px; }
    .rf-steps{ margin-bottom:22px; }
    .rf-steps-track{ top:11px; }
    .rf-step-node{ width:23px; height:23px; font-size:8px; }
    .rf-step-label{ font-size:9px; }
    .rf-lead h1{ font-size:28px; }
    .rf-lead p{ font-size:12.5px; }
    body:has(.ews-form-page) div[class*="st-key-ews-card-form-"],
    body:has(.ews-form-page) div[class*="st-key-ews-card-vark-form"]{ padding:20px 16px !important; }
    .rf-facts{ grid-template-columns:1fr; gap:7px; }
    .rf-copy p{ margin-bottom:18px; }
    body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label{ padding:13px 42px 13px 48px !important; }
    body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label::before{ left:12px; width:23px; height:23px; }
    body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label::after{ right:14px; }
    body:has(.ews-form-page) div[class*="st-key-rf_aktivitas"] [role="radiogroup"]{ grid-template-columns:1fr; }
    .rf-qno{ display:none; }
    .rf-question{ font-size:17px; }
    .rf-review{ grid-template-columns:1fr; }
    .rf-vark-scores{ margin-left:0; }
    .rf-done h2{ font-size:28px; }
    .rf-code{ font-size:19px; }
}

/* ---------- responsive ---------- */
@media (max-width:900px){
    .block-container{ padding-top:1.3rem !important; padding-left:1.2rem !important; padding-right:1.2rem !important; }
    .ews-topbar{ flex-direction:column; align-items:flex-start; gap:10px; }
    .ews-topbar-right{ justify-content:flex-start; }
    div[class*="st-key-ews-card-vark-form"]{ padding:16px 14px 12px !important; }
    .ews-quiz-question{ font-size:16px; }
    .ews-eval-model{ font-size:16px; }
    .ews-cm-grid > div{ min-height:54px; padding:7px 5px; }
    .ews-cm-cell b{ font-size:15px; }
}
@media (prefers-reduced-motion: reduce){
    *{ transition:none !important; scroll-behavior:auto !important; }
}

/* ---------- scrollbar ---------- */
::-webkit-scrollbar{ width:9px; height:9px; }
::-webkit-scrollbar-track{ background:transparent; }
::-webkit-scrollbar-thumb{ background:var(--line-strong); border-radius:5px; border:2px solid var(--bg); }
::-webkit-scrollbar-thumb:hover{ background:var(--dim); }
</style>
"""

DARK_CSS = """
<style>
:root{
    --bg:#141512;
    --surface:#1B1C18;
    --surface-2:#24251F;
    --line:#34342C;
    --line-strong:#4A4A3F;
    --line-soft:rgba(237,234,224,.09);
    --text:#EDEAE0;
    --muted:#BAB7AA;
    --dim:#918F82;
    --accent:#69C2A6;
    --accent-ink:#0E2A23;
    --accent-soft:rgba(105,194,166,.12);
    --safe:#72C08F;
    --safe-soft:rgba(114,192,143,.12);
    --warn:#D8A651;
    --warn-soft:rgba(216,166,81,.12);
    --high:#DB7B86;
    --high-soft:rgba(219,123,134,.13);
}
.stApp, html, body{ background-color:var(--bg); color:var(--text); }
section[data-testid="stSidebar"]{ background:var(--surface); }
.ews-brand-mark, .ews-topbar-mark, .rf-mark{ background:var(--text); color:var(--bg); }
.ews-chip{ background:var(--surface); }
div[class*="st-key-ews-card-"], .ews-kpi, .ews-measure-grid, .ews-measure,
div[data-testid="stMetric"], [data-testid="stExpander"]{ background:var(--surface) !important; }
[data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="base-input"],
[data-baseweb="textarea"]{ background:var(--surface) !important; border-color:var(--line-strong) !important; }
[data-baseweb="select"] span, [data-baseweb="select"] input, [data-baseweb="input"] input,
[data-baseweb="textarea"] textarea{ color:var(--text) !important; }
[data-baseweb="select"] svg{ color:var(--muted) !important; fill:var(--muted) !important; }
[data-baseweb="tag"]{ background:var(--surface-2) !important; border-color:var(--line) !important; }
[data-baseweb="tag"] span{ color:var(--text) !important; }
[data-baseweb="tag"] svg{ fill:var(--muted) !important; }
[data-baseweb="tab"]{ color:var(--muted) !important; }
[aria-selected="true"][data-baseweb="tab"]{ color:var(--text) !important; }
[data-testid="stAlert"]{ background:var(--surface-2); border-color:var(--line); }
[data-testid="stAlert"] p{ color:var(--text); }
[data-testid="stDataFrame"]{ border-color:var(--line); filter:invert(.92) hue-rotate(180deg); }
[data-testid="stExpandSidebarButton"]{ background:var(--surface) !important; border-color:var(--line) !important; }
[data-testid="stExpandSidebarButton"] svg{ color:var(--text) !important; fill:var(--text) !important; }
[data-testid="stNumberInput"] button{ background:var(--surface-2) !important; color:var(--text) !important; border-color:var(--line) !important; }
[data-testid="stNumberInput"] button svg{ color:var(--text) !important; fill:var(--text) !important; }
[data-testid="stToggle"] label span{ background:var(--surface-2) !important; }
[data-baseweb="popover"] [role="listbox"], [data-baseweb="popover"] [role="option"]{
    background:var(--surface) !important; color:var(--text) !important;
}
</style>
"""


def inject(mode: str = "light") -> None:
    """Suntikkan CSS aplikasi sekali di awal skrip."""
    st.markdown(CSS + (DARK_CSS if mode == "dark" else ""), unsafe_allow_html=True)
