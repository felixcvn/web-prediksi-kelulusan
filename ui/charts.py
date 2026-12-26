# -*- coding: utf-8 -*-
"""Tema grafik Altair untuk EWS.

Aturan visual (mengikuti referensi dashboard monitoring):
  * latar transparan, tanpa gridline, tanpa domain/ticks, tanpa y-axis;
  * garis tipis 1.5px + area fade ke transparan;
  * sumbu X sparse (maks ~5 label), font mono kecil;
  * legenda dimatikan — legenda dirender manual lewat components.legend().
"""

from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from .theme import DIM, LINE, MUTED, RISK_COLORS, SERIES

SANS = "Archivo"
MONO = "Spline Sans Mono"


def _theme(chart: alt.Chart, height: int = 160) -> alt.Chart:
    return (
        chart.properties(height=height, background="transparent")
        .configure_view(stroke=None)
        .configure_axis(
            grid=False,
            domain=False,
            ticks=False,
            titleColor=DIM,
            titleFont=MONO,
            titleFontSize=9.5,
            titleFontWeight="normal",
            titlePadding=8,
            labelColor=DIM,
            labelFont=MONO,
            labelFontSize=9.5,
            labelPadding=6,
            labelLimit=170,
        )
        .configure_legend(disable=True)
    )


def _empty_chart(height: int = 160, text: str = "Tidak ada data pada filter ini") -> alt.Chart:
    return _theme(
        alt.Chart(pd.DataFrame({"t": [text]}))
        .mark_text(color=DIM, font=SANS, fontSize=11)
        .encode(text=alt.Text("t:N")),
        height,
    )


def render(chart: alt.Chart) -> None:
    """Render Altair tanpa tema bawaan Streamlit (agar config kita dipakai)."""
    try:
        st.altair_chart(chart, width="stretch", theme=None)
    except TypeError:  # Streamlit lama
        st.altair_chart(chart, use_container_width=True, theme=None)


# ---------------------------------------------------------------------------
# Bar horizontal — dipakai untuk distribusi kategori & feature importance
# ---------------------------------------------------------------------------
def hbar(
    df: pd.DataFrame,
    cat: str,
    val: str,
    color: str = SERIES[0],
    color_field: str | None = None,
    color_map: dict | None = None,
    height: int = 220,
    fmt: str = ",.0f",
    x_max: float | None = None,
    label: bool = True,
    sort: str | list | tuple | None = "value",
) -> alt.Chart:
    if df.empty or df[cat].dropna().empty or df[val].dropna().empty:
        return _empty_chart(height)
    base = alt.Chart(df)
    top = x_max if x_max is not None else float(df[val].max() or 1) * 1.16
    # Urutan eksplisit: sort="-x" tidak selalu dihormati pada layered chart.
    # sort="none" mempertahankan urutan baris (penting untuk komponen model).
    if sort == "none":
        order = df[cat].astype(str).tolist()
    elif isinstance(sort, (list, tuple)):
        order = [str(s) for s in sort]
    else:
        order = df.sort_values(val, ascending=False)[cat].astype(str).tolist()
    y = alt.Y(
        f"{cat}:N",
        sort=order,
        title=None,
        axis=alt.Axis(
            labelColor=MUTED,
            labelFont=SANS,
            labelFontSize=10,
            labelLimit=230,
            labelPadding=6,
        ),
    )
    x = alt.X(f"{val}:Q", title=None, axis=None, scale=alt.Scale(domain=[0, top]))
    enc = dict(
        y=y,
        x=x,
        tooltip=[
            alt.Tooltip(f"{cat}:N", title=cat),
            alt.Tooltip(f"{val}:Q", format=fmt, title=val),
        ],
    )
    if color_field and color_map:
        enc["color"] = alt.Color(
            f"{color_field}:N",
            scale=alt.Scale(domain=list(color_map.keys()), range=list(color_map.values())),
            legend=None,
        )
    else:
        enc["color"] = alt.value(color)

    bars = base.mark_bar(cornerRadiusEnd=3, height=9).encode(**enc)
    layers = [bars]
    if label:
        layers.append(
            base.mark_text(
                align="left",
                dx=5,
                fontSize=9.5,
                color=MUTED,
                font=MONO,
            ).encode(y=y, x=x, text=alt.Text(f"{val}:Q", format=fmt))
        )
    return _theme(alt.layer(*layers), height)


# ---------------------------------------------------------------------------
# Bar vertikal — distribusi ringkas / perbandingan model
# ---------------------------------------------------------------------------
def vbar(
    df: pd.DataFrame,
    cat: str,
    val: str,
    color: str = SERIES[0],
    color_field: str | None = None,
    color_map: dict | None = None,
    height: int = 170,
    fmt: str = ",.0f",
    show_labels: bool = True,
) -> alt.Chart:
    if df.empty or df[cat].dropna().empty or df[val].dropna().empty:
        return _empty_chart(height)
    base = alt.Chart(df)
    max_v = float(df[val].max() or 1)
    enc = dict(
        x=alt.X(
            f"{cat}:N",
            sort=None,
            title=None,
            axis=alt.Axis(labelAngle=0, labelFont=SANS, labelFontSize=10),
        ),
        y=alt.Y(
            f"{val}:Q", title=None, axis=None, scale=alt.Scale(domain=[0, max_v * 1.18])
        ),
    )
    if color_field and color_map:
        enc["color"] = alt.Color(
            f"{color_field}:N",
            scale=alt.Scale(domain=list(color_map.keys()), range=list(color_map.values())),
            legend=None,
        )
    else:
        enc["color"] = alt.value(color)

    bars = base.mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        **enc,
        tooltip=[alt.Tooltip(f"{cat}:N", title=cat), alt.Tooltip(f"{val}:Q", format=fmt, title=val)],
    )
    layers = [bars]
    if show_labels:
        text_enc = {k: v for k, v in enc.items() if k != "color"}
        layers.append(
            base.mark_text(dy=-6, fontSize=9.5, color=MUTED, font=MONO).encode(
                **text_enc, text=alt.Text(f"{val}:Q", format=fmt)
            )
        )
    # headroom untuk label sudah diatur lewat domain sumbu Y di atas
    return _theme(alt.layer(*layers), height)


