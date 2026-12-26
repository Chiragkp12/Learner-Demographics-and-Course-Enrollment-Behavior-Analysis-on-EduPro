"""Teacher workload, expertise, experience, and rating analysis module (Phase 6).

Clearly distinguishes ``TeacherRating`` from ``CourseRating`` and segments the
two dominant teachers (``TC00040``, ``TC00042``) separately from the remaining
58 teachers so platform-wide averages are not distorted.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from config.settings import CHARTS_DIR, PROCESSED_DATA_DIR, ensure_directories
from dashboard.components.crimson_theme import (
    CRIMSON_COLORWAY,
    apply_crimson_matplotlib,
)

sns.set_theme(style="darkgrid", palette=CRIMSON_COLORWAY)
apply_crimson_matplotlib()


def analyze_teachers(
    teachers: pd.DataFrame,
    master: pd.DataFrame,
) -> Dict[str, Any]:
    """Analyze teacher expertise, experience, ratings, and associated enrollments."""
    expertise_summary = (
        teachers.groupby("Expertise", as_index=False)
        .agg(
            Teachers=("TeacherID", "count"),
            AvgExperience=("YearsOfExperience", "mean"),
            AvgTeacherRating=("TeacherRating", "mean"),
            TotalTransactions=("TotalTransactions", "sum"),
            TotalRevenue=("TotalRevenue", "sum"),
            AvgExpertiseMatchRate=("ExpertiseMatchRate", "mean"),
        )
        .sort_values("TotalTransactions", ascending=False)
        .round(2)
    )

    exp_stats = {
        "mean": round(float(teachers["YearsOfExperience"].mean()), 2),
        "median": round(float(teachers["YearsOfExperience"].median()), 2),
        "std": round(float(teachers["YearsOfExperience"].std()), 2),
        "min": int(teachers["YearsOfExperience"].min()),
        "max": int(teachers["YearsOfExperience"].max()),
    }
    rating_stats = {
        "mean": round(float(teachers["TeacherRating"].mean()), 2),
        "median": round(float(teachers["TeacherRating"].median()), 2),
        "std": round(float(teachers["TeacherRating"].std()), 2),
        "min": float(teachers["TeacherRating"].min()),
        "max": float(teachers["TeacherRating"].max()),
    }

    # Dominant 2 vs Remaining 58 teachers
    cohort_split = (
        teachers.groupby("IsDominantTeacher", as_index=False)
        .agg(
            Teachers=("TeacherID", "count"),
            AvgExperience=("YearsOfExperience", "mean"),
            AvgTeacherRating=("TeacherRating", "mean"),
            TotalTransactions=("TotalTransactions", "sum"),
            MedianTxPerTeacher=("TotalTransactions", "median"),
            MeanTxPerTeacher=("TotalTransactions", "mean"),
            TotalRevenue=("TotalRevenue", "sum"),
            AvgExpertiseMatchRate=("ExpertiseMatchRate", "mean"),
        )
        .round(2)
    )
    cohort_split["Group"] = cohort_split["IsDominantTeacher"].map(
        {True: "Top 2 Dominant (TC00040, TC00042)", False: "Other 58 Teachers"}
    )

    top_10 = (
        teachers[
            [
                "TeacherID", "TeacherName", "Expertise", "YearsOfExperience",
                "TeacherRating", "TotalTransactions", "UniqueCourses",
                "TotalRevenue", "ExpertiseMatchRate",
            ]
        ]
        .sort_values("TotalTransactions", ascending=False)
        .head(10)
        .reset_index(drop=True)
    )
    bottom_10 = (
        teachers[
            [
                "TeacherID", "TeacherName", "Expertise", "YearsOfExperience",
                "TeacherRating", "TotalTransactions", "UniqueCourses",
                "TotalRevenue", "ExpertiseMatchRate",
            ]
        ]
        .sort_values("TotalTransactions", ascending=True)
        .head(10)
        .reset_index(drop=True)
    )

    overall_expertise_match_pct = round(float(master["IsExpertiseMatch"].mean() * 100), 2)
    other_58_match_pct = round(
        float(master.loc[~master["IsDominantTeacher"], "IsExpertiseMatch"].mean() * 100), 2
    )

    return {
        "experience_stats": exp_stats,
        "teacher_rating_stats": rating_stats,
        "expertise_summary": expertise_summary,
        "dominant_vs_other_split": cohort_split,
        "top_10_teachers": top_10,
        "bottom_10_teachers": bottom_10,
        "overall_expertise_match_pct": overall_expertise_match_pct,
        "other_58_expertise_match_pct": other_58_match_pct,
    }


def generate_teacher_charts(
    teachers: pd.DataFrame,
    results: Dict[str, Any],
    charts_dir: Optional[Path] = None,
) -> Dict[str, Path]:
    """Generate teacher workload and rating charts inside ``outputs/charts/``."""
    out_dir = Path(charts_dir) if charts_dir is not None else CHARTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: Dict[str, Path] = {}

    # 1. Top 12 Teachers by Associated Enrollments (showing extreme concentration)
    top12 = teachers.sort_values("TotalTransactions", ascending=False).head(12).copy()
    top12["Label"] = top12["TeacherID"] + " — " + top12["TeacherName"]
    fig, ax = plt.subplots(figsize=(10.5, 6))
    colors = ["#DC143C" if d else "#75001F" for d in top12["IsDominantTeacher"]]
    ax.barh(top12["Label"][::-1], top12["TotalTransactions"][::-1], color=colors[::-1])
    ax.set_title("Top 12 Teachers by Associated Enrollments (Concentration Skew)", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Associated Transactions")
    plt.tight_layout()
    p = out_dir / "teacher_workload_top12.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["teacher_workload_top12"] = p

    # 2. Teacher Experience vs TeacherRating (size = TotalTransactions)
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    sns.scatterplot(
        data=teachers, x="YearsOfExperience", y="TeacherRating",
        size="TotalTransactions", sizes=(40, 800), hue="IsDominantTeacher",
        palette={False: "#75001F", True: "#DC143C"}, alpha=0.88, ax=ax,
    )
    ax.set_title("Teacher Experience vs. TeacherRating (Bubble = Associated Tx)", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Years of Experience")
    ax.set_ylabel("TeacherRating (1–5, distinct from CourseRating)")
    ax.legend(title="Dominant Top-2", bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.tight_layout()
    p = out_dir / "teacher_experience_vs_rating.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["teacher_experience_vs_rating"] = p

    return saved


def run_teacher_analysis(
    processed_dir: Optional[Path] = None,
    charts_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Execute Module 5 teacher analysis and save charts."""
    ensure_directories()
    pdir = Path(processed_dir) if processed_dir is not None else PROCESSED_DATA_DIR
    teachers = pd.read_csv(pdir / "teacher_summary.csv")
    master = pd.read_csv(pdir / "master_dataset.csv", parse_dates=["TransactionDate"])
    results = analyze_teachers(teachers, master)
    charts = generate_teacher_charts(teachers, results, charts_dir=charts_dir)
    return {"results": results, "charts": charts}
