from pathlib import Path
import pandas as pd
import numpy as np
import hashlib
import shutil
import matplotlib.pyplot as plt

ev = Path.home() / "Busan_Research_Evidence"
out = Path(__file__).resolve().parent

# 1. Verify and freeze the new benchmark

files = list(ev.glob(
    "heldout_benchmark_*/heldout_queries_draft.csv"
))

assert files, "New benchmark not found"

source = max(files, key=lambda p: p.parent.name)
folder = source.parent

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

assert sha(source) == (
    folder/"draft_queries_sha256.txt"
).read_text().strip()

audit = pd.read_csv(
    folder/"query_overlap_audit.csv"
)

assert len(audit) == 48
assert audit.exact_duplicate.astype(str).str.lower().eq("false").all()

queries = pd.read_csv(source)

assert len(queries) == 48
assert queries.query_id.is_unique
assert queries["query"].nunique() == 48
assert queries.category.nunique() == 12

shutil.copyfile(
    source, out/"frozen_queries.csv"
)

# 2. Verify original model

script = ev / (
    "stronger_baselines_20261204_224424/"
    "experiment.py"
)

assert sha(script) == (
    folder/"frozen_model_sha256.txt"
).read_text().strip()

shutil.copyfile(
    script, out/"original_model.py"
)

shutil.copyfile(
    folder/"evaluation_protocol.txt",
    out/"evaluation_protocol.txt"
)

# 3. Record input fingerprints

base = Path.home()/"Desktop/Busan_OSM_2025"

inputs = [
    source,
    script,
    ev/"temporal_validation_20261204_220648.csv",
    ev/"temporal_ranking_20261204_221001/policy_results.csv",
    base/"walking_distances_jan2025.csv",
    base/"busan_station_alternative_routes.csv",
    Path("data/processed/busan_attractions.csv"),
    Path("results/tables/teos_primary_2024_2025.csv"),
    Path("results/tables/rq2_benchmark_query_quality.csv")
]

pd.DataFrame([
    {"file":str(p.resolve()),"sha256":sha(p)}
    for p in inputs
]).to_csv(
    out/"input_fingerprints.csv",index=False
)

# 4. Reuse original model preparation

code = script.read_text()

marker = "\nresults = []\n"
assert marker in code

env = {"__file__":str(script)}

exec(
    compile(code.split(marker)[0],
            str(script),"exec"),
    env
)

att = env["att"]
routes = env["routes"]
ids = env["ids"]
history = env["history"]
target = env["target"]
geo = env["geo"]
districts = env["districts"]
v = env["v"]
X = env["X"]
diversify = env["diversify"]
cosine_similarity = env["cosine_similarity"]

assert len(att) == 207

origins = [
    "Busan Station",
    "Seomyeon Station",
    "Haeundae Station"
]

assert set(origins).issubset(set(routes.origin))

caps = [5,10,15,25,np.inf]

results = []
coverage = []

# 5. Evaluate all planned scenarios

for q in queries.itertuples(index=False):

    scores = cosine_similarity(
        v.transform([q.query]), X
    ).ravel()

    ranked = np.argsort(
        -scores,kind="stable"
    )

    for origin in origins:

        d = routes[routes.origin == origin]

        distance = ids.map(
            d.set_index("attraction_id")
            .network_distance_m
        ).to_numpy()

        for cap in caps:

            label = (
                "No cap" if np.isinf(cap)
                else str(cap)+" km"
            )

            pool = [
                i for i in ranked
                if scores[i] > 0
                and np.isfinite(distance[i])
                and distance[i] <= cap*1000
            ][:50]

            eligible = len(pool) >= 5

            record = {
                "query_id":q.query_id,
                "category":q.category,
                "origin":origin,
                "cap":label,
                "positive_matches":int(
                    (scores > 0).sum()
                ),
                "candidate_count":len(pool),
                "eligible":eligible,
                "status":(
                    "eligible" if eligible
                    else "insufficient_candidates"
                )
            }

            coverage.append(record)

            if not eligible:
                continue

            # Frozen model settings

            models = {
                "relevance":pool[:10],

                "economic":sorted(
                    pool,
                    key=lambda i:
                        -scores[i]*(1+0.8*history[i])
                )[:10],

                "geographic":sorted(
                    pool,
                    key=lambda i:
                        -scores[i]*(1+0.8*geo[i])
                )[:10],

                "district_diversity":diversify(
                    pool,scores,0.8,"district"
                ),

                "mmr":diversify(
                    pool,scores,0.99,"mmr"
                )
            }

            baseline = scores[pool[:10]].mean()

            for policy,chosen in models.items():

                w = 1/np.log2(
                    np.arange(2,len(chosen)+2)
                )

                results.append({
                    **record,
                    "policy":policy,

                    "weighted_need_2025":
                        np.average(
                            target[chosen],weights=w
                        ),

                    "economic_exposure_pct":
                        100*np.average(
                            target[chosen]>0,weights=w
                        ),

                    "retention_pct":
                        100*scores[chosen].mean()
                        /baseline,

                    "district_diversity":
                        len(set(districts[chosen])),

                    "walking_distance_km":
                        np.average(
                            distance[chosen],weights=w
                        )/1000,

                    "recommended_ids":
                        ";".join(
                            str(ids.iloc[i])
                            for i in chosen
                        )
                })