# ---------------------------------------------------------------------------
# Area + line
# ---------------------------------------------------------------------------
def area_line(
    df: pd.DataFrame,
    x: str,
    y: str,
    color: str = SERIES[0],
    height: int = 170,
    fmt: str = ",.0f",
    x_type: str = "Q",
    x_title: str | None = None,
    smooth: bool = True,
) -> alt.Chart:
    base = alt.Chart(df)
    interp = "monotone" if smooth else "linear"
    x_axis = alt.Axis(
        tickCount=5, labelAngle=0, format="~s" if x_type == "Q" else None, title=x_title
    )
    x_enc = alt.X(f"{x}:{x_type}", axis=x_axis, title=x_title)
    tip = [
        alt.Tooltip(f"{x}:{x_type}", title=x, format=".1f" if x_type == "Q" else None),
        alt.Tooltip(f"{y}:Q", title=y, format=fmt),
    ]
    area = base.mark_area(
        interpolate=interp, opacity=0.14, color=color, line=False
    ).encode(x=x_enc, y=alt.Y(f"{y}:Q", title=None, axis=None), tooltip=tip)
    line = base.mark_line(
        interpolate=interp, strokeWidth=1.5, color=color
    ).encode(x=x_enc, y=alt.Y(f"{y}:Q", title=None, axis=None), tooltip=tip)
    return _theme(alt.layer(area, line), height)


def hist(
    series,
    bins: int = 18,
    color: str = SERIES[0],
    height: int = 170,
    x_title: str | None = None,
    fmt: str = ",.0f",
) -> alt.Chart:
    vals = pd.Series(series).dropna().astype(float)
    if vals.empty:
        return _empty_chart(height)
    counts, edges = np.histogram(vals, bins=bins)
    labels = [f"{edges[i]:.0f}–{edges[i + 1]:.0f}" for i in range(len(counts))]
    df = pd.DataFrame({"bin": labels, "n": counts})
    base = alt.Chart(df)
    step = max(1, len(labels) // 6)
    ticks = labels[::step]
    tip = [
        alt.Tooltip("bin:N", title=x_title or "nilai"),
        alt.Tooltip("n:Q", title="jumlah", format=",.0f"),
    ]
    bars = base.mark_bar(
        color=color, opacity=0.78, cornerRadiusTopLeft=2, cornerRadiusTopRight=2
    ).encode(
        x=alt.X(
            "bin:N",
            sort=labels,
            title=x_title,
            axis=alt.Axis(
                labelAngle=0,
                labelFont=SANS,
                labelFontSize=9,
                labelOverlap="greedy",
                values=ticks,
            ),
        ),
        y=alt.Y(
            "n:Q",
            axis=None,
            title=None,
            scale=alt.Scale(domain=[0, max(float(counts.max()), 1.0) * 1.15]),
        ),
        tooltip=tip,
    )
    return _theme(bars, height)


# ---------------------------------------------------------------------------
# Scatter dengan ambang
# ---------------------------------------------------------------------------
def scatter(
    df: pd.DataFrame,
    x: str,
    y: str,
    color_field: str | None = None,
    color_map: dict | None = None,
    color: str = SERIES[0],
    height: int = 190,
    x_title: str | None = None,
    y_title: str | None = None,
    thresholds: list[tuple[float, str]] | None = None,
    tooltip: list | None = None,
) -> alt.Chart:
    base = alt.Chart(df)
    enc = dict(
        x=alt.X(f"{x}:Q", title=x_title, axis=alt.Axis(tickCount=5)),
        y=alt.Y(f"{y}:Q", title=y_title, axis=alt.Axis(tickCount=4)),
    )
    if color_field and color_map:
        enc["color"] = alt.Color(
            f"{color_field}:N",
            scale=alt.Scale(domain=list(color_map.keys()), range=list(color_map.values())),
            legend=None,
        )
    else:
        enc["color"] = alt.value(color)
    if tooltip:
        enc["tooltip"] = tooltip
    elif color_field:
        enc["tooltip"] = [f"{x}:Q", f"{y}:Q", f"{color_field}:N"]

    dots = base.mark_circle(size=26, opacity=0.55).encode(**enc)
    layers = [dots]
    for value, label in thresholds or []:
        rule = (
            alt.Chart(pd.DataFrame({"v": [value]}))
            .mark_rule(strokeDash=[4, 4], strokeWidth=1, color=LINE)
            .encode(x=alt.X("v:Q"))
        )
        text = (
            alt.Chart(pd.DataFrame({"v": [value], "t": [label]}))
            .mark_text(align="left", dx=3, dy=-5, fontSize=9, color=DIM, font=MONO)
            .encode(x=alt.X("v:Q"), y=alt.value(6), text="t:N")
        )
        layers += [rule, text]
    return _theme(alt.layer(*layers), height)


__all__ = ["render", "hbar", "vbar", "area_line", "hist", "scatter", "RISK_COLORS", "SERIES"]
