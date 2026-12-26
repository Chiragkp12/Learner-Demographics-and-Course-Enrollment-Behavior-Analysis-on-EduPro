# EduPro Relationship Analysis

**Project:** Learner Demographics and Course Enrollment Behavior Analysis on EduPro  
**Phase:** Phase 1 — Schema & Referential Integrity Analysis  
**Source Workbook:** `dataset/EduPro Online Platform.xlsx`

---

## 1. Entity–Relationship Schema

`Transactions` functions as the central **fact table** joining three **dimension tables** (`Users`, `Courses`, `Teachers`) in a classic **star schema**.

```mermaid
erDiagram
    USERS ||--o{ TRANSACTIONS : "enrolls in"
    COURSES ||--o{ TRANSACTIONS : "purchased via"
    TEACHERS ||--o{ TRANSACTIONS : "assigned to"

    USERS {
        string UserID PK "U00001..U03000"
        string UserName
        int Age
        string Gender
        string Email
    }

    TEACHERS {
        string TeacherID PK "TC00001..TC00060"
        string TeacherName
        int Age
        string Gender
        string Expertise
        int YearsOfExperience
        float TeacherRating
    }

    COURSES {
        string CourseID PK "CR00001..CR00060"
        string CourseName
        string CourseCategory
        string CourseType
        string CourseLevel
        float CoursePrice
        float CourseDuration
        float CourseRating
    }

    TRANSACTIONS {
        string TransactionID PK "TT00001..TT10000"
        string UserID FK
        string CourseID FK
        datetime TransactionDate
        float Amount
        string PaymentMethod
        string TeacherID FK
    }
```

*(Note: Every `User`, `Course`, and `Teacher` actually participates in at least one transaction, so realized participation is `1..N` across all three relationships.)*

---

## 2. Primary Key Verification

| Table | Primary Key | Regex Pattern | Rows | Unique Non-Null | Sequence Range | Gaps | Valid Format | Status |
|---|---|---|---:|---:|---|---:|---:|---|
| `Users` | `UserID` | `^U\d{5}$` | 3,000 | 3,000 | `1` .. `3,000` | 0 | 3,000 / 3,000 | VALID |
| `Teachers` | `TeacherID` | `^TC\d{5}$` | 60 | 60 | `1` .. `60` | 0 | 60 / 60 | VALID |
| `Courses` | `CourseID` | `^CR\d{5}$` | 60 | 60 | `1` .. `60` | 0 | 60 / 60 | VALID |
| `Transactions` | `TransactionID` | `^TT\d{5}$` | 10,000 | 10,000 | `1` .. `10,000` | 0 | 10,000 / 10,000 | VALID |

**Natural composite key check:** `(UserID, CourseID)` in `Transactions` is also **100% unique** (`10,000` distinct pairs across `10,000` rows; `0` repeat enrollments in the same course by the same user).

---

## 3. Foreign Key Integrity & Coverage

| Foreign Key | Referenced Table / Key | Valid Rows | Invalid / Orphan Rows | Nulls | Format Valid | Integrity Rate |
|---|---|---:|---:|---:|---:|---:|
| `Transactions.UserID` | `Users.UserID` | 10,000 | 0 | 0 | 10,000 / 10,000 | **100.00%** |
| `Transactions.CourseID` | `Courses.CourseID` | 10,000 | 0 | 0 | 10,000 / 10,000 | **100.00%** |
| `Transactions.TeacherID` | `Teachers.TeacherID` | 10,000 | 0 | 0 | 10,000 / 10,000 | **100.00%** |

**Master-Record Participation Coverage:**

| Dimension Table | Total Records | Referenced in `Transactions` | Unreferenced | Coverage |
|---|---:|---:|---:|---:|
| `Users` | 3,000 | 3,000 | 0 | **100.00%** |
| `Courses` | 60 | 60 | 0 | **100.00%** |
| `Teachers` | 60 | 60 | 0 | **100.00%** |

Every user has enrolled at least once, every course has been enrolled in at least `140` times, and every teacher appears in at least `23` transactions.

---

## 4. Cardinality & Distribution Across Relationships

| Relationship Metric | Min | Q1 | Median | Mean | Q3 | P95 | Max | Std | Skew |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Transactions per User | 1 | 1.00 | 1.00 | 3.33 | 3.00 | 14.00 | 16 | 4.35 | 1.88 |
| Unique Courses per User | 1 | 1.00 | 1.00 | 3.33 | 3.00 | 14.00 | 16 | 4.35 | 1.88 |
| Transactions per Course | 140 | 157.50 | 166.00 | 166.67 | 174.75 | 186.30 | 196 | 12.52 | 0.16 |
| Unique Users per Course | 140 | 157.50 | 166.00 | 166.67 | 174.75 | 186.30 | 196 | 12.52 | 0.16 |
| Transactions per Teacher | 23 | 46.00 | 56.50 | 166.67 | 93.50 | 161.15 | 3,061 | 539.79 | 5.30 |
| Unique Courses per Teacher | 7 | 9.00 | 15.00 | 14.78 | 16.00 | 19.05 | 55 | 8.31 | 3.85 |
| Unique Teachers per Course | 7 | 8.00 | 14.00 | 14.78 | 20.00 | 28.00 | 30 | 7.20 | 0.55 |

There are **`887` unique `(CourseID, TeacherID)` pairs** observed in `Transactions` (out of `60 × 60 = 3,600` theoretically possible pairs). Thus, **Teachers ↔ Courses is strictly many-to-many (M:N)** mediated through `Transactions` — there is no static `TeacherID` foreign key inside `Courses`.

