"""Statistical analysis module for EduPro Analytics (Phase 7).

Uses SciPy, Pandas, and Statsmodels to compute:
- Descriptive statistics for core numerical variables
- Chi-square tests of independence with Cramér's V effect sizes
- Multiple-comparison correction (Holm-Bonferroni & Bonferroni)
- Meaningful numerical correlations (Pearson r and Spearman rho; no ID columns)

Explicitly documents sample size, independence assumptions (learners can
appear up to 16 times in transaction rows), and non-causal interpretation.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
from statsmodels.stats.multitest import multipletests

from config.settings import CHARTS_DIR, PROCESSED_DATA_DIR, REPORTS_DIR, ensure_directories
from dashboard.components.crimson_theme import (
    CRIMSON_DIVERGING_CMAP,
    apply_crimson_matplotlib,
)

apply_crimson_matplotlib()

ALPHA = 0.05


def describe_series(series: pd.Series) -> Dict[str, Any]:
    """Compute descriptive statistics including skewness and kurtosis."""
    s = pd.to_numeric(series, errors="coerce").dropna()
    modes = s.mode().tolist()
    return {
        "n": int(s.count()),
        "mean": round(float(s.mean()), 4),
        "median": round(float(s.median()), 4),
        "mode": [round(float(m), 4) for m in modes[:3]],
        "std": round(float(s.std()), 4),
        "variance": round(float(s.var()), 4),
        "min": round(float(s.min()), 4),
        "q1": round(float(s.quantile(0.25)), 4),
        "q3": round(float(s.quantile(0.75)), 4),
        "iqr": round(float(s.quantile(0.75) - s.quantile(0.25)), 4),
        "max": round(float(s.max()), 4),
        "skewness": round(float(s.skew()), 4),
        "kurtosis": round(float(s.kurtosis()), 4),
    }


def cramers_v(chi2_stat: float, n: int, r: int, c: int) -> float:
    """Compute Cramér's V effect size for a contingency table."""
    min_dim = min(r - 1, c - 1)
    if n <= 0 or min_dim <= 0:
        return 0.0
    return round(float(np.sqrt(chi2_stat / (n * min_dim))), 4)


def interpret_cramers_v(v: float, df_min: int) -> str:
    """Interpret Cramér's V using Cohen's (1988) df*-adjusted thresholds."""
    if df_min <= 1:
        small, medium, large = 0.10, 0.30, 0.50
    elif df_min == 2:
        small, medium, large = 0.07, 0.21, 0.35
    else:
        small, medium, large = 0.06, 0.17, 0.29
    if v < small:
        return "Negligible"
    if v < medium:
        return "Small"
    if v < large:
        return "Medium"
    return "Large"


def run_chi_square_test(
    df: pd.DataFrame,
    row_col: str,
    col_col: str,
    research_question: str,
    alpha: float = ALPHA,
) -> Dict[str, Any]:
    """Run Pearson's Chi-square test of independence and compute Cramér's V."""
    ct = pd.crosstab(df[row_col], df[col_col])
    chi2, p_value, dof, expected = stats.chi2_contingency(ct)
    n = int(ct.to_numpy().sum())
    r, c = ct.shape
    v = cramers_v(float(chi2), n, r, c)
    df_min = min(r - 1, c - 1)
    min_expected = float(expected.min())
    pct_below_5 = float((expected < 5).mean() * 100)

    reject = bool(p_value < alpha)
    effect_label = interpret_cramers_v(v, df_min)

    return {
        "test_name": f"{row_col} vs. {col_col}",
        "row_variable": row_col,
        "col_variable": col_col,
        "research_question": research_question,
        "null_hypothesis": f"{row_col} and {col_col} are independent (no association in enrollment distribution).",
        "alternative_hypothesis": f"{row_col} and {col_col} are not independent (enrollment distribution differs across groups).",
        "n": n,
        "table_shape": [int(r), int(c)],
        "chi2_statistic": round(float(chi2), 4),
        "degrees_of_freedom": int(dof),
        "p_value": float(p_value),
        "alpha": alpha,
        "reject_null_raw": reject,
        "cramers_v": v,
        "effect_size_label": effect_label,
        "min_expected_cell": round(min_expected, 2),
        "pct_expected_cells_below_5": round(pct_below_5, 2),
        "interpretation": (
            f"Statistically significant at alpha={alpha} (p={p_value:.4g}), "
            f"with a {effect_label.lower()} effect size (Cramér's V={v:.4f})."
            if reject
            else f"No statistically significant association at alpha={alpha} (p={p_value:.4g}); "
            f"effect size is {effect_label.lower()} (Cramér's V={v:.4f})."
        ),
    }


