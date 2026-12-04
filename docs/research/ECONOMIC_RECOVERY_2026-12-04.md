# Economic data recovery and validation — 2026-12-04 (KST)

## Evidence status
This checkpoint records user-supplied terminal screenshots from the local checkout on 4 December 2026. The underlying private files have not been transferred to or independently executed in the GitHub checkout. Counts below are observed local results, not GitHub CI results.

| Check | Observed result |
|---|---|
| Visitor ZIP archives readable and content matched extracted CSV | 64/64 |
| Spending ZIP archives readable and content matched extracted CSV | 64/64 |
| Referenced source CSV names located and content matched panels | 128/128 |
| Different-content copies of referenced CSVs | 0 |
| Visitor panel to master values | 768/768 |
| Spending panel to master values | 768/768 |
| Master district-month coverage, January 2022–December 2025 | 768/768; 16 districts, 48 months; no duplicate, missing or unexpected keys |
| 2024–2025 visitor and spending aggregates vs TEOS | 16/16 each |
| Attraction IDs | 207 unique out of 207; no blank coordinates |
| District attraction counts vs TEOS | 16/16 |
| Six reconstructed TEOS calculation checks | 96/96 |
| Formula plus aggregate and attraction-count comparisons | 144/144 (not independent statistical tests) |
| Local checksum manifest | 262 files fingerprinted |

The local report and manifest were saved successfully under `~/Busan_Research_Evidence/` in a timestamped directory. These are fingerprints and a report, not copies of the datasets. Back up the actual files separately. No raw economic values or private files are included in this checkpoint.

## Local file inventory (relative to repository root)
- `data/raw/direct_datalab/foreign_visitors/` and `foreign_spending/`: 64 ZIP files each.
- `data/raw/direct_datalab/extracted/foreign_visitors/` and `foreign_spending/`: corresponding extracted CSVs.
- `data/processed/foreign_visitors_panel_2022_2025.csv`
- `data/processed/foreign_spending_panel_2022_2025.csv`
- `data/processed/busan_foreign_tourism_master_2022_2025.csv` and its derived variant.
- `data/processed/busan_attractions.csv`
- `results/tables/teos_primary_2024_2025.csv` and existing sensitivity, robustness, stability tables (located, not independently reproduced).
- Local historical checkpoint folders and collection scripts were located; retain them.

The source tracker `data/raw/docs/docs/data_sources.md` names Korea Tourism Data Lab for visitor/spending data and Busan Metropolitan City Open Data for attractions, but still says "Not collected". It is stale and does not establish original filter settings, collection timestamps, exact dataset identifiers or reuse permission. Do not conflate this recovered economic panel with the separately documented KTO demand-index collection.

## Reconstructed formulas
For each district, using 2024–2025 sums of monthly values:
- visitor_share = district visitor count / sum of district counts
- spending_share = district spending / sum of district spending
- benefit_capture_ratio = spending_share / visitor_share
- economic_undercapture = max(0, 1 - benefit_capture_ratio)
- tourism_supply_readiness = average ascending rank of official attraction count / 16 (ties averaged)
- teos_v1 = sqrt(economic_undercapture * tourism_supply_readiness)

All six calculations matched the saved scores for all 16 districts within the reported tolerance (relative and absolute 1e-9). Attraction counts, not measured business capacity, are the supply proxy. Visitor sums are not necessarily distinct people; spending is a proxy, not proof of local business revenue. The accessibility experiment uses economic undercapture directly; full TEOS and undercapture must be treated as different policies.

## Transport evidence
A South Korea OSM PBF named `south-korea-250101.osm.pbf` was downloaded locally to `~/Desktop/Busan_OSM_2025/` (terminal reported 222 MB). The filename indicates a January 2025 snapshot, not March 2025. PBF integrity, historical alignment, pedestrian graph construction and coordinate accuracy remain unverified. It is not included here.

## Reproduce locally
From the repository root, run `python3 scripts/verify_recovered_economic_data.py` with the private files in place. This new consolidated script is provided for future reruns; it has not been executed against the user's private files or validated in CI. It does not download or write data.

## Remaining gates
1. Document source provenance, dataset definitions, filter settings, license and redistribution permissions. Keep private files and credentials out of public Git.
2. Preserve the actual economic inputs, OSM PBF and checksum manifest on a private backup; a public documentation commit cannot restore absent raw data.
3. Resolve historical pedestrian network date and boundary alignment; verify coordinates and route evidence.
4. Complete independent human relevance evaluation and held-out comparison with relevance-only, geographic/attraction-count and economic policies.
5. Report uncertainty, trade-offs and limitations; no superiority, actual spending increase, or causal effect is established.

Do not repeat the economic downloads solely because the public repository lacks the private data, if the local originals and backup remain available.
