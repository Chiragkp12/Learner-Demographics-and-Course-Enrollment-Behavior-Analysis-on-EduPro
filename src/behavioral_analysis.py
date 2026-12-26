"""Advanced behavioral segmentation and demographics-vs-preference analysis (Phase 6).

All functions are reusable and strictly descriptive: the EduPro dataset does
not measure course completion, retention, or learning outcomes, so metrics
describe enrollment transactions only.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from config.settings import (
    CHARTS_DIR,
    POWER_USER_MIN_TRANSACTIONS,
    PROCESSED_DATA_DIR,
    ensure_directories,
)
from dashboard.components.crimson_theme import (
    CRIMSON_COLORWAY,
    apply_crimson_matplotlib,
)

sns.set_theme(style="darkgrid", palette=CRIMSON_COLORWAY)
apply_crimson_matplotlib()


def _crosstab_counts_and_pct(
    master: pd.DataFrame,
    row_col: str,
    col_col: str,
) -> Dict[str, pd.DataFrame]:
    """Return both raw enrollment counts and row-wise percentages."""
    counts = pd.crosstab(master[row_col], master[col_col])
    pcts = pd.crosstab(master[row_col], master[col_col], normalize="index").mul(100).round(2)
    return {"counts": counts, "row_pct": pcts}


def analyze_demographics_vs_preferences(
    master: pd.DataFrame,
) -> Dict[str, Dict[str, pd.DataFrame]]:
    """Module 3: Cross-tabulate learner demographics against course attributes."""
    return {
        "age_group_vs_category": _crosstab_counts_and_pct(master, "AgeGroup", "CourseCategory"),
        "gender_vs_category": _crosstab_counts_and_pct(master, "UserGender", "CourseCategory"),
        "age_group_vs_level": _crosstab_counts_and_pct(master, "AgeGroup", "CourseLevel"),
        "gender_vs_level": _crosstab_counts_and_pct(master, "UserGender", "CourseLevel"),
        "age_group_vs_type": _crosstab_counts_and_pct(master, "AgeGroup", "CourseType"),
        "gender_vs_type": _crosstab_counts_and_pct(master, "UserGender", "CourseType"),
    }


def compute_gini(values: pd.Series) -> float:
    """Compute the Gini coefficient for a non-negative numeric series."""
    arr = np.sort(np.asarray(values, dtype=float))
    if arr.size == 0 or arr.sum() == 0:
        return 0.0
    n = arr.size
    index = np.arange(1, n + 1)
    return round(float((2 * np.sum(index * arr) / (n * np.sum(arr))) - (n + 1) / n), 4)


def analyze_enrollment_behavior(
    learners: pd.DataFrame,
    master: pd.DataFrame,
) -> Dict[str, Any]:
    """Module 4: Learner enrollment intensity, activity segments, and concentration."""
    enr = learners["TotalEnrollments"]
    single = learners[enr == 1]
    multi = learners[enr >= 2]
    moderate = learners[(enr >= 2) & (enr < POWER_USER_MIN_TRANSACTIONS)]
    highly_active = learners[enr >= POWER_USER_MIN_TRANSACTIONS]

    segments = pd.DataFrame([
        {
            "Segment": "Single-course (1 tx)",
            "Learners": int(len(single)),
            "LearnerPct": round(len(single) / len(learners) * 100, 2),
            "TotalEnrollments": int(single["TotalEnrollments"].sum()),
            "EnrollmentPct": round(single["TotalEnrollments"].sum() / len(master) * 100, 2),
            "TotalSpend": round(float(single["TotalSpend"].sum()), 2),
            "SpendPct": round(float(single["TotalSpend"].sum() / master["Amount"].sum() * 100), 2),
        },
        {
            "Segment": "Moderate multi-course (2-4 tx)",
            "Learners": int(len(moderate)),
            "LearnerPct": round(len(moderate) / len(learners) * 100, 2),
            "TotalEnrollments": int(moderate["TotalEnrollments"].sum()),
            "EnrollmentPct": round(moderate["TotalEnrollments"].sum() / len(master) * 100, 2),
            "TotalSpend": round(float(moderate["TotalSpend"].sum()), 2),
            "SpendPct": round(float(moderate["TotalSpend"].sum() / master["Amount"].sum() * 100), 2),
        },
        {
            "Segment": "Highly active / Power (9-16 tx)",
            "Learners": int(len(highly_active)),
            "LearnerPct": round(len(highly_active) / len(learners) * 100, 2),
            "TotalEnrollments": int(highly_active["TotalEnrollments"].sum()),
            "EnrollmentPct": round(highly_active["TotalEnrollments"].sum() / len(master) * 100, 2),
            "TotalSpend": round(float(highly_active["TotalSpend"].sum()), 2),
            "SpendPct": round(float(highly_active["TotalSpend"].sum() / master["Amount"].sum() * 100), 2),
        },
    ])

    # Concentration metrics (top 10%, top 20%, Gini)
    sorted_enr = enr.sort_values(ascending=False)
    n = len(sorted_enr)
    top_10_share = round(float(sorted_enr.head(int(round(n * 0.10))).sum() / sorted_enr.sum() * 100), 2)
    top_20_share = round(float(sorted_enr.head(int(round(n * 0.20))).sum() / sorted_enr.sum() * 100), 2)

    monthly_by_cohort = (
        master.groupby(["EnrollmentYearMonth", "LearnerCohort"], as_index=False)
        .agg(Enrollments=("TransactionID", "count"), Revenue=("Amount", "sum"))
        .sort_values("EnrollmentYearMonth")
    )
    monthly_by_cohort["Revenue"] = monthly_by_cohort["Revenue"].round(2)

    return {
        "avg_courses_per_learner": round(float(enr.mean()), 4),
        "median_courses_per_learner": round(float(enr.median()), 4),
        "single_course_learners": int(len(single)),
        "multiple_course_learners": int(len(multi)),
        "highly_active_learners": int(len(highly_active)),
        "enrollment_gini": compute_gini(enr),
        "top_10pct_learner_enrollment_share_pct": top_10_share,
        "top_20pct_learner_enrollment_share_pct": top_20_share,
        "activity_segments": segments,
        "monthly_by_cohort": monthly_by_cohort,
    }


def generate_behavioral_charts(
    prefs: Dict[str, Dict[str, pd.DataFrame]],
    behavior: Dict[str, Any],
    charts_dir: Optional[Path] = None,
) -> Dict[str, Path]:
    """Generate key behavioral and demographic-vs-preference charts."""
    out_dir = Path(charts_dir) if charts_dir is not None else CHARTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: Dict[str, Path] = {}

    # 1. Stacked % bar — Age Group vs Course Level
    lvl_pct = prefs["age_group_vs_level"]["row_pct"].copy()
    lvl_pct.index = [i.split(" (")[0] for i in lvl_pct.index]
    fig, ax = plt.subplots(figsize=(9.5, 5))
    lvl_pct.plot(kind="bar", stacked=True, color=["#75001F", "#DC143C", "#FF8295"], ax=ax)
    ax.set_title("Course Level Share (%) by Learner Age Group", fontsize=13, fontweight="bold")
    ax.set_xlabel("Age Group")
    ax.set_ylabel("Percentage of Enrollments (%)")
    ax.legend(title="Course Level", bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.xticks(rotation=0)
    plt.tight_layout()
    p = out_dir / "age_group_vs_level_pct.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["age_group_vs_level_pct"] = p

    # 2. Stacked % bar — Age Group vs Course Type (Free vs Paid)
    type_pct = prefs["age_group_vs_type"]["row_pct"].copy()
    type_pct.index = [i.split(" (")[0] for i in type_pct.index]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    type_pct.plot(kind="bar", stacked=True, color=["#75001F", "#DC143C"], ax=ax)
    ax.set_title("Free vs Paid Enrollment Share (%) by Age Group", fontsize=13, fontweight="bold")
    ax.set_xlabel("Age Group")
    ax.set_ylabel("Percentage of Enrollments (%)")
    ax.legend(title="Course Type", bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.xticks(rotation=0)
    plt.tight_layout()
    p = out_dir / "age_group_vs_type_pct.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["age_group_vs_type_pct"] = p

    # 3. Monthly enrollment trend split by cohort
    mbc = behavior["monthly_by_cohort"]
    fig, ax = plt.subplots(figsize=(11, 5))
    sns.lineplot(
        data=mbc, x="EnrollmentYearMonth", y="Enrollments",
        hue="LearnerCohort", marker="o", linewidth=2.2, ax=ax,
    )
    ax.set_title("Monthly Enrollments by Learner Cohort (2025)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Month (31st-of-month dates absent)")
    ax.set_ylabel("Enrollments")
    plt.xticks(rotation=35)
    plt.tight_layout()
    p = out_dir / "monthly_enrollments_by_cohort.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["monthly_enrollments_by_cohort"] = p

    return saved


def run_behavioral_analysis(
    processed_dir: Optional[Path] = None,
    charts_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Execute Module 3 & Module 4 reusable analysis pipeline."""
    ensure_directories()
    pdir = Path(processed_dir) if processed_dir is not None else PROCESSED_DATA_DIR
    learners = pd.read_csv(pdir / "learner_summary.csv", parse_dates=["FirstEnrollmentDate", "LastEnrollmentDate"])
    master = pd.read_csv(pdir / "master_dataset.csv", parse_dates=["TransactionDate"])
    prefs = analyze_demographics_vs_preferences(master)
    behavior = analyze_enrollment_behavior(learners, master)
    charts = generate_behavioral_charts(prefs, behavior, charts_dir=charts_dir)
    return {"preferences": prefs, "behavior": behavior, "charts": charts}
