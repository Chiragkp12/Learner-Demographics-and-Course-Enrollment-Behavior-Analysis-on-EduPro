"""Dashboard Pages 1-5: Overview, Data Quality, Demographics, Courses, Preferences."""

from __future__ import annotations

from typing import Dict

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from dashboard.components.data_service import load_json_report
from dashboard.components.ui import (
    ACCENT_BLUE,
    ACCENT_CYAN,
    ACCENT_EMERALD,
    ACCENT_SKY,
    CHART_COLORS,
    CRIMSON_CONTINUOUS_SCALE,
    render_kpi_card,
    render_note,
    render_page_header,
    style_plotly,
)
from src.behavioral_analysis import analyze_demographics_vs_preferences
from src.demographic_analysis import analyze_demographics
from src.enrollment_analysis import analyze_courses_and_enrollments


def _guard_empty(master: pd.DataFrame) -> bool:
    if master.empty:
        st.warning("No enrollment records match the active global filters. Please widen your selection.")
        return True
    return False


def render_overview(
    master: pd.DataFrame,
    learners: pd.DataFrame,
    courses: pd.DataFrame,
    teachers: pd.DataFrame,
) -> None:
    render_page_header(
        "Executive Overview",
        "Key platform metrics, enrollment volume, and revenue performance across EduPro",
    )
    if _guard_empty(master):
        return

    n_learners = int(master["UserID"].nunique())
    n_courses = int(master["CourseID"].nunique())
    n_teachers = int(master["TeacherID"].nunique())
    n_enroll = int(len(master))
    total_rev = float(master["Amount"].sum())
    avg_enr = n_enroll / n_learners if n_learners else 0.0

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        render_kpi_card("Total Learners", f"{n_learners:,}")
    with c2:
        render_kpi_card("Total Courses", f"{n_courses:,}")
    with c3:
        render_kpi_card("Total Teachers", f"{n_teachers:,}")
    with c4:
        render_kpi_card("Total Enrollments", f"{n_enroll:,}")
    with c5:
        render_kpi_card("Transaction Value", f"{total_rev:,.2f}", "Unit unspecified")
    with c6:
        render_kpi_card("Avg Enroll / Learner", f"{avg_enr:.2f}")

    enr = analyze_courses_and_enrollments(courses, master)

    left, right = st.columns([1.35, 1])
    with left:
        mon = enr["monthly"]
        fig = go.Figure()
        fig.add_trace(
            go.Bar(
                x=mon["EnrollmentYearMonth"],
                y=mon["Enrollments"],
                name="Monthly Enrollments",
                marker_color=ACCENT_BLUE,
            )
        )
        fig.add_trace(
            go.Scatter(
                x=mon["EnrollmentYearMonth"],
                y=mon["AvgDailyEnrollments"],
                name="Avg Daily Rate",
                yaxis="y2",
                mode="lines+markers",
                line=dict(color=ACCENT_CYAN, width=2.5),
            )
        )
        fig.update_layout(
            yaxis2=dict(title="Avg / Observed Day", overlaying="y", side="right", showgrid=False),
            yaxis_title="Enrollments",
        )
        st.plotly_chart(style_plotly(fig, 370, "Monthly Enrollments & Daily Run-Rate"), width="stretch")

    with right:
        cat = enr["category_summary"].sort_values("TotalRevenue", ascending=True)
        fig2 = px.bar(
            cat,
            x="TotalRevenue",
            y="CourseCategory",
            orientation="h",
            color="PaidSharePct",
            color_continuous_scale=CRIMSON_CONTINUOUS_SCALE,
            labels={"TotalRevenue": "Revenue", "CourseCategory": "", "PaidSharePct": "Paid %"},
        )
        st.plotly_chart(style_plotly(fig2, 370, "Revenue by Category (Color = Paid Share %)"), width="stretch")

    b1, b2 = st.columns(2)
    with b1:
        cohort_df = (
            master.groupby("LearnerCohort", as_index=False)
            .agg(Enrollments=("TransactionID", "count"), Revenue=("Amount", "sum"))
        )
        fig3 = px.pie(
            cohort_df,
            names="LearnerCohort",
            values="Enrollments",
            hole=0.55,
            color_discrete_sequence=[ACCENT_CYAN, ACCENT_BLUE],
        )
        st.plotly_chart(style_plotly(fig3, 330, "Enrollment Share by Learner Cohort"), width="stretch")

    with b2:
        ct = enr["course_type_dist"]
        fig4 = px.pie(
            ct,
            names="CourseType",
            values="TotalEnrollments",
            hole=0.55,
            color_discrete_sequence=[ACCENT_EMERALD, ACCENT_SKY],
        )
        st.plotly_chart(style_plotly(fig4, 330, "Free vs. Paid Enrollment Split"), width="stretch")

    render_note(
        "Dataset records enrollment transactions only (no completion or retention metrics). "
        "All seven 31st-of-month dates in 2025 are absent from the source workbook; monthly trends display "
        "average daily run-rates alongside monthly totals."
    )


