# Preliminary paired recommendation experiment — 2026-12-04 KST

## Evidence and scope
Observed local terminal screenshots from December 4, 2026, not independent execution or GitHub CI. Local result directory: ~/Desktop/Busan_OSM_2025/comparison_20261204_193422/. The economic and network inputs and individual recommendation rows remain private. No new source data are published here.

33 previously selected TF-IDF benchmark queries, 207 catalog attractions, 16 districts, 3 approximate station origins, 5 distance limits. 495 query-origin-cap scenarios, 318 jointly eligible scenarios, 1,908 policy evaluations (six per eligible scenario). These are repeated conditions on 33 queries, not 318 independent queries or human subjects.

## Methods
- Original six text fields: main_title, subtitle, place, district, address, transport_info; TfidfVectorizer(stop_words="english"), cosine similarity, stable descending relevance order. Positive scores only.
- Three policies: relevance-only; attraction-count geographic proxy, bonus = 1 - district attraction count / maximum district attraction count; economic, bonus = district economic_undercapture. For both bonus policies score = relevance * (1 + 0.8 * bonus).
- Two accessibility modes: Haversine coordinate distances vs January 2025 undirected pedestrian graph distances for screened routes only. Busan Station uses an unverified alternative origin; original failure is retained locally. Graph distances omit snapping offsets. No cap in the network mode still excludes unscreened/unreachable routes.
- Caps: 5, 10, 15, 25 km, no cap. Filter before truncating candidate pool to 50; require at least 5 candidates in each mode; shared list length = min(10, size of both pools). Policies share the pool within each mode, but pools may differ between modes.
- Exposure = 100 * rank-weighted share of recommendations in districts with positive economic undercapture, with weights 1/log2(rank+1), averaged over eligible scenarios. Retention = mean per-scenario ratio of economic to relevance-only mean cosine similarity, expressed as percent. This is not user satisfaction or spending.
- Wins/ties/losses compare exposure, economic vs geographic, tolerance 1e-8.

| Distance cap | Paired scenarios (of 99) | Exposure gain vs relevance (pp) | Exposure gain vs geographic (pp) | Mean TF-IDF retention (%) |
|---|---:|---:|---:|---:|
| 5 km | 17 | 8.515 | 4.488 | 99.446 |
| 10 km | 47 | 8.148 | 4.382 | 99.512 |
| 15 km | 68 | 9.825 | 5.710 | 99.450 |
| 25 km | 93 | 12.414 | 7.190 | 99.407 |
| No cap | 93 | 13.663 | 7.141 | 99.281 |

Network-mode economic vs geographic exposure: 231 wins, 83 ties, 4 losses out of 318 paired scenarios. This is 72.64% wins, 26.10% ties, 1.26% losses, not an independent-sample success probability. Average gains positive at all five caps, with different eligible query mixes across caps. Exposure is aligned with the economic objective, so this does not establish overall superiority. The comparison is against this particular attraction-count proxy, not every geographic fairness method.

## Additional screening sensitivity (observed earlier on same date)
- Original main-component 100 m gap: 16.38 percentage points. All 16 district leave-one-out gaps positive; range 10.15–19.54 pp; without Gangseo 10.15 pp. These are descriptive robustness checks, not independent replications.
- Candidate connecting-way audit reported 166 mapped ways touching the original largest component and at least one other component. Not all are pedestrian-permitted.
- Controlled addition of explicitly pedestrian-permitted primary/primary_link ways: 21 ways, 273 segments; main component grew from 286,206 to 286,537 nodes; original attraction-node matches held fixed. Eligible attractions stayed 177; undercapture group 78.86%, other 95.24%, gap 16.38 pp; Gangseo 0/9. This does not rule out other network-construction artifacts, and routes were not recomputed on this expanded graph.

## Local result files
query_coverage.csv, query_metrics.csv, recommendations.csv, model_comparison.csv, paired_network_effects.csv. Preserve these and original graph inputs in an updated private backup. Existing PR #15 records preliminary graph construction; PR #14 records economic recovery. No raw inputs or row-level outputs included in this report.

## Next evaluation gates
1. Preserve local files and exact scripts/versions. Check dataset license before redistribution.
2. Independent blinded human relevance ratings, held-out queries, and query-level uncertainty (cluster repeated origin/cap conditions by query; no naive 318-independent-sample test). Avoid tuning to the test ratings.
3. Independent entrance and route verification; January vs March temporal alignment; selection bias and alternative origins; route length and relevance/equity trade-offs. No verified physical access is implied.
4. Compare against a stronger geographic baseline, report noneligible queries, district exposure distribution and limitations. Literature review must establish novelty independently. No actual spending effect, real-world tourism redistribution or causal claim is supported.
