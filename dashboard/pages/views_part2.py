"""Dashboard Pages 6-10: Behavior, Teachers, Transactions, Statistics, Reports."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from dashboard.components.data_service import list_available_reports, load_json_report
from dashboard.components.ui import (
    ACCENT_AMBER,
    ACCENT_BLUE,
    ACCENT_CYAN,
    ACCENT_EMERALD,
    ACCENT_SKY,
    CRIMSON_CONTINUOUS_SCALE,
    render_kpi_card,
    render_note,
    render_page_header,
    style_plotly,
)
from src.behavioral_analysis import analyze_enrollment_behavior
from src.report_generator import (
    generate_csv_bytes,
    generate_excel_bytes,
    generate_pdf_bytes,
)
from src.teacher_analysis import analyze_teachers
from src.transaction_analysis import analyze_transactions


def _guard_empty(master: pd.DataFrame) -> bool:
    if master.empty:
        st.warning("No enrollment records match the active global filters. Please widen your selection.")
        return True
    return False


def render_enrollment_behavior(
    master: pd.DataFrame,
    learners: pd.DataFrame,
) -> None:
    render_page_header(
        "Enrollment Behavior",
        "Activity intensity segments, single vs. multi-course learners, concentration, and monthly trends",
    )
    if _guard_empty(master):
        return

    beh = analyze_enrollment_behavior(learners, master)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Avg Courses / Learner", f"{beh['avg_courses_per_learner']:.2f}", f"Median {beh['median_courses_per_learner']:.1f}")
    with c2:
        render_kpi_card("Single-Course Learners", f"{beh['single_course_learners']:,}", "1 enrollment")
    with c3:
        render_kpi_card("Multi-Course Learners", f"{beh['multiple_course_learners']:,}", "2+ enrollments")
    with c4:
        render_kpi_card("Highly Active (9+ tx)", f"{beh['highly_active_learners']:,}", f"Gini {beh['enrollment_gini']:.3f}")

    l, r = st.columns(2)
    with l:
        fig = px.histogram(
            learners,
            x="TotalEnrollments",
            color="LearnerCohort",
            nbins=16,
            color_discrete_map={
                "Standard User (1-4 tx)": ACCENT_BLUE,
                "Power User (9+ tx)": ACCENT_CYAN,
            },
        )
        st.plotly_chart(style_plotly(fig, 360, "Enrollments per Learner Distribution"), width="stretch")
    with r:
        segs = beh["activity_segments"]
        fig2 = px.bar(
            segs,
            x="Segment",
            y=["LearnerPct", "EnrollmentPct", "SpendPct"],
            barmode="group",
            color_discrete_sequence=[ACCENT_SKY, ACCENT_BLUE, ACCENT_EMERALD],
            labels={"value": "Share (%)", "variable": "Metric"},
        )
        st.plotly_chart(style_plotly(fig2, 360, "Learner vs. Enrollment vs. Spend Share (%)"), width="stretch")

    mbc = beh["monthly_by_cohort"]
    fig3 = px.line(
        mbc,
        x="EnrollmentYearMonth",
        y="Enrollments",
        color="LearnerCohort",
        markers=True,
        color_discrete_sequence=[ACCENT_CYAN, ACCENT_BLUE],
    )
    fig3.update_layout(xaxis_tickangle=-30)
    st.plotly_chart(style_plotly(fig3, 350, "Monthly Enrollments by Learner Cohort"), width="stretch")

    st.subheader("Activity Segment Breakdown")
    st.dataframe(beh["activity_segments"], width="stretch", hide_index=True)
    render_note(
        "Enrollments do not measure course completion or retention. "
        f"Top 10% of filtered learners represent {beh['top_10pct_learner_enrollment_share_pct']:.2f}% of enrollments; "
        f"top 20% represent {beh['top_20pct_learner_enrollment_share_pct']:.2f}%."
    )


def render_teacher_analytics(
    master: pd.DataFrame,
    teachers: pd.DataFrame,
) -> None:
    render_page_header(
        "Teacher Analytics",
        "Instructor expertise, experience, ratings (distinct from course ratings), and workload skew",
    )
    if _guard_empty(master):
        return

    res = analyze_teachers(teachers, master)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Active Teachers", f"{len(teachers):,}")
    with c2:
        render_kpi_card("Avg Experience", f"{res['experience_stats']['mean']:.1f} yrs", f"Median {res['experience_stats']['median']:.0f}")
    with c3:
        render_kpi_card("Avg TeacherRating", f"{res['teacher_rating_stats']['mean']:.2f}", "Distinct from CourseRating")
    with c4:
        render_kpi_card("Expertise Match Rate", f"{res['overall_expertise_match_pct']:.1f}%", f"Excl. top-2: {res['other_58_expertise_match_pct']:.1f}%")

    l, r = st.columns(2)
    with l:
        top12 = res["top_10_teachers"].head(10).copy()
        top12["Label"] = top12["TeacherID"] + " — " + top12["TeacherName"]
        fig = px.bar(
            top12.sort_values("TotalTransactions", ascending=True),
            x="TotalTransactions",
            y="Label",
            orientation="h",
            color="TeacherRating",
            color_continuous_scale=CRIMSON_CONTINUOUS_SCALE,
            labels={"Label": "", "TotalTransactions": "Transactions"},
        )
        st.plotly_chart(style_plotly(fig, 380, "Top 10 Teachers by Associated Transactions"), width="stretch")
    with r:
        fig2 = px.scatter(
            teachers,
            x="YearsOfExperience",
            y="TeacherRating",
            size="TotalTransactions",
            color="IsDominantTeacher",
            hover_data=["TeacherID", "TeacherName", "Expertise", "TotalTransactions", "ExpertiseMatchRate"],
            color_discrete_map={False: ACCENT_BLUE, True: ACCENT_CYAN},
        )
        st.plotly_chart(style_plotly(fig2, 380, "Experience vs. TeacherRating (Size = Transactions)"), width="stretch")

    st.subheader("Dominant Top-2 vs. Remaining Teachers")
    st.dataframe(res["dominant_vs_other_split"], width="stretch", hide_index=True)

    st.subheader("Expertise Summary")
    st.dataframe(res["expertise_summary"], width="stretch", hide_index=True)


def render_transaction_analytics(master: pd.DataFrame) -> None:
    render_page_header(
        "Transaction Analytics",
        "Transaction values, payment channels, price-tier contribution, and monthly revenue trends",
    )
    if _guard_empty(master):
        return

    tx_res = analyze_transactions(master)
    s = tx_res["summary"]
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Total Revenue", f"{s['total_revenue']:,.2f}", "Unit unspecified")
    with c2:
        render_kpi_card("Paid Transactions", f"{s['paid_transactions']:,}", f"{s['paid_share_pct']:.1f}% of total")
    with c3:
        render_kpi_card("Avg Paid Tx Value", f"{s['avg_tx_value_paid']:.2f}", f"Median {s['median_tx_value_paid']:.2f}")
    with c4:
        render_kpi_card("Avg All Tx Value", f"{s['avg_tx_value_all']:.2f}", f"Free: {s['free_transactions']:,}")

    l, r = st.columns([1.3, 1])
    with l:
        mr = tx_res["monthly_revenue"]
        fig = go.Figure()
        fig.add_trace(go.Bar(x=mr["EnrollmentYearMonth"], y=mr["TotalRevenue"], name="Monthly Revenue", marker_color=ACCENT_EMERALD))
        fig.add_trace(go.Scatter(x=mr["EnrollmentYearMonth"], y=mr["AvgDailyRevenue"], name="Avg Daily Revenue", yaxis="y2", mode="lines+markers", line=dict(color=ACCENT_AMBER, width=2.4)))
        fig.update_layout(yaxis2=dict(title="Avg / Observed Day", overlaying="y", side="right", showgrid=False))
        st.plotly_chart(style_plotly(fig, 370, "Monthly Revenue & Daily Run-Rate"), width="stretch")
    with r:
        paid_only = master[master["IsPaidTransaction"]]
        if not paid_only.empty:
            pm = paid_only.groupby("PaymentMethod", as_index=False).agg(Revenue=("Amount", "sum"), Count=("TransactionID", "count"))
            fig2 = px.pie(pm, names="PaymentMethod", values="Revenue", hole=0.55, color_discrete_sequence=[ACCENT_CYAN, ACCENT_BLUE, ACCENT_EMERALD])
            st.plotly_chart(style_plotly(fig2, 370, "Payment Methods (Paid Transactions Only)"), width="stretch")
        else:
            st.info("No paid transactions match the current filter selection.")

    b1, b2 = st.columns(2)
    with b1:
        pt = tx_res["price_tier_summary"]
        fig3 = px.bar(
            pt,
            x="CoursePriceCategory",
            y=["TxSharePct", "RevSharePct"],
            barmode="group",
            color_discrete_sequence=[ACCENT_SKY, ACCENT_EMERALD],
            labels={"value": "Share (%)", "variable": "Metric"},
        )
        st.plotly_chart(style_plotly(fig3, 340, "Price Tier: Enrollment vs. Revenue Share (%)"), width="stretch")
    with b2:
        if not paid_only.empty:
            fig4 = px.histogram(paid_only, x="Amount", nbins=20, color_discrete_sequence=[ACCENT_SKY])
            st.plotly_chart(style_plotly(fig4, 340, "Paid Transaction Amount Distribution"), width="stretch")

    render_note("PaymentMethod values on Free (0.00) enrollments are excluded from the Paid payment-channel donut chart above.")


def render_statistical_insights() -> None:
    render_page_header(
        "Statistical Insights",
        "Chi-square tests of independence, Cramér's V effect sizes, and numerical correlations (Phase 7)",
    )
    stat_data = load_json_report("statistical_analysis_results.json")
    if not stat_data:
        st.error("Statistical results JSON not found. Run Phase 7 analysis first.")
        return

    tests = stat_data["chi_square_tests"]
    corr = stat_data["correlations"]

    st.subheader("Chi-Square Tests of Independence (α = 0.05, Holm-Bonferroni Adjusted)")
    test_rows = [
        {
            "Test": t["test_name"],
            "n": t["n"],
            "Chi²": t["chi2_statistic"],
            "dof": t["degrees_of_freedom"],
            "Raw p-value": round(t["p_value"], 4),
            "Holm p-value": round(t["p_value_holm"], 4),
            "Cramér's V": t["cramers_v"],
            "Effect Size": t["effect_size_label"],
            "Reject H₀ (Holm)": t["reject_null_holm"],
        }
        for t in tests
    ]
    st.dataframe(pd.DataFrame(test_rows), width="stretch", hide_index=True)

    fig = px.bar(
        pd.DataFrame(test_rows),
        x="Test",
        y="Cramér's V",
        color="Effect Size",
        color_discrete_sequence=[ACCENT_CYAN],
    )
    fig.add_hline(y=0.10, line_dash="dash", line_color=ACCENT_AMBER, annotation_text="Small effect threshold (~0.10)")
    st.plotly_chart(style_plotly(fig, 330, "Cramér's V Effect Sizes Across Chi-Square Tests"), width="stretch")

    with st.expander("Detailed Hypothesis Statements & Interpretations"):
        for t in tests:
            st.markdown(f"**{t['test_name']}**")
            st.markdown(f"- *Question:* {t['research_question']}")
            st.markdown(f"- *H₀:* {t['null_hypothesis']}")
            st.markdown(f"- *H₁:* {t['alternative_hypothesis']}")
            st.markdown(f"- *Interpretation:* {t['interpretation']}")
            st.markdown("---")

    st.subheader("Numerical Correlation Analysis (No Arbitrary IDs)")
    corr_df = pd.DataFrame(corr)
    st.dataframe(corr_df, width="stretch", hide_index=True)

    render_note(
        "Repeat enrollments by the same learner (1–16 rows) violate strict row-level independence. "
        "At large sample sizes (n = 10,000), always interpret p-values alongside Cramér's V. "
        "Statistical association does not establish causation."
    )


def render_reports(
    master: pd.DataFrame | None = None,
    learners: pd.DataFrame | None = None,
    courses: pd.DataFrame | None = None,
    teachers: pd.DataFrame | None = None,
    total_rows: int = 10000,
) -> None:
    render_page_header(
        "Analytical Reports & Downloads",
        "Generate dynamic PDF, Excel, and CSV reports reflecting active filters — or download saved Phase 1–7 artifacts",
    )

    if master is not None and not master.empty and learners is not None and courses is not None and teachers is not None:
        is_filtered = len(master) < total_rows
        filter_note = (
            f"Filtered view: {len(master):,} of {total_rows:,} enrollments"
            if is_filtered
            else f"Full dataset: {len(master):,} enrollments"
        )
        st.subheader("Dynamic Report Exports (Respects Active Global Filters)")
        st.caption(f"Current scope: **{filter_note}**")

        c1, c2, c3 = st.columns(3)
        with c1:
            pdf_bytes = generate_pdf_bytes(master, learners, courses, teachers, filter_note=filter_note)
            st.download_button(
                label=f"Download PDF Report ({len(pdf_bytes) / 1024:.1f} KB)",
                data=pdf_bytes,
                file_name="edupro_analytics_report.pdf",
                mime="application/pdf",
                width="stretch",
            )
        with c2:
            xlsx_bytes = generate_excel_bytes(master, learners, courses, teachers, filter_note=filter_note)
            st.download_button(
                label=f"Download Excel Report ({len(xlsx_bytes) / 1024:.1f} KB)",
                data=xlsx_bytes,
                file_name="edupro_analytics_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                width="stretch",
            )
        with c3:
            csv_bytes = generate_csv_bytes(master)
            st.download_button(
                label=f"Download CSV Dataset ({len(csv_bytes) / 1024:.1f} KB)",
                data=csv_bytes,
                file_name="edupro_master_dataset.csv",
                mime="text/csv",
                width="stretch",
            )
        st.markdown("---")
    elif master is not None and master.empty:
        st.warning("No records match the current filters. Widen your selection to generate dynamic reports.")

    # Direct CSV exports for cleaned sheets
    from config.settings import PROCESSED_DATA_DIR
    cleaned_map = [
        ("Cleaned Users", "users_cleaned.csv"),
        ("Cleaned Teachers", "teachers_cleaned.csv"),
        ("Cleaned Courses", "courses_cleaned.csv"),
        ("Cleaned Transactions", "transactions_cleaned.csv"),
    ]
    st.subheader("Cleaned Source Sheet CSV Exports")
    ccols = st.columns(4)
    for idx, (lbl, fname) in enumerate(cleaned_map):
        cp = PROCESSED_DATA_DIR / fname
        if cp.is_file():
            with ccols[idx]:
                st.download_button(
                    label=f"{lbl}",
                    data=cp.read_bytes(),
                    file_name=fname,
                    mime="text/csv",
                    key=f"dl_clean_{fname}",
                    width="stretch",
                )
    st.markdown("---")

    reports = list_available_reports()
    if not reports:
        st.info("No saved reports found.")
        return

    st.subheader("Saved Project Reports & Phase Outputs")
    cols = st.columns(2)
    for idx, (label, path) in enumerate(reports.items()):
        with cols[idx % 2]:
            mime = (
                "text/markdown"
                if path.suffix.lower() == ".md"
                else "application/json"
                if path.suffix.lower() == ".json"
                else "text/csv"
            )
            st.download_button(
                label=f"Download {label} ({path.stat().st_size:,} B)",
                data=path.read_bytes(),
                file_name=path.name,
                mime=mime,
                key=f"dl_{idx}_{path.name}",
                width="stretch",
            )

    md_reports = {k: v for k, v in reports.items() if v.suffix.lower() == ".md"}
    if md_reports:
        st.markdown("---")
        selected = st.selectbox("Preview Markdown Report", list(md_reports.keys()))
        st.markdown(md_reports[selected].read_text(encoding="utf-8"))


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
        page_title="EduPro Analytics — Advanced Analytics",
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
            ("Enrollment Behavior", "Teacher Analytics", "Transaction Analytics", "Statistical Insights", "Reports"),
            index=0,
            key="vp2_section",
        )
        if _section == "Enrollment Behavior":
            render_enrollment_behavior(_master_f, _learners_f)
        elif _section == "Teacher Analytics":
            render_teacher_analytics(_master_f, _teachers_f)
        elif _section == "Transaction Analytics":
            render_transaction_analytics(_master_f)
        elif _section == "Statistical Insights":
            render_statistical_insights()
        else:
            render_reports(
                master=_master_f,
                learners=_learners_f,
                courses=_courses_f,
                teachers=_teachers_f,
                total_rows=len(_tables["master"]),
            )
    except Exception as _exc:
        st.error(f"Failed to render Advanced Analytics page: {_exc}")
        st.exception(_exc)
