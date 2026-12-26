# EduPro Exploratory Data Analysis (EDA) Findings — Phase 5

**Datasets Used:** `outputs/processed_data/master_dataset.csv` (`10,000 × 36`), `learner_summary.csv` (`3,000 × 17`), `course_summary.csv` (`60 × 17`), `teacher_summary.csv` (`60 × 17`)  
**Visualizations Directory:** `outputs/charts/` (`16` static PNG charts + `2` interactive Plotly HTML views)

> **Data Context:** All statistics below are computed directly from the cleaned and integrated EduPro datasets. No currency symbol or duration unit is specified in the source workbook; monetary and duration values are reported as unitless numbers. Monthly trends exclude all seven 31st-of-month dates absent from the source data.

---

## 1. Descriptive Statistics Summary

| Metric | Count | Mean | Median | Mode | Std Dev | Min | Q1 | Q3 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Learner `Age` | 3,000 | 24.97 | 25.00 | 19.00 | 6.05 | 15.00 | 20.00 | 30.00 | 35.00 |
| Enrollments per Learner | 3,000 | 3.33 | 1.00 | 1.00 | 4.35 | 1.00 | 1.00 | 3.00 | 16.00 |
| Total Spend per Learner | 3,000 | 303.77 | 53.86 | 0.00 | 482.51 | 0.00 | 0.00 | 415.51 | 3,054.37 |
| `CoursePrice` (all 60) | 60 | 92.99 | 0.00 | 0.00 | 153.60 | 0.00 | 0.00 | 133.62 | 490.90 |
| `CoursePrice` (Paid, n=22) | 22 | 253.60 | 280.71 | *22 tied* | 153.67 | 0.78 | 118.02 | 345.69 | 490.90 |
| `CourseDuration` (all 60) | 60 | 27.63 | 28.51 | *60 tied* | 16.09 | 1.20 | 14.50 | 43.01 | 49.73 |
| `CourseRating` (all 60) | 60 | 3.10 | 3.07 | 3.15 / 3.64 / 3.89 | 1.17 | 1.13 | 2.11 | 4.10 | 4.94 |
| Transaction `Amount` (all) | 10,000 | 91.13 | 0.00 | 0.00 | 152.06 | 0.00 | 0.00 | 119.04 | 490.90 |
| Transaction `Amount` (Paid) | 3,597 | 253.36 | 285.05 | 299.57 | 152.26 | 0.78 | 117.68 | 346.71 | 490.90 |
| Daily Enrollments (358 days) | 358 | 27.93 | 28.00 | 30.00 | 5.46 | 16.00 | 24.00 | 31.00 | 57.00 |

---

## 2. Learner Demographics Analysis

- **What was analyzed:** Learner `Age` distribution, `Gender` distribution, `AgeGroup` bands, enrollment volume/spend by demographic group, and demographic comparison between Standard and Power cohorts (`learner_age_histogram.png`, `gender_distribution_donut.png`, `age_group_bar.png`, `age_group_category_heatmap.png`, `learner_enrollment_distribution.png`).
- **What was discovered:**
  - **Age:** Uniformly spread across `15–35` years (`mean = 24.97`, `median = 25.0`, `mode = 19`, `std = 6.05`).
  - **Gender:** Balanced at `1,520` Female (`50.67%`, `5,078` tx, `462,480.86` revenue, `304.26` avg spend) vs. `1,480` Male (`49.33%`, `4,922` tx, `448,842.61` revenue, `303.27` avg spend).
  - **Age Groups:**
    | Age Group | Learners | Share | Total Tx | Avg Tx | Total Spend | Avg Spend | Power Users | Power % |
    |---|---:|---:|---:|---:|---:|---:|---:|---:|
    | `15-17 (Minor / High School)` | 433 | 14.43% | 1,469 | 3.39 | 140,345.93 | 324.12 | 69 | 15.94% |
    | `18-24 (Young Adult / College)` | 981 | 32.70% | 3,272 | 3.34 | 294,323.39 | 300.02 | 146 | 14.88% |
    | `25-29 (Early Career)` | 728 | 24.27% | 2,374 | 3.26 | 215,310.27 | 295.76 | 106 | 14.56% |
    | `30-34 (Mid Career)` | 718 | 23.93% | 2,446 | 3.41 | 222,620.26 | 310.06 | 113 | 15.74% |
    | `35+ (Experienced)` | 140 | 4.67% | 439 | 3.14 | 38,723.62 | 276.60 | 20 | 14.29% |
  - **Cohort demographics:** Power users (`n = 454`, mean age `24.95`, `50.66%` female) are nearly identical demographically to Standard users (`n = 2,546`, mean age `24.98`, `50.67%` female), yet spend **`1,248.13`** on average vs. **`135.38`** (`9.2×` higher).
