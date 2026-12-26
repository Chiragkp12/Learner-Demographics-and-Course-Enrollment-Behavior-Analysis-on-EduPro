# EduPro Preprocessing Data Quality Report (Phase 3)

**Generated:** 2026-12-25 21:49:09  
**Source Workbook:** `EduPro Online Platform.xlsx` (read-only; unmodified)  

## 1. Original vs. Cleaned Record Counts & Integrity

| Sheet | Original Rows | Cleaned Rows | Rows Removed | Nulls (Orig → Clean) | Dup Rows (Orig → Clean) | Dup PKs (Orig → Clean) |
|---|---:|---:|---:|---:|---:|---:|
| `Users` | 3,000 | 3,000 | 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| `Teachers` | 60 | 60 | 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| `Courses` | 60 | 60 | 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| `Transactions` | 10,000 | 10,000 | 0 | 0 → 0 | 0 → 0 | 0 → 0 |

## 2. Validation Checks Summary (Post-Cleaning)

- **Invalid Foreign Keys:** `0`
- **Repeat `(UserID, CourseID)` Pairs:** `0`
- **Transaction `Amount` vs. `Courses.CoursePrice` Mismatches:** `0`
- **Invalid / `NaT` Transaction Dates:** `0` (Range: `2025-01-01` to `2025-12-30`, `358` unique dates)
- **`Users`:** dtypes valid = `True` | invalid numerical values = `0`
- **`Teachers`:** dtypes valid = `True` | invalid numerical values = `0`
- **`Courses`:** dtypes valid = `True` | invalid numerical values = `0`
- **`Transactions`:** dtypes valid = `True` | invalid numerical values = `0`

## 3. Cleaning Operations Applied

### `Users`
- Verified column headers (no whitespace changes needed)
- Standardized string whitespace across text/ID columns (0 cells modified)
- Normalized Email column to lowercase (0 cells modified)
- Standardized categorical labels (0 cells modified)
- Validated and enforced numeric column data types (no synthetic imputation)
- Missing value check: 0 nulls found (no imputation or row drops required)
- Exact duplicate row removal: 0 duplicate rows removed
- Primary key uniqueness check on 'UserID': 0 duplicates remaining

### `Teachers`
- Verified column headers (no whitespace changes needed)
- Standardized string whitespace across text/ID columns (0 cells modified)
- Standardized categorical labels (0 cells modified)
- Validated and enforced numeric column data types (no synthetic imputation)
- Missing value check: 0 nulls found (no imputation or row drops required)
- Exact duplicate row removal: 0 duplicate rows removed
- Primary key uniqueness check on 'TeacherID': 0 duplicates remaining

### `Courses`
- Verified column headers (no whitespace changes needed)
- Standardized string whitespace across text/ID columns (0 cells modified)
- Standardized categorical labels (0 cells modified)
- Validated and enforced numeric column data types (no synthetic imputation)
- Missing value check: 0 nulls found (no imputation or row drops required)
- Exact duplicate row removal: 0 duplicate rows removed
- Primary key uniqueness check on 'CourseID': 0 duplicates remaining

### `Transactions`
- Verified column headers (no whitespace changes needed)
- Standardized string whitespace across text/ID columns (0 cells modified)
- Standardized categorical labels (0 cells modified)
- Validated and enforced numeric column data types (no synthetic imputation)
- Converted TransactionDate to datetime64[ns] (0 unparseable/NaT values)
- Missing value check: 0 nulls found (no imputation or row drops required)
- Exact duplicate row removal: 0 duplicate rows removed
- Primary key uniqueness check on 'TransactionID': 0 duplicates remaining

## 4. Remaining Domain-Level Issues (Preserved Intentionally)

These items are valid source records and were **not deleted or altered**; downstream analytics should account for them explicitly:

1. **Missing 31st-of-month dates (7 days in 2025):** `2025-01-31`, `2025-03-31`, `2025-05-31`, `2025-07-31`, `2025-08-31`, `2025-10-31`, `2025-12-31`.
2. **Duplicate `CourseName` values (4 rows):** `Deep Learning`, `Natural Language Processing`. Always join/aggregate by `CourseID`.
3. **Title vs. `CourseLevel` mismatches (4 courses):** `CR00004` (Advanced Python → `Beginner`), `CR00006` (Graphic Design Basics → `Advanced`), `CR00052` (JavaScript Mastery → `Beginner`), `CR00053` (React for Beginners → `Advanced`).
4. **Unusually low-priced Paid course(s):** `CR00028` (Deep Learning, `0.78`).
5. **`PaymentMethod` recorded on Free (`0.00`) transactions:** `6,403` rows. Filter to `Amount > 0` for payment-channel analysis.
6. **Minor learners (`Age < 18`):** `433` users.
7. **Extreme teacher concentration & power-user cohort:** `454` users (9–16 tx) account for `6,086` transactions (`60.86%`), served exclusively by `TC00040` and `TC00042`.
8. **Missing unit metadata:** Currency and `CourseDuration` units are not specified in the source workbook.

## 5. Exported Cleaned Files

| Sheet | Output File |
|---|---|
| `Users` | `outputs/processed_data/users_cleaned.csv` |
| `Teachers` | `outputs/processed_data/teachers_cleaned.csv` |
| `Courses` | `outputs/processed_data/courses_cleaned.csv` |
| `Transactions` | `outputs/processed_data/transactions_cleaned.csv` |
