# EduPro Data Quality Report

**Project:** Learner Demographics and Course Enrollment Behavior Analysis on EduPro  
**Phase:** Phase 1 — Data Quality Assessment (Read-Only)  
**Source Workbook:** `dataset/EduPro Online Platform.xlsx` (unmodified; SHA-256 `ed555e4613e6a210b73af0d4f64e34bd43cb59650041e2bd05f8a8ffbf5d8cc0`)

---

## 1. Executive Summary

Structurally and relationally, the EduPro workbook is **exceptionally clean**: there are **zero missing values**, **zero duplicate primary keys**, **zero full-row duplicates**, **zero orphan foreign keys**, **zero negative amounts**, **zero unparseable dates**, and **100% price-to-amount agreement** across all `10,000` transactions.

However, **domain-level and structural anomalies** exist that must be accounted for before performing analytics or building dashboards — most notably:
1. **Extreme two-teacher concentration & bimodal user cohort split** (`TC00040` + `TC00042` handle `60.86%` of all transactions, exclusively serving `454` high-activity users with zero overlap against the other `58` teachers / `2,546` users).
2. **All seven 31st-of-month dates missing** in 2025.
3. **Duplicate course names** across distinct `CourseID`s (`Deep Learning`, `Natural Language Processing`).
4. **Course title vs. `CourseLevel` and `CoursePrice` inconsistencies** (e.g., `CR00028` Paid course priced at `0.78`; `"Advanced Python"` labeled `Beginner`; `"React for Beginners"` labeled `Advanced`).
5. **Payment methods recorded on `6,403` free (`0.00`) transactions**.
6. **Unit ambiguity** (no currency or duration unit metadata).

---

## 2. Core Data Quality Check Matrix

| Check Category | Sheet / Field | Status | Actual Count / Finding |
|---|---|---|---|
| Missing / null values | All 4 sheets (all columns) | PASS | `0` nulls, `0` empty/whitespace strings, `0` sentinel strings |
| Duplicate primary keys | `Users`, `Teachers`, `Courses`, `Transactions` | PASS | `0` duplicates; contiguous ID sequences with `0` gaps |
| Duplicate full rows | All 4 sheets | PASS | `0` duplicate rows (with or without PK column) |
| Duplicate natural keys (`Users`) | `UserName`, `Email` | PASS | `0` duplicate usernames; `0` duplicate emails |
| Duplicate natural keys (`Teachers`) | `TeacherName` | PASS | `0` duplicate teacher names |
| Duplicate natural keys (`Courses`) | `CourseName` | **WARNING** | `4` rows share `2` exact course names (`Deep Learning`, `Natural Language Processing`) |
| Repeat `(UserID, CourseID)` enrollments | `Transactions` | PASS | `0` repeats across `10,000` unique `(UserID, CourseID)` pairs |
| Invalid ID format | All PK & FK columns | PASS | `100%` match `U\d{5}`, `TC\d{5}`, `CR\d{5}`, `TT\d{5}` |
| Invalid foreign keys | `Transactions` → `Users`/`Courses`/`Teachers` | PASS | `0` invalid references out of `30,000` total FK lookups |
| Invalid learner ages | `Users.Age` | PASS (with note) | Range `15–35` (`0` negative, `0` `<13`, `0` `>65`); `433` users (`14.43%`) are minors aged `15–17` |
| Invalid teacher ages / experience | `Teachers.Age`, `YearsOfExperience` | PASS | Age `27–50`; experience `1–24`; minimum implied start age (`Age - YearsOfExperience`) is `22` (`0` `<18` or `<21`) |
| Invalid dates | `Transactions.TransactionDate` | **WARNING** | `0` unparseable / `NaT`, all native Excel `datetime` (`D/M/YYYY`), `2025-01-01`–`2025-12-30`; **all 7 31st-of-month dates absent** |
| Negative transaction amounts | `Transactions.Amount` | PASS | `0` negative values; min `0.00`, max `490.90` |
| `CourseType` vs `CoursePrice` | `Courses` | PASS | `0` Free courses with nonzero price; `0` Paid courses with `0.00` or negative price |
| `Transactions.Amount` vs `Courses.CoursePrice` | `Transactions` ↔ `Courses` | PASS | `10,000 / 10,000` (`100.00%`) exact match |
| Categorical consistency | `Gender`, `Expertise`, `CourseCategory`, `CourseType`, `CourseLevel`, `PaymentMethod` | PASS | `0` casing collisions, `0` leading/trailing spaces, `0` multi-spaces, `0` non-ASCII chars |
| Email format validity | `Users.Email` | PASS | `0` invalid formats (all match `local@domain.tld`; 4 major domains only) |
| Rating bounds | `Teachers.TeacherRating`, `Courses.CourseRating` | PASS | Teacher `1.05–4.97`; Course `1.13–4.94` (both cleanly within `[1, 5]`) |
| Whitespace / encoding hygiene | All string columns | PASS | `0` leading/trailing spaces, `0` double spaces, `0` non-ASCII characters |

