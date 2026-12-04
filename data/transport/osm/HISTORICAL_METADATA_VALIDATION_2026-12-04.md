# Historical OSM pilot metadata validation — 2026-12-04 KST

Requested snapshot: 2025-03-15T00:00:00Z. Query: pilot_metadata.overpassql, same bbox 35.145,129.050,35.165,129.075 as pilot_20250315.osm. Source: OpenStreetMap contributors via Overpass Turbo; ODbL 1.0, https://www.openstreetmap.org/copyright .

Original metadata-enabled export (user's export (1).osm): 1,326,389 bytes; SHA-256 53eaa8057b02e068b92dcd42af98c2830d1b907e1b83c743235ddc81054ab0cb. Valid XML, version 0.6, Overpass API 0.7.62.4 2390de5a. osm_base=2026-12-04T03:49:31Z (server freshness, not historical snapshot). No remark elements. Original preserved as supplied in local session, not published because it includes contributor usernames/UIDs and changeset metadata. Retain original privately.

Earlier body-only export: SHA-256 168e4f545aecc7e0a150cc7e0548e236cea408f2930a4d6b7da15b70f07d5db6, matches previously archived pilot.

## Executed validation
Python ElementTree parsed both files. Compared each node/way keyed by type and ID; canonical payload includes node latitude/longitude, ID, ordered way node references and sorted key/value tags. Compared metadata timestamps lexically in UTC ISO 8601 format with requested date.

- 4,935 distinct nodes and 1,115 distinct ways; no relations (not requested).
- Every one of 6,050 elements has timestamp and version.
- Node timestamps range 2009-07-08T04:59:03Z to 2025-02-20T06:12:04Z; way timestamps range 2012-05-24T14:54:30Z to 2025-02-20T06:12:04Z.
- Zero elements newer than requested date.
- 6,704 way node references, zero missing references.
- All 6,050 type/ID keys match earlier pilot; zero missing, extra, or changed payloads.
- Metadata table pilot_20250315_element_metadata.csv stores only type, ID, version, timestamp, sorted by type and numeric ID. 235330 bytes; SHA-256 2f84af593bd18fc15338ece11d501e0c58a9ed5e7480b65a597b617861939dc7; Git blob 4a1d4bea787961cb61f350f115f10e5837647916. GitHub read-back blob hash matches local computed table.

## Interpretation and next gate
Historical pilot passes structural, timestamp cutoff and repeat-export consistency checks; these checks do not independently prove exact historical completeness, mapped pedestrian access, or real-world walking times. This small query does not cover all Busan. Do not change the existing accessibility model yet. Full collection should use a buffered extent derived from retained 2025 transit stops (including out-of-city stops on retained trips) and catalog points, common fixed snapshot date, sequential non-overloading tile queries with retries/backoff, a recorded tile manifest and completeness/deduplication/reference checks. Use ODbL attribution and retain only necessary metadata. Full pedestrian graph, actual access links and external journey validation remain open. Review branch only, no main merge.