# -*- coding: utf-8 -*-
"""
Design token + CSS global untuk EWS Kelulusan Fasilkom UNEJ.

Gaya acuan: "dense monitoring console" — kanvas near-black, kartu ber-border
hairline tanpa shadow, label kecil uppercase, angka monospace tabular, dan
warna yang hanya dipakai untuk menandai seri data / status risiko.

Semua override elemen Streamlit dikumpulkan di berkas ini supaya selector
DOM tidak tersebar di halaman. Token Python (SERIES, RISK_COLORS, ...)
dipakai oleh ui/charts.py dan ui/components.py.
"""

from __future__ import annotations

import streamlit as st

# ---------------------------------------------------------------------------
# Token (cermin dari variabel CSS di bawah — jaga tetap sinkron)
# ---------------------------------------------------------------------------
INK = "#E8EBF0"
MUTED = "#8A93A0"
DIM = "#5C6572"
LINE = "#1E232A"
SURFACE = "#0F1115"
BG = "#08090B"
ACCENT = "#2DD4BF"

SERIES = ["#5EEAD4", "#F472B6", "#A78BFA", "#FBBF24"]
RISK_COLORS = {"Safe": "#34D399", "Warning": "#FBBF24", "High Risk": "#FB7185"}
RISK_ORDER = ["Safe", "Warning", "High Risk"]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root{
    --bg:#08090B;
    --surface:#0F1115;
    --surface-2:#15181E;
    --line:#1E232A;
    --line-soft:rgba(255,255,255,.06);
    --text:#E8EBF0;
    --muted:#8A93A0;
    --dim:#5C6572;
    --accent:#2DD4BF;
    --accent-soft:rgba(45,212,191,.12);
    --safe:#34D399;
    --warn:#FBBF24;
    --high:#FB7185;
    --s1:#5EEAD4;
    --s2:#F472B6;
    --s3:#A78BFA;
    --s4:#FBBF24;
    --radius:12px;
    --radius-sm:8px;
    --mono:'JetBrains Mono', ui-monospace, 'Cascadia Mono', Consolas, monospace;
}

/* ---------- kanvas ---------- */
html, body, .stApp, [data-testid="stAppViewContainer"]{
    font-family:'Plus Jakarta Sans','Segoe UI',system-ui,-apple-system,sans-serif;
    -webkit-font-smoothing:antialiased;
    text-rendering:optimizeLegibility;
}
.stApp{
    background-color:var(--bg);
    background-image:
        radial-gradient(110% 60% at 50% -18%, rgba(45,212,191,.075), transparent 62%),
        url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2'/%3E%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)' opacity='0.028'/%3E%3C/svg%3E");
    color:var(--text);
}

/* chrome cleanup */
header[data-testid="stHeader"]{ background:transparent; }
[data-testid="stAppDeployButton"]{ display:none; }
/* Toolbar Streamlit disembunyikan sebagian saja. Tombol "expand sidebar"
   ([data-testid="stExpandSidebarButton"]) harus tetap hidup: kalau seluruh
   toolbar di-display:none, sidebar yang pernah di-collapse tidak bisa
   dibuka lagi dari UI. */
[data-testid="stToolbarActions"],
[data-testid="stMainMenu"],
[data-testid="stStatusWidget"]{ display:none !important; }
footer{ visibility:hidden; height:0; }
.block-container{ padding-top:2.1rem; padding-bottom:3.5rem; max-width:1480px; }
*:focus-visible{ outline:2px solid var(--accent); outline-offset:2px; border-radius:8px; }

h1,h2,h3,h4,h5,h6{ color:var(--text); letter-spacing:-.015em; }
p, li, label, span{ color:inherit; }
a{ color:var(--accent); text-decoration:none; }
a:hover{ text-decoration:underline; }
hr{ border-color:var(--line); margin:1.1rem 0; }

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"]{
    background:linear-gradient(180deg,#0C0F14 0%, #090B0E 100%);
    border-right:1px solid var(--line);
    min-width:262px;
}
section[data-testid="stSidebar"] *{ color:var(--text); }

/* Tombol "buka sidebar" ([data-testid="stExpandSidebarButton"]) hanya muncul
   saat sidebar tertutup. Streamlit menyimpan status itu di localStorage
   ("stSidebarCollapsed-") sehingga initial_sidebar_state="expanded" bisa
   diabaikan; tombol ini adalah satu-satunya jalan keluar, jadi dibuat jelas
   dan tidak boleh ikut tersembunyi bersama toolbar. */
