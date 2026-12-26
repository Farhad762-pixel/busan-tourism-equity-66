# Methods and results evidence crosswalk — 2026-12-26 (KST)

This dated addendum supersedes the earlier root README's accessibility and experiment-availability statements for the December experiments only. The old README, manuscript and November result tables remain historical records. The public release contains original authored computational code, a separate independent replay program, aggregate results and input hashes. No private district score tables, underlying card/visitor data, route distance tables, graph extracts, queries not already published, individual ranking lists, reviewer files or authentication details are included.

## 1. Distinguish the experiments

| ID | Analysis | Economic periods | Retrieval and sample | Evidence |
|---|---|---|---|---|
| A | Original citywide RQ3 exposure simulation (November) | 2024–2025 aggregated signal; no independent later target in this comparison | 48 development queries; 33 eligible (at least five positive TF-IDF matches); 288 recommendations per policy | [Public policy output](../../../experiments/equity/results/rq3_policy_summary.csv), [documented private-input rerun](../RQ3_REPRODUCTION_2026-11-13.md) |
| A-distance | Early geographic sensitivity | same original experiment family | Haversine straight-line caps by three origins; counts depend on origin/cap | [Public 15 km summary](../../../experiments/accessibility/results/accessibility_15km_summary.csv); archived summary, no rerun in this addendum |
| B | Strict V2 exploratory comparison (November 28) | 2022–2023 priorities, 2024–2025 target | 48 tuning queries; 36 previously inspected natural queries, 17 with supported results, 19 without; only 5 with at least five; 67 items per policy | [Exact rerun aggregate](results/november_strict_v2_summary.csv), [metadata](results/november_v2_replay_metadata.json) |
| C | December historical-priority development comparison and constrained ceiling | 2022–2024 signal, 2025 target | 48 recorded search inputs, 31 eligible distinct searches, 318 eligible query-origin-cap combinations, 29 policy settings (9,222 evaluations) | [Model summary](results/december_development_model_summary.csv), [ceiling summary](results/december_constrained_ceiling_summary.csv), [independent replay log](results/network_replay_2026-12-26.txt) |
| D | December additional-query evaluation | same as C | 48 AI-authored queries, 720 planned scenarios, 102 eligible scenarios covering 10 queries; five policies, 510 evaluations | [Model summary](results/december_additional_query_summary.csv), [paired bootstrap](results/december_additional_query_bootstrap.csv); same replay log |

A, B and C/D are not interchangeable datasets, scores or evaluation periods. C and D use a conditional rank-discounted mean of 2025 shortfalls; B uses its separate V2 hybrid retrieval and later-period weighted exposure aggregation. The near-tie at 0.4420 vs 0.4419 belongs to B, not the December additional-query test. Do not label B or the development queries of C as held-out. D uses previously frozen additional queries and fixed settings, but is conditional on very low retrieval coverage; semantic independence and human utility are not established.

## 2. Walking-network distinction and limitation

The November Haversine summaries are straight-line distances; they are not the origin of the December screening ceiling. Original December scripts load walking_distances_jan2025.csv and busan_station_alternative_routes.csv. They filter status == screened and use finite network_distance_m rather than Haversine, then apply caps of 5, 10, 15, 25 km or no cap. Relevance-positive candidates are sorted stably, truncated to the top 50, and at least five are required. List size is min(10, pool size).

The supplied distance tables show the original Busan Station origin produced 207 unreachable statuses. Its replacement is labeled unverified_alternative_origin. For each of the three retained modeled origins, 177 attractions are screened, 21 unreachable and nine review_required. These are model statuses, not proof of physical inaccessibility. The derived results use the supplied January 2025 modeled pedestrian-network distance tables. The replay recalculates all downstream ranking and screening from these tables; it does not rebuild the street graph or independently validate physical walking routes. The exact station-to-attraction route-generation script/graph artifact used to make the tables was not established from the recovered archive. Separate OSM graph-building and transit-egress pilot code exists, but must not be substituted as proof of the exact station-route generator. Obtain that exact script and the graph version/input manifest before claiming end-to-end network reproducibility. OpenStreetMap contributors attribution: https://www.openstreetmap.org/copyright. No graph or third-party route data are newly distributed here.

Suggested wording: "We used modeled pedestrian-network distances from three station-area origins, including an unverified alternative network point near Busan Station. We treat these as computational eligibility estimates, not verified entrance-to-entrance walking routes or observed travel times."

## 3. Numerical traceability

