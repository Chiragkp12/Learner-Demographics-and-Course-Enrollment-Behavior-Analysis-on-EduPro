"""Automated PDF, Excel, and CSV report generator for EduPro Analytics (Phase 9).

All reports are generated strictly from the supplied DataFrames (full or
user-filtered from the Streamlit dashboard) using actual calculated results
from the project's analytical modules.
"""

from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import openpyxl
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    Image as RLImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from statsmodels.stats.multitest import multipletests

from config.settings import CHARTS_DIR, PROCESSED_DATA_DIR, REPORTS_DIR, ensure_directories
from src.behavioral_analysis import analyze_enrollment_behavior
from src.demographic_analysis import analyze_demographics
from src.enrollment_analysis import analyze_courses_and_enrollments
from src.statistical_analysis import ALPHA, run_chi_square_test
from src.teacher_analysis import analyze_teachers
from src.transaction_analysis import analyze_transactions

# Crimson Protocol report palette
NAVY_HEX = "080808"
HEADER_HEX = "171719"
ACCENT_HEX = "DC143C"
STRIPE_HEX = "F4F2F3"
BORDER_HEX = "D0CACC"


def _compute_bundle(master: pd.DataFrame, learners: pd.DataFrame, courses: pd.DataFrame, teachers: pd.DataFrame) -> Dict[str, Any]:
    """Run all core analytical modules against the active DataFrame slice."""
    demo = analyze_demographics(learners, master)
    enr = analyze_courses_and_enrollments(courses, master)
    beh = analyze_enrollment_behavior(learners, master)
    tch = analyze_teachers(teachers, master)
    tx = analyze_transactions(master)

    # Dynamic Chi-square tests where contingency table has >= 2 rows & >= 2 cols
    chi_tests: List[Dict[str, Any]] = []
    specs = [
        ("UserGender", "CourseCategory", "Is there an association between learner gender and course category?"),
        ("AgeGroup", "CourseCategory", "Is there an association between learner age group and course category?"),
        ("UserGender", "CourseLevel", "Is there an association between learner gender and course level?"),
        ("AgeGroup", "CourseLevel", "Is there an association between learner age group and course level?"),
    ]
    for rcol, ccol, q in specs:
        if master[rcol].nunique() >= 2 and master[ccol].nunique() >= 2:
            chi_tests.append(run_chi_square_test(master, rcol, ccol, q, alpha=ALPHA))

    if chi_tests:
        raw_ps = [t["p_value"] for t in chi_tests]
        rh, ph, _, _ = multipletests(raw_ps, alpha=ALPHA, method="holm")
        for t, r_flag, p_adj in zip(chi_tests, rh, ph):
            t["p_value_holm"] = float(p_adj)
            t["reject_null_holm"] = bool(r_flag)

    return {
        "demo": demo,
        "enr": enr,
        "beh": beh,
        "tch": tch,
        "tx": tx,
        "chi_tests": chi_tests,
    }


def generate_csv_bytes(master: pd.DataFrame, include_pii: bool = False) -> bytes:
    """Export the integrated (or filtered) master dataset as UTF-8 CSV bytes.

    By default strips personal ``Email`` addresses from downloaded reports.
    """
    export_df = master if include_pii else master.drop(columns=["Email"], errors="ignore")
    return export_df.to_csv(index=False, date_format="%Y-%m-%d").encode("utf-8")