[data-testid="stExpandSidebarButton"]{
    background:var(--surface) !important;
    border:1px solid var(--line) !important;
    border-radius:8px !important;
    padding:4px !important;
}
[data-testid="stExpandSidebarButton"]:hover{ border-color:#2A3038 !important; }

/* Saat sidebar ditutup, Streamlit tetap menyisakan slot 262px di kiri
   (sidebar hanya di-translate -300px). Slot kosong itu dihilangkan supaya
   seluruh section memakai lebar layar. */
.stApp:has(section[data-testid="stSidebar"][aria-expanded="false"]) section[data-testid="stSidebar"]{
    display:none !important;
}
.stApp:has(section[data-testid="stSidebar"][aria-expanded="false"]) .block-container{
    max-width:100%;
    padding-left:2.5rem;
    padding-right:2.5rem;
}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{ color:var(--muted); font-size:12.5px; }
section[data-testid="stSidebar"] hr{ border-color:var(--line); margin:.9rem 0; }
section[data-testid="stSidebar"] code{
    background:rgba(255,255,255,.06) !important; color:#A7F3E8 !important;
    border-radius:5px; padding:.05rem .32rem; font-size:11.5px;
}
section[data-testid="stSidebar"] [data-testid="stExpander"]{
    border:1px solid var(--line) !important; background:var(--surface); border-radius:10px !important;
}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{ color:var(--dim) !important; font-size:11px; }

/* nav radio -> kartu */
section[data-testid="stSidebar"] [role="radiogroup"]{ gap:.4rem; }
section[data-testid="stSidebar"] [role="radiogroup"] > label{
    background:transparent; border:1px solid var(--line);
    border-radius:10px; padding:.62rem .8rem; width:100%; cursor:pointer;
    transition:background .14s ease, border-color .14s ease;
}
section[data-testid="stSidebar"] [role="radiogroup"] > label:hover{
    background:rgba(255,255,255,.035); border-color:#2A3038;
}
section[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked){
    background:var(--accent-soft); border-color:rgba(45,212,191,.42);
}
section[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) p{
    color:#A7F3E8 !important; font-weight:600;
}
section[data-testid="stSidebar"] [role="radiogroup"] > label p{ font-size:12.5px !important; color:var(--muted) !important; }

.ews-brand{ display:flex; align-items:center; gap:.65rem; padding:.15rem 0 .1rem; }
.ews-brand-mark{
    width:34px; height:34px; flex:0 0 34px; border-radius:9px; font-size:.95rem;
    background:linear-gradient(150deg,#12403C,#0B2422);
    border:1px solid rgba(45,212,191,.28);
    display:flex; align-items:center; justify-content:center;
}
.ews-brand-title{ font-weight:700; color:#fff !important; font-size:.94rem; line-height:1.12; letter-spacing:-.015em; }
.ews-brand-sub{ font-size:.66rem; color:var(--dim) !important; letter-spacing:.1em; text-transform:uppercase; margin-top:3px; }

/* ---------- topbar ---------- */
.ews-topbar{
    display:flex; align-items:center; justify-content:space-between; gap:18px;
    padding:0 0 14px; border-bottom:1px solid var(--line); margin-bottom:18px;
}
.ews-topbar-left{ display:flex; align-items:center; gap:12px; min-width:0; }
.ews-topbar-mark{
    width:30px; height:30px; flex:0 0 30px; border-radius:8px;
    background:linear-gradient(150deg,#12403C,#0B2422);
    border:1px solid rgba(45,212,191,.3);
    display:flex; align-items:center; justify-content:center; font-size:.85rem;
}
.ews-topbar-kicker{
    display:block; font-size:9.5px; font-weight:700; letter-spacing:.18em;
    text-transform:uppercase; color:var(--dim); margin-bottom:2px;
}
.ews-topbar-title{ font-size:14px; font-weight:700; color:var(--text); letter-spacing:-.01em; line-height:1.2; }
.ews-topbar-right{ display:flex; align-items:center; gap:8px; flex-wrap:wrap; justify-content:flex-end; }
.ews-chip{
    display:inline-flex; align-items:center; gap:6px; height:26px; padding:0 10px;
    border:1px solid var(--line); border-radius:6px; background:rgba(255,255,255,.02);
    font-family:var(--mono); font-size:10.5px; color:var(--muted); white-space:nowrap;
}
.ews-chip b{ color:var(--text); font-weight:500; }
.ews-live{ display:inline-flex; align-items:center; gap:6px; font-size:10.5px; color:var(--muted); font-family:var(--mono); }
.ews-live i{
    width:6px; height:6px; border-radius:50%; background:var(--safe); display:block;
    box-shadow:0 0 0 3px rgba(52,211,153,.14);
}

/* ---------- KPI tile ---------- */
.ews-kpi{
    position:relative; display:flex; flex-direction:column;
    background:var(--surface); border:1px solid var(--line); border-radius:var(--radius);
    padding:13px 15px 10px; min-height:138px; overflow:hidden;
    transition:border-color .16s ease, transform .16s ease;
}
.ews-kpi:hover{ border-color:#2C333C; transform:translateY(-1px); }
.ews-kpi-label{
    font-size:9.5px; font-weight:700; letter-spacing:.12em; text-transform:uppercase;
    color:var(--dim); display:flex; align-items:center; justify-content:space-between; gap:8px;
    white-space:nowrap; min-width:0;
}
.ews-kpi-label > span:first-child{ overflow:hidden; text-overflow:ellipsis; }
.ews-kpi-label .dot{ width:5px; height:5px; border-radius:50%; display:block; flex:0 0 5px; }
.ews-kpi-value{
    font-family:var(--mono); font-variant-numeric:tabular-nums;
    font-size:27px; line-height:1.02; font-weight:500; letter-spacing:-.03em;
    color:var(--text); margin-top:9px; white-space:nowrap;
}
.ews-kpi-value .unit{ font-size:12px; color:var(--muted); margin-left:2px; letter-spacing:0; }
.ews-kpi-foot{
    display:flex; align-items:baseline; gap:7px; margin-top:5px; font-size:10.5px;
    color:var(--dim); white-space:nowrap; min-width:0;
}
.ews-kpi-foot > span:last-child{ overflow:hidden; text-overflow:ellipsis; }
.ews-kpi-delta{ font-family:var(--mono); font-weight:500; flex:0 0 auto; }
.ews-kpi-delta.good{ color:var(--safe); }
.ews-kpi-delta.bad{ color:var(--high); }
.ews-kpi-delta.neutral{ color:var(--muted); }
.ews-kpi .spark{ margin-top:auto; padding-top:9px; display:block; width:100%; height:30px; }

/* ---------- panel / card ----------
   Sasaran: st.container(border=True, key="ews-card-...") -> Streamlit
   menambahkan class `st-key-ews-card-...` pada wrapper container.
   (testid stVerticalBlockBorderWrapper tidak ada lagi di Streamlit 1.58) */
div[class*="st-key-ews-card-"]{
    background:var(--surface); border:1px solid var(--line); border-radius:var(--radius);
    margin-bottom:8px; padding:13px 15px;
}
.ews-panel-head{
    display:flex; align-items:center; justify-content:space-between; gap:12px;
    margin:-2px 0 2px;
}
.ews-panel-title{
    font-size:10px; font-weight:700; letter-spacing:.15em; text-transform:uppercase; color:var(--muted);
}
.ews-panel-meta{ font-family:var(--mono); font-size:10px; color:var(--dim); white-space:nowrap; }
.ews-panel-sub{ font-size:11.5px; color:var(--dim); margin:2px 0 8px; line-height:1.5; }

.ews-section{
    display:flex; align-items:baseline; justify-content:space-between; gap:12px;
    font-size:11px; font-weight:700; color:var(--muted); letter-spacing:.15em; text-transform:uppercase;
    padding-bottom:.55rem; margin:1.35rem 0 .8rem; border-bottom:1px solid var(--line);
}
.ews-section small{ font-family:var(--mono); font-size:10px; letter-spacing:0; color:var(--dim); font-weight:400; }

/* ---------- legend ---------- */
.ews-legend{ display:flex; flex-wrap:wrap; gap:12px; margin:0 0 6px; }
.ews-legend span{ display:inline-flex; align-items:center; gap:6px; font-size:10.5px; color:var(--muted); }
.ews-legend i{ width:6px; height:6px; border-radius:50%; display:block; flex:0 0 6px; }

/* ---------- badge risiko ---------- */
.ews-badge{
    display:inline-flex; align-items:center; gap:.45rem;
    padding:.42rem 1.1rem; border-radius:8px; font-weight:700; font-size:.95rem;
    font-family:var(--mono); letter-spacing:.02em;
}
.ews-badge-safe    { background:rgba(52,211,153,.10); border:1px solid rgba(52,211,153,.35); color:#34D399; }
.ews-badge-warning { background:rgba(251,191,36,.10); border:1px solid rgba(251,191,36,.35); color:#FBBF24; }
.ews-badge-risk    { background:rgba(251,113,133,.10); border:1px solid rgba(251,113,133,.35); color:#FB7185; }

.ews-pill{
    display:inline-flex; align-items:center; gap:6px; height:22px; padding:0 9px;
    border-radius:999px; font-family:var(--mono); font-size:10px; font-weight:500;
    border:1px solid var(--line); background:rgba(255,255,255,.03); color:var(--muted);
}
.ews-pill.high{ color:var(--high); border-color:rgba(251,113,133,.3); background:rgba(251,113,133,.08); }
.ews-pill.warn{ color:var(--warn); border-color:rgba(251,191,36,.3); background:rgba(251,191,36,.08); }
.ews-pill.safe{ color:var(--safe); border-color:rgba(52,211,153,.3); background:rgba(52,211,153,.08); }

/* ---------- callout ---------- */
.ews-callout{
    display:inline-flex; align-items:center; gap:8px;
    border:1px solid rgba(255,255,255,.10); background:rgba(255,255,255,.035);
    border-radius:7px; padding:6px 9px; font-size:10.5px; color:var(--muted);
}
.ews-callout b{ font-family:var(--mono); color:var(--text); font-weight:500; }
.ews-note{
    background:rgba(45,212,191,.055); border-left:2px solid var(--accent);
    padding:.7rem .9rem; border-radius:0 8px 8px 0; font-size:12px; color:#B7C4CF; line-height:1.65;
}
.ews-note b{ color:var(--text); }

/* ---------- empty state ---------- */
.ews-empty{
    text-align:center; padding:2.2rem 1.4rem; border:1px dashed #262C34; border-radius:10px;
    background:rgba(255,255,255,.015);
}
.ews-empty-icon{ font-size:1.5rem; opacity:.8; }
.ews-empty-title{ font-weight:600; color:var(--text); margin-top:.45rem; font-size:13px; }
.ews-empty-msg{ color:var(--dim); font-size:12px; margin-top:.3rem; max-width:48ch; margin-inline:auto; line-height:1.6; }

/* ---------- step header ---------- */
.ews-step{ display:flex; align-items:center; gap:.55rem; margin:1.15rem 0 .65rem; }
.ews-step-num{
    width:22px; height:22px; flex:0 0 22px; border-radius:6px;
    background:var(--accent-soft); color:var(--accent); font-family:var(--mono);
    font-weight:600; font-size:10.5px;
    display:flex; align-items:center; justify-content:center;
    border:1px solid rgba(45,212,191,.25);
}
.ews-step-title{ font-weight:600; color:var(--text); font-size:12.5px; letter-spacing:-.005em; }

/* ---------- metric bawaan Streamlit ---------- */
div[data-testid="stMetric"]{
    background:var(--surface); border:1px solid var(--line); border-radius:10px;
    padding:11px 13px;
}
div[data-testid="stMetricLabel"] p{
    font-size:9.5px !important; font-weight:700 !important; letter-spacing:.14em;
    text-transform:uppercase; color:var(--dim) !important;
}
div[data-testid="stMetricValue"]{
    font-family:var(--mono) !important; font-variant-numeric:tabular-nums;
    font-size:21px !important; font-weight:500 !important; color:var(--text) !important; letter-spacing:-.02em;
}
div[data-testid="stMetricDelta"]{ font-family:var(--mono); font-size:10.5px !important; }

/* ---------- tabs -> segmented pills ---------- */
[data-baseweb="tab-list"]{
    gap:6px; border-bottom:1px solid var(--line); padding-bottom:9px; margin-bottom:4px;
}
[data-baseweb="tab"]{
    border-radius:999px !important; padding:5px 13px !important;
    background:transparent !important; color:var(--muted) !important;
    font-size:12px !important; font-weight:600 !important;
    transition:background .14s ease, color .14s ease;
}
[data-baseweb="tab"]:hover{ background:rgba(255,255,255,.04) !important; color:var(--text) !important; }
[aria-selected="true"][data-baseweb="tab"]{
    background:var(--accent-soft) !important; color:#7FE9DC !important;
}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"]{ display:none !important; }

/* ---------- form controls ---------- */
[data-baseweb="input"], [data-baseweb="base-input"],
[data-baseweb="select"] > div, [data-baseweb="textarea"]{
    background:var(--surface-2) !important; border-color:var(--line) !important;
    border-radius:8px !important; color:var(--text) !important;
}
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within{
    border-color:rgba(45,212,191,.5) !important;
}
[data-baseweb="tag"]{
    background:var(--accent-soft) !important; border:1px solid rgba(45,212,191,.3) !important;
    border-radius:5px !important;
}
[data-baseweb="tag"] span{ color:#A7F3E8 !important; font-size:10.5px !important; }
[data-testid="stWidgetLabel"] p{
    font-size:10.5px !important; font-weight:600 !important; color:var(--muted) !important;
    letter-spacing:.02em;
}
[data-testid="stSlider"] [role="slider"]{
    border-color:var(--accent) !important; background:var(--bg) !important;
}
[data-testid="stSlider"] [data-baseweb="slider"] div[role="progressbar"]{ background:var(--accent) !important; }
[data-testid="stToggle"] label span{ background:rgba(255,255,255,.06) !important; }
[data-testid="stCheckbox"] label span{ border-color:var(--line) !important; }

/* radio di area utama: baris padat */
[data-testid="stRadio"] [role="radiogroup"]{ gap:3px; }
[data-testid="stRadio"] [role="radiogroup"] > label{
    padding:3px 7px; border-radius:7px; transition:background .12s ease;
}
[data-testid="stRadio"] [role="radiogroup"] > label:hover{ background:rgba(255,255,255,.03); }
[data-testid="stRadio"] [role="radiogroup"] > label p{ font-size:12px !important; color:var(--text) !important; }

/* Kuesioner VARK: satu pertanyaan dalam kartu fokus. */
div[class*="st-key-ews-card-vark-form"]{ padding:22px 24px 18px; }
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"]{ margin:14px 0 18px; }
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"]{ gap:8px; }
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"] > label{
    padding:11px 13px !important; min-height:0 !important; align-items:flex-start !important;
    border:1px solid var(--line); border-radius:9px; background:rgba(255,255,255,.015);
    transition:background .16s ease, border-color .16s ease, transform .16s ease;
}
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"] > label:hover{
    background:rgba(45,212,191,.055); border-color:rgba(45,212,191,.38); transform:translateX(2px);
}
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked){
    background:rgba(45,212,191,.10); border-color:rgba(45,212,191,.7);
}
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"] > label p{
    font-size:12px !important; line-height:1.45 !important; color:var(--muted) !important;
}
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) p{
    color:var(--text) !important;
}
.ews-quiz-kicker{ color:var(--accent); font-family:var(--mono); font-size:10px; font-weight:700;
    letter-spacing:.12em; margin-bottom:10px; }
.ews-quiz-kicker span{ color:var(--muted); margin:0 5px; }
.ews-quiz-question{ color:var(--text); font-size:17px; font-weight:700; line-height:1.42;
    letter-spacing:-.02em; max-width:720px; }
.ews-quiz-progress-label{ color:var(--muted); font-family:var(--mono); font-size:10px;
    text-align:right; padding-top:7px; }
.ews-quiz-awaiting{ border-left:2px solid var(--accent); background:rgba(45,212,191,.045);
    color:var(--muted); font-size:11.5px; line-height:1.5; margin:16px 0 4px; padding:10px 12px; }
.ews-quiz-awaiting b{ color:var(--text); }

/* ---------- evaluasi model ---------- */
.ews-eval-eyebrow{ color:var(--accent); font-family:var(--mono); font-size:9.5px;
    font-weight:700; letter-spacing:.14em; margin-bottom:8px; }
.ews-eval-model{ color:var(--text); font-size:20px; font-weight:800; letter-spacing:-.035em; line-height:1.2; }
.ews-eval-context{ color:var(--muted); font-size:11px; margin-top:6px; }
.ews-cm-grid{ display:grid; grid-template-columns:1.05fr 1fr 1fr; gap:1px; margin-top:10px;
    overflow:hidden; border:1px solid var(--line); border-radius:9px; background:var(--line); }
.ews-cm-grid > div{ min-height:62px; background:var(--surface-2); padding:8px 7px; }
.ews-cm-corner{ background:var(--surface) !important; }
.ews-cm-axis{ display:flex; align-items:center; justify-content:center; color:var(--muted);
    font-family:var(--mono); font-size:8.5px; line-height:1.25; text-align:center; }
.ews-cm-row-axis{ color:var(--muted); justify-content:flex-start; font-size:9px; }
.ews-cm-cell{ display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
.ews-cm-cell b{ color:var(--text); font-family:var(--mono); font-size:19px; line-height:1; }
.ews-cm-cell small{ color:var(--muted); font-size:8px; line-height:1.2; margin-top:6px; }
.ews-cm-correct{ background:rgba(52,211,153,.075) !important; }
.ews-cm-alert{ background:rgba(251,191,36,.075) !important; }
.ews-cm-miss{ background:rgba(251,113,133,.13) !important; }
.ews-cm-foot{ color:var(--muted); font-size:10px; line-height:1.4; margin-top:9px; }
.ews-cm-foot b{ color:var(--text); font-family:var(--mono); }
.ews-cm-legend{ display:flex; flex-wrap:wrap; gap:14px; color:var(--muted); font-size:10px; margin:10px 2px 16px; }
.ews-cm-legend span{ display:inline-flex; align-items:center; gap:5px; }
.ews-dot{ width:7px; height:7px; display:inline-block; border-radius:50%; }
.ews-dot-good{ background:var(--safe); }
.ews-dot-warn{ background:var(--warn); }
.ews-dot-miss{ background:var(--high); }

/* ---------- buttons ---------- */
.stButton > button, .stDownloadButton > button, [data-testid="stBaseButton-secondary"]{
    border-radius:8px !important; font-weight:600 !important; font-size:12.5px !important;
    border:1px solid var(--line) !important; background:var(--surface-2) !important; color:var(--text) !important;
    transition:border-color .14s ease, color .14s ease, background .14s ease !important;
}
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stBaseButton-secondary"]:hover{
    border-color:rgba(45,212,191,.45) !important; color:#A7F3E8 !important;
}
/* Tombol primary: butuh selector gabungan karena `.stButton > button`
   (0,1,1) lebih spesifik daripada atribut testid saja (0,1,0). */
.stButton > button[kind="primary"],
[data-testid="stBaseButton-primary"]{
    background:var(--accent) !important; border:none !important; color:#04211E !important;
    font-weight:700 !important; border-radius:8px !important;
}
.stButton > button[kind="primary"] p,
.stButton > button[kind="primary"] div,
.stButton > button[kind="primary"] span,
[data-testid="stBaseButton-primary"] p,
[data-testid="stBaseButton-primary"] div,
[data-testid="stBaseButton-primary"] span{ color:#04211E !important; }
.stButton > button[kind="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover{ background:#5EEAD4 !important; color:#04211E !important; }
/* Tombol nonaktif harus terlihat nonaktif, termasuk varian primary. */
.stButton > button:disabled,
.stButton > button:disabled:hover{
    opacity:.4 !important; cursor:not-allowed !important;
    background:var(--accent) !important; color:#04211E !important;
}
.stButton > button:disabled p,
.stButton > button:disabled div,
.stButton > button:disabled span{ color:#04211E !important; }

/* ==========================================================================
   Halaman formulir responden (?form=1)
   Konsep: lembar survei editorial. Latar gelap hangat, judul serif, kartu
   berlapis, opsi berbentuk kartu berhuruf, dan progres bernomor. Semua gaya
   dibatasi body:has(.ews-form-page) agar dashboard/portal tidak berubah.
   ========================================================================== */
body:has(.ews-form-page) .stApp{
    background-color:#07090A !important;
    background-image:
        radial-gradient(820px 460px at 16% -12%, rgba(45,212,191,.13), transparent 64%),
        radial-gradient(640px 420px at 96% 4%, rgba(94,234,212,.045), transparent 60%),
        linear-gradient(180deg, #07090A 0%, #080B0C 48%, #060808 100%) !important;
}
body:has(.ews-form-page) .block-container{
    max-width:980px !important; padding-top:3rem !important; padding-bottom:4.5rem !important;
    margin-left:auto !important; margin-right:auto !important;
}
body:has(.ews-form-page) [data-testid="stHorizontalBlock"]{ gap:14px !important; }

/* --- masthead --- */
.rf-head{ display:flex; align-items:center; justify-content:space-between; gap:20px;
    padding-bottom:18px; margin-bottom:24px; border-bottom:1px solid rgba(255,255,255,.07); }
.rf-brand{ display:flex; align-items:center; gap:14px; min-width:0; }
.rf-mark{ display:grid; place-items:center; width:46px; height:46px; flex:0 0 46px;
    border-radius:14px; background:linear-gradient(145deg,rgba(45,212,191,.20),rgba(45,212,191,.04));
    border:1px solid rgba(94,234,212,.34); color:#8FF1E4; font-family:var(--mono);
    font-size:11px; font-weight:700; letter-spacing:.08em;
    box-shadow:inset 0 1px 0 rgba(255,255,255,.10), 0 10px 26px -18px rgba(45,212,191,.7); }
.rf-brandtext{ display:flex; flex-direction:column; gap:4px; min-width:0; }
.rf-kicker{ font-family:var(--mono); font-size:9px; font-weight:600; letter-spacing:.16em;
    text-transform:uppercase; color:var(--muted); }
.rf-title{ font-size:18px; font-weight:700; letter-spacing:-.025em; line-height:1.15; color:#F2F7F6; }
.rf-headmeta{ display:flex; align-items:center; gap:12px; margin-left:auto; flex:0 0 auto; }
.rf-duration{ font-family:var(--mono); font-size:10px; color:var(--dim); white-space:nowrap; }
.rf-meta{ font-family:var(--mono); font-size:10.5px; color:var(--muted); white-space:nowrap;
    background:rgba(255,255,255,.025); border:1px solid #232C2E; border-radius:999px; padding:6px 12px; }
.rf-meta b{ color:#DCEBE8; font-weight:500; }

/* --- progres bernomor --- */
.rf-steps{ position:relative; display:grid; grid-template-columns:repeat(6,1fr);
    gap:0; margin:0 0 34px; }
.rf-steps-track{ position:absolute; top:13px; left:8.33%; right:8.33%; height:1px;
    overflow:hidden; border-radius:99px; background:#20292B; }
.rf-steps-track i{ display:block; height:100%; border-radius:99px;
    background:linear-gradient(90deg,rgba(94,234,212,.42),var(--accent)); transition:width .3s ease; }
.rf-step{ position:relative; z-index:1; display:flex; flex-direction:column;
    align-items:center; gap:7px; min-width:0; text-align:center; }
.rf-step-node{ display:grid; place-items:center; width:27px; height:27px; border-radius:50%;
    background:#0B1011; border:1px solid #273134; color:#748284;
    font-family:var(--mono); font-size:8.5px; font-weight:600; transition:all .22s ease; }
.rf-step-label{ max-width:100%; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;
    font-family:var(--mono); font-size:8.5px; letter-spacing:.08em; text-transform:uppercase;
    color:#748284; transition:color .22s ease; }
.rf-step.is-done .rf-step-node{ background:#0A1817; border-color:rgba(94,234,212,.32); color:var(--accent); }
.rf-step.is-done .rf-step-label{ color:var(--muted); }
.rf-step.is-active .rf-step-node{ background:var(--accent); border-color:#8FF1E4; color:#03211D;
    box-shadow:0 0 0 5px rgba(45,212,191,.10); }
.rf-step.is-active .rf-step-label{ color:#E8F7F4; font-weight:600; }

/* --- judul langkah --- */
.rf-lead{ margin-bottom:24px; }
.rf-lead .rf-kicker{ display:flex; align-items:center; gap:9px; margin-bottom:12px;
    color:var(--dim); letter-spacing:.13em; }
.rf-lead .rf-kicker b{ color:var(--accent); font-weight:600; }
.rf-lead .rf-kicker i{ display:block; width:22px; height:1px; background:#2A3638; }
.rf-lead h1{ margin:0 0 12px; font-family:'Instrument Serif',Georgia,'Times New Roman',serif;
    font-size:42px; font-weight:400; line-height:1.06; letter-spacing:-.012em;
    color:#F4FAF8; text-wrap:balance; }
.rf-lead p{ max-width:64ch; margin:0; color:var(--muted); font-size:13.5px; line-height:1.7; }

/* --- kartu isian --- */
body:has(.ews-form-page) div[class*="st-key-ews-card-form-"],
body:has(.ews-form-page) div[class*="st-key-ews-card-vark-form"]{
    padding:30px 32px !important; border-radius:18px !important;
    background:linear-gradient(180deg,#12181A 0%,#0D1214 100%) !important;
    border:1px solid #232D2F !important;
    box-shadow:0 30px 70px -48px rgba(0,0,0,.95), inset 0 1px 0 rgba(255,255,255,.035);
}
body:has(.ews-form-page) [data-testid="stMarkdownContainer"] p{ line-height:1.7; }

/* --- label & kontrol --- */
body:has(.ews-form-page) [data-testid="stWidgetLabel"] p{
    font-family:var(--mono) !important; font-size:9px !important; font-weight:500 !important;
    letter-spacing:.10em !important; text-transform:uppercase; color:var(--muted) !important;
}
body:has(.ews-form-page) [data-baseweb="input"],
body:has(.ews-form-page) [data-baseweb="base-input"],
body:has(.ews-form-page) [data-baseweb="select"] > div,
body:has(.ews-form-page) [data-baseweb="textarea"]{
    min-height:46px; background:#0A1012 !important; border-color:#273235 !important;
    border-radius:10px !important; color:var(--text) !important;
}
body:has(.ews-form-page) [data-baseweb="input"] input,
body:has(.ews-form-page) [data-baseweb="select"] span,
body:has(.ews-form-page) [data-baseweb="textarea"] textarea{ font-size:13px; }
body:has(.ews-form-page) [data-baseweb="input"]:focus-within,
body:has(.ews-form-page) [data-baseweb="select"] > div:focus-within,
body:has(.ews-form-page) [data-baseweb="textarea"]:focus-within{
    border-color:rgba(94,234,212,.55) !important;
    box-shadow:0 0 0 3px rgba(45,212,191,.075) !important;
}
body:has(.ews-form-page) [data-testid="stSlider"] [role="slider"]{
    width:15px !important; height:15px !important; background:#08100F !important;
    border:2px solid var(--accent) !important; box-shadow:0 0 0 4px rgba(45,212,191,.09) !important;
}
body:has(.ews-form-page) [data-testid="stSlider"] [data-baseweb="slider"] div[role="progressbar"]{
    background:linear-gradient(90deg,#14B8A6,var(--accent)) !important;
}
body:has(.ews-form-page) [data-testid="stSlider"] [data-testid="stThumbValue"]{
    color:var(--accent) !important; font-family:var(--mono); font-size:11px !important;
}

/* --- pengelompokan field --- */
.rf-group{ display:flex; align-items:baseline; gap:10px; padding-bottom:10px;
    margin:0 0 18px; border-bottom:1px solid rgba(255,255,255,.06); }
.rf-group + *{ margin-top:0; }
.rf-group:not(:first-child){ margin-top:24px; }
.rf-group span{ font-family:var(--mono); font-size:8.5px; color:var(--accent); letter-spacing:.08em; }
.rf-group b{ font-size:10px; font-weight:600; letter-spacing:.12em; text-transform:uppercase; color:#DDE9E7; }
.rf-group i{ margin-left:auto; font-style:normal; font-size:10px; color:var(--dim); white-space:nowrap; }
.rf-note{ margin:16px 0 0; padding-top:13px; border-top:1px solid rgba(255,255,255,.06);
    font-size:10.5px; line-height:1.6; color:var(--dim); }

/* --- kartu persetujuan --- */
.rf-facts{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:10px; margin-bottom:26px; }
.rf-facts > div{ padding:12px 14px; border-radius:12px;
    background:rgba(255,255,255,.025); border:1px solid rgba(255,255,255,.065); }
.rf-facts span{ display:block; margin-bottom:4px; font-family:var(--mono); font-size:8px;
    letter-spacing:.12em; text-transform:uppercase; color:var(--dim); }
.rf-facts b{ color:#E4EFEC; font-size:12px; font-weight:600; }
.rf-facts-side{ grid-template-columns:1fr; gap:8px; margin-bottom:18px; }
.rf-facts-side > div{ padding:10px 12px; }
.rf-side-title{ margin:0 0 8px; font-size:10px; font-weight:600; letter-spacing:.12em;
    text-transform:uppercase; color:var(--muted); }
.rf-copy h3{ margin:0 0 8px; font-size:10px; font-weight:600; letter-spacing:.12em;
    text-transform:uppercase; color:var(--muted); }
.rf-copy p{ margin:0 0 24px; max-width:64ch; color:#C3CFCD; font-size:13px; line-height:1.75; }
.rf-list{ display:grid; gap:10px; margin:0; padding:0; list-style:none; }
.rf-list li{ position:relative; padding-left:27px; color:var(--muted); font-size:12.5px; line-height:1.6; }
.rf-list li::before{ position:absolute; left:0; top:2px; display:grid; place-items:center;
    width:16px; height:16px; content:"✓"; border-radius:50%; color:var(--accent);
    background:rgba(45,212,191,.08); border:1px solid rgba(94,234,212,.22); font-size:8px; }
.rf-list b{ color:#DDE9E7; font-weight:600; }

/* --- opsi radio: kartu berhuruf, tanpa lingkaran bawaan --- */
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"]{
    gap:10px; counter-reset:rfopt; }
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label{
    counter-increment:rfopt; position:relative; box-sizing:border-box;
    width:100%; min-height:0 !important; align-items:center !important;
    padding:15px 52px 15px 58px !important; overflow:hidden;
    border:1px solid #232D2F !important; border-radius:13px !important;
    background:#0E1416 !important;
    transition:background .18s ease, border-color .18s ease, transform .18s ease;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label > div:first-child{
    display:none !important;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label::before{
    content:counter(rfopt, upper-alpha); position:absolute; left:16px; top:50%;
    transform:translateY(-50%); display:grid; place-items:center;
    width:26px; height:26px; border-radius:8px; border:1px solid #2A3538;
    background:rgba(255,255,255,.035); color:var(--dim);
    font-family:var(--mono); font-size:9.5px; font-weight:600;
    transition:all .18s ease;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label::after{
    content:""; position:absolute; right:18px; top:50%; width:15px; height:15px;
    transform:translateY(-50%) scale(.72); border-radius:50%;
    border:1px solid #314043; background:transparent;
    transition:all .18s ease;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:hover{
    background:#111A1C !important; border-color:rgba(94,234,212,.28) !important;
    transform:translateY(-1px);
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked){
    background:linear-gradient(90deg,rgba(45,212,191,.11),rgba(45,212,191,.035)) !important;
    border-color:rgba(94,234,212,.55) !important;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked)::before{
    background:var(--accent); border-color:#9AF4E8; color:#03211D;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked)::after{
    background:var(--accent); border-color:var(--accent); transform:translateY(-50%) scale(1);
    box-shadow:inset 0 0 0 3px #0E1416;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:has(input:focus-visible){
    outline:none !important; box-shadow:0 0 0 2px rgba(94,234,212,.60);
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label p{
    font-size:13px !important; line-height:1.55 !important; color:#AEBCBA !important;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) p{
    color:#F0FAF7 !important; font-weight:500 !important;
}
body:has(.ews-form-page) div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"]{ margin:4px 0 2px; }
body:has(.ews-form-page) div[class*="st-key-rf_aktivitas"] [role="radiogroup"]{
    display:grid; grid-template-columns:1fr 1fr; gap:10px;
}
body:has(.ews-form-page) div[class*="st-key-rf_aktivitas"] [role="radiogroup"] > label{
    height:100%; min-height:58px !important;
}

/* --- kuis VARK --- */
.rf-qhead{ display:flex; align-items:center; gap:18px; margin:0 0 20px; }
.rf-qprog{ flex:1; height:3px; overflow:hidden; border-radius:99px; background:#20292B; }
.rf-qprog > span{ display:block; height:100%; border-radius:99px;
    background:linear-gradient(90deg,#14B8A6,#5EEAD4); transition:width .3s ease; }
.rf-qcount{ flex:0 0 auto; font-family:var(--mono); font-size:10px; color:var(--dim); white-space:nowrap; }
.rf-qcount b{ color:#E7F4F1; font-weight:600; }
.rf-qcount span{ display:block; margin-top:3px; text-align:right; color:#4E5B5C; font-size:8.5px; }
.rf-qno{ float:right; margin:-6px -4px 0 16px; font-family:'Instrument Serif',Georgia,serif;
    font-size:54px; line-height:.8; color:rgba(94,234,212,.13); }
.rf-qkicker{ margin:0 0 10px; font-family:var(--mono); font-size:8.5px; font-weight:600;
    letter-spacing:.14em; text-transform:uppercase; color:var(--accent); }
.rf-question{ max-width:680px; margin:0 0 20px; font-family:'Instrument Serif',Georgia,serif;
    font-size:26px; font-weight:400; line-height:1.25; letter-spacing:-.005em; color:#F1FAF7; }

/* --- checkbox --- */
body:has(.ews-form-page) [data-testid="stCheckbox"]{
    margin-top:14px; padding:13px 16px; border-radius:12px; width:100%;
    background:rgba(255,255,255,.025); border:1px solid rgba(255,255,255,.07);
    transition:background .18s ease, border-color .18s ease;
}
body:has(.ews-form-page) [data-testid="stElementContainer"]:has(> [data-testid="stCheckbox"]){
    width:100% !important; max-width:100% !important;
}
body:has(.ews-form-page) [data-testid="stCheckbox"] label{ width:100%; }
body:has(.ews-form-page) [data-testid="stCheckbox"]:has(input:checked){
    background:rgba(45,212,191,.055); border-color:rgba(94,234,212,.24);
}
body:has(.ews-form-page) [data-testid="stCheckbox"] [data-testid="stWidgetLabel"] p{
    font-family:'Plus Jakarta Sans',sans-serif !important; font-size:12.5px !important;
    font-weight:500 !important; letter-spacing:0 !important; text-transform:none !important;
    color:#C8D5D2 !important;
}
body:has(.ews-form-page) [data-testid="stCheckbox"] label > span:first-child{
    border-radius:5px !important; border-color:#364548 !important;
}
body:has(.ews-form-page) iframe{ border-radius:12px !important; }

/* --- tombol navigasi --- */
body:has(.ews-form-page) .stButton{ margin-top:10px; }
body:has(.ews-form-page) .stButton > button{
    min-height:48px; border-radius:12px !important; font-size:12.5px !important;
    font-weight:600 !important; letter-spacing:.01em;
    transition:transform .16s ease, border-color .16s ease, background .16s ease, box-shadow .16s ease;
}
body:has(.ews-form-page) .stButton > button:not([kind="primary"]){
    background:#10171A !important; border:1px solid #2A3639 !important; color:#D6E4E1 !important;
}
body:has(.ews-form-page) .stButton > button[kind="primary"]{
    background:linear-gradient(135deg,#5EEAD4 0%,#2DD4BF 58%,#14B8A6 100%) !important;
    border:1px solid rgba(167,243,232,.55) !important; color:#04211E !important;
    box-shadow:0 16px 30px -20px rgba(45,212,191,.65), inset 0 1px 0 rgba(255,255,255,.32) !important;
}
body:has(.ews-form-page) .stButton > button:not(:disabled):hover{ transform:translateY(-1px); }
body:has(.ews-form-page) .stButton > button[kind="primary"]:not(:disabled):hover{
    background:linear-gradient(135deg,#7DF0E0 0%,#3ADCC9 58%,#18C4B2 100%) !important;
    box-shadow:0 18px 34px -18px rgba(45,212,191,.7), inset 0 1px 0 rgba(255,255,255,.4) !important;
}
body:has(.ews-form-page) .stButton > button:not(:disabled):active{ transform:scale(.986); }
body:has(.ews-form-page) .stButton > button:focus-visible{
    outline:2px solid rgba(143,241,228,.9); outline-offset:2px;
}
body:has(.ews-form-page) .stButton > button:disabled{
    opacity:.55 !important; box-shadow:none !important; transform:none !important;
}
body:has(.ews-form-page) .stButton > button[kind="primary"]:disabled{
    background:#153B39 !important; border:1px solid #23524F !important;
    color:#8FB5B1 !important; opacity:1 !important;
}
body:has(.ews-form-page) .stButton > button[kind="primary"]:disabled p,
body:has(.ews-form-page) .stButton > button[kind="primary"]:disabled div,
body:has(.ews-form-page) .stButton > button[kind="primary"]:disabled span{
    color:#8FB5B1 !important;
}
body:has(.ews-form-page) [data-testid="stCaptionContainer"] p{
    color:var(--dim) !important; font-size:10.5px !important;
}
body:has(.ews-form-page) [data-testid="stAlert"]{ border-radius:12px; }

/* --- metrik lokasi --- */
body:has(.ews-form-page) [data-testid="stMetric"]{
    padding:14px 15px; border-radius:12px; background:#0B1113;
    border:1px solid #232D2F;
}
body:has(.ews-form-page) [data-testid="stMetricLabel"] p{
    font-family:var(--mono) !important; font-size:8px !important; letter-spacing:.12em;
    text-transform:uppercase; color:var(--dim) !important;
}
body:has(.ews-form-page) [data-testid="stMetricValue"]{
    font-family:var(--mono) !important; font-size:20px !important; color:#E7F2EF !important;
}

/* --- ringkasan sebelum kirim --- */
.rf-review-head{ display:flex; align-items:center; justify-content:space-between; gap:14px;
    margin:0 0 14px; padding-bottom:11px; border-bottom:1px solid rgba(255,255,255,.07); }
.rf-review-head span{ font-size:10px; font-weight:600; letter-spacing:.12em;
    text-transform:uppercase; color:#DDE9E7; }
.rf-review-head b{ font-family:var(--mono); font-size:9px; font-weight:500; color:var(--accent); }
.rf-review{ display:grid; grid-template-columns:1fr 1fr; gap:0 34px; }
.rf-review-row{ display:flex; align-items:baseline; justify-content:space-between; gap:16px;
    padding:12px 0; border-bottom:1px solid rgba(255,255,255,.055); }
.rf-review-row span{ font-family:var(--mono); font-size:8.5px; letter-spacing:.06em;
    text-transform:uppercase; color:var(--dim); }
.rf-review-row b{ color:#DCE8E5; font-size:12px; font-weight:500; text-align:right;
    overflow-wrap:anywhere; }
.rf-review-vark{ display:flex; flex-wrap:wrap; align-items:center; gap:6px 14px;
    margin-top:22px; padding:16px 18px; border-radius:13px;
    background:linear-gradient(100deg,rgba(45,212,191,.10),rgba(45,212,191,.03));
    border:1px solid rgba(94,234,212,.22); }
.rf-review-vark span{ font-family:var(--mono); font-size:8.5px; letter-spacing:.10em;
    text-transform:uppercase; color:var(--muted); }
.rf-review-vark b{ color:#EFFAF7; font-size:15px; font-weight:600; letter-spacing:-.015em; }
.rf-vark-scores{ margin-left:auto; font-family:var(--mono); font-size:10px; color:var(--accent); }

/* --- halaman selesai --- */
.rf-done{ padding:16px 6px 8px; text-align:center; }
.rf-done-seal{ display:grid; place-items:center; width:56px; height:56px; margin:0 auto 20px;
    border-radius:50%; color:#03211D; font-size:22px; font-weight:700;
    background:linear-gradient(145deg,#8FF1E4,#2DD4BF);
    box-shadow:0 0 0 7px rgba(45,212,191,.07), 0 20px 40px -24px rgba(45,212,191,.7); }
.rf-done-kicker{ margin-bottom:12px; color:var(--accent); font-family:var(--mono);
    font-size:9px; font-weight:600; letter-spacing:.16em; text-transform:uppercase; }
.rf-done h2{ margin:0 auto 12px; max-width:18ch; font-family:'Instrument Serif',Georgia,serif;
    font-size:40px; font-weight:400; line-height:1.1; letter-spacing:-.012em; color:#F4FAF8; }
.rf-done p{ max-width:52ch; margin:0 auto; color:var(--muted); font-size:13px; line-height:1.7; }
.rf-codebox{ display:inline-flex; flex-direction:column; gap:5px; margin:24px 0 20px;
    padding:13px 24px; border-radius:14px; text-align:left;
    background:linear-gradient(180deg,rgba(45,212,191,.11),rgba(45,212,191,.035));
    border:1px solid rgba(94,234,212,.28); }
.rf-codebox span{ font-family:var(--mono); font-size:8px; letter-spacing:.13em;
    text-transform:uppercase; color:var(--muted); }
.rf-code{ color:#8FF1E4; font-family:var(--mono); font-size:23px; font-weight:600;
    letter-spacing:.01em; }
.rf-done .rf-done-note{ margin-top:6px; font-size:11px; color:var(--dim); }

@media (max-width: 700px){
    body:has(.ews-form-page) .block-container{
        padding-top:2.2rem !important; padding-bottom:3rem !important;
    }
    body:has(.ews-form-page) [data-testid="stHorizontalBlock"]{ gap:10px !important; }
    .rf-head{ gap:12px; padding-bottom:14px; margin-bottom:20px; }
    .rf-mark{ width:40px; height:40px; flex-basis:40px; border-radius:12px; font-size:10px; }
    .rf-brand{ gap:10px; }
    .rf-brandtext{ gap:3px; }
    .rf-kicker{ font-size:7.5px; letter-spacing:.11em; }
    .rf-title{ font-size:15px; }
    .rf-headmeta{ gap:0; }
    .rf-duration{ display:none; }
    .rf-meta{ padding:5px 9px; font-size:9px; }
    .rf-steps{ margin-bottom:26px; }
    .rf-steps-track{ top:11px; }
    .rf-step{ gap:6px; }
    .rf-step-node{ width:23px; height:23px; font-size:8px; }
    .rf-step-label{ font-size:8px; letter-spacing:0; }
    .rf-lead{ margin-bottom:20px; }
    .rf-lead .rf-kicker{ margin-bottom:10px; font-size:8px; }
    .rf-lead h1{ margin-bottom:9px; font-size:32px; }
    .rf-lead p{ font-size:12.5px; line-height:1.65; }
    body:has(.ews-form-page) div[class*="st-key-ews-card-form-"],
    body:has(.ews-form-page) div[class*="st-key-ews-card-vark-form"]{
        padding:22px 18px !important; border-radius:16px !important;
    }
    .rf-facts{ gap:7px; margin-bottom:22px; }
    .rf-facts > div{ padding:10px 11px; }
    .rf-facts span{ font-size:7px; }
    .rf-facts b{ font-size:10.5px; line-height:1.3; display:block; }
    .rf-copy p{ margin-bottom:20px; font-size:12.5px; }
    .rf-list li{ font-size:12px; }
    .rf-group{ margin-bottom:15px; }
    .rf-group i{ display:none; }
    body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label{
        padding:14px 44px 14px 52px !important;
    }
    body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label::before{
        left:14px; width:24px; height:24px;
    }
    body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label::after{
        right:15px;
    }
    body:has(.ews-form-page) div[class*="st-key-rf_aktivitas"] [role="radiogroup"]{
        grid-template-columns:1fr;
    }
    .rf-qno{ display:none; }
    .rf-question{ font-size:22px; }
    .rf-review{ grid-template-columns:1fr; }
    .rf-vark-scores{ margin-left:0; }
    .rf-done h2{ font-size:32px; }
    .rf-code{ font-size:20px; }
    .rf-codebox{ padding:12px 18px; }
}

@media (prefers-reduced-motion: reduce){
    body:has(.ews-form-page) *{ transition:none !important; transform:none !important; }
}

/* ---------- expander, table, progress ---------- */
[data-testid="stExpander"]{
    border:1px solid var(--line) !important; border-radius:10px !important; background:var(--surface);
}
[data-testid="stExpander"] summary{ font-weight:600; font-size:12.5px; }
[data-testid="stExpander"] summary:hover{ color:#A7F3E8; }
[data-testid="stDataFrame"]{
    border:1px solid var(--line); border-radius:10px; overflow:hidden;
}
[data-testid="stDataFrame"] *{ font-family:'Plus Jakarta Sans', sans-serif; }
div[data-testid="stProgress"] div[role="progressbar"] > div{
    background:linear-gradient(90deg,var(--accent),#5EEAD4);
}
[data-testid="stCaptionContainer"] p{ color:var(--muted) !important; font-size:11.5px; }
[data-testid="stAlert"]{ border-radius:10px; border:1px solid var(--line); }

/* ---------- peta (streamlit-folium) ---------- */
[data-testid="stCustomComponentV1"] iframe{
    border-radius:10px; border:1px solid var(--line); background:#0B0D11;
}

/* ---------- mono: jangan ikut tertimpa override tipografi ---------- */
.ews-kpi-value, .ews-kpi-delta, .ews-chip, .ews-live,
.ews-panel-meta, .ews-pill, .ews-badge, .ews-step-num,
.ews-callout b, .ews-section small{
    font-family:var(--mono) !important;
}

/* ---------- paksa tipografi design system ----------
   Streamlit menetapkan "Source Sans" pada elemen teks di dalam .stApp.
   Aturan ini mengembalikannya ke Plus Jakarta Sans; angka mono di atas
   memakai !important agar tetap JetBrains Mono. */
.stApp p, .stApp li, .stApp label, .stApp button,
.stApp input, .stApp textarea, .stApp select, .stApp summary,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stWidgetLabel"],
.stApp [data-baseweb="tab"],
.stApp [data-baseweb="select"] div,
.stApp [data-baseweb="input"] div,
.stApp [data-testid="stExpander"] summary{
    font-family:'Plus Jakarta Sans','Segoe UI',system-ui,sans-serif;
}

/* ---------- scrollbar ---------- */
::-webkit-scrollbar{ width:9px; height:9px; }
::-webkit-scrollbar-track{ background:transparent; }
::-webkit-scrollbar-thumb{ background:#242A32; border-radius:6px; border:2px solid var(--bg); }
::-webkit-scrollbar-thumb:hover{ background:#323A44; }

/* ---------- KPI rail responsif ----------
   Di layar sempit 6 kolom membuat label terpotong. Ubah baris KPI menjadi
   grid 3 kolom (<=1150px) lalu 2 kolom (<=640px). Selector :has() hanya
   mengenai baris yang benar-benar berisi kartu KPI. */
@media (max-width: 1150px){
    [data-testid="stHorizontalBlock"]:has(.ews-kpi){
        display:grid !important;
        grid-template-columns:repeat(3, minmax(0, 1fr)) !important;
        gap:10px !important;
        align-items:stretch;
    }
    [data-testid="stHorizontalBlock"]:has(.ews-kpi) > [data-testid="stColumn"]{
        width:auto !important; flex:none !important; min-width:0 !important;
    }
}
@media (max-width: 640px){
    [data-testid="stHorizontalBlock"]:has(.ews-kpi){
        grid-template-columns:repeat(2, minmax(0, 1fr)) !important;
    }
}

@media (max-width: 900px){
    .block-container{ padding-top:1.2rem; }
    .ews-topbar{ flex-direction:column; align-items:flex-start; gap:10px; }
    .ews-topbar-right{ justify-content:flex-start; }
    div[class*="st-key-ews-card-vark-form"]{ padding:18px 16px 14px; }
    .ews-quiz-question{ font-size:15px; }
    .ews-quiz-progress-label{ padding-top:6px; }
    .ews-eval-model{ font-size:17px; }
    .ews-cm-grid > div{ min-height:56px; padding:7px 5px; }
    .ews-cm-cell b{ font-size:16px; }
    .ews-cm-cell small{ font-size:7px; }
}
</style>
"""

LIGHT_CSS = """
<style>
/* Tema terang: token yang sama, kontras lebih tinggi untuk keterbacaan. */
:root{
    --bg:#F3F7F7;
    --surface:#FFFFFF;
    --surface-2:#EDF3F3;
    --line:#D5E0E0;
    --line-soft:rgba(15,38,42,.10);
    --text:#172A2E;
    --muted:#52666B;
    --dim:#718287;
    --accent:#087F78;
    --accent-soft:rgba(8,127,120,.11);
    --safe:#087F5B;
    --warn:#A16207;
    --high:#C2415B;
}
.stApp{
    background-color:var(--bg) !important;
    background-image:radial-gradient(110% 60% at 50% -18%, rgba(8,127,120,.09), transparent 62%) !important;
}
header[data-testid="stHeader"]{ background:transparent !important; }
section[data-testid="stSidebar"]{
    background:linear-gradient(180deg,#FFFFFF 0%,#F0F6F5 100%) !important;
    border-right-color:var(--line) !important;
}
section[data-testid="stSidebar"] *{ color:var(--text); }
section[data-testid="stSidebar"] code{
    background:rgba(8,127,120,.08) !important; color:#086B65 !important;
}
section[data-testid="stSidebar"] [role="radiogroup"] > label:hover,
[data-testid="stRadio"] [role="radiogroup"] > label:hover{
    background:rgba(8,127,120,.06) !important; border-color:#A8C9C6 !important;
}
section[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked){
    background:var(--accent-soft) !important; border-color:rgba(8,127,120,.42) !important;
}
section[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) p{
    color:#086B65 !important;
}
.ews-brand-mark,.ews-topbar-mark{
    background:linear-gradient(150deg,#D7F2EE,#B9E4DE) !important;
    border-color:rgba(8,127,120,.28) !important;
}
.ews-brand-title{ color:var(--text) !important; }
.ews-brand-sub,.ews-topbar-kicker{ color:var(--dim) !important; }
.ews-chip{ background:rgba(255,255,255,.62) !important; }
[data-testid="stExpander"], section[data-testid="stSidebar"] [data-testid="stExpander"]{
    background:var(--surface) !important;
}
[data-testid="stRadio"] [role="radiogroup"] > label{ background:rgba(255,255,255,.5); }
div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"] [role="radiogroup"] > label{
    background:var(--surface) !important;
}
.ews-cm-grid{ background:var(--line) !important; }
.ews-cm-grid > div{ background:var(--surface-2) !important; }
.ews-cm-corner{ background:var(--surface) !important; }
.ews-cm-correct{ background:rgba(8,127,91,.10) !important; }
.ews-cm-alert{ background:rgba(161,98,7,.10) !important; }
.ews-cm-miss{ background:rgba(194,65,91,.13) !important; }
.ews-note,.ews-quiz-awaiting{ background:rgba(8,127,120,.06) !important; }
[data-testid="stCaptionContainer"] p{ color:#52666B !important; }
[data-testid="stWidgetLabel"] p{ color:#2E5056 !important; }
[data-baseweb="select"] > div,
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"]{
    background:#FFFFFF !important; border-color:#B7CDCE !important; color:#172A2E !important;
}
[data-baseweb="select"] span, [data-baseweb="select"] input,
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea{
    color:#172A2E !important;
}
[data-baseweb="select"] > div:focus-within, [data-baseweb="input"]:focus-within{
    border-color:#087F78 !important; box-shadow:0 0 0 1px rgba(8,127,120,.12) !important;
}
[data-baseweb="tag"]{
    background:#D8F1EE !important; border-color:#8FCBC4 !important;
}
[data-baseweb="tag"] span, [data-baseweb="tag"] svg{
    color:#086B65 !important; fill:#086B65 !important;
}
[data-testid="stRadio"] [role="radiogroup"] > label p{ color:#3B5B60 !important; }
[data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) p{ color:#173F43 !important; }
[data-testid="stSlider"] [data-baseweb="slider"] div[role="progressbar"]{ background:#087F78 !important; }
[data-testid="stSlider"] [role="slider"]{ border-color:#087F78 !important; background:#FFFFFF !important; }
[data-testid="stMetricLabel"] p{ color:#52666B !important; }
[data-testid="stMetricValue"]{ color:#172A2E !important; }
[data-testid="stDataFrame"]{ border-color:#B7CDCE !important; }
[data-testid="stExpandSidebarButton"]{ background:var(--surface) !important; }
</style>
"""


def inject(mode: str = "dark") -> None:
    """Suntikkan seluruh CSS aplikasi sekali di awal skrip."""
    st.markdown(CSS + (LIGHT_CSS if mode == "light" else ""), unsafe_allow_html=True)
