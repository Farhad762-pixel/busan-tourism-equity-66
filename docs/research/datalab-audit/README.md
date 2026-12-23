# Busan district input verification

Verified on 2026-12-23 from the researcher's original Korea Tourism Data Lab district exports. The provider CSV filenames date all exports to 2026-11-09, 01:19:02–01:30:15. This is the inferred original download date. No fresh provider download was made. The historical input ZIPs and district-month values remain private.

## Source and settings

Korea Tourism Organization, [Korea Tourism Data Lab regional dashboard](https://datalab.visitkorea.or.kr/datalab/portal/loc/getAreaFocTourBeta.do). The archived collection script records these settings. The export headers, district names, time periods and series labels were checked directly. Request logs were unavailable.

- Foreign visitor activity, 외국인 방문자수, query LN_10_01_001. The column 방문자 수 measures estimated activity. It cannot be interpreted as a count of unique people.
- Foreign card spending, 외국인 관광소비 추이, query LN_10_02_001. The column 지역 관광소비액(백만원) is in millions of KRW. Coverage is limited to recorded card spending.
- One annual export per district and indicator, monthly frequency, years 2022 through 2025. SGG_CD as below, BASE_YM1 = YYYY01, BASE_YM2 = YYYY12, srchAreaDate = 1, sggIntgYnFlag = N. Use the official dashboard download control. These two series differ from the tourism demand index API.
- District codes by file prefix: jung 26110, seo 26140, dong 26170, yeongdo 26200, busanjin 26230, dongnae 26260, nam 26290, buk 26320, haeundae 26350, saha 26380, geumjeong 26410, gangseo 26440, yeonje 26470, suyeong 26500, sasang 26530, gijang 26710.

## Results

Each indicator has 64 ZIPs, 16 districts and 48 months (768 distinct records). The export labels and units differ, and zero paired numeric values were equal. Equality alone would not prove duplication across unlike units. Every one of the 1,536 numeric values matched the corresponding private processed panel by district, month and indicator.

For each series divide each district's total over all 48 months by the sum across all 16 districts over the same months. Round only after aggregation. These are shares of the district panel, not shares of a separate citywide unique visitor total.

| District | Activity | Spending |
|---|---:|---:|
| Haeundae-gu | 13.21% | 29.89% |
| Seo-gu | 6.46% | 1.66% |

The historical files data/raw/foreign_spending_raw.csv and data/raw/foreign_visitors_raw.csv are duplicate city visitor series for a different period. Neither was used. This audit verifies the supplied exports against the research inputs. It does not authenticate the files independently with KTO or validate causal effects.

## Replay with private data

Run from this folder with Python 3.9 or later. The second argument is optional and adds a cell-by-cell comparison with the two private processed CSVs. Use a private working copy for generated files.

    python3 verify.py /path/to/Busan_Raw_Data.zip /path/to/processed

The script uses only the standard library. It validates the exact source archive against expected_manifest.csv (ZIP and inner CSV SHA-256 hashes), then checks derived file hashes. New downloads may have different filenames, timestamps or revisions and will require a separate audit. Do not commit monthly.csv, shares.csv, manifest.csv or source archives. The pooled shortfall column is descriptive only. Ranking experiments use their own time windows.

Processed file SHA-256 values from the November 12 research package:

- foreign_visitors_panel_2022_2025.csv — 9697e68b22049963b584ea25c2c11e83e9c4dd242530c4dedc0239fb88172fd1
- foreign_spending_panel_2022_2025.csv — af0002ca0c2432eee6dd5609525f87a256ddc91fd8271ccf6c70a0ca0cc95662
