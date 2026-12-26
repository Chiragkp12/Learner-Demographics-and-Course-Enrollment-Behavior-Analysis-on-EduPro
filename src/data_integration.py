"""Star-schema data integration and feature engineering pipeline for EduPro.

Reads the cleaned Phase 3 CSV files from ``outputs/processed_data/``, joins
``Transactions`` with ``Users``, ``Courses``, and ``Teachers`` using left joins
with strict ``many_to_one`` validation, derives consistent analytical features,
validates join integrity, and exports consolidated analytical datasets.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from config.settings import (
    AGE_GROUP_BINS,
    AGE_GROUP_LABELS,
    POWER_USER_MIN_TRANSACTIONS,
    PROCESSED_DATA_DIR,
    REPORTS_DIR,
    TOP_DOMINANT_TEACHER_IDS,
    ensure_directories,
)
from src.data_cleaning import CLEANED_FILENAMES

MASTER_FILENAME = "master_dataset.csv"
LEARNER_SUMMARY_FILENAME = "learner_summary.csv"
COURSE_SUMMARY_FILENAME = "course_summary.csv"
TEACHER_SUMMARY_FILENAME = "teacher_summary.csv"


def load_cleaned_datasets(
    processed_dir: Optional[Path] = None,
) -> Dict[str, pd.DataFrame]:
    """Load all four cleaned Phase 3 CSV datasets."""
    target_dir = Path(processed_dir) if processed_dir is not None else PROCESSED_DATA_DIR
    loaded: Dict[str, pd.DataFrame] = {}

    for sheet_name, filename in CLEANED_FILENAMES.items():
        path = target_dir / filename
        if not path.is_file():
            raise FileNotFoundError(
                f"Cleaned dataset missing: {path}. Run Phase 3 preprocessing first."
            )
        parse_dates = ["TransactionDate"] if sheet_name == "Transactions" else None
        loaded[sheet_name] = pd.read_csv(path, parse_dates=parse_dates)

    return loaded


def categorize_course_price(price: float) -> str:
    """Assign a consistent price tier label for a course or transaction amount."""
    if pd.isna(price):
        return "Unknown"
    if price == 0:
        return "Free"
    if price < 150:
        return "Low (<150)"
    if price <= 300:
        return "Medium (150-300)"
    return "High (>300)"


def build_master_dataset(
    cleaned_data: Dict[str, pd.DataFrame],
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Join Transactions with Users, Courses, and Teachers and add features.

    Uses ``how="left"`` so unmatched fact rows are never silently discarded;
    every merge is tracked via an indicator and validated as ``many_to_one``.
    """
    tx = cleaned_data["Transactions"].copy()
    users = cleaned_data["Users"].rename(
        columns={"Age": "UserAge", "Gender": "UserGender"}
    )
    courses = cleaned_data["Courses"].copy()
    teachers = cleaned_data["Teachers"].rename(
        columns={"Age": "TeacherAge", "Gender": "TeacherGender"}
    )

    counts_log: Dict[str, Any] = {
        "before_join_transactions": int(len(tx)),
        "dimension_counts": {
            "Users": int(len(users)),
            "Courses": int(len(courses)),
            "Teachers": int(len(teachers)),
        },
        "joins": {},
    }

    # 1. Transactions + Users on UserID
    master = tx.merge(
        users,
        on="UserID",
        how="left",
        validate="many_to_one",
        indicator="_merge_users",
    )
    unmatched_users = int((master["_merge_users"] != "both").sum())
    counts_log["joins"]["Users_on_UserID"] = {
        "rows_after": int(len(master)),
        "matched_rows": int((master["_merge_users"] == "both").sum()),
        "unmatched_rows": unmatched_users,
    }
    master = master.drop(columns=["_merge_users"])

    # 2. + Courses on CourseID
    master = master.merge(
        courses,
        on="CourseID",
        how="left",
        validate="many_to_one",
        indicator="_merge_courses",
    )
    unmatched_courses = int((master["_merge_courses"] != "both").sum())
    counts_log["joins"]["Courses_on_CourseID"] = {
        "rows_after": int(len(master)),
        "matched_rows": int((master["_merge_courses"] == "both").sum()),
        "unmatched_rows": unmatched_courses,
    }
    master = master.drop(columns=["_merge_courses"])

    # 3. + Teachers on TeacherID
    master = master.merge(
        teachers,
        on="TeacherID",
        how="left",
        validate="many_to_one",
        indicator="_merge_teachers",
    )
    unmatched_teachers = int((master["_merge_teachers"] != "both").sum())
    counts_log["joins"]["Teachers_on_TeacherID"] = {
        "rows_after": int(len(master)),
        "matched_rows": int((master["_merge_teachers"] == "both").sum()),
        "unmatched_rows": unmatched_teachers,
    }
    master = master.drop(columns=["_merge_teachers"])

    # 4. Derived analytical features
    master["AgeGroup"] = pd.cut(
        master["UserAge"],
        bins=AGE_GROUP_BINS,
        labels=AGE_GROUP_LABELS,
        include_lowest=True,
    ).astype(str)

    dt = pd.to_datetime(master["TransactionDate"])
    master["EnrollmentYear"] = dt.dt.year.astype("int64")
    master["EnrollmentMonth"] = dt.dt.month.astype("int64")
    master["EnrollmentDay"] = dt.dt.day.astype("int64")
    master["EnrollmentYearMonth"] = dt.dt.to_period("M").astype(str)
    master["EnrollmentDayOfWeek"] = dt.dt.day_name()

    master["CoursePriceCategory"] = master["CoursePrice"].apply(categorize_course_price)

    enrollment_counts = master.groupby("UserID")["TransactionID"].transform("count")
    master["LearnerEnrollmentCount"] = enrollment_counts.astype("int64")
    master["LearnerCohort"] = np.where(
        master["LearnerEnrollmentCount"] >= POWER_USER_MIN_TRANSACTIONS,
        "Power User (9+ tx)",
        "Standard User (1-4 tx)",
    )

    master["IsPaidTransaction"] = (master["Amount"] > 0).astype(bool)
    master["IsDominantTeacher"] = master["TeacherID"].isin(TOP_DOMINANT_TEACHER_IDS)
    master["IsExpertiseMatch"] = master["Expertise"] == master["CourseCategory"]

    # Consistent, logical column order (no duplicate columns, no _x/_y suffixes)
    ordered_cols = [
        # Transaction keys & attributes
        "TransactionID",
        "TransactionDate",
        "EnrollmentYear",
        "EnrollmentMonth",
        "EnrollmentDay",
        "EnrollmentYearMonth",
        "EnrollmentDayOfWeek",
        "Amount",
        "PaymentMethod",
        "IsPaidTransaction",
        # User fields & features
        "UserID",
        "UserName",
        "UserAge",
        "AgeGroup",
        "UserGender",
        "Email",
        "LearnerEnrollmentCount",
        "LearnerCohort",
        # Course fields & features
        "CourseID",
        "CourseName",
        "CourseCategory",
        "CourseType",
        "CourseLevel",
        "CoursePrice",
        "CoursePriceCategory",
        "CourseDuration",
        "CourseRating",
        # Teacher fields & flags
        "TeacherID",
        "TeacherName",
        "TeacherAge",
        "TeacherGender",
        "Expertise",
        "YearsOfExperience",
        "TeacherRating",
        "IsDominantTeacher",
        "IsExpertiseMatch",
    ]
    master = master[ordered_cols].copy()

    # Check master integrity
    counts_log["after_join_master_rows"] = int(len(master))
    counts_log["after_join_master_cols"] = int(master.shape[1])
    counts_log["row_count_preserved"] = len(master) == len(tx)
    counts_log["duplicate_transaction_ids"] = int(
        master["TransactionID"].duplicated().sum()
    )
    counts_log["duplicate_user_course_pairs"] = int(
        master.duplicated(subset=["UserID", "CourseID"]).sum()
    )
    counts_log["total_null_cells"] = int(master.isna().sum().sum())
    counts_log["total_revenue_before"] = round(float(tx["Amount"].sum()), 2)
    counts_log["total_revenue_after"] = round(float(master["Amount"].sum()), 2)
    counts_log["revenue_preserved"] = (
        counts_log["total_revenue_before"] == counts_log["total_revenue_after"]
    )
    counts_log["unmatched_total"] = (
        unmatched_users + unmatched_courses + unmatched_teachers
    )
    counts_log["has_suffix_collisions"] = any(
        c.endswith("_x") or c.endswith("_y") for c in master.columns
    )

    return master, counts_log


