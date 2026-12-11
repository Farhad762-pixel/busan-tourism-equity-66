# Final computational validation checkpoint — 2026-12-11

These are aggregate summary records transcribed from the researcher's local Terminal outputs, not original Python-generated files or independently audited CSVs. Previous checkpoint remains intact. Do not interpret this public checkpoint as permission to redistribute provider data. Original scripts, figures, input fingerprints and scenario-level outputs remain on the researcher's MacBook. Survey responses, survey-derived statistics and questionnaire materials are intentionally excluded pending ethics clearance.

## Findings
- Historical undercapture vs 2025 KTO expenditure strength: Spearman rho -0.534388 (16 districts, exploratory p=0.032968). Same-provider convergent evidence; potentially overlapping underlying inputs; 192 monthly index records aggregated to 16 district means.
- Separate 2024 Statistical Business Register tourism-industry sales: rho -0.528481 (p=0.035333). Counts and approximate sales per establishment are inconclusive in the all-district analysis. Government sales include all customers, not solely foreign tourists; historical periods overlap; rounded source figures and potential coverage discrepancies limit interpretation.
- Frozen new-query benchmark: 48 AI-authored queries, 12 categories, 3 origins, 5 caps, 720 planned scenarios. 102 eligible scenarios (14.17%) and 10 eligible distinct queries (20.83%), 510 policy evaluations. 618 excluded scenarios. All paired economic-targeting bootstrap intervals exclude zero among eligible queries only; comparator settings were fixed, relevance not matched. Economic targeting score 0.443254 versus geographic 0.383333 (+0.059921; about 15.63% relative), 98.50% TF-IDF retention. Only exact duplicates against recovered prior query records were checked; semantic independence is not guaranteed. No evidence of realized spending.
- Retrieval diagnosis at no cap, best available origin: 14 no positive lexical matches, 22 fewer than five positive lexical matches, 2 network-screening shortages, 10 eligible. These are sequential classifications, not independent causal effects; thresholds are model-specific.
- Route audit: 12 comparable of 18 sampled; 3 attractions exceed the 100 m endpoint snapping rule; 3 routes connect different components in the reconstructed undirected graph. These explain modeled exclusions but do not establish physical inaccessibility. Comparable-route agreement at 5 km is 11/12 and at 10,15,25 km is 12/12. Reference routing is not field measurement and may share OSM inputs.

## Interpretation and manuscript decision
Frame the paper as an offline computational feasibility study. The proposed Economic Opportunity–Recommendation Feasibility Gap is a conditional retrospective ceiling difference, not a causal infrastructure or welfare loss. The original score remains fixed; no retuning on new queries. Report the low coverage and unfavorable prior benchmark alongside positive conditional results. Human evaluation is not part of the submission-ready evidence base until the actual form, item mappings and applicable ethics approval are resolved.

## Source and local evidence
Government source cited in local analysis: https://www.mods.go.kr/board.es?act=view&bid=11802&list_no=448027&mainXml=Y&mid=a60301010100 (2024 Statistical Business Register; report dated 2026-11-23, printed pages 6 and 14).
Local evidence root: ~/Busan_Research_Evidence.
- economic_validation_*/validation_summary.csv, district_comparison.csv, experiment.py, economic_validation.png/pdf
- independent_economics_*/validation_summary.csv, government_source_transcribed.csv, district_comparison.csv, experiment.py, source.txt, independent_economic_validation.png/pdf
- heldout_benchmark_*/heldout_queries_draft.csv, query_overlap_audit.csv, evaluation_protocol.txt, hashes
- new_query_evaluation_fixed_*/scenario_coverage.csv, scenario_results.csv, query_results.csv, model_summary.csv, paired_bootstrap.csv, experiment.py, input_fingerprints.csv, frozen_queries.csv, figure_19_new_query_evaluation.png/pdf
- retrieval_diagnosis_*/query_diagnosis.csv, diagnosis_summary.csv, category_coverage.csv, figure_19b_retrieval_diagnosis.png/pdf
- final_route_audit_*/, network_connectivity_audit_*/connectivity_results.csv
This is an expected artifact checklist, not a verified directory listing. Preserve exact local originals privately and review redistribution rights before any further public upload.