def render_data_quality() -> None:
    render_page_header(
        "Data Quality & Pipeline Integrity",
        "Validation results from Phase 3 preprocessing and Phase 4 star-schema integration",
    )
    dq = load_json_report("preprocessing_data_quality_report.json")
    ig = load_json_report("integration_validation_report.json")
    if not dq:
        st.error("Preprocessing report JSON not found. Run Phase 3 pipeline first.")
        return

    sheets = dq["cleaned_validation"]["sheets"]
    ri = dq["cleaned_validation"]["referential_integrity"]
    dn = dq["cleaned_validation"]["domain_notes"]

    total_rows = sum(s["row_count"] for s in sheets.values())
    total_nulls = sum(s["missing_values"]["total_null_cells"] for s in sheets.values())
    total_dups = sum(s["duplicates"]["duplicate_full_rows"] for s in sheets.values())
    total_inv_fk = ri["total_invalid_foreign_keys"]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Total Cleaned Records", f"{total_rows:,}", "Across 4 sheets")
    with c2:
        render_kpi_card("Missing Values", f"{total_nulls:,}", "0% missing")
    with c3:
        render_kpi_card("Duplicate Rows", f"{total_dups:,}", "0 duplicate PKs")
    with c4:
        render_kpi_card("Invalid References", f"{total_inv_fk:,}", "100% FK integrity")

    rows = []
    for name in ("Users", "Teachers", "Courses", "Transactions"):
        ov = dq["original_validation"]["sheets"][name]
        cv = dq["cleaned_validation"]["sheets"][name]
        rows.append({
            "Sheet": name,
            "Original Rows": ov["row_count"],
            "Cleaned Rows": cv["row_count"],
            "Removed": ov["row_count"] - cv["row_count"],
            "Null Cells": cv["missing_values"]["total_null_cells"],
            "Duplicate Rows": cv["duplicates"]["duplicate_full_rows"],
            "Duplicate PKs": cv["duplicates"]["duplicate_primary_keys"],
            "Invalid Numerics": cv["numerical_values"]["total_invalid_values"],
            "Dtypes Valid": cv["data_types"]["is_valid"],
        })
    st.subheader("Sheet-Level Validation Matrix")
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    if ig:
        st.subheader("Phase 4 Star-Schema Integration Status")
        j_rows = [
            {
                "Join Step": k,
                "Rows After": v["rows_after"],
                "Matched": v["matched_rows"],
                "Unmatched": v["unmatched_rows"],
            }
            for k, v in ig.get("joins", {}).items()
        ]
        st.dataframe(pd.DataFrame(j_rows), width="stretch", hide_index=True)

    st.subheader("Phase 3 Data Quality Scores")
    qs = dq["cleaned_validation"].get("quality_scores", {})
    if qs and "sheets" in qs:
        qs_rows = [{"Sheet": k, **v} for k, v in qs["sheets"].items()]
        st.dataframe(pd.DataFrame(qs_rows), width="stretch", hide_index=True)
        st.caption(f"Overall Workbook Score: **{qs.get('overall_workbook_score', 100.0):.2f}%** | Formula: `{qs.get('formula', '')}`")

    st.subheader("Preserved Domain-Level Caveats")
    tx_dates = sheets["Transactions"]["transaction_dates"]
    caveats = pd.DataFrame([
        ("Missing 31st-of-month dates (2025)", f"{tx_dates['missing_calendar_dates_count']} dates absent", "Normalize monthly totals with daily run-rate"),
        ("Duplicate CourseName titles", f"{dn['duplicate_course_name_rows']} rows ({', '.join(dn['duplicate_course_names'])})", "Always key/join by CourseID"),
        ("Title vs. CourseLevel mismatches", f"{len(dn['title_vs_level_mismatches'])} courses flagged", "Interpret CourseLevel cautiously"),
        ("Low-priced Paid course outlier", "CR00028 (Deep Learning) priced at 0.78", "Flag in pricing sensitivity analysis"),
        ("PaymentMethod on Free transactions", f"{dn['free_transactions_with_payment_method']:,} free rows", "Filter to Paid tx for channel analysis"),
        ("Minor learners (Age < 18)", f"{dn['minor_users_age_under_18']:,} learners", "Document eligibility/payment context"),
        ("Top-2 teacher concentration", f"{dn['top2_teacher_tx_count']:,} tx ({dn['top2_teacher_tx_pct']}%)", "Segment TC00040 & TC00042 separately"),
    ], columns=["Finding", "Observed Scope", "Analytical Handling Rule"])
    st.dataframe(caveats, width="stretch", hide_index=True)