def compute_pairwise_correlations(
    df: pd.DataFrame,
    pairs: List[Tuple[str, str]],
    label: str,
) -> List[Dict[str, Any]]:
    """Compute Pearson r and Spearman rho for meaningful numeric variable pairs."""
    rows: List[Dict[str, Any]] = []
    for x_col, y_col in pairs:
        sub = df[[x_col, y_col]].dropna()
        x = pd.to_numeric(sub[x_col], errors="coerce")
        y = pd.to_numeric(sub[y_col], errors="coerce")
        valid = x.notna() & y.notna()
        xv, yv = x[valid], y[valid]
        pr, pp = stats.pearsonr(xv, yv)
        sr, sp = stats.spearmanr(xv, yv)
        rows.append({
            "scope": label,
            "var_x": x_col,
            "var_y": y_col,
            "n": int(len(xv)),
            "pearson_r": round(float(pr), 4),
            "pearson_p": round(float(pp), 6),
            "spearman_rho": round(float(sr), 4),
            "spearman_p": round(float(sp), 6),
        })
    return rows


def generate_correlation_heatmaps(
    courses: pd.DataFrame,
    teachers: pd.DataFrame,
    learners: pd.DataFrame,
    charts_dir: Optional[Path] = None,
) -> Path:
    """Save side-by-side Pearson correlation heatmaps for numeric features (no IDs)."""
    out_dir = Path(charts_dir) if charts_dir is not None else CHARTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 3, figsize=(16.5, 4.8))
    c_cols = ["CoursePrice", "CourseDuration", "CourseRating", "TotalEnrollments", "TotalRevenue"]
    t_cols = ["Age", "YearsOfExperience", "TeacherRating", "TotalTransactions", "TotalRevenue"]
    l_cols = ["Age", "TotalEnrollments", "PaidEnrollments", "TotalSpend"]

    sns.heatmap(courses[c_cols].corr(), annot=True, fmt=".2f", cmap=CRIMSON_DIVERGING_CMAP, vmin=-1, vmax=1, ax=axes[0], cbar=False)
    axes[0].set_title("Courses (n = 60)", fontsize=12, fontweight="bold")

    sns.heatmap(teachers[t_cols].corr(), annot=True, fmt=".2f", cmap=CRIMSON_DIVERGING_CMAP, vmin=-1, vmax=1, ax=axes[1], cbar=False)
    axes[1].set_title("Teachers — All (n = 60)", fontsize=12, fontweight="bold")

    sns.heatmap(learners[l_cols].corr(), annot=True, fmt=".2f", cmap=CRIMSON_DIVERGING_CMAP, vmin=-1, vmax=1, ax=axes[2])
    axes[2].set_title("Learners (n = 3,000)", fontsize=12, fontweight="bold")

    plt.suptitle("Pearson Correlation Heatmaps (Meaningful Numeric Variables Only)", fontsize=13.5, fontweight="bold", y=1.02)
    plt.tight_layout()
    out_path = out_dir / "correlation_heatmaps.png"
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path


