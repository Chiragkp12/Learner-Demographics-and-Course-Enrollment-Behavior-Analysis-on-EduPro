# EduPro Analytics

**Learner Intelligence & Enrollment Insights**

A modular, end-to-end Python analytics platform and interactive enterprise Streamlit dashboard for inspecting, validating, integrating, analyzing, and reporting on the **EduPro Online Platform** dataset.

---

## Key Features

- **Read-only preprocessing & validation pipeline:** Preserves the original Excel workbook untouched, checks missing/sentinel values, duplicates, types, numerical ranges, date coverage, ID regex formats, and foreign-key integrity.
- **Star-schema data integration:** Joins `Transactions` with `Users`, `Courses`, and `Teachers` via strict `many_to_one` left joins, derives consistent analytical features (`AgeGroup`, date components, `CoursePriceCategory`, `LearnerEnrollmentCount`, `LearnerCohort`, `IsPaidTransaction`, `IsDominantTeacher`, `IsExpertiseMatch`), and exports consolidated CSVs.
- **Exploratory & advanced analytics:** Reusable modules covering learner demographics, course popularity (`CourseID`-keyed), demographics-vs-course-preferences, behavioral segmentation (Gini & Pareto concentration), instructor workload/expertise alignment, and transaction/pricing tiers.
- **Statistical testing:** Descriptive statistics, Chi-square tests of independence with Cramér's V effect sizes, Holm-Bonferroni & Bonferroni multiple-comparison adjustments, and meaningful Pearson/Spearman correlations (excluding arbitrary IDs).
- **Interactive enterprise dashboard:** Dark-navy/blue/cyan Streamlit + Plotly interface with 10 navigation pages, 8 global sidebar filters, empty-state guards, and `@st.cache_data` caching.
- **Automated multi-format reporting:** Dynamic **PDF** (ReportLab), **Excel** (6 styled OpenPyXL worksheets), and **CSV** exports that respect active global filters.

---

## Technology Stack

- **Data & Computation:** Python 3.11–3.13, Pandas, NumPy, OpenPyXL
- **Statistics:** SciPy, Statsmodels
- **Visualization & UI:** Plotly, Matplotlib, Seaborn, Streamlit
- **Reporting:** ReportLab (PDF), OpenPyXL (Excel), UTF-8 CSV

---

## Dataset Structure (`dataset/EduPro Online Platform.xlsx`)

The source workbook contains **4 visible sheets** (read-only; SHA-256 verified unchanged):

| Sheet | Rows | Columns | Primary Key | Key Attributes |
|---|---:|---:|---|---|
| `Users` | 3,000 | 5 | `UserID` (`U00001`–`U03000`) | `UserName`, `Age` (15–35), `Gender`, `Email` |
| `Teachers` | 60 | 7 | `TeacherID` (`TC00001`–`TC00060`) | `TeacherName`, `Age`, `Gender`, `Expertise`, `YearsOfExperience`, `TeacherRating` |
| `Courses` | 60 | 8 | `CourseID` (`CR00001`–`CR00060`) | `CourseName`, `CourseCategory`, `CourseType`, `CourseLevel`, `CoursePrice`, `CourseDuration`, `CourseRating` |
| `Transactions` | 10,000 | 7 | `TransactionID` (`TT00001`–`TT10000`) | `UserID`, `CourseID`, `TeacherID`, `TransactionDate` (2025), `Amount`, `PaymentMethod` |

---

## Project Architecture

```text
.
├── config/
│   ├── __init__.py
│   └── settings.py                 # Centralized paths, schema, dashboard & age-group config
├── dashboard/
│   ├── app.py                      # Streamlit entrypoint & routing
│   ├── components/
│   │   ├── data_service.py         # Cached data loaders & global sidebar filters
│   │   └── ui.py                   # Dark-navy theme, KPI cards & Plotly helpers
│   └── pages/
│       ├── views_part1.py          # Pages 1–5
│       └── views_part2.py          # Pages 6–10
├── dataset/
│   └── EduPro Online Platform.xlsx # Original unmodified source workbook
├── dataset_analysis/               # Phase 1 inspection documentation
├── outputs/
│   ├── charts/                     # Static PNG & interactive Plotly HTML charts
│   ├── processed_data/             # Cleaned CSVs, master_dataset.csv & summary tables
│   └── reports/                    # Markdown, JSON, PDF, Excel & CSV reports
├── src/
│   ├── data_loader.py
│   ├── data_validation.py
│   ├── data_cleaning.py
│   ├── data_integration.py
│   ├── demographic_analysis.py
│   ├── enrollment_analysis.py
│   ├── behavioral_analysis.py
│   ├── teacher_analysis.py
│   ├── transaction_analysis.py
│   ├── statistical_analysis.py
│   └── report_generator.py
├── README.md
├── requirements.txt
└── run.py
```

