# March 2025 Busan routing prototype — 2026-12-03 KST

Input: verified 2025_busan_local_gtfs.zip, SHA-256 c7b8f7329d7a809723605c5ad3d450c0ada890226a9d34419ef4c277332d4562. Local bus and urban/light rail; 10,411 stop IDs, 370 route IDs, 20,976 trips, 1,473,331 directed adjacent timetable connections. All 22 directed transfer records have type 2. Extract includes external stops on retained trips. Run: python route_busan.py 2025_busan_local_gtfs.zip OUTPUT_DIR (numpy, pandas, scipy, pyproj, numba). Raw source and detailed stop tables not committed pending reuse permissions.

Method: departure-sorted connection scan with on-board trip state, pickup/drop-off restrictions, separate boarding-ready and physical-arrival labels. Initial origin is an exact platform, ready to board at requested time. Same-stop transfer buffer 120 s. Candidate cross-stop links from projected Euclidean distances (EPSG:5179) with radius 300 m; time = ceil(distance * 1.3 / 1.2 m/s) + 120 s. Published directed rail minimum transfer times override geometric estimates, plus 120 s. One walking edge per transfer after alighting; no walking-only chains, initial or final walking, or itinerary trace. These are provisional modeling choices, not empirically measured walking/transfer times. Road barriers, stairs, fares, service disruption and date-specific operation are not modeled.

Nine selected station-platform anchors; 72 ordered non-self pairs at each of 09:00, 12:00, 17:00 KST; 216 cases per radius, 648 estimates total. This is an exploratory technical benchmark, not held-out attraction relevance or travel-time ground truth.

| Geographic radius (m) | Directed edges incl. self | Reachable / tested | Median seconds | Min seconds | Max seconds |
|---:|---:|---:|---:|---:|---:|
| 0 (published transfers retained) | 10433 | 216/216 | 3070 | 450 | 7770 |
| 300 | 109247 | 216/216 | 2937.5 | 450 | 7770 |
| 500 | 238443 | 216/216 | 2937.5 | 450 | 7770 |

Monotonicity check passed for each matched case: expanding radius never increased modeled arrival time. Synthetic assertions passed for riding through prohibited boarding, prohibited alighting, missed departure, valid/invalid timed transfer. Feed ZIP integrity, strictly positive inter-stop travel durations, contiguous trip blocks, strictly increasing sequence and nonnegative within-stop dwell checks passed. This is internal consistency, not external validation. 500 m radius having the same median does not establish equality of individual routes.

From Busan Station subway platform at 09:00 with 300 m radius: Seomyeon L1 705 s; Sasang L2 1900 s; Gwangan 2020 s; Dadaepo Beach station 2400 s; Haeundae station 2745 s; Gimhae Airport LRT 2767 s; Osiria 3120 s; Gijang 3450 s. Not attraction entrances.

Next: independent journey/algorithm reference checks, itinerary traces, real pedestrian-network transfer/access/egress links, attraction coordinate and identity audit, a defined origin/departure-time design; then attraction accessibility matrix. Extend to earlier years only after verifying their transfer spreadsheets and service assumptions. No public transport convenience or economic benefit claim is yet supported for the final recommender. Do not treat these simulated results as observed journeys.
