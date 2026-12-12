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
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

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

/* Halaman formulir responden: batasi lebar agar baris teks nyaman dibaca.
   Penanda .ews-form-page hanya ada di mode ?form=1. Seluruh gaya di bawah
   diskop ke halaman ini supaya dashboard/portal tidak ikut berubah. */
body:has(.ews-form-page) .block-container{
    max-width:880px !important; padding-top:2.6rem !important;
    margin-left:auto !important; margin-right:auto !important;
}

/* --- header & stepper --- */
.rf-head{ display:flex; align-items:center; justify-content:space-between;
    gap:16px; margin-bottom:22px; }
.rf-brand{ display:flex; align-items:center; gap:13px; }
.rf-mark{ display:grid; place-items:center; width:42px; height:42px; flex:0 0 42px;
    border-radius:12px; background:var(--accent-soft); border:1px solid rgba(45,212,191,.34);
    color:var(--accent); font-family:var(--mono); font-size:11px; font-weight:700;
    letter-spacing:.08em; }
.rf-title{ font-size:16px; font-weight:700; letter-spacing:-.015em; color:var(--text); }
.rf-sub{ font-size:11px; color:var(--muted); margin-top:3px; }
.rf-meta{ font-family:var(--mono); font-size:10.5px; color:var(--muted); white-space:nowrap;
    background:var(--surface); border:1px solid var(--line); border-radius:999px;
    padding:6px 13px; }
.rf-stepper{ display:grid; grid-template-columns:repeat(6,1fr); gap:8px; margin-bottom:30px; }
.rf-seg-bar{ display:block; height:4px; border-radius:99px; background:var(--line);
    transition:background .25s ease; }
.rf-seg.is-done .rf-seg-bar{ background:rgba(45,212,191,.42); }
.rf-seg.is-active .rf-seg-bar{ background:var(--accent); }
.rf-seg-label{ display:block; margin-top:8px; font-family:var(--mono); font-size:9px;
    letter-spacing:.05em; text-transform:uppercase; color:var(--dim); }
.rf-seg.is-active .rf-seg-label{ color:var(--accent); }
.rf-seg.is-done .rf-seg-label{ color:var(--muted); }

/* --- judul langkah --- */
.rf-lead{ margin-bottom:20px; }
.rf-lead h2{ margin:0 0 8px; font-size:24px; font-weight:700; line-height:1.25;
    letter-spacing:-.03em; color:var(--text); text-wrap:balance; }
.rf-lead p{ margin:0; max-width:62ch; font-size:13px; line-height:1.65; color:var(--muted); }

/* --- kartu isian --- */
body:has(.ews-form-page) div[class*="st-key-ews-card-form-"],
body:has(.ews-form-page) div[class*="st-key-ews-card-vark-form"]{
    padding:26px 28px !important; border-radius:14px !important;
    background:var(--surface) !important; border:1px solid var(--line) !important;
}
body:has(.ews-form-page) [data-testid="stWidgetLabel"] p{ font-size:11.5px !important; }
body:has(.ews-form-page) [data-testid="stMarkdownContainer"] p{ line-height:1.7; }

