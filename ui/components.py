# -*- coding: utf-8 -*-
"""Komponen HTML siap pakai untuk EWS (gaya monitoring console).

Semua fungsi di sini hanya menghasilkan markup/CSS class — tidak menyentuh
logika data. Warna diambil dari ui.theme agar konsisten dengan grafik.
"""

from __future__ import annotations

import html

import streamlit as st

from .theme import DIM, MUTED, RISK_COLORS, SERIES


# ---------------------------------------------------------------------------
# Measurement strip (signature "lembar pemantauan")
# ---------------------------------------------------------------------------
def _clamp(value: float | None, low: float = 0.0, high: float = 1.0) -> float:
    try:
        return max(low, min(high, float(value)))
    except (TypeError, ValueError):
        return low


def measure_strip(items) -> None:
    """Deretan hasil ukur: nilai mono, pita rentang, dan catatan acuan.

    Setiap item: label, value, unit, tag, fill, marker, foot_l, foot_r.
    `fill` dan `marker` memakai skala 0–1 relatif terhadap lebar pita.
    """
    cells = []
    for item in items:
        fill = _clamp(item.get("fill"))
        marker = _clamp(item.get("marker", fill))
        unit = f'<span class="unit">{html.escape(str(item["unit"]))}</span>' if item.get("unit") else ""
        label = html.escape(str(item.get("label", "")))
        tag = html.escape(str(item.get("tag", "")))
        foot_l = html.escape(str(item.get("foot_l", "")))
        foot_r = html.escape(str(item.get("foot_r", "")))
        cells.append(
            '<div class="ews-measure">'
            f'<div class="ews-measure-top"><span class="ews-measure-label">{label}</span>'
            f'<span class="ews-measure-tag">{tag}</span></div>'
            f'<div class="ews-measure-value">{item.get("value", "")}{unit}</div>'
            f'<div class="ews-measure-track"><span style="width:{fill * 100:.1f}%"></span>'
            f'<i style="left:{marker * 100:.1f}%"></i></div>'
            f'<div class="ews-measure-foot"><span>{foot_l}</span><b>{foot_r}</b></div>'
            "</div>"
        )
    st.markdown(
        '<div class="ews-measure-grid">' + "".join(cells) + "</div>",
        unsafe_allow_html=True,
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
) -> None:
    """Kartu KPI padat: label sentence case, angka mono, delta dan catatan."""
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
            <div class="ews-kpi-label"><span>{label}</span></div>
            <div class="ews-kpi-value">{value}{unit_html}</div>
            {foot}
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
                <div class="ews-topbar-mark">EWS</div>
                <div>
                    <span class="ews-topbar-title">{title}</span>
                    <span class="ews-topbar-kicker">{kicker}</span>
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
    "Safe": ("safe", "Aman"),
    "Warning": ("warning", "Peringatan"),
    "High Risk": ("risk", "High risk"),
}


def badge_html(status: str) -> str:
    cls, text = _BADGE.get(status, ("safe", status))
    return f'<span class="ews-badge ews-badge-{cls}"><i></i>{text}</span>'


def badge(status: str, text: str | None = None) -> None:
    cls, default = _BADGE.get(status, ("safe", status))
    st.markdown(
        f'<span class="ews-badge ews-badge-{cls}"><i></i>{text or default}</span>',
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
    "measure_strip",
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
