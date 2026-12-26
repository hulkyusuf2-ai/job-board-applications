# Analysis results

All figures below come from `analysis.py` after the cleaning rules in the README.

## Cleaning

- Raw rows: 1206
- Exact duplicate rows removed: 6
- Cleaned rows: 1200
- work_mode values standardized: 9
- Blank source set to unknown: 15
- Blank reply days kept as no reply: 234

## Question 1. Hires per 100 applications by source

Overall winner: **referral** at **10.7** hires per 100 applications (13 hires / 121 applications).

This ranking does **not** hold for every role category.

| Source | Applications | Hires | Hires per 100 | 95% CI |
| --- | ---: | ---: | ---: | --- |
| referral | 121 | 13 | 10.74 | 6.39 to 17.52 |
| email | 160 | 13 | 8.12 | 4.81 to 13.40 |
| search | 439 | 25 | 5.69 | 3.89 to 8.27 |
| college | 208 | 7 | 3.37 | 1.64 to 6.78 |
| social | 257 | 6 | 2.33 | 1.07 to 5.00 |
| unknown | 15 | 0 | 0.00 | 0.00 to 20.39 |

Referral vs email hire-rate p-value: 0.453. Referral vs search hire-rate p-value: 0.051.

### Top source inside each role category

| Role | Top source | Hires per 100 | Hires | Applications | Same as overall winner? |
| --- | --- | ---: | ---: | ---: | --- |
| Software | email | 11.36 | 5 | 44 | no |
| Data | search | 7.41 | 6 | 81 | no |
| Design | referral | 23.08 | 3 | 13 | yes |
| Marketing | referral | 22.22 | 4 | 18 | yes |
| Finance | search | 2.94 | 1 | 34 | no |
| Operations | college | 20.00 | 3 | 15 | no |

### Hires per 100 by role and source

| Role | Source | Applications | Hires | Hires per 100 |
| --- | --- | ---: | ---: | ---: |
| Software | referral | 43 | 3 | 6.98 |
| Software | email | 44 | 5 | 11.36 |
| Software | search | 146 | 7 | 4.79 |
| Software | college | 73 | 0 | 0.00 |
| Software | social | 71 | 1 | 1.41 |
| Software | unknown | 4 | 0 | 0.00 |
| Data | referral | 21 | 1 | 4.76 |
| Data | email | 33 | 1 | 3.03 |
| Data | search | 81 | 6 | 7.41 |
| Data | college | 34 | 0 | 0.00 |
| Data | social | 45 | 2 | 4.44 |
| Data | unknown | 5 | 0 | 0.00 |
| Design | referral | 13 | 3 | 23.08 |
| Design | email | 27 | 2 | 7.41 |
| Design | search | 47 | 5 | 10.64 |
| Design | college | 30 | 2 | 6.67 |
| Design | social | 32 | 1 | 3.12 |
| Marketing | referral | 18 | 4 | 22.22 |
| Marketing | email | 26 | 4 | 15.38 |
| Marketing | search | 79 | 3 | 3.80 |
| Marketing | college | 36 | 2 | 5.56 |
| Marketing | social | 49 | 2 | 4.08 |
| Marketing | unknown | 1 | 0 | 0.00 |
| Finance | referral | 8 | 0 | 0.00 |
| Finance | email | 11 | 0 | 0.00 |
| Finance | search | 34 | 1 | 2.94 |
| Finance | college | 20 | 0 | 0.00 |
| Finance | social | 27 | 0 | 0.00 |
| Finance | unknown | 3 | 0 | 0.00 |
| Operations | referral | 18 | 2 | 11.11 |
| Operations | email | 19 | 1 | 5.26 |
| Operations | search | 52 | 3 | 5.77 |
| Operations | college | 15 | 3 | 20.00 |
| Operations | social | 33 | 0 | 0.00 |
| Operations | unknown | 2 | 0 | 0.00 |

## Question 2. Shortlist rate by application completeness

- Finished all 4 steps: 195 / 403 = **48.4%** shortlisted.
- Did not finish all 4 steps: 74 / 797 = **9.3%** shortlisted.
- Gap: **39.1 percentage points**. The 4-step group is shortlisted **5.2 times** as often.
- Two-proportion p-value: 4.14e-53.
- Hires that did not finish all 4 steps: 14.

| Steps done | Applications | Shortlisted | Shortlist rate |
| ---: | ---: | ---: | ---: |
| 0 | 129 | 11 | 8.5% |
| 1 | 178 | 10 | 5.6% |
| 2 | 248 | 22 | 8.9% |
| 3 | 242 | 31 | 12.8% |
| 4 | 403 | 195 | 48.4% |

## Question 3. Paid vs unpaid reply speed and silence

Paid means stipend_inr_month > 0. Unpaid means stipend_inr_month = 0. Blank days_to_first_reply means no reply. Median and mean use only applications that received a reply.

| Group | Applications | Median days | Mean days | Never heard back | Share never heard back |
| --- | ---: | ---: | ---: | ---: | ---: |
| Paid | 734 | 3.0 | 3.22 | 96 | 13.1% |
| Unpaid | 466 | 7.0 | 7.62 | 138 | 29.6% |

- Median reply gap: unpaid roles take **4.0 days** longer.
- Mean reply gap: unpaid roles take **4.4 days** longer.
- Silence gap: unpaid roles are **16.5 percentage points** more likely to never reply.
- No-reply p-value: 1.84e-12.
- The paid/unpaid gap holds in July, August and September.

### By month

| Month | Group | Applications | Median days | Never heard back | Share never heard back |
| --- | --- | ---: | ---: | ---: | ---: |
| 2026-07 | paid | 261 | 3 | 30 | 11.5% |
| 2026-07 | unpaid | 137 | 7.0 | 37 | 27.0% |
| 2026-08 | paid | 215 | 3.0 | 33 | 15.3% |
| 2026-08 | unpaid | 167 | 6.0 | 57 | 34.1% |
| 2026-09 | paid | 258 | 3 | 33 | 12.8% |
| 2026-09 | unpaid | 162 | 7.0 | 44 | 27.2% |
