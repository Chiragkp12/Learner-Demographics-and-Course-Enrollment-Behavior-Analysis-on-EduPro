# EduPro Data Integration Validation Report (Phase 4)

**Generated:** 2026-12-25 21:31:05  

## 1. Join Verification & Record Counts

- **Transactions (before joins):** `10,000` rows
- **Master Dataset (after all joins):** `10,000` rows × `36` columns
- **Row Count Preserved:** `True`
- **Total Unmatched References:** `0`
- **Duplicate `TransactionID`s:** `0`
- **Duplicate `(UserID, CourseID)` Pairs:** `0`
- **Null Cells in Master Dataset:** `0`
- **Revenue Before / After Join:** `911,323.47` / `911,323.47` (preserved: `True`)
- **Column Suffix Collisions (`_x`/`_y`):** `False`

| Join Step | Rows After | Matched | Unmatched |
|---|---:|---:|---:|
| `Users_on_UserID` | 10,000 | 10,000 | 0 |
| `Courses_on_CourseID` | 10,000 | 10,000 | 0 |
| `Teachers_on_TeacherID` | 10,000 | 10,000 | 0 |

## 2. Derived Feature Distributions

### `AgeGroup` (Transactions)
| AgeGroup | Transactions | Share |
|---|---:|---:|
| 15-17 (Minor / High School) | 1,469 | 14.69% |
| 18-24 (Young Adult / College) | 3,272 | 32.72% |
| 25-29 (Early Career) | 2,374 | 23.74% |
| 30-34 (Mid Career) | 2,446 | 24.46% |
| 35+ (Experienced) | 439 | 4.39% |

### `CoursePriceCategory` (Transactions)
| CoursePriceCategory | Transactions | Share | Revenue |
|---|---:|---:|---:|
| Free | 6,403 | 64.03% | 0.00 |
| Low (<150) | 1,179 | 11.79% | 79,328.55 |
| Medium (150-300) | 944 | 9.44% | 239,514.88 |
| High (>300) | 1,474 | 14.74% | 592,480.04 |

### `LearnerCohort` (Users & Transactions)
| Cohort | Unique Users | Transactions | Revenue |
|---|---:|---:|---:|
| Power User (9+ tx) | 454 | 6,086 | 566,653.22 |
| Standard User (1-4 tx) | 2,546 | 3,914 | 344,670.25 |

## 3. Exported Integrated Datasets

| Dataset | Rows | Columns | Path |
|---|---:|---:|---|
| `master_dataset` | 10,000 | 36 | `outputs/processed_data/master_dataset.csv` |
| `learner_summary` | 3,000 | 17 | `outputs/processed_data/learner_summary.csv` |
| `course_summary` | 60 | 17 | `outputs/processed_data/course_summary.csv` |
| `teacher_summary` | 60 | 17 | `outputs/processed_data/teacher_summary.csv` |