- **Why it matters:** Marketing or retention models that rely solely on `Age` or `Gender` will have weak predictive power for high-value learner behavior.
- **Reasonable conclusions:** Engagement intensity (`Power` vs. `Standard` cohort) — not age or gender — is the primary differentiator of learner spend in this dataset. Also, `14.43%` of learners are minors (`15–17`), which merits clear eligibility/payment-governance context in any real-world deployment.

---

## 3. Course Catalog & Pricing Analysis

- **What was analyzed:** `CourseCategory`, `CourseType`, `CourseLevel`, `CoursePrice`, `CourseDuration`, and `CourseRating` across all `60` courses (`course_duration_rating_hist.png`, `course_type_donut.png`, `course_price_category_boxplot.png`, `category_level_heatmap.png`, `transaction_amount_distribution.png`).
- **What was discovered:**
  - **Categories:** Balanced catalog — `12` categories with exactly `5` courses each.
  - **Course Type:** `38` Free (`63.33%`, generating `6,403` enrollments / `64.03%`) vs. `22` Paid (`36.67%`, generating `3,597` enrollments / `35.97%` and **`911,323.47`** total revenue).
  - **Course Level:** `21` Beginner (`3,573` tx, `369,021.38` revenue, avg rating `3.19`), `21` Advanced (`3,475` tx, `278,036.18` revenue, avg rating `2.81`), `18` Intermediate (`2,952` tx, `264,265.91` revenue, avg rating `3.32`). *(Subject to the 4 title-vs-level mismatches noted in Phase 1.)*
  - **Price outliers:** Paid course prices span `0.78` (`CR00028` Deep Learning) to `490.90` (`CR00050` Computer Vision), median `280.71`. `Marketing` has `0` paid courses (`0.00` revenue).
  - **Duration & Rating:** Durations span `1.20` to `49.73` (mean `27.63`, near-uniform). Ratings span `1.13` to `4.94` (mean `3.10`, median `3.07`).
- **Why it matters:** Revenue potential is heavily concentrated in categories with more Paid courses (e.g., `Artificial Intelligence`: `4` paid courses; `Business` & `Project Management`: `3` each), rather than enrollment volume alone.
- **Reasonable conclusions:** Free courses dominate adoption volume (`64.03%` of enrollments), while a relatively small set of higher-priced Paid courses (`>300`) accounts for `592,480.04` (`65.01%`) of total revenue. Pricing anomalies like `CR00028` (`0.78`) and zero-paid categories like `Marketing` explain most of the category revenue gap.

---

## 4. Enrollment Behavior & Temporal Trends

