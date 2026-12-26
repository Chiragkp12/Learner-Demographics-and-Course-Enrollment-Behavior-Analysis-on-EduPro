# EduPro Advanced Demographic & Enrollment Behavior Analysis (Phase 6)

**Machine-Readable Outputs:** `outputs/reports/advanced_analysis_results.json`  
**Modules Implemented:**
- Module 1 (Demographics): `src/demographic_analysis.py`
- Module 2 (Course Enrollments): `src/enrollment_analysis.py`
- Module 3 (Demographics vs. Course Preferences) & Module 4 (Behavioral): `src/behavioral_analysis.py`
- Module 5 (Teachers): `src/teacher_analysis.py`
- Module 6 (Transactions): `src/transaction_analysis.py`

> **Analytical Scope & Guardrails:**
> - The EduPro dataset records **enrollment transactions only**; it does **not** measure course completion, learner retention, drop-off, or learning outcomes.
> - `TeacherRating` (instructor-level attribute in `Teachers`) is distinct from `CourseRating` (course-level attribute in `Courses`).
> - All comparisons below are **descriptive associations** — they do not establish causal relationships.

---

## 1. Learner Activity & Behavioral Concentration (Module 4)

- **Average courses per learner:** `3.33` | **Median courses per learner:** `1.0`
- **Single-course learners (`1` tx):** `1,620` (`54.00%` of learners)
- **Multiple-course learners (`2+` tx):** `1,380` (`46.00%` of learners)
- **Enrollment Gini coefficient:** `0.5459` (substantial concentration)
- **Top `10%` of learners** account for `42.34%` of all enrollments; **Top `20%`** account for `66.52%`.

| Activity Segment | Learners | Learner Share | Enrollments | Enrollment Share | Total Spend | Spend Share |
|---|---:|---:|---:|---:|---:|---:|
| Single-course (`1` tx) | 1,620 | 54.00% | 1,620 | 16.20% | 146,374.94 | 16.06% |
| Moderate multi-course (`2–4` tx) | 926 | 30.87% | 2,294 | 22.94% | 198,295.31 | 21.76% |
| Highly active / Power (`9–16` tx) | 454 | 15.13% | 6,086 | 60.86% | 566,653.22 | 62.18% |

**Interpretation:** More than half of learners have exactly one recorded enrollment, while the `454`-learner Power cohort (`15.13%`) generates `60.86%` of enrollment volume and `62.18%` of total revenue. No learners appear with `5–8` enrollments.

---

## 2. Demographics vs. Course Preferences (Module 3)

### Gender vs. Course Level (Row %)
| UserGender | Beginner | Intermediate | Advanced |
|---|---:|---:|---:|
| Female | 35.66% | 29.72% | 34.62% |
| Male | 35.80% | 29.32% | 34.88% |

### Gender vs. Course Type (Row %)
| UserGender | Free | Paid |
|---|---:|---:|
| Female | 64.22% | 35.78% |
| Male | 63.84% | 36.16% |

### Age Group vs. Course Type (Row %)
| Age Group | Free | Paid |
|---|---:|---:|
| `15-17 (Minor / High School)` | 61.74% | 38.26% |
| `18-24 (Young Adult / College)` | 64.58% | 35.42% |
| `25-29 (Early Career)` | 63.86% | 36.14% |
| `30-34 (Mid Career)` | 64.60% | 35.40% |
| `35+ (Experienced)` | 65.38% | 34.62% |

*(Full count and percentage matrices for `Age Group × Category`, `Gender × Category`, and `Age Group × Level` are saved inside `outputs/reports/advanced_analysis_results.json` and visualized in `age_group_category_heatmap.png`, `age_group_vs_level_pct.png`, and `age_group_vs_type_pct.png`.)*

**Interpretation:** Course-level and Free/Paid enrollment shares are nearly flat across both gender and age bands — descriptive variation is only `0.4–3.6` percentage points.

---

## 3. Teacher Analysis (Module 5)

| Group | Teachers | Avg Exp (yrs) | Avg `TeacherRating` | Total Tx | Median Tx | Mean Tx | Total Revenue | Expertise Match Rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Top 2 Dominant (`TC00040`, `TC00042`) | 2 | 22.50 | 4.78 | 6,086 | 3,043.0 | 3,043.00 | 566,653.22 | 15.82% |
| Other 58 Teachers | 58 | 5.72 | 3.07 | 3,914 | 55.0 | 67.48 | 344,670.25 | 80.43% *(tx-weighted)* |

- **Overall expertise match rate** (`Teachers.Expertise == Courses.CourseCategory`): `41.11%` (vs. `80.43%` across the `58` non-dominant teachers).
- **TeacherRating** is clearly separated from **CourseRating**: `TeacherRating` averages `3.13` (`min 1.05`, `max 4.97`), while the two dominant teachers hold the #1 (`4.97`) and #2 (`4.58`) ratings and #2 (`21` yrs) and #1 (`24` yrs) experience levels.
- **Caveat:** Although high `TeacherRating` and `YearsOfExperience` coincide with extreme transaction volume for `TC00040` and `TC00042`, this dataset cannot determine whether instructor quality *caused* higher enrollment volume — both teachers are exclusively assigned to the `454`-learner Power cohort.

---

## 4. Transaction & Revenue Analysis (Module 6)

| Metric | Value |
|---|---:|
| Total Transactions | 10,000 |
| Paid Transactions (`Amount > 0`) | 3,597 (`35.97%`) |
| Free Transactions (`Amount == 0`) | 6,403 (`64.03%`) |
| Total Revenue (Unit Unspecified) | 911,323.47 |
| Average Transaction Value (All Tx) | 91.13 |
| Average Transaction Value (Paid Tx) | 253.36 |
| Median Transaction Value (Paid Tx) | 285.05 |
| Std Dev Transaction Value (Paid Tx) | 152.26 |

### Revenue Contribution by Price Tier
| CoursePriceCategory | Transactions | Tx Share | Total Revenue | Revenue Share | Avg Amount |
|---|---:|---:|---:|---:|---:|
| Free (`0.00`) | 6,403 | 64.03% | 0.00 | 0.00% | 0.00 |
| Low (`<150`) | 1,179 | 11.79% | 79,328.55 | 8.70% | 67.28 |
| Medium (`150–300`) | 944 | 9.44% | 239,514.88 | 26.28% | 253.72 |
| High (`>300`) | 1,474 | 14.74% | 592,480.04 | 65.01% | 401.95 |

*(Monthly revenue and daily run-rates are plotted in `outputs/charts/monthly_revenue_line_bar.png` and saved in `advanced_analysis_results.json`. Because all seven 31st-of-month dates are absent in 2025, monthly comparisons should pair total revenue with `AvgDailyRevenue`.)*

---

## 5. Additional Phase 6 Charts Saved (`outputs/charts/`)

- `age_group_vs_level_pct.png`
- `age_group_vs_type_pct.png`
- `monthly_enrollments_by_cohort.png`
- `teacher_workload_top12.png`
- `teacher_experience_vs_rating.png`
- `monthly_revenue_line_bar.png`
