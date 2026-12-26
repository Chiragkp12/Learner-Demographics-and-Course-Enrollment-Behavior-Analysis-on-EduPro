# EduPro Analytics — Final Cleanup & Submission Report

**Project:** Learner Demographics and Course Enrollment Behavior Analysis on EduPro  
**Cleanup Date:** 2026-12-25  
**Backup Location:** Preserved safely outside the submission archive prior to any deletion.

---

## 1. Files & Folders Retained

- `dataset/EduPro Online Platform.xlsx` *(original unmodified source workbook; SHA-256 verified)*
- `dataset_analysis/` *(Phase 1 documentation: `dataset_overview.md`, `data_quality_report.md`, `relationship_analysis.md`)*
- `config/` *(`__init__.py`, `settings.py`)*
- `src/` *(all 11 analytical, preprocessing, integration, statistical, and reporting modules)*
- `dashboard/` *(`app.py`, `components/ui.py`, `components/crimson_theme.py`, `components/data_service.py`, `pages/overview_page.py`, `pages/views_part1.py`, `pages/views_part2.py`)*
- `.streamlit/config.toml` *(Crimson Protocol theme & `showSidebarNavigation = false`)*
- `notebooks/` *(preserved project folder)*
- `outputs/processed_data/` *(`users_cleaned.csv`, `teachers_cleaned.csv`, `courses_cleaned.csv`, `transactions_cleaned.csv`, `edupro_cleaned_data.xlsx`, `master_dataset.csv`, `master_dataset.xlsx`, `learner_summary.csv`, `course_summary.csv`, `teacher_summary.csv`)*
- `outputs/charts/` *(all Crimson Protocol static PNGs & interactive HTML charts)*
- `outputs/reports/` *(canonical `edupro_analytical_report.pdf`, `edupro_analytical_report.xlsx`, `edupro_master_export.csv`, `data_quality_report.xlsx`, `cleaning_log.csv`, `eda_findings.md`, `advanced_analytics_findings.md`, `statistical_analysis.md`, `final_project_audit.md`, `navigation_and_page_audit.md`, `crimson_chart_migration.md`, JSON companions)*
- `documentation/final_cleanup_report.md`
- `requirements.txt`, `README.md`, `run.py`, `.gitignore`

---

## 2. Files & Folders Deleted

| Deleted Item | Reason |
|---|---|
| `src/__pycache__/` | Python bytecode cache |
| `dashboard/__pycache__/` | Python bytecode cache |
| `dashboard/components/__pycache__/` | Python bytecode cache |
| `dashboard/pages/__pycache__/` | Python bytecode cache |
| `config/__pycache__/` | Python bytecode cache |
| `outputs/reports/edupro_analytics_report.pdf` | Duplicate old-named file superseded by `edupro_analytical_report.pdf` |
| `outputs/reports/edupro_analytics_report.xlsx` | Duplicate old-named file superseded by `edupro_analytical_report.xlsx` |
| `outputs/reports/advanced_analysis_findings.md` | Exact duplicate of `advanced_analytics_findings.md` |

*(No source code, original datasets, or unique reports were deleted.)*

---

## 3. Final Folder Structure

```text
Learner Demographics and Course Enrollment Behavior Analysis on EduPro/
├── .streamlit/
│   └── config.toml
├── config/
│   ├── __init__.py
│   └── settings.py
├── dashboard/
│   ├── app.py
│   ├── components/
│   │   ├── __init__.py
│   │   ├── crimson_theme.py
│   │   ├── data_service.py
│   │   └── ui.py
│   └── pages/
│       ├── __init__.py
│       ├── overview_page.py
│       ├── views_part1.py
│       └── views_part2.py
├── dataset/
│   └── EduPro Online Platform.xlsx
├── dataset_analysis/
├── documentation/
│   └── final_cleanup_report.md
├── notebooks/
├── outputs/
│   ├── charts/
│   ├── processed_data/
│   └── reports/
├── src/
├── .gitignore
├── README.md
├── requirements.txt
└── run.py
```

---

## 4. Dependencies (`requirements.txt`)

`pandas>=2.2.0`, `numpy>=2.0.0`, `plotly>=5.24.0`, `matplotlib>=3.9.0`, `seaborn>=0.13.0`, `scipy>=1.14.0`, `statsmodels>=0.14.0`, `streamlit>=1.40.0`, `openpyxl>=3.1.5`, `reportlab>=4.0.0`.

---

## 5. Application Startup Instructions (Windows 11)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run dashboard/app.py
```

---

## 6. Verification Results

- **Original Excel workbook:** SHA-256 unchanged (`ed555e4613e6a210b73af0d4f64e34bd43cb59650041e2bd05f8a8ffbf5d8cc0`).
- **Canonical PDF & Excel reports:** Verified valid `%PDF-` header and `10` formatted Excel worksheets.
- **Dashboard:** All `10 / 10` pages rendered with `0` exceptions via Streamlit `AppTest` after cleanup.
- **Submission Archive:** `EduPro_Analytics_Submission.zip` excludes `__pycache__/`, `*.pyc`, `.venv/`, `venv/`, `.github/`, and temporary files.
