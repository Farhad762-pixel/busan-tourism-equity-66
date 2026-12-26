import pandas as pd
import numpy as np
import shutil
from pathlib import Path
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

base = Path.home() / "Desktop/Busan_OSM_2025"
ev = Path.home() / "Busan_Research_Evidence"

temporal = pd.read_csv(
    ev / "temporal_validation_20261204_220648.csv"
).set_index("district")

previous = pd.read_csv(
    ev / "temporal_ranking_20261204_221001/policy_results.csv",
    dtype={"cap": str}
)

att = pd.read_csv(
    "data/processed/busan_attractions.csv"
)

teos = pd.read_csv(
    "results/tables/teos_primary_2024_2025.csv"
).set_index("district")

bench = pd.read_csv(
    "results/tables/rq2_benchmark_query_quality.csv"
).set_index("query_id")

keys = ["origin", "cap", "query_id"]

pairs = previous[keys].drop_duplicates()

assert len(pairs) == 318
assert pairs.query_id.nunique() == 31
assert len(att) == 207

routes = pd.read_csv(
    base / "walking_distances_jan2025.csv"
)

routes = pd.concat([
    routes[routes.origin != "Busan Station"],
    pd.read_csv(
        base / "busan_station_alternative_routes.csv"
    )
], ignore_index=True)

routes = routes[routes.status == "screened"]

assert not routes.duplicated(
    ["origin", "attraction_id"]
).any()

fields = [
    "main_title", "subtitle", "place",
    "district", "address", "transport_info"
]

texts = att[fields].fillna("").astype(str).agg(
    " ".join, axis=1
)

v = TfidfVectorizer(stop_words="english")
X = v.fit_transform(texts)

similarity = cosine_similarity(X)

districts = att.district.to_numpy()
ids = att.uc_seq.astype(int)

history = att.district.map(
    temporal.historical_2022_2024
).to_numpy()

target = att.district.map(
    temporal.evaluation_2025
).to_numpy()

counts = att.district.map(
    teos.official_attractions
).to_numpy()

geo = 1-counts/counts.max()

for x in [history, target, geo]:
    assert np.isfinite(x).all()

weights = [
    0.05, 0.1, 0.2, 0.4,
    0.8, 1.6, 3.2
]

mmr_weights = [
    0.99, 0.95, 0.9, 0.8,
    0.6, 0.4, 0.2
]

def diversify(pool, scores, alpha, mode):

    chosen = []
    remaining = list(pool)
    scale = max(scores[pool])

    while remaining and len(chosen) < 10:

        def value(i):

            relevance = scores[i]/scale

            if not chosen:
                redundancy = 0

            elif mode == "mmr":
                redundancy = max(
                    similarity[i,j]
                    for j in chosen
                )

            else:
                redundancy = sum(
                    districts[i] == districts[j]
                    for j in chosen
                )/len(chosen)

            return (
                alpha*relevance
                - (1-alpha)*redundancy
            )

        best = max(remaining, key=value)
        chosen.append(best)
        remaining.remove(best)

    return chosen

results = []