def build_analytical_summaries(
    cleaned_data: Dict[str, pd.DataFrame],
    master: pd.DataFrame,
) -> Dict[str, pd.DataFrame]:
    """Create entity-level analytical summary tables preserving all master records."""
    # 1. Learner summary (3,000 rows)
    u_agg = (
        master.groupby("UserID", as_index=False)
        .agg(
            TotalEnrollments=("TransactionID", "count"),
            UniqueCourses=("CourseID", "nunique"),
            UniqueCategories=("CourseCategory", "nunique"),
            UniqueTeachers=("TeacherID", "nunique"),
            PaidEnrollments=("IsPaidTransaction", "sum"),
            FreeEnrollments=("IsPaidTransaction", lambda s: int((~s).sum())),
            TotalSpend=("Amount", "sum"),
            AvgTransactionAmount=("Amount", "mean"),
            FirstEnrollmentDate=("TransactionDate", "min"),
            LastEnrollmentDate=("TransactionDate", "max"),
            LearnerCohort=("LearnerCohort", "first"),
        )
    )
    learner_summary = cleaned_data["Users"].merge(u_agg, on="UserID", how="left")
    learner_summary["AgeGroup"] = pd.cut(
        learner_summary["Age"],
        bins=AGE_GROUP_BINS,
        labels=AGE_GROUP_LABELS,
        include_lowest=True,
    ).astype(str)
    learner_summary["TotalSpend"] = learner_summary["TotalSpend"].round(2)
    learner_summary["AvgTransactionAmount"] = learner_summary["AvgTransactionAmount"].round(2)

    # 2. Course summary (60 rows)
    c_agg = (
        master.groupby("CourseID", as_index=False)
        .agg(
            TotalEnrollments=("TransactionID", "count"),
            UniqueLearners=("UserID", "nunique"),
            UniqueTeachers=("TeacherID", "nunique"),
            PaidEnrollments=("IsPaidTransaction", "sum"),
            FreeEnrollments=("IsPaidTransaction", lambda s: int((~s).sum())),
            TotalRevenue=("Amount", "sum"),
            PowerUserEnrollments=("LearnerCohort", lambda s: int((s == "Power User (9+ tx)").sum())),
            ExpertiseMatchedTx=("IsExpertiseMatch", "sum"),
        )
    )
    course_summary = cleaned_data["Courses"].merge(c_agg, on="CourseID", how="left")
    course_summary["CoursePriceCategory"] = course_summary["CoursePrice"].apply(
        categorize_course_price
    )
    course_summary["TotalRevenue"] = course_summary["TotalRevenue"].round(2)

    # 3. Teacher summary (60 rows)
    t_agg = (
        master.groupby("TeacherID", as_index=False)
        .agg(
            TotalTransactions=("TransactionID", "count"),
            UniqueLearners=("UserID", "nunique"),
            UniqueCourses=("CourseID", "nunique"),
            UniqueCategories=("CourseCategory", "nunique"),
            PaidTransactions=("IsPaidTransaction", "sum"),
            FreeTransactions=("IsPaidTransaction", lambda s: int((~s).sum())),
            TotalRevenue=("Amount", "sum"),
            ExpertiseMatchedTx=("IsExpertiseMatch", "sum"),
            ExpertiseMatchRate=("IsExpertiseMatch", lambda s: round(float(s.mean() * 100), 2)),
            IsDominantTeacher=("IsDominantTeacher", "first"),
        )
    )
    teacher_summary = cleaned_data["Teachers"].merge(t_agg, on="TeacherID", how="left")
    teacher_summary["TotalRevenue"] = teacher_summary["TotalRevenue"].round(2)

    return {
        "learner_summary": learner_summary,
        "course_summary": course_summary,
        "teacher_summary": teacher_summary,
    }


