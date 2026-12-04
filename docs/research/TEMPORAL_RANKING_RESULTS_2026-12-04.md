# Retrospective temporal ranking evaluation — 2026-12-04 KST

Evidence: researcher-provided terminal screenshot of local execution, not independently rerun in GitHub. Local output directory: ~/Busan_Research_Evidence/temporal_ranking_20261204_221001/ (policy_results.csv and paired_effects.csv). Companion protocol and temporal stability results are documented in this branch.

## Design
Freeze the economic undercapture ranking signal from pooled 2022–2024 data; evaluate against continuous undercapture calculated separately for 2025. Keep the prior 318 eligible query-origin-cap scenario keys (31 distinct queries), screened January 2025 walking network (including provisional Busan Station origin), TF-IDF relevance, candidate pool up to 50, top K up to 10, and multiplier 1+0.8*bonus. Compare relevance-only, geographic attraction-count proxy (1-count/max(count)), historical economic and previous 2024–2025 economic policies. Primary evaluation metric: rank-discounted weighted mean 2025 undercapture (0–1), using weights 1/log2(rank+1). Equal weight across query-level means of paired scenario effects. Bootstrap 10,000 draws of query-level means with replacement, NumPy default_rng(42), percentile intervals.

## Observed results
Previous binary exposure gains vs relevance and geographic comparators reproduced: maximum absolute difference 1.4210854715202004e-14, PASS under tolerance 1e-5. This check reproduces those metrics, not every prior metric or ranking.

| Metric | Mean | 95% exploratory bootstrap interval |
|---|---:|---:|
| 2025 weighted undercapture gain vs relevance-only | 0.078728 | [0.058317, 0.099443] |
| 2025 weighted undercapture gain vs geographic | 0.051171 | [0.036474, 0.065820] |
| TF-IDF relevance retention vs relevance-only (%) | 99.599089 | [99.373902, 99.791218] |

These are continuous undercapture-score differences, not binary exposure share percentage points or expenditure increases. Historical and 2025 binary priority groups are identical (11 districts); continuous target evaluation is therefore more informative than binary exposure alone.

## Interpretation and remaining constraints
Evidence supports retrospective temporal robustness against the specified comparators, not a prospective untouched holdout: 2025 was previously examined and informed earlier analysis and scenario selection may not be independent. Attraction catalogue and network snapshot alignment remains limited. Rank-weighted undercapture is a proxy and the objective is related to evaluation, not independent human utility or realized economic impact. Bootstrap intervals are conditional on selected queries. No global novelty claim. Human evaluation/ethics, stronger comparison policies, geographic verification, licensing and full reproducibility remain unresolved. No raw tourism or individual survey data included. Preserve the local outputs privately; the prior Desktop pedestrian-only archive does not include this new evidence folder.