---

## 5. Key Structural Findings in Relationships

### 5.1 Disjoint Two-Tier User & Teacher Partition (Critical Finding)

The `Transactions` table contains **two completely separate cohorts** with zero crossover:

| Cohort | Users | Share of Users | Transactions | Share of Tx | Revenue | Share of Rev | Mean Age | % Female | Assigned Teachers |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Standard Cohort** (`1–4` tx/user) | 2,546 | 84.87% | 3,914 | 39.14% | 344,670.25 | 37.82% | 24.98 | 50.67% | `58` teachers (`TC00001`–`TC00060` excl. `TC00040`, `TC00042`) |
| **Power Cohort** (`9–16` tx/user) | 454 | 15.13% | 6,086 | 60.86% | 566,653.22 | 62.18% | 24.95 | 50.66% | **Exclusively `TC00040` & `TC00042`** |
| **Gap (`5–8` tx/user)** | **0** | **0.00%** | **0** | **0.00%** | **0.00** | **0.00%** | — | — | None |

**Exact `Transactions per User` Distribution:**

| Tx per User | 1 | 2 | 3 | 4 | 5–8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Users** | 1,620 | 612 | 186 | 128 | **0** | 1 | 4 | 31 | 72 | 122 | 132 | 74 | 18 |

**Cross-Cohort Leakage Verification:**
- Power-user transactions served by the other `58` teachers: **`0`**
- Standard-user transactions served by `TC00040` or `TC00042`: **`0`**
- Power users served by `TC00040`: **`454 / 454` (100%)**
- Power users served by `TC00042`: **`454 / 454` (100%)**

**Demographics note:** The power cohort (`24.95` avg age, `50.66%` female) is demographically indistinguishable from the standard cohort (`24.98` avg age, `50.67%` female).

---

### 5.2 Top-2 Teacher Concentration (`TC00042` & `TC00040`)

| TeacherID | TeacherName | Age | Expertise | Years Exp | Rating | Tx Count | % of Tx | Unique Courses | Unique Categories | Revenue | % of Rev | Paid Tx | Free Tx |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `TC00042` | Yolanda Levine | 49 | Machine Learning | 21 | 4.97 | 3,061 | 30.61% | 55 | 11 | 281,719.73 | 30.91% | 1,157 | 1,904 |
| `TC00040` | Kimberly Miller | 49 | Cybersecurity | 24 | 4.58 | 3,025 | 30.25% | 55 | 11 | 284,933.49 | 31.27% | 1,079 | 1,946 |
| **Combined Top 2** | — | — | — | — | — | **6,086** | **60.86%** | — | — | **566,653.22** | **62.18%** | **2,236** | **3,850** |
| **Other 58 Teachers** | — | — | — | — | — | **3,914** | **39.14%** | 7–19 | 2–5 | **344,670.25** | **37.82%** | **1,361** | **2,553** |

Notably, `TC00042` and `TC00040` are the **#1 and #2 highest-rated** teachers (`4.97`, `4.58`) and the **#2 and #1 most experienced** (`21`, `24` years). For comparison, the other `58` teachers range from `23` (`TC00013` Brian Carrillo) to `164` transactions (`TC00031` Brenda Mercer), with median `55.0` and mean `67.48`.

Each of the two dominant teachers teaches `55` of the `60` courses (`11` of `12` categories) — **each is missing exactly the other's primary expertise**:
- `TC00042` (`Machine Learning`): teaches `0` `Cybersecurity` courses (`488` ML tx, `242–280` tx in each of the other 10 categories).
- `TC00040` (`Cybersecurity`): teaches `0` `Machine Learning` courses (`475` Cybersecurity tx, `230–296` tx in each of the other 10 categories).

---

### 5.3 Teacher Expertise vs. Course Category Alignment

| Scope | Matching Tx (`Expertise == CourseCategory`) | Mismatching Tx | Match Rate |
|---|---:|---:|---:|
| **All Transactions (`n = 10,000`)** | 4,111 | 5,889 | **41.11%** |
| **Other 58 Teachers (`n = 3,914`)** | 3,148 | 766 | **80.43%** |
| **`TC00040` + `TC00042` (`n = 6,086`)** | 963 | 5,123 | **15.82%** |

Distribution of distinct `CourseCategory` values taught per teacher:
- `2` categories: `19` teachers
- `4` categories: `22` teachers
- `5` categories: `17` teachers
- `11` categories: `2` teachers (`TC00040`, `TC00042`)

---

### 5.4 Course Price ↔ Transaction Amount Integrity

| Check | Result | Count | % |
|---|---|---:|---:|
| `Transactions.Amount == Courses.CoursePrice` | Exact Match | 10,000 / 10,000 | **100.00%** |
| Price mismatches / discounts / surcharges | None | 0 | 0.00% |
| Free course with nonzero `Amount` | None | 0 | 0.00% |
| Paid course with zero `Amount` | None | 0 | 0.00% |

There are no coupons, refunds, dynamic discounts, taxes, or partial payments recorded in `Transactions`.

---

## 6. Transaction Ordering & Granularity

- `Transactions` is strictly sorted ascending by `TransactionID` (`TT00001` .. `TT10000`).
- It is **not** sorted chronologically by `TransactionDate` or globally by `UserID`, although consecutive rows frequently share the same `UserID` (e.g., `TT00001–TT00003` for `U00003`, `TT00004–TT00008` for `U00004`).
- `Transaction` grain = **one unique `(UserID, CourseID)` enrollment event**, linked to exactly one `TeacherID`, `TransactionDate`, `Amount`, and `PaymentMethod`.