def build_integration_report_markdown(
    validation_log: Dict[str, Any],
    master: pd.DataFrame,
    summaries: Dict[str, pd.DataFrame],
    saved_paths: Dict[str, Path],
) -> str:
    """Render a concise Markdown validation report for Phase 4 integration."""
    lines: List[str] = [
        "# EduPro Data Integration Validation Report (Phase 4)",
        "",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        "",
        "## 1. Join Verification & Record Counts",
        "",
        f"- **Transactions (before joins):** `{validation_log['before_join_transactions']:,}` rows",
        f"- **Master Dataset (after all joins):** `{validation_log['after_join_master_rows']:,}` rows × `{validation_log['after_join_master_cols']}` columns",
        f"- **Row Count Preserved:** `{validation_log['row_count_preserved']}`",
        f"- **Total Unmatched References:** `{validation_log['unmatched_total']}`",
        f"- **Duplicate `TransactionID`s:** `{validation_log['duplicate_transaction_ids']}`",
        f"- **Duplicate `(UserID, CourseID)` Pairs:** `{validation_log['duplicate_user_course_pairs']}`",
        f"- **Null Cells in Master Dataset:** `{validation_log['total_null_cells']}`",
        f"- **Revenue Before / After Join:** `{validation_log['total_revenue_before']:,.2f}` / `{validation_log['total_revenue_after']:,.2f}` (preserved: `{validation_log['revenue_preserved']}`)",
        f"- **Column Suffix Collisions (`_x`/`_y`):** `{validation_log['has_suffix_collisions']}`",
        "",
        "| Join Step | Rows After | Matched | Unmatched |",
        "|---|---:|---:|---:|",
    ]

    for join_name, stats in validation_log["joins"].items():
        lines.append(
            f"| `{join_name}` | {stats['rows_after']:,} | {stats['matched_rows']:,} | {stats['unmatched_rows']:,} |"
        )

    lines.extend([
        "",
        "## 2. Derived Feature Distributions",
        "",
        "### `AgeGroup` (Transactions)",
        "| AgeGroup | Transactions | Share |",
        "|---|---:|---:|",
    ])
    for grp, cnt in master["AgeGroup"].value_counts().sort_index().items():
        lines.append(f"| {grp} | {cnt:,} | {cnt / len(master) * 100:.2f}% |")

    lines.extend([
        "",
        "### `CoursePriceCategory` (Transactions)",
        "| CoursePriceCategory | Transactions | Share | Revenue |",
        "|---|---:|---:|---:|",
    ])
    for cat in ("Free", "Low (<150)", "Medium (150-300)", "High (>300)"):
        sub = master[master["CoursePriceCategory"] == cat]
        lines.append(
            f"| {cat} | {len(sub):,} | {len(sub) / len(master) * 100:.2f}% | {sub['Amount'].sum():,.2f} |"
        )

    lines.extend([
        "",
        "### `LearnerCohort` (Users & Transactions)",
        "| Cohort | Unique Users | Transactions | Revenue |",
        "|---|---:|---:|---:|",
    ])
    for cohort, sub in master.groupby("LearnerCohort"):
        lines.append(
            f"| {cohort} | {sub['UserID'].nunique():,} | {len(sub):,} | {sub['Amount'].sum():,.2f} |"
        )

    lines.extend([
        "",
        "## 3. Exported Integrated Datasets",
        "",
        "| Dataset | Rows | Columns | Path |",
        "|---|---:|---:|---|",
        f"| `master_dataset` | {len(master):,} | {master.shape[1]} | `outputs/processed_data/{saved_paths['master_dataset'].name}` |",
    ])
    for key, df in summaries.items():
        lines.append(
            f"| `{key}` | {len(df):,} | {df.shape[1]} | `outputs/processed_data/{saved_paths[key].name}` |"
        )
    lines.append("")
    return "\n".join(lines)