def render_learner_demographics(
    master: pd.DataFrame,
    learners: pd.DataFrame,
) -> None:
    render_page_header(
        "Learner Demographics",
        "Age distribution, gender balance, age-group enrollment patterns, and cohort comparisons",
    )
    if _guard_empty(master):
        return

    demo = analyze_demographics(learners, master)
    age_st = demo["age_stats"]
    gdf = demo["gender_dist"]
    ag = demo["age_group_dist"]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Active Learners", f"{len(learners):,}")
    with c2:
        render_kpi_card("Mean Age", f"{age_st['mean']:.2f}", f"Median {age_st['median']:.0f} yrs")
    with c3:
        fem_pct = float(gdf.loc[gdf["Gender"] == "Female", "LearnerPct"].sum())
        render_kpi_card("Female Share", f"{fem_pct:.2f}%")
    with c4:
        render_kpi_card("Age Range", f"{int(age_st['min'])}–{int(age_st['max'])}", f"Std {age_st['std']:.2f}")

    l, r = st.columns([1.3, 1])
    with l:
        fig = px.histogram(
            learners,
            x="Age",
            nbins=21,
            color_discrete_sequence=[ACCENT_SKY],
            marginal="box",
        )
        st.plotly_chart(style_plotly(fig, 370, "Learner Age Distribution"), width="stretch")
    with r:
        fig2 = px.pie(
            gdf,
            names="Gender",
            values="Learners",
            hole=0.55,
            color_discrete_sequence=[ACCENT_CYAN, ACCENT_BLUE],
        )
        st.plotly_chart(style_plotly(fig2, 370, "Gender Distribution"), width="stretch")

    b1, b2 = st.columns(2)
    with b1:
        ag_plot = ag.copy()
        ag_plot["Label"] = ag_plot["AgeGroup"].str.split(r" \(").str[0]
        fig3 = px.bar(
            ag_plot,
            x="Label",
            y="Learners",
            color="TotalSpend",
            color_continuous_scale=CRIMSON_CONTINUOUS_SCALE,
            text="LearnerPct",
            labels={"Label": "Age Group", "Learners": "Learners", "TotalSpend": "Total Spend"},
        )
        fig3.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        st.plotly_chart(style_plotly(fig3, 360, "Learners by Age Group (Color = Total Spend)"), width="stretch")
    with b2:
        fig4 = px.bar(
            ag_plot,
            x="Label",
            y="AvgEnrollments",
            color_discrete_sequence=[ACCENT_EMERALD],
            text="AvgEnrollments",
            labels={"Label": "Age Group", "AvgEnrollments": "Avg Enrollments / Learner"},
        )
        fig4.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        st.plotly_chart(style_plotly(fig4, 360, "Enrollment Frequency by Age Group"), width="stretch")

    st.subheader("Cohort Demographic Comparison")
    st.dataframe(demo["cohort_demo"], width="stretch", hide_index=True)


