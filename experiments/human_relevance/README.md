# Human-rated recommendation relevance — exploratory pilot

**Date:** 2026-11-13 · **Status:** completed small pilot, NOT a final user study.

This experiment asked two independent volunteers (as reported by the researcher) to judge how relevant attractions were to six tourist searches, using the union of the baseline and economic-equity recommendation top lists. Reviewers were shown item descriptions without the recommendation policy or rank. Each provided a 1–5 relevance score or **0 = cannot judge**, plus confidence 1–3.

## Public results

- [Professor-ready methodological report](../../docs/research/HUMAN_RELEVANCE_PILOT_2026-11-13.md)
- [Search-level aggregate ratings](results/search_level_summary.csv)
- [Complete-case baseline/equity comparison](results/policy_comparison_complete_case.csv)
- [Machine-readable aggregate statistics](results/statistics.json)
- [Calculation script](compute_human_pilot.py) — requires *separately held private* A/B response files and ranking key.

## Scope and interpretation

- **61** distinct query-attraction pairs across six searches; both reviewers responded to all 61.
- **52** had both reviewers supply a valid 1–5 rating.
- **3 of 6 searches** were completely judgeable and enter the strict full-ranking comparison.
- On those three, baseline human-rated rank-weighted relevance was **3.849/5**; equity policy λ=0.8 was **3.859/5**.
- Difference **+0.010/5**, not evidence of statistical superiority or equivalence. The earlier **99.06%** TF-IDF similarity retention is a different metric over 33 valid queries, not a human study.
- The pilot exposes relevance problems for "local market" and "photography walk"; a larger held-out evaluation is needed.

## Reproduction

The public script uses only standard-library Python and expects privately stored files:

```text
experiments/human_relevance/
  compute_human_pilot.py
  source/                         # NOT publicly committed
    Reviewer_A.csv
    Reviewer_B.csv
    RESEARCHER_ONLY_POLICY_KEY.csv
```

The original private source files and script have already been rerun in an isolated directory, reproducing the published aggregate JSON and CSVs. Future collaborators can rerun only after receiving the inputs through an approved private mechanism.

**Privacy and ethics:** Do not put individual ratings, confidence scores, policy/rank key, original respondent files, or workbook with item-level tabs on public GitHub. Check voluntary consent, relevant ethics/IRB requirements and your supervisor's guidance before disseminating human-subject findings. No identifying demographics are present in the public aggregates.

**Limits:** Two reviewers, six searches, 0="cannot judge" is excluded, and complete-case exclusion may bias results. No actual spending, travel or satisfaction was measured.

## Planned expanded seven-reviewer evaluation (2026-12-01)

See [draft protocol](SEVEN_REVIEWER_PROTOCOL_2026-12-01.md) and [offline survey generator](generate_seven_reviewer_survey.py). This is a separate, proposed exploratory evaluation; no new ratings collected. The preview uses the existing distribution proxy and cannot be treated as final economic-model evidence. Final model rankings and ethics approval are pending.

## Visual online survey (2026-12-01)

[Online exporter](export_online_survey.py) creates a private Google Apps Script web app from the seven-reviewer survey generator output. It provides a single mobile-friendly URL after the researcher deploys it under their own Google account, individual random access codes, progress bar, rating cards, and one submission per code in a private spreadsheet. Optional photos require a complete rights-cleared, credited image manifest; text-only is the default. Preview outputs are not research data. The final model rankings, ethics review, approved participant information, deployment and end-to-end testing remain outstanding. Do not publish generated Code.gs, participant codes or responses on public GitHub.

Preview setup on Mac:

```sh
python3 experiments/human_relevance/generate_seven_reviewer_survey.py --preview --output work/online_preview
python3 experiments/human_relevance/export_online_survey.py --survey work/online_preview
pbcopy < work/online_preview/online/Code.gs
```

Create a project at https://script.google.com/, paste the copied Code.gs, save, run setup once and authorize spreadsheet creation. Deploy as a web app executing as the owner with access set to Anyone if allowed by the Google account. Copy the deployed /exec URL and distribute only after review; for preview, use a test code and do not recruit participants. Test a complete submission and verify spreadsheet privacy. The generated PRIVATE_participant_codes.csv is kept locally. Generate a separate fresh project and final output after approval; do not reuse the test spreadsheet. No live survey URL has been created in this conversation.

## Ready-to-paste visual usability preview (2026-12-01)

[Code.gs](online_preview/Code.gs) contains 42 actual query–attraction cards selected by simple keyword matching from the official 207-attraction snapshot (blob 28e41f888554ecac5178f3da7ea79b31e3e91e79). Each of seven groups receives 18 cards, each card is assigned to three groups (126 test ratings). Assignment counts were verified from the committed source. This is a usability demonstration, not output of the economic or integrated algorithm. No real ratings should be collected. No tokens or responses are committed. Open a new Google Apps Script project, paste the entire Code.gs, run setup_ in the editor once, authorize, then deploy as a web app (execute as owner, access Anyone if allowed). The private spreadsheet contains random codes and test responses. End-to-end deployment and submission remain untested. Photos are omitted pending permission. Final study still requires frozen rankings and ethics review.

## Native Google Forms draft — 2026-12-01

[create_google_form.gs](online_preview/create_google_form.gs) creates one unpublished Google Form with seven reviewer sections and 18 ratings per reviewer. The 42 draft items are the previous keyword usability pool, not final model outputs. Descriptions were paraphrased from the official raw Busan attraction record text, with the coffee museum district marked unconfirmed. No photos are included. Assignment coverage (three reviewers per item) was verified from committed code. Run createBusanSurvey in the Google Apps Script editor under the researcher account; it creates a linked private response spreadsheet and logs the draft edit URL. No live form or responses have been created in chat; deployment, branch behavior and spreadsheet privacy require testing. Reviewer codes are self-selected, not access controls. Final rankings, approved participant materials and ethics review remain pending.
