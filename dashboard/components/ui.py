"""EduPro Analytics — CRIMSON PROTOCOL Design System & Reusable UI Components.

Official Color Variables:
- --color-background:       #080808
- --color-primary:          #DC143C
- --color-secondary:        #8B0000
- --color-accent:           #B51226
- --color-surface:          #171719
- --color-surface-elevated: #202024
- --color-border:           #353035
- --color-text:             #F5F5F5
- --color-muted:            #929292
- --color-highlight:        #E8A0AA
"""

from __future__ import annotations

import html as _html
from typing import List, Sequence, Tuple

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# Official Crimson Protocol Palette
COLOR_BACKGROUND = "#080808"
COLOR_PRIMARY = "#DC143C"
COLOR_SECONDARY = "#8B0000"
COLOR_ACCENT = "#B51226"
COLOR_SURFACE = "#171719"
COLOR_SURFACE_ELEVATED = "#202024"
COLOR_BORDER = "#353035"
COLOR_TEXT = "#F5F5F5"
COLOR_MUTED = "#929292"
COLOR_HIGHLIGHT = "#E8A0AA"

# Backwards-compatible semantic aliases mapped strictly to Crimson Protocol
BG_NAVY = COLOR_BACKGROUND
MAIN_CONTAINER = COLOR_SURFACE
SECONDARY_CONTAINER = COLOR_SURFACE_ELEVATED
CARD_BG = COLOR_SURFACE
BORDER = COLOR_BORDER
TEXT_PRIMARY = COLOR_TEXT
TEXT_SECONDARY = COLOR_MUTED
TEXT_MUTED = COLOR_MUTED
PRIMARY_ACCENT = COLOR_PRIMARY
SUCCESS = COLOR_HIGHLIGHT
WARNING = COLOR_ACCENT
DANGER = COLOR_PRIMARY

SURFACE = COLOR_SURFACE
SURFACE_ALT = COLOR_SURFACE_ELEVATED
BORDER_SUBTLE = COLOR_BORDER
ACCENT_BLUE = COLOR_MUTED
ACCENT_CYAN = COLOR_PRIMARY
ACCENT_SKY = COLOR_HIGHLIGHT
ACCENT_GREEN = COLOR_HIGHLIGHT
ACCENT_EMERALD = COLOR_HIGHLIGHT
ACCENT_YELLOW = COLOR_ACCENT
ACCENT_AMBER = COLOR_ACCENT
ACCENT_ORANGE = COLOR_SECONDARY
ACCENT_RED = COLOR_PRIMARY

# Official 7-Stop Crimson Spectrum Gradient
CRIMSON_GRADIENT: List[str] = [
    "#250008",
    "#4A0014",
    "#75001F",
    "#A5002B",
    "#DC143C",
    "#F04462",
    "#FF8295",
]

# Continuous heatmap scale (0.0 -> 1.0)
CRIMSON_CONTINUOUS_SCALE = [
    [0.0, "#250008"],
    [0.2, "#4A0014"],
    [0.4, "#75001F"],
    [0.6, "#A5002B"],
    [0.8, "#DC143C"],
    [1.0, "#FF8295"],
]

# Diverging scale for correlation heatmaps (preserves negative vs zero vs positive)
CRIMSON_DIVERGING_SCALE = [
    [0.0, "#6E6A6E"],
    [0.25, "#3E3B3E"],
    [0.5, "#171719"],
    [0.75, "#A5002B"],
    [1.0, "#FF8295"],
]

# Centralized Plotly colorway & global template
CHART_COLORS = [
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

CRIMSON_TEMPLATE = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {
        "family": "Inter, Arial, sans-serif",
        "color": "#F5F5F5",
        "size": 12,
    },
    "colorway": [
        "#4A0014",
        "#75001F",
        "#A5002B",
        "#DC143C",
        "#F04462",
        "#FF8295",
    ],
}

