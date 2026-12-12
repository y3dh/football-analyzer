"""Plotly (interactive) and Matplotlib (static) chart builders, dark themed."""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go

from .scoring import METRIC_LABELS

BG, PANEL, GRID, TEXT, MUTED = "#0B0F17", "#131A26", "#243044", "#E8EDF5", "#8A96AB"
PALETTE = ["#00E08A", "#4DA3FF", "#FFB84D", "#FF5C8A", "#B38BFF", "#5CE1E6"]


def _layout(fig: go.Figure, height: int = 380, **kw) -> go.Figure:
    fig.update_layout(
        height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT, family="Inter, system-ui, sans-serif", size=13),
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(orientation="h", y=-0.15, font=dict(color=MUTED)),
        hoverlabel=dict(bgcolor=PANEL, bordercolor=GRID, font_color=TEXT), **kw)
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID)
    return fig


def radar(rows: pd.DataFrame, metrics: list[str], label_col: str = "label") -> go.Figure:
    """Percentile radar (0-100) for one or more player-season rows."""
    theta = [METRIC_LABELS[m] for m in metrics]
    fig = go.Figure()
    for i, (_, r) in enumerate(rows.iterrows()):
        vals = [float(r[f"pct_{m}"]) if pd.notna(r[f"pct_{m}"]) else 0 for m in metrics]
        c = PALETTE[i % len(PALETTE)]
        fig.add_trace(go.Scatterpolar(
            r=vals + vals[:1], theta=theta + theta[:1], name=r[label_col], fill="toself",
            line=dict(color=c, width=2.5), fillcolor=_rgba(c, .18),
            hovertemplate="%{theta}: %{r:.0f}th pct<extra>" + r[label_col] + "</extra>"))
    fig.update_layout(polar=dict(
        bgcolor="rgba(0,0,0,0)",
        radialaxis=dict(range=[0, 100], gridcolor=GRID, linecolor=GRID, tickfont=dict(color=MUTED, size=10)),
        angularaxis=dict(gridcolor=GRID, linecolor=GRID)))
    return _layout(fig, 430)


def _rgba(hex_c: str, a: float) -> str:
    h = hex_c.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"


def grouped_bars(rows: pd.DataFrame, cols: dict[str, str], label_col: str = "label") -> go.Figure:
    fig = go.Figure()
    for i, (_, r) in enumerate(rows.iterrows()):
        fig.add_bar(name=r[label_col], x=list(cols.values()), y=[r[c] for c in cols],
                    marker_color=PALETTE[i % len(PALETTE)],
                    hovertemplate="%{x}: %{y:.2f}<extra>" + r[label_col] + "</extra>")
    fig.update_layout(barmode="group", bargap=.25)
    return _layout(fig, 360)


def trend(df: pd.DataFrame, y: str, title: str, color_col: str = "player") -> go.Figure:
    fig = go.Figure()
    for i, (name, g) in enumerate(df.sort_values("season").groupby(color_col, sort=False)):
        fig.add_scatter(x=g["season"], y=g[y], name=name, mode="lines+markers",
                        line=dict(color=PALETTE[i % len(PALETTE)], width=3, shape="spline", smoothing=.6),
                        marker=dict(size=8))
    fig.update_layout(title=dict(text=title, font=dict(size=14, color=MUTED)))
    return _layout(fig, 340)


def hbar(df: pd.DataFrame, value: str, label: str, title: str, fmt: str = ".2f") -> go.Figure:
    d = df.iloc[::-1]
    fig = go.Figure(go.Bar(
        x=d[value], y=d[label], orientation="h", text=d[value].map(lambda v: f"{v:{fmt}}"),
        textposition="outside", cliponaxis=False,
        marker=dict(color=d[value], colorscale=[[0, "#1D4E46"], [1, PALETTE[0]]]),
        hovertemplate="%{y}: %{x:" + fmt + "}<extra></extra>"))
    fig.update_layout(title=dict(text=title, font=dict(size=14, color=MUTED)), showlegend=False)
    fig.update_xaxes(showgrid=False, visible=False, range=[0, float(d[value].max()) * 1.15])
    return _layout(fig, 60 + 34 * len(d))


def scatter(df: pd.DataFrame, x: str, y: str, hi: list[str], xl: str, yl: str) -> go.Figure:
    other, sel = df[~df["player"].isin(hi)], df[df["player"].isin(hi)]
    fig = go.Figure()
    fig.add_scatter(x=other[x], y=other[y], mode="markers", name="Peers", text=other["player"],
                    marker=dict(size=10, color="#3A4A66", line=dict(width=1, color=GRID)),
                    hovertemplate="%{text}<br>" + xl + ": %{x:.2f}<br>" + yl + ": %{y:.2f}<extra></extra>")
    if (x, y) == ("xg", "goals"):  # reference line: goals == xG
        hi_v = float(max(df[x].max(), df[y].max())) * 1.1
        fig.add_scatter(x=[0, hi_v], y=[0, hi_v], mode="lines", name="Goals = xG", hoverinfo="skip",
                        line=dict(color=MUTED, dash="dash", width=1))
    fig.add_scatter(x=sel[x], y=sel[y], mode="markers+text", name="Selected", text=sel["player"].str.split().str[-1],
                    customdata=sel["player"],
                    textposition=["top center", "bottom center"] * len(sel), textfont=dict(color=TEXT),
                    marker=dict(size=15, color=PALETTE[0], line=dict(width=2, color=TEXT)),
                    hovertemplate="%{customdata}<br>" + xl + ": %{x:.2f}<br>" + yl + ": %{y:.2f}<extra></extra>")
    fig.update_xaxes(title=xl, range=[0, float(df[x].max()) * 1.15])
    fig.update_yaxes(title=yl)
    return _layout(fig, 420)


def waterfall(bd: pd.DataFrame, score: float) -> go.Figure:
    bd = bd.sort_values("points", ascending=False)
    fig = go.Figure(go.Waterfall(
        x=list(bd["metric"]) + ["Raw score"], y=list(bd["points"]) + [0],
        measure=["relative"] * len(bd) + ["total"],
        increasing=dict(marker=dict(color=PALETTE[0])), totals=dict(marker=dict(color=PALETTE[1])),
        connector=dict(line=dict(color=GRID)), texttemplate="%{y:.1f}", textposition="outside"))
    fig.update_layout(showlegend=False, title=dict(text="Where the score comes from (weight × percentile)",
                                                   font=dict(size=14, color=MUTED)))
    return _layout(fig, 360)


def mpl_distribution(scores: pd.Series, highlight: dict[str, float]) -> plt.Figure:
    """Matplotlib histogram of position-peer scores with selected players marked."""
    fig, ax = plt.subplots(figsize=(7, 3), facecolor=BG)
    ax.set_facecolor(BG)
    ax.hist(scores.dropna(), bins=12, color="#3A4A66", edgecolor=BG)
    for i, (name, v) in enumerate(highlight.items()):
        if pd.notna(v):
            ax.axvline(v, color=PALETTE[i % len(PALETTE)], lw=2.5)
            ax.text(v, ax.get_ylim()[1] * (.95 - .12 * i), f" {name} {v:.0f}",
                    color=PALETTE[i % len(PALETTE)], fontsize=9, va="top")
    ax.set_xlabel("Performance score", color=MUTED)
    ax.set_ylabel("Players", color=MUTED)
    ax.tick_params(colors=MUTED)
    for s in ax.spines.values():
        s.set_color(GRID)
    fig.tight_layout()
    return fig