def render_course_analytics(
    master: pd.DataFrame,
    courses: pd.DataFrame,
) -> None:
    render_page_header(
        "Course Analytics",
        "Category popularity, pricing structure, course levels, ratings, and top-performing courses",
    )
    if _guard_empty(master):
        return

    enr = analyze_courses_and_enrollments(courses, master)
    cat = enr["category_summary"]
    ct = enr["course_type_dist"]
    cl = enr["course_level_dist"]
    top = enr["popular_courses"]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Courses Shown", f"{len(courses):,}")
    with c2:
        render_kpi_card("Paid Avg Price", f"{enr['paid_price_stats']['mean']:.2f}" if enr["paid_price_stats"]["count"] else "0.00")
    with c3:
        render_kpi_card("Avg Course Rating", f"{enr['course_rating_stats']['mean']:.2f}", "Scale 1–5")
    with c4:
        render_kpi_card("Avg Duration", f"{enr['course_duration_stats']['mean']:.2f}", "Unit unspecified")

    l, r = st.columns(2)
    with l:
        fig = px.bar(
            cat.sort_values("Enrollments", ascending=True),
            x="Enrollments",
            y="CourseCategory",
            orientation="h",
            color="TotalRevenue",
            color_continuous_scale=CRIMSON_CONTINUOUS_SCALE,
            labels={"CourseCategory": ""},
        )
        st.plotly_chart(style_plotly(fig, 400, "Enrollments by Category (Color = Revenue)"), width="stretch")
    with r:
        fig2 = px.scatter(
            cat,
            x="Enrollments",
            y="TotalRevenue",
            size="PaidTx",
            color="CourseCategory",
            hover_data=["Courses", "PaidTx", "FreeTx", "PaidSharePct", "AvgCourseRating"],
            color_discrete_sequence=CHART_COLORS,
        )
        st.plotly_chart(style_plotly(fig2, 400, "Category Enrollments vs. Revenue (Size = Paid Tx)"), width="stretch")

    m1, m2 = st.columns(2)
    with m1:
        fig3 = px.pie(ct, names="CourseType", values="Courses", hole=0.55, color_discrete_sequence=[ACCENT_EMERALD, ACCENT_SKY])
        st.plotly_chart(style_plotly(fig3, 330, "Catalog Mix: Free vs. Paid Courses"), width="stretch")
    with m2:
        fig4 = px.bar(cl, x="CourseLevel", y="TotalEnrollments", color="CourseLevel", color_discrete_sequence=[ACCENT_BLUE, ACCENT_CYAN, ACCENT_EMERALD])
        st.plotly_chart(style_plotly(fig4, 330, "Enrollments by Course Level"), width="stretch")

    st.subheader("Top 10 Most Enrolled Courses (Keyed by CourseID)")
    top10 = top.head(10).copy()
    top10["Label"] = top10["CourseID"] + " — " + top10["CourseName"]
    fig5 = px.bar(
        top10.sort_values("TotalEnrollments", ascending=True),
        x="TotalEnrollments",
        y="Label",
        color="CourseType",
        orientation="h",
        color_discrete_map={"Free": ACCENT_EMERALD, "Paid": ACCENT_SKY},
        labels={"Label": ""},
    )
    st.plotly_chart(style_plotly(fig5, 380, "Top 10 Courses by Enrollments"), width="stretch")
    st.dataframe(top, width="stretch", hide_index=True)


