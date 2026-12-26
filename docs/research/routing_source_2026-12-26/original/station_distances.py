import csv
import math
import ast
import heapq
from pathlib import Path
from collections import defaultdict, Counter

base = Path.home() / "Desktop/Busan_OSM_2025"

script = Path(
    "experiments/accessibility/run_accessibility_experiment.py"
)

tree = ast.parse(script.read_text())

origins = next(
    ast.literal_eval(n.value)
    for n in tree.body
    if isinstance(n, ast.Assign)
    and any(isinstance(t, ast.Name)
            and t.id == "ORIGINS" for t in n.targets)
)

graph = defaultdict(list)
nodes = {}

with (base / "pedestrian_edges_jan2025_v2.csv").open() as f:
    for r in csv.DictReader(f):
        a = int(r["from_node"])
        b = int(r["to_node"])
        w = float(r["length_m"])

        if not math.isfinite(w) or w <= 0:
            raise ValueError("Invalid edge")

        graph[a].append((b, w))
        graph[b].append((a, w))

        nodes[a] = (float(r["from_lat"]),
                    float(r["from_lon"]))
        nodes[b] = (float(r["to_lat"]),
                    float(r["to_lon"]))

def distance(a, b, c, d):
    x = math.radians(c-a)
    y = math.radians(d-b)
    h = (math.sin(x/2)**2 +
         math.cos(math.radians(a)) *
         math.cos(math.radians(c)) *
         math.sin(y/2)**2)
    return 12742000 * math.asin(min(1, math.sqrt(h)))

def dijkstra(start):
    dist = {start: 0.0}
    queue = [(0.0, start)]

    while queue:
        cost, u = heapq.heappop(queue)

        if cost != dist[u]:
            continue

        for v, w in graph[u]:
            new = cost + w

            if new < dist.get(v, float("inf")):
                dist[v] = new
                heapq.heappush(queue, (new, v))

    return dist

with (base / "attraction_network_snapping.csv").open() as f:
    attractions = list(csv.DictReader(f))

results = []

for origin, (lat, lon) in origins.items():

    start = min(
        nodes,
        key=lambda n: distance(lat, lon, *nodes[n])
    )

    origin_snap = distance(lat, lon, *nodes[start])
    dist = dijkstra(start)
    counts = Counter()

    for r in attractions:
        node = int(r["node_id"]) if r["node_id"] else None
        walking = dist.get(node)
        snap = float(r["snap_distance_m"]) if node else None

        if walking is None:
            status = "unreachable"
        elif origin_snap > 100 or snap > 100:
            status = "review_required"
        else:
            status = "screened"

        counts[status] += 1

        results.append({
            "origin": origin,
            "attraction_id": r["attraction_id"],
            "district": r["district"],
            "origin_node": start,
            "origin_snap_m": round(origin_snap, 2),
            "attraction_snap_m": snap,
            "network_distance_m": round(walking, 2)
                if walking is not None else "",
            "status": status
        })

    print("\nORIGIN:", origin)
    print("Origin snap metres:", round(origin_snap, 2))
    print("Reachable:", len(attractions)-counts["unreachable"])
    print("Passed distance screening:", counts["screened"])
    print("Review required:", counts["review_required"])
    print("Unreachable:", counts["unreachable"])

out = base / "walking_distances_jan2025.csv"

with out.open("x", newline="") as f:
    w = csv.DictWriter(f, fieldnames=results[0].keys())
    w.writeheader()
    w.writerows(results)

print("\nROUTING COMPLETE")
print("Total combinations:", len(results))
print("Saved:", out)
