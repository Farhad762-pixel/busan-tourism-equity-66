# Human evaluation questionnaire V3 — proposal, 2026-12-01 (KST)

Status: proposed wording only; not approved, deployed, or collected. This does not supersede the existing protocol unless approved before evaluation. The PR #11 prospective validation plan requires independent new traveler queries, frozen rankings, blinded 1–5 relevance judgments and human NDCG@10 plus all-query coverage. A change to top 5 requires a documented pre-collection amendment.

## A. Independent query collection
Collect before executing/tuning the final systems, preferably from people other than the relevance judges. No examples, attraction names, or leading prompts.
A01. Are you aged 18 or older? Yes/No (eligibility; stop if no).
A02. Have you ever visited or lived in Busan? Never visited / visited but never lived there / currently or previously lived there / prefer not to say.
A03. Imagine you are planning a trip to Busan. What would you naturally type into a travel recommendation app to find a place to visit? Free text.
A04. Write another different request for a place or experience you would like to find in Busan. Free text; optional.
A05. Write one more different request, including any requirements that matter to you. Free text; optional.
Avoid personal identifiers. Approved study information and consent must precede participation. Freeze eligible requests by a predeclared rule, not based on system outputs.

## B. Blinded relevance evaluation
B01. Are you aged 18 or older? Yes/No (stop if no).
B02. Have you ever visited or lived in Busan? Same response options as A02.
Each assigned query-attraction pair is shown with the exact request, neutral verified English description, name and district, identical across policies. Do not reveal rank, system identity, popularity, or economic undercapture. Text-only primary benchmark; photos only if rights and comparability confirmed and protocol amended.
B03 (primary, every assigned pair). Based on the information shown, how well does this attraction match the tourist's request? 1 Completely irrelevant / 2 Slightly relevant / 3 Moderately relevant / 4 Very relevant / 5 Excellent match / 0 Cannot judge from the information. Treat 0 as missing, not low relevance.
B04 (secondary, every pair or preselected balanced subset). Before today, how familiar were you with this attraction? Never heard of it / heard of it but never visited / visited before / not sure.
Optional separate exploratory module only after primary judgments, on a preselected balanced subset; use only if workload and approval permit:
B05. If you were the traveler described in the request, how likely would you be to consider visiting this attraction? 1 Very unlikely–5 Very likely / Cannot judge.
B06. Given the displayed starting location, departure time, transport mode, walking and estimated journey duration, how manageable would this journey be for you? 1 Very difficult–5 Very easy / Cannot judge. Omit until verified comparable route information and fixed scenario are ready; show in a separate module so primary relevance is not confounded.
B07. Was any important information missing that made a recommendation difficult to judge? Optional free text, after all ratings.
Do not ask participants if the algorithm reduces inequality or increases spending. Neither can be established by these judgments.

## Assignment and analysis
Seven adults is a feasible exploratory target, not a statistical minimum. Recruit more if feasible; fix recruitment cutoff and allocation before results. Pool distinct query-attraction pairs across three frozen systems and all top-10 positions (or pre-approved K=5 amendment). Assign at least three distinct reviewers per pair, balance reviewer load and randomize within reviewer. For N unique pairs and R reviewers, mean number of relevance cards is 3N/R; additional questions add workload. No artificial filler or dropping inconvenient policy-specific results. With N=100, seven reviewers average 42.86 cards, ten average 30, fifteen average 20; this is illustrative only. Report NDCG@10, coverage, paired query-level effects/uncertainty, agreement, and cannot-judge rate. Familiarity, visit intention and perceived travel ease are exploratory; no claims of actual visits, spending, population satisfaction, or equivalence. Keep raw ratings private. Approve participant information, ethics, source/licensing, frozen model/query/metric design, and test interface before recruitment.

Methods background (not a claim of questionnaire validation): Pu, Chen & Hu (2011), A user-centric evaluation framework for recommender systems, https://doi.org/10.1145/2043932.2043962; Moffat et al., Offline evaluation options for recommender systems, https://doi.org/10.1007/s10791-020-09371-3. Custom items above are adapted in concept, not a validated psychometric scale.
