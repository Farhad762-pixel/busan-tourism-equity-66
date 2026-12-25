# Manuscript tables checkpoint — 2026-12-04 KST

Evidence: researcher-provided terminal screenshot showing MANUSCRIPT TABLES COMPLETE. Local folder ~/Busan_Research_Evidence/manuscript_tables_20261204_222825/ contains table_model_comparison.csv, table_bootstrap_comparison.csv, all_29_configurations.csv and all_bootstrap_comparisons.csv. The preceding script checks scenario, query and summary counts and recomputes aggregated metrics before export. Screenshot supports completion; raw CSVs not independently inspected here.

Fixed historical economic model (weight 0.8) compared with selected competitors. Weighted 2025 undercapture score differences are continuous score units (0–1), not spending growth or binary exposure percentage points. Query-level bootstrap, 31 queries, 10,000 repetitions, exploratory 95% percentile intervals.

| Comparator | Economic score gain | Lower | Upper |
|---|---:|---:|---:|
| Geographic 0.8 | 0.051171 | 0.036474 | 0.065820 |
| District diversity 0.8 | 0.075320 | 0.056124 | 0.094691 |
| MMR 0.99 | 0.078790 | 0.058402 | 0.099340 |
| Relevance-only | 0.078728 | 0.058317 | 0.099443 |

Trade-offs: vs geographic 0.8, mean modeled walking distance increases approximately 0.141 km (interval approximately 0.013–0.280 km), and relevance retention decreases 0.1985 percentage points. Vs district diversity 0.8, mean district count decreases 0.1415 (interval approximately -0.250 to -0.050), and relevance retention decreases 0.2906 percentage points. Vs relevance-only, relevance decreases 0.4009 pp and mean modeled distance increases 0.0153 km with an interval spanning zero. No equivalence or human utility claim. Exact values should be taken from the locally exported CSV before final manuscript. Selected comparator results are exploratory, not independent holdout tests.

Next: produce publication figures from the complete saved CSVs, retain all tested configurations, freeze and inventory the research package, audit data permissions and executable reproducibility, update original manuscript and prepare supervisor publication proposal. No personal survey records included or analyzed. Human ethics, actual economic benefits and global novelty remain unresolved.
