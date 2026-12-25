# Busan local transport extraction — 2026-12-03 KST

All four KTDB release guides describe March weekday snapshots and confirm local bus route_type=0 and urban rail/light rail=1 (not standard GTFS mode semantics). Select official Busan district records with DISTRICT_T=3 and UPDISTRICT=21, project WGS84 stop coordinates into the supplied PRJ CRS, assign intersecting stops to districts, and retain every row of each local-mode trip with at least one in-city stop. Retain outside stops on those trips; do not confuse this with a complete regional transfer network. The 500 m buffer column is a sensitivity count of all-mode geographic seed IDs, not an alternate routing result. For 2025 use 2024 boundaries as an explicitly labeled proxy. All district polygons passed geometry validity checks, no repair or overlapping stop assignments. Four feeds scanned to EOF with no noncontiguous trip blocks.

## Validation

| Year | Served city stop IDs | Network stop IDs | Route IDs (bus + rail) | Trip IDs | Stop-time rows | ZIP integrity |
|---|---:|---:|---:|---:|---:|---|
| 2022 | 8383 | 10260 | 360+12 | 23984 | 1784510 | Pass |
| 2023 | 8496 | 10390 | 343+12 | 24260 | 1805749 | Pass after regeneration |
| 2024 | 8719 | 10487 | 362+12 | 23268 | 1737809 | Pass |
| 2025 | 8596 | 10411 | 358+12 | 20976 | 1494307 | Pass |

Total 6,822,375 stop-time rows across four snapshots, including 6,441,024 inside Busan; 92,488 modeled trip IDs. Not observed riders, annual trips or distinct entities across years. All 16 districts have served stop IDs each year. Independent CSV re-read matched counts, all stop-time trip and stop ID sets matched retained tables, all trip routes were present, every trip served a city stop, stop_sequence was strictly increasing and integer-valued, arrival/departure times parsed and were nondecreasing within each trip. All retained timepoint flags were 1. These checks do not establish real-world timetable accuracy.

2023 first output archive failed CRC/decompression; independently regenerated in a fresh temporary directory, identical summary JSON, all archive members passed integrity checks, and independent row validation passed. Use only the regenerated archive. SHA-256 of verified output ZIPs:
- 2022 c7dd401f6d64040212e3f858033fe2314a618398153cabd6176bcd04cbee4e72
- 2023 365e086057d232881afe0c24ade5a67966e5d8e7c803a94c5bcc58cf7cd4ee9b
- 2024 da0a66f53e2684e51639b18cce2072066f03baced6d72aede80bfac765bd1b92
- 2025 c7b8f7329d7a809723605c5ad3d450c0ada890226a9d34419ef4c277332d4562

Retained transfer rows: 22 each in 2024 and 2025. Earlier years require separate rail-transfer spreadsheets; not yet integrated. Calendar flags do not make these March weekday snapshots year-round/weekend service. Route IDs are records, not necessarily distinct public line names. GTFS is KTDB-specific and not yet normalized for off-the-shelf routers. No walking network or route-time model, no accessibility score, no claim of improved tourist outcomes. Next: normalize route types, sequence values, timezone/service assumptions; verify transfer and walking edges; evaluate time-dependent journeys with explicit departure times and attraction coordinate validation. Only aggregate outputs and extraction code committed; original and extracted feed rows remain private pending redistribution permission. Review branch, not main.
