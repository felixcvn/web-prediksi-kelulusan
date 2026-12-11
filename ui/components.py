# -*- coding: utf-8 -*-
"""Komponen HTML siap pakai untuk EWS (gaya monitoring console).

Semua fungsi di sini hanya menghasilkan markup/CSS class — tidak menyentuh
logika data. Warna diambil dari ui.theme agar konsisten dengan grafik.
"""

from __future__ import annotations

import streamlit as st

from .theme import ACCENT, DIM, MUTED, RISK_COLORS, SERIES


# ---------------------------------------------------------------------------
# Sparkline SVG (inline, tanpa dependensi grafik)
# ---------------------------------------------------------------------------
def _sparkline_svg(values, color: str, width: int = 190, height: int = 30) -> str:
    vals = [float(v) for v in (values or []) if v is not None]
    if len(vals) < 2:
        return ""
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1.0
    n = len(vals)
    pts = []
    for i, v in enumerate(vals):
        x = 1 + i * (width - 2) / (n - 1)
        y = height - 3 - (v - lo) / span * (height - 8)
        pts.append((x, y))
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = (
        f"M{pts[0][0]:.1f},{height - 1} "
        + "L" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        + f" L{pts[-1][0]:.1f},{height - 1} Z"
    )
    uid = f"sp{abs(hash((color, len(vals), round(vals[0], 4), round(vals[-1], 4)))) % 100000}"
    return (
        f'<svg class="spark" viewBox="0 0 {width} {height}" '
        f'preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        f'<defs><linearGradient id="{uid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{color}" stop-opacity=".26"/>'
        f'<stop offset="100%" stop-color="{color}" stop-opacity="0"/>'
        f"</linearGradient></defs>"
        f'<path d="{area}" fill="url(#{uid})"/>'
        f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="1.4" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
        f"</svg>"
    )


# ---------------------------------------------------------------------------
# KPI tile
# ---------------------------------------------------------------------------
def kpi_tile(
    label: str,
    value: str,
    unit: str = "",
    delta: str | None = None,
    delta_kind: str = "neutral",  # good | bad | neutral
    note: str = "",
    spark=None,
    color: str = ACCENT,
) -> None:
    """Kartu KPI padat: label uppercase, angka mono, delta, sparkline."""
    spark_html = _sparkline_svg(spark, color) if spark is not None else ""
    foot = ""
    if delta or note:
        delta_html = (
            f'<span class="ews-kpi-delta {delta_kind}">{delta}</span>' if delta else ""
        )
        foot = f'<div class="ews-kpi-foot">{delta_html}<span>{note}</span></div>'
    unit_html = f'<span class="unit">{unit}</span>' if unit else ""
    st.markdown(
        f"""
        <div class="ews-kpi">
            <div class="ews-kpi-label">
                <span>{label}</span>
                <span class="dot" style="background:{color}"></span>
            </div>
            <div class="ews-kpi-value">{value}{unit_html}</div>
            {foot}
            {spark_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Topbar (pengganti hero besar)
# ---------------------------------------------------------------------------
def topbar(kicker: str, title: str, chips=None, live: str | None = None) -> None:
    """Header ringkas 1 baris: brand di kiri, chip status di kanan."""
    right = ""
    if live:
        right += f'<span class="ews-live"><i></i>{live}</span>'
    for chip in chips or []:
        if isinstance(chip, (tuple, list)):
            label, val = chip
            right += f'<span class="ews-chip">{label} <b>{val}</b></span>'
        else:
            right += f'<span class="ews-chip">{chip}</span>'
    st.markdown(
        f"""
        <div class="ews-topbar">
            <div class="ews-topbar-left">
                <div class="ews-topbar-mark">🎓</div>
                <div>
                    <span class="ews-topbar-kicker">{kicker}</span>
                    <span class="ews-topbar-title">{title}</span>
                </div>
            </div>
            <div class="ews-topbar-right">{right}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Panel & section
# ---------------------------------------------------------------------------
def panel_head(title: str, meta: str | None = None, sub: str | None = None) -> None:
    meta_html = f'<span class="ews-panel-meta">{meta}</span>' if meta else ""
    sub_html = f'<div class="ews-panel-sub">{sub}</div>' if sub else ""
    st.markdown(
        f'<div class="ews-panel-head"><span class="ews-panel-title">{title}</span>{meta_html}</div>{sub_html}',
        unsafe_allow_html=True,
    )


def section(title: str, meta: str | None = None) -> None:
    meta_html = f"<small>{meta}</small>" if meta else ""
    st.markdown(
        f'<div class="ews-section"><span>{title}</span>{meta_html}</div>',
        unsafe_allow_html=True,
    )


def legend(items) -> None:
    """items: [(label, color), ...]"""
    chips = "".join(
        f'<span><i style="background:{color}"></i>{label}</span>' for label, color in items
    )
    st.markdown(f'<div class="ews-legend">{chips}</div>', unsafe_allow_html=True)


def callout(text: str, value: str | None = None, color: str = MUTED) -> None:
    value_html = f" <b>{value}</b>" if value else ""
    st.markdown(
        f'<div class="ews-callout"><span style="color:{color}">●</span>{text}{value_html}</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Badge & pill
# ---------------------------------------------------------------------------
_BADGE = {
    "Safe": ("safe", "🟢", "AMAN"),
    "Warning": ("warning", "🟡", "PERINGATAN"),
    "High Risk": ("risk", "🔴", "HIGH RISK"),
}


def badge_html(status: str) -> str:
    cls, icon, text = _BADGE.get(status, ("safe", "•", status.upper()))
    return f'<span class="ews-badge ews-badge-{cls}">{icon} {text}</span>'


def badge(status: str, text: str | None = None) -> None:
    cls, icon, default = _BADGE.get(status, ("safe", "•", status.upper()))
    st.markdown(
        f'<span class="ews-badge ews-badge-{cls}">{icon} {text or default}</span>',
        unsafe_allow_html=True,
    )


def pill(text: str, tone: str = "") -> str:
    tone_cls = f" {tone}" if tone in {"high", "warn", "safe"} else ""
    return f'<span class="ews-pill{tone_cls}">{text}</span>'


def status_pill(status: str) -> str:
    tone = {"Safe": "safe", "Warning": "warn", "High Risk": "high"}.get(status, "")
    return pill(status, tone)


# ---------------------------------------------------------------------------
# Empty state & step header
# ---------------------------------------------------------------------------
def empty_state(icon: str, title: str, message: str) -> None:
    st.markdown(
        f"""
        <div class="ews-empty">
            <div class="ews-empty-icon">{icon}</div>
            <div class="ews-empty-title">{title}</div>
            <div class="ews-empty-msg">{message}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def step_header(number: int, title: str) -> None:
    st.markdown(
        f'<div class="ews-step"><span class="ews-step-num">{number}</span>'
        f'<span class="ews-step-title">{title}</span></div>',
        unsafe_allow_html=True,
    )


def note(html: str) -> None:
    st.markdown(f'<div class="ews-note">{html}</div>', unsafe_allow_html=True)


__all__ = [
    "kpi_tile",
    "topbar",
    "panel_head",
    "section",
    "legend",
    "callout",
    "badge",
    "badge_html",
    "pill",
    "status_pill",
    "empty_state",
    "step_header",
    "note",
    "SERIES",
    "RISK_COLORS",
    "DIM",
]
