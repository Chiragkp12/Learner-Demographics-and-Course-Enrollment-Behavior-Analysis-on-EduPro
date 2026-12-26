"""Streamlit dashboard entrypoint for EduPro Analytics (Phase 8).

Run locally (Windows 11 / PowerShell):
    streamlit run dashboard/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure project root is importable when invoked via `streamlit run dashboard/app.py`
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from config.settings import APP_SUBTITLE, APP_TITLE, DASHBOARD_CONFIG
from dashboard.components.data_service import (
    apply_global_filters,
    build_derived_snapshots,
    load_processed_tables,
)
from dashboard.components.ui import inject_theme
from dashboard.pages.overview_page import render_data_overview
from dashboard.pages.views_part1 import (
    render_course_analytics,
    render_data_quality,
    render_demographics_vs_preferences,
    render_learner_demographics,
)
from dashboard.pages.views_part2 import (
    render_enrollment_behavior,
    render_reports,
    render_statistical_insights,
    render_teacher_analytics,
    render_transaction_analytics,
)

BRAND_SUBTITLE = "Learner Intelligence & Enrollment Insights"

PAGES = (
    "Overview",
    "Data Quality",
    "Learner Demographics",
    "Course Analytics",
    "Demographics vs Preferences",
    "Enrollment Behavior",
    "Teacher Analytics",
    "Transaction Analytics",
    "Statistical Insights",
    "Reports",
)


def get_app_metadata() -> dict:
    """Return centralized dashboard metadata for programmatic checks."""
    return {
        "title": APP_TITLE,
        "subtitle": BRAND_SUBTITLE,
        "config_subtitle": APP_SUBTITLE,
        "config": DASHBOARD_CONFIG,
        "pages": list(PAGES),
    }


def main() -> None:
    """Configure Streamlit app, apply global filters, and route selected page."""
    st.set_page_config(
        page_title="EduPro Analytics",
        page_icon="",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_theme()

    st.sidebar.markdown(
        f'<div class="sidebar-brand">'
        f'<div class="sidebar-brand-title">{APP_TITLE}</div>'
        f'<div class="sidebar-brand-sub">{BRAND_SUBTITLE}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    page = st.sidebar.radio("Navigation", PAGES, index=0)

    tables = load_processed_tables()
    master_filtered = apply_global_filters(tables["master"])
    learners_f, courses_f, teachers_f = build_derived_snapshots(master_filtered, tables)

    if page == "Overview":
        render_data_overview(
            master_filtered,
            learners_f,
            courses_f,
            teachers_f,
            total_rows=len(tables["master"]),
        )
    elif page == "Data Quality":
        render_data_quality()
    elif page == "Learner Demographics":
        render_learner_demographics(master_filtered, learners_f)
    elif page == "Course Analytics":
        render_course_analytics(master_filtered, courses_f)
    elif page == "Demographics vs Preferences":
        render_demographics_vs_preferences(master_filtered)
    elif page == "Enrollment Behavior":
        render_enrollment_behavior(master_filtered, learners_f)
    elif page == "Teacher Analytics":
        render_teacher_analytics(master_filtered, teachers_f)
    elif page == "Transaction Analytics":
        render_transaction_analytics(master_filtered)
    elif page == "Statistical Insights":
        render_statistical_insights()
    elif page == "Reports":
        render_reports(
            master=master_filtered,
            learners=learners_f,
            courses=courses_f,
            teachers=teachers_f,
            total_rows=len(tables["master"]),
        )


if __name__ == "__main__":
    main()
