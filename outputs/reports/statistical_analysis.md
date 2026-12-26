# EduPro Statistical Analysis Report (Phase 7)

**Generated:** 2026-12-25 22:45:07  
**Significance Level:** $\alpha = 0.05$ (with Holm-Bonferroni and Bonferroni adjustments across $m = 4$ Chi-square tests)  
**Correlation Visual:** `outputs/charts/correlation_heatmaps.png`

> **Methodological & Causality Notice:**
> - **Independence assumption:** Transaction-level Chi-square tests (`n = 10,000`) treat each enrollment row as an observation, although learners contribute between `1` and `16` enrollments (with `454` power users contributing `60.86%` of rows). Within-learner clustering can slightly inflate test statistics and understate p-values.
> - **Sample size & effect size:** At `n = 10,000`, even tiny differences can appear statistically significant. Always evaluate **Cramér's V** alongside p-values.
> - **No causation:** Statistical association does **not** imply causation.

## 1. Descriptive Statistics

| Variable | n | Mean | Median | Mode | Std Dev | Min | Q1 | Q3 | Max | Skewness | Kurtosis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Learner Age (n=3,000) | 3,000 | 24.97 | 25.00 | 19.0 | 6.05 | 15.00 | 20.00 | 30.00 | 35.00 | -0.02 | -1.21 |
| Course Price — All (n=60) | 60 | 92.99 | 0.00 | 0.0 | 153.60 | 0.00 | 0.00 | 133.62 | 490.90 | 1.42 | 0.59 |
| Course Price — Paid Only (n=22) | 22 | 253.60 | 280.71 | 0.78, 37.89, 53.86 | 153.67 | 0.78 | 118.02 | 345.69 | 490.90 | -0.08 | -1.15 |
| Course Rating (n=60) | 60 | 3.10 | 3.06 | 3.15, 3.64, 3.89 | 1.17 | 1.13 | 2.11 | 4.10 | 4.94 | -0.05 | -1.23 |
| Teacher Rating (n=60) | 60 | 3.12 | 3.27 | 3.11, 3.55, 4.28 | 0.95 | 1.05 | 2.49 | 3.83 | 4.97 | -0.50 | -0.33 |
| Enrollment Count per Learner (n=3,000) | 3,000 | 3.33 | 1.00 | 1.0 | 4.35 | 1.00 | 1.00 | 3.00 | 16.00 | 1.88 | 1.82 |
| Enrollment Count per Course (n=60) | 60 | 166.67 | 166.00 | 163.0, 166.0 | 12.52 | 140.00 | 157.50 | 174.75 | 196.00 | 0.16 | -0.21 |
| Transaction Amount — All (n=10,000) | 10,000 | 91.13 | 0.00 | 0.0 | 152.06 | 0.00 | 0.00 | 119.04 | 490.90 | 1.43 | 0.55 |
| Transaction Amount — Paid Only (n=3,597) | 3,597 | 253.36 | 285.05 | 299.57 | 152.26 | 0.78 | 117.68 | 346.71 | 490.90 | -0.07 | -1.20 |

## 2. Categorical Association — Chi-Square Tests of Independence