- A: 56.4063% to 70.1443% exposure; retained TF-IDF 99.0600%; Gini 0.326343 to 0.298256. See the original public policy table and November rerun record.
- B: economic 0.4419692448 vs attraction-count 0.4418710498, difference 0.0000981949; paired 95% bootstrap interval crosses zero. Separate tuned strengths 0.65 vs 1.95; not the 0.8 comparison. The original V2 evaluator was rerun on all three matching private input hashes on 2026-12-26; all four policy rows matched to absolute tolerance 1e-10.
- C: economic at 0.8 = 0.4234114267; geographic (inverse attraction count) at 0.8 = 0.3722407313. Difference 0.0511706955. The script averages conditions within each query then weights queries equally. Stronger baseline settings were explored on this development set, so the fixed-weight comparison is exploratory. No retuning on D.
- C ceiling: 0.6010130551 (positive text matches only), 0.5414269691 (network screening), 0.4895542702 (distance cap), 0.4895542702 (50-candidate truncation). Network plus cap loss 0.1114587849. Remaining gap 0.0661428435 = post-screening ceiling minus actual economic rule. Each stage fixes list length and minimum summed TF-IDF similarity of the actual economic list. It optimizes selection **and ordering** from each eligible pool using 2025 hindsight; it is an upper bound, not achievable future improvement guaranteed by the policy. The cutoff result applies only to these scenarios and constraints.
- D: economic 0.4432544764 vs geographic 0.3833332920; use separately and alongside 10/48 query coverage. Excluding the unverified Busan Station origin changes C to 0.4090114374 vs 0.3601177713 and D to 0.4269929617 vs 0.3679382855. These sensitivity results are post hoc.

## 4. Reproduction status and instructions

The 2026-12-26 replay recomputed 9,222 C policy evaluations, 510 D policy evaluations and four ceilings for all 318 C scenarios using the original supplied private route tables, catalog, queries and temporal signals. All nine input fingerprints matched. Policy metric errors were less than 1e-9, all 318 ceiling rows matched to 1e-8, 510 D attraction-ID lists and 720 coverage records matched exactly. This is a ranking/ceiling rerun conditional on supplied distances and shortfall inputs, not a rerun of raw route generation. The November B evaluator also reran against its matching private database and query hashes. Python 3.12, pandas 2.2.3, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0.

For C/D, privately extract the researcher's Busan_Research_Review.zip into a fresh directory (for example an ignored work/ subdirectory), retaining the exact experiment subdirectory names. Add the original two route CSVs from Busan_Routing_Review.zip; copy the public catalog as busan_attractions.csv and the two approved private tables teos_primary_2024_2025.csv and rq2_benchmark_query_quality.csv from the research archive. Copy [replay_network_rankings.py](code/replay_network_rankings.py) into that private working directory, then run:

    python replay_network_rankings.py

The script verifies fingerprints against the original input_fingerprints.csv, then independently calculates the rankings and ceiling using dynamic programming. See [sanitized input fingerprints](results/network_input_sha256.csv). The historical Python files in code/original_* are retained for method inspection; they assume the author's original local paths and are not standalone public commands. Use the separate replay for independent verification.

For B, use [original evaluator](code/v2/Scripts/evaluate_v2_economics.py) with the companion [hybrid retriever](code/v2/retrieval_v2/src/hybrid_search.py) from this addendum. Keep the exact private combined JSON and two query CSVs outside Git, and run from a private working directory:

    python /path/to/code/v2/Scripts/evaluate_v2_economics.py --database /private/busan_research_database.json --development /private/development_queries_48.csv --natural /private/natural_queries_36_ALREADY_USED.csv --output /private/new_v2_run

Compare the aggregate CSV to the published summary. The evaluator also produces private blinded-rating materials and researcher keys; do not publish them. The three input checksums appear in the V2 metadata. See the separate [raw Data Lab verification](../datalab-audit/README.md) for source provenance and private-input verification. A prior November rerun is documented for A; the Haversine A-distance summaries are archival and not independently replayed here.

## 5. Research question numbering crosswalk

The earlier three-question README treated economic mismatch, baseline visibility and economic reranking as RQ1/RQ2/RQ3. The later five-question outline additionally separated stability and feasibility. The current paper has two narrower research questions:

| Earlier question | Role in current paper |
|---|---|
| Original RQ1: district visitor/spending mismatch | Descriptive data analysis and definition of undercapture; supports current RQ1 |
| Original RQ2: text baseline visibility | Baseline/descriptive results; supports current RQ1 |
| Original RQ3: economic reranking | Current RQ1: later-period targeting versus attraction-count comparator |
| Expanded RQ4: stability | Current RQ1: historical-to-later-year evaluation; separate economic stability diagnostic if reported |
| Expanded RQ5: feasibility | Current RQ2: conditional targeting ceiling and screening losses |

The two current questions do not promise demonstrated redistribution, tourist visits, human satisfaction or commercial-platform causality.

## 6. Methods and Results organization

Methods: Data and undercapture definition; A original citywide and early distance sensitivity; B stricter hybrid retrieval; C later-year network-screened design and relevance-constrained retrospective ceiling; D frozen additional-query evaluation. Results: use those same experiment labels, report eligible denominators and the metric definition with every number. Do not pool the scores from B and C/D or conflate the older 33 eligible queries with the 31 eligible development searches. Report the low coverage and unverified route origin as limitations.
