"""Centralized project settings and path configuration for EduPro Analytics.

All paths are resolved dynamically relative to the project root so the codebase
remains portable across Windows 11, macOS, and Linux without hardcoded paths.
"""

from pathlib import Path
from typing import Dict, List, Tuple

# ---------------------------------------------------------------------------
# Project Root & Core Directories (Relative / Portable via pathlib)
# ---------------------------------------------------------------------------
BASE_DIR: Path = Path(__file__).resolve().parent.parent

DATASET_DIR: Path = BASE_DIR / "dataset"
DATASET_FILENAME: str = "EduPro Online Platform.xlsx"
DATASET_PATH: Path = DATASET_DIR / DATASET_FILENAME

DATASET_ANALYSIS_DIR: Path = BASE_DIR / "dataset_analysis"
SRC_DIR: Path = BASE_DIR / "src"
CONFIG_DIR: Path = BASE_DIR / "config"
NOTEBOOKS_DIR: Path = BASE_DIR / "notebooks"

DASHBOARD_DIR: Path = BASE_DIR / "dashboard"
DASHBOARD_PAGES_DIR: Path = DASHBOARD_DIR / "pages"
DASHBOARD_COMPONENTS_DIR: Path = DASHBOARD_DIR / "components"

OUTPUTS_DIR: Path = BASE_DIR / "outputs"
CHARTS_DIR: Path = OUTPUTS_DIR / "charts"
REPORTS_DIR: Path = OUTPUTS_DIR / "reports"
PROCESSED_DATA_DIR: Path = OUTPUTS_DIR / "processed_data"

# ---------------------------------------------------------------------------
# Workbook Schema Constants (Verified in Phase 1)
# ---------------------------------------------------------------------------
SHEET_NAMES: Tuple[str, ...] = ("Users", "Teachers", "Courses", "Transactions")

PRIMARY_KEYS: Dict[str, str] = {
    "Users": "UserID",
    "Teachers": "TeacherID",
    "Courses": "CourseID",
    "Transactions": "TransactionID",
}

FOREIGN_KEYS: Dict[str, str] = {
    "UserID": "Users",
    "CourseID": "Courses",
    "TeacherID": "Teachers",
}

# ---------------------------------------------------------------------------
# Application & Dashboard Configuration
# ---------------------------------------------------------------------------
APP_TITLE: str = "EduPro Analytics"
APP_SUBTITLE: str = (
    "Learner Demographics and Course Enrollment Behavior Analysis"
)
APP_VERSION: str = "0.2.0"

DASHBOARD_CONFIG: Dict[str, object] = {
    "page_title": f"{APP_TITLE} — Enrollment & Demographics",
    "page_icon": "🎓",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
    "date_display_format": "%Y-%m-%d",
    "currency_symbol": "",  # Currency unit not specified in source workbook
    "default_color_palette": "Set2",
}

# ---------------------------------------------------------------------------
# Demographic Age Group Definitions (Users.Age spans 15-35 in source data)
# ---------------------------------------------------------------------------
AGE_GROUP_BINS: List[int] = [14, 17, 24, 29, 34, 35]
AGE_GROUP_LABELS: List[str] = [
    "15-17 (Minor / High School)",
    "18-24 (Young Adult / College)",
    "25-29 (Early Career)",
    "30-34 (Mid Career)",
    "35+ (Experienced)",
]

AGE_GROUPS: Dict[str, Tuple[int, int]] = {
    "15-17 (Minor / High School)": (15, 17),
    "18-24 (Young Adult / College)": (18, 24),
    "25-29 (Early Career)": (25, 29),
    "30-34 (Mid Career)": (30, 34),
    "35+ (Experienced)": (35, 120),
}

# ---------------------------------------------------------------------------
# Cohort & Data-Quality Reference Constants (from Phase 1 findings)
# ---------------------------------------------------------------------------
POWER_USER_MIN_TRANSACTIONS: int = 9
TOP_DOMINANT_TEACHER_IDS: Tuple[str, ...] = ("TC00040", "TC00042")


def get_managed_directories() -> Dict[str, Path]:
    """Return a mapping of named project directories managed by settings."""
    return {
        "dataset": DATASET_DIR,
        "dataset_analysis": DATASET_ANALYSIS_DIR,
        "src": SRC_DIR,
        "config": CONFIG_DIR,
        "notebooks": NOTEBOOKS_DIR,
        "dashboard": DASHBOARD_DIR,
        "dashboard_pages": DASHBOARD_PAGES_DIR,
        "dashboard_components": DASHBOARD_COMPONENTS_DIR,
        "outputs": OUTPUTS_DIR,
        "outputs_charts": CHARTS_DIR,
        "outputs_reports": REPORTS_DIR,
        "outputs_processed_data": PROCESSED_DATA_DIR,
    }


def ensure_directories() -> None:
    """Create required output and working directories if they do not exist."""
    for path in (
        CHARTS_DIR,
        REPORTS_DIR,
        PROCESSED_DATA_DIR,
        NOTEBOOKS_DIR,
        DASHBOARD_PAGES_DIR,
        DASHBOARD_COMPONENTS_DIR,
    ):
        path.mkdir(parents=True, exist_ok=True)
