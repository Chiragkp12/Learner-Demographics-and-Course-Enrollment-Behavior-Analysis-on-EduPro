"""Cached dataset loading and dynamic sidebar filter utilities."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Tuple

import pandas as pd
import streamlit as st

from config.settings import (
    DATASET_ANALYSIS_DIR,
    PROCESSED_DATA_DIR,
    REPORTS_DIR,
)


@st.cache_data(show_spinner=False)
def load_processed_tables() -> Dict[str, pd.DataFrame]:
    """Load Phase 4 processed CSV tables with Streamlit caching."""
    master = pd.read_csv(
        PROCESSED_DATA_DIR / "master_dataset.csv",
        parse_dates=["TransactionDate"],
    )
    learners = pd.read_csv(
        PROCESSED_DATA_DIR / "learner_summary.csv",
        parse_dates=["FirstEnrollmentDate", "LastEnrollmentDate"],
    )
    courses = pd.read_csv(PROCESSED_DATA_DIR / "course_summary.csv")
    teachers = pd.read_csv(PROCESSED_DATA_DIR / "teacher_summary.csv")
    return {
        "master": master,
        "learners": learners,
        "courses": courses,
        "teachers": teachers,
    }


@st.cache_data(show_spinner=False)
def load_json_report(filename: str) -> Dict[str, Any]:
    """Load a JSON report from ``outputs/reports/`` with caching."""
    path = REPORTS_DIR / filename
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def list_available_reports() -> Dict[str, Path]:
    """Return downloadable Markdown and JSON analytical reports."""
    available: Dict[str, Path] = {}
    for folder, prefix in ((REPORTS_DIR, "Report"), (DATASET_ANALYSIS_DIR, "Phase 1")):
        if folder.is_dir():
            for p in sorted(folder.iterdir()):
                if p.is_file() and p.suffix.lower() in {".md", ".json", ".csv"}:
                    available[f"{prefix}: {p.name}"] = p
    return available


def build_derived_snapshots(
    master_filtered: pd.DataFrame,
    raw_tables: Dict[str, pd.DataFrame],
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Recompute learner, course, and teacher summaries for the filtered view."""
    if master_filtered.empty:
        return (
            raw_tables["learners"].iloc[0:0].copy(),
            raw_tables["courses"].iloc[0:0].copy(),
            raw_tables["teachers"].iloc[0:0].copy(),
        )

    u_agg = (
        master_filtered.groupby("UserID", as_index=False)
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
    learners_f = (
        raw_tables["learners"][["UserID", "UserName", "Age", "AgeGroup", "Gender", "Email"]]
        .merge(u_agg, on="UserID", how="inner")
    )

    c_agg = (
        master_filtered.groupby("CourseID", as_index=False)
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
    courses_f = (
        raw_tables["courses"][
            [
                "CourseID", "CourseName", "CourseCategory", "CourseType",
                "CourseLevel", "CoursePrice", "CoursePriceCategory",
                "CourseDuration", "CourseRating",
            ]
        ]
        .merge(c_agg, on="CourseID", how="inner")
    )

    t_agg = (
        master_filtered.groupby("TeacherID", as_index=False)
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
    teachers_f = (
        raw_tables["teachers"][
            [
                "TeacherID", "TeacherName", "Age", "Gender",
                "Expertise", "YearsOfExperience", "TeacherRating",
            ]
        ]
        .merge(t_agg, on="TeacherID", how="inner")
    )

    return learners_f, courses_f, teachers_f


def apply_global_filters(master: pd.DataFrame) -> pd.DataFrame:
    """Render sidebar global filters and return the filtered master DataFrame."""
    st.sidebar.markdown("---")
    st.sidebar.markdown("#### Global Filters")

    age_groups = sorted(master["AgeGroup"].unique().tolist())
    genders = sorted(master["UserGender"].unique().tolist())
    categories = sorted(master["CourseCategory"].unique().tolist())
    course_types = sorted(master["CourseType"].unique().tolist())
    course_levels = sorted(master["CourseLevel"].unique().tolist())
    teachers = sorted(master["TeacherID"].unique().tolist())
    payment_methods = sorted(master["PaymentMethod"].unique().tolist())

    min_date = master["TransactionDate"].min().date()
    max_date = master["TransactionDate"].max().date()

    def _reset_filters() -> None:
        for k in ("flt_age", "flt_gender", "flt_cat", "flt_type", "flt_level", "flt_teacher", "flt_payment"):
            st.session_state[k] = []
        st.session_state["flt_dates"] = (min_date, max_date)

    # Initialize defaults once in session_state to avoid Streamlit default+state warnings
    for k in ("flt_age", "flt_gender", "flt_cat", "flt_type", "flt_level", "flt_teacher", "flt_payment"):
        st.session_state.setdefault(k, [])
    st.session_state.setdefault("flt_dates", (min_date, max_date))

    st.sidebar.button("Reset Filters", on_click=_reset_filters, width="stretch", key="btn_reset_filters")

    sel_age = st.sidebar.multiselect("Age Group", age_groups, key="flt_age")
    sel_gender = st.sidebar.multiselect("Gender", genders, key="flt_gender")
    sel_cat = st.sidebar.multiselect("Course Category", categories, key="flt_cat")
    sel_type = st.sidebar.multiselect("Course Type", course_types, key="flt_type")
    sel_level = st.sidebar.multiselect("Course Level", course_levels, key="flt_level")
    sel_teacher = st.sidebar.multiselect("Teacher (TeacherID)", teachers, key="flt_teacher")
    sel_payment = st.sidebar.multiselect("Payment Method", payment_methods, key="flt_payment")
    sel_dates = st.sidebar.date_input(
        "Date Range",
        min_value=min_date,
        max_value=max_date,
        key="flt_dates",
    )

    filtered = master
    if sel_age:
        filtered = filtered[filtered["AgeGroup"].isin(sel_age)]
    if sel_gender:
        filtered = filtered[filtered["UserGender"].isin(sel_gender)]
    if sel_cat:
        filtered = filtered[filtered["CourseCategory"].isin(sel_cat)]
    if sel_type:
        filtered = filtered[filtered["CourseType"].isin(sel_type)]
    if sel_level:
        filtered = filtered[filtered["CourseLevel"].isin(sel_level)]
    if sel_teacher:
        filtered = filtered[filtered["TeacherID"].isin(sel_teacher)]
    if sel_payment:
        filtered = filtered[filtered["PaymentMethod"].isin(sel_payment)]
    if isinstance(sel_dates, (list, tuple)) and len(sel_dates) == 2:
        start_d, end_d = sel_dates
        filtered = filtered[
            (filtered["TransactionDate"].dt.date >= start_d)
            & (filtered["TransactionDate"].dt.date <= end_d)
        ]

    st.sidebar.caption(f"Showing **{len(filtered):,}** of **{len(master):,}** enrollments")
    return filtered
