# Researcher-run edge-to-distance reproduction — 26 December 2026

The researcher ran the recovered routing pipeline on the Mac using the saved original pedestrian_edges_jan2025_v2.csv, the public attraction catalog and a separate output directory. The terminal screenshot showed routing complete and all three output files saved. The first wrapper subsequently stopped during report hashing because that Python installation did not expose hashlib.file_digest (introduced in Python 3.11). This was a reporting error after route generation, not a route calculation failure.

The researcher then ran a read-only Python csv.DictReader comparison of the saved original and newly computed CSV row lists. The supplied terminal screenshot shows:

| Output | Original rows | Replayed rows | Exact list equality |
|---|---:|---:|---|
| attraction_network_snapping.csv | 207 | 207 | PASS |
| walking_distances_jan2025.csv | 621 | 621 | PASS |
| busan_station_alternative_routes.csv | 207 | 207 | PASS |

Total 1,035 rows across three outputs, all equal as parsed CSV row dictionaries in order. These are not 1,035 unique routes. This is a researcher-machine replay documented from the actual terminal output, not a fresh independent run of the edge file in the public checkout. The original and reproduced detailed tables and edge file remain private; file byte-level hashes were not produced by the screenshot comparison.

A compatible wrapper [replay_compat.py](replay_compat.py) retains the same analysis and replaces file_digest with streaming SHA-256; it avoids the reporting failure on Python versions without file_digest. [verify_existing.py](verify_existing.py) can compare saved outputs and compute both hashes without rerunning the analysis. Both preserve source inputs; do not publish private data or detailed paths. Use the original README commands with replay_compat.py in place of replay.py and a new output directory for future replays.

The **saved-edge-to-distance reproduction has passed**. The separate step of recreating the entire 41 MB edge table from the original historical PBF was not rerun in this check. The model's physical route accuracy, unverified alternative Busan Station origin, simplified pedestrian graph and omitted off-network snap distances remain limitations. These results together with the [independent December ranking/ceiling replay](../evidence_2026-12-26/README.md) support documented computational reproducibility conditional on archived graph and economic inputs, not empirical walking-time or real-world tourism-spending validation.