---

## Installation (Windows 11 / PowerShell)

```powershell
# Optional: create and activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install required dependencies
pip install -r requirements.txt
```

---

## Execution Instructions

### Launch the Interactive Dashboard
```powershell
streamlit run dashboard/app.py
```

### Run Pipeline & Verification Scripts (Optional CLI)
```powershell
python run.py                        # Verify dependencies, imports, paths & workbook access
python -m src.data_cleaning          # Phase 3: validate, clean & export sheet CSVs
python -m src.data_integration       # Phase 4: build master_dataset & summary CSVs
python -m src.statistical_analysis   # Phase 7: Chi-square, Cramér's V & correlations
python -m src.report_generator       # Phase 9: generate full PDF, Excel & CSV reports
```

---

## Analytical Methodology

1. **Non-destructive preprocessing:** Preserve all valid rows (`0` dropped), standardize whitespace/casing/types, and log domain caveats instead of inventing missing values.
2. **Entity-safe keying:** Always aggregate and join by `UserID`, `CourseID`, `TeacherID`, and `TransactionID` (never `CourseName`, since two titles repeat across distinct `CourseID`s).
3. **Cohort-aware segmentation:** Evaluate learner behavior and teacher metrics both overall and segmented between the **Standard cohort** (`2,546` users / `58` teachers) and the **Power cohort** (`454` users / `TC00040` & `TC00042`).
4. **Payment-channel scoping:** Compute payment-method shares strictly on Paid transactions (`Amount > 0`).
5. **Time-series normalization:** Pair monthly totals with average daily run-rates to account for missing 31st-of-month dates.
6. **Hypothesis testing:** Use Pearson's Chi-square with Cramér's V and Holm-Bonferroni / Bonferroni adjustments at $\alpha = 0.05$, treating associations as descriptive rather than causal.

---

## Dashboard Modules (10 Pages)

1. **Overview** — Key KPI cards, monthly enrollment & daily rate, category revenue, cohort & Free/Paid splits.
2. **Data Quality** — Sheet-level validation matrix, star-schema join status, and preserved domain caveats.
3. **Learner Demographics** — Age histogram/box, gender donut, age-group spend & frequency, cohort comparison.
4. **Course Analytics** — Category enrollments/revenue, catalog mix, level breakdown, Top 10 courses by `CourseID`.
5. **Demographics vs Preferences** — Age × Category heatmap, Gender × Category, Age × Level, Gender × Level (counts or row % toggle).
6. **Enrollment Behavior** — Avg/median courses per learner, single vs. multi-course vs. power segments, Gini concentration, monthly cohort trends.
7. **Teacher Analytics** — Experience vs. `TeacherRating` (distinct from `CourseRating`), top teachers, dominant vs. remaining 58 split, expertise summary.
8. **Transaction Analytics** — Total/paid/free values, paid-only payment-method share, price tiers, monthly revenue & daily run-rate.
9. **Statistical Insights** — Chi-square results table, Cramér's V chart, expandable hypotheses & interpretations, Pearson/Spearman correlations.
10. **Reports** — Dynamic **PDF**, **Excel** (6 sheets), and **CSV** download buttons respecting active filters, plus saved Markdown report preview.

**Global Sidebar Filters:** Age Group, Gender, Course Category, Course Type, Course Level, Teacher (`TeacherID`), Payment Method, and Date Range.

---

## Limitations

- **No completion or retention data:** The dataset tracks enrollment transactions only — it does not measure course completion, learner retention, drop-off, or learning outcomes.
- **Extreme structural skew:** Two teachers (`TC00040`, `TC00042`) exclusively serve all `454` power users (`60.86%` of transactions, `62.18%` of revenue), with zero overlap against the other `58` teachers / `2,546` users.
- **Missing calendar dates:** All seven 31st-of-month dates in 2025 are absent from the source workbook.
- **Metadata & synthetic-style cues:** Currency and `CourseDuration` units are unspecified; `openpyxl` creator metadata, duplicate course titles, `4` title-vs-level mismatches, `CR00028` priced at `0.78`, `PaymentMethod` on free enrollments, and independent name/gender combinations reflect programmatically generated data.
- **Statistical assumptions:** Repeat enrollments by the same learner (`1–16` rows) violate strict row-level independence in Chi-square tests; statistical associations do not establish causation.

---

## Future Enhancements

- Add course completion, assessment, and longitudinal retention tracking once event-level LMS logs become available.
- Support explicit currency and duration unit metadata in the source schema.
- Add role-based access control and automated scheduled report delivery for production deployment.
- Add unit tests (`pytest`) for CI/CD regression checks on preprocessing, integration, and statistical modules.