---

## 3. Detailed Findings & Anomalies

### 3.1 Duplicate Course Names (Low–Medium Severity)
Two course titles appear twice under separate `CourseID`s across different categories, pricing, levels, and durations:

| CourseID | CourseName | CourseCategory | CourseType | CourseLevel | CoursePrice | CourseDuration | CourseRating |
|---|---|---|---|---|---:|---:|---:|
| `CR00028` | Deep Learning | Machine Learning | Paid | Advanced | 0.78 | 44.96 | 3.89 |
| `CR00049` | Deep Learning | Artificial Intelligence | Paid | Intermediate | 415.51 | 28.33 | 3.11 |
| `CR00029` | Natural Language Processing | Machine Learning | Free | Beginner | 0.00 | 16.33 | 1.13 |
| `CR00047` | Natural Language Processing | Artificial Intelligence | Paid | Intermediate | 89.59 | 1.55 | 2.68 |

**Near-duplicate titles** also exist across categories:
- `CR00005` `Full Stack Development` (`Programming`, Free, Beginner) vs. `CR00055` `Full-Stack Web Development` (`Web Development`, Paid, `57.32`, Advanced)
- `CR00016` `Digital Marketing` (CourseName in category `Marketing`) overlaps conceptually with category `Digital Marketing`
- `CR00018` `Social Media Marketing` (`Marketing`) vs. `CR00058` `Social Media Strategy` (`Digital Marketing`)

**Impact:** Any aggregation, chart label, or join performed by `CourseName` instead of `CourseID` will erroneously merge distinct courses with different prices and categories. Always group and key by `CourseID`.

---

### 3.2 Course Title vs. `CourseLevel` Semantic Mismatches (Low–Medium Severity)
Automated keyword screening flagged **4 courses** whose title directly contradicts their assigned `CourseLevel`:

| CourseID | CourseName | CourseCategory | CourseLevel | Issue |
|---|---|---|---|---|
| `CR00004` | Advanced Python | Programming | Beginner | Advanced title labeled `Beginner` |
| `CR00006` | Graphic Design Basics | Design | Advanced | Introductory title labeled `Advanced` |
| `CR00052` | JavaScript Mastery | Web Development | Beginner | Mastery title labeled `Beginner` |
| `CR00053` | React for Beginners | Web Development | Advanced | Beginner title labeled `Advanced` |

Additional notable level assignments on review: `CR00026` (`Intro to Machine Learning`), `CR00023` (`Machine Learning Fundamentals`), `CR00033` (`Cybersecurity Fundamentals`), and `CR00011` (`Entrepreneurship 101`) are labeled `Intermediate`; `CR00051` (`HTML & CSS`) is labeled `Advanced`.

**Impact:** Learner progression and difficulty-tier insights (e.g., "Beginners prefer X") should treat `CourseLevel` cautiously and document these inconsistencies.

---

### 3.3 Extreme / Unusual Course Pricing & Duration Values (Medium Severity)
- **`CR00028` (`Deep Learning`, Paid, `Machine Learning`):** Priced at **`0.78`** for `44.96` duration units — orders of magnitude below the other 21 paid courses (next lowest is `CR00051` `HTML & CSS` at `37.89`). Across `171` transactions, `CR00028` generates only **`133.38`** total revenue.
- **Category-level revenue skew:** `Marketing` has `0` paid courses (`0.00` revenue across `806` enrollments). `Machine Learning` has only `1` paid course (`CR00028` at `0.78`), generating `133.38` across `819` enrollments.
- **High-price Paid courses (> IQR fence `334.04` over all 60 courses):** 7 courses priced `342.61`–`490.90` (`CR00001` Python Basics `472.28`, `CR00012` Business Strategy `487.92`, `CR00034` Data Encryption `394.26`, `CR00038` Risk Management `342.61`, `CR00039` Project Planning `346.71`, `CR00049` Deep Learning `415.51`, `CR00050` Computer Vision `490.90`). Note `CR00039` charges `346.71` for duration `3.42` and rating `1.23`.
- **Very short courses (< 5 duration units):** `CR00021` (`1.20`), `CR00058` (`1.46`), `CR00047` (`1.55`), `CR00008` (`2.87`), `CR00039` (`3.42`).

---

### 3.4 Missing Calendar Dates — Every 31st of the Month (Medium Severity)
Out of `365` days in 2025, `358` distinct dates appear in `Transactions.TransactionDate`. The **exact 7 missing dates** are:
- `2025-01-31`
- `2025-03-31`
- `2025-05-31`
- `2025-07-31`
- `2025-08-31`
- `2025-10-31`
- `2025-12-31`