for r in pairs.itertuples(index=False):

    scores = cosine_similarity(
        v.transform([bench.loc[r.query_id,"query"]]),
        X
    ).ravel()

    d = routes[routes.origin == r.origin]

    distance = ids.map(
        d.set_index("attraction_id").network_distance_m
    ).to_numpy()

    cap = (
        np.inf if r.cap.lower() == "no cap"
        else float(r.cap.split()[0])*1000
    )

    ranked = np.argsort(-scores, kind="stable")

    pool = [
        i for i in ranked
        if scores[i] > 0
        and np.isfinite(distance[i])
        and distance[i] <= cap
    ][:50]

    assert len(pool) >= 5

    models = {
        ("relevance", 0.0): pool[:10]
    }

    for weight in weights:

        models[("economic", weight)] = sorted(
            pool,
            key=lambda i:
                -scores[i]*(1+weight*history[i])
        )[:10]

        models[("geographic", weight)] = sorted(
            pool,
            key=lambda i:
                -scores[i]*(1+weight*geo[i])
        )[:10]

    for alpha in mmr_weights:

        models[("mmr", alpha)] = diversify(
            pool, scores, alpha, "mmr"
        )

        models[("district_diversity", alpha)] = diversify(
            pool, scores, alpha, "district"
        )

    baseline = scores[pool[:10]].mean()

    for (policy, parameter), chosen in models.items():

        w = 1/np.log2(
            np.arange(2,len(chosen)+2)
        )

        results.append({
            "origin": r.origin,
            "cap": r.cap,
            "query_id": r.query_id,
            "policy": policy,
            "parameter": parameter,
            "weighted_need_2025":
                np.average(target[chosen],weights=w),
            "economic_exposure_pct":
                100*np.average(
                    target[chosen]>0,weights=w
                ),
            "relevance":
                scores[chosen].mean(),
            "retention_pct":
                100*scores[chosen].mean()/baseline,
            "district_diversity":
                len(set(districts[chosen])),
            "walking_distance_km":
                np.average(
                    distance[chosen],weights=w
                )/1000
        })

df = pd.DataFrame(results)

print("\nREPRODUCTION CHECK")

for current, old, parameter in [
    ("economic","historical_economic",0.8),
    ("geographic","geographic",0.8),
    ("relevance","relevance",0.0)
]:

    a = df[
        (df.policy == current)
        & (df.parameter == parameter)
    ]

    b = previous[previous.policy == old]

    m = a.merge(
        b,on=keys,validate="one_to_one",
        suffixes=("_new","_old")
    )

    assert len(m) == 318

    error = max(
        (
            m.weighted_need_2025
            - m.target_weighted_need
        ).abs().max(),
        (
            m.relevance_new
            - m.relevance_old
        ).abs().max()
    )

    print(current, "Maximum difference:", error)

    assert error < 1e-5

print("REPRODUCTION: PASS")

metrics = [
    "weighted_need_2025",
    "economic_exposure_pct",
    "retention_pct",
    "district_diversity",
    "walking_distance_km"
]

query_level = df.groupby(
    ["policy","parameter","query_id"]
)[metrics].mean().reset_index()

summary = query_level.groupby(
    ["policy","parameter"]
)[metrics].mean().reset_index()

print("\nALL MODEL SETTINGS")
print(summary.round(4).to_string(index=False))

reference = summary[
    (summary.policy == "economic")
    & (summary.parameter == 0.8)
].iloc[0]

print("\nFIXED ECONOMIC MODEL")
print(reference.to_string())

print("\nCOMPARATORS AT EQUAL OR HIGHER RELEVANCE")

eligible = summary[
    (summary.policy != "economic")
    & (
        summary.retention_pct
        >= reference.retention_pct-1e-9
    )
]

for policy, group in eligible.groupby("policy"):

    best = group.loc[
        group.weighted_need_2025.idxmax()
    ]

    print(
        policy,
        "parameter:",best.parameter,
        "retention:",round(best.retention_pct,4),
        "economic advantage:",
        round(
            reference.weighted_need_2025
            - best.weighted_need_2025,6
        )
    )

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
out = ev / f"stronger_baselines_{stamp}"
out.mkdir(exist_ok=False)

df.to_csv(out/"scenario_results.csv",index=False)
query_level.to_csv(out/"query_results.csv",index=False)
summary.to_csv(out/"model_summary.csv",index=False)

shutil.copyfile(__file__,out/"experiment.py")

print("\nEXPERIMENT COMPLETE")
print("Unique queries:",pairs.query_id.nunique())
print("Scenarios:",len(pairs))
print("Model settings:",len(summary))
print("Policy evaluations:",len(df))
print("Saved:",out)
