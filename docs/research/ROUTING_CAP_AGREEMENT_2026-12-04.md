# Distance-cap agreement audit — 2026-12-04 KST

Evidence: researcher-provided terminal screenshot; not independently rerun on repository. Uses local route_accuracy_audit_20261204_205033.csv and the previously documented 18-case stratified routing-engine cross-check.

For the 12 screened cases with external status Ok, compare model network_distance_m <= cap * 1000 against external independent_distance_m <= cap * 1000.

| Cap | Agreement | Disagreement |
|---|---:|---:|
| 5 km | 11/12 | 1 |
| 10 km | 12/12 | 0 |
| 15 km | 12/12 | 0 |
| 25 km | 12/12 | 0 |

47/48 repeated classifications agree (97.92%); these are not independent observations. The analysis excludes three review-required cases and three model-unreachable cases; it does not validate citywide eligibility or ranking stability. The three model-unreachable cases had external routes and model destination snapping under 12 m, suggesting connectivity, filtering, endpoint or data-vintage effects remain plausible; no cause established. Busan Station alternative origin remains provisional. The current OSRM reference and historical January 2025 graph share OSM data and differ in vintage and routing profile. This is a pilot external engine cross-check, not historical ground truth or independent geographic validation. Distance caps are modelling choices, not verified tourist walking preferences. No external individual route responses or human survey records included. © OpenStreetMap contributors (https://www.openstreetmap.org/copyright); external routing by FOSSGIS (https://routing.openstreetmap.de/).