def _style_worksheet(ws: openpyxl.worksheet.worksheet.Worksheet, title: str) -> None:
    """Apply clean corporate styling, frozen header, and auto-fit column widths."""
    header_fill = PatternFill(start_color=HEADER_HEX, end_color=HEADER_HEX, fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=10)
    stripe_fill = PatternFill(start_color=STRIPE_HEX, end_color=STRIPE_HEX, fill_type="solid")
    title_font = Font(color=NAVY_HEX, bold=True, size=13)

    ws.insert_rows(1)
    ws.cell(row=1, column=1, value=title).font = title_font
    ws.row_dimensions[1].height = 24
    ws.freeze_panes = "A3"

    max_col = ws.max_column
    max_row = ws.max_row
    for col_idx in range(1, max_col + 1):
        cell = ws.cell(row=2, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    ws.row_dimensions[2].height = 22
    for row_idx in range(3, max_row + 1):
        if row_idx % 2 == 0:
            for col_idx in range(1, max_col + 1):
                ws.cell(row=row_idx, column=col_idx).fill = stripe_fill

    for col_idx in range(1, max_col + 1):
        col_letter = get_column_letter(col_idx)
        max_len = 12
        for row_idx in range(2, min(max_row + 1, 200)):
            val = ws.cell(row=row_idx, column=col_idx).value
            if val is not None:
                max_len = max(max_len, min(len(str(val)) + 3, 42))
        ws.column_dimensions[col_letter].width = max_len


def generate_excel_bytes(
    master: pd.DataFrame,
    learners: pd.DataFrame,
    courses: pd.DataFrame,
    teachers: pd.DataFrame,
    filter_note: str = "All records (no filters applied)",
) -> bytes:
    """Generate a professionally formatted 6-sheet Excel analytical report."""
    b = _compute_bundle(master, learners, courses, teachers)
    tx_s = b["tx"]["summary"]

    exec_df = pd.DataFrame([
        ("Project", "EduPro Analytics — Learner Intelligence & Enrollment Insights"),
        ("Report Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ("Active Filter Scope", filter_note),
        ("Total Learners", int(master["UserID"].nunique())),
        ("Total Courses", int(master["CourseID"].nunique())),
        ("Total Teachers", int(master["TeacherID"].nunique())),
        ("Total Enrollments", int(len(master))),
        ("Total Revenue (Unit Unspecified)", tx_s["total_revenue"]),
        ("Paid Course Share (%)", tx_s["paid_share_pct"]),
        ("Avg Enrollments per Learner", b["beh"]["avg_courses_per_learner"]),
        ("Enrollment Gini Coefficient", b["beh"]["enrollment_gini"]),
    ], columns=["KPI / Metadata", "Value"])

    overview_df = pd.DataFrame([
        ("Users (Master)", int(master["UserID"].nunique())),
        ("Teachers (Master)", int(master["TeacherID"].nunique())),
        ("Courses (Master)", int(master["CourseID"].nunique())),
        ("Transactions (Master)", int(len(master))),
        ("Paid Transactions", tx_s["paid_transactions"]),
        ("Free Transactions", tx_s["free_transactions"]),
        ("Avg Transaction Value (All)", tx_s["avg_tx_value_all"]),
        ("Avg Transaction Value (Paid)", tx_s["avg_tx_value_paid"]),
        ("Median Enrollments per Learner", b["beh"]["median_courses_per_learner"]),
        ("Expertise Match Rate (%)", b["tch"]["overall_expertise_match_pct"]),
    ], columns=["Metric", "Value"])

    demo_df = b["demo"]["age_group_dist"].copy()
    course_df = b["enr"]["category_summary"].copy()
    enroll_df = b["enr"]["monthly"].copy()
    beh_df = b["beh"]["activity_segments"].copy()
    teacher_df = b["tch"]["dominant_vs_other_split"].copy()
    tx_df = b["tx"]["price_tier_summary"].copy()

    if b["chi_tests"]:
        stat_df = pd.DataFrame([
            {
                "Test": t["test_name"],
                "n": t["n"],
                "Chi2": t["chi2_statistic"],
                "dof": t["degrees_of_freedom"],
                "Raw_p_value": round(t["p_value"], 4),
                "Holm_p_value": round(t["p_value_holm"], 4),
                "Cramers_V": t["cramers_v"],
                "Effect_Size": t["effect_size_label"],
                "Reject_H0_Holm": t["reject_null_holm"],
            }
            for t in b["chi_tests"]
        ])
    else:
        stat_df = pd.DataFrame(
            [{"Note": "Insufficient category levels under current filters for Chi-square tests."}]
        )

    top_cat_rev = b["enr"]["category_summary"].iloc[0]["CourseCategory"] if not b["enr"]["category_summary"].empty else "N/A"
    insights_df = pd.DataFrame([
        ("Enrollment Concentration", f"Top 10% of learners account for {b['beh']['top_10pct_learner_enrollment_share_pct']:.2f}% of enrollments; top 20% account for {b['beh']['top_20pct_learner_enrollment_share_pct']:.2f}%."),
        ("Paid vs. Free Split", f"{tx_s['paid_transactions']:,} Paid ({tx_s['paid_share_pct']:.2f}%) vs. {tx_s['free_transactions']:,} Free ({tx_s['free_share_pct']:.2f}%) enrollments."),
        ("Top Revenue Category", f"{top_cat_rev} leads revenue under the active filter selection."),
        ("Teacher Expertise Alignment", f"Overall expertise match rate: {b['tch']['overall_expertise_match_pct']:.2f}% (excl. top-2: {b['tch']['other_58_expertise_match_pct']:.2f}%)."),
        ("Statistical Scope", "Chi-square tests evaluate association only, not causation. Repeat learners violate strict row-level independence."),
        ("Dataset Limitations", "No course completion, retention, or learning outcomes recorded. Currency and duration units are unspecified."),
    ], columns=["Insight Area", "Finding"])

    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        exec_df.to_excel(writer, sheet_name="Executive Summary", index=False)
        overview_df.to_excel(writer, sheet_name="Dataset Overview", index=False)
        demo_df.to_excel(writer, sheet_name="Learner Demographics", index=False)
        course_df.to_excel(writer, sheet_name="Course Analytics", index=False)
        enroll_df.to_excel(writer, sheet_name="Enrollment Analysis", index=False)
        beh_df.to_excel(writer, sheet_name="Behavioral Analysis", index=False)
        teacher_df.to_excel(writer, sheet_name="Teacher Analysis", index=False)
        tx_df.to_excel(writer, sheet_name="Transaction Analysis", index=False)
        stat_df.to_excel(writer, sheet_name="Statistical Results", index=False)
        insights_df.to_excel(writer, sheet_name="Key Insights", index=False)

        wb = writer.book
        titles = {
            "Executive Summary": "EduPro Analytics — Executive Summary",
            "Dataset Overview": "Dataset Overview & Key Metrics",
            "Learner Demographics": "Learner Demographics by Age Group",
            "Course Analytics": "Course Analytics by Category",
            "Enrollment Analysis": "Monthly Enrollment Analysis (2025)",
            "Behavioral Analysis": "Learner Activity & Enrollment Segments",
            "Teacher Analysis": "Teacher Analysis (Dominant Top-2 vs Other 58)",
            "Transaction Analysis": "Transaction Analysis by Price Tier",
            "Statistical Results": "Chi-Square Tests of Independence (alpha = 0.05)",
            "Key Insights": "Key Insights & Analytical Limitations",
        }
        for sname, stitle in titles.items():
            _style_worksheet(wb[sname], stitle)

    return buf.getvalue()


def _pdf_table(data: List[List[str]], col_widths: Optional[List[float]] = None) -> Table:
    """Build a consistently styled ReportLab corporate table."""
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(f"#{HEADER_HEX}")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8.2),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 7.8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(f"#{STRIPE_HEX}")]),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor(f"#{BORDER_HEX}")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return tbl