pio.templates["crimson_protocol"] = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=CRIMSON_TEMPLATE["font"],
        colorway=CRIMSON_TEMPLATE["colorway"],
        hoverlabel=dict(
            bgcolor="#171719",
            bordercolor="#353035",
            font=dict(color="#F5F5F5", family="Inter, Arial, sans-serif", size=12),
        ),
        xaxis=dict(
            showgrid=False,
            linecolor="#353035",
            zerolinecolor="#353035",
            tickfont=dict(color="#F5F5F5", size=12),
            title_font=dict(color="#929292", size=12),
        ),
        yaxis=dict(
            gridcolor="#353035",
            linecolor="#353035",
            zerolinecolor="#353035",
            tickfont=dict(color="#F5F5F5", size=12),
            title_font=dict(color="#929292", size=12),
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            borderwidth=0,
            font=dict(color="#929292", size=12),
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
    max_idx = len(CRIMSON_GRADIENT) - 1
    return [CRIMSON_GRADIENT[max(0, min(max_idx, int(round((v - lo) / span * max_idx))))] for v in vals]


def _render_html(markup: str) -> None:
    """Render trusted local HTML without CommonMark 4-space code-block bugs."""
    compact = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(compact, unsafe_allow_html=True)


def inject_theme() -> None:
    """Apply the Crimson Protocol CSS variables, dark industrial surfaces, and responsive grid."""
    st.markdown(
        f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

            :root {{
                --color-background: {COLOR_BACKGROUND};
                --color-primary: {COLOR_PRIMARY};
                --color-secondary: {COLOR_SECONDARY};
                --color-accent: {COLOR_ACCENT};
                --color-surface: {COLOR_SURFACE};
                --color-surface-elevated: {COLOR_SURFACE_ELEVATED};
                --color-border: {COLOR_BORDER};
                --color-text: {COLOR_TEXT};
                --color-muted: {COLOR_MUTED};
                --color-highlight: {COLOR_HIGHLIGHT};
            }}

            html, body, .stApp, [class*="css"] {{
                font-family: 'Inter', Arial, sans-serif;
                font-size: 14px;
                font-weight: 400;
                line-height: 1.45;
                color: var(--color-text);
            }}

            /* Obsidian background with subtle dark crimson radial ambient light */
            .stApp {{
                background-color: var(--color-background);
                background-image:
                    radial-gradient(ellipse 40% 30% at 8% 6%, rgba(139, 0, 0, 0.14) 0%, transparent 65%),
                    radial-gradient(ellipse 38% 30% at 92% 94%, rgba(220, 20, 60, 0.08) 0%, transparent 70%);
                background-attachment: fixed;
                overflow-x: hidden;
            }}

            /* Dark industrial sidebar */
            section[data-testid="stSidebar"] {{
                background-color: #0e0e10;
                border-right: 1px solid var(--color-border);
            }}
            section[data-testid="stSidebar"] label,
            section[data-testid="stSidebar"] p,
            section[data-testid="stSidebar"] span,
            section[data-testid="stSidebar"] h1,
            section[data-testid="stSidebar"] h2,
            section[data-testid="stSidebar"] h3,
            section[data-testid="stSidebar"] h4 {{
                color: var(--color-muted);
            }}
            section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {{
                border-radius: 6px;
                padding: 5px 10px;
                margin-bottom: 2px;
                border: 1px solid transparent;
                transition: border-color 0.18s ease, background-color 0.18s ease;
            }}
            section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:hover {{
                background-color: rgba(220, 20, 60, 0.10);
                border-color: rgba(220, 20, 60, 0.30);
            }}
            section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:has(input:checked) {{
                background-color: var(--color-primary);
                border-color: var(--color-primary);
                box-shadow: 0 0 10px rgba(220, 20, 60, 0.28);
            }}
            section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:has(input:checked) p,
            section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:has(input:checked) span {{
                color: var(--color-text) !important;
                font-weight: 600;
            }}

            .block-container {{
                padding: 20px 20px 28px 20px;
                max-width: 1920px;
                width: 100%;
                box-sizing: border-box;
            }}

            /* Typography hierarchy */
            h1, h2, h3 {{
                color: var(--color-text) !important;
                font-family: 'Inter', Arial, sans-serif !important;
            }}
            h1 {{
                font-size: 26px !important;
                font-weight: 600 !important;
                line-height: 1.25 !important;
                letter-spacing: -0.015em !important;
            }}
            h2, h3 {{
                font-size: 18px !important;
                font-weight: 600 !important;
                margin-top: 18px !important;
                margin-bottom: 10px !important;
            }}

            /* Overview Header */
            .overview-header-brand {{
                display: flex;
                align-items: center;
                gap: 12px;
                padding: 2px 0;
            }}
            .overview-menu-icon {{
                width: 34px;
                height: 34px;
                border-radius: 6px;
                background: var(--color-surface);
                border: 1px solid var(--color-border);
                border-top: 2px solid var(--color-primary);
                display: flex;
                align-items: center;
                justify-content: center;
                color: var(--color-primary);
                font-size: 15px;
                flex-shrink: 0;
            }}
            .overview-title {{
                color: var(--color-text);
                font-size: 26px;
                font-weight: 600;
                line-height: 1.2;
                letter-spacing: -0.015em;
                margin: 0;
            }}
            .overview-subtitle {{
                color: var(--color-muted);
                font-size: 12px;
                font-weight: 400;
                margin-top: 2px;
            }}

            /* Secondary Page Header */
            .edupro-hero {{
                background: var(--color-surface);
                border: 1px solid var(--color-border);
                border-left: 3px solid var(--color-primary);
                border-radius: 8px;
                padding: 16px;
                margin-bottom: 20px;
            }}
            .edupro-hero-title {{
                color: var(--color-text);
                font-size: 26px;
                font-weight: 600;
                line-height: 1.2;
                margin: 0;
            }}
            .edupro-hero-sub {{
                color: var(--color-muted);
                font-size: 14px;
                font-weight: 400;
                margin-top: 4px;
            }}

            /* Surface panel */
            .ent-panel {{
                background: var(--color-surface);
                border: 1px solid var(--color-border);
                border-radius: 8px;
                padding: 16px;
                margin-bottom: 12px;
            }}
            .ent-panel-title {{
                color: var(--color-text);
                font-size: 14px;
                font-weight: 500;
                margin: 0 0 12px 0;
                display: flex;
                align-items: center;
                justify-content: space-between;
            }}
            .ent-panel-tag {{
                color: var(--color-highlight);
                font-size: 11px;
                font-weight: 500;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }}

            /* Full-width 5-KPI responsive grid */
            .kpi-grid {{
                display: grid;
                grid-template-columns: repeat(5, minmax(0, 1fr));
                gap: 14px;
                width: 100%;
                margin-bottom: 16px;
                box-sizing: border-box;
            }}
            .compact-kpi {{
                background: var(--color-surface);
                border: 1px solid var(--color-border);
                border-top: 2px solid var(--color-primary);
                border-radius: 8px;
                min-width: 0;
                width: 100%;
                min-height: 120px;
                box-sizing: border-box;
                padding: 16px;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                overflow: hidden;
                transition: border-color 0.18s ease;
            }}
            .compact-kpi:hover {{
                border-color: var(--color-accent);
            }}
            .compact-kpi-label {{
                color: var(--color-muted);
                font-size: 13px;
                font-weight: 500;
                line-height: 1.4;
                white-space: normal;
                overflow-wrap: break-word;
            }}
            .compact-kpi-val {{
                color: var(--color-text);
                font-size: 26px;
                font-weight: 700;
                line-height: 1.2;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
                font-variant-numeric: tabular-nums;
                margin: 4px 0;
            }}
            .compact-kpi-sub {{
                color: var(--color-highlight);
                font-size: 12px;
                font-weight: 400;
                line-height: 1.4;
            }}

            /* Prominent right-column KPI cards */
            .prom-kpi {{
                background: var(--color-surface);
                border: 1px solid var(--color-border);
                border-left: 3px solid var(--color-primary);
                border-radius: 8px;
                padding: 16px;
                margin-bottom: 12px;
            }}
            .prom-kpi-label {{
                color: var(--color-muted);
                font-size: 13px;
                font-weight: 500;
            }}
            .prom-kpi-val {{
                color: var(--color-text);
                font-size: 26px;
                font-weight: 700;
                line-height: 1.2;
                margin-top: 6px;
                font-variant-numeric: tabular-nums;
            }}
            .prom-kpi-sub {{
                color: var(--color-highlight);
                font-size: 12px;
                font-weight: 400;
                margin-top: 4px;
            }}

            /* Category horizontal progress rows */
            .cat-bar-row {{
                margin-bottom: 10px;
            }}
            .cat-bar-row:last-child {{
                margin-bottom: 0;
            }}
            .cat-bar-meta {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                font-size: 12px;
                margin-bottom: 4px;
            }}
            .cat-bar-name {{
                color: var(--color-text);
                font-weight: 400;
            }}
            .cat-bar-stat {{
                color: var(--color-muted);
                font-size: 12px;
            }}
            .cat-bar-track {{
                width: 100%;
                height: 6px;
                background: var(--color-surface-elevated);
                border-radius: 4px;
                overflow: hidden;
            }}
            .cat-bar-fill {{
                height: 100%;
                border-radius: 4px;
            }}

            /* Compact ranked dot list */
            .rank-row {{
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 7px 0;
                border-bottom: 1px solid var(--color-border);
                font-size: 13px;
            }}
            .rank-row:last-child {{
                border-bottom: none;
            }}
            .rank-left {{
                display: flex;
                align-items: center;
                gap: 8px;
                color: var(--color-text);
                font-weight: 400;
            }}
            .rank-dot {{
                width: 8px;
                height: 8px;
                border-radius: 50%;
                flex-shrink: 0;
            }}
            .rank-pct {{
                color: var(--color-muted);
                font-weight: 500;
                font-size: 13px;
            }}

            /* Insight summary items */
            .insight-item {{
                background: var(--color-surface-elevated);
                border: 1px solid var(--color-border);
                border-left: 3px solid var(--ins-accent, var(--color-primary));
                border-radius: 6px;
                padding: 8px 12px;
                margin-bottom: 8px;
                font-size: 12px;
                line-height: 1.4;
                color: var(--color-muted);
            }}
            .insight-item:last-child {{
                margin-bottom: 0;
            }}
            .insight-item strong {{
                color: var(--color-text);
                font-weight: 500;
            }}

            /* Report preview header */
            .report-preview-head {{
                display: flex;
                align-items: center;
                justify-content: space-between;
                margin-bottom: 6px;
            }}
            .report-badge {{
                background: var(--color-primary);
                color: var(--color-text);
                font-size: 11px;
                font-weight: 600;
                padding: 2px 8px;
                border-radius: 4px;
                text-transform: uppercase;
                letter-spacing: 0.04em;
            }}

            /* Sidebar brand */
            .sidebar-brand {{
                padding: 4px 0 12px 0;
                border-bottom: 1px solid var(--color-border);
                margin-bottom: 12px;
            }}
            .sidebar-brand-title {{
                font-size: 18px;
                font-weight: 600;
                color: var(--color-text);
                margin: 0;
            }}
            .sidebar-brand-sub {{
                font-size: 12px;
                color: var(--color-highlight);
                font-weight: 400;
                margin-top: 2px;
            }}

            /* Note banner */
            .note-banner {{
                background: var(--color-surface-elevated);
                border: 1px solid var(--color-border);
                border-left: 3px solid var(--color-highlight);
                border-radius: 6px;
                padding: 10px 14px;
                color: var(--color-muted);
                font-size: 12px;
                line-height: 1.45;
                margin: 12px 0 16px 0;
            }}

            /* Primary buttons (crimson background + white text) */
            div.stButton > button {{
                background-color: var(--color-primary);
                border: 1px solid var(--color-primary);
                color: var(--color-text);
                border-radius: 6px;
                min-height: 36px;
                font-family: 'Inter', Arial, sans-serif;
                font-size: 13px;
                font-weight: 500;
                padding: 6px 12px;
                transition: background-color 0.18s ease, border-color 0.18s ease;
            }}
            div.stButton > button:hover {{
                background-color: var(--color-accent);
                border-color: var(--color-accent);
                color: var(--color-text);
            }}

            /* Secondary download buttons (dark surface + crimson border) */
            div.stDownloadButton > button {{
                background-color: var(--color-surface-elevated);
                border: 1px solid var(--color-primary);
                color: var(--color-text);
                border-radius: 6px;
                min-height: 36px;
                font-family: 'Inter', Arial, sans-serif;
                font-size: 13px;
                font-weight: 500;
                padding: 6px 12px;
                transition: background-color 0.18s ease, border-color 0.18s ease;
            }}
            div.stDownloadButton > button:hover {{
                background-color: rgba(220, 20, 60, 0.18);
                border-color: var(--color-highlight);
                color: var(--color-text);
            }}

            div.stButton > button:focus-visible,
            div.stDownloadButton > button:focus-visible,
            input:focus-visible,
            select:focus-visible {{
                outline: 2px solid var(--color-primary) !important;
                outline-offset: 2px !important;
            }}

            /* Bordered Streamlit containers */
            div[data-testid="stVerticalBlockBorderWrapper"] {{
                background-color: var(--color-surface);
                border: 1px solid var(--color-border);
                border-radius: 8px;
            }}

            div[data-testid="stDataFrame"] {{
                border: 1px solid var(--color-border);
                border-radius: 8px;
                font-size: 13px;
                overflow-x: auto;
            }}

            div[data-testid="stPlotlyChart"] {{
                overflow-x: auto;
            }}

            hr {{
                border-color: var(--color-border);
                margin: 16px 0;
            }}

            /* Responsive Breakpoints */
            @media (max-width: 1400px) {{
                .block-container {{
                    padding: 14px 16px 24px 16px;
                }}
            }}
            @media (max-width: 1200px) {{
                .kpi-grid {{
                    grid-template-columns: repeat(3, minmax(0, 1fr));
                }}
            }}
            @media (max-width: 1024px) {{
                div[data-testid="stHorizontalBlock"] {{
                    flex-wrap: wrap !important;
                    gap: 12px !important;
                }}
                div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {{
                    min-width: calc(50% - 12px) !important;
                    flex: 1 1 calc(50% - 12px) !important;
                }}
            }}
            @media (max-width: 768px) {{
                .block-container {{
                    padding: 12px 10px 20px 10px;
                }}
                .overview-title, .edupro-hero-title {{
                    font-size: 22px;
                }}
                .kpi-grid {{
                    grid-template-columns: repeat(2, minmax(0, 1fr));
                }}
                div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {{
                    min-width: 100% !important;
                    flex: 1 1 100% !important;
                }}
            }}
            @media (max-width: 480px) {{
                .kpi-grid {{
                    grid-template-columns: 1fr;
                }}
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str) -> None:
    """Render a Crimson Protocol page header banner."""
    _render_html(
        f'<div class="edupro-hero">'
        f'<div class="edupro-hero-title">{_html.escape(title)}</div>'
        f'<div class="edupro-hero-sub">{_html.escape(subtitle)}</div>'
        f'</div>'
    )


def render_kpi_card(label: str, value: str, delta: str = "") -> None:
    """Render the unified reusable Crimson Protocol KPI card."""
    delta_html = f'<div class="compact-kpi-sub">{_html.escape(delta)}</div>' if delta else ""
    _render_html(
        f'<div class="compact-kpi">'
        f'<div class="compact-kpi-label">{_html.escape(label)}</div>'
        f'<div class="compact-kpi-val">{_html.escape(value)}</div>'
        f'{delta_html}'
        f'</div>'
    )


def render_compact_kpi_strip(items: List[Tuple[str, str, str, str]]) -> None:
    """Render 5 equal-width Crimson Protocol KPI cards in a full-width responsive grid."""
    cards_html = "".join(
        f'<div class="compact-kpi">'
        f'<div class="compact-kpi-label" title="{_html.escape(label)}">{_html.escape(label)}</div>'
        f'<div class="compact-kpi-val">{_html.escape(value)}</div>'
        f'<div class="compact-kpi-sub">{_html.escape(sub)}</div>'
        f'</div>'
        for label, value, sub, _accent in items
    )
    _render_html(f'<div class="kpi-grid">{cards_html}</div>')


def render_prominent_kpi(label: str, value: str, subtext: str, accent: str = COLOR_PRIMARY) -> None:
    """Render a prominent right-column KPI card."""
    _render_html(
        f'<div class="prom-kpi" style="border-left-color: {accent};">'
        f'<div class="prom-kpi-label">{_html.escape(label)}</div>'
        f'<div class="prom-kpi-val">{_html.escape(value)}</div>'
        f'<div class="prom-kpi-sub">{_html.escape(subtext)}</div>'
        f'</div>'
    )


def render_category_progress_card(rows: List[Tuple[str, int, float, str]], title: str = "Top Course Categories") -> None:
    """Render category enrollment counts, % share, and horizontal progress bars."""
    max_pct = max((r[2] for r in rows), default=1.0) or 1.0
    body_html = "".join(
        f'<div class="cat-bar-row">'
        f'<div class="cat-bar-meta">'
        f'<span class="cat-bar-name">{_html.escape(name)}</span>'
        f'<span class="cat-bar-stat">{count:,} ({pct:.1f}%)</span>'
        f'</div>'
        f'<div class="cat-bar-track">'
        f'<div class="cat-bar-fill" style="width: {min(pct / max_pct * 100, 100):.1f}%; background: {color};"></div>'
        f'</div>'
        f'</div>'
        for name, count, pct, color in rows
    )
    _render_html(
        f'<div class="ent-panel">'
        f'<div class="ent-panel-title"><span>{_html.escape(title)}</span>'
        f'<span class="ent-panel-tag">Share %</span></div>'
        f'{body_html}</div>'
    )


def render_ranked_category_card(rows: List[Tuple[str, float, str]], title: str = "Top Course Categories") -> None:
    """Render a compact ranked category list with colored dot indicators."""
    body_html = "".join(
        f'<div class="rank-row">'
        f'<span class="rank-left">'
        f'<span class="rank-dot" style="background: {color};"></span>'
        f'<span>{_html.escape(name)}</span>'
        f'</span>'
        f'<span class="rank-pct">{pct:.1f}%</span>'
        f'</div>'
        for name, pct, color in rows
    )
    _render_html(
        f'<div class="ent-panel">'
        f'<div class="ent-panel-title"><span>{_html.escape(title)}</span>'
        f'<span class="ent-panel-tag">Ranked</span></div>'
        f'{body_html}</div>'
    )


def render_insight_summary_card(insights: List[Tuple[str, str, str]]) -> None:
    """Render auto-generated analytical insight items."""
    items_html = "".join(
        f'<div class="insight-item" style="--ins-accent: {accent};">'
        f'<strong>{_html.escape(head)}:</strong> {detail}</div>'
        for head, detail, accent in insights
    )
    _render_html(
        f'<div class="ent-panel">'
        f'<div class="ent-panel-title"><span>Insight Summary</span>'
        f'<span class="ent-panel-tag">Calculated</span></div>'
        f'{items_html}</div>'
    )


def render_semicircular_gauge(
    score: float,
    label: str = "Data Quality Score",
    caption: str = "",
) -> go.Figure:
    """Build a Crimson Protocol semicircular Plotly gauge (0–100)."""
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "%", "font": {"size": 28, "color": COLOR_TEXT, "family": "Inter, Arial, sans-serif"}},
            gauge={
                "shape": "angular",
                "axis": {
                    "range": [0, 100],
                    "tickwidth": 1,
                    "tickcolor": COLOR_MUTED,
                    "tickfont": {"color": COLOR_MUTED, "size": 10},
                },
                "bar": {"color": "#DC143C", "thickness": 0.30},
                "bgcolor": "rgba(0,0,0,0)",
                "borderwidth": 1,
                "bordercolor": COLOR_BORDER,
                "steps": [
                    {"range": [0, 35], "color": "#250008"},
                    {"range": [35, 65], "color": "#75001F"},
                    {"range": [65, 85], "color": "#A5002B"},
                    {"range": [85, 100], "color": "rgba(220,20,60,0.45)"},
                ],
                "threshold": {
                    "line": {"color": "#FF8295", "width": 2.5},
                    "thickness": 0.80,
                    "value": score,
                },
            },
        )
    )
    fig.update_layout(
        template="crimson_protocol",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=190,
        margin=dict(l=16, r=16, t=30, b=10),
        title=dict(
            text=label,
            font=dict(size=14, color=COLOR_TEXT, family="Inter, Arial, sans-serif"),
            x=0.5,
            xanchor="center",
            y=0.95,
        ),
        annotations=(
            [
                dict(
                    text=caption,
                    x=0.5,
                    y=0.02,
                    xref="paper",
                    yref="paper",
                    showarrow=False,
                    font=dict(size=10, color=COLOR_MUTED, family="Inter, Arial, sans-serif"),
                )
            ]
            if caption
            else []
        ),
    )
    return fig


