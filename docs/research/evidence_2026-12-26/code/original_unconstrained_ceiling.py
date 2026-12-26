import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

base = Path.home() / "Desktop/Busan_OSM_2025"
ev = Path.home() / "Busan_Research_Evidence"
out = Path(__file__).resolve().parent

# 1. Load original research data

temporal = pd.read_csv(
    ev / "temporal_validation_20261204_220648.csv"
).set_index("district")

previous = pd.read_csv(
    ev / "temporal_ranking_20261204_221001/policy_results.csv",
    dtype={"cap": str}
)

original = pd.read_csv(
    ev / "stronger_baselines_20261204_224424/scenario_results.csv",
    dtype={"cap": str}
)

att = pd.read_csv(
    "data/processed/busan_attractions.csv"
)

bench = pd.read_csv(
    "results/tables/rq2_benchmark_query_quality.csv"
).set_index("query_id")

keys = ["origin", "cap", "query_id"]
pairs = previous[keys].drop_duplicates()

assert len(att) == 207
assert len(pairs) == 318
assert pairs.query_id.nunique() == 31
assert att.uc_seq.is_unique

# 2. Reconstruct original route eligibility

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

# 3. Reconstruct original TF-IDF model

fields = [
    "main_title", "subtitle", "place",
    "district", "address", "transport_info"
]

texts = att[fields].fillna("").astype(str).agg(
    " ".join, axis=1
)

v = TfidfVectorizer(stop_words="english")
X = v.fit_transform(texts)

ids = att.uc_seq.astype(int)

history = att.district.map(
    temporal.historical_2022_2024
).to_numpy()

target = att.district.map(
    temporal.evaluation_2025
).to_numpy()

assert np.isfinite(history).all()
assert np.isfinite(target).all()
assert ((target >= 0) & (target <= 1)).all()

# 4. Define economic exposure and ceiling

def exposure(chosen):
    w = 1 / np.log2(
        np.arange(2, len(chosen) + 2)
    )
    return np.average(target[chosen], weights=w)

def ceiling(candidates, k):
    chosen = sorted(
        candidates,
        key=lambda i: -target[i]
    )[:k]

    assert len(chosen) == k
    return exposure(chosen)

# 5. Evaluate every original scenario

results = []

for r in pairs.itertuples(index=False):

    scores = cosine_similarity(
        v.transform([
            bench.loc[r.query_id, "query"]
        ]),
        X
    ).ravel()

    d = routes[routes.origin == r.origin]

    distance = ids.map(
        d.set_index("attraction_id").network_distance_m
    ).to_numpy()

    cap = (
        np.inf if r.cap.lower() == "no cap"
        else float(r.cap.split()[0]) * 1000
    )

    ranked = np.argsort(
        -scores, kind="stable"
    )

    positive = ranked[scores[ranked] > 0]

    network = positive[
        np.isfinite(distance[positive])
    ]

    reachable = network[
        distance[network] <= cap
    ]

    pool = reachable[:50]

    assert len(pool) >= 5

    k = min(10, len(pool))

    baseline = pool[:k]

    economic = sorted(
        pool,
        key=lambda i:
            -scores[i] * (1 + 0.8 * history[i])
    )[:k]

    A = ceiling(positive, k)
    B = ceiling(network, k)
    C = ceiling(reachable, k)
    D = ceiling(pool, k)

    actual = exposure(economic)
    original_baseline = exposure(baseline)

    assert A >= B - 1e-10
    assert B >= C - 1e-10
    assert C >= D - 1e-10
    assert D >= actual - 1e-10

    results.append({
        "origin": r.origin,
        "cap": r.cap,
        "query_id": r.query_id,
        "list_size": k,
        "positive_candidates": len(positive),
        "network_candidates": len(network),
        "distance_candidates": len(reachable),
        "pool_candidates": len(pool),
        "ceiling_unrestricted": A,
        "ceiling_network": B,
        "ceiling_distance": C,
        "ceiling_pool": D,
        "actual_economic": actual,
        "relevance_baseline": original_baseline,
        "network_loss": A - B,
        "distance_loss": B - C,
        "pool_loss": C - D,
        "total_feasibility_gap": A - D,
        "ranking_gap": D - actual,
        "retention_pct":
            100 * scores[economic].mean()
            / scores[baseline].mean()
    })

df = pd.DataFrame(results)

# 6. Verify against original experiment

old = original[
    (original.policy == "economic")
    & np.isclose(original.parameter, 0.8)
]

m = df.merge(
    old,
    on=keys,
    validate="one_to_one",
    suffixes=("_new", "_old")
)

assert len(m) == 318

economic_error = (
    m.actual_economic
    - m.weighted_need_2025
).abs().max()

relevance_error = (
    m.retention_pct_new
    - m.retention_pct_old
).abs().max()

assert economic_error < 1e-5
assert relevance_error < 1e-5

print("\nORIGINAL EXPERIMENT VERIFICATION")
print("Economic score error:", economic_error)
print("Relevance retention error:", relevance_error)
print("REPRODUCTION: PASS")

# 7. Query-level statistical analysis

metrics = [
    "ceiling_unrestricted",
    "ceiling_network",
    "ceiling_distance",
    "ceiling_pool",
    "actual_economic",
    "relevance_baseline",
    "network_loss",
    "distance_loss",
    "pool_loss",
    "total_feasibility_gap",
    "ranking_gap",
    "retention_pct"
]

query = df.groupby("query_id")[metrics].mean()

rng = np.random.default_rng(42)
values = query.to_numpy()
n = len(query)

boot = values[
    rng.integers(0, n, size=(10000, n))
].mean(axis=1)

summary = []

print("\nECONOMIC FEASIBILITY CEILING RESULTS")

for j, name in enumerate(metrics):

    mean = values[:, j].mean()

    lo, hi = np.percentile(
        boot[:, j], [2.5, 97.5]
    )

    summary.append({
        "metric": name,
        "mean": mean,
        "ci_lower": lo,
        "ci_upper": hi
    })

    print(name)
    print(
        f"  Mean: {mean:.6f}"
        f" | 95% CI: {lo:.6f} to {hi:.6f}"
    )

by_cap = df.groupby(
    ["cap", "query_id"]
)[metrics].mean().groupby("cap").mean()

# 8. Save all research evidence

df.to_csv(
    out / "scenario_ceiling_results.csv",
    index=False
)

query.to_csv(
    out / "query_level_results.csv"
)

pd.DataFrame(summary).to_csv(
    out / "bootstrap_summary.csv",
    index=False
)

by_cap.to_csv(
    out / "distance_limit_summary.csv"
)

print("\nEXPERIMENT COMPLETE")
print("Scenarios:", len(df))
print("Unique queries:", n)
print("Bootstrap repetitions: 10000")
print("Saved:", out)