All 31-day months terminate on day `30`; February contains all `28` days (`2025-02-01`–`2025-02-28`). This confirms a day-of-month generation/truncation cap of `1–30` rather than a genuine platform outage. Monthly totals for 31-day months are therefore slightly understated (~`1/31` = `3.2%`) relative to true calendar months when comparing daily averages vs. monthly sums.

---

### 3.5 Payment Method Populated on Free Transactions (Low–Medium Severity)
All **`6,403` free transactions** (`Amount == 0.00`) still carry a `PaymentMethod` value:
- `PayPal`: `2,197`
- `Credit Card`: `2,123`
- `Bank Transfer`: `2,083`

This mirrors the exact ~33.3% uniform split seen on paid transactions (`PayPal` `1,192`, `Credit Card` `1,210`, `Bank Transfer` `1,195`). **Impact:** Do not interpret `PaymentMethod` counts across all transactions as payment processor volume — filter strictly to `CourseType == "Paid"` (`n = 3,597`) for financial/payment-channel analysis.

---

### 3.6 Extreme Skew in Teacher Assignment & Bimodal User Activity (High Analytical Severity)
Although structurally valid foreign keys, the transaction distribution exhibits a sharp two-regime pattern:
- **`454` power users (`15.13%`)** have `9–16` transactions each (`6,086` tx, `60.86%` of total; `566,653.22`, `62.18%` of revenue).
- **`2,546` standard users (`84.87%`)** have `1–4` transactions each (`3,914` tx, `39.14%` of total; `344,670.25`, `37.82%` of revenue).
- **Zero users** have `5`, `6`, `7`, or `8` transactions.
- **Disjoint teacher split:** `TC00040` (`Kimberly Miller`) and `TC00042` (`Yolanda Levine`) handle **100%** of power-user transactions (`6,086 / 6,086`) and **0%** of standard-user transactions. The other `58` teachers handle **100%** of standard-user transactions (`3,914 / 3,914`) and **0%** of power-user transactions.
- **Expertise mismatch:** Across all transactions, only `4,111` (`41.11%`) have `Teachers.Expertise == Courses.CourseCategory` (versus `80.43%` among the 58 non-dominant teachers).

See [relationship_analysis.md](file:///c:/college/internship/Learner%20Demographics%20and%20Course%20Enrollment%20Behavior%20Analysis%20on%20EduPro/dataset_analysis/relationship_analysis.md) for the full breakdown.

---

### 3.7 Minor Observations: Synthetic-Style Data Characteristics
- **Name vs. `Gender` mismatch examples:** Because names/emails appear generated independently of `Gender`, apparent mismatches occur (e.g., `Users`: `U00001` `wilsonjordan` / `patricia27@hotmail.com` labeled `Male`; `Teachers`: `TC00001` `Leonard Montgomery` labeled `Female`, `TC00003` `Amber Torres` labeled `Male`, `TC00006` `Rebecca Webb` labeled `Male`, `TC00009` `Alexander Tucker` labeled `Female`). Do **not** infer gender from names or emails; use the `Gender` column strictly as recorded.
- **Minor learners (`15–17`):** `433` learners (`14.43%`) are under 18 years old and account for `1,469` transactions (`140,345.93` revenue) using `Credit Card`, `PayPal`, and `Bank Transfer` at the same rate as adults. Treat this as a demographic characteristic of the dataset rather than an error, though worth noting in any business interpretation (e.g., parental payment or eligibility context).
- **Same-day multi-enrollments:** `222` transaction rows involve a user enrolling in multiple distinct courses on the same `TransactionDate` (valid structurally, since `(UserID, CourseID)` pairs are always unique).
- **Unit metadata missing:** `CoursePrice`/`Amount` lack explicit currency metadata; `CourseDuration` lacks explicit unit metadata (values `1.20`–`49.73` are consistent with hours).

---

## 4. Recommended Remediation & Handling Rules (Without Altering Raw File)

1. **Preserve `dataset/EduPro Online Platform.xlsx` untouched** as the single source of truth; apply all cleaning/flags in downstream Phase 2 analysis code only.
2. **Always key joins and aggregations on `CourseID`, `TeacherID`, `UserID`, and `TransactionID`** (never `CourseName`).
3. **Add derived analytical flags** in Phase 2 (e.g., `is_power_user`, `is_top2_teacher`, `is_expertise_match`, `is_paid_tx`) rather than deleting outlier rows.
4. **Analyze payment channels only on `Paid` transactions (`Amount > 0`)**.
5. **Normalize monthly comparisons** (daily run-rate vs. monthly total) to account for the missing 31st-of-month dates.
6. **Segment teacher KPIs** both *with* and *without* `TC00040`/`TC00042` so averages are not distorted.
7. **Flag `CR00028` (`0.78`) and the 4 title-vs-level mismatches** as footnotes in course-level dashboards and pricing analyses.
