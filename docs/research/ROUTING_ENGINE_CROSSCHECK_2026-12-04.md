# External pedestrian routing-engine cross-check — 2026-12-04 KST

Evidence: researcher-provided terminal screenshots of local Mac execution; not independently rerun in GitHub. Local files under ~/Desktop/Busan_OSM_2025/: route_validation_sample_20261204_203044.csv, independent_route_check.csv, curl_route_validation_20261204_204541.csv, route_accuracy_audit_20261204_205033.csv, route_accuracy_summary_20261204_205033.csv.

## Protocol
Stratified diagnostic sample: one case per origin (Busan, Haeundae, Seomyeon stations) and six model strata (four screened distance bands, review-required, unreachable), selected using pandas groupby sample random_state=42. 18 cases, not a representative random sample of all 621 pairs. Reference: FOSSGIS OSRM pedestrian endpoint, using original approximate station and attraction coordinates. HTTPS Python handshake failed; macOS curl succeeded with certificate verification enabled and two seconds between requests. All 18 responses returned Ok. Local model distances are from January 2025 OSM; external response collection in December 2026. Exact reference snapshot date not verified. Busan Station model uses provisional alternative snapped origin.

## Observed audit
Matched 18/18 by origin and attraction ID, one-to-one. Model status: 12 screened, 3 review-required, 3 unreachable. All 18 reference statuses Ok. 15 model distances available. For screened routes with all four endpoint snap distances <= threshold:

| Snap threshold | n | MAE (m) | RMSE (m) | MAPE (%) | Mean signed model-minus-reference error (m) |
|---|---:|---:|---:|---:|---:|
| 25 m | 0 | NA | NA | NA | NA |
| 50 m | 7 | 404.25 | 550.37 | 4.63 | -367.51 |
| 100 m | 12 | 364.77 | 518.69 | 4.42 | -283.10 |

MAPE denominator is external route distance. Three model-unreachable cases R06, R12, R18 had external routes. Their causes have not been resolved. Do not equate MAPE with overall accuracy or extrapolate discrepancy rates from this stratified sample. No independent physical access verification, historical ground truth, or citywide validation established. Shared OSM source means independent routing engine, not independent geographical data. Differences can arise from snapping, network filtering, data vintages, and routing profiles. Further compare distance-cap classifications and investigate discrepancies without tuning on this pilot then claiming independent validation.

This report includes only aggregate research results, not individual reference route responses or geometries. Check redistribution terms before releasing raw results. © OpenStreetMap contributors (https://www.openstreetmap.org/copyright). External routing provided by FOSSGIS (https://routing.openstreetmap.de/). Map corrections: https://www.openstreetmap.org/fixthemap.