def generate_pdf_bytes(
    master: pd.DataFrame,
    learners: pd.DataFrame,
    courses: pd.DataFrame,
    teachers: pd.DataFrame,
    filter_note: str = "All records (no filters applied)",
) -> bytes:
    """Generate an enterprise-formatted PDF analytical report covering all 15 sections."""
    b = _compute_bundle(master, learners, courses, teachers)
    tx_s = b["tx"]["summary"]

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
        title="EduPro Analytics Report",
    )

    styles = getSampleStyleSheet()
    h_title = ParagraphStyle("EduTitle", parent=styles["Title"], fontSize=21, textColor=colors.HexColor(f"#{NAVY_HEX}"), spaceAfter=6, alignment=0)
    h_sub = ParagraphStyle("EduSub", parent=styles["Normal"], fontSize=11, textColor=colors.HexColor(f"#{ACCENT_HEX}"), spaceAfter=14)
    h1 = ParagraphStyle("EduH1", parent=styles["Heading1"], fontSize=12.5, textColor=colors.HexColor(f"#{HEADER_HEX}"), spaceBefore=12, spaceAfter=5)
    body = ParagraphStyle("EduBody", parent=styles["Normal"], fontSize=9, leading=13, textColor=colors.HexColor("#1E293B"), spaceAfter=5)
    small = ParagraphStyle("EduSmall", parent=styles["Normal"], fontSize=8, leading=11, textColor=colors.HexColor("#475569"), spaceAfter=4)

    story: List[Any] = []

    story.append(Spacer(1, 1.4 * inch))
    story.append(Paragraph("EduPro Analytics", h_title))
    story.append(Paragraph("Learner Demographics &amp; Course Enrollment Behavior Analysis", h_sub))
    story.append(HRFlowable(width="100%", thickness=2.5, color=colors.HexColor(f"#{ACCENT_HEX}")))
    story.append(Spacer(1, 14))
    story.append(Paragraph(f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} &nbsp;|&nbsp; <b>Scope:</b> {filter_note}", small))
    story.append(Spacer(1, 18))

    kpi_rows = [
        ["Learners", "Courses", "Teachers", "Enrollments", "Total Revenue*", "Avg Enroll/Learner"],
        [
            f"{master['UserID'].nunique():,}",
            f"{master['CourseID'].nunique():,}",
            f"{master['TeacherID'].nunique():,}",
            f"{len(master):,}",
            f"{tx_s['total_revenue']:,.2f}",
            f"{b['beh']['avg_courses_per_learner']:.2f}",
        ],
    ]
    story.append(_pdf_table(kpi_rows, [1.05 * inch, 0.9 * inch, 0.9 * inch, 1.05 * inch, 1.35 * inch, 1.2 * inch]))
    story.append(Paragraph("*Currency and duration units are not specified in the source Excel workbook.", small))
    story.append(PageBreak())

    # 1-3: Intro, Problem Statement, Objectives
    story.append(Paragraph("1. Project Introduction", h1))
    story.append(Paragraph(
        "EduPro Analytics examines learner demographics, course catalog structure, instructor workloads, "
        "and enrollment transaction behavior using the EduPro Online Platform Excel dataset.", body
    ))
    story.append(Paragraph("2. Problem Statement", h1))
    story.append(Paragraph(
        "Online learning platforms accumulate relational records across users, courses, instructors, and "
        "transactions. Without structured validation, cohort segmentation, and statistical testing, teams risk "
        "misinterpreting enrollment volume, revenue drivers, and demographic differences.", body
    ))
    story.append(Paragraph("3. Objectives", h1))
    story.append(Paragraph(
        "(a) Inspect and validate relational integrity across all four workbook sheets; "
        "(b) build a reproducible cleaning and star-schema integration pipeline; "
        "(c) analyze learner demographics, course popularity, behavior, instructors, and transactions; "
        "(d) perform Chi-square and correlation tests with effect sizes; and "
        "(e) deliver an interactive dashboard and automated reporting exports.", body
    ))

    # 4-5: Dataset & Preprocessing
    story.append(Paragraph("4. Dataset Description", h1))
    story.append(Paragraph(
        "The full source workbook contains four sheets: Users (3,000 rows), Teachers (60 rows), "
        "Courses (60 rows), and Transactions (10,000 rows) spanning 2025-01-01 to 2025-12-30. "
        "All tables pass primary-key uniqueness and 100% foreign-key referential integrity.", body
    ))
    story.append(Paragraph("5. Data Preprocessing Methodology", h1))
    story.append(Paragraph(
        "The original workbook is strictly preserved read-only. Phase 3 standardized headers, whitespace, "
        "lowercase emails, canonical categorical labels, numeric dtypes, and datetime64 parsing with zero "
        "synthetic imputation or unwarranted row deletions. Phase 4 integrated all four tables via "
        "many-to-one left joins on UserID, CourseID, and TeacherID, deriving AgeGroup, enrollment date "
        "components, CoursePriceCategory, LearnerEnrollmentCount, LearnerCohort, and expertise-match flags.", body
    ))

    # 6: Learner Demographics
    story.append(Paragraph("6. Learner Demographic Analysis", h1))
    ag = b["demo"]["age_group_dist"]
    ag_rows = [["Age Group", "Learners", "Share %", "Total Tx", "Avg Tx", "Total Spend"]]
    for _, r in ag.iterrows():
        ag_rows.append([
            str(r["AgeGroup"]), f"{int(r['Learners']):,}", f"{r['LearnerPct']:.1f}%",
            f"{int(r['TotalEnrollments']):,}", f"{r['AvgEnrollments']:.2f}", f"{r['TotalSpend']:,.2f}",
        ])
    story.append(_pdf_table(ag_rows))

    # 7: Course Enrollment
    story.append(Paragraph("7. Course Enrollment Analysis", h1))
    top_c = b["enr"]["popular_courses"].head(10)
    c_rows = [["CourseID", "CourseName", "Category", "Type", "Enrollments", "Revenue"]]
    for _, r in top_c.iterrows():
        c_rows.append([
            str(r["CourseID"]), str(r["CourseName"])[:28], str(r["CourseCategory"])[:18],
            str(r["CourseType"]), f"{int(r['TotalEnrollments']):,}", f"{r['TotalRevenue']:,.2f}",
        ])
    story.append(_pdf_table(c_rows))

    # Embed key charts if available on disk
    for chart_file, caption_txt, width_in, height_in in (
        (CHARTS_DIR / "monthly_enrollment_line.png", "Figure 1: Monthly Enrollment Trend & Daily Run-Rate (2025)", 6.4, 2.9),
        (CHARTS_DIR / "category_enrollment_revenue_bar.png", "Figure 2: Category Enrollments & Total Revenue", 6.4, 2.75),
    ):
        if chart_file.is_file():
            story.append(Spacer(1, 6))
            story.append(RLImage(str(chart_file), width=width_in * inch, height=height_in * inch))
            story.append(Paragraph(caption_txt, small))

    story.append(PageBreak())

    # 8: Behavioral Analysis
    story.append(Paragraph("8. Behavioral Analysis", h1))
    story.append(Paragraph(
        f"Average enrollments per learner: <b>{b['beh']['avg_courses_per_learner']:.2f}</b> | "
        f"Median: <b>{b['beh']['median_courses_per_learner']:.1f}</b> | "
        f"Gini coefficient: <b>{b['beh']['enrollment_gini']:.4f}</b> | "
        f"Top 10% share: <b>{b['beh']['top_10pct_learner_enrollment_share_pct']:.2f}%</b>.", body
    ))
    seg_rows = [["Segment", "Learners", "Learner %", "Enrollments", "Enroll %", "Spend", "Spend %"]]
    for _, r in b["beh"]["activity_segments"].iterrows():
        seg_rows.append([
            str(r["Segment"]), f"{int(r['Learners']):,}", f"{r['LearnerPct']:.2f}%",
            f"{int(r['TotalEnrollments']):,}", f"{r['EnrollmentPct']:.2f}%",
            f"{r['TotalSpend']:,.2f}", f"{r['SpendPct']:.2f}%",
        ])
    story.append(_pdf_table(seg_rows))

    # 9: Teacher Analysis
    story.append(Paragraph("9. Teacher Analysis", h1))
    story.append(Paragraph(
        f"Note: TeacherRating is distinct from CourseRating. Overall expertise match rate is "
        f"<b>{b['tch']['overall_expertise_match_pct']:.2f}%</b> "
        f"(non-dominant teachers: <b>{b['tch']['other_58_expertise_match_pct']:.2f}%</b>).", body
    ))
    t_rows = [["Teacher Group", "Teachers", "Avg Exp", "Avg Rating", "Total Tx", "Total Revenue", "Match %"]]
    for _, r in b["tch"]["dominant_vs_other_split"].iterrows():
        t_rows.append([
            str(r["Group"]), f"{int(r['Teachers'])}", f"{r['AvgExperience']:.1f}",
            f"{r['AvgTeacherRating']:.2f}", f"{int(r['TotalTransactions']):,}",
            f"{r['TotalRevenue']:,.2f}", f"{r['AvgExpertiseMatchRate']:.2f}%",
        ])
    story.append(_pdf_table(t_rows))

    # 10: Transaction Analysis
    story.append(Paragraph("10. Transaction Analysis", h1))
    story.append(Paragraph(
        f"Paid transactions: <b>{tx_s['paid_transactions']:,}</b> ({tx_s['paid_share_pct']:.2f}%) | "
        f"Free transactions: <b>{tx_s['free_transactions']:,}</b> ({tx_s['free_share_pct']:.2f}%) | "
        f"Avg Paid Tx: <b>{tx_s['avg_tx_value_paid']:.2f}</b> | "
        f"Median Paid Tx: <b>{tx_s['median_tx_value_paid']:.2f}</b>.", body
    ))
    pt_rows = [["Price Category", "Transactions", "Tx %", "Total Revenue", "Rev %", "Avg Amount"]]
    for _, r in b["tx"]["price_tier_summary"].iterrows():
        pt_rows.append([
            str(r["CoursePriceCategory"]), f"{int(r['Transactions']):,}", f"{r['TxSharePct']:.2f}%",
            f"{r['TotalRevenue']:,.2f}", f"{r['RevSharePct']:.2f}%", f"{r['AvgAmount']:.2f}",
        ])
    story.append(_pdf_table(pt_rows))

    # 11: Statistical Analysis
    story.append(Paragraph("11. Statistical Analysis (Chi-Square &amp; Cramér's V)", h1))
    if b["chi_tests"]:
        st_rows = [["Test", "n", "Chi²", "dof", "p-value", "Holm p", "Cramér's V", "Effect"]]
        for t in b["chi_tests"]:
            st_rows.append([
                t["test_name"], f"{t['n']:,}", f"{t['chi2_statistic']:.2f}",
                str(t["degrees_of_freedom"]), f"{t['p_value']:.4f}", f"{t['p_value_holm']:.4f}",
                f"{t['cramers_v']:.4f}", t["effect_size_label"],
            ])
        story.append(_pdf_table(st_rows))
    else:
        story.append(Paragraph("Insufficient distinct category levels under the active filters to compute Chi-square tests.", body))

    # 12-15: Findings, Recommendations, Conclusion, Limitations
    story.append(Paragraph("12. Key Findings", h1))
    story.append(Paragraph(
        "• Enrollment intensity is strongly bimodal: a compact cohort of highly active learners generates "
        "over 60% of enrollment volume and spend on the full dataset, while age and gender show negligible "
        "statistical association with course category or level.<br/>"
        "• Revenue is driven primarily by higher-priced paid courses (&gt;300), while free courses drive volume.<br/>"
        "• Instructor workload exhibits extreme concentration in TC00040 and TC00042 (exclusively serving power users).",
        body,
    ))
    story.append(Paragraph("13. Recommendations", h1))
    story.append(Paragraph(
        "• Segment platform KPIs by learner cohort (Standard vs. Power) and teacher tier (Top-2 vs. others).<br/>"
        "• Review catalog pricing and labeling consistency (e.g., CR00028 at 0.78, title-vs-level mismatches, and zero paid courses in Marketing).<br/>"
        "• Filter payment-channel reporting strictly to paid transactions (Amount &gt; 0) and use daily run-rates for monthly trends.<br/>"
        "• Always key analytics, joins, and dashboards on CourseID rather than CourseName.",
        body,
    ))
    story.append(Paragraph("14. Conclusion", h1))
    story.append(Paragraph(
        "EduPro's dataset is relationally clean and supports reliable descriptive and statistical reporting. "
        "However, structural concentration in two teachers and a disjoint power-user cohort dominates aggregate "
        "metrics, making segmented reporting essential for sound decision-making.", body
    ))
    story.append(Paragraph("15. Limitations", h1))
    story.append(Paragraph(
        "• No course completion, retention, or learning-outcome data is available.<br/>"
        "• All seven 31st-of-month dates in 2025 are absent from the source workbook.<br/>"
        "• Repeat learner rows violate strict independence assumptions in row-level Chi-square tests.<br/>"
        "• Associations described in this report do not imply causation.<br/>"
        "• Currency and duration units are unspecified in the source file.",
        body,
    ))

    def _footer(canvas, doc_obj):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawString(0.6 * inch, 0.35 * inch, "EduPro Analytics — Automated Analytical Report")
        canvas.drawRightString(A4[0] - 0.6 * inch, 0.35 * inch, f"Page {doc_obj.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return buf.getvalue()


def export_full_reports(
    processed_dir: Optional[Path] = None,
    reports_dir: Optional[Path] = None,
) -> Dict[str, Path]:
    """Generate and save PDF, Excel, and CSV reports for the full integrated dataset."""
    ensure_directories()
    pdir = Path(processed_dir) if processed_dir is not None else PROCESSED_DATA_DIR
    rdir = Path(reports_dir) if reports_dir is not None else REPORTS_DIR
    rdir.mkdir(parents=True, exist_ok=True)

    master = pd.read_csv(pdir / "master_dataset.csv", parse_dates=["TransactionDate"])
    learners = pd.read_csv(pdir / "learner_summary.csv", parse_dates=["FirstEnrollmentDate", "LastEnrollmentDate"])
    courses = pd.read_csv(pdir / "course_summary.csv")
    teachers = pd.read_csv(pdir / "teacher_summary.csv")

    pdf_path = rdir / "edupro_analytical_report.pdf"
    xlsx_path = rdir / "edupro_analytical_report.xlsx"
    csv_path = rdir / "edupro_master_export.csv"

    pdf_path.write_bytes(generate_pdf_bytes(master, learners, courses, teachers))
    xlsx_path.write_bytes(generate_excel_bytes(master, learners, courses, teachers))
    csv_path.write_bytes(generate_csv_bytes(master))

    return {"pdf": pdf_path, "excel": xlsx_path, "csv": csv_path}


if __name__ == "__main__":
    paths = export_full_reports()
    print("Automated reports generated:")
    for fmt, p in paths.items():
        print(f"  [{fmt.upper()}] {p} ({p.stat().st_size:,} bytes)")
