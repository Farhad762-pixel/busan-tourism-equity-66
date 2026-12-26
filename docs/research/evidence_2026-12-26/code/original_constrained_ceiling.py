import pandas as pd
import numpy as np
from pathlib import Path
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import coo_matrix

ev = Path.home() / "Busan_Research_Evidence"
outdir = Path(__file__).resolve().parent

# Load the previous completed ceiling experiment

files = list(ev.glob(
    "feasibility_ceiling_*/scenario_ceiling_results.csv"
))

assert files, "Previous ceiling results not found"

source = max(files, key=lambda p: p.stat().st_mtime)
old = pd.read_csv(source, dtype={"cap": str})

script = source.parent / "experiment.py"
code = script.read_text()

marker = "# 5. Evaluate every original scenario"
assert marker in code

# Reuse original data preparation only

env = {"__file__": str(script)}
exec(compile(code.split(marker)[0], str(script), "exec"), env)

pairs = env["pairs"]
att = env["att"]
routes = env["routes"]
ids = env["ids"]
history = env["history"]
target = env["target"]
bench = env["bench"]
v = env["v"]
X = env["X"]
cosine_similarity = env["cosine_similarity"]

assert len(pairs) == 318
assert pairs.query_id.nunique() == 31

# Exact economic optimization subject to relevance

def optimize(candidates, scores, k, floor):

    w = 1 / np.log2(np.arange(2, k + 2))
    w = w / w.sum()

    groups = [
        sorted(
            [i for i in candidates if target[i] == u],
            key=lambda i: -scores[i]
        )
        for u in sorted(
            set(target[candidates]), reverse=True
        )
    ]

    G = len(groups)
    N = (G + 1) * (k + 1)

    rr, cc, vv = [], [], []
    costs, selected = [], []

    for g, items in enumerate(groups):

        for j in range(k + 1):

            for t in range(min(len(items), k-j) + 1):

                if g == G-1 and j+t != k:
                    continue

                a = len(costs)
                pick = items[:t]

                costs.append(
                    -target[items[0]] * w[j:j+t].sum()
                )

                selected.append(pick)

                rr.extend([
                    g*(k+1)+j,
                    (g+1)*(k+1)+j+t,
                    N
                ])

                cc.extend([a, a, a])

                vv.extend([
                    1, -1, scores[pick].sum()
                ])

    A = coo_matrix(
        (vv, (rr, cc)),
        shape=(N+1, len(costs))
    ).tocsc()

    b = np.zeros(N)
    b[0] = 1
    b[-1] = -1

    result = milp(
        costs,
        integrality=np.ones(len(costs)),
        bounds=Bounds(0, 1),
        constraints=LinearConstraint(
            A,
            np.r_[b, floor-1e-10],
            np.r_[b, np.inf]
        ),
        options={
            "mip_rel_gap": 1e-9,
            "time_limit": 10
        }
    )

    if result.status != 0:
        raise RuntimeError(result.message)

    chosen = [
        i
        for a in np.flatnonzero(result.x > 0.5)
        for i in selected[a]
    ]

    assert len(chosen) == k
    assert scores[chosen].sum() >= floor-1e-7

    return float(np.dot(w, target[chosen]))

# Evaluate all original scenarios

results = []

for number, r in enumerate(
    pairs.itertuples(index=False), 1
):

    scores = cosine_similarity(
        v.transform([
            bench.loc[r.query_id, "query"]
        ]), X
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

    positive = ranked[scores[ranked] > 0]
    network = positive[np.isfinite(distance[positive])]
    reachable = network[distance[network] <= cap]
    pool = reachable[:50]

    k = min(10, len(pool))
    assert k >= 5

    actual = sorted(
        pool,
        key=lambda i:
            -scores[i]*(1+0.8*history[i])
    )[:k]

    floor = scores[actual].sum()

    w = 1/np.log2(np.arange(2,k+2))

    actual_score = np.average(
        target[actual], weights=w
    )

    row = {
        "origin": r.origin,
        "cap": r.cap,
        "query_id": r.query_id,
        "actual_economic": actual_score
    }

    cache = {}

    for name, candidates in [
        ("ceiling_A", positive),
        ("ceiling_B", network),
        ("ceiling_C", reachable),
        ("ceiling_D", pool)
    ]:

        key = tuple(candidates)

        if key not in cache:
            cache[key] = optimize(
                candidates, scores, k, floor
            )

        row[name] = cache[key]

    A, B, C, D = [
        row[f"ceiling_{x}"] for x in "ABCD"
    ]

    assert A >= B-1e-7
    assert B >= C-1e-7
    assert C >= D-1e-7
    assert D >= actual_score-1e-7

    row.update({
        "network_loss": A-B,
        "distance_loss": B-C,
        "pool_loss": C-D,
        "constrained_feasibility_gap": A-D,
        "remaining_ranking_gap": D-actual_score
    })

    results.append(row)

    if number % 20 == 0 or number == len(pairs):
        print("Completed:", number, "/", len(pairs), flush=True)

    pd.DataFrame(results).to_csv(
        outdir/"scenario_results.csv", index=False
    )

df = pd.DataFrame(results)

# Verify against previous experiment

m = df.merge(
    old,
    on=["origin","cap","query_id"],
    validate="one_to_one",
    suffixes=("_new","_old")
)

assert len(m) == 318

assert (
    m.actual_economic_new -
    m.actual_economic_old
).abs().max() < 1e-5

assert (
    m.ceiling_D <= m.ceiling_pool + 1e-7
).all()

# Statistical uncertainty

metrics = [
    "ceiling_A", "ceiling_B",
    "ceiling_C", "ceiling_D",
    "actual_economic",
    "constrained_feasibility_gap",
    "remaining_ranking_gap",
    "network_loss", "distance_loss", "pool_loss"
]

q = df.groupby("query_id")[metrics].mean()

rng = np.random.default_rng(42)
values = q.to_numpy()

boot = values[
    rng.integers(
        0, len(q), size=(10000,len(q))
    )
].mean(axis=1)

summary = []

for j, name in enumerate(metrics):

    lo, hi = np.percentile(
        boot[:,j], [2.5,97.5]
    )

    summary.append({
        "metric": name,
        "mean": values[:,j].mean(),
        "ci_lower": lo,
        "ci_upper": hi
    })

summary = pd.DataFrame(summary)

summary.to_csv(
    outdir/"bootstrap_summary.csv", index=False
)

q.to_csv(outdir/"query_results.csv")

print("\nRELEVANCE-CONSTRAINED CEILING")
print(summary.round(6).to_string(index=False))

print("\nREPRODUCTION: PASS")
print("Scenarios:", len(df))
print("Unique queries:", len(q))
print("Bootstrap repetitions: 10000")
print("EXPERIMENT COMPLETE")
print("Saved:", outdir)