/* --- radio sebagai kartu pilihan (VARK & aktivitas) --- */
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"]{ gap:10px; }
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label{
    width:100%; padding:14px 16px !important; min-height:0 !important; align-items:center !important;
    border:1px solid var(--line); border-radius:12px; background:var(--surface-2);
    transition:background .18s ease, border-color .18s ease, transform .18s ease;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:hover{
    background:var(--accent-soft); border-color:rgba(45,212,191,.45); transform:translateX(2px);
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked){
    background:var(--accent-soft); border-color:var(--accent);
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label p{
    font-size:13px !important; line-height:1.55 !important; color:var(--muted) !important;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) p{
    color:var(--text) !important; font-weight:600 !important;
}
body:has(.ews-form-page) [data-testid="stRadio"] [role="radiogroup"] > label:focus-within{
    outline:2px solid var(--accent); outline-offset:2px;
}
body:has(.ews-form-page) div[class*="st-key-ews-card-vark-form"] [data-testid="stRadio"]{
    margin:18px 0 4px;
}
/* --- progress kuis (bar custom, st.progress tidak dipakai di halaman ini) --- */
.rf-qhead{ display:flex; align-items:center; gap:20px; margin:2px 0 22px; }
.rf-qprog{ flex:1; height:5px; border-radius:99px; background:var(--line); overflow:hidden; }
.rf-qprog > span{ display:block; height:100%; border-radius:99px; background:var(--accent);
    transition:width .3s ease; }
.rf-qhead .ews-quiz-progress-label{ padding-top:0; white-space:nowrap; }
.ews-quiz-progress-label span{ display:block; margin-top:3px; color:var(--dim); font-size:9px; }
body:has(.ews-form-page) [data-testid="stCheckbox"]{
    background:var(--surface-2); border:1px solid var(--line); border-radius:12px;
    padding:13px 16px; margin-top:10px;
}
body:has(.ews-form-page) [data-testid="stCheckbox"] p{ font-size:12.5px; }

/* --- tombol navigasi --- */
body:has(.ews-form-page) .stButton{ margin-top:8px; }
body:has(.ews-form-page) .stButton > button{
    min-height:46px; border-radius:12px; font-size:13px; font-weight:600;
    transition:transform .16s ease, border-color .16s ease, background .16s ease;
}
body:has(.ews-form-page) .stButton > button:not(:disabled):hover{ transform:translateY(-1px); }
body:has(.ews-form-page) .stButton > button:not(:disabled):active{ transform:scale(.985); }
body:has(.ews-form-page) .stButton > button:focus-visible{
    outline:2px solid var(--accent); outline-offset:2px;
}
body:has(.ews-form-page) .stButton > button:disabled{ opacity:.5; }

/* --- checkbox persetujuan/konfirmasi --- */

/* --- ringkasan sebelum kirim --- */
.rf-review{ display:grid; grid-template-columns:1fr 1fr; gap:2px 30px; }
.rf-review-row{ display:flex; align-items:baseline; justify-content:space-between; gap:16px;
    padding:11px 0; border-bottom:1px solid var(--line); }
.rf-review-row span{ color:var(--muted); font-size:11.5px; }
.rf-review-row b{ color:var(--text); font-size:12.5px; font-weight:600; text-align:right; }
.rf-review-vark{ margin-top:22px; padding:16px 18px; border-radius:12px;
    background:var(--accent-soft); border:1px solid rgba(45,212,191,.28);
    display:flex; flex-wrap:wrap; align-items:center; gap:6px 14px; }
.rf-review-vark span{ color:var(--muted); font-size:11px; text-transform:uppercase;
    letter-spacing:.08em; font-family:var(--mono); }
.rf-review-vark b{ color:var(--text); font-size:15px; font-weight:700; letter-spacing:-.015em; }
.rf-vark-scores{ margin-left:auto; font-family:var(--mono); font-size:11px; color:var(--accent); }

/* --- halaman selesai --- */
.rf-done-kicker{ color:var(--accent); font-family:var(--mono); font-size:10px;
    font-weight:700; letter-spacing:.14em; text-transform:uppercase; margin-bottom:12px; }
.rf-done h2{ margin:0 0 10px; font-size:26px; font-weight:700; letter-spacing:-.03em;
    line-height:1.25; color:var(--text); }
.rf-done p{ margin:0; max-width:58ch; color:var(--muted); font-size:13px; line-height:1.65; }
.rf-code{ display:inline-block; margin:20px 0 18px; padding:12px 20px; border-radius:12px;
    background:var(--accent-soft); border:1px solid rgba(45,212,191,.32);
    color:var(--accent); font-family:var(--mono); font-size:24px; font-weight:700;
    letter-spacing:.02em; }
.rf-done .rf-done-note{ font-size:11.5px; color:var(--dim); }

@media (max-width: 700px){
    body:has(.ews-form-page) .block-container{ padding-top:1.6rem !important; }
    .rf-head{ align-items:flex-start; }
    .rf-title{ font-size:14px; }
    .rf-sub{ font-size:10px; }
    .rf-meta{ font-size:9.5px; padding:5px 10px; }
    .rf-stepper{ gap:5px; margin-bottom:24px; }
    .rf-seg-label{ display:none; }
    .rf-lead h2{ font-size:20px; }
    body:has(.ews-form-page) div[class*="st-key-ews-card-form-"],
    body:has(.ews-form-page) div[class*="st-key-ews-card-vark-form"]{
        padding:20px 18px !important;
    }
    .rf-review{ grid-template-columns:1fr; }
    .rf-vark-scores{ margin-left:0; }
    .rf-code{ font-size:20px; }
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
