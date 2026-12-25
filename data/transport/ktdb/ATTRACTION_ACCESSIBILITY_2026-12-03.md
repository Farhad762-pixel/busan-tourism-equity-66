# Attraction–transport accessibility audit — 2026-12-03 KST

## Sources and reproducibility
- Catalog: data/processed/busan_attractions.csv (Git blob 28e41f888554ecac5178f3da7ea79b31e3e91e79); raw data/raw/busan_attractions_raw_full.json (blob 3d86ad46f01a1cec1c34d27f8d776ca99e939e0d). All 207 IDs unique; source and cleaned coordinates, labels, and titles agree. Computation used the four-column projection of these matched source records, verified by checksum during transfer.
- 2025_busan_local_gtfs.zip; SHA-256 c7b8f7329d7a809723605c5ad3d450c0ada890226a9d34419ef4c277332d4562. March 2025 weekday snapshot; 2024 boundaries used as proxy.
- Run `python data/transport/ktdb/match_accessibility.py data/processed/busan_attractions.csv ARCHIVE_ROOT FEED.zip OUTPUT_DIR`. Dependencies and private archive layout are described in extraction/routing code. Keep raw KTDB archives private pending permission.
- Committed CSVs, Python and JSON were checked against local Git blob hashes. Full matrix: 16,767 rows, Git blob e4176477256a2cab5011a499bd168e45e8633180. Summary: efe6eeeac14230bc2378322e99eae514a08c77e7; coordinate audit: e7de7374b83775d9cfc8c8434b159067d5b65c10; code: 916937340392e2f4a7f4211da9da93ef60b67e6d; validation: 55a7edb5c9c557b0947d2882ace84d56719d0a5c.

## Coordinate audit
200 records match the stated district polygon; 5 match a different district and 2 intersect none. All seven are retained in audit and matrix, but excluded from time estimation pending review. Polygon agreement establishes spatial consistency, not attraction entrance accuracy.

| UC_SEQ | Catalog district | Polygon result | Source description / address evidence |
|---|---|---|---|
| 348 | Haeundae | Outside | Cheongsapo and Mipo ports; two locations |
| 369 | Yeongdo | Outside | Yeongdodaegyo Bridge; bridge point may fall outside land polygon |
| 370 | Jung | Seo | Jungang Park and Democracy Park; source includes both Seo and Jung addresses |
| 371 | Nam | Busanjin | Hwangnyeongsan viewing lounge; source address says Nam |
| 2067 | Jung | Busanjin | National Gugak Center experience hall; source address says Busanjin |
| 2202 | Jung | Dong | Ibagu Camp; source address says Dong |
| 2275 | Jung | Gangseo | Jungsado village; source address says Gangseo |

No automatic relabeling, snapping, or coordinate correction. Independently verify individual locations/entrances before revising economic-district assignment, particularly the three explicit address conflicts.

## Design and estimates
Nine station-platform anchors (names confirmed against stop_name: Busan, Seomyeon L1, Haeundae, Gwangan, Dadaepo Beach, Osiria, Gijang, Sasang L2, Gimhae Airport LRT), 09:00/12:00/17:00, 207 catalog records and three final straight-line radii (300/500/800 m). Model starts at exact platform ready to board; route_busan.py uses 300 m geometric transfer links, 120 s boarding buffer, published directed rail transfer times, and one walking edge after alighting. Final egress to catalog point = ceil(projected distance * 1.3 / 1.2 m/s). Only stops with an allowed alighting connection are eligible; minimize arrival plus egress across candidates. No real pedestrian network, first-mile access to platform, stairs, street barriers, fares or live reliability. Not a sample of observed tourists.

| Egress radius | Geographically near allowed alighting stop (all) | District-consistent and near stop | Finite cases / 5,589 | Median finite seconds |
|---:|---:|---:|---:|---:|
| 300 | 160 | 155 | 4185 | 3354 |
| 500 | 182 | 176 | 4752 | 3359 |
| 800 | 198 | 191 | 5130 | 3366 |

At 500 m, 176 records reachable in all 27 scenarios; 31 blank in all scenarios (7 coordinate exceptions, 24 no eligible stop within radius). No partial-coverage records. Median nearest alighting distance across all 207 points = 160.6273 m, max 1958.1980 m. Across all radii, 14,067 finite cases and 2,700 blanks. Missing times are unknown/outside modeled scope, not infinite real journey time. Coverage differences change composition; compare matched cases instead of interpreting unconditional medians as radius effects. Among 4,185 cases finite at all radii, median seconds 3354/3259/3189 respectively, 1370 improved 300→500 and 965 improved 500→800. All matched monotonicity checks pass.

## Internal validation
Independent round-based trip relaxation agreed exactly with departure-sorted connection scan at all 10,411 network stop labels for all 27 anchor/time scenarios (281,097 comparisons; 0 mismatches). Converged in 6–8 rounds. This verifies algorithm agreement under shared modeling assumptions, not external travel-time accuracy.

## Next gate before integrated ranking
Resolve or explicitly exclude the seven coordinate exceptions, check actual site entrances and multi-site records, obtain pedestrian path and independent journey evidence, define realistic origin/time distribution and missing-data policy, then freeze the candidate universe and evaluate all ranking policies at matched relevance and accessibility budgets. Do not interpret missing results as inaccessible places, geometric distances as measured walks, or estimated minutes as actual tourist behavior. Do not claim external validation or improved spending. The 500 m radius, 300 m transfer radius, weekday times and station origins are exploratory analyst choices; evaluate sensitivity. No changes to main. The preliminary matrix is a valid input for a clearly labeled simulation only.