- **What was analyzed:** Total enrollment volume (`10,000`), learner enrollment count distribution, monthly/daily/weekday trends, top/bottom courses (keyed by `CourseID`), category performance, and payment channels on Paid transactions (`popular_courses_bar.png`, `category_enrollment_revenue_bar.png`, `monthly_enrollment_line.png`, `daily_enrollment_line.png`, `enrollment_count_cohort_boxplot.png`, `payment_method_paid_donut.png`, `interactive_monthly_enrollment.html`, `interactive_category_overview.html`).
- **What was discovered:**
  - **Total enrollments:** `10,000` unique `(UserID, CourseID)` pairs across `3,000` learners, `60` courses, and `60` teachers.
  - **Bimodal distribution:** `2,546` learners have `1–4` enrollments; `454` learners have `9–16`; `0` learners have `5–8`. Mode is `1` enrollment per learner (`1,620` learners, `54.0%`).
  - **Monthly enrollments (2025):** Range from `762` (`2025-10`, `25.40`/day) to `899` (`2025-06`, `29.97`/day). February (`28` observed days) has `766` (`27.36`/day) — very close to the annual daily mean (`27.93`/day). All 31-day months have `30` observed days due to missing 31st dates.
  - **Daily & weekday pattern:** Daily enrollments range `16–57` (mean `27.93`, median `28.0`, mode `30.0`, std `5.46`). Weekdays are balanced (`1,378` Monday to `1,488` Thursday).
  - **Top 5 popular courses:**
    1. `CR00021` — *Data Analysis with Python* (`Data Science`, Free): **`196`** enrollments
    2. `CR00058` — *Social Media Strategy* (`Digital Marketing`, Free): **`194`** enrollments
    3. `CR00025` — *Statistical Analysis* (`Data Science`, Paid, `299.57`): **`192`** enrollments (`57,517.44` revenue)
    4. `CR00048` — *AI Ethics* (`Artificial Intelligence`, Free): **`186`** enrollments
    5. `CR00023` — *Machine Learning Fundamentals* (`Data Science`, Free): **`185`** enrollments
  - **Least enrolled courses:** `CR00046` (*AI for Beginners*, Paid, `140`) and `CR00057` (*SEO for E-commerce*, Paid, `140`).
  - **Top categories by revenue:** `Artificial Intelligence` (`202,750.67`), `Business` (`181,527.58`), `Project Management` (`169,103.21`). Top category by enrollment: `Data Science` (`916`).
  - **Payment channels (Paid tx only, `n = 3,597`):** `Credit Card` `1,210` (`33.64%`, `300,690.52`), `Bank Transfer` `1,195` (`33.22%`, `305,052.21`), `PayPal` `1,192` (`33.14%`, `305,580.74`).
- **Why it matters:** Normalizing monthly enrollments by observed days prevents misinterpreting October/February dips as severe seasonality; keying by `CourseID` prevents merging duplicate titles (`Deep Learning`, `Natural Language Processing`).
- **Reasonable conclusions:** Course demand is remarkably flat across the catalog (`140–196` enrollments/course), across months (`25.40–29.97` tx/day), and across payment methods (~33.3% each). Revenue leadership is driven primarily by paid-course density and price point rather than organic enrollment surges.

---

## 5. Saved Visualizations (`outputs/charts/`)

| File | Type | Focus |
|---|---|---|
| `learner_age_histogram.png` | Histogram + KDE | Learner age distribution (`15–35`) |
| `gender_distribution_donut.png` | Donut chart | Learner gender split |
| `age_group_bar.png` | Bar chart | Learners & total spend by age group |
| `age_group_category_heatmap.png` | Heatmap | Age group × course category enrollments |
| `learner_enrollment_distribution.png` | Distribution plot | Bimodal enrollments per learner (`1–4` vs `9–16`) |
| `course_duration_rating_hist.png` | Histograms + KDE | Course duration & rating distributions |
| `course_type_donut.png` | Donut charts | Free vs Paid share (catalog & enrollments) |
| `payment_method_paid_donut.png` | Donut chart | Payment channels (Paid transactions only) |
| `popular_courses_bar.png` | Bar chart | Top 15 courses keyed by `CourseID` |
| `category_enrollment_revenue_bar.png` | Horizontal bar charts | Category enrollments vs. total revenue |
| `monthly_enrollment_line.png` | Dual-axis line chart | Monthly totals & avg daily run-rate |
| `daily_enrollment_line.png` | Line chart | Daily enrollments + 7-day rolling average |
| `category_level_heatmap.png` | Heatmap | Course category × level enrollments |
| `course_price_category_boxplot.png` | Box plot | Paid course prices by category |
| `enrollment_count_cohort_boxplot.png` | Box plot | Standard vs. Power cohort enrollment counts |
| `transaction_amount_distribution.png` | Distribution plot | Paid transaction amount distribution |
| `interactive_monthly_enrollment.html` | Interactive Plotly | Monthly enrollments & daily rate |
| `interactive_category_overview.html` | Interactive Plotly | Category enrollments vs. revenue bubble chart |
