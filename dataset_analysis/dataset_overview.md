# EduPro Dataset Overview

**Project:** Learner Demographics and Course Enrollment Behavior Analysis on EduPro  
**Phase:** Phase 1 — Environment & Dataset Inspection  
**Source Workbook:** `dataset/EduPro Online Platform.xlsx`  
**Integrity Check:** File size `525,199` bytes | SHA-256 `ed555e4613e6a210b73af0d4f64e34bd43cb59650041e2bd05f8a8ffbf5d8cc0` (read-only; unmodified)

---

## 1. Environment & Project Directory Summary

| Item | Finding |
|---|---|
| Project root contents | `dataset/EduPro Online Platform.xlsx` only (no existing scripts, notebooks, configs, README, or git repository) |
| Primary Python environment used | Python `3.13.7` (`C:\Users\Chirag K P\AppData\Local\Programs\Python\Python313\python.exe`) |
| Additional Python runtimes found | Python `3.13t` (free-threaded default for `py`), Python `3.11.9` |
| Installed data packages (Py 3.13) | `pandas 2.3.3`, `numpy 2.4.1`, `pyarrow 24.0.0`, `openpyxl 3.1.5` (installed during Phase 1 inspection; previously absent) |
| Existing virtual environment | None detected in the project directory |

---

## 2. Workbook-Level Metadata (OpenPyXL)

| Property | Value |
|---|---|
| Visible sheets | 4 (`Users`, `Teachers`, `Courses`, `Transactions`) |
| Hidden sheets | 0 |
| Defined names | 0 |
| Excel tables | 0 |
| Formula cells | 0 (all values are hardcoded constants) |
| Merged cells | 0 |
| Comments / notes | 0 |
| Data validations | 0 |
| AutoFilters | None |
| Blank rows inside data ranges | 0 |
| Workbook creator metadata | `openpyxl` |
| Workbook created timestamp | `2024-09-14 14:33:21` |

> **Note:** The `openpyxl` creator tag and attribute patterns observed in downstream sections (uniformly distributed IDs/domains/dates, exact missing 31st-of-month dates, and synthetic-style names/emails) indicate the workbook was programmatically generated. All statistics in this report are computed directly from the actual workbook rows without modification or synthetic augmentation.

---

## 3. Sheet Inventory Summary

| Sheet Name | Data Rows | Columns | OpenPyXL `max_row × max_col` | Missing Cells | Duplicate Rows (Full) | Duplicate PKs | Pandas Memory |
|---|---:|---:|---|---:|---:|---:|---:|
| `Users` | 3,000 | 5 | 3,001 × 5 | 0 | 0 | 0 | 737,203 B |
| `Teachers` | 60 | 7 | 61 × 7 | 0 | 0 | 0 | 15,688 B |
| `Courses` | 60 | 8 | 61 × 8 | 0 | 0 | 0 | 19,370 B |
| `Transactions` | 10,000 | 7 | 10,001 × 7 | 0 | 0 | 0 | 2,979,743 B |

All column headers have zero leading/trailing whitespace. No column contains hidden nulls, empty strings, or sentinel placeholders (`NA`, `N/A`, `null`, `None`, `-`, etc.).

---

## 4. Sheet-by-Sheet Schema & Distributions

### 4.1 `Users` (3,000 rows × 5 columns)

| Column | Pandas Dtype | OpenPyXL Type / Format | Non-Null | Missing | Unique | Sample Values |
|---|---|---|---:|---:|---:|---|
| `UserID` | `object` (`str`) | `s` / `General` | 3,000 | 0 | 3,000 | `U00001` .. `U00005` |
| `UserName` | `object` (`str`) | `s` / `General` | 3,000 | 0 | 3,000 | `wilsonjordan`, `angela22`, `morrisonamanda` |
| `Age` | `int64` | `n` / `General` | 3,000 | 0 | 21 | `15`, `29`, `33`, `23`, `21` |
| `Gender` | `object` (`str`) | `s` / `General` | 3,000 | 0 | 2 | `Male`, `Female` |
| `Email` | `object` (`str`) | `s` / `General` | 3,000 | 0 | 3,000 | `patricia27@hotmail.com`, `hallrandy@hotmail.com` |

