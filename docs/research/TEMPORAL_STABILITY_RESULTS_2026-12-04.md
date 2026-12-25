# Retrospective temporal stability results — 2026-12-04 KST

Evidence: researcher-supplied local terminal screenshot, not independently rerun. Local output: ~/Busan_Research_Evidence/temporal_validation_20261204_220648.csv. Uses 768 district-month observations and the prerecording in NOVELTY_AND_TEMPORAL_PROTOCOL_2026-12-04.md.

| Historical period vs 2025 | Spearman rank correlation | Mean absolute score difference | Binary agreement | Jaccard |
|---|---:|---:|---:|---:|
| 2022–2024 | 0.9333 | 0.0592 | 16/16 | 1.0 |
| 2024 alone | 0.9394 | 0.0435 | 16/16 | 1.0 |

Both historical definitions and 2025 identify the same 11 districts with positive economic undercapture: Buk-gu, Dong-gu, Dongnae-gu, Gangseo-gu, Geumjeong-gu, Nam-gu, Saha-gu, Seo-gu, Suyeong-gu, Yeongdo-gu, Yeonje-gu. No new or lost priorities. This compares pooled 2022–2024 with 2025, not evidence that every individual year has identical membership.

Top five historical undercapture scores (2022–2024 / 2024 / 2025): Yeongdo-gu 0.8957/0.8653/0.8492; Saha-gu 0.8102/0.7744/0.7278; Gangseo-gu 0.8069/0.8091/0.8567; Yeonje-gu 0.7508/0.7816/0.7489; Seo-gu 0.7207/0.7432/0.7733.

Interpretation: descriptive temporal persistence of the constructed economic proxy, not a prospective untouched test, prediction of realized spending, or proof of economic injustice. Next evaluate frozen 2022–2024 priorities in ranking against continuous 2025 undercapture, comparing identical candidate sets with relevance-only and attraction-count baselines. Because binary group membership is identical, binary exposure alone cannot establish independent temporal validation. Preserve same 318 paired scenario keys, fixed lambda 0.8, top K 10, pool 50 and query-level aggregation. Historical attraction catalogue and route graph alignment and human relevance remain limitations.
