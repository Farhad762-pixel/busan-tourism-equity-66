# OpenStreetMap historical pedestrian-network pilot — 2026-12-04 KST

Source: OpenStreetMap contributors via Overpass Turbo (https://overpass-turbo.eu/). Original user export: export.osm. Data © OpenStreetMap contributors, licensed under the Open Data Commons Open Database License 1.0 (ODbL): https://opendatacommons.org/licenses/odbl/1-0/ ; attribution and source details https://www.openstreetmap.org/copyright . Keep this dataset separate from restricted KTDB originals.

Requested historical date: 2025-03-15T00:00:00Z (09:00 KST), as shown in the prior user query screenshot. Test query:
```
[out:xml][timeout:90][date:"2025-03-15T00:00:00Z"];
way["highway"](35.145,129.050,35.165,129.075);
(._;>;);
out body;
```
Query bbox south/west/north/east: 35.145,129.050,35.165,129.075. This is a small test, not citywide coverage. The XML header reports Overpass API 0.7.62.4 2390de5a and osm_base=2026-12-04T03:37:03Z, which is the server update timestamp, not the historical selection date (https://wiki.openstreetmap.org/wiki/Overpass_API/Overpass_API_by_Example is not required; see https://wiki.openstreetmap.org/wiki/Overpass_API/Overpass_QL and https://wiki.openstreetmap.org/wiki/Overpass_API_by_Example). No element timestamps/versions are included with out body. Historical request is documented by query screenshot, not independently certified by this XML alone. Next test use out meta and check object timestamps against requested date; do not mislabel osm_base as the snapshot date. Metadata may include contributor names/IDs; retain only necessary metadata for public research outputs.

Original size: 750629 bytes; SHA-256: 168e4f545aecc7e0a150cc7e0548e236cea408f2930a4d6b7da15b70f07d5db6; Git blob SHA-1: 5768026241ce9be932e0817203d64a617ce431d8.

Python ElementTree parsing: valid OSM XML 0.6, 4935 unique nodes, 1115 unique ways, 6704 node-reference occurrences, zero missing node references, zero ways with fewer than two nodes, no remark element. Every way has at least one node inside requested bbox; 3916 nodes inside and 1019 outside. Full ways and their referenced nodes explain extent outside bbox (35.1413182,128.9718018,35.1730592,129.0897171). Road classes include 365 residential, 315 service, 138 secondary, 68 footway, 58 path, 55 secondary_link, 48 tertiary, 30 primary, 9 trunk_link, 8 tertiary_link, 8 primary_link, 4 steps, 3 cycleway, 2 trunk, 1 pedestrian, 1 living_street, 1 track, 1 unclassified. Node tags include 327 crossings, 60 traffic_signals and 3 gates. Ways include 27 bridge-tagged and 25 tunnel-tagged, 14 sidewalk-tagged, 2 foot=no (expressway bridges). Missing foot/sidewalk/access tags do not prove walkability. No pedestrian graph built or validated yet; need access rules, barriers, crossing topology, grade separation and full regional buffered coverage including external transit stops. Do not assume all highway ways are legal walking links. No travel times recalculated. No change to main. Next: obtain metadata-enabled historical pilot, then plan buffered extraction extent based on actual stop and attraction coordinates, with respectful sequential tiled queries, deduplication by OSM ID and reference checks. Do not edit OSM itself.
