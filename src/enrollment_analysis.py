"""Course and enrollment exploratory analysis and visualization module (Phase 5).

Produces descriptive statistics, category/level/type breakdowns, monthly and
daily enrollment trends (including daily run-rate normalization for missing
31st-of-month dates), static Matplotlib/Seaborn charts, and interactive Plotly
HTML visualizations inside ``outputs/charts/``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns

from config.settings import CHARTS_DIR, PROCESSED_DATA_DIR, ensure_directories
from dashboard.components.crimson_theme import (
    CRIMSON_CMAP,
    CRIMSON_COLORWAY,
    apply_crimson_matplotlib,
    apply_crimson_plotly,
)
from src.demographic_analysis import compute_descriptive_stats

sns.set_theme(style="darkgrid", palette=CRIMSON_COLORWAY)
apply_crimson_matplotlib()


def analyze_courses_and_enrollments(
    courses: pd.DataFrame,
    master: pd.DataFrame,
) -> Dict[str, Any]:
    """Compute course-level and enrollment-level descriptive analyses."""
    paid_courses = courses[courses["CourseType"] == "Paid"]
    paid_tx = master[master["IsPaidTransaction"]]

    course_price_stats = compute_descriptive_stats(courses["CoursePrice"])
    paid_price_stats = compute_descriptive_stats(paid_courses["CoursePrice"])
    course_duration_stats = compute_descriptive_stats(courses["CourseDuration"])
    course_rating_stats = compute_descriptive_stats(courses["CourseRating"])
    tx_amount_stats = compute_descriptive_stats(master["Amount"])
    paid_amount_stats = compute_descriptive_stats(paid_tx["Amount"])

    # Course Type & Level distributions
    course_type_dist = (
        courses.groupby("CourseType", as_index=False)
        .agg(
            Courses=("CourseID", "count"),
            TotalEnrollments=("TotalEnrollments", "sum"),
            TotalRevenue=("TotalRevenue", "sum"),
            AvgPrice=("CoursePrice", "mean"),
        )
        .round(2)
    )

    course_level_dist = (
        courses.groupby("CourseLevel", as_index=False)
        .agg(
            Courses=("CourseID", "count"),
            TotalEnrollments=("TotalEnrollments", "sum"),
            TotalRevenue=("TotalRevenue", "sum"),
            AvgPrice=("CoursePrice", "mean"),
            AvgDuration=("CourseDuration", "mean"),
            AvgRating=("CourseRating", "mean"),
        )
        .round(2)
    )

    # Category summary
    category_summary = (
        master.groupby("CourseCategory", as_index=False)
        .agg(
            Courses=("CourseID", "nunique"),
            Enrollments=("TransactionID", "count"),
            PaidTx=("IsPaidTransaction", "sum"),
            FreeTx=("IsPaidTransaction", lambda s: int((~s).sum())),
            TotalRevenue=("Amount", "sum"),
            AvgTxAmount=("Amount", "mean"),
            AvgCourseRating=("CourseRating", "mean"),
        )
        .sort_values("TotalRevenue", ascending=False)
    )
    category_summary["TotalRevenue"] = category_summary["TotalRevenue"].round(2)
    category_summary["AvgTxAmount"] = category_summary["AvgTxAmount"].round(2)
    category_summary["AvgCourseRating"] = category_summary["AvgCourseRating"].round(2)
    category_summary["PaidSharePct"] = (
        category_summary["PaidTx"] / category_summary["Enrollments"] * 100
    ).round(2)

    # Popular courses (keyed by CourseID to avoid duplicate CourseName collisions)
    popular_courses = (
        courses[
            [
                "CourseID",
                "CourseName",
                "CourseCategory",
                "CourseType",
                "CourseLevel",
                "CoursePrice",
                "CourseRating",
                "TotalEnrollments",
                "TotalRevenue",
            ]
        ]
        .sort_values(["TotalEnrollments", "TotalRevenue"], ascending=[False, False])
        .reset_index(drop=True)
    )

    # Monthly enrollments (include ObservedDays & AvgDailyEnrollments for missing 31st dates)
    monthly = (
        master.groupby(["EnrollmentYearMonth", "EnrollmentMonth"], as_index=False)
        .agg(
            Enrollments=("TransactionID", "count"),
            ObservedDays=("EnrollmentDay", "nunique"),
            PaidTx=("IsPaidTransaction", "sum"),
            FreeTx=("IsPaidTransaction", lambda s: int((~s).sum())),
            TotalRevenue=("Amount", "sum"),
        )
        .sort_values("EnrollmentYearMonth")
    )
    monthly["AvgDailyEnrollments"] = (monthly["Enrollments"] / monthly["ObservedDays"]).round(2)
    monthly["TotalRevenue"] = monthly["TotalRevenue"].round(2)

    # Daily enrollments
    daily = (
        master.groupby("TransactionDate", as_index=False)
        .agg(
            Enrollments=("TransactionID", "count"),
            TotalRevenue=("Amount", "sum"),
        )
        .sort_values("TransactionDate")
    )
    daily["TotalRevenue"] = daily["TotalRevenue"].round(2)
    daily_stats = compute_descriptive_stats(daily["Enrollments"])

    # Day of week
    dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    weekday = (
        master.groupby("EnrollmentDayOfWeek", as_index=False)
        .agg(Enrollments=("TransactionID", "count"), TotalRevenue=("Amount", "sum"))
    )
    weekday["EnrollmentDayOfWeek"] = pd.Categorical(
        weekday["EnrollmentDayOfWeek"], categories=dow_order, ordered=True
    )
    weekday = weekday.sort_values("EnrollmentDayOfWeek").reset_index(drop=True)

    # PaymentMethod (strictly on Paid transactions for accurate channel analysis)
    pm_paid = (
        paid_tx.groupby("PaymentMethod", as_index=False)
        .agg(PaidTx=("TransactionID", "count"), Revenue=("Amount", "sum"))
        .sort_values("PaidTx", ascending=False)
    )
    pm_paid["SharePct"] = (pm_paid["PaidTx"] / len(paid_tx) * 100).round(2)
    pm_paid["Revenue"] = pm_paid["Revenue"].round(2)

    category_level_crosstab = pd.crosstab(master["CourseCategory"], master["CourseLevel"])

    return {
        "course_price_stats": course_price_stats,
        "paid_price_stats": paid_price_stats,
        "course_duration_stats": course_duration_stats,
        "course_rating_stats": course_rating_stats,
        "tx_amount_stats": tx_amount_stats,
        "paid_amount_stats": paid_amount_stats,
        "course_type_dist": course_type_dist,
        "course_level_dist": course_level_dist,
        "category_summary": category_summary,
        "popular_courses": popular_courses,
        "monthly": monthly,
        "daily": daily,
        "daily_stats": daily_stats,
        "weekday": weekday,
        "payment_method_paid": pm_paid,
        "category_level_crosstab": category_level_crosstab,
    }


def generate_enrollment_charts(
    courses: pd.DataFrame,
    learners: pd.DataFrame,
    master: pd.DataFrame,
    results: Dict[str, Any],
    charts_dir: Optional[Path] = None,
) -> Dict[str, Path]:
    """Generate static Matplotlib/Seaborn and interactive Plotly charts."""
    out_dir = Path(charts_dir) if charts_dir is not None else CHARTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: Dict[str, Path] = {}

    # 1. Histograms — Course Duration & Course Rating
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    sns.histplot(courses["CourseDuration"], bins=12, kde=True, color="#DC143C", edgecolor="#080808", ax=axes[0])
    axes[0].set_title("Course Duration Distribution (n = 60)", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("CourseDuration (Unit Unspecified)")
    axes[0].set_ylabel("Courses")

    sns.histplot(courses["CourseRating"], bins=12, kde=True, color="#A5002B", edgecolor="#080808", ax=axes[1])
    axes[1].set_title("Course Rating Distribution (n = 60)", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Course Rating (1–5)")
    axes[1].set_ylabel("Courses")
    plt.tight_layout()
    p = out_dir / "course_duration_rating_hist.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["course_duration_rating_hist"] = p

    # 2. Donut Chart — Course Type & Free vs Paid Transactions
    ct = results["course_type_dist"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    axes[0].pie(
        ct["Courses"], labels=ct["CourseType"], autopct="%1.1f%%", startangle=90,
        colors=["#75001F", "#DC143C"], pctdistance=0.77,
        wedgeprops={"width": 0.42, "edgecolor": "#080808", "linewidth": 2},
        textprops={"color": "#F5F5F5"},
    )
    axes[0].text(0, 0, "60\nCourses", ha="center", va="center", fontsize=11, fontweight="bold", color="#F5F5F5")
    axes[0].set_title("Course Catalog: Free vs Paid", fontsize=12, fontweight="bold")

    axes[1].pie(
        ct["TotalEnrollments"], labels=ct["CourseType"], autopct="%1.2f%%", startangle=90,
        colors=["#75001F", "#DC143C"], pctdistance=0.77,
        wedgeprops={"width": 0.42, "edgecolor": "#080808", "linewidth": 2},
        textprops={"color": "#F5F5F5"},
    )
    axes[1].text(0, 0, "10,000\nEnrollments", ha="center", va="center", fontsize=10, fontweight="bold", color="#F5F5F5")
    axes[1].set_title("Enrollments: Free vs Paid", fontsize=12, fontweight="bold")
    plt.tight_layout()
    p = out_dir / "course_type_donut.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["course_type_donut"] = p

    # 3. Donut Chart — Payment Method (Paid Transactions Only)
    pm = results["payment_method_paid"]
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    ax.pie(
        pm["PaidTx"], labels=pm["PaymentMethod"], autopct="%1.2f%%", startangle=90,
        colors=["#DC143C", "#A5002B", "#F04462"], pctdistance=0.78,
        wedgeprops={"width": 0.42, "edgecolor": "#080808", "linewidth": 2},
        textprops={"color": "#F5F5F5"},
    )
    ax.text(0, 0, f"n = {int(pm['PaidTx'].sum()):,}\nPaid Tx", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#F5F5F5")
    ax.set_title("Payment Method Share (Paid Transactions Only)", fontsize=12.5, fontweight="bold")
    plt.tight_layout()
    p = out_dir / "payment_method_paid_donut.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["payment_method_paid_donut"] = p

    # 4. Bar Chart — Top 15 Popular Courses (by CourseID + CourseName)
    top15 = results["popular_courses"].head(15).copy()
    top15["Label"] = top15["CourseID"] + " — " + top15["CourseName"]
    fig, ax = plt.subplots(figsize=(10.5, 6.5))
    sns.barplot(
        data=top15, y="Label", x="TotalEnrollments", hue="CourseType",
        dodge=False, palette={"Free": "#75001F", "Paid": "#DC143C"}, ax=ax,
    )
    ax.set_title("Top 15 Most Enrolled Courses (Keyed by CourseID)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Total Enrollments")
    ax.set_ylabel("")
    ax.legend(title="Course Type", loc="lower right")
    plt.tight_layout()
    p = out_dir / "popular_courses_bar.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["popular_courses_bar"] = p

    # 5. Bar Chart — Category Enrollments & Revenue
    cat = results["category_summary"].sort_values("TotalRevenue", ascending=True)
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    axes[0].barh(cat["CourseCategory"], cat["Enrollments"], color="#A5002B")
    axes[0].set_title("Total Enrollments by Course Category", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Enrollments")

    axes[1].barh(cat["CourseCategory"], cat["TotalRevenue"], color="#DC143C")
    axes[1].set_title("Total Revenue by Course Category", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Revenue (Unit Unspecified)")
    plt.tight_layout()
    p = out_dir / "category_enrollment_revenue_bar.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["category_enrollment_revenue_bar"] = p

    # 6. Line Chart — Monthly Enrollments & Avg Daily Run-Rate
    mon = results["monthly"]
    fig, ax1 = plt.subplots(figsize=(11, 5.2))
    ax1.plot(mon["EnrollmentYearMonth"], mon["Enrollments"], marker="o", linewidth=2.5, color="#DC143C", markerfacecolor="#F04462", markeredgecolor="#FF8295", label="Monthly Total")
    ax1.set_ylabel("Total Enrollments", color="#F5F5F5")
    ax1.set_xlabel("Month (2025; 31st-of-month dates absent)")
    ax1.tick_params(axis="x", rotation=35)
    ax2 = ax1.twinx()
    ax2.plot(mon["EnrollmentYearMonth"], mon["AvgDailyEnrollments"], marker="s", linestyle="--", linewidth=1.8, color="#FF8295", label="Avg Daily Rate")
    ax2.set_ylabel("Avg Enrollments / Observed Day", color="#FF8295")
    ax1.set_title("Monthly Enrollment Trend & Daily Run-Rate (2025)", fontsize=13, fontweight="bold")
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
    plt.tight_layout()
    p = out_dir / "monthly_enrollment_line.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["monthly_enrollment_line"] = p

    # 7. Line Chart — Daily Enrollments with 7-Day Rolling Average
    daily = results["daily"].copy()
    daily["Rolling7"] = daily["Enrollments"].rolling(7, min_periods=1).mean()
    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.plot(daily["TransactionDate"], daily["Enrollments"], alpha=0.45, linewidth=1.0, color="#75001F", label="Daily Enrollments")
    ax.plot(daily["TransactionDate"], daily["Rolling7"], linewidth=2.4, color="#DC143C", label="7-Day Rolling Avg")
    ax.set_title("Daily Enrollment Trend — 2025 (358 Observed Dates)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Enrollments")
    ax.legend()
    plt.tight_layout()
    p = out_dir / "daily_enrollment_line.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["daily_enrollment_line"] = p

    # 8. Heatmap — Course Category x Course Level
    cl = results["category_level_crosstab"]
    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    sns.heatmap(cl, annot=True, fmt="d", cmap=CRIMSON_CMAP, linewidths=0.5, linecolor="#080808", ax=ax)
    ax.set_title("Enrollments Heatmap: Course Category × Course Level", fontsize=13, fontweight="bold")
    ax.set_xlabel("Course Level")
    ax.set_ylabel("Course Category")
    plt.tight_layout()
    p = out_dir / "category_level_heatmap.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["category_level_heatmap"] = p

    # 9. Box Plot — Paid Course Prices by Category
    paid_c = courses[courses["CourseType"] == "Paid"]
    fig, ax = plt.subplots(figsize=(11, 5.5))
    sns.boxplot(data=paid_c, x="CoursePrice", y="CourseCategory", hue="CourseCategory", legend=False, palette=CRIMSON_COLORWAY, ax=ax)
    ax.set_title("Paid Course Price Distribution by Category (n = 22 Paid Courses)", fontsize=13, fontweight="bold")
    ax.set_xlabel("CoursePrice (Unit Unspecified)")
    ax.set_ylabel("")
    plt.tight_layout()
    p = out_dir / "course_price_category_boxplot.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["course_price_category_boxplot"] = p

    # 10. Box Plot — Learner Enrollments by Cohort
    fig, ax = plt.subplots(figsize=(8, 4.8))
    sns.boxplot(data=learners, x="LearnerCohort", y="TotalEnrollments", hue="LearnerCohort", legend=False, palette=["#75001F", "#DC143C"], ax=ax)
    ax.set_title("Enrollments per Learner by Cohort (Standard vs. Power Users)", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Learner Cohort")
    ax.set_ylabel("Total Enrollments")
    plt.tight_layout()
    p = out_dir / "enrollment_count_cohort_boxplot.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["enrollment_count_cohort_boxplot"] = p

    # 11. Distribution Plot — Paid Transaction Amount Distribution
    paid_tx = master[master["IsPaidTransaction"]]
    fig, ax = plt.subplots(figsize=(9.5, 5))
    sns.histplot(paid_tx["Amount"], bins=20, kde=True, color="#DC143C", edgecolor="#080808", ax=ax)
    ax.axvline(paid_tx["Amount"].mean(), color="#FF8295", linestyle="--", linewidth=1.8, label=f"Mean ({paid_tx['Amount'].mean():.2f})")
    ax.axvline(paid_tx["Amount"].median(), color="#929292", linestyle=":", linewidth=1.8, label=f"Median ({paid_tx['Amount'].median():.2f})")
    ax.set_title("Transaction Amount Distribution (Paid Transactions, n = 3,597)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Transaction Amount (Unit Unspecified)")
    ax.set_ylabel("Transactions")
    ax.legend()
    plt.tight_layout()
    p = out_dir / "transaction_amount_distribution.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["transaction_amount_distribution"] = p

    # 12. Interactive Plotly HTML — Monthly Enrollment & Revenue
    fig_m = go.Figure()
    fig_m.add_trace(go.Bar(x=mon["EnrollmentYearMonth"], y=mon["Enrollments"], name="Monthly Enrollments", marker_color="#A5002B"))
    fig_m.add_trace(go.Scatter(x=mon["EnrollmentYearMonth"], y=mon["AvgDailyEnrollments"], name="Avg Daily Rate", yaxis="y2", mode="lines+markers", line=dict(color="#FF8295", width=3)))
    fig_m.update_layout(
        xaxis_title="Month (Note: 31st-of-month dates absent)",
        yaxis_title="Total Enrollments",
        yaxis2=dict(title="Avg Daily Enrollments", overlaying="y", side="right"),
    )
    apply_crimson_plotly(fig_m, height=440, title="EduPro Monthly Enrollments & Avg Daily Run-Rate (2025)")
    p = out_dir / "interactive_monthly_enrollment.html"
    fig_m.write_html(p, include_plotlyjs="cdn")
    saved["interactive_monthly_enrollment"] = p

    # 13. Interactive Plotly HTML — Category Enrollments vs Revenue
    fig_c = px.scatter(
        results["category_summary"],
        x="Enrollments",
        y="TotalRevenue",
        size="PaidTx",
        color="CourseCategory",
        hover_data=["Courses", "PaidTx", "FreeTx", "PaidSharePct", "AvgCourseRating"],
        color_discrete_sequence=CRIMSON_COLORWAY,
    )
    apply_crimson_plotly(fig_c, height=460, title="EduPro Course Categories: Enrollments vs. Total Revenue (Bubble Size = Paid Tx)")
    p = out_dir / "interactive_category_overview.html"
    fig_c.write_html(p, include_plotlyjs="cdn")
    saved["interactive_category_overview"] = p

    return saved


def run_enrollment_eda(
    processed_dir: Optional[Path] = None,
    charts_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Load processed datasets, compute course/enrollment stats, and save charts."""
    ensure_directories()
    pdir = Path(processed_dir) if processed_dir is not None else PROCESSED_DATA_DIR
    courses = pd.read_csv(pdir / "course_summary.csv")
    learners = pd.read_csv(pdir / "learner_summary.csv", parse_dates=["FirstEnrollmentDate", "LastEnrollmentDate"])
    master = pd.read_csv(pdir / "master_dataset.csv", parse_dates=["TransactionDate"])
    results = analyze_courses_and_enrollments(courses, master)
    charts = generate_enrollment_charts(courses, learners, master, results, charts_dir=charts_dir)
    return {"results": results, "charts": charts}