def run_integration_pipeline(
    processed_dir: Optional[Path] = None,
    reports_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Execute load cleaned -> join -> engineer features -> validate -> export."""
    ensure_directories()
    target_dir = Path(processed_dir) if processed_dir is not None else PROCESSED_DATA_DIR
    target_reports = Path(reports_dir) if reports_dir is not None else REPORTS_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    target_reports.mkdir(parents=True, exist_ok=True)

    cleaned_data = load_cleaned_datasets(processed_dir=target_dir)
    master, validation_log = build_master_dataset(cleaned_data)
    summaries = build_analytical_summaries(cleaned_data, master)

    saved_paths: Dict[str, Path] = {}
    master_path = target_dir / MASTER_FILENAME
    master.to_csv(master_path, index=False, encoding="utf-8", date_format="%Y-%m-%d")
    saved_paths["master_dataset"] = master_path

    filename_map = {
        "learner_summary": LEARNER_SUMMARY_FILENAME,
        "course_summary": COURSE_SUMMARY_FILENAME,
        "teacher_summary": TEACHER_SUMMARY_FILENAME,
    }
    for key, df in summaries.items():
        out_path = target_dir / filename_map[key]
        df.to_csv(out_path, index=False, encoding="utf-8", date_format="%Y-%m-%d")
        saved_paths[key] = out_path

    md_report = build_integration_report_markdown(
        validation_log=validation_log,
        master=master,
        summaries=summaries,
        saved_paths=saved_paths,
    )
    md_path = target_reports / "integration_validation_report.md"
    md_path.write_text(md_report, encoding="utf-8")

    json_path = target_reports / "integration_validation_report.json"
    json_path.write_text(json.dumps(validation_log, indent=2), encoding="utf-8")

    return {
        "master": master,
        "summaries": summaries,
        "validation_log": validation_log,
        "saved_paths": saved_paths,
        "report_md_path": md_path,
        "report_json_path": json_path,
    }


if __name__ == "__main__":
    result = run_integration_pipeline()
    m = result["master"]
    print(f"Integration complete: master_dataset {m.shape[0]:,} rows x {m.shape[1]} cols")
    for name, path in result["saved_paths"].items():
        print(f"  [{name}] -> {path}")
    print(f"  [Report MD]   {result['report_md_path']}")
    print(f"  [Report JSON] {result['report_json_path']}")
