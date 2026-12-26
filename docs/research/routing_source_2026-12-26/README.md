# Recovered original station-to-attraction routing code — 26 December 2026

This dated supplement to the [methods/results evidence](../evidence_2026-12-26/README.md) resolves the earlier missing station-routing source-code issue, but does not claim that raw graph construction has been independently rerun.

## Provenance and scope

The researcher supplied a selected excerpt of the Mac zsh history after locating the December 4 calculations. Six complete Python heredoc bodies were recovered from the excerpt by removing the shell history's trailing continuation backslash per physical line. All six parse as Python. The recovered code is preserved in original/; no unrelated shell history, provider data, graph, detailed route tables, credentials, or reviewer files are included. The original local directory assumptions remain in those scripts. The source excerpt began and ended mid-command; incomplete snippets were not reconstructed. The complete relevant version is the v2 edge-generation code, not the earlier partial attempt.

The three origin coordinates in replay.py were recovered from the ORIGINS literal in two matching copies of the original accessibility experiment in the researcher's private archive. The coordinates are approximate station-area points, not verified entrances.

## Actual calculation

1. [Build edges v2](original/build_edges_v2.py): reads the historical south-korea-250101.osm.pbf with pyosmium; selects the Busan bounding box and allowed highway classes (including selected secondary/tertiary roads), drops specified restricted/conditional access, barriers and one-way-foot tags, and creates positive-length segments between consecutive accepted nodes. Segment length is computed using the Haversine formula. This is a simplified OSM pedestrian-candidate graph, not a comprehensive pedestrian-access router.
2. [Connectivity audit](original/connectivity_audit.py): union-find on the generated undirected edges.
3. [Attraction snapping](original/snap_attractions.py): finds nearest available graph nodes in a local coordinate grid, within 1,000 m; records offset, component and largest-component membership. This is node snapping rather than entrance validation.
4. [Station distances](original/station_distances.py): snap each of the three station-area coordinates to the nearest node, build an undirected weighted adjacency list and use heap-based Dijkstra shortest path. The recorded network distance is the sum of graph edge lengths; it excludes off-network station and attraction snap offsets. No finite path gives unreachable; either endpoint offset above 100 m gives review_required; otherwise screened.
5. [Station diagnosis](original/diagnose_station.py): compare the original nearest Busan Station node with the nearest node in the largest connected component.
6. [Alternative station](original/alternative_station.py): recalculate from the fixed OSM node 11068678418, with the archived 72.6 m origin offset and scenario explicitly labeled unverified_alternative_origin. This is the alternative origin used in the later ranking analysis. It is not an independently validated station entrance or pedestrian connection.

The code confirms December network distances were graph shortest-path lengths, not origin-to-attraction straight-line distances. The November geographic sensitivity experiment used straight-line Haversine distances instead. The use of Haversine to weight individual graph segments in December does not turn their sum into a straight-line origin-to-attraction distance.

Data attribution: OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright. The source PBF is not rehosted here.

## Safe private replay

Python 3.11+ is required for the wrapper (hashlib.file_digest). Use a new ignored/private output directory. The wrapper uses the original scripts in a separate temporary-style local directory layout and refuses an existing output directory. It does not change or overwrite original inputs. Run from the repository root. For the exact saved 41 MB edge CSV:

    python docs/research/routing_source_2026-12-26/replay.py \
      --edges "$HOME/Desktop/Busan_OSM_2025/pedestrian_edges_jan2025_v2.csv" \
      --attractions data/processed/busan_attractions.csv \
      --reference-dir "$HOME/Desktop/Busan_OSM_2025" \
      --output "$HOME/Desktop/Busan_Route_Replay_20261226"

For a full PBF-to-distance replay, install the pyosmium Python package (osmium) in the same environment and replace --edges and its filename with --pbf "$HOME/Desktop/Busan_OSM_2025/south-korea-250101.osm.pbf". Use a different fresh output directory; record the library version and PBF checksum. The wrapper compares the rebuilt edge file SHA-256 with the saved edge file if --reference-dir is specified for a PBF run, and compares all three route-stage CSV row lists for either run. It writes replay_report.json with fingerprints and status. The 41 MB edge table and 223 MB historical PBF were visible on the researcher's Mac but not supplied in this session; keep them private pending review of redistribution obligations.

## Verification status

- All six complete recovered code blocks parsed/compiled.
- The new wrapper was tested using a synthetic three-node graph, including the alternative node, and exact comparison of all three generated output tables passed. This is a software smoke test, not validation of the real distances.
- Previous independent replay of actual December rankings from the supplied saved distance CSVs matched all nine fingerprints, 9,222 development policy evaluations, 510 additional policy evaluations and all four ceilings for 318 scenarios. See the [prior replay record](../evidence_2026-12-26/results/network_replay_2026-12-26.txt).
- **Actual edge-to-distance and PBF-to-edge replays remain pending** until the researcher executes the wrapper using the original local inputs or supplies the exact files. No claim of real route accuracy or verified station entrances is made. The unverified Busan Station alternative remains a limitation, not a newly validated route.

## Manuscript wording

The December study used historical OpenStreetMap candidate pedestrian-network edges and Dijkstra shortest-path distances between snapped graph nodes. Attractions and origins with offsets exceeding 100 m were flagged for review, and unreachable pairs were excluded. The Busan Station alternative origin was not independently validated. The estimates describe modeled node-to-node distance, not observed walking time, accessibility for all pedestrians, or verified door-to-door routes. The constrained ranking and ceiling experiments have been independently replayed conditional on the archived route inputs; the original route-generation source has now been recovered.