# 6. Record successful and unsuccessful searches

c = pd.DataFrame(coverage)
df = pd.DataFrame(results)

assert len(c) == 720
assert len(df) == int(c.eligible.sum())*5

c.to_csv(
    out/"scenario_coverage.csv",index=False
)

df.to_csv(
    out/"scenario_results.csv",index=False
)

eligible_queries = c.loc[
    c.eligible,"query_id"
].nunique()

print("\nNEW QUERY COVERAGE")
print("Total queries:",len(queries))
print("Queries with eligible scenarios:",eligible_queries)
print("Queries without eligible scenarios:",48-eligible_queries)
print("Planned scenarios:",len(c))
print("Eligible scenarios:",int(c.eligible.sum()))
print("Excluded scenarios:",int((~c.eligible).sum()))
print("Scenario coverage:",round(100*c.eligible.mean(),2),"%")

coverage_cap = c.groupby("cap")[
    "eligible"
].agg(["sum","count","mean"])

coverage_category = c.groupby("category")[
    "eligible"
].agg(["sum","count","mean"])

coverage_cap.to_csv(
    out/"coverage_by_distance.csv"
)

coverage_category.to_csv(
    out/"coverage_by_category.csv"
)

print("\nCOVERAGE BY DISTANCE")
print(coverage_cap.round(4).to_string())

if df.empty:
    raise SystemExit(
        "No eligible scenarios. Coverage saved."
    )

# 7. Equal weighting across eligible queries

metrics = [
    "weighted_need_2025",
    "economic_exposure_pct",
    "retention_pct",
    "district_diversity",
    "walking_distance_km"
]

q = df.groupby(
    ["policy","query_id"]
)[metrics].mean().reset_index()

summary = q.groupby("policy")[metrics].mean()

q.to_csv(
    out/"query_results.csv",index=False
)

summary.to_csv(out/"model_summary.csv")

print("\nNEW QUERY MODEL COMPARISON")
print(summary.round(6).to_string())

# 8. Paired bootstrap comparisons

intervals = []
rng = np.random.default_rng(42)

for metric in metrics:

    wide = q.pivot(
        index="query_id",
        columns="policy",
        values=metric
    ).sort_index()

    assert wide.notna().all().all()

    for comparator in [
        "geographic",
        "relevance",
        "district_diversity",
        "mmr"
    ]:

        gain = (
            wide.economic-wide[comparator]
        ).to_numpy()

        boot = gain[
            rng.integers(
                0,len(gain),
                size=(10000,len(gain))
            )
        ].mean(axis=1)

        lo,hi = np.percentile(
            boot,[2.5,97.5]
        )

        intervals.append({
            "comparator":comparator,
            "metric":metric,
            "mean_difference":gain.mean(),
            "ci_lower":lo,
            "ci_upper":hi
        })

ci = pd.DataFrame(intervals)

ci.to_csv(
    out/"paired_bootstrap.csv",index=False
)

print("\nECONOMIC TARGETING ADVANTAGE")
print(ci[
    ci.metric == "weighted_need_2025"
].round(6).to_string(index=False))

# 9. Scientific visualization

order = [
    "economic",
    "geographic",
    "district_diversity",
    "mmr",
    "relevance"
]

plot = summary.loc[order]

fig,ax = plt.subplots(figsize=(9,5))

bars = ax.barh(
    [
        "Economic-aware",
        "Geographic balancing",
        "District diversity",
        "MMR",
        "Relevance only"
    ],
    plot.weighted_need_2025,
    color="#147D83"
)

ax.bar_label(bars,fmt="%.4f",padding=4)
ax.invert_yaxis()
ax.set_xlim(0,1)
ax.set_xlabel("Weighted 2025 economic-targeting score")
ax.set_title("Frozen-model evaluation on new queries")
ax.grid(axis="x",alpha=0.2)
ax.set_axisbelow(True)

fig.tight_layout()

for ext in ["png","pdf"]:
    fig.savefig(
        out/f"figure_19_new_query_evaluation.{ext}",
        dpi=300,bbox_inches="tight"
    )

plt.close(fig)

print("\nNEW QUERY EXPERIMENT COMPLETE")
print("Frozen model verification: PASS")
print("Policy evaluations:",len(df))
print("Eligible unique queries:",eligible_queries)
print("Bootstrap repetitions: 10000")
print("Saved:",out)
