# Novelty assessment and next validation protocol — 2026-12-04

Retain the research title: From Algorithmic Visibility to Local Economic Opportunity: An Economic-Equity-Aware Tourism Recommendation Framework for Busan.

## Targeted literature comparison (not a systematic review)
- Tell Me Where to Go (2023), https://doi.org/10.3390/ijerph20085441 — field experiment on redistribution of visits and visitor experience.
- Multistakeholder fairness in tourism (2025), https://doi.org/10.3389/fdata.2025.1632766 — stakeholder objectives, exposure fairness and tourism management.
- Digital overtourism in AI travel recommendations (2026), https://doi.org/10.1080/13683500.2026.2654066 — audit of AI recommendation concentration.
- Positive-sum impact of multistakeholder recommendations for urban tourism (2026), https://www.sciencedirect.com/science/article/pii/S156849462600030X — simulated tourist choices and destination sustainability; abstract-level evidence.
- Before the booking (2026), https://doi.org/10.1177/13548166261488140 — conceptual link between AI discovery, demand, spending concentration and development.
- Can AI Solve Eco-Economic Challenges? (2026), https://doi.org/10.1007/s10796-026-10818-z — agent-based comparisons of AI interventions and simulated spending/distribution.
- Towards Sustainable Tourism (2026), https://doi.org/10.3233/FAIA250570 — hierarchical POI evaluation incorporating economic sustainability, including local retention and distribution.

Potential contribution: using observed district visitor and spending shares to operationalize undercapture as a ranking priority, comparing it against an attraction-count geographic proxy under common network constraints, and examining whether the network eligibility filter disproportionately excludes intended beneficiaries. No global priority claim. Economic undercapture is a descriptive proxy, not proof of inequity, local retention, unmet demand or SME benefits. TEOS includes attraction supply readiness; the recent economic ranking uses economic undercapture, not necessarily the composite TEOS itself. Keep these distinct.

## Existing evidence (researcher screenshots and earlier audit records)
768 district-month rows (2022–2025), 207 attraction records. Query-weighted exposure gain over tested geographic baseline 5.78 percentage points (exploratory bootstrap interval 3.93–7.80); TF-IDF relevance retention 99.53% vs relevance-only. Network eligibility under main-component plus 100m snap: 78.86% vs 95.24% (16.38pp difference); all-component 100m gap 4.94pp. This is network-model sensitivity, not real-world inequality. External OSRM pilot shares OSM and differs in vintage. Human evaluation approval and alignment remain unresolved. These results are conditional on the existing benchmark, not causal or independent human utility evidence.

## Next experiment: retrospective temporal stability
Use existing local master panel, no new downloads. Freeze economic priority using 2022–2024 aggregate visitor and expenditure shares, compare against separately computed 2025 undercapture. Compute annual undercapture with max(0,1-spending_share/visitor_share) for strictly positive visitor shares. Report district-level rank correlation (Spearman with average ties), MAE of scores, positive-group overlap and classification table, and sensitivity using 2024 alone. Do not change the formula or select a better-looking split after inspecting results. 2025 has already been used in prior analyses; call this retrospective temporal validation, not untouched prospective holdout. Later use frozen pre-2025 scores in ranking and evaluate exposure against 2025 priorities, with identical candidate sets and comparator strength. Independent relevance and realized expenditure outcomes remain necessary for stronger claims.

Search was targeted and not exhaustive. Need citation chaining and full-text comparison of closest work before claiming novelty. Do not merge or overwrite existing manuscript until review. No raw tourism data, survey records or external route responses included.
