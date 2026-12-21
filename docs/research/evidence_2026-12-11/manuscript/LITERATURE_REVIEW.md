# Economic equity in tourism recommendations for Busan

## 2. Literature review

### 2.1 Visitor activity and the geography of tourism spending

A district can attract a large share of a city's visitors while accounting for a comparatively small share of its recorded tourism spending. A visitor may spend the afternoon at a coastal viewpoint and pay for accommodation and dinner elsewhere. In that case, the district hosting the attraction and the district recording the purchases play different roles in the same trip. This distinction matters when destination managers decide which places to promote.

Evidence from Busan supports examining those roles separately. Park et al. (2025) classified 242 destinations and their surrounding areas using information on connectivity, local amenities and visitor evaluations. They identified four destination types and found differences in expenditure across types. Even nearby destinations could occupy different positions in the tourism network. Their findings give reason to question whether the number of attractions in an area is sufficient to determine its economic priority.

The present study examines a related question at the district level. How closely does each district's share of recorded foreign-card tourism spending correspond to its share of estimated foreign visitor activity? We use *spending undercapture* to describe a relative shortfall in the former share. The comparison takes proportional spending as a reference point. Districts may differ in prices, the availability of free attractions, opportunities to make purchases and the coverage of card transactions. Consequently, a shortfall alone cannot establish that a district is disadvantaged or that an additional visit would generate local income.

### 2.2 Exposure as a decision in tourism recommendation

A search engine allocates visibility whenever it chooses which attractions appear near the top of a results list. Singh and Joachims (2018) formalized this allocation problem by relating the exposure associated with ranking positions to the utility of a ranking for users. Their framework makes it possible to ask two questions about the same list. How closely do the results match the search, and which places receive the most prominent positions?

The choice of whose exposure matters is particularly important in tourism. Banerjee et al. (2023) distinguish fairness concerns across the different parties affected by tourism recommendations. A visitor may value convenience, a business may seek visibility, and residents may prefer fewer visitors at busy sites. Müllner et al. (2025) draw on tourism management research to show why such objectives require explicit interpretation before they can guide algorithm design. An increase in a district's visibility therefore needs to be evaluated against a stated objective and a defined group of beneficiaries.

We treat districts as the units over which exposure is assessed. Each listed attraction contributes an amount of modeled exposure to its district according to its rank. This choice permits comparison with district economic indicators, although it conceals differences among businesses and neighborhoods within the same district. Position weights represent assumed opportunities to be seen. Observed views, clicks and visits would require separate evidence.

### 2.3 Geographic dispersion and economic targeting

Tourism recommendation research has pursued several distinct reasons for changing where visitors direct their attention. Generosi et al. (2025) developed a platform in Sassoferrato, Italy, to connect travelers with local services and experiences in an inland area. Merinov and Ricci (2026) examined the trade-off between visitor satisfaction and overcrowding at urban attractions. Dalir (2026) used an agent-based model to study how changes in filtering and visibility can influence the distribution of demand across attractions and seasons. These studies illustrate why the same intervention can be judged differently depending on whether the objective is local discovery, congestion relief or the distribution of demand.

Transaction data have also informed tourism recommendations directly. Hong et al. (2023) learned patterns from Korean card transactions to recommend tourism services to visitor groups in particular locations. This establishes a precedent for using expenditure records to guide recommendations. The role of spending data in the Busan study differs. We use aggregate historical spending relative to activity to decide which districts receive additional weight when several attractions match a query.

The distinction has an empirical implication. A district with few catalogued attractions might capture a large share of spending relative to its visitor activity. A district with many attractions might capture comparatively little. An attraction-count rule would favor the former, while an undercapture rule could favor the latter. Comparing these rules on the same eligible attractions tests whether the economic indicator adds information beyond catalogue scarcity. Comparing both with text-based and district-based diversification also helps distinguish economic targeting from a general preference for variety.

### 2.4 How candidate selection limits the final ranking

A ranking policy can only promote attractions that survive the earlier search stages. Wang and Joachims (2023) demonstrated that candidate selection can leave a second-stage recommender unable to satisfy group fairness objectives. Tourism introduces an additional source of restriction because the availability of an attraction depends on the traveler's starting point and travel budget. The literature on tourist trip design addresses these constraints when selecting and sequencing visits to multiple places (Gavalas et al., 2014).

