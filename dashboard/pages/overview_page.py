"""Three-column Data Overview dashboard matching the enterprise reference layout."""

from __future__ import annotations

from typing import List, Tuple

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from dashboard.components.ui import (
    ACCENT_BLUE,
    ACCENT_CYAN,
    ACCENT_GREEN,
    ACCENT_ORANGE,
    ACCENT_YELLOW,
    CHART_COLORS,
    CRIMSON_DIVERGING_SCALE,
    crimson_bar_colors,
    render_category_progress_card,
    render_compact_kpi_strip,
    render_insight_summary_card,
    render_note,
    render_prominent_kpi,
    render_ranked_category_card,
    render_semicircular_gauge,
    style_plotly,
)
from src.enrollment_analysis import analyze_courses_and_enrollments
from src.report_generator import generate_pdf_bytes


def _compute_data_quality_score(master: pd.DataFrame) -> Tuple[float, str]:
    """Compute a transparent Data Quality Score (%) from real record checks."""
    if master.empty:
        return 0.0, "No records in active filter"
    completeness = float(master.notna().mean().mean() * 100)
    uniqueness = float(master["TransactionID"].nunique() / len(master) * 100)
    price_match = float(((master["Amount"] - master["CoursePrice"]).abs() < 1e-4).mean() * 100)
    rating_bounds = float(
        (
            master["CourseRating"].between(1, 5)
            & master["TeacherRating"].between(1, 5)
        ).mean() * 100
    )
    score = round((completeness + uniqueness + price_match + rating_bounds) / 4.0, 2)
    caption = (
        f"Completeness {completeness:.0f}% · Unique IDs {uniqueness:.0f}% · "
        f"Price Match {price_match:.0f}% · Valid Ratings {rating_bounds:.0f}%"
    )
    return score, caption


def _generate_live_insights(master: pd.DataFrame, enr: dict) -> List[Tuple[str, str, str]]:
    """Auto-generate 5 grounded insights from the active filtered slice."""
    insights: List[Tuple[str, str, str]] = []

    # 1. Most active age group
    ag = master.groupby("AgeGroup").size().sort_values(ascending=False)
    if not ag.empty:
        top_ag = str(ag.index[0]).split(" (")[0]
        pct = ag.iloc[0] / len(master) * 100
        insights.append((
            "Most Active Age Group",
            f"Learners aged <b>{top_ag}</b> generate {int(ag.iloc[0]):,} enrollments ({pct:.1f}%).",
            ACCENT_CYAN,
        ))

    # 2. Gender-wise enrollment observation
    gd = master.groupby("UserGender").size().sort_values(ascending=False)
    if len(gd) >= 2:
        g1, g2 = gd.index[0], gd.index[1]
        insights.append((
            "Gender Balance",
            f"<b>{g1}</b> accounts for {gd.iloc[0] / len(master) * 100:.1f}% vs. <b>{g2}</b> at {gd.iloc[1] / len(master) * 100:.1f}%.",
            ACCENT_BLUE,
        ))
    elif len(gd) == 1:
        insights.append((
            "Gender Scope",
            f"Filtered view contains <b>{gd.index[0]}</b> learners only ({int(gd.iloc[0]):,} enrollments).",
            ACCENT_BLUE,
        ))

    # 3. Most popular course category
    cat = enr["category_summary"].sort_values("Enrollments", ascending=False)
    if not cat.empty:
        top_c = cat.iloc[0]
        insights.append((
            "Top Course Category",
            f"<b>{top_c['CourseCategory']}</b> leads volume with {int(top_c['Enrollments']):,} enrollments ({top_c['TotalRevenue']:,.0f} rev).",
            ACCENT_GREEN,
        ))

    # 4. Most preferred course level
    lvl = master.groupby("CourseLevel").size().sort_values(ascending=False)
    if not lvl.empty:
        insights.append((
            "Preferred Course Level",
            f"<b>{lvl.index[0]}</b> leads with {int(lvl.iloc[0]):,} enrollments ({lvl.iloc[0] / len(master) * 100:.1f}%).",
            ACCENT_YELLOW,
        ))

    # 5. Monthly enrollment observation
    mon = enr["monthly"].sort_values("Enrollments", ascending=False)
    if not mon.empty:
        peak = mon.iloc[0]
        insights.append((
            "Peak Enrollment Month",
            f"<b>{peak['EnrollmentYearMonth']}</b> recorded {int(peak['Enrollments']):,} enrollments ({peak['AvgDailyEnrollments']:.1f}/day).",
            ACCENT_ORANGE,
        ))

    return insights[:5]


