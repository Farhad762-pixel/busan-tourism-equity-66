# Missing walking connection audit — 2026-12-04 KST

Executed audit_missing.py locally, SHA-256 02de84cee7256c5033e728a6533ddc12d485769f9c9a0ac48c52f9b0f6258290. Output missing_connection_audit.json SHA-256 bd36ae51ecf800fab38fde123ad385a1fd0ba817b6ae541486223420882b555f. Verified both graph matrices, node arrays, snap tables and egress tables against earlier recorded checksums. Original January 2025 OSM proxy and March 2025 KTDB unchanged. No KakaoMap values, screenshots or model tuning used. Permission for their research use pending.

Method: for each symmetric candidate graph compute connected components. Verify selected edge endpoints belong to same component, existing snap acceptance equals offset <=50m, and finite egress results have accepted endpoints in the same component and distance <=1500m. Partition all 8443 unique pre-existing eligible stop-attraction pairs into finite, both snaps rejected, attraction-only rejected, stop-only rejected, different components among accepted snaps, or same-component missing under search cap. Last category is a computational diagnosis under the existing bounded search, not evidence of real-world route length. No alternative snapping or network edits made. No independent route-accuracy claim.

| Pair classification | Conservative | Broader |
|---|---:|---:|
| finite | 2784 | 6555 |
| both snaps rejected | 207 | 4 |
| attraction snap rejected only | 1299 | 1116 |
| stop snap rejected only | 826 | 13 |
| different components | 2663 | 480 |
| same component missing under search cap | 664 | 275 |
| total | 8443 | 8443 |

Attraction-level partition of 200 district-consistent records (7 coordinate exceptions remain separate):
| Classification | Conservative | Broader |
|---|---:|---:|
| at least one finite modeled egress within 1500m | 125 | 151 |
| no alighting candidate within 800m geometric radius | 9 | 9 |
| attraction snap rejected, with candidates | 37 | 30 |
| all candidate stop snaps rejected | 2 | 0 |
| no same-component accepted candidate | 23 | 8 |
| same-component candidate but no finite modeled egress | 4 | 2 |

Attraction-level priority: finite > no candidate > attraction rejected > all stops rejected > no same-component candidate > same-component missing. Counts depend on original geometric prefilter, nearest-edge choice and thresholds, not observed accessibility. A district-consistent point is not necessarily a verified entrance. No new endpoint verified. Broader profile's connectivity is not proof of legal walkability.

Next: separately validate actual entrances from original public attraction/operator evidence; preserve original coordinates and seven exclusions, use versioned correction table with dated evidence and do not tune against frozen 24-route benchmark. Recompute timetable accessibility for both candidate profiles using the original connection distances and explicit official transfers as exploratory results, preserving missing cases and January/March distinction. Do not claim novelty or independent accuracy yet. No private stop-level data or provider results published. OSM data (c) OpenStreetMap contributors, ODbL 1.0. https://www.openstreetmap.org/copyright .