**Numerical Distribution — `Age`:**
- Count: `3,000` | Mean: `24.97` | Std: `6.05` | Skew: `-0.02`
- Min: `15` | P05: `15` | Q1: `20` | Median: `25` | Q3: `30` | P95: `34` | Max: `35`
- Integer counts range narrowly from `122` (age 24) to `162` (age 19), closely resembling a discrete uniform distribution across 15–35.

**Age Group Breakdown:**

| Age Group | Users | Share | Total Transactions | Avg Tx / User | Total Revenue | Avg Revenue / User |
|---|---:|---:|---:|---:|---:|---:|
| 15–17 (Minor / High School) | 433 | 14.43% | 1,469 | 3.39 | 140,345.93 | 324.12 |
| 18–24 (Young Adult / College) | 981 | 32.70% | 3,272 | 3.34 | 294,323.39 | 300.02 |
| 25–29 (Early Career) | 728 | 24.27% | 2,374 | 3.26 | 215,310.27 | 295.76 |
| 30–34 (Mid Career) | 718 | 23.93% | 2,446 | 3.41 | 222,620.26 | 310.06 |
| 35 | 140 | 4.67% | 439 | 3.14 | 38,723.62 | 276.60 |

**Categorical Distributions:**
- `Gender`: `Female` `1,520` (`50.67%`), `Male` `1,480` (`49.33%`).
- `Email` domains (4 unique domains only): `gmail.com` (`784`, `26.13%`), `yahoo.com` (`744`, `24.80%`), `hotmail.com` (`738`, `24.60%`), `outlook.com` (`734`, `24.47%`).

---

### 4.2 `Teachers` (60 rows × 7 columns)

| Column | Pandas Dtype | OpenPyXL Type / Format | Non-Null | Missing | Unique | Sample Values |
|---|---|---|---:|---:|---:|---|
| `TeacherID` | `object` (`str`) | `s` / `General` | 60 | 0 | 60 | `TC00001` .. `TC00005` |
| `TeacherName` | `object` (`str`) | `s` / `General` | 60 | 0 | 60 | `Leonard Montgomery`, `Jill Day`, `Amber Torres` |
| `Age` | `int64` | `n` / `General` | 60 | 0 | 21 | `44`, `32`, `34` |
| `Gender` | `object` (`str`) | `s` / `General` | 60 | 0 | 2 | `Female`, `Male` |
| `Expertise` | `object` (`str`) | `s` / `General` | 60 | 0 | 12 | `Cybersecurity`, `Digital Marketing`, `Design` |
| `YearsOfExperience` | `int64` | `n` / `General` | 60 | 0 | 16 | `6`, `9`, `4`, `2` |
| `TeacherRating` | `float64` | `n` / `General` | 60 | 0 | 56 | `3.24`, `4.14`, `1.56` |

**Numerical Distributions:**

