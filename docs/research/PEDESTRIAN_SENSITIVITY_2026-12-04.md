# Preliminary pedestrian accessibility and economic-equity sensitivity audit — 2026-12-04 KST

## Evidence status

This report records local terminal results supplied by the researcher on 4 December 2026. The underlying local pedestrian edge and route files were not transferred to GitHub or independently rerun in this checkout. This is a preliminary January 2025 network experiment, not a validated March 2025 network or an independent navigation benchmark.

## Source and graph construction

- Geofabrik South Korea PBF: south-korea-250101.osm.pbf; 222.92 MiB; replication sequence 3813; timestamp 2025-01-01 21:21 UTC.
- Pyosmium 4.3.2 in a separate local virtual environment.
- Preliminary bounding rectangle: longitude 128.70–129.35, latitude 34.95–35.45; not the official city boundary.
- 64,113 highway ways inspected; 57,937 selected ways; 426,028 nodes; 458,509 segments; summed segment length 13,214.44 km.
- Allowed highway classes: residential, service, footway, path, pedestrian, living_street, steps, track, unclassified, secondary, tertiary, secondary_link, tertiary_link. Conservative tag filters exclude nonpermitted foot/access, motorroad, area ways, conditional access and nontrivial oneway:foot. Some legal connections may be excluded, including primary roads; untagged access is not proof of legality. Node barriers conservatively filtered. Both endpoints must lie inside the rectangle; graph undirected; lengths computed from spherical great-circle distances of adjacent OSM nodes.
- First extraction failed because Pyosmium way-node lists do not support slicing; converting to a normal list fixed it. Use the v2 edge file, not the incomplete initial output.
- Connectivity audit: 0 invalid edges, 617 components. Largest: 286,206 nodes (67.18%); second: 118,629 nodes. The graph is not universally connected.

## Attraction snapping and origin routing

207 attraction records; all matched within 500 m of a candidate node. 162 within 50 m, 196 within 100 m, 206 within 250 m. 186 matched to largest component. Of 30 flagged attractions, 19 failed component criterion only, 9 distance criterion only, 2 both; 177 passed both. Alternative-node proximity review found 6 of these 30 within 100 m of main-component nodes, but no candidate was physically validated or adopted. Never create artificial links across barriers/water.

Original approximate station origins preserved from prior experiment. Busan Station initially snapped 59.35 m away to a four-node component, yielding zero reachable attractions. An alternative node 72.60 m away in largest component (OSM ID 11068678418) was tested separately, not physically verified. Seomyeon and Haeundae original snap distances 3.88 m and 29.03 m. Dijkstra shortest undirected graph distance excludes the straight-line snapping offsets. In the scenario using alternative Busan origin, each origin reaches 186 attractions, 177 screened, 9 requiring distance review, 21 unreachable. 621 pair records; 558 reachable, 531 screened; zero duplicate, missing or unexpected pairs. A lower-bound plausibility check on reachable pairs (graph distance + both snapping offsets + 5 m tolerance >= coordinate-to-coordinate great-circle distance) reported zero issues; this is not independent route validation.

| Origin | Screened routes | Median km | Within 2 km | Within 5 km | Within 10 km |
|---|---:|---:|---:|---:|---:|
| Busan (alternative origin) | 177 | 8.58 | 17 | 58 | 98 |
| Seomyeon | 177 | 8.46 | 10 | 30 | 112 |
| Haeundae | 177 | 14.65 | 3 | 17 | 43 |

## Economic screening disparity

Groups defined by district-level economic_undercapture > 0 (123 attractions in 11 districts) versus == 0 (84 in five districts), based on the recovered 2024–2025 TEOS inputs. Attraction-weighted coverage, not population-weighted or district-weighted. Gap = other group coverage minus undercapture group coverage in percentage points. Threshold measures straight-line distance to a matched network node, not maximum walking route length.

| Threshold m | Main need % | Main other % | Main gap pp | All need % | All other % | All gap pp |
|---:|---:|---:|---:|---:|---:|---:|
| 50 | 67.48 | 75.00 | 7.52 | 79.67 | 76.19 | -3.48 |
| 100 | 78.86 | 95.24 | 16.38 | 92.68 | 97.62 | 4.94 |
| 150 | 81.30 | 96.43 | 15.13 | 95.93 | 98.81 | 2.87 |
| 250 | 83.74 | 97.62 | 13.88 | 99.19 | 100.00 | 0.81 |
| 500 | 84.55 | 97.62 | 13.07 | 100.00 | 100.00 | 0.00 |

At 100 m on main component: 97/123 vs 80/84, total 177/207. Gangseo-gu 0/9, undercapture ~0.837; several attractions snap closely to other components. Saha 7/11; Geumjeong 9/13; Seo 16/16. This shows a descriptive screening disparity conditional on this graph and selected origins. All-components proximity is not station reachability; it must not be substituted as routing evidence. The disparity may reflect graph filtering, geometry, real geography, origin choice and catalog coverage. It does not prove real-world transport discrimination, spending effects, or literature novelty.

## Local artifacts to preserve privately

Under ~/Desktop/Busan_OSM_2025/:
- south-korea-250101.osm.pbf
- pedestrian_edges_jan2025_v2.csv
- attraction_network_snapping.csv
- attractions_requiring_review.csv
- alternative_connection_review.csv
- walking_distances_jan2025.csv (includes original failed Busan origin)
- busan_station_alternative_routes.csv (separate sensitivity scenario)

The earlier desktop backup predates these generated outputs; create a new private backup. Do not upload local raw data or credentials. OSM attribution and ODbL obligations apply; other source permissions still require review.

## Reproduce sensitivity locally (read-only)

```python
import csv
from pathlib import Path
def load(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))
rows = load(Path.home() / "Desktop/Busan_OSM_2025/attraction_network_snapping.csv")
teos = load("results/tables/teos_primary_2024_2025.csv")
need = {r["district"]: float(r["economic_undercapture"]) for r in teos}
groups = [[r for r in rows if need[r["district"]] > 0],
          [r for r in rows if need[r["district"]] == 0]]
assert [len(g) for g in groups] == [123, 84]
for main in (True, False):
    for limit in (50, 100, 150, 250, 500):
        a, b = [100 * sum(bool(r["snap_distance_m"])
                 and float(r["snap_distance_m"]) <= limit
                 and (not main or r["largest_component"] == "True")
                 for r in g) / len(g) for g in groups]
        print(main, limit, round(a, 2), round(b, 2), round(b-a, 2))
```

This snippet reproduces the local sensitivity calculation conditional on the saved inputs; it is not a consolidated graph-construction pipeline and was not executed here.

## Next gates

- District leave-one-out and equal-district-weight sensitivity; audit Gangseo's component separation, excluded road classes and bridges without forcing connectivity.
- Verify entrance locations, date alignment, official boundaries, and independent route evidence; treat January as a proxy until justified.
- Test accessibility gating versus relevance-only, geographic and economic re-ranking with common candidates and independent human relevance judgments; report missing/unreachable cases and uncertainty. Do not claim economic superiority based on this screening audit.
- Verify literature gap and source permissions; preserve reproducible scripts and data privately.