def render_data_overview(
    master: pd.DataFrame,
    learners: pd.DataFrame,
    courses: pd.DataFrame,
    teachers: pd.DataFrame,
    total_rows: int = 10000,
) -> None:
    """Render the three-column Data Overview enterprise layout."""
    # --- Header Bar ---
    h_left, h_date, h_refresh, h_settings = st.columns([2.8, 1.35, 0.55, 0.55], vertical_alignment="center")
    with h_left:
        st.markdown(
            '<div class="overview-header-brand">'
            '<div class="overview-menu-icon">☰</div>'
            '<div>'
            '<div class="overview-title">Data Overview</div>'
            '<div class="overview-subtitle">EduPro Learner Intelligence Dashboard</div>'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )
    with h_date:
        if not master.empty:
            d_min = master["TransactionDate"].min().strftime("%b %d, %Y")
            d_max = master["TransactionDate"].max().strftime("%b %d, %Y")
            date_lbl = f"{d_min} — {d_max}"
        else:
            date_lbl = "No matching dates"
        st.markdown(
            f'<div style="background:#171719;border:1px solid #353035;'
            f'border-radius:6px;padding:7px 10px;color:#929292;font-size:12px;text-align:center;">{date_lbl}</div>',
            unsafe_allow_html=True,
        )
    with h_refresh:
        if st.button("Refresh", width="stretch", key="ov_refresh_btn"):
            st.cache_data.clear()
            st.rerun()
    with h_settings:
        with st.popover("Settings", width="stretch"):
            show_corr_vals = st.toggle("Show heatmap values", value=True, key="ov_corr_vals")
            st.caption(f"Scope: **{len(master):,} / {total_rows:,}** enrollments")
            st.caption("Currency & duration units are unspecified in source workbook.")

    st.markdown("<div style='height:0.35rem'></div>", unsafe_allow_html=True)

    if master.empty:
        st.warning("No enrollment records match the active global filters. Please widen your selection in the sidebar.")
        return

    # Shared real calculations
    enr = analyze_courses_and_enrollments(courses, master)
    n_learners = int(master["UserID"].nunique())
    n_enrollments = int(len(master))
    n_courses = int(master["CourseID"].nunique())
    n_teachers = int(master["TeacherID"].nunique())
    u_tx = master.groupby("UserID")["TransactionID"].count()
    n_multi_learners = int((u_tx >= 2).sum())
    avg_enroll = n_enrollments / n_learners if n_learners else 0.0
    median_enroll = float(u_tx.median()) if len(u_tx) else 0.0
    paid_tx = int(master["IsPaidTransaction"].sum())
    paid_pct = paid_tx / n_enrollments * 100 if n_enrollments else 0.0

    # --- Full-Width 5-KPI Grid (prevents narrow card crushing inside col_left) ---
    render_compact_kpi_strip([
        ("Total Learners", f"{n_learners:,}", "Unique UserIDs", "#DC143C"),
        ("Total Enrollments", f"{n_enrollments:,}", "Transactions", "#B51226"),
        ("Total Courses", f"{n_courses:,}", f"{n_teachers:,} teachers", "#929292"),
        ("Learners with 2+ Enrollments", f"{n_multi_learners:,}", f"{n_multi_learners/n_learners*100:.1f}% of learners", "#E8A0AA"),
        ("Avg Enrollments / Learner", f"{avg_enroll:.2f}", f"Median {median_enroll:.1f}", "#DC143C"),
    ])

    # --- Three-Column Enterprise Grid ---
    col_left, col_center, col_right = st.columns([1.42, 1.04, 0.86], gap="medium")

    # =========================================================================
    # LEFT COLUMN: Monthly Bar Chart + Correlation Heatmap
    # =========================================================================
    with col_left:

        # Middle: Monthly Enrollment Bar Chart (distinct colors)
        mon = enr["monthly"].copy()
        mon["MonthLabel"] = pd.to_datetime(mon["EnrollmentYearMonth"] + "-01").dt.strftime("%b")
        fig_bar = go.Figure(
            go.Bar(
                x=mon["MonthLabel"],
                y=mon["Enrollments"],
                marker_color=crimson_bar_colors(mon["Enrollments"]),
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Enrollments: %{y:,}<br>"
                    "Avg/Day: %{customdata[0]:.1f}<br>"
                    "Revenue: %{customdata[1]:,.2f}<extra></extra>"
                ),
                customdata=mon[["AvgDailyEnrollments", "TotalRevenue"]].values,
            )
        )
        fig_bar.update_layout(
            xaxis_title="Month (2025)",
            yaxis_title="Enrollments",
            showlegend=False,
        )
        with st.container(border=True):
            st.plotly_chart(
                style_plotly(fig_bar, height=270, title="Enrollment Trend (Monthly)"),
                width="stretch",
            )

        # Bottom: Meaningful Correlation Heatmap (blue-to-red, NO IDs!)
        corr_cols = {
            "UserAge": "Age",
            "CoursePrice": "Price",
            "CourseRating": "Course Rating",
            "TeacherRating": "Teacher Rating",
            "LearnerEnrollmentCount": "Enroll Freq",
        }
        corr_df = master[list(corr_cols.keys())].rename(columns=corr_cols).corr().round(2)
        fig_corr = px.imshow(
            corr_df,
            text_auto=".2f" if show_corr_vals else False,
            color_continuous_scale=CRIMSON_DIVERGING_SCALE,
            zmin=-1,
            zmax=1,
            aspect="auto",
        )
        fig_corr.update_layout(
            coloraxis_colorbar=dict(title="r", thickness=12, len=0.85),
        )
        with st.container(border=True):
            st.plotly_chart(
                style_plotly(fig_corr, height=255, title="Correlation Analysis (Numeric Variables, No IDs)"),
                width="stretch",
            )

    # =========================================================================
    # CENTER COLUMN: Semicircular Gauge + Category Bars + Insight Summary
    # =========================================================================
    with col_center:
        score, score_caption = _compute_data_quality_score(master)
        with st.container(border=True):
            st.plotly_chart(
                render_semicircular_gauge(
                    score=score,
                    label="Data Quality Score",
                    caption=score_caption,
                ),
                width="stretch",
            )

        cat_sorted = enr["category_summary"].sort_values("Enrollments", ascending=False).head(6)
        cat_bar_rows = [
            (
                str(r["CourseCategory"]),
                int(r["Enrollments"]),
                float(r["Enrollments"] / n_enrollments * 100),
                CHART_COLORS[i % len(CHART_COLORS)],
            )
            for i, (_, r) in enumerate(cat_sorted.iterrows())
        ]
        render_category_progress_card(cat_bar_rows, title="Top Course Categories")

        insights = _generate_live_insights(master, enr)
        render_insight_summary_card(insights)

    # =========================================================================
    # RIGHT COLUMN: Ranked Category List + Report Preview + 2 Prominent KPIs
    # =========================================================================
    with col_right:
        ranked_src = enr["category_summary"].sort_values("Enrollments", ascending=False).head(5)
        ranked_rows = [
            (
                str(r["CourseCategory"]),
                float(r["Enrollments"] / n_enrollments * 100),
                CHART_COLORS[i % len(CHART_COLORS)],
            )
            for i, (_, r) in enumerate(ranked_src.iterrows())
        ]
        render_ranked_category_card(ranked_rows, title="Top Categories Share")

        # Executive Analytics Report Preview Card
        with st.container(border=True):
            st.markdown(
                '<div class="report-preview-head">'
                '<span style="color:#F5F5F5;font-size:14px;font-weight:500;">EduPro Analytics</span>'
                '<span class="report-badge">PDF</span>'
                '</div>'
                '<div style="color:#929292;font-size:12px;margin-bottom:6px;">'
                'Executive Enrollment &amp; Demographics Report'
                '</div>',
                unsafe_allow_html=True,
            )
            # Mini chart preview (actual monthly trend)
            fig_mini = go.Figure(
                go.Scatter(
                    x=mon["MonthLabel"],
                    y=mon["Enrollments"],
                    mode="lines+markers",
                    fill="tozeroy",
                    line=dict(color="#DC143C", width=3),
                    fillcolor="rgba(220, 20, 60, 0.14)",
                    marker=dict(size=5, color="#F04462", line=dict(color="#FF8295", width=1)),
                    hovertemplate="%{x}: %{y:,}<extra></extra>",
                )
            )
            fig_mini.update_layout(
                height=115,
                template="crimson_protocol",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=8, r=8, t=6, b=18),
                xaxis=dict(showgrid=False, tickfont=dict(size=10, color="#929292")),
                yaxis=dict(showgrid=False, showticklabels=False),
            )
            st.plotly_chart(fig_mini, width="stretch")

            filter_note = (
                f"Filtered: {len(master):,} of {total_rows:,} enrollments"
                if len(master) < total_rows
                else f"Full dataset: {len(master):,} enrollments"
            )
            if st.button("Generate Report", width="stretch", key="ov_gen_report"):
                st.session_state["ov_pdf_bytes"] = generate_pdf_bytes(
                    master, learners, courses, teachers, filter_note=filter_note
                )
                st.session_state["ov_pdf_scope"] = filter_note
                st.toast("Executive PDF report generated.")

            pdf_ready = st.session_state.get("ov_pdf_bytes")
            if pdf_ready is not None:
                st.download_button(
                    label="Download Report (PDF)",
                    data=pdf_ready,
                    file_name="edupro_executive_report.pdf",
                    mime="application/pdf",
                    width="stretch",
                    key="ov_dl_report",
                )
            else:
                st.caption("Click **Generate Report** to prepare PDF download.")

        # Bottom: 2 Prominent Metric Cards
        render_prominent_kpi(
            "Avg Course Enrollment / Learner",
            f"{avg_enroll:.2f}",
            f"Median: {median_enroll:.1f} courses per learner",
            accent=ACCENT_CYAN,
        )
        render_prominent_kpi(
            "Paid Course Enrollment %",
            f"{paid_pct:.2f}%",
            f"{paid_tx:,} paid of {n_enrollments:,} total enrollments",
            accent=ACCENT_GREEN,
        )

    render_note(
        "Enrollments do not measure course completion or retention. "
        "All seven 31st-of-month dates in 2025 are absent from the source workbook; "
        "hover over monthly bars to view observed daily run-rates."
    )


if __name__ == "__main__":
    import sys
    from pathlib import Path

    _ROOT = Path(__file__).resolve().parent.parent.parent
    if str(_ROOT) not in sys.path:
        sys.path.insert(0, str(_ROOT))

    from dashboard.components.data_service import (
        apply_global_filters,
        build_derived_snapshots,
        load_processed_tables,
    )
    from dashboard.components.ui import inject_theme

    st.set_page_config(
        page_title="EduPro Analytics — Data Overview",
        page_icon="",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_theme()
    try:
        _tables = load_processed_tables()
        _master_f = apply_global_filters(_tables["master"])
        _learners_f, _courses_f, _teachers_f = build_derived_snapshots(_master_f, _tables)
        render_data_overview(
            _master_f,
            _learners_f,
            _courses_f,
            _teachers_f,
            total_rows=len(_tables["master"]),
        )
    except Exception as _exc:
        st.error(f"Failed to render Data Overview: {_exc}")
        st.exception(_exc)
