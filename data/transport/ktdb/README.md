# KTDB transportation data intake — 2026-12-03 (KST)

## Storage and provenance

Received 16 user-supplied KTDB files totaling 1,826,402,168 bytes. The manifest contains exact SHA-256 and CRC32 checksums, byte sizes and organized relative paths. Seven are original release archives; nine are separately extracted 2022 components (the separately compressed stop_times file has an additional macOS metadata member). All nine supplementary data/document components match the corresponding 2022 original archive member's uncompressed size and CRC32. This is a duplicate check, not a cryptographic equality comparison of all decompressed members.

Raw files were organized in the analysis workspace under ktdb_transport_archive/ with originals/{year}/{gtfs,boundaries}/ and supplementary/2022/. This workspace is not a permanent remote backup. Original raw data have NOT been uploaded to GitHub: this repository is public, eight ZIPs exceed the ordinary 100 MiB GitHub per-file limit, and dataset-specific redistribution permission has not been verified. Preserve the original seven archives privately. Do not upload raw data publicly until approval/rights have been documented. Source: https://www.ktdb.go.kr/ ; copyright policy https://ktdb.go.kr/www/contents.do?key=154 ; GitHub size limits https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github .

## Initial data audit (nationwide, not Busan-only)

| Reference year | Stops | Routes | Trips | Stop-time data lines | Transfer records |
|---|---:|---:|---:|---:|---:|
| 2022 | 209628 | 26991 | 347567 | 20856815 | No transfers.txt |
| 2023 | 212105 | 27138 | 349580 | 20871237 | No transfers.txt |
| 2024 | 220577 | 30895 | 374301 | 21889865 | 286 |
| 2025 | 217625 | 26797 | 326932 | 18923658 | 342 |

Counts exclude headers. Stops, routes, trips and transfers were parsed with Python csv.DictReader; stop_times members were streamed to EOF, counted by line, and decompressed successfully with ZIP CRC verification. Each year contains agency, calendar, routes, stops, trips and stop_times. Stop_times headers agree: trip_id,arrival_time,departure_time,stop_id,stop_sequence,pickup_type,drop_off_type,timepoint. No claim is made yet about referential integrity, time validity, service reliability or all archive member CRCs.

Three administrative-boundary archives contain SHP/SHX/DBF/PRJ components and a Korean HWP guide. DBF checks returned 3788, 3799 and 3828 national administrative records for 2022, 2023 and 2024 respectively. Each contains exactly 16 Busan district-level records (DISTRICT_T=3, UPDISTRICT=21) with consistent district IDs. Projection is Korea 2000 Katech(TM128); transform using supplied PRJ before spatial joins. Geometry validity is not yet checked. No 2025 boundary archive was supplied; 2024 boundaries may be a sensitivity-tested proxy only, not labeled 2025 official boundaries.

## Important methodological findings

- The March 2022 GTFS guide identifies the snapshot as a weekday and uses custom route_type codes (0 local bus, 1 urban rail, 2 shipping, 3 intercity bus, 4 conventional rail, 5 airport bus, 6 high-speed rail, 7 air). Verify other releases against their own guides before normalization. Do not use standard GTFS route_type semantics blindly.
- The old BR_2100_ bus ID prefix matches 305 route records in 2022, 2 in 2023, 0 in 2024 and 0 in 2025. This is an ID-format change warning, NOT evidence of route loss; spatial selection and route metadata checks are necessary. Busan urban rail is present in all four years by name.
- 2022/2023 have supplemental route detail and rail transfer spreadsheets; 2024/2025 contain transfers.txt. The 2022 guide and calendar do not establish day-specific timetable validity. Verify all years' service assumptions.
- Next: validate district polygon geometry and coordinate conversion; select stops spatially with boundary buffer; join stop_times to trips/routes and retain relevant complete trips (including cross-boundary segments); inspect time/order/pickup/dropoff and transfer consistency; construct reproducible time-dependent routing with explicit walking and transfer assumptions; join verified attraction coordinates; compare relevance-only, geographic and economic policies under matched accessibility constraints. Freeze candidate pools before final human ratings.
- No actual tourist travel time, realized trips, economic uplift, or validated new recommender result is claimed by this intake.

## Completion status

Inventory and initial file audit complete. Raw remote backup and licensing remain open; no change to main or previous research claims. Transport modeling remains in progress.
