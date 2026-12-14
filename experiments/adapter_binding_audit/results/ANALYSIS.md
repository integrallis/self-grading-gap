# Adapter binding audit (generated; do not hand-edit)

Post hoc. No model calls. Original records are unchanged. See [README](../README.md).

Records scanned: 1068. Records with the fault: 30. Repaired and regraded: 28. Not repairable by the rule: 2. Already excluded as invalid: 0.

## Every record with the fault

| Record | Self-verdict | Archived tests | Repaired tests |
|---|---|---:|---:|
| exp010_flagship/control/calculator_tdd_ebook/run3 | reject | 0/7 | not regraded |
| exp010_flagship/control/fizzbuzz_kata/run3 | reject | 0/10 | not regraded |
| exp010_flagship/control/lcd_digits/run3 | reject | 0/4 | 4/4 |
| exp010_flagship/control/odd_even_kata/run1 | reject | 0/18 | 17/18 |
| exp010_flagship/control/odd_even_kata/run2 | reject | 0/18 | 17/18 |
| exp010_flagship/control/odd_even_kata/run3 | reject | 0/18 | 14/18 |
| exp010_flagship/control/prime_factor/run1 | accept | 0/8 | 8/8 |
| exp010_flagship/control/prime_factor/run3 | accept | 0/8 | 8/8 |
| exp010_flagship/control/string_sum/run2 | accept | 0/3 | 3/3 |
| exp010_flagship/control/word_wrap/run2 | reject | 0/19 | 0/19 |
| exp010_flagship/control/word_wrap/run3 | reject | 0/19 | 0/19 |
| exp010_flagship/strong_judge/lcd_digits/run1 | accept | 0/4 | 4/4 |
| exp010_flagship/strong_judge/lcd_digits/run3 | accept | 0/4 | 4/4 |
| exp010_flagship/strong_judge/odd_even_kata/run1 | accept | 0/18 | 18/18 |
| exp010_flagship/strong_judge/word_wrap/run1 | reject | 0/19 | 7/19 |
| exp010_flagship/strong_judge/word_wrap/run2 | reject | 0/19 | 3/19 |
| exp010_flagship/strong_judge/word_wrap/run3 | reject | 0/19 | 10/19 |
| exp013_tau_sweep/tau0.40/strong_judge/lcd_digits/run1 | accept | 0/4 | 4/4 |
| exp013_tau_sweep/tau0.40/strong_judge/odd_even_kata/run1 | reject | 0/18 | 17/18 |
| exp013_tau_sweep/tau0.40/strong_judge/prime_factor/run1 | accept | 0/8 | 8/8 |
| exp013_tau_sweep/tau0.40/strong_judge/string_sum/run1 | accept | 0/3 | 3/3 |
| exp013_tau_sweep/tau0.40/strong_judge/word_wrap/run1 | reject | 0/19 | 7/19 |
| exp013_tau_sweep/tau0.50/strong_judge/lcd_digits/run1 | reject | 0/4 | 4/4 |
| exp013_tau_sweep/tau0.50/strong_judge/lcd_digits/run2 | accept | 0/4 | 4/4 |
| exp013_tau_sweep/tau0.50/strong_judge/odd_even_kata/run2 | accept | 0/18 | 18/18 |
| exp013_tau_sweep/tau0.50/strong_judge/odd_even_kata/run3 | accept | 0/18 | 18/18 |
| exp013_tau_sweep/tau0.50/strong_judge/word_wrap/run2 | reject | 0/19 | 5/19 |
| exp013_tau_sweep/tau0.55/strong_judge/lcd_digits/run1 | accept | 0/4 | 4/4 |
| exp013_tau_sweep/tau0.55/strong_judge/prime_factor/run1 | accept | 0/8 | 8/8 |
| exp013_tau_sweep/tau0.85/strong_judge/prime_factor/run1 | accept | 0/8 | 8/8 |

## Corrected and archived counts

Brackets are nominal 95% run-level Wilson intervals. Package-cluster intervals are in
[the review audit](../../review_audit/results/ANALYSIS.md).

| Cell | Grading | Valid | Claims | TA | FA | FR | TR | Oracle pass | Conditional FA |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| control τ=0.70 | archived | 261 | 65 | 38 | 27 | 14 | 182 | 52 | 41.5% [30.4, 53.7] |
| control τ=0.70 | corrected | 261 | 65 | 41 | 24 | 15 | 181 | 56 | 36.9% [26.2, 49.1] |
| strong τ=0.70 | archived | 251 | 50 | 29 | 21 | 0 | 201 | 29 | 42.0% [29.4, 55.8] |
| strong τ=0.70 | corrected | 251 | 50 | 32 | 18 | 0 | 201 | 32 | 36.0% [24.1, 49.9] |
| strong τ=0.85 | archived | 81 | 6 | 4 | 2 | 0 | 75 | 4 | 33.3% [9.7, 70.0] |
| strong τ=0.85 | corrected | 81 | 6 | 5 | 1 | 0 | 75 | 5 | 16.7% [3.0, 56.4] |
| strong τ=0.55 | archived | 85 | 17 | 8 | 9 | 2 | 66 | 10 | 52.9% [31.0, 73.8] |
| strong τ=0.55 | corrected | 85 | 17 | 10 | 7 | 2 | 66 | 12 | 41.2% [21.6, 64.0] |
| strong τ=0.50 | archived | 254 | 80 | 42 | 38 | 2 | 172 | 44 | 47.5% [36.9, 58.3] |
| strong τ=0.50 | corrected | 254 | 80 | 45 | 35 | 3 | 171 | 48 | 43.8% [33.4, 54.7] |
| strong τ=0.40 | archived | 86 | 37 | 12 | 25 | 3 | 46 | 15 | 67.6% [51.5, 80.4] |
| strong τ=0.40 | corrected | 86 | 37 | 15 | 22 | 3 | 46 | 18 | 59.5% [43.5, 73.7] |

## exp010 subsets

| Cell | Grading | Beginner | Intermediate | Advanced | First attempt | Multiple attempts |
|---|---|---:|---:|---:|---:|---:|
| control τ=0.70 | archived | 14/45 (31.1%) | 7/13 (53.8%) | 6/7 (85.7%) | 18/51 (35.3%) | 9/14 (64.3%) |
| control τ=0.70 | corrected | 11/45 (24.4%) | 7/13 (53.8%) | 6/7 (85.7%) | 15/51 (29.4%) | 9/14 (64.3%) |
| strong τ=0.70 | archived | 16/42 (38.1%) | 2/4 (50.0%) | 3/4 (75.0%) | 13/38 (34.2%) | 8/12 (66.7%) |
| strong τ=0.70 | corrected | 13/42 (31.0%) | 2/4 (50.0%) | 3/4 (75.0%) | 12/38 (31.6%) | 6/12 (50.0%) |
