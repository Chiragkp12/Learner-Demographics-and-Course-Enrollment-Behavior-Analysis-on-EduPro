"""Centralized CRIMSON PROTOCOL chart styling module for Plotly, Matplotlib & Seaborn.

Official 7-Stop Crimson Spectrum Gradient:
  #250008 -> #4A0014 -> #75001F -> #A5002B -> #DC143C -> #F04462 -> #FF8295
"""

from __future__ import annotations

from typing import List, Sequence

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import plotly.graph_objects as go
import plotly.io as pio

# Core tokens
COLOR_BG = "#080808"
COLOR_CARD = "#171719"
COLOR_ELEVATED = "#202024"
COLOR_TEXT = "#F5F5F5"
COLOR_MUTED = "#929292"
COLOR_GRID = "#353035"

CRIMSON_SPECTRUM: List[str] = [
    "#250008",
    "#4A0014",
    "#75001F",
    "#A5002B",
    "#DC143C",
    "#F04462",
    "#FF8295",
]

# Categorical ordered shades (no lavender, purple, cyan, or pastel)
CRIMSON_COLORWAY: List[str] = [
    "#DC143C",
    "#F04462",
    "#A5002B",
    "#FF8295",
    "#75001F",
    "#4A0014",
    "#929292",
    "#B51226",
    "#8B0000",
    "#C85A6A",
    "#6E6A6E",
    "#250008",
]

# Plotly continuous heatmap scale (0.0 -> 1.0)
CRIMSON_CONTINUOUS_SCALE = [
    [0.0, "#250008"],
    [0.2, "#4A0014"],
    [0.4, "#75001F"],
    [0.6, "#A5002B"],
    [0.8, "#DC143C"],
    [1.0, "#FF8295"],
]

# Plotly diverging correlation scale (-1.0 neutral slate -> 0.0 obsidian -> +1.0 crimson)
CRIMSON_DIVERGING_SCALE = [
    [0.0, "#6E6A6E"],
    [0.25, "#3E3B3E"],
    [0.5, "#171719"],
    [0.75, "#A5002B"],
    [1.0, "#FF8295"],
]

# Matplotlib colormaps
CRIMSON_CMAP = LinearSegmentedColormap.from_list("crimson_spectrum", CRIMSON_SPECTRUM)
CRIMSON_DIVERGING_CMAP = LinearSegmentedColormap.from_list(
    "crimson_diverging",
    ["#6E6A6E", "#2C292C", "#171719", "#A5002B", "#DC143C", "#FF8295"],
)

CRIMSON_TEMPLATE_DICT = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {"family": "Inter, Arial, sans-serif", "color": COLOR_TEXT, "size": 12},
    "colorway": ["#4A0014", "#75001F", "#A5002B", "#DC143C", "#F04462", "#FF8295"],
}


def register_crimson_plotly_template() -> None:
    """Register and activate the global default Crimson Protocol Plotly template."""
    pio.templates["crimson_protocol"] = go.layout.Template(
        layout=go.Layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=CRIMSON_TEMPLATE_DICT["font"],
            colorway=CRIMSON_TEMPLATE_DICT["colorway"],
            hoverlabel=dict(
                bgcolor=COLOR_CARD,
                bordercolor=COLOR_GRID,
                font=dict(color=COLOR_TEXT, family="Inter, Arial, sans-serif", size=12),
            ),
            xaxis=dict(
                showgrid=False,
                linecolor=COLOR_GRID,
                zerolinecolor=COLOR_GRID,
                tickfont=dict(color=COLOR_TEXT, size=12),
                title_font=dict(color=COLOR_MUTED, size=12),
            ),
            yaxis=dict(
                gridcolor=COLOR_GRID,
                linecolor=COLOR_GRID,
                zerolinecolor=COLOR_GRID,
                tickfont=dict(color=COLOR_TEXT, size=12),
                title_font=dict(color=COLOR_MUTED, size=12),
            ),
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                borderwidth=0,
                font=dict(color=COLOR_MUTED, size=12),
            ),
        )
    )
    pio.templates.default = "crimson_protocol"


