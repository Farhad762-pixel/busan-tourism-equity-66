# Research data collection log — 2026-11-30 (KST)

## KTO tourism demand indices — collection completed

- Completion date: 2026-11-30 (Asia/Seoul), recorded from the user-supplied terminal screenshot in this research conversation. Earlier individual request dates are not established by that screenshot.
- Provider: Korea Tourism Organization (한국관광공사), Korea Tourism Data Lab / Public Data Portal.
- Official catalogs checked on 2026-11-30:
  - [Regional tourism resource demand, 15152138](https://www.data.go.kr/data/15152138/openapi.do); service base `https://apis.data.go.kr/B551011/AreaTarResDemService`; published service-demand codes 1105 (shopping), 1106 (food/beverage), 1107 (accommodation).
  - [Regional tourism demand strength, 15151868](https://www.data.go.kr/data/15151868/openapi.do); service base `https://apis.data.go.kr/B551011/AreaTarDemDsService`; published expenditure-strength code 2203 (spending relative to visits).
  - [Tourism demand index dashboard](https://datalab.visitkorea.or.kr/datalab/portal/loc/getTourActivateForm.do).
- These catalog mappings match the four indicator codes in the independently inspected CSV. Actual request parameters, service calls and population filters remain to be checked against the local collector and saved responses.
- Planned scope: 16 Busan districts, 48 months (202201–202512), four indicators; expected 3,072 long-format records.
- Local collection command: `caffeinate -i python3 scripts/collect_kto_full_panel.py --max-new 0 --delay 1.2` from the user's Mac collection project.
- Local CSV: `~/busan_research_private/kto_api/kto_busan_indices_202201_202512.csv`.
- Local collector screenshot reports:

| Check | Reported value |
|---|---:|
| New downloads in final run | 406 |
| Expected records | 3,072 |
| Valid status count | 3,072 |
| Validated rows | 3,072 |
| Invalid sample list | Empty |
| Stop reason | completed all requests |

The collector reports complete coverage. Independent CSV inspection and publication are now documented below; raw-response verification remains pending. The screenshot shows that the values are indices, **not KRW** and not evidence of recommender-caused changes. Do not use these as foreign-card monetary spending or unique foreign visitor counts, or assume foreign-only coverage.

## Reuse and ingestion

Both official API catalog pages display “이용허락범위 제한 없음” (no restriction in the permission-scope field), checked 2026-11-30. This does not establish the provenance of every column in the unseen combined CSV or override separate Data Lab export terms. The uploaded CSV schema and codes match the two public API catalogs and contain no obvious credentials; the original CSV has now been published. This decision does not extend to other historical exports or raw JSON responses.

## Independent CSV validation and publication — 2026-11-30 (KST)

The original user-uploaded CSV was independently inspected and published, unchanged, at [data/raw/kto_busan_indices_202201_202512.csv](../../data/raw/kto_busan_indices_202201_202512.csv) on main. Commit: `5ac05af5298be8232a5ebd0fe2bf606d8324a2ee`. GitHub blob SHA-1: `29e5e740417261425296d454efc755de63974804` (matches the original bytes). SHA-256: `89677f5983fcee5fca8e9dd958712693054478482af0211a986a986d3ecf8d35`. Original encoding: UTF-8 with BOM, CRLF, 455,471 bytes.

| Independent check | Result |
|---|---:|
| Data rows / columns | 3,072 / 9 |
| Unique month-district-indicator keys | 3,072 |
| Duplicate keys | 0 |
| Missing expected combinations | 0 |
| Empty fields | 0 |
| Non-numeric or non-finite index values | 0 |
| Unique source JSON filenames | 3,072 |
| Source filename/key inconsistencies | 0 |
| Observed index range (all indicators) | 51.77–181.74 |

The file contains 48 months and 16 district codes, with 768 rows for each indicator. Codes 1106, 1105 and 1107 match the official resource-demand API catalog; code 2203 matches the demand-strength catalog. Both catalogs were rechecked on 2026-11-30 and display unrestricted permission scope. The CSV contains only district/month identifiers, indicator metadata, numeric indices and relative JSON filenames; no credential fields or obvious tokens/URLs were observed. Raw response JSON files, exact request parameters, index normalization methodology and foreign-only population coverage were not supplied and remain unverified. API index values are not monetary spending, cannot be treated as KRW, and do not prove causal recommender effects.

## Other research inputs and next steps

| Dataset | Source | Collection date / status |
|---|---|---|
| Official attractions (207) | [Busan Attractions Information Service](https://www.data.go.kr/data/15063481/openapi.do) | Original acquisition date unknown; repository audit 2026-11-13 |
| Foreign visitor activity and foreign-card monetary spending | [Korea Tourism Data Lab](https://datalab.visitkorea.or.kr/datalab/portal/main/getMainForm.do) | Historical 2022–2025 panel reported; original download dates and full panel unverified in public checkout |
| Exploratory human relevance pilot | Independent reviewers; [pilot report](../research/HUMAN_RELEVANCE_PILOT_2026-11-13.md) | Report dated 2026-11-13; expanded blinded evaluation pending ethics/design review |
| Public transport route travel times | Proposed KTDB GTFS and OpenStreetMap | Not collected; schedule-based routing and validation pending |
| Held-out benchmark and integrated model comparison | Research-generated queries and experiments | Pending; no new results claimed |

Future collection updates should append dated evidence, provider URL, coverage, units, acquisition method, file/checksum, verification status, license and outstanding limitations. Record actual acquisition dates separately from observation periods and repository update dates.