def render_note(text: str) -> None:
    """Render a Crimson Protocol analytical caveat banner."""
    _render_html(f'<div class="note-banner">{text}</div>')


def style_plotly(fig: go.Figure, height: int = 350, title: str | None = None) -> go.Figure:
    """Apply consistent dark transparent Crimson Protocol Plotly styling."""
    layout_kwargs = dict(
        template="crimson_protocol",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        font=CRIMSON_TEMPLATE["font"],
        hoverlabel=dict(
            bgcolor="#171719",
            bordercolor="#353035",
            font=dict(color="#F5F5F5", family="Inter, Arial, sans-serif", size=12),
        ),
        margin=dict(l=38, r=20, t=44 if title else 22, b=36),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            borderwidth=0,
            font=dict(color=COLOR_MUTED, size=12),
        ),
        xaxis=dict(
            showgrid=False,
            zerolinecolor=COLOR_BORDER,
            tickfont=dict(size=12, color=COLOR_MUTED),
            title_font=dict(size=12, color=COLOR_TEXT),
        ),
        yaxis=dict(
            gridcolor="#353035",
            zerolinecolor=COLOR_BORDER,
            tickfont=dict(size=12, color=COLOR_MUTED),
            title_font=dict(size=12, color=COLOR_TEXT),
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
            trace.update(marker=dict(line=dict(color="#080808", width=1.5)))
        elif getattr(trace, "type", "") == "scatter" and "lines" in (getattr(trace, "mode", "") or ""):
            trace.update(
                line=dict(width=3),
                marker=dict(size=6, line=dict(color="#FF8295", width=1)),
            )
    return fig