### UserGender vs. CourseCategory
- **Research question:** Is there an association between learner gender and enrolled course category?
- **Null hypothesis ($H_0$):** UserGender and CourseCategory are independent (no association in enrollment distribution).
- **Alternative hypothesis ($H_1$):** UserGender and CourseCategory are not independent (enrollment distribution differs across groups).
- **Sample size ($n$):** `10,000` | **Table shape:** `2 × 12` | **Min expected cell:** `396.71` (`0.0%` cells < 5)
- **Test statistic ($\chi^2$):** `8.7740` | **Degrees of freedom:** `11`
- **Raw p-value:** `0.6427` | **Holm-adjusted p-value:** `1.0000` | **Bonferroni-adjusted p-value:** `1.0000`
- **Significance ($\alpha = 0.05$):** Raw reject $H_0$ = `False` | Holm reject $H_0$ = `False` | Bonferroni reject $H_0$ = `False`
- **Effect size (Cramér's V):** `0.0296` (**Negligible**)
- **Plain-language interpretation:** No statistically significant association at alpha=0.05 (p=0.6427); effect size is negligible (Cramér's V=0.0296).

### AgeGroup vs. CourseCategory
- **Research question:** Is there an association between learner age group and enrolled course category?
- **Null hypothesis ($H_0$):** AgeGroup and CourseCategory are independent (no association in enrollment distribution).
- **Alternative hypothesis ($H_1$):** AgeGroup and CourseCategory are not independent (enrollment distribution differs across groups).
- **Sample size ($n$):** `10,000` | **Table shape:** `5 × 12` | **Min expected cell:** `35.38` (`0.0%` cells < 5)
- **Test statistic ($\chi^2$):** `28.9141` | **Degrees of freedom:** `44`
- **Raw p-value:** `0.9614` | **Holm-adjusted p-value:** `1.0000` | **Bonferroni-adjusted p-value:** `1.0000`
- **Significance ($\alpha = 0.05$):** Raw reject $H_0$ = `False` | Holm reject $H_0$ = `False` | Bonferroni reject $H_0$ = `False`
- **Effect size (Cramér's V):** `0.0269` (**Negligible**)
- **Plain-language interpretation:** No statistically significant association at alpha=0.05 (p=0.9614); effect size is negligible (Cramér's V=0.0269).

### UserGender vs. CourseLevel
- **Research question:** Is there an association between learner gender and enrolled course level?
- **Null hypothesis ($H_0$):** UserGender and CourseLevel are independent (no association in enrollment distribution).
- **Alternative hypothesis ($H_1$):** UserGender and CourseLevel are not independent (enrollment distribution differs across groups).
- **Sample size ($n$):** `10,000` | **Table shape:** `2 × 3` | **Min expected cell:** `1452.97` (`0.0%` cells < 5)
- **Test statistic ($\chi^2$):** `0.1978` | **Degrees of freedom:** `2`
- **Raw p-value:** `0.9058` | **Holm-adjusted p-value:** `1.0000` | **Bonferroni-adjusted p-value:** `1.0000`
- **Significance ($\alpha = 0.05$):** Raw reject $H_0$ = `False` | Holm reject $H_0$ = `False` | Bonferroni reject $H_0$ = `False`
- **Effect size (Cramér's V):** `0.0044` (**Negligible**)
- **Plain-language interpretation:** No statistically significant association at alpha=0.05 (p=0.9058); effect size is negligible (Cramér's V=0.0044).

### AgeGroup vs. CourseLevel
- **Research question:** Is there an association between learner age group and enrolled course level?
- **Null hypothesis ($H_0$):** AgeGroup and CourseLevel are independent (no association in enrollment distribution).
- **Alternative hypothesis ($H_1$):** AgeGroup and CourseLevel are not independent (enrollment distribution differs across groups).
- **Sample size ($n$):** `10,000` | **Table shape:** `5 × 3` | **Min expected cell:** `129.59` (`0.0%` cells < 5)
- **Test statistic ($\chi^2$):** `5.1207` | **Degrees of freedom:** `8`
- **Raw p-value:** `0.7446` | **Holm-adjusted p-value:** `1.0000` | **Bonferroni-adjusted p-value:** `1.0000`
- **Significance ($\alpha = 0.05$):** Raw reject $H_0$ = `False` | Holm reject $H_0$ = `False` | Bonferroni reject $H_0$ = `False`
- **Effect size (Cramér's V):** `0.0160` (**Negligible**)
- **Plain-language interpretation:** No statistically significant association at alpha=0.05 (p=0.7446); effect size is negligible (Cramér's V=0.0160).

## 3. Numerical Correlation Analysis (No Arbitrary IDs)

| Scope | Variable X | Variable Y | n | Pearson $r$ | Pearson $p$ | Spearman $\rho$ | Spearman $p$ |
|---|---|---|---:|---:|---:|---:|---:|
| Courses (n=60) | `CoursePrice` | `CourseRating` | 60 | -0.0320 | 0.8084 | -0.0603 | 0.6471 |
| Courses (n=60) | `CoursePrice` | `TotalEnrollments` | 60 | -0.1634 | 0.2123 | -0.1589 | 0.2251 |
| Courses (n=60) | `CoursePrice` | `CourseDuration` | 60 | -0.0961 | 0.4654 | -0.0029 | 0.9825 |
| Courses (n=60) | `CourseDuration` | `CourseRating` | 60 | 0.2094 | 0.1083 | 0.2038 | 0.1182 |
| Courses (n=60) | `CourseDuration` | `TotalEnrollments` | 60 | -0.1034 | 0.4317 | -0.0735 | 0.5766 |
| Courses (n=60) | `CourseRating` | `TotalEnrollments` | 60 | 0.2940 | 0.0226 | 0.2814 | 0.0294 |
| Teachers — All (n=60) | `YearsOfExperience` | `TeacherRating` | 60 | 0.5980 | 0.0000 | 0.6705 | 0.0000 |
| Teachers — All (n=60) | `YearsOfExperience` | `TotalTransactions` | 60 | 0.6486 | 0.0000 | 0.0901 | 0.4937 |
| Teachers — All (n=60) | `TeacherRating` | `TotalTransactions` | 60 | 0.3183 | 0.0132 | -0.0120 | 0.9274 |
| Teachers — All (n=60) | `Age` | `YearsOfExperience` | 60 | 0.3482 | 0.0064 | 0.2794 | 0.0306 |
| Teachers — Excl. Top 2 (n=58) | `YearsOfExperience` | `TeacherRating` | 58 | 0.5422 | 0.0000 | 0.6351 | 0.0000 |
| Teachers — Excl. Top 2 (n=58) | `YearsOfExperience` | `TotalTransactions` | 58 | 0.1281 | 0.3379 | -0.0079 | 0.9533 |
| Teachers — Excl. Top 2 (n=58) | `TeacherRating` | `TotalTransactions` | 58 | -0.1067 | 0.4254 | -0.1204 | 0.3678 |
| Teachers — Excl. Top 2 (n=58) | `Age` | `YearsOfExperience` | 58 | 0.2483 | 0.0602 | 0.2182 | 0.0999 |
| Learners (n=3,000) | `Age` | `TotalEnrollments` | 3,000 | -0.0011 | 0.9522 | -0.0075 | 0.6810 |
| Learners (n=3,000) | `Age` | `TotalSpend` | 3,000 | -0.0058 | 0.7521 | -0.0197 | 0.2798 |
| Learners (n=3,000) | `TotalEnrollments` | `TotalSpend` | 3,000 | 0.8421 | 0.0000 | 0.6170 | 0.0000 |

## 4. Plain-Language Takeaways

1. **Demographic independence:** None of the four Chi-square tests yield meaningful effect sizes — Cramér's V values are all near zero (**negligible**), indicating that enrollment choices across categories and levels are practically uniform across gender and age bands.
2. **Teacher correlation sensitivity (Simpson's/outlier effect):** Comparing `Teachers — All (n=60)` against `Teachers — Excl. Top 2 (n=58)` reveals how strongly the two dominant teachers (`TC00040`, `TC00042`) drive the apparent correlation between `TeacherRating` / `YearsOfExperience` and `TotalTransactions`.
3. **Learner spend vs. enrollment volume:** As expected structurally, `TotalEnrollments` strongly correlates with `TotalSpend` (`n = 3,000`), while learner `Age` shows virtually zero correlation with either enrollment volume or spend.
4. **Course attributes:** Across `60` courses, `CoursePrice`, `CourseDuration`, `CourseRating`, and `TotalEnrollments` show weak pairwise relationships (small sample size `n = 60` limits statistical power for detecting subtle effects).
