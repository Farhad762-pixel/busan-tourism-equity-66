import csv
import heapq
from pathlib import Path
from collections import defaultdict, Counter

base = Path.home() / "Desktop/Busan_OSM_2025"
start = 11068678418
graph = defaultdict(list)

with (base / "pedestrian_edges_jan2025_v2.csv").open() as f:
    for r in csv.DictReader(f):
        a = int(r["from_node"])
        b = int(r["to_node"])
        w = float(r["length_m"])
        graph[a].append((b,w))
        graph[b].append((a,w))

assert start in graph

dist = {start: 0.0}
queue = [(0.0, start)]

while queue:
    cost, u = heapq.heappop(queue)
    if cost != dist[u]:
        continue
    for v,w in graph[u]:
        new = cost + w
        if new < dist.get(v, float("inf")):
            dist[v] = new
            heapq.heappush(queue, (new,v))

with (base / "attraction_network_snapping.csv").open() as f:
    attractions = list(csv.DictReader(f))

results = []

for r in attractions:
    node = int(r["node_id"]) if r["node_id"] else None
    walking = dist.get(node)
    snap = float(r["snap_distance_m"]) if node else None

    status = "unreachable" if walking is None else (
        "review_required" if snap > 100 else "screened"
    )

    results.append({
        "origin": "Busan Station",
        "attraction_id": r["attraction_id"],
        "district": r["district"],
        "origin_node": start,
        "origin_snap_m": 72.6,
        "attraction_snap_m": snap,
        "network_distance_m": round(walking,2)
            if walking is not None else "",
        "status": status,
        "scenario": "unverified_alternative_origin"
    })

out = base / "busan_station_alternative_routes.csv"

with out.open("x", newline="") as f:
    w = csv.DictWriter(f, fieldnames=results[0].keys())
    w.writeheader()
    w.writerows(results)

counts = Counter(r["status"] for r in results)

print("BUSAN STATION ALTERNATIVE TEST")
print("Reachable nodes:", len(dist))
print("Reachable attractions:", 207-counts["unreachable"])
print("Passed screening:", counts["screened"])
print("Review required:", counts["review_required"])
print("Unreachable:", counts["unreachable"])
print("Saved:", out)
