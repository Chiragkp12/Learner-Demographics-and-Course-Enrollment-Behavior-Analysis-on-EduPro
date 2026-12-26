"""Learner demographic exploratory analysis and visualization module (Phase 5).

Uses the Phase 4 processed datasets (``learner_summary.csv`` and
``master_dataset.csv``) and saves static Matplotlib/Seaborn charts to
``outputs/charts/``.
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

from config.settings import CHARTS_DIR, PROCESSED_DATA_DIR, ensure_directories
from dashboard.components.crimson_theme import (
    CRIMSON_CMAP,
    CRIMSON_COLORWAY,
    apply_crimson_matplotlib,
)

sns.set_theme(style="darkgrid", palette=CRIMSON_COLORWAY)
apply_crimson_matplotlib()


def compute_descriptive_stats(series: pd.Series) -> Dict[str, Any]:
    """Compute core descriptive statistics including mode(s) for a numeric series."""
    s = pd.to_numeric(series, errors="coerce").dropna()
    modes = s.mode().tolist()
    return {
        "count": int(s.count()),
        "mean": round(float(s.mean()), 4),
        "median": round(float(s.median()), 4),
        "mode": [float(m) for m in modes[:3]],
        "std": round(float(s.std()), 4),
        "min": round(float(s.min()), 4),
        "q1": round(float(s.quantile(0.25)), 4),
        "q3": round(float(s.quantile(0.75)), 4),
        "max": round(float(s.max()), 4),
        "sum": round(float(s.sum()), 4),
    }


def analyze_demographics(
    learners: pd.DataFrame,
    master: pd.DataFrame,
) -> Dict[str, Any]:
    """Compute learner demographic tables and descriptive statistics."""
    age_stats = compute_descriptive_stats(learners["Age"])
    enroll_stats = compute_descriptive_stats(learners["TotalEnrollments"])
    spend_stats = compute_descriptive_stats(learners["TotalSpend"])

    gender_dist = (
        learners.groupby("Gender", as_index=False)
        .agg(
            Learners=("UserID", "count"),
            TotalEnrollments=("TotalEnrollments", "sum"),
            AvgEnrollments=("TotalEnrollments", "mean"),
            TotalSpend=("TotalSpend", "sum"),
            AvgSpend=("TotalSpend", "mean"),
        )
    )
    gender_dist["LearnerPct"] = (gender_dist["Learners"] / len(learners) * 100).round(2)
    gender_dist["AvgEnrollments"] = gender_dist["AvgEnrollments"].round(2)
    gender_dist["TotalSpend"] = gender_dist["TotalSpend"].round(2)
    gender_dist["AvgSpend"] = gender_dist["AvgSpend"].round(2)

    age_group_dist = (
        learners.groupby("AgeGroup", as_index=False)
        .agg(
            Learners=("UserID", "count"),
            TotalEnrollments=("TotalEnrollments", "sum"),
            AvgEnrollments=("TotalEnrollments", "mean"),
            TotalSpend=("TotalSpend", "sum"),
            AvgSpend=("TotalSpend", "mean"),
            PowerUsers=("LearnerCohort", lambda s: int((s == "Power User (9+ tx)").sum())),
        )
        .sort_values("AgeGroup")
    )
    age_group_dist["LearnerPct"] = (age_group_dist["Learners"] / len(learners) * 100).round(2)
    age_group_dist["AvgEnrollments"] = age_group_dist["AvgEnrollments"].round(2)
    age_group_dist["TotalSpend"] = age_group_dist["TotalSpend"].round(2)
    age_group_dist["AvgSpend"] = age_group_dist["AvgSpend"].round(2)
    age_group_dist["PowerUserPct"] = (
        age_group_dist["PowerUsers"] / age_group_dist["Learners"] * 100
    ).round(2)

    age_freq = (
        learners["Age"].value_counts().sort_index().rename_axis("Age").reset_index(name="Count")
    )

    domains = (
        learners["Email"].astype(str).str.split("@").str[-1]
        .value_counts()
        .rename_axis("Domain")
        .reset_index(name="Learners")
    )
    domains["Pct"] = (domains["Learners"] / len(learners) * 100).round(2)

    cohort_demo = (
        learners.groupby("LearnerCohort", as_index=False)
        .agg(
            Learners=("UserID", "count"),
            MeanAge=("Age", "mean"),
            MedianAge=("Age", "median"),
            FemalePct=("Gender", lambda s: (s == "Female").mean() * 100),
            TotalEnrollments=("TotalEnrollments", "sum"),
            TotalSpend=("TotalSpend", "sum"),
            MeanSpend=("TotalSpend", "mean"),
        )
        .round(2)
    )

    age_gender_crosstab = pd.crosstab(learners["AgeGroup"], learners["Gender"])
    age_category_crosstab = pd.crosstab(master["AgeGroup"], master["CourseCategory"])

    return {
        "age_stats": age_stats,
        "enrollment_per_learner_stats": enroll_stats,
        "spend_per_learner_stats": spend_stats,
        "gender_dist": gender_dist,
        "age_group_dist": age_group_dist,
        "age_freq": age_freq,
        "email_domains": domains,
        "cohort_demo": cohort_demo,
        "age_gender_crosstab": age_gender_crosstab,
        "age_category_crosstab": age_category_crosstab,
    }


def generate_demographic_charts(
    learners: pd.DataFrame,
    master: pd.DataFrame,
    results: Dict[str, Any],
    charts_dir: Optional[Path] = None,
) -> Dict[str, Path]:
    """Generate demographic static charts inside ``outputs/charts/``."""
    out_dir = Path(charts_dir) if charts_dir is not None else CHARTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: Dict[str, Path] = {}

    # 1. Histogram — Learner Age Distribution
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(learners["Age"], bins=21, kde=True, color="#DC143C", edgecolor="#080808", ax=ax)
    ax.axvline(learners["Age"].mean(), color="#FF8295", linestyle="--", linewidth=1.8, label=f"Mean ({learners['Age'].mean():.2f})")
    ax.axvline(learners["Age"].median(), color="#929292", linestyle=":", linewidth=1.8, label=f"Median ({learners['Age'].median():.1f})")
    ax.set_title("Learner Age Distribution (n = 3,000)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Age (Years)")
    ax.set_ylabel("Number of Learners")
    ax.legend()
    plt.tight_layout()
    p = out_dir / "learner_age_histogram.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["learner_age_histogram"] = p

    # 2. Donut Chart — Learner Gender Distribution
    gdf = results["gender_dist"]
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    wedges, texts, autotexts = ax.pie(
        gdf["Learners"],
        labels=gdf["Gender"],
        autopct="%1.2f%%",
        startangle=90,
        colors=["#DC143C", "#75001F"],
        pctdistance=0.78,
        wedgeprops={"width": 0.42, "edgecolor": "#080808", "linewidth": 2},
        textprops={"color": "#F5F5F5"},
    )
    ax.text(0, 0, f"n = {len(learners):,}\nLearners", ha="center", va="center", fontsize=11, fontweight="bold")
    ax.set_title("Learner Gender Distribution", fontsize=13, fontweight="bold")
    plt.tight_layout()
    p = out_dir / "gender_distribution_donut.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["gender_distribution_donut"] = p

    # 3. Bar Chart — Age Group Distribution (Learners & Total Revenue)
    ag = results["age_group_dist"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    short_labels = [lbl.split(" (")[0] for lbl in ag["AgeGroup"]]
    bars = axes[0].bar(short_labels, ag["Learners"], color="#DC143C", edgecolor="#080808")
    axes[0].set_title("Learners by Age Group", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Age Group")
    axes[0].set_ylabel("Number of Learners")
    for bar, pct in zip(bars, ag["LearnerPct"]):
        axes[0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 15, f"{pct:.1f}%", ha="center", fontsize=9, color="#F5F5F5")

    bars2 = axes[1].bar(short_labels, ag["TotalSpend"], color="#A5002B", edgecolor="#080808")
    axes[1].set_title("Total Revenue by Age Group (Unit Unspecified)", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Age Group")
    axes[1].set_ylabel("Total Spend")
    for bar in bars2:
        axes[1].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 3000, f"{bar.get_height():,.0f}", ha="center", fontsize=8.5, color="#F5F5F5")
    plt.tight_layout()
    p = out_dir / "age_group_bar.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["age_group_bar"] = p

    # 4. Heatmap — Age Group x Course Category Enrollments
    ct = results["age_category_crosstab"].copy()
    ct.index = [idx.split(" (")[0] for idx in ct.index]
    fig, ax = plt.subplots(figsize=(12, 5.5))
    sns.heatmap(ct, annot=True, fmt="d", cmap=CRIMSON_CMAP, linewidths=0.5, linecolor="#080808", ax=ax)
    ax.set_title("Enrollment Count Heatmap: Age Group × Course Category", fontsize=13, fontweight="bold")
    ax.set_xlabel("Course Category")
    ax.set_ylabel("Age Group")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    p = out_dir / "age_group_category_heatmap.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["age_group_category_heatmap"] = p

    # 5. Distribution Plot — Learner Enrollment Count (Bimodal Cohort)
    fig, ax = plt.subplots(figsize=(9.5, 5))
    sns.countplot(x="TotalEnrollments", data=learners, hue="LearnerCohort", dodge=False, palette=["#75001F", "#DC143C"], ax=ax)
    ax.set_title("Learner Enrollment Count Distribution (Zero Users at 5–8 Tx)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Total Enrollments per Learner")
    ax.set_ylabel("Number of Learners")
    ax.legend(title="Cohort")
    plt.tight_layout()
    p = out_dir / "learner_enrollment_distribution.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["learner_enrollment_distribution"] = p

    return saved


def run_demographic_eda(
    processed_dir: Optional[Path] = None,
    charts_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Load processed datasets, compute demographic stats, and save charts."""
    ensure_directories()
    pdir = Path(processed_dir) if processed_dir is not None else PROCESSED_DATA_DIR
    learners = pd.read_csv(pdir / "learner_summary.csv", parse_dates=["FirstEnrollmentDate", "LastEnrollmentDate"])
    master = pd.read_csv(pdir / "master_dataset.csv", parse_dates=["TransactionDate"])
    results = analyze_demographics(learners, master)
    charts = generate_demographic_charts(learners, master, results, charts_dir=charts_dir)
    return {"results": results, "charts": charts}