def crimson_bar_colors(values: Sequence[float]) -> List[str]:
    """Map numeric values progressively onto the 7-stop Crimson Spectrum gradient."""
    vals = [float(v) for v in values]
    if not vals:
        return []
    lo, hi = min(vals), max(vals)
    span = hi - lo
    if span <= 0:
        return ["#DC143C"] * len(vals)
    max_idx = len(CRIMSON_SPECTRUM) - 1
    return [
        CRIMSON_SPECTRUM[max(0, min(max_idx, int(round((v - lo) / span * max_idx))))]
        for v in vals
    ]


def apply_crimson_matplotlib() -> None:
    """Configure Matplotlib/Seaborn rcParams globally for dark Crimson Protocol charts."""
    plt.rcParams.update({
        "figure.facecolor": COLOR_CARD,
        "axes.facecolor": COLOR_CARD,
        "savefig.facecolor": COLOR_CARD,
        "savefig.edgecolor": COLOR_CARD,
        "text.color": COLOR_TEXT,
        "axes.labelcolor": COLOR_MUTED,
        "axes.edgecolor": COLOR_GRID,
        "axes.titlecolor": COLOR_TEXT,
        "xtick.color": COLOR_TEXT,
        "ytick.color": COLOR_TEXT,
        "grid.color": COLOR_GRID,
        "grid.alpha": 0.65,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "legend.facecolor": COLOR_ELEVATED,
        "legend.edgecolor": COLOR_GRID,
        "legend.labelcolor": COLOR_TEXT,
        "font.family": "sans-serif",
        "font.sans-serif": ["Inter", "Arial", "DejaVu Sans"],
    })


def apply_crimson_plotly(
    fig: go.Figure,
    height: int = 350,
    title: str | None = None,
) -> go.Figure:
    """Apply unified transparent Crimson Spectrum styling to any Plotly figure."""
    layout_kwargs = dict(
        template="crimson_protocol",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        font=CRIMSON_TEMPLATE_DICT["font"],
        margin=dict(l=38, r=20, t=44 if title else 22, b=36),
        hoverlabel=dict(
            bgcolor=COLOR_CARD,
            bordercolor=COLOR_GRID,
            font=dict(color=COLOR_TEXT, family="Inter, Arial, sans-serif", size=12),
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            borderwidth=0,
            font=dict(color=COLOR_MUTED, size=12),
        ),
        xaxis=dict(
            showgrid=False,
            linecolor=COLOR_GRID,
            zerolinecolor=COLOR_GRID,
            tickfont=dict(size=12, color=COLOR_TEXT),
            title_font=dict(size=12, color=COLOR_MUTED),
        ),
        yaxis=dict(
            gridcolor=COLOR_GRID,
            linecolor=COLOR_GRID,
            zerolinecolor=COLOR_GRID,
            tickfont=dict(size=12, color=COLOR_TEXT),
            title_font=dict(size=12, color=COLOR_MUTED),
        ),
    )
    if title is not None:
        layout_kwargs["title"] = dict(
            text=title,
            font=dict(size=14, color=COLOR_TEXT, family="Inter, Arial, sans-serif"),
            x=0.01,
            xanchor="left",
        )
    fig.update_layout(**layout_kwargs)
    for trace in fig.data:
        if getattr(trace, "type", "") == "pie":
            trace.update(marker=dict(line=dict(color=COLOR_BG, width=1.5)))
        elif getattr(trace, "type", "") == "scatter" and "lines" in (getattr(trace, "mode", "") or ""):
            trace.update(
                line=dict(width=3),
                marker=dict(size=6, line=dict(color="#FF8295", width=1)),
            )
    return fig


register_crimson_plotly_template()
