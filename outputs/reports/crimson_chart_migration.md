# EduPro Analytics — Crimson Protocol Chart Migration Report

**Date:** 2026-12-25  
**Centralized Theme Module:** `dashboard/components/crimson_theme.py`  
**Official 7-Stop Crimson Spectrum:** `#250008 → #4A0014 → #75001F → #A5002B → #DC143C → #F04462 → #FF8295`

---

## 1. Chart Libraries Identified Across Project

| Library | Where Used | Status |
|---|---|---|
| **Plotly Express (`px.*`) & Graph Objects (`go.*`)** | `dashboard/components/ui.py`, `dashboard/pages/overview_page.py`, `dashboard/pages/views_part1.py`, `dashboard/pages/views_part2.py`, `src/enrollment_analysis.py` | Migrated to `crimson_protocol` global template + transparent backgrounds |
| **Matplotlib (`plt.*`) & Seaborn (`sns.*`)** | `src/demographic_analysis.py`, `src/enrollment_analysis.py`, `src/behavioral_analysis.py`, `src/teacher_analysis.py`, `src/transaction_analysis.py`, `src/statistical_analysis.py` | Migrated to `apply_crimson_matplotlib()`, `CRIMSON_COLORWAY`, `CRIMSON_CMAP`, `CRIMSON_DIVERGING_CMAP`, and regenerated |
| **Altair / Streamlit Native Charts** | None found | N/A |

---

## 2. Source-Code Chart Inventory & Migration Summary

| Source File | Charts Updated | Previous Color Config | New Crimson Protocol Config |
|---|---|---|---|
| `dashboard/components/crimson_theme.py` *(new)* | Global Plotly template, colormaps, bar mapper | None (previously split across files) | `CRIMSON_SPECTRUM`, `CRIMSON_CONTINUOUS_SCALE`, `CRIMSON_DIVERGING_SCALE`, `CRIMSON_CMAP`, `CRIMSON_DIVERGING_CMAP`, `pio.templates["crimson_protocol"]` |
| `dashboard/components/ui.py` | `go.Indicator` (Data Quality Gauge), `style_plotly(...)` | `plotly_dark`, tinted plot bg (`rgba(32,32,36,0.45)`), older colors | Transparent `paper_bgcolor`/`plot_bgcolor`, `#250008→#75001F→#A5002B→#DC143C` gauge steps, `#FF8295` threshold, dark slice dividers (`#080808`), `3px` lines |
| `dashboard/pages/overview_page.py` | `go.Bar` (Monthly Trend), `px.imshow` (Correlation Heatmap), `go.Scatter` (Report Preview Mini-Chart), Category bars/dots | Neutral grey/old hex overrides, tinted mini-chart bg | `crimson_bar_colors(...)`, `CRIMSON_DIVERGING_SCALE`, transparent bg, `#DC143C` `3px` line + `#F04462` markers (`#FF8295` border) |
| `dashboard/pages/views_part1.py` | `go.Figure`, `px.bar`, `px.histogram`, `px.imshow`, `px.pie`, `px.scatter` | Old inline color scales | `CRIMSON_CONTINUOUS_SCALE`, `CHART_COLORS`, dark slice dividers |
| `dashboard/pages/views_part2.py` | `go.Figure`, `px.bar`, `px.histogram`, `px.line`, `px.pie`, `px.scatter` | Old inline color scales | `CRIMSON_CONTINUOUS_SCALE`, `CHART_COLORS`, dark slice dividers |
| `src/demographic_analysis.py` | 5 static PNGs (hist, donut, bar, heatmap, countplot) | `Set2`, `YlGnBu`, `#4C72B0`, `#55A868`, `#66C2A5`, `#DD8452`, `#FC8D62`, white bg | `apply_crimson_matplotlib()`, `CRIMSON_CMAP`, `#DC143C`/`#A5002B`/`#75001F` on `#171719` card surface |
| `src/enrollment_analysis.py` | 11 static PNGs + 2 interactive Plotly HTMLs | `Set2`, `Oranges`, `plotly_white`, `#4C72B0`, `#55A868`, `#66C2A5`, `#8172B3`, `#8DA0CB`, `#C44E52`, `#DD8452`, `#FC8D62` | `apply_crimson_matplotlib()`, `apply_crimson_plotly()`, `CRIMSON_CMAP`, `CRIMSON_COLORWAY` |
| `src/behavioral_analysis.py` | 3 static PNGs (stacked % bars, cohort lineplot) | `Set2`, `#66C2A5`, `#8DA0CB`, `#FC8D62` | `apply_crimson_matplotlib()`, `#75001F`/`#DC143C`/`#FF8295` |
| `src/teacher_analysis.py` | 2 static PNGs (workload bar, experience scatter) | `Set2`, `#4C72B0`, `#DD8452` | `apply_crimson_matplotlib()`, `#75001F`/`#DC143C` |
| `src/transaction_analysis.py` | 1 static PNG (monthly revenue bar+line) | `Set2`, `#55A868`, `#C44E52` | `apply_crimson_matplotlib()`, `#A5002B`/`#FF8295` |
| `src/statistical_analysis.py` | 1 static PNG (3-panel correlation heatmaps) | `coolwarm` on white bg | `apply_crimson_matplotlib()`, `CRIMSON_DIVERGING_CMAP` |

---

## 3. Verification Status

- **Source-code color scan:** Confirmed **0** occurrences of `#d8d8f8`, `#c8a8e8`, `#e888f8`, `#76e5f7`, `#9b7ede`, `#d8b8b8`, `#66c2a5`, `#fc8d62`, `#8da0cb`, `#4c72b0`, `#dd8452`, `#55a868`, `#8172b3`, `#c44e52`, `Set2`, `YlGnBu`, `Oranges`, `coolwarm`, or `plotly_white` across all `.py` files in `dashboard/` and `src/`.
- **Regenerated artifacts:** All `25` static PNG & interactive Plotly HTML charts (plus organized subfolders under `outputs/charts/`), `edupro_analytical_report.pdf`, and `edupro_analytical_report.xlsx` regenerated cleanly with Crimson Protocol styling.
- **Note for live browser:** Restart Streamlit and press **Refresh** (or `Ctrl+F5`) so browser cache drops any previous rendered chart assets.