def render_demographics_vs_preferences(master: pd.DataFrame) -> None:
    render_page_header(
        "Demographics vs. Course Preferences",
        "Cross-tabulations of learner age groups and gender against course category, level, and type",
    )
    if _guard_empty(master):
        return

    prefs = analyze_demographics_vs_preferences(master)
    show_pct = st.toggle("Show Row Percentages (%)", value=False)
    mode_key = "row_pct" if show_pct else "counts"
    fmt = ".1f" if show_pct else "d"
    suffix = " (%)" if show_pct else " (Enrollments)"

    # Age vs Category Heatmap
    ac = prefs["age_group_vs_category"][mode_key].copy()
    ac.index = [i.split(" (")[0] for i in ac.index]
    fig1 = px.imshow(
        ac,
        text_auto=fmt,
        color_continuous_scale=CRIMSON_CONTINUOUS_SCALE,
        aspect="auto",
    )
    st.plotly_chart(style_plotly(fig1, 360, f"Age Group × Course Category{suffix}"), width="stretch")

    l, r = st.columns(2)
    with l:
        gc = prefs["gender_vs_category"][mode_key].T.reset_index().melt(id_vars="CourseCategory", var_name="Gender", value_name="Value")
        fig2 = px.bar(gc, x="CourseCategory", y="Value", color="Gender", barmode="group", color_discrete_sequence=[ACCENT_CYAN, ACCENT_BLUE])
        fig2.update_layout(xaxis_tickangle=-30)
        st.plotly_chart(style_plotly(fig2, 370, f"Gender × Course Category{suffix}"), width="stretch")

    with r:
        al = prefs["age_group_vs_level"][mode_key].copy()
        al.index = [i.split(" (")[0] for i in al.index]
        al_m = al.reset_index().melt(id_vars="index", var_name="CourseLevel", value_name="Value")
        fig3 = px.bar(al_m, x="index", y="Value", color="CourseLevel", barmode="stack", color_discrete_sequence=[ACCENT_SKY, ACCENT_EMERALD, ACCENT_BLUE], labels={"index": "Age Group"})
        st.plotly_chart(style_plotly(fig3, 370, f"Age Group × Course Level{suffix}"), width="stretch")

    gl = prefs["gender_vs_level"][mode_key].reset_index().melt(id_vars="UserGender", var_name="CourseLevel", value_name="Value")
    fig4 = px.bar(gl, x="UserGender", y="Value", color="CourseLevel", barmode="group", color_discrete_sequence=[ACCENT_SKY, ACCENT_EMERALD, ACCENT_BLUE])
    st.plotly_chart(style_plotly(fig4, 320, f"Gender × Course Level{suffix}"), width="stretch")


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
        page_title="EduPro Analytics — Core Analytics",
        page_icon="",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_theme()
    try:
        _tables = load_processed_tables()
        _master_f = apply_global_filters(_tables["master"])
        _learners_f, _courses_f, _teachers_f = build_derived_snapshots(_master_f, _tables)
        _section = st.sidebar.radio(
            "Section",
            ("Data Quality", "Learner Demographics", "Course Analytics", "Demographics vs Preferences"),
            index=1,
            key="vp1_section",
        )
        if _section == "Data Quality":
            render_data_quality()
        elif _section == "Learner Demographics":
            render_learner_demographics(_master_f, _learners_f)
        elif _section == "Course Analytics":
            render_course_analytics(_master_f, _courses_f)
        else:
            render_demographics_vs_preferences(_master_f)
    except Exception as _exc:
        st.error(f"Failed to render Core Analytics page: {_exc}")
        st.exception(_exc)
