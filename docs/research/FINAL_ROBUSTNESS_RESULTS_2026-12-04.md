# Final robustness results — 2026-12-04 KST

Evidence: researcher-provided terminal screenshot, local run in ~/Busan_Research_Evidence/stronger_baselines_20261204_221654/. Raw CSV not inspected or independently rerun. 31 distinct queries, 10,000 paired query-level bootstrap repetitions. Fixed historical economic multiplier weight 0.8. Differences are economic minus comparator.

| Comparator | Metric | Mean difference | 95% percentile interval |
|---|---|---:|---|
| MMR alpha 0.99 | Weighted 2025 undercapture score | 0.078790 | [0.058402, 0.099340] |
| MMR alpha 0.99 | Text relevance retention (pp) | -0.400690 | [-0.625482, -0.208761] |
| MMR alpha 0.99 | District diversity (count) | 0.010911 | [-0.092181, 0.119133] |
| MMR alpha 0.99 | Weighted modeled walking distance (km) | 0.015855 | [-0.177423, 0.204628] |
| Relevance-only | Weighted 2025 undercapture score | 0.078728 | [0.058317, 0.099443] |
| Relevance-only | Text relevance retention (pp) | -0.400911 | [-0.626098, -0.208782] |
| Relevance-only | District diversity (count) | 0.010911 | [-0.092181, 0.119133] |
| Relevance-only | Weighted modeled walking distance (km) | 0.015331 | [-0.178258, 0.204357] |

The geographic and district-diversity bootstrap rows are not visible in this screenshot and must be retrieved from the saved local CSV before reporting their intervals.

| Allowed additional mean relevance loss (pp) | Best eligible tested non-economic comparator | Mean retention (%) | Fixed economic score advantage |
|---:|---|---:|---:|
| 0 | Geographic 0.8 | 99.7976 | 0.051171 |
| 0.1 | Geographic 0.8 | 99.7976 | 0.051171 |
| 0.25 | Geographic 0.8 | 99.7976 | 0.051171 |
| 0.5 | Geographic 1.6 | 99.2146 | 0.033822 |
| 1.0 | Geographic 1.6 | 99.2146 | 0.033822 |

Intervals are exploratory and conditional on the reused benchmark; comparator selection uses the same evaluation data. The tolerance analysis reports point estimates, not intervals for the selected best comparator. A small average walking distance difference and an interval spanning zero do not establish equivalence. The relevance-only model has slightly higher TF-IDF relevance. Economic score advantages are not changes in spending. Human relevance, ethics, historical alignment, licensing, independent geographic validation, global originality and full computational reproducibility remain unresolved. Next: freeze local computational evidence, export complete manuscript tables and verify consistency of summary outputs, preserving all settings and unfavorable outcomes. No raw records or participant data included.