| Column | Mean | Std | Min | P05 | Q1 | Median | Q3 | P95 | Max | Skew | IQR Outliers |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Age` | 38.45 | 7.70 | 27 | 27 | 32.00 | 36.50 | 46.25 | 49.00 | 50 | 0.07 | 0 |
| `YearsOfExperience` | 6.28 | 4.72 | 1 | 1 | 3.00 | 6.00 | 8.00 | 14.05 | 24 | 1.56 | 2 high (> 15.5) |
| `TeacherRating` | 3.13 | 0.95 | 1.05 | 1.37 | 2.49 | 3.28 | 3.83 | 4.39 | 4.97 | -0.50 | 0 |

The two high IQR outliers in `YearsOfExperience` are `TC00042` (`Yolanda Levine`, 21 years, rating `4.97`) and `TC00040` (`Kimberly Miller`, 24 years, rating `4.58`).

**Categorical Distributions:**
- `Gender`: `Male` `33` (`55.00%`), `Female` `27` (`45.00%`).
- `Expertise` (12 unique values — exact label match to `Courses.CourseCategory`, unevenly distributed):

| Expertise | Teachers | Share |
|---|---:|---:|
| Digital Marketing | 11 | 18.33% |
| Cybersecurity | 9 | 15.00% |
| Artificial Intelligence | 6 | 10.00% |
| Finance | 6 | 10.00% |
| Data Science | 5 | 8.33% |
| Machine Learning | 5 | 8.33% |
| Project Management | 5 | 8.33% |
| Web Development | 5 | 8.33% |
| Design | 4 | 6.67% |
| Business | 2 | 3.33% |
| Marketing | 1 | 1.67% |
| Programming | 1 | 1.67% |

---

### 4.3 `Courses` (60 rows × 8 columns)

| Column | Pandas Dtype | OpenPyXL Type / Format | Non-Null | Missing | Unique | Sample Values |
|---|---|---|---:|---:|---:|---|
| `CourseID` | `object` (`str`) | `s` / `General` | 60 | 0 | 60 | `CR00001` .. `CR00005` |
| `CourseName` | `object` (`str`) | `s` / `General` | 60 | 0 | 58 | `Python Basics`, `Java Programming` |
| `CourseCategory` | `object` (`str`) | `s` / `General` | 60 | 0 | 12 | `Programming`, `Design`, `Business` |
| `CourseType` | `object` (`str`) | `s` / `General` | 60 | 0 | 2 | `Paid`, `Free` |
| `CourseLevel` | `object` (`str`) | `s` / `General` | 60 | 0 | 3 | `Beginner`, `Intermediate`, `Advanced` |
| `CoursePrice` | `float64` | `n` / `General` | 60 | 0 | 23 | `472.28`, `0.0`, `276.37` |
| `CourseDuration` | `float64` | `n` / `General` | 60 | 0 | 60 | `11.0`, `37.7`, `19.53` |
| `CourseRating` | `float64` | `n` / `General` | 60 | 0 | 56 | `4.74`, `2.43`, `3.85` |

> **Unit Ambiguity:** No currency symbol or duration unit (e.g., hours vs. weeks) is specified in column headers or Excel number formats (`General`). Downstream reporting should note assumed units explicitly until confirmed.

**Numerical Distributions:**

| Column | Mean | Std | Min | P05 | Q1 | Median | Q3 | P95 | Max | Skew | Zeros |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `CoursePrice` (all 60) | 92.99 | 153.60 | 0.00 | 0.00 | 0.00 | 0.00 | 133.62 | 418.35 | 490.90 | 1.42 | 38 |
| `CoursePrice` (Paid only, n=22) | 253.60 | 153.67 | 0.78 | — | 118.02 | 280.71 | 345.69 | — | 490.90 | — | 0 |
| `CourseDuration` | 27.63 | 16.09 | 1.20 | 2.80 | 14.50 | 28.51 | 43.01 | 48.58 | 49.73 | -0.10 | 0 |
| `CourseRating` | 3.10 | 1.17 | 1.13 | 1.28 | 2.11 | 3.07 | 4.10 | 4.74 | 4.94 | -0.05 | 0 |

Sum of listed `CoursePrice` across all 60 courses: `5,579.18`. Sum of `CourseDuration`: `1,657.95`.

**Categorical Distributions:**
- `CourseCategory`: 12 categories with exactly **5 courses each** (`8.33%` each).
- `CourseType`: `Free` `38` (`63.33%`), `Paid` `22` (`36.67%`).
- `CourseLevel`: `Beginner` `21` (`35.00%`), `Advanced` `21` (`35.00%`), `Intermediate` `18` (`30.00%`).

**Category Mix (Courses, Enrollments, and Revenue):**

| CourseCategory | Free Courses | Paid Courses | Enrollments | Paid Tx | Free Tx | Total Revenue | Avg Tx Price |
|---|---:|---:|---:|---:|---:|---:|---:|
| Artificial Intelligence | 1 | 4 | 829 | 643 | 186 | 202,750.67 | 244.57 |
| Business | 2 | 3 | 833 | 492 | 341 | 181,527.58 | 217.92 |
| Project Management | 2 | 3 | 829 | 499 | 330 | 169,103.21 | 203.98 |
| Programming | 4 | 1 | 806 | 164 | 642 | 77,453.92 | 96.10 |
| Data Science | 3 | 2 | 916 | 358 | 558 | 77,052.32 | 84.12 |
| Cybersecurity | 4 | 1 | 819 | 150 | 669 | 59,139.00 | 72.21 |
| Digital Marketing | 3 | 2 | 808 | 288 | 520 | 56,261.32 | 69.63 |
| Design | 4 | 1 | 827 | 156 | 671 | 43,113.72 | 52.13 |
| Finance | 3 | 2 | 864 | 327 | 537 | 28,106.20 | 32.53 |
| Web Development | 3 | 2 | 844 | 349 | 495 | 16,682.15 | 19.77 |
| Machine Learning | 4 | 1 | 819 | 171 | 648 | 133.38 | 0.16 |
| Marketing | 5 | 0 | 806 | 0 | 806 | 0.00 | 0.00 |

---

### 4.4 `Transactions` (10,000 rows × 7 columns)

| Column | Pandas Dtype | OpenPyXL Type / Format | Non-Null | Missing | Unique | Sample Values |
|---|---|---|---:|---:|---:|---|
| `TransactionID` | `object` (`str`) | `s` / `General` | 10,000 | 0 | 10,000 | `TT00001` .. `TT00005` |
| `UserID` | `object` (`str`) | `s` / `General` | 10,000 | 0 | 3,000 | `U00003`, `U00004`, `U00013` |
| `CourseID` | `object` (`str`) | `s` / `General` | 10,000 | 0 | 60 | `CR00016`, `CR00037`, `CR00019` |
| `TransactionDate` | `datetime64[ns]` | `d` / `D/M/YYYY` | 10,000 | 0 | 358 | `2025-10-25`, `2025-01-13` |
| `Amount` | `float64` | `n` / `General` | 10,000 | 0 | 23 | `0.0`, `299.57` |
| `PaymentMethod` | `object` (`str`) | `s` / `General` | 10,000 | 0 | 3 | `PayPal`, `Bank Transfer`, `Credit Card` |
| `TeacherID` | `object` (`str`) | `s` / `General` | 10,000 | 0 | 60 | `TC00040`, `TC00042` |

**Numerical Distribution — `Amount`:**
- All transactions (`n = 10,000`): Total `911,323.47` | Mean `91.13` | Std `152.06` | Min `0.00` | Median `0.00` | Q3 `119.04` | P95 `472.28` | Max `490.90` | Skew `1.43` | Zeros `6,403` (`64.03%`) | Negatives `0`
- Paid transactions only (`n = 3,597`, `35.97%`): Mean `253.36` | Std `152.26` | Min `0.78` | Q1 `117.68` | Median `285.05` | Q3 `346.71` | Max `490.90`
- IQR fence on all transactions marks `1,666` rows above `297.60` as high outliers solely because `64.03%` of values are `0.00`; these correspond to valid paid course list prices (`326.02`–`490.90`).

**Temporal Distribution — `TransactionDate`:**
- Full range: `2025-01-01` to `2025-12-30` (100% in calendar year `2025`; `358` unique dates).
- Missing dates: All seven 31st-of-month dates are absent (`2025-01-31`, `2025-03-31`, `2025-05-31`, `2025-07-31`, `2025-08-31`, `2025-10-31`, `2025-12-31`).
- Monthly counts are stable across `2025-01` (`833`) to `2025-12` (`818`), ranging from `762` (October) to `899` (June), with `February` at `766` (28 days).
- Weekday counts range narrowly from `1,378` (Monday) to `1,488` (Thursday).

**Categorical Distribution — `PaymentMethod`:**

| PaymentMethod | Total Tx | Share | Free Tx | Paid Tx | Revenue |
|---|---:|---:|---:|---:|---:|
| PayPal | 3,389 | 33.89% | 2,197 | 1,192 | 305,580.74 |
| Credit Card | 3,333 | 33.33% | 2,123 | 1,210 | 300,690.52 |
| Bank Transfer | 3,278 | 32.78% | 2,083 | 1,195 | 305,052.21 |

**Enrollment Level Breakdown:**

| CourseLevel | Courses | Transactions | Total Revenue | Avg Amount (All Tx) |
|---|---:|---:|---:|---:|
| Beginner | 21 | 3,573 | 369,021.38 | 103.28 |
| Advanced | 21 | 3,475 | 278,036.18 | 80.01 |
| Intermediate | 18 | 2,952 | 264,265.91 | 89.52 |

*(Note: `Users` gender summary — Female: `5,078` tx, `462,480.86` revenue, `304.26` avg/user; Male: `4,922` tx, `448,842.61` revenue, `303.27` avg/user.)*
