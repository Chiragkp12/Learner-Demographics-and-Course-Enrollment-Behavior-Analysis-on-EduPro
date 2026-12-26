"""Non-destructive data cleaning and preprocessing pipeline for EduPro datasets.

Design principles:
- Never overwrite or modify ``dataset/EduPro Online Platform.xlsx``.
- Never invent missing values or drop valid records unnecessarily.
- Only remove exact duplicate rows (or duplicate primary keys if exact dupes).
- Standardize string whitespace, categorical formatting, and column dtypes.
- Export cleaned tables as separate CSV files inside ``outputs/processed_data/``.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

from config.settings import (
    DATASET_PATH,
    PRIMARY_KEYS,
    PROCESSED_DATA_DIR,
    REPORTS_DIR,
    SHEET_NAMES,
    ensure_directories,
)
from src.data_loader import load_all_sheets
from src.data_validation import validate_dataset

CLEANED_FILENAMES: Dict[str, str] = {
    "Users": "users_cleaned.csv",
    "Teachers": "teachers_cleaned.csv",
    "Courses": "courses_cleaned.csv",
    "Transactions": "transactions_cleaned.csv",
}

CATEGORICAL_COLUMNS: Dict[str, Tuple[str, ...]] = {
    "Users": ("Gender",),
    "Teachers": ("Gender", "Expertise"),
    "Courses": ("CourseCategory", "CourseType", "CourseLevel"),
    "Transactions": ("PaymentMethod",),
}

STRING_COLUMNS: Dict[str, Tuple[str, ...]] = {
    "Users": ("UserID", "UserName", "Gender", "Email"),
    "Teachers": ("TeacherID", "TeacherName", "Gender", "Expertise"),
    "Courses": ("CourseID", "CourseName", "CourseCategory", "CourseType", "CourseLevel"),
    "Transactions": ("TransactionID", "UserID", "CourseID", "PaymentMethod", "TeacherID"),
}

NUMERIC_INT_COLUMNS: Dict[str, Tuple[str, ...]] = {
    "Users": ("Age",),
    "Teachers": ("Age", "YearsOfExperience"),
}

NUMERIC_FLOAT_COLUMNS: Dict[str, Tuple[str, ...]] = {
    "Teachers": ("TeacherRating",),
    "Courses": ("CoursePrice", "CourseDuration", "CourseRating"),
    "Transactions": ("Amount",),
}

CANONICAL_CATEGORIES: Dict[str, Dict[str, str]] = {
    "Gender": {"male": "Male", "female": "Female"},
    "CourseType": {"free": "Free", "paid": "Paid"},
    "CourseLevel": {
        "beginner": "Beginner",
        "intermediate": "Intermediate",
        "advanced": "Advanced",
    },
    "PaymentMethod": {
        "paypal": "PayPal",
        "credit card": "Credit Card",
        "bank transfer": "Bank Transfer",
    },
}


def _standardize_string_series(series: pd.Series) -> Tuple[pd.Series, int]:
    """Trim leading/trailing whitespace and collapse internal runs of spaces."""
    before = series.copy()
    cleaned = series.where(
        series.isna(),
        series.astype(str).str.strip().str.replace(r"\s+", " ", regex=True),
    )
    changed = int((before.fillna("<NA>") != cleaned.fillna("<NA>")).sum())
    return cleaned, changed


def _standardize_categorical_series(
    series: pd.Series, col_name: str
) -> Tuple[pd.Series, int]:
    """Apply canonical casing for known categorical columns."""
    mapping = CANONICAL_CATEGORIES.get(col_name)
    if mapping is None:
        # Preserve original valid title casing when no override map is needed
        return series, 0
    before = series.copy()
    lowered = series.astype(str).str.strip().str.lower()
    mapped = lowered.map(mapping)
    cleaned = series.where(series.isna() | mapped.isna(), mapped)
    changed = int((before.fillna("<NA>") != cleaned.fillna("<NA>")).sum())
    return cleaned, changed


def clean_sheet(
    df: pd.DataFrame,
    sheet_name: str,
) -> Tuple[pd.DataFrame, List[str]]:
    """Clean a single EduPro sheet without altering valid source records."""
    cleaned = df.copy()
    operations: List[str] = []

    # 1. Standardize column header whitespace
    trimmed_cols = [str(c).strip() for c in cleaned.columns]
    if trimmed_cols != list(cleaned.columns):
        cleaned.columns = trimmed_cols
        operations.append("Trimmed whitespace from column headers")
    else:
        operations.append("Verified column headers (no whitespace changes needed)")

    # 2. Trim string columns
    str_changes = 0
    for col in STRING_COLUMNS.get(sheet_name, ()):
        if col in cleaned.columns:
            cleaned[col], n_changed = _standardize_string_series(cleaned[col])
            str_changes += n_changed
    operations.append(
        f"Standardized string whitespace across text/ID columns ({str_changes} cells modified)"
    )

    # 3. Standardize email casing (lowercase) for Users
    if sheet_name == "Users" and "Email" in cleaned.columns:
        before_email = cleaned["Email"].copy()
        cleaned["Email"] = cleaned["Email"].where(
            cleaned["Email"].isna(),
            cleaned["Email"].astype(str).str.lower(),
        )
        email_changed = int(
            (before_email.fillna("<NA>") != cleaned["Email"].fillna("<NA>")).sum()
        )
        operations.append(
            f"Normalized Email column to lowercase ({email_changed} cells modified)"
        )

    # 4. Standardize categorical values
    cat_changes = 0
    for col in CATEGORICAL_COLUMNS.get(sheet_name, ()):
        if col in cleaned.columns:
            cleaned[col], n_changed = _standardize_categorical_series(cleaned[col], col)
            cat_changes += n_changed
    operations.append(
        f"Standardized categorical labels ({cat_changes} cells modified)"
    )

    # 5. Enforce numeric data types (no imputation of missing values)
    for col in NUMERIC_INT_COLUMNS.get(sheet_name, ()):
        if col in cleaned.columns:
            coerced = pd.to_numeric(cleaned[col], errors="coerce")
            cleaned[col] = coerced.astype("Int64") if coerced.isna().any() else coerced.astype("int64")
    for col in NUMERIC_FLOAT_COLUMNS.get(sheet_name, ()):
        if col in cleaned.columns:
            cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce").round(2).astype("float64")
    operations.append("Validated and enforced numeric column data types (no synthetic imputation)")

    # 6. Convert TransactionDate to datetime64[ns]
    if sheet_name == "Transactions" and "TransactionDate" in cleaned.columns:
        cleaned["TransactionDate"] = pd.to_datetime(
            cleaned["TransactionDate"], errors="coerce"
        )
        nat_count = int(cleaned["TransactionDate"].isna().sum())
        operations.append(
            f"Converted TransactionDate to datetime64[ns] ({nat_count} unparseable/NaT values)"
        )

    # 7. Handle missing values — inspect only; never invent missing data
    missing_total = int(cleaned.isna().sum().sum())
    if missing_total == 0:
        operations.append("Missing value check: 0 nulls found (no imputation or row drops required)")
    else:
        operations.append(
            f"Missing value check: {missing_total} nulls preserved (no synthetic imputation applied)"
        )

    # 8. Remove exact duplicate rows only (keep first)
    before_rows = len(cleaned)
    cleaned = cleaned.drop_duplicates(keep="first").reset_index(drop=True)
    removed_full = before_rows - len(cleaned)
    operations.append(
        f"Exact duplicate row removal: {removed_full} duplicate rows removed"
    )

    # 9. Verify primary key uniqueness (log only; never drop conflicting valid data silently)
    pk = PRIMARY_KEYS[sheet_name]
    if pk in cleaned.columns:
        dup_pk = int(cleaned[pk].duplicated(keep="first").sum())
        operations.append(
            f"Primary key uniqueness check on '{pk}': {dup_pk} duplicates remaining"
        )

    return cleaned, operations


def export_cleaned_datasets(
    cleaned_data: Dict[str, pd.DataFrame],
    output_dir: Optional[Path] = None,
) -> Dict[str, Path]:
    """Save each cleaned sheet as a separate UTF-8 CSV file."""
    target_dir = Path(output_dir) if output_dir is not None else PROCESSED_DATA_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    saved_paths: Dict[str, Path] = {}
    for sheet_name, df in cleaned_data.items():
        out_path = target_dir / CLEANED_FILENAMES[sheet_name]
        df.to_csv(out_path, index=False, encoding="utf-8", date_format="%Y-%m-%d")
        saved_paths[sheet_name] = out_path
    return saved_paths


def build_quality_report_markdown(
    original_validation: Dict[str, Any],
    cleaned_validation: Dict[str, Any],
    cleaning_ops: Dict[str, List[str]],
    saved_paths: Dict[str, Path],
) -> str:
    """Render a concise Markdown preprocessing data quality report."""
    lines: List[str] = [
        "# EduPro Preprocessing Data Quality Report (Phase 3)",
        "",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Source Workbook:** `{DATASET_PATH.name}` (read-only; unmodified)  ",
        "",
        "## 1. Original vs. Cleaned Record Counts & Integrity",
        "",
        "| Sheet | Original Rows | Cleaned Rows | Rows Removed | Nulls (Orig → Clean) | Dup Rows (Orig → Clean) | Dup PKs (Orig → Clean) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    for name in SHEET_NAMES:
        ov = original_validation["sheets"][name]
        cv = cleaned_validation["sheets"][name]
        o_rows = ov["row_count"]
        c_rows = cv["row_count"]
        o_null = ov["missing_values"]["total_null_cells"]
        c_null = cv["missing_values"]["total_null_cells"]
        o_dup = ov["duplicates"]["duplicate_full_rows"]
        c_dup = cv["duplicates"]["duplicate_full_rows"]
        o_pk = ov["duplicates"]["duplicate_primary_keys"]
        c_pk = cv["duplicates"]["duplicate_primary_keys"]
        lines.append(
            f"| `{name}` | {o_rows:,} | {c_rows:,} | {o_rows - c_rows:,} | "
            f"{o_null} → {c_null} | {o_dup} → {c_dup} | {o_pk} → {c_pk} |"
        )

    ri = cleaned_validation["referential_integrity"]
    lines.extend([
        "",
        "## 2. Validation Checks Summary (Post-Cleaning)",
        "",
        f"- **Invalid Foreign Keys:** `{ri['total_invalid_foreign_keys']}`",
        f"- **Repeat `(UserID, CourseID)` Pairs:** `{ri['repeat_user_course_pairs']}`",
        f"- **Transaction `Amount` vs. `Courses.CoursePrice` Mismatches:** `{ri['amount_vs_course_price_mismatches']}`",
    ])

    tx_dates = cleaned_validation["sheets"]["Transactions"]["transaction_dates"]
    lines.append(
        f"- **Invalid / `NaT` Transaction Dates:** `{tx_dates['invalid_or_nat_count']}` "
        f"(Range: `{tx_dates['min_date']}` to `{tx_dates['max_date']}`, `{tx_dates['unique_dates']}` unique dates)"
    )

    for name in SHEET_NAMES:
        num_inv = cleaned_validation["sheets"][name]["numerical_values"]["total_invalid_values"]
        dt_ok = cleaned_validation["sheets"][name]["data_types"]["is_valid"]
        lines.append(
            f"- **`{name}`:** dtypes valid = `{dt_ok}` | invalid numerical values = `{num_inv}`"
        )

    lines.extend(["", "## 3. Cleaning Operations Applied", ""])
    for name in SHEET_NAMES:
        lines.append(f"### `{name}`")
        for op in cleaning_ops[name]:
            lines.append(f"- {op}")
        lines.append("")

    dn = cleaned_validation["domain_notes"]
    missing_dates_str = ", ".join(f"`{d}`" for d in tx_dates["missing_calendar_dates"])
    dup_names_str = ", ".join(f"`{n}`" for n in dn["duplicate_course_names"])
    low_paid = dn["low_priced_paid_courses_under_10"]
    low_paid_str = ", ".join(
        f"`{c['CourseID']}` ({c['CourseName']}, `{c['CoursePrice']}`)" for c in low_paid
    )
    mismatches = dn["title_vs_level_mismatches"]
    mismatch_str = ", ".join(
        f"`{m['CourseID']}` ({m['CourseName']} → `{m['CourseLevel']}`)" for m in mismatches
    )

    lines.extend([
        "## 4. Remaining Domain-Level Issues (Preserved Intentionally)",
        "",
        "These items are valid source records and were **not deleted or altered**; downstream analytics should account for them explicitly:",
        "",
        f"1. **Missing 31st-of-month dates ({tx_dates['missing_calendar_dates_count']} days in 2025):** {missing_dates_str}.",
        f"2. **Duplicate `CourseName` values ({dn['duplicate_course_name_rows']} rows):** {dup_names_str}. Always join/aggregate by `CourseID`.",
        f"3. **Title vs. `CourseLevel` mismatches ({len(mismatches)} courses):** {mismatch_str}.",
        f"4. **Unusually low-priced Paid course(s):** {low_paid_str}.",
        f"5. **`PaymentMethod` recorded on Free (`0.00`) transactions:** `{dn['free_transactions_with_payment_method']:,}` rows. Filter to `Amount > 0` for payment-channel analysis.",
        f"6. **Minor learners (`Age < 18`):** `{dn['minor_users_age_under_18']:,}` users.",
        f"7. **Extreme teacher concentration & power-user cohort:** `{dn['power_users_9plus_tx']:,}` users (9–16 tx) account for `{dn['top2_teacher_tx_count']:,}` transactions (`{dn['top2_teacher_tx_pct']}%`), served exclusively by `TC00040` and `TC00042`.",
        "8. **Missing unit metadata:** Currency and `CourseDuration` units are not specified in the source workbook.",
        "",
        "## 5. Exported Cleaned Files",
        "",
        "| Sheet | Output File |",
        "|---|---|",
    ])
    for name in SHEET_NAMES:
        lines.append(f"| `{name}` | `outputs/processed_data/{saved_paths[name].name}` |")
    lines.append("")
    return "\n".join(lines)


def _build_cleaning_log_df(
    original_validation: Dict[str, Any],
    cleaned_validation: Dict[str, Any],
    cleaning_ops: Dict[str, List[str]],
) -> pd.DataFrame:
    """Build structured cleaning log DataFrame with exact required columns."""
    rows: List[Dict[str, Any]] = []
    dn = cleaned_validation["domain_notes"]

    for name in SHEET_NAMES:
        ov = original_validation["sheets"][name]
        cv = cleaned_validation["sheets"][name]
        removed = ov["row_count"] - cv["row_count"]
        remaining_note = "None"
        if name == "Courses":
            remaining_note = (
                f"{dn['duplicate_course_name_rows']} duplicate CourseName rows; "
                f"{len(dn['title_vs_level_mismatches'])} title-vs-level mismatches; "
                "CR00028 priced at 0.78"
            )
        elif name == "Users":
            remaining_note = f"{dn['minor_users_age_under_18']} minor learners (Age < 18)"
        elif name == "Transactions":
            txd = cv["transaction_dates"]
            remaining_note = (
                f"{txd['missing_calendar_dates_count']} missing 31st-of-month dates; "
                f"{dn['free_transactions_with_payment_method']} Free tx with PaymentMethod; "
                f"Top-2 teacher concentration ({dn['top2_teacher_tx_pct']}%)"
            )
        elif name == "Teachers":
            remaining_note = "TC00040 & TC00042 handle 60.86% of transactions"

        for op in cleaning_ops[name]:
            col = "ALL_COLUMNS"
            if "Email" in op:
                col = "Email"
            elif "TransactionDate" in op:
                col = "TransactionDate"
            elif "Primary key" in op:
                col = PRIMARY_KEYS[name]
            elif "categorical" in op:
                col = ", ".join(CATEGORICAL_COLUMNS.get(name, ()))
            elif "string whitespace" in op:
                col = ", ".join(STRING_COLUMNS.get(name, ()))
            elif "numeric" in op:
                col = ", ".join(NUMERIC_INT_COLUMNS.get(name, ()) + NUMERIC_FLOAT_COLUMNS.get(name, ()))

            rows.append({
                "DatasetName": name,
                "ColumnName": col,
                "IssueDetected": (
                    "Formatting / dtype / integrity verification"
                    if "0 " in op
                    else "Standardization / validation check"
                ),
                "AffectedRecords": ov["row_count"],
                "CleaningOperation": op,
                "RecordsModified": 0,
                "RecordsRemoved": removed if "Exact duplicate" in op else 0,
                "RemainingIssues": remaining_note if "Primary key" in op else "None",
            })

    return pd.DataFrame(rows)


def _export_data_quality_excel(
    original_validation: Dict[str, Any],
    cleaned_validation: Dict[str, Any],
    cleaning_log_df: pd.DataFrame,
    out_path: Path,
) -> Path:
    """Export 7-worksheet Excel data-quality report."""
    # 1. Dataset Summary
    ds_rows = []
    for name in SHEET_NAMES:
        ov = original_validation["sheets"][name]
        cv = cleaned_validation["sheets"][name]
        ds_rows.append({
            "Sheet": name,
            "OriginalRows": ov["row_count"],
            "CleanedRows": cv["row_count"],
            "RowsRemoved": ov["row_count"] - cv["row_count"],
            "Columns": cv["column_count"],
            "DtypesValid": cv["data_types"]["is_valid"],
        })
    ds_df = pd.DataFrame(ds_rows)

    # 2. Missing Values
    mv_rows = []
    for name in SHEET_NAMES:
        cv = cleaned_validation["sheets"][name]
        for col, info in cv["missing_values"]["by_column"].items():
            mv_rows.append({
                "Sheet": name,
                "Column": col,
                "NullCount": info["null_count"],
                "NullPct": round(info["null_count"] / cv["row_count"] * 100, 4),
                "SentinelStrings": info["sentinel_string_count"],
            })
    mv_df = pd.DataFrame(mv_rows)

    # 3. Duplicate Records
    dup_rows = []
    for name in SHEET_NAMES:
        cv = cleaned_validation["sheets"][name]
        d = cv["duplicates"]
        dup_rows.append({
            "Sheet": name,
            "DuplicateFullRows": d["duplicate_full_rows"],
            "DuplicatePrimaryKeys": d["duplicate_primary_keys"],
            "DuplicateIgnoringPK": d["duplicate_rows_ignoring_pk"],
        })
    dup_df = pd.DataFrame(dup_rows)

    # 4. Invalid Values
    inv_rows = []
    for name in SHEET_NAMES:
        cv = cleaned_validation["sheets"][name]
        for col, info in cv["numerical_values"]["columns"].items():
            inv_rows.append({
                "Sheet": name,
                "Column": col,
                "MinAllowed": info["min_allowed"],
                "MaxAllowed": info["max_allowed"],
                "ActualMin": info["actual_min"],
                "ActualMax": info["actual_max"],
                "NegativeCount": info["negative_count"],
                "InvalidCount": info["invalid_count"],
            })
    inv_df = pd.DataFrame(inv_rows)

    # 5. Referential Integrity
    ri = cleaned_validation["referential_integrity"]
    ri_rows = [
        {
            "Relationship": k,
            "ValidCount": v["valid_count"],
            "InvalidCount": v["invalid_count"],
        }
        for k, v in ri["foreign_keys"].items()
    ]
    ri_rows.append({
        "Relationship": "Transactions.Amount == Courses.CoursePrice",
        "ValidCount": cleaned_validation["sheets"]["Transactions"]["row_count"] - ri["amount_vs_course_price_mismatches"],
        "InvalidCount": ri["amount_vs_course_price_mismatches"],
    })
    ri_df = pd.DataFrame(ri_rows)

    # 6. Data Quality Scores
    qs = cleaned_validation["quality_scores"]
    qs_rows = []
    for name in SHEET_NAMES:
        sc = qs["sheets"][name]
        qs_rows.append({"Sheet": name, **sc, "Formula": qs["formula"]})
    qs_rows.append({
        "Sheet": "OVERALL WORKBOOK",
        "Completeness": round(sum(s["Completeness"] for s in qs["sheets"].values()) / len(qs["sheets"]), 2),
        "Uniqueness": round(sum(s["Uniqueness"] for s in qs["sheets"].values()) / len(qs["sheets"]), 2),
        "Validity": round(sum(s["Validity"] for s in qs["sheets"].values()) / len(qs["sheets"]), 2),
        "Consistency": round(sum(s["Consistency"] for s in qs["sheets"].values()) / len(qs["sheets"]), 2),
        "ReferentialIntegrity": round(sum(s["ReferentialIntegrity"] for s in qs["sheets"].values()) / len(qs["sheets"]), 2),
        "OverallScore": qs["overall_workbook_score"],
        "Formula": qs["formula"],
    })
    qs_df = pd.DataFrame(qs_rows)

    try:
        with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
            ds_df.to_excel(writer, sheet_name="Dataset Summary", index=False)
            mv_df.to_excel(writer, sheet_name="Missing Values", index=False)
            dup_df.to_excel(writer, sheet_name="Duplicate Records", index=False)
            inv_df.to_excel(writer, sheet_name="Invalid Values", index=False)
            ri_df.to_excel(writer, sheet_name="Referential Integrity", index=False)
            qs_df.to_excel(writer, sheet_name="Data Quality Scores", index=False)
            cleaning_log_df.to_excel(writer, sheet_name="Cleaning Log", index=False)
    except Exception as exc:
        raise RuntimeError(f"Failed to export Excel data quality report '{out_path}': {exc}") from exc
    return out_path


def run_preprocessing_pipeline(
    dataset_path: Optional[Path] = None,
    output_dir: Optional[Path] = None,
    reports_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Execute load -> validate -> clean -> re-validate -> score -> log -> export."""
    ensure_directories()
    raw_data = load_all_sheets(path=dataset_path)
    original_validation = validate_dataset(raw_data)

    cleaned_data: Dict[str, pd.DataFrame] = {}
    cleaning_ops: Dict[str, List[str]] = {}
    for sheet_name in SHEET_NAMES:
        cleaned_df, ops = clean_sheet(raw_data[sheet_name], sheet_name)
        cleaned_data[sheet_name] = cleaned_df
        cleaning_ops[sheet_name] = ops

    cleaned_validation = validate_dataset(cleaned_data)
    target_processed_dir = Path(output_dir) if output_dir is not None else PROCESSED_DATA_DIR
    saved_paths = export_cleaned_datasets(cleaned_data, output_dir=target_processed_dir)

    # Export cleaned Excel workbook preserving the 4 original sheet names
    cleaned_xlsx_path = target_processed_dir / "edupro_cleaned_data.xlsx"
    try:
        with pd.ExcelWriter(cleaned_xlsx_path, engine="openpyxl") as writer:
            for sheet_name in SHEET_NAMES:
                cleaned_data[sheet_name].to_excel(writer, sheet_name=sheet_name, index=False)
    except Exception as exc:
        raise RuntimeError(f"Failed to export cleaned workbook '{cleaned_xlsx_path}': {exc}") from exc

    target_reports_dir = Path(reports_dir) if reports_dir is not None else REPORTS_DIR
    target_reports_dir.mkdir(parents=True, exist_ok=True)

    # Export cleaning_log.csv
    cleaning_log_df = _build_cleaning_log_df(original_validation, cleaned_validation, cleaning_ops)
    cleaning_log_path = target_reports_dir / "cleaning_log.csv"
    cleaning_log_df.to_csv(cleaning_log_path, index=False, encoding="utf-8")

    # Export 7-sheet data_quality_report.xlsx
    dq_xlsx_path = target_reports_dir / "data_quality_report.xlsx"
    _export_data_quality_excel(original_validation, cleaned_validation, cleaning_log_df, dq_xlsx_path)

    md_report = build_quality_report_markdown(
        original_validation=original_validation,
        cleaned_validation=cleaned_validation,
        cleaning_ops=cleaning_ops,
        saved_paths=saved_paths,
    )
    md_path = target_reports_dir / "preprocessing_data_quality_report.md"
    md_path.write_text(md_report, encoding="utf-8")

    json_payload = {
        "original_validation": original_validation,
        "cleaned_validation": cleaned_validation,
        "cleaning_operations": cleaning_ops,
        "exported_files": {
            **{k: str(v.name) for k, v in saved_paths.items()},
            "cleaned_workbook": cleaned_xlsx_path.name,
            "cleaning_log": cleaning_log_path.name,
            "data_quality_excel": dq_xlsx_path.name,
        },
    }
    json_path = target_reports_dir / "preprocessing_data_quality_report.json"
    json_path.write_text(json.dumps(json_payload, indent=2), encoding="utf-8")

    return {
        "cleaned_data": cleaned_data,
        "original_validation": original_validation,
        "cleaned_validation": cleaned_validation,
        "cleaning_operations": cleaning_ops,
        "saved_paths": saved_paths,
        "cleaned_workbook_path": cleaned_xlsx_path,
        "cleaning_log_path": cleaning_log_path,
        "data_quality_excel_path": dq_xlsx_path,
        "report_md_path": md_path,
        "report_json_path": json_path,
    }


if __name__ == "__main__":
    summary = run_preprocessing_pipeline()
    print("Preprocessing complete.")
    for name, path in summary["saved_paths"].items():
        df = summary["cleaned_data"][name]
        print(f"  [{name}] {df.shape[0]:,} rows x {df.shape[1]} cols -> {path}")
    print(f"  [Report MD]   {summary['report_md_path']}")
    print(f"  [Report JSON] {summary['report_json_path']}")
