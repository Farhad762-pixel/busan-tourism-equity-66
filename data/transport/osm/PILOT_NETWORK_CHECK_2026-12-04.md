# Historical pedestrian data collection checkpoint — 2026-12-04

Pilot input: pilot_20250315.osm; SHA-256 168e4f545aecc7e0a150cc7e0548e236cea408f2930a4d6b7da15b70f07d5db6. Reopened original local file, checksum matches archived source. OSM contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright).

Direct request to https://overpass-api.de/api/status failed DNS resolution from analysis runtime (curl error 6). No new historical file obtained here. User browser already successfully ran body-only query. Next query pilot_metadata.overpassql repeats identical bbox and date, replacing out body with out meta. Reference: https://wiki.openstreetmap.org/wiki/Overpass_API/Overpass_QL . Verify element timestamps no later than requested date, compare IDs/tags/coordinates/node references with previous export; timestamps alone do not prove completeness or exact snapshot. Keep original meta export privately if contributor metadata present; archive only necessary metadata and licensed data. osm_base is server freshness, not historical snapshot date.

## Executed topology diagnostic
Run: python pilot_graph.py pilot_20250315.osm.
| candidate filter | ways | nodes incident to retained segments | undirected unique segments | connected components | largest component nodes | largest share |
|---|---:|---:|---:|---:|---:|---:|
| local_candidate | 814 | 3304 | 3431 | 88 | 1277 | 0.386501 |
| broader_candidate | 1104 | 4605 | 5254 | 7 | 4487 | 0.974376 |

Local candidate permits residential, service, living_street, unclassified, footway, path, pedestrian, steps, track. Broader additionally primary/secondary/tertiary and links and cycleway. Both exclude trunk/motorway classes and explicit blocked access under simplified rules; cut edges incident to tagged barrier nodes except no/entrance. This is exploratory undirected shared-node topology, includes full ways extending outside pilot bbox, does not imply walkable legal or safe access, and ignores directional foot restrictions, conditional access, sidewalk completeness and grade separation beyond shared-node topology. Conservative filter fragmentation is a warning, not evidence of poor real-world pedestrian connectivity. No walking times estimated.

## Next collection plan
Obtain timestamp-enabled pilot first. After verified, derive geographic query bounds from the full extracted 2025 local transit stop coordinates (including outside stops) and valid attraction points, with an explicit buffer; tile sequentially at common snapshot date, save query, bbox, file checksum and retrieval time for each tile. Deduplicate by node/way ID and check payload agreement across tiles, missing references, connected components, boundary coverage. Do not claim completed coverage until all tiles validated. For larger queries use raw data directly from API instead of rendering browser map. Respect public server limits and backoff on errors (https://dev.overpass-api.de/overpass-doc/en/preface/commons.html). No complete citywide download or updated accessibility matrix yet.
