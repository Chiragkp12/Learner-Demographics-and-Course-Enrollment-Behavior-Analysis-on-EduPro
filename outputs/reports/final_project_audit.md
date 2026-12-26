# EduPro Analytics — Final Project Audit Report (Phase 10)

**Project:** Learner Demographics and Course Enrollment Behavior Analysis on EduPro  
**Audit Date:** 2026-12-25  
**Environment:** Windows 11 | Python `3.13.7`  
**Source Workbook Integrity:** `dataset/EduPro Online Platform.xlsx` (`525,199` B | SHA-256 `ed555e4613e6a210b73af0d4f64e34bd43cb59650041e2bd05f8a8ffbf5d8cc0` — **unmodified**)

---

## A. Project Status

- **Overall Completion Status:** **PASS — Ready for academic evaluation, portfolio demonstration, and technical presentation.**
- **Implemented Modules (`src/` — 11/11):** `data_loader.py`, `data_validation.py`, `data_cleaning.py`, `data_integration.py`, `demographic_analysis.py`, `enrollment_analysis.py`, `behavioral_analysis.py`, `teacher_analysis.py`, `transaction_analysis.py`, `statistical_analysis.py`, `report_generator.py`.
- **Dashboard (`dashboard/`):** `app.py`, `components/ui.py`, `components/data_service.py`, `pages/overview_page.py`, `pages/views_part1.py`, `pages/views_part2.py`.
- **Remaining Limitations:**
  - Dataset captures enrollment transactions only (no completion, retention, or learning-outcome metrics).
  - Extreme structural concentration: `TC00040` and `TC00042` exclusively serve all `454` power users (`60.86%` of tx, `62.18%` of revenue).
  - All seven 31st-of-month dates in 2025 are absent; currency and duration units are unspecified.
  - Repeat learner rows (`1–16` tx) violate strict row-level independence in Chi-square tests.
  - Live browser visual rendering and file-download dialog clicks were verified structurally via Streamlit `AppTest` (not manually clicked inside Chrome).

---

## B. Data Quality

| Sheet | Original Rows | Cleaned Rows | Removed | Nulls | Duplicate PKs | Quality Score |
|---|---:|---:|---:|---:|---:|---:|
| `Users` | 3,000 | 3,000 | 0 | 0 | 0 | **100.0** |
| `Teachers` | 60 | 60 | 0 | 0 | 0 | **100.0** |
| `Courses` | 60 | 60 | 0 | 0 | 0 | **100.0** |
| `Transactions` | 10,000 | 10,000 | 0 | 0 | 0 | **100.0** |
| **Overall Workbook** | **13,120** | **13,120** | **0** | **0** | **0** | **100.0** |

- **Referential Integrity:** `0` invalid foreign keys across `30,000` lookups; `10,000 / 10,000` exact `Amount == CoursePrice` matches; `0` repeat `(UserID, CourseID)` pairs.
- **Row-by-row master spot-check:** Verified `TT00001`, `TT02500`, `TT05000`, `TT07500`, and `TT10000` against all four raw Excel sheets (`100%` match).
- **Domain caveats preserved (not deleted):** `7` missing 31st-of-month dates, `2` duplicate `CourseName`s (`4` rows), `4` title-vs-level mismatches, `CR00028` priced at `0.78`, `PaymentMethod` on `6,403` free transactions, and `433` minor learners (`Age < 18`).

---

## C. Analytical Validation

- **Enrollment totals:** `10,000` verified independently across `master_dataset.csv`, `learner_summary.csv`, `course_summary.csv`, and `teacher_summary.csv`.
- **Revenue reconciliation:** `911,323.47` exact match across all tables (`3,597` paid tx, avg `253.36`, median `285.05`).
- **Behavioral metrics:** Avg `3.3333` / median `1.0` enrollments/learner; `1,620` single-course, `1,380` multi-course, `454` power users (`9–16` tx); Gini `0.5459`.
- **Course popularity:** Top course verified independently as `CR00021` (*Data Analysis with Python*, `196` enrollments).
- **Statistical validation:** All `4` Chi-square tests independently recomputed (`all expected cells >= 5`, $\alpha = 0.05$, Holm-Bonferroni & Bonferroni adjusted). None show significant association; all Cramér's V values are **negligible** (`0.0044–0.0296`). Arbitrary ID columns are excluded from all correlation analyses.
- **Discrepancies identified & resolved:** None in analytical calculations. One privacy improvement was applied in Phase 10: `generate_csv_bytes` now omits learner `Email` addresses by default (`include_pii=False`).