def run_statistical_analysis(
    processed_dir: Optional[Path] = None,
    reports_dir: Optional[Path] = None,
    charts_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Execute full Phase 7 statistical analysis pipeline and export reports."""
    ensure_directories()
    pdir = Path(processed_dir) if processed_dir is not None else PROCESSED_DATA_DIR
    rdir = Path(reports_dir) if reports_dir is not None else REPORTS_DIR
    rdir.mkdir(parents=True, exist_ok=True)

    master = pd.read_csv(pdir / "master_dataset.csv", parse_dates=["TransactionDate"])
    learners = pd.read_csv(pdir / "learner_summary.csv", parse_dates=["FirstEnrollmentDate", "LastEnrollmentDate"])
    courses = pd.read_csv(pdir / "course_summary.csv")
    teachers = pd.read_csv(pdir / "teacher_summary.csv")

    # 1. Descriptive Statistics
    descriptive = {
        "Learner Age (n=3,000)": describe_series(learners["Age"]),
        "Course Price — All (n=60)": describe_series(courses["CoursePrice"]),
        "Course Price — Paid Only (n=22)": describe_series(courses.loc[courses["CourseType"] == "Paid", "CoursePrice"]),
        "Course Rating (n=60)": describe_series(courses["CourseRating"]),
        "Teacher Rating (n=60)": describe_series(teachers["TeacherRating"]),
        "Enrollment Count per Learner (n=3,000)": describe_series(learners["TotalEnrollments"]),
        "Enrollment Count per Course (n=60)": describe_series(courses["TotalEnrollments"]),
        "Transaction Amount — All (n=10,000)": describe_series(master["Amount"]),
        "Transaction Amount — Paid Only (n=3,597)": describe_series(master.loc[master["IsPaidTransaction"], "Amount"]),
    }

    # 2. Chi-square tests of independence (m = 4 requested tests)
    tests = [
        run_chi_square_test(
            master, "UserGender", "CourseCategory",
            "Is there an association between learner gender and enrolled course category?",
        ),
        run_chi_square_test(
            master, "AgeGroup", "CourseCategory",
            "Is there an association between learner age group and enrolled course category?",
        ),
        run_chi_square_test(
            master, "UserGender", "CourseLevel",
            "Is there an association between learner gender and enrolled course level?",
        ),
        run_chi_square_test(
            master, "AgeGroup", "CourseLevel",
            "Is there an association between learner age group and enrolled course level?",
        ),
    ]

    # Multiple-comparison adjustment across the 4 tests
    raw_ps = [t["p_value"] for t in tests]
    reject_holm, p_holm, _, _ = multipletests(raw_ps, alpha=ALPHA, method="holm")
    reject_bonf, p_bonf, _, _ = multipletests(raw_ps, alpha=ALPHA, method="bonferroni")
    for t, rh, ph, rb, pb in zip(tests, reject_holm, p_holm, reject_bonf, p_bonf):
        t["p_value_holm"] = float(ph)
        t["reject_null_holm"] = bool(rh)
        t["p_value_bonferroni"] = float(pb)
        t["reject_null_bonferroni"] = bool(rb)

    # 3. Correlation Analysis (meaningful numeric pairs only — zero IDs)
    correlations: List[Dict[str, Any]] = []
    correlations.extend(compute_pairwise_correlations(
        courses,
        [
            ("CoursePrice", "CourseRating"),
            ("CoursePrice", "TotalEnrollments"),
            ("CoursePrice", "CourseDuration"),
            ("CourseDuration", "CourseRating"),
            ("CourseDuration", "TotalEnrollments"),
            ("CourseRating", "TotalEnrollments"),
        ],
        "Courses (n=60)",
    ))
    correlations.extend(compute_pairwise_correlations(
        teachers,
        [
            ("YearsOfExperience", "TeacherRating"),
            ("YearsOfExperience", "TotalTransactions"),
            ("TeacherRating", "TotalTransactions"),
            ("Age", "YearsOfExperience"),
        ],
        "Teachers — All (n=60)",
    ))
    other_teachers = teachers[~teachers["IsDominantTeacher"]]
    correlations.extend(compute_pairwise_correlations(
        other_teachers,
        [
            ("YearsOfExperience", "TeacherRating"),
            ("YearsOfExperience", "TotalTransactions"),
            ("TeacherRating", "TotalTransactions"),
            ("Age", "YearsOfExperience"),
        ],
        "Teachers — Excl. Top 2 (n=58)",
    ))
    correlations.extend(compute_pairwise_correlations(
        learners,
        [
            ("Age", "TotalEnrollments"),
            ("Age", "TotalSpend"),
            ("TotalEnrollments", "TotalSpend"),
        ],
        "Learners (n=3,000)",
    ))

    # 4. Heatmap chart
    heatmap_path = generate_correlation_heatmaps(courses, teachers, learners, charts_dir=charts_dir)

    # 5. Markdown Report
    lines: List[str] = [
        "# EduPro Statistical Analysis Report (Phase 7)",
        "",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Significance Level:** $\\alpha = {ALPHA}$ (with Holm-Bonferroni and Bonferroni adjustments across $m = {len(tests)}$ Chi-square tests)  ",
        f"**Correlation Visual:** `outputs/charts/{heatmap_path.name}`",
        "",
        "> **Methodological & Causality Notice:**",
        "> - **Independence assumption:** Transaction-level Chi-square tests (`n = 10,000`) treat each enrollment row as an observation, although learners contribute between `1` and `16` enrollments (with `454` power users contributing `60.86%` of rows). Within-learner clustering can slightly inflate test statistics and understate p-values.",
        "> - **Sample size & effect size:** At `n = 10,000`, even tiny differences can appear statistically significant. Always evaluate **Cramér's V** alongside p-values.",
        "> - **No causation:** Statistical association does **not** imply causation.",
        "",
        "## 1. Descriptive Statistics",
        "",
        "| Variable | n | Mean | Median | Mode | Std Dev | Min | Q1 | Q3 | Max | Skewness | Kurtosis |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for label, st in descriptive.items():
        mode_str = ", ".join(str(m) for m in st["mode"])
        lines.append(
            f"| {label} | {st['n']:,} | {st['mean']:.2f} | {st['median']:.2f} | {mode_str} | "
            f"{st['std']:.2f} | {st['min']:.2f} | {st['q1']:.2f} | {st['q3']:.2f} | {st['max']:.2f} | "
            f"{st['skewness']:.2f} | {st['kurtosis']:.2f} |"
        )

    lines.extend(["", "## 2. Categorical Association — Chi-Square Tests of Independence", ""])
    for t in tests:
        lines.extend([
            f"### {t['test_name']}",
            f"- **Research question:** {t['research_question']}",
            f"- **Null hypothesis ($H_0$):** {t['null_hypothesis']}",
            f"- **Alternative hypothesis ($H_1$):** {t['alternative_hypothesis']}",
            f"- **Sample size ($n$):** `{t['n']:,}` | **Table shape:** `{t['table_shape'][0]} × {t['table_shape'][1]}` | **Min expected cell:** `{t['min_expected_cell']}` (`{t['pct_expected_cells_below_5']}%` cells < 5)",
            f"- **Test statistic ($\\chi^2$):** `{t['chi2_statistic']:.4f}` | **Degrees of freedom:** `{t['degrees_of_freedom']}`",
            f"- **Raw p-value:** `{t['p_value']:.4f}` | **Holm-adjusted p-value:** `{t['p_value_holm']:.4f}` | **Bonferroni-adjusted p-value:** `{t['p_value_bonferroni']:.4f}`",
            f"- **Significance ($\\alpha = {t['alpha']}$):** Raw reject $H_0$ = `{t['reject_null_raw']}` | Holm reject $H_0$ = `{t['reject_null_holm']}` | Bonferroni reject $H_0$ = `{t['reject_null_bonferroni']}`",
            f"- **Effect size (Cramér's V):** `{t['cramers_v']:.4f}` (**{t['effect_size_label']}**)",
            f"- **Plain-language interpretation:** {t['interpretation']}",
            "",
        ])

    lines.extend([
        "## 3. Numerical Correlation Analysis (No Arbitrary IDs)",
        "",
        "| Scope | Variable X | Variable Y | n | Pearson $r$ | Pearson $p$ | Spearman $\\rho$ | Spearman $p$ |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ])
    for row in correlations:
        lines.append(
            f"| {row['scope']} | `{row['var_x']}` | `{row['var_y']}` | {row['n']:,} | "
            f"{row['pearson_r']:.4f} | {row['pearson_p']:.4f} | {row['spearman_rho']:.4f} | {row['spearman_p']:.4f} |"
        )

    lines.extend([
        "",
        "## 4. Plain-Language Takeaways",
        "",
        "1. **Demographic independence:** None of the four Chi-square tests yield meaningful effect sizes — Cramér's V values are all near zero (**negligible**), indicating that enrollment choices across categories and levels are practically uniform across gender and age bands.",
        "2. **Teacher correlation sensitivity (Simpson's/outlier effect):** Comparing `Teachers — All (n=60)` against `Teachers — Excl. Top 2 (n=58)` reveals how strongly the two dominant teachers (`TC00040`, `TC00042`) drive the apparent correlation between `TeacherRating` / `YearsOfExperience` and `TotalTransactions`.",
        "3. **Learner spend vs. enrollment volume:** As expected structurally, `TotalEnrollments` strongly correlates with `TotalSpend` (`n = 3,000`), while learner `Age` shows virtually zero correlation with either enrollment volume or spend.",
        "4. **Course attributes:** Across `60` courses, `CoursePrice`, `CourseDuration`, `CourseRating`, and `TotalEnrollments` show weak pairwise relationships (small sample size `n = 60` limits statistical power for detecting subtle effects).",
        "",
    ])

    md_path = rdir / "statistical_analysis.md"
    md_path.write_text("\n".join(lines), encoding="utf-8")

    json_path = rdir / "statistical_analysis_results.json"
    payload = {
        "descriptive": descriptive,
        "chi_square_tests": tests,
        "correlations": correlations,
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    return {
        "descriptive": descriptive,
        "chi_square_tests": tests,
        "correlations": correlations,
        "report_md_path": md_path,
        "report_json_path": json_path,
        "heatmap_path": heatmap_path,
    }


if __name__ == "__main__":
    res = run_statistical_analysis()
    print("Statistical analysis complete.")
    print(f"  [Report MD]   {res['report_md_path']}")
    print(f"  [Report JSON] {res['report_json_path']}")
    print(f"  [Heatmap]     {res['heatmap_path']}")
    for t in res["chi_square_tests"]:
        print(
            f"  [Chi2] {t['test_name']}: chi2={t['chi2_statistic']:.4f}, dof={t['degrees_of_freedom']}, "
            f"p={t['p_value']:.4f}, p_holm={t['p_value_holm']:.4f}, V={t['cramers_v']:.4f} ({t['effect_size_label']})"
        )
