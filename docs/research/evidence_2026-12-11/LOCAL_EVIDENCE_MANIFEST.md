# Original evidence location checklist

Root: `~/Busan_Research_Evidence`. The following original files are referenced by the shared scripts and Terminal outputs. This is an expected-file checklist, not an independently verified directory listing.

| Experiment folder or file | Original artifacts to preserve privately |
|---|---|
| temporal_validation_20261204_220648.csv | Historical and 2025 economic scores |
| temporal_ranking_20261204_221001/ | policy_results.csv, paired_effects.csv |
| stronger_baselines_20261204_224424/ | experiment.py, scenario_results.csv, query_results.csv, model_summary.csv |
| stronger_baselines_20261204_221654/ | robustness output and original analysis |
| feasibility_ceiling_*/ | experiment.py, scenario_ceiling_results.csv, query_level_results.csv, bootstrap_summary.csv, distance_limit_summary.csv, figure_17_feasibility_ceiling.png/pdf, figure_17b_gap_decomposition.png/pdf |
| constrained_ceiling_*/ | experiment.py, scenario_results.csv, query_results.csv, bootstrap_summary.csv |
| matched_distance_*/ | experiment.py, matched_scenarios.csv, matched_summary.csv, paired_bootstrap.csv, figure_17d_matched_distance.png/pdf |
| economic_robustness_*/ | experiment.py, scenario_results.csv, query_results.csv, summary.csv, bootstrap_summary.csv, figure_18_economic_robustness.png/pdf |
| manuscript_tables_*/ | manuscript tables |
| publication_figures_*/ | original figure exports |
| reproducibility_audit_*/ | environment and evidence fingerprints |

Additional local inputs: `~/Desktop/Busan_OSM_2025` (historical routing inputs, route comparisons and audit logs); repository-relative `data/processed/busan_attractions.csv`, `results/tables/rq2_benchmark_query_quality.csv`, `results/tables/teos_primary_2024_2025.csv`. Raw data, source permissions, survey responses and personal information must be reviewed before public redistribution.

Make a private backup of the original directories. Do not blindly run git add on all local files or push an archive of unreviewed data to the public repository. Record SHA-256 checksums, exact input versions, the execution environment, and the actual source scripts. Reconcile transcribed summaries against original outputs and retain the unfavorable Search V2 finding.
