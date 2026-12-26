"""Schema, key, data-type, numerical, and date validation for EduPro tables.

All checks are non-destructive and return structured dictionaries suitable for
programmatic assertions and automated data quality reporting.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

import pandas as pd

from config.settings import FOREIGN_KEYS, PRIMARY_KEYS

EXPECTED_DTYPES: Dict[str, Dict[str, str]] = {
    "Users": {
        "UserID": "string",
        "UserName": "string",
        "Age": "numeric",
        "Gender": "string",
        "Email": "string",
    },
    "Teachers": {
        "TeacherID": "string",
        "TeacherName": "string",
        "Age": "numeric",
        "Gender": "string",
        "Expertise": "string",
        "YearsOfExperience": "numeric",
        "TeacherRating": "numeric",
    },
    "Courses": {
        "CourseID": "string",
        "CourseName": "string",
        "CourseCategory": "string",
        "CourseType": "string",
        "CourseLevel": "string",
        "CoursePrice": "numeric",
        "CourseDuration": "numeric",
        "CourseRating": "numeric",
    },
    "Transactions": {
        "TransactionID": "string",
        "UserID": "string",
        "CourseID": "string",
        "TransactionDate": "datetime",
        "Amount": "numeric",
        "PaymentMethod": "string",
        "TeacherID": "string",
    },
}

NUMERIC_RULES: Dict[str, Dict[str, Dict[str, float]]] = {
    "Users": {
        "Age": {"min": 13, "max": 100},
    },
    "Teachers": {
        "Age": {"min": 18, "max": 80},
        "YearsOfExperience": {"min": 0, "max": 60},
        "TeacherRating": {"min": 1.0, "max": 5.0},
    },
    "Courses": {
        "CoursePrice": {"min": 0.0, "max": 10000.0},
        "CourseDuration": {"min": 0.01, "max": 1000.0},
        "CourseRating": {"min": 1.0, "max": 5.0},
    },
    "Transactions": {
        "Amount": {"min": 0.0, "max": 10000.0},
    },
}

ID_PATTERNS: Dict[str, str] = {
    "UserID": r"^U\d{5}$",
    "TeacherID": r"^TC\d{5}$",
    "CourseID": r"^CR\d{5}$",
    "TransactionID": r"^TT\d{5}$",
}

SENTINEL_STRINGS = {"", "na", "n/a", "null", "none", "nan", "-", "--", "unknown"}


def check_missing_values(df: pd.DataFrame) -> Dict[str, Any]:
    """Count explicit NaN/NaT values and hidden blank/sentinel strings."""
    by_column: Dict[str, Dict[str, int]] = {}
    total_missing = 0
    total_sentinels = 0

    for col in df.columns:
        null_count = int(df[col].isna().sum())
        sentinel_count = 0
        if pd.api.types.is_object_dtype(df[col]) or pd.api.types.is_string_dtype(df[col]):
            stripped = df[col].dropna().astype(str).str.strip().str.lower()
            sentinel_count = int(stripped.isin(SENTINEL_STRINGS).sum())
        by_column[str(col)] = {
            "null_count": null_count,
            "sentinel_string_count": sentinel_count,
        }
        total_missing += null_count
        total_sentinels += sentinel_count

    return {
        "total_null_cells": total_missing,
        "total_sentinel_strings": total_sentinels,
        "by_column": by_column,
    }


def check_duplicates(df: pd.DataFrame, primary_key: str) -> Dict[str, int]:
    """Check full-row duplicates, non-PK duplicates, and duplicate PKs."""
    dup_full_extra = int(df.duplicated(keep="first").sum())
    dup_pk_extra = (
        int(df[primary_key].duplicated(keep="first").sum())
        if primary_key in df.columns
        else -1
    )
    non_pk_cols = [c for c in df.columns if c != primary_key]
    dup_non_pk_extra = (
        int(df.duplicated(subset=non_pk_cols, keep="first").sum())
        if non_pk_cols
        else 0
    )
    return {
        "duplicate_full_rows": dup_full_extra,
        "duplicate_primary_keys": dup_pk_extra,
        "duplicate_rows_ignoring_pk": dup_non_pk_extra,
    }


def check_data_types(df: pd.DataFrame, sheet_name: str) -> Dict[str, Any]:
    """Verify actual column dtypes align with expected logical types."""
    expected = EXPECTED_DTYPES.get(sheet_name, {})
    issues: List[str] = []
    column_types: Dict[str, Dict[str, Any]] = {}

    for col, exp_kind in expected.items():
        if col not in df.columns:
            issues.append(f"Missing expected column '{col}'")
            continue
        ser = df[col]
        if exp_kind == "string":
            ok = pd.api.types.is_object_dtype(ser) or pd.api.types.is_string_dtype(ser)
        elif exp_kind == "numeric":
            ok = pd.api.types.is_numeric_dtype(ser)
        elif exp_kind == "datetime":
            ok = pd.api.types.is_datetime64_any_dtype(ser)
        else:
            ok = True

        column_types[col] = {
            "actual_dtype": str(ser.dtype),
            "expected_kind": exp_kind,
            "is_valid": bool(ok),
        }
        if not ok:
            issues.append(
                f"Column '{col}' has dtype '{ser.dtype}' (expected {exp_kind})"
            )

    return {"is_valid": len(issues) == 0, "issues": issues, "columns": column_types}


def check_numerical_values(df: pd.DataFrame, sheet_name: str) -> Dict[str, Any]:
    """Check numeric columns for negatives and out-of-range values."""
    rules = NUMERIC_RULES.get(sheet_name, {})
    results: Dict[str, Dict[str, Any]] = {}
    total_invalid = 0

    for col, bounds in rules.items():
        if col not in df.columns:
            continue
        ser = pd.to_numeric(df[col], errors="coerce")
        coerced_na = int(ser.isna().sum() - df[col].isna().sum())
        below_min = int((ser < bounds["min"]).sum())
        above_max = int((ser > bounds["max"]).sum())
        negatives = int((ser < 0).sum())
        invalid_count = coerced_na + below_min + above_max
        total_invalid += invalid_count
        results[col] = {
            "min_allowed": bounds["min"],
            "max_allowed": bounds["max"],
            "actual_min": None if ser.dropna().empty else float(ser.min()),
            "actual_max": None if ser.dropna().empty else float(ser.max()),
            "coerced_na_count": coerced_na,
            "negative_count": negatives,
            "below_min_count": below_min,
            "above_max_count": above_max,
            "invalid_count": invalid_count,
        }

    # Cross-field check: Teacher implied start age (Age - YearsOfExperience)
    extra_checks: Dict[str, Any] = {}
    if sheet_name == "Teachers" and {"Age", "YearsOfExperience"}.issubset(df.columns):
        implied_start = df["Age"] - df["YearsOfExperience"]
        extra_checks["implied_start_age_lt_18"] = int((implied_start < 18).sum())
        extra_checks["implied_start_age_min"] = int(implied_start.min())

    # Cross-field check: CourseType vs CoursePrice
    if sheet_name == "Courses" and {"CourseType", "CoursePrice"}.issubset(df.columns):
        ctype = df["CourseType"].astype(str).str.strip().str.lower()
        extra_checks["free_with_nonzero_price"] = int(
            ((ctype == "free") & (df["CoursePrice"] != 0)).sum()
        )
        extra_checks["paid_with_zero_or_neg_price"] = int(
            ((ctype == "paid") & (df["CoursePrice"] <= 0)).sum()
        )

    return {
        "total_invalid_values": total_invalid,
        "columns": results,
        "cross_field_checks": extra_checks,
    }


def check_transaction_dates(df: pd.DataFrame) -> Dict[str, Any]:
    """Validate TransactionDate parseability, range, and calendar coverage."""
    if "TransactionDate" not in df.columns:
        return {"is_valid": False, "error": "Missing TransactionDate column"}

    parsed = pd.to_datetime(df["TransactionDate"], errors="coerce")
    invalid_count = int(parsed.isna().sum())
    non_null = parsed.dropna()
    min_date = non_null.min()
    max_date = non_null.max()

    missing_dates: List[str] = []
    if not non_null.empty:
        full_calendar = pd.date_range(min_date.normalize(), f"{max_date.year}-12-31")
        present = set(non_null.dt.normalize())
        missing_dates = [
            d.strftime("%Y-%m-%d") for d in full_calendar if d not in present
        ]

    return {
        "is_valid": invalid_count == 0,
        "invalid_or_nat_count": invalid_count,
        "min_date": None if non_null.empty else min_date.strftime("%Y-%m-%d"),
        "max_date": None if non_null.empty else max_date.strftime("%Y-%m-%d"),
        "unique_dates": int(non_null.dt.normalize().nunique()),
        "missing_calendar_dates_count": len(missing_dates),
        "missing_calendar_dates": missing_dates,
    }


def check_id_formats(df: pd.DataFrame, sheet_name: str) -> Dict[str, int]:
    """Check ID columns match expected prefix and digit padding."""
    invalid_by_col: Dict[str, int] = {}
    for col, pattern in ID_PATTERNS.items():
        if col in df.columns:
            regex = re.compile(pattern)
            invalid = int(
                (~df[col].dropna().astype(str).str.strip().apply(lambda x: bool(regex.match(x)))).sum()
            )
            invalid_by_col[col] = invalid
    return invalid_by_col


def check_foreign_keys(data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """Verify all foreign keys in Transactions map to valid master records."""
    tx = data["Transactions"]
    fk_results: Dict[str, Dict[str, Any]] = {}
    total_invalid = 0

    for fk_col, ref_sheet in FOREIGN_KEYS.items():
        pk_col = PRIMARY_KEYS[ref_sheet]
        valid_keys = set(data[ref_sheet][pk_col].dropna())
        invalid_mask = ~tx[fk_col].isin(valid_keys)
        invalid_count = int(invalid_mask.sum())
        total_invalid += invalid_count
        fk_results[f"Transactions.{fk_col} -> {ref_sheet}.{pk_col}"] = {
            "valid_count": int((~invalid_mask).sum()),
            "invalid_count": invalid_count,
            "invalid_examples": tx.loc[invalid_mask, fk_col].unique().tolist()[:10],
        }

    # Check repeat (UserID, CourseID) enrollments
    repeat_uc = int(tx.duplicated(subset=["UserID", "CourseID"], keep="first").sum())

    # Check Transaction.Amount vs Course.CoursePrice
    price_map = data["Courses"].set_index("CourseID")["CoursePrice"]
    mapped_price = tx["CourseID"].map(price_map)
    price_mismatches = int(((tx["Amount"] - mapped_price).round(4) != 0).sum())

    return {
        "total_invalid_foreign_keys": total_invalid,
        "foreign_keys": fk_results,
        "repeat_user_course_pairs": repeat_uc,
        "amount_vs_course_price_mismatches": price_mismatches,
    }


def check_domain_notes(data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """Capture Phase 1-identified domain caveats that are NOT row deletions."""
    courses = data["Courses"]
    users = data["Users"]
    tx = data["Transactions"]

    dup_course_name_rows = int(courses["CourseName"].duplicated(keep=False).sum())
    dup_course_names = sorted(
        courses.loc[courses["CourseName"].duplicated(keep=False), "CourseName"].unique().tolist()
    )

    minor_users = int((users["Age"] < 18).sum())

    tx_with_type = tx.merge(courses[["CourseID", "CourseType"]], on="CourseID", how="left")
    free_tx_with_pm = int(
        ((tx_with_type["CourseType"] == "Free") & tx_with_type["PaymentMethod"].notna()).sum()
    )

    # Keyword-based CourseName vs CourseLevel mismatch check
    mismatch_ids: List[Dict[str, str]] = []
    for _, row in courses.iterrows():
        name_l = str(row["CourseName"]).lower()
        lvl = str(row["CourseLevel"])
        if any(k in name_l for k in ("beginner", "basics", "fundamentals", "intro")) and lvl == "Advanced":
            mismatch_ids.append(
                {"CourseID": row["CourseID"], "CourseName": row["CourseName"], "CourseLevel": lvl}
            )
        elif any(k in name_l for k in ("advanced", "mastery")) and lvl == "Beginner":
            mismatch_ids.append(
                {"CourseID": row["CourseID"], "CourseName": row["CourseName"], "CourseLevel": lvl}
            )

    # Teacher concentration (TC00040 & TC00042)
    u_counts = tx.groupby("UserID").size()
    power_users = int((u_counts >= 9).sum())
    top2_tx = int(tx["TeacherID"].isin(["TC00040", "TC00042"]).sum())

    return {
        "duplicate_course_name_rows": dup_course_name_rows,
        "duplicate_course_names": dup_course_names,
        "title_vs_level_mismatches": mismatch_ids,
        "low_priced_paid_courses_under_10": courses.loc[
            (courses["CourseType"] == "Paid") & (courses["CoursePrice"] < 10),
            ["CourseID", "CourseName", "CoursePrice"],
        ].to_dict(orient="records"),
        "free_transactions_with_payment_method": free_tx_with_pm,
        "minor_users_age_under_18": minor_users,
        "power_users_9plus_tx": power_users,
        "top2_teacher_tx_count": top2_tx,
        "top2_teacher_tx_pct": round(top2_tx / len(tx) * 100, 2) if len(tx) else 0.0,
    }


def compute_data_quality_scores(
    validation_report: Dict[str, Any],
) -> Dict[str, Any]:
    """Compute transparent per-sheet and overall workbook data-quality scores.

    Formula & Weights (0-100 scale):
    - Completeness (25%): % of non-null, non-sentinel cells
    - Uniqueness (20%): % of rows without full-row or PK duplication
    - Validity (25%): % of rows passing numeric, ID-format, and date rules
    - Consistency (15%): % of rows passing cross-field consistency checks
      (e.g., CourseType vs CoursePrice, Amount vs CoursePrice, Teacher start age)
    - Referential Integrity (15%): % of FK lookups matching valid master keys
      (Transactions only; 100.0% for master dimension tables with unique PKs)
    """
    weights = {
        "completeness": 0.25,
        "uniqueness": 0.20,
        "validity": 0.25,
        "consistency": 0.15,
        "referential_integrity": 0.15,
    }
    ri = validation_report["referential_integrity"]
    sheet_scores: Dict[str, Dict[str, float]] = {}

    for sheet_name, rep in validation_report["sheets"].items():
        n_rows = max(int(rep["row_count"]), 1)
        n_cols = max(int(rep["column_count"]), 1)
        total_cells = n_rows * n_cols

        # Completeness
        bad_cells = (
            rep["missing_values"]["total_null_cells"]
            + rep["missing_values"]["total_sentinel_strings"]
        )
        completeness = max(0.0, (total_cells - bad_cells) / total_cells * 100.0)

        # Uniqueness
        dup_penalty = (
            rep["duplicates"]["duplicate_full_rows"]
            + rep["duplicates"]["duplicate_primary_keys"]
        )
        uniqueness = max(0.0, (n_rows - dup_penalty) / n_rows * 100.0)

        # Validity (numeric + ID formats + TransactionDate)
        val_issues = rep["numerical_values"]["total_invalid_values"]
        val_issues += sum(rep["id_format_invalid_counts"].values())
        if sheet_name == "Transactions" and "transaction_dates" in rep:
            val_issues += rep["transaction_dates"]["invalid_or_nat_count"]
        validity = max(0.0, (n_rows - val_issues) / n_rows * 100.0)

        # Consistency (cross-field rules)
        cons_issues = 0
        xf = rep["numerical_values"].get("cross_field_checks", {})
        if sheet_name == "Teachers":
            cons_issues += int(xf.get("implied_start_age_lt_18", 0))
        elif sheet_name == "Courses":
            cons_issues += int(xf.get("free_with_nonzero_price", 0))
            cons_issues += int(xf.get("paid_with_zero_or_neg_price", 0))
        elif sheet_name == "Transactions":
            cons_issues += int(ri["amount_vs_course_price_mismatches"])
        consistency = max(0.0, (n_rows - cons_issues) / n_rows * 100.0)

        # Referential integrity
        if sheet_name == "Transactions":
            total_fk_lookups = n_rows * 3
            ref_score = max(
                0.0,
                (total_fk_lookups - ri["total_invalid_foreign_keys"]) / total_fk_lookups * 100.0,
            )
        else:
            ref_score = 100.0 if rep["duplicates"]["duplicate_primary_keys"] == 0 else max(
                0.0,
                (n_rows - rep["duplicates"]["duplicate_primary_keys"]) / n_rows * 100.0,
            )

        weighted = (
            completeness * weights["completeness"]
            + uniqueness * weights["uniqueness"]
            + validity * weights["validity"]
            + consistency * weights["consistency"]
            + ref_score * weights["referential_integrity"]
        )
        sheet_scores[sheet_name] = {
            "Completeness": round(completeness, 2),
            "Uniqueness": round(uniqueness, 2),
            "Validity": round(validity, 2),
            "Consistency": round(consistency, 2),
            "ReferentialIntegrity": round(ref_score, 2),
            "OverallScore": round(weighted, 2),
        }

    overall_workbook_score = round(
        sum(s["OverallScore"] for s in sheet_scores.values()) / max(len(sheet_scores), 1),
        2,
    )
    return {
        "weights": weights,
        "formula": (
            "Overall = 0.25*Completeness + 0.20*Uniqueness + 0.25*Validity + "
            "0.15*Consistency + 0.15*ReferentialIntegrity"
        ),
        "sheets": sheet_scores,
        "overall_workbook_score": overall_workbook_score,
    }


def validate_dataset(data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """Run all validation checks across the four EduPro tables."""
    sheet_reports: Dict[str, Any] = {}
    for sheet_name, df in data.items():
        if df.empty:
            raise ValueError(f"Cannot validate empty dataset for sheet '{sheet_name}'.")
        pk = PRIMARY_KEYS[sheet_name]
        if pk not in df.columns:
            raise ValueError(f"Missing required primary key column '{pk}' in sheet '{sheet_name}'.")
        report: Dict[str, Any] = {
            "row_count": int(len(df)),
            "column_count": int(df.shape[1]),
            "missing_values": check_missing_values(df),
            "duplicates": check_duplicates(df, pk),
            "data_types": check_data_types(df, sheet_name),
            "numerical_values": check_numerical_values(df, sheet_name),
            "id_format_invalid_counts": check_id_formats(df, sheet_name),
        }
        if sheet_name == "Transactions":
            report["transaction_dates"] = check_transaction_dates(df)
        sheet_reports[sheet_name] = report

    result = {
        "sheets": sheet_reports,
        "referential_integrity": check_foreign_keys(data),
        "domain_notes": check_domain_notes(data),
    }
    result["quality_scores"] = compute_data_quality_scores(result)
    return result