---

## D. Dashboard Validation

- **All 10 Pages Verified (`AppTest`, `0` exceptions):**
  1. `Overview` (3-column dark enterprise layout, 5 compact KPIs, monthly bar chart, `RdBu_r` correlation heatmap, semicircular Data Quality gauge, category progress bars, 5 live insights, ranked dot list, Executive Report preview card, 2 prominent bottom-right KPIs)
  2. `Data Quality` (matrix, join status, Phase 3 scores, domain caveats)
  3. `Learner Demographics`
  4. `Course Analytics`
  5. `Demographics vs Preferences` (counts / row % toggle)
  6. `Enrollment Behavior`
  7. `Teacher Analytics`
  8. `Transaction Analytics` (Paid-only payment-method donut + Free-only edge case verified)
  9. `Statistical Insights`
  10. `Reports` (dynamic PDF/Excel/CSV + 4 cleaned sheet CSV exports)
- **Filters Tested:** All `8` global sidebar filters (`Age Group`, `Gender`, `Course Category`, `Course Type`, `Course Level`, `TeacherID`, `Payment Method`, `Date Range`), multi-filter combinations, empty filter state (`Marketing` + `Paid`), and reset behavior — all passed with `0` exceptions.
- **Privacy Check:** No personal learner `Email` values are displayed in any dashboard table, PDF report, Excel report, or default downloadable CSV export.

---

## E. Report Validation

| Format | Artifact | Verification Result |
|---|---|---|
| **PDF** | `outputs/reports/edupro_analytical_report.pdf` | **PASS** — `263,310` B, valid `%PDF-` header, cover page, embedded charts, pagination, headers/footers |
| **Excel** | `outputs/reports/edupro_analytical_report.xlsx` | **PASS** — `15,466` B, `10` styled worksheets verified |
| **Data Quality Excel** | `outputs/reports/data_quality_report.xlsx` | **PASS** — `11,586` B, `7` worksheets verified |
| **Cleaning Log CSV** | `outputs/reports/cleaning_log.csv` | **PASS** — `30 × 8` verified |
| **Master & Cleaned CSVs** | `outputs/processed_data/*.csv` | **PASS** — Exact counts verified (`3,000 / 60 / 60 / 10,000 / 10,000`) |

---

## F. Performance

- **Raw Excel load time:** `1.542s` (run only in Phase 3 preprocessing, never on every dashboard rerun)
- **Processed CSV load time:** `0.108s` (cached via `@st.cache_data` in Streamlit)
- **`master_dataset` memory footprint:** `12.41 MB`
- **Dynamic filtered report generation (PDF + Excel + CSV):** `0.813s`
- **Remaining note:** The `Reports` page builds dynamic PDF/Excel/CSV bytes during page render (~`0.8s`). This is fast for `10,000` rows, and could be moved to session-triggered callbacks if the dataset grows by >10×.

---

## G. Final Execution

- **Python Version:** `3.13.7`
- **Dependency Status:** All `10 / 10` packages verified (`pandas 2.3.3`, `numpy 2.4.1`, `openpyxl 3.1.5`, `matplotlib 3.10.8`, `seaborn 0.13.2`, `plotly 6.7.0`, `scipy 1.16.0`, `statsmodels 0.15.0`, `streamlit 1.56.0`, `reportlab 4.4.9`).
- **Install & Launch Commands (Windows 11):**
  ```powershell
  pip install -r requirements.txt
  streamlit run dashboard/app.py
  ```
- **Final Verification Result:** **PASS (`0` critical issues, `0` exceptions across all automated checks).**
