# SGIS 2025 Q2 boundary cross-validation — 2026-12-03 KST

Source: https://www.data.go.kr/data/15129688/fileData.do
User-supplied archive: 국가데이터처_SGIS 행정구역 통계 및 경계_20250630.zip
Bytes: 269032521
SHA-256: f1cf0f9de453ac7eaacb273f39cee52851183372b9ddfda428a967c3a670b2c6

Inspected archive members: 2024 statistical CSVs, 2025 Q2 sido/sigungu/dong shapefiles (each with shp, shx, dbf, prj, cpg), codebooks and manuals. Used bnd_sigungu_00_2025_2Q.*. DBF BASE_DATE=20250630, SIGUNGU_CD five-digit, UTF-8; nationwide 252 district records. All 16 Busan district codes beginning 21 present and all 16 polygons valid. CRS from supplied PRJ: Korea 2000 Unified Coordinate System (EPSG:5179-equivalent). This is a different provider and vintage from KTDB 2024; the September 2026 KTDB correction is to the 2024 reference-year product, not a 2025 boundary release (verified from user screenshot of portal listing).

Compared all 207 catalog coordinates (existing catalog_projection.csv, consistent with committed attraction audit) and all 217625 nationwide 2025 GTFS stop records using each source's PRJ, WGS84-to-native transformation and polygon intersection. 2024 KTDB and 2025 Q2 SGIS each assign 205 attraction points and 8633 stop records inside Busan. No overlaps, no district code changes (including outside) in either set, no city membership changes. This establishes point assignment agreement, not identical boundary geometries. All seven attraction exceptions remain unresolved as before. Existing extracted network and point labels need no membership changes from this cross-check; no new journey calculations claimed.

| District code | KTDB 2024 stop records | SGIS 2025 Q2 stop records |
|---|---:|---:|
| 21010 | 121 | 121 |
| 21020 | 318 | 318 |
| 21030 | 251 | 251 |
| 21040 | 407 | 407 |
| 21050 | 672 | 672 |
| 21060 | 594 | 594 |
| 21070 | 517 | 517 |
| 21080 | 533 | 533 |
| 21090 | 585 | 585 |
| 21100 | 697 | 697 |
| 21110 | 575 | 575 |
| 21120 | 1403 | 1403 |
| 21130 | 333 | 333 |
| 21140 | 252 | 252 |
| 21150 | 493 | 493 |
| 21510 | 882 | 882 |

Conclusion: available official 2025 Q2 comparison passes; exact March 2025 boundary vintage is not verified. Keep original KTDB 2024 extraction label and cite SGIS 2025 Q2 cross-check. No need to reacquire same 2024 KTDB release for this purpose. Raw archive not uploaded publicly; retain original privately and check reuse conditions. Next immediate source: historical March 2025 pedestrian network, with independent journey evidence and entrance checks still required.