In the Busan experiment, each result represents a possible destination from a specified station. We retained attractions with a positive text match and a screened network distance from that origin. We then applied a distance limit of 5, 10, 15 or 25 km, or retained all screened distances in the no-cap condition. We kept up to 50 candidates in order of text similarity and required at least five for evaluation. Each policy returned up to ten alternatives. Even under the no-cap condition, an attraction without a screened distance could not enter the ranking.

This design measures eligibility under a pedestrian-network model. It evaluates individual origin–attraction pairs. It does not establish whether travelers could complete a multi-stop itinerary, whether a particular route was walkable on the ground or whether travelers would accept the distance. We assessed agreement with reference routing on the subset of sampled pairs for which comparison was possible.

### 2.5 Research gap

Park et al. (2025) linked differences in tourism expenditure across administrative areas in Busan to the types of destinations they contain. Hong et al. (2023) used Korean card transactions to recommend services to visitor groups. These studies give expenditure data two distinct roles, describing spatial patterns and learning visitor preferences. A third use follows from the destination management concerns discussed by Banerjee et al. (2023) and Müllner et al. (2025). A destination manager might use past spending relative to visitor activity to decide which districts should receive greater visibility. The studies reviewed here leave open whether this rule performs better in Busan than prioritizing districts with fewer catalogued attractions.

**Economic targeting.** Among eligible searches, does ranking by 2022–2024 spending undercapture produce a higher rank-weighted mean of 2025 undercapture than ranking by attraction scarcity on the same candidates? How much text similarity does each policy retain relative to the relevance-only ranking?

A second gap concerns the stage at which targeting opportunities are lost. Wang and Joachims (2023) show that initial candidate selection can prevent a later ranking from meeting fairness objectives. Research on tourist trip design examines how travel budgets constrain the selection and sequencing of destinations (Gavalas et al., 2014). Neither result quantifies how much district-level economic targeting remains possible when a single-destination search in Busan applies a modeled network screen and successive distance and list restrictions.

**Feasibility under screening.** For eligible scenarios, how does the maximum attainable targeting score change as we apply the network screen, the specified distance limit and the 50-candidate cutoff in sequence, holding list length and minimum total text similarity fixed? How far below the final maximum does the economic ranking fall?

The first question tests the value of the historical indicator against a geographic alternative. The second distinguishes opportunities removed by screening from those still available to the ranking policy. Both analyses condition on sufficient retrieval, so we report query coverage separately.

### 2.6 Contributions

This study makes three contributions to the evaluation of tourism recommendation systems.

1. **A district-level measure of economic targeting.** We link estimated foreign visitor activity and covered foreign-card tourism spending across Busan's 16 districts to a catalogue of 207 attractions. For districts with positive activity shares, the priority score equals the positive part of one minus the ratio of spending share to activity share. The measure identifies the direction and relative size of a shortfall while assigning zero priority to districts at or above proportional spending. It makes the economic objective explicit and permits direct comparison with attraction scarcity.

2. **A comparison across time and ranking policies.** We use 2022–2024 district scores to adjust text-based rankings and 2025 scores to evaluate which districts receive prominent positions. We compare the economic rule with relevance alone, attraction scarcity, district diversification and maximal marginal relevance on shared candidates. We report retained text similarity alongside search coverage. In the additional test using 48 AI-authored queries, only 10 yielded an eligible list in at least one scenario. Comparisons on that set therefore describe a limited subset of searches. This separates persistence of the economic signal over time from performance on additional search queries.

3. **An estimate of how much targeting remains feasible.** We define the *economic opportunity–recommendation feasibility gap* as the difference between two retrospective maximum targeting scores. One uses all positive text matches and the other uses the final eligible pool. For each scenario, both maxima preserve the returned list length and require at least the total text similarity achieved by the economic ranking. Intermediate comparisons describe changes in the maximum as each restriction is added in the specified order. A separate matched comparison varies the distance limit for the same query–origin pairs before the 50-candidate cutoff, holding list length and the similarity floor at their 5 km values. The difference between the final maximum and the achieved score then measures the room left for reranking under those conditions.

The contribution of this last comparison lies in measuring the size and location of the reductions. Removing candidates cannot improve the maximum when the other constraints are fixed. The calculation uses later economic information to construct a retrospective benchmark, so it cannot be interpreted as a ranking available to a traveler at the time of search. The study evaluates the feasibility of directing modeled exposure toward a stated economic objective. Whether visitors respond, spend more or change the distribution of local income remains an open empirical question.

---

> **Editorial note for Methods and Results • Remove before submission**
>
> The [route audit](../final_validation/README.md) reports 18 sampled pairs. Twelve were comparable. Three attraction endpoints exceeded the 100 m threshold for matching a point to the network, and three pairs had endpoints in separate components of the reconstructed undirected graph. Model and reference agreed on whether distance fell within 5 km for 11 of 12 comparable pairs and within each of 10, 15 and 25 km for 12 of 12. These counts measure threshold agreement. The reference may share OpenStreetMap inputs. No field validation is implied.
>
> The [experimental record](../README.md) distinguishes the sequential ceiling analysis from the matched distance analysis (17 query–origin pairs, 11 queries, 85 evaluations). The reported 18.55% is the relative difference between mean ceilings of 0.601013 and 0.489554 across the full sequence of restrictions. It cannot be attributed to walking distance alone. In the [additional query test](../final_validation/README.md), 36 of 38 unsuccessful queries had fewer than five positive text matches before network screening. The other two fell below the threshold at network screening under the best-origin, no-cap diagnostic. Reconcile these transcribed summaries with the original outputs before submission.

## References

Banerjee, A., Banik, P., & Wörndl, W. (2023). A review on individual and multistakeholder fairness in tourism recommender systems. *Frontiers in Big Data, 6*, 1168692. https://doi.org/10.3389/fdata.2023.1168692

Dalir, S. (2026). Can AI solve eco-economic challenges? Simulating the impact of AI systems on seasonality using agent-based modelling. *Information Systems Frontiers*. https://doi.org/10.1007/s10796-026-10818-z

Gavalas, D., Konstantopoulos, C., Mastakas, K., & Pantziou, G. (2014). A survey on algorithmic approaches for solving tourist trip design problems. *Journal of Heuristics, 20*, 291–328. https://doi.org/10.1007/s10732-014-9242-5

Generosi, A., Villafan, J. Y., Ferretti, M., & Mengoni, M. (2025). A recommender-based web platform to boost tourism in marginal territories. *Information Technology & Tourism, 27*, 797–831. https://doi.org/10.1007/s40558-025-00327-1

Hong, M., Chung, N., & Koo, C. (2023). Tourism recommendation based on word embedding from card transaction data. *Computer Science and Information Systems, 20*(3), 911–931. https://doi.org/10.2298/CSIS220620002H

Merinov, P., & Ricci, F. (2026). Positive-sum impact of multistakeholder recommendations for urban tourism. *Applied Soft Computing, 190*, 114582. https://doi.org/10.1016/j.asoc.2026.114582

Müllner, P., Schreuer, A., Kopeinik, S., Wieser, B., & Kowald, D. (2025). Multistakeholder fairness in tourism: What can algorithms learn from tourism management? *Frontiers in Big Data, 8*, 1632766. https://doi.org/10.3389/fdata.2025.1632766

Park, J., Oh, J., Son, S., Goo, B., & Park, J. (2025). Big data-driven classification of tourist destination and expenditure patterns in Busan metropolitan area: Emphasizing network connectivity and surrounding context. *Journal of Korea Planning Association, 60*(4), 173–187. https://doi.org/10.17208/jkpa.2025.08.60.4.173

Singh, A., & Joachims, T. (2018). Fairness of exposure in rankings. *Proceedings of the 24th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining*, 2219–2228. https://doi.org/10.1145/3219819.3220088

Wang, L., & Joachims, T. (2023). Uncertainty quantification for fairness in two-stage recommender systems. *Proceedings of the Sixteenth ACM International Conference on Web Search and Data Mining*, 940–948. https://doi.org/10.1145/3539597.3570469
