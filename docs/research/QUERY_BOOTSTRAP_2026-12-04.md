# Query-level bootstrap uncertainty audit — 2026-12-04 KST

Evidence: researcher-supplied terminal screenshot; calculations executed on local Mac, not independently rerun in this repository. Local directory: ~/Desktop/Busan_OSM_2025/comparison_20261204_193422/. This extends the paired network recommendation experiment recorded in the same branch.

## Method
318 jointly eligible query-origin-cap scenarios, 31 distinct eligible queries (out of 33 initially selected computational queries). Within each subset, average each metric across the scenarios of each query, then give each query equal weight. Resample these query-level means with replacement 10,000 times using NumPy default_rng(42); percentile 2.5 and 97.5 intervals. The overall analysis pools all eligible caps and origins before query averaging. Cap-specific analyses have different eligible query sets. Retention is the mean of query-level averages of per-scenario ratios of economic to relevance-only mean TF-IDF cosine similarity.

## Observed results (rounded to 2 decimals)
| Cap | Scenarios | Distinct queries | Exposure gain vs relevance (pp), 95% interval | Exposure gain vs attraction-count geographic proxy (pp), 95% interval | TF-IDF retention (%) |
|---|---:|---:|---|---|---:|
| Overall | 318 | 31 | 10.91 [7.92,14.06] | 5.78 [3.93,7.80] | 99.53 |
| 5 km | 17 | 11 | 7.26 [4.51,10.20] | 4.26 [2.90,5.56] | 99.58 |
| 10 km | 47 | 21 | 7.46 [5.43,9.81] | 4.10 [2.90,5.38] | 99.64 |
| 15 km | 68 | 27 | 10.21 [7.07,13.79] | 5.33 [3.58,7.27] | 99.53 |
| 25 km | 93 | 31 | 12.41 [8.81,16.09] | 7.19 [4.70,9.90] | 99.41 |
| No cap | 93 | 31 | 13.66 [10.01,17.33] | 7.14 [4.63,9.87] | 99.28 |

Overall TF-IDF retention interval: [99.28%,99.75%]. All reported exposure intervals exclude zero. This is descriptive/exploratory uncertainty conditional on the selected benchmark, not a representative population estimate, independent test set, multiplicity-adjusted inference or causal evidence. Different query mixtures across caps preclude attributing cross-cap changes solely to the cap. Equal query weighting differs from prior equal scenario weighting. The 5 km subset has only 11 distinct queries. The economic objective directly targets undercapture; exposure gains do not establish overall superiority or actual spending effects. Human relevance, research consent/approval, independent route accuracy, alternative origin and historical alignment remain unresolved. No human survey records or raw data included.

## Local reproducibility
Read paired_network_effects.csv, check 318 unique origin/cap/query rows. Group by query_id, take mean of gain_vs_relevance, gain_vs_geographic, relevance_retention_pct; draw B x n query indices with replacement from n queries and average across axis 1; report point mean and percentile intervals. Run overall then caps in order 5, 10, 15, 25, No cap with same RNG instance. Save timestamped bootstrap CSV locally and update private backup.
