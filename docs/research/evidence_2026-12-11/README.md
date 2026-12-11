# Busan tourism equity — research evidence checkpoint (2026-12-11)

## Provenance and scope

This checkpoint preserves aggregate results transcribed from the researcher's Terminal screenshots and the reported experimental record. These CSVs are **transcribed summary records**, not the original machine-generated CSVs. Original files remain on the researcher's MacBook. They have not been independently fetched, hashed, or audited here. Do not use this checkpoint as a substitute for the original files or an independent rerun. No raw provider records, personal information, credentials, survey responses, or restricted geographical datasets are included. This repository is public; provider-derived data redistribution and applicable licensing still require review.

## Experiments preserved

- Original V1: economic-priority exposure 56.41% to 70.14%, TF-IDF relevance retention 99.06%, lambda = 0.8 (archived reported results, separate benchmark).
- Search V2: economic exposure 63.74%, attraction-count balancing 64.43%, relevance baseline 54.65%; economic superiority not established on this benchmark. The source audit reported 17/36 queries with at least one strictly supported match.
- December temporal network experiment: 31 distinct development queries, 318 eligible paired scenarios, 29 policy configurations, 9,222 evaluations. Historical 2022–2024 priority used for ranking; separate 2025 target used for evaluation. Original economic model score 0.423411, geographic comparator 0.372241, retention 99.599089%. Local reproduction reported PASS.
- Unconstrained economic ceiling: 0.653128 unrestricted, 0.541785 final candidate pool; gap 0.111343 (approximately 17.05% relative to unrestricted mean).
- Relevance-constrained economic ceiling: 0.601013 unrestricted, 0.489554 final pool; gap 0.111459 (approximately 18.55%). Minimum unweighted summed TF-IDF relevance fixed to actual economic model per scenario; list length held constant within scenario. The ceiling uses retrospective 2025 targets, not a deployable ranking. Network and distance losses depend on the specified order of restrictions.
- Matched distance experiment: 17 query-origin pairs, 11 distinct queries, five caps, 85 evaluations. List size and relevance floor fixed at 5 km condition; ceiling calculated before top-50 truncation. No-cap minus 5-km effect 0.332789, exploratory 95% bootstrap interval [0.261807, 0.398179].
- Economic signal sensitivity: five variants, fixed lambda 0.8, 318 scenarios, 31 queries, 1,590 evaluations. Each variant had positive mean advantage over the fixed geographic comparator, with exploratory query-bootstrap intervals above zero. Relevance differs across variants; this is not an equal-relevance dominance test. Binary priority scored higher on these development queries but the original model remains the principal specification. Gangseo bonus removal is an ablation, not district exclusion or independent economic validation.

## Novelty and interpretation

The proposed Economic Opportunity–Recommendation Feasibility Gap is supported by the reported eligibility disparity (97/123 vs 80/84; 16.38 percentage points), theoretical ceiling decomposition, relevance-constrained ceiling and matched-distance experiment. The results concern modeled targeting opportunities, not actual clicks, visits, tourist satisfaction, revenue, or infrastructure inequality. Positive gaps are conditional on the constructed candidate pools and development queries. Bootstrap repetitions are not independent tourists or independent observations. Novelty requires further literature reconciliation.

## Files and outstanding evidence

See the accompanying CSV summaries and LOCAL_EVIDENCE_MANIFEST.md. Original December scenario-level results, exact scripts, figures, source inputs and hashes should be reconciled privately before any publication or redistribution. Untouched-query evaluation, independent economic-indicator validation, human-relevance evaluation and ethics, remaining route discrepancies, literature verification and permissions remain open. This checkpoint does not merge or modify earlier experimental branches.
