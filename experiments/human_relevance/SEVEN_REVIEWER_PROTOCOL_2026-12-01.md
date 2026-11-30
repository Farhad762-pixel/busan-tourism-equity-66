# Seven-reviewer blinded relevance evaluation — 2026-12-01 (KST)

**Status: design and generator created; not approved for recruitment; no new ratings collected.**

This is a small exploratory study, not a representative tourist survey. It is separate from the two-reviewer pilot reported on 2026-11-13.

## Research question and frozen design (proposal)

Can the integrated economic-equity/accessibility-aware ranking retain independent human-judged relevance compared with a standard relevance baseline and a geography-only balancing baseline?

- Seven consenting adults; preferably international students or foreign residents familiar with Busan. Convenience sampling and the differences from actual tourists must be reported.
- Nine new English tourist requests are proposed in the generator. They are not verbatim duplicates of the 48 development queries, but similar intent categories are deliberately retained. The supervisor must check them and freeze them before tuning or inspecting final results. The label held-out is conditional on this process.
- Three proposed policies: standard, geographic, integrated. Freeze their configuration, candidate corpus, query set, and rankings before rating. Top five per query per policy; pool the union without discarding unique top-five items.
- At most 135 unique query–attraction pairs (9 × 3 × 5); the actual count depends on overlap. Three independent judges per pair, at most 405 ratings; typically fewer. The earlier 140-item / 420-rating design was a capacity target, not a quota. No artificial filler.
- Seed 20261201; shuffle items and assign each to three distinct reviewer codes R01–R07. Workload difference at most one item. Randomize item order separately for each form.
- Same attraction name, district and official subtitle across policies. No images, rank, scores, labels or policy identities. Metadata is from the existing official attraction snapshot, which contains mixed languages and missing descriptions. Choose Cannot judge when insufficient. Check readable English descriptions with the supervisor before freezing; use the same approved content for all policies.
- Relevance: 1 completely irrelevant, 2 slightly relevant, 3 moderately relevant, 4 very relevant, 5 excellent match; 0 cannot judge. Judge fit to stated request, not popularity, equity or travel time.
- Each reviewer uses one form. No consultation between reviewers. No names, emails, phone numbers or identifying demographics requested. Do not promise anonymity if return method reveals identities.

## Ethics and participant materials

Before recruitment obtain the university/supervisor's applicable ethics approval or exemption determination. Finalize participant information (purpose, time estimate from a usability test, risks, voluntariness, contact, withdrawal process, storage, retention and access) and approved consent wording. The HTML checkbox is a draft acknowledgement, not an ethics approval or a substitute for a consent process.

Draft recruitment message, to use only after approval:

> Hi! I'm conducting an undergraduate research study about how well Busan tourist attractions match visitors' interests. Would you be willing to independently rate a set of attraction suggestions? Participation is voluntary and you may stop at any time. I will send you the approved study information and your individual survey if you are interested. Thank you!

## Generate a private preview

From the repository root, with the research Python dependencies installed:

```sh
python3 experiments/human_relevance/generate_seven_reviewer_survey.py --preview
open work/seven_reviewer_survey/participant_forms/R01.html
```

Preview uses the existing text baseline and attraction-distribution proxy (not the economic or integrated model). It is marked PREVIEW ONLY. Do not recruit or analyze it as evidence. The generator creates seven standalone mobile-layout HTML files, a private policy key, assignment CSV, item CSV and manifest. It refuses to overwrite an existing output directory. Use a new --output for additional drafts.

## Generate the actual study forms

The final three-policy rankings are not available yet. Complete and freeze the economic and route-based models first. Supply a private CSV with columns query_id,policy,rank,attraction_id, containing every Q01–Q09 for policies standard, geographic, integrated. attraction_id is the official uc_seq. Rankings must be consecutive, with at least five distinct attractions per policy/query; if fewer are available, predeclare a suitable alternate evaluation design rather than adding irrelevant items.

```sh
python3 experiments/human_relevance/generate_seven_reviewer_survey.py --rankings data/private/frozen_final_rankings.csv --output work/seven_reviewer_final
```

Share only individual HTML files through the approved channel after review. They are not hosted URLs. A participant opens the file in a browser, answers, and downloads a local CSV to return via the approved private mechanism. Test mobile browser compatibility first. Nothing is submitted automatically. A hosted form may be used instead, preserving the same items and assignments.

## Analysis plan (predeclare before collection)

1. Verify each returned reviewer_id/item_id against assignments, check uniqueness, rating codes and missing forms. Separate 0 (cannot judge) from genuine low relevance; report counts by policy/query and coverage.
2. Aggregate valid 1–5 scores by item; report rater agreement (ordinal Krippendorff alpha with missing judgments allowed, plus descriptive agreement and valid-rating counts). For NDCG@5 or rank-weighted relevance, use the pooled item judgments and clearly define gains and normalization; restrict paired comparisons to queries with sufficient judgments for every policy, and report exclusions and sensitivity to missingness.
3. Compare standard, geographic and integrated rankings on paired queries. Report effect sizes, paired query-level variation and uncertainty; account for repeated reviewer and query judgments where feasible. Seven participants are not hundreds of independent subjects. Do not claim equivalence or population satisfaction from a nonsignificant difference.
4. Compare economic exposure and accessibility separately using the verified datasets. Human relevance scores alone cannot establish travel convenience, spending effects or causal impact.

Keep reviewer responses, private assignment/policy keys, participant information and raw ratings outside public GitHub (work/ and data/private/ are ignored). Publish only approved anonymized aggregate outputs, code and methods.

## Outstanding work

- Supervisor/ethics review and participant materials.
- Verify monetary spending and travel-time data, implement and freeze final integrated and geography-only models.
- Verify actual generated form contents and browser behavior; preview generation has not been executed in this chat environment.
- Collect and analyze genuine ratings; update dated evidence log only after completion.
