import csv
import math
from pathlib import Path
from collections import defaultdict, Counter

base = Path.home() / "Desktop/Busan_OSM_2025"
p = base / "pedestrian_edges_jan2025_v2.csv"
out = base / "attraction_network_snapping.csv"

nodes = {}
parent = {}
size = {}

def find(x):
    if x not in parent:
        parent[x] = x
        size[x] = 1
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x

def union(a, b):
    a, b = find(a), find(b)
    if a == b:
        return
    if size[a] < size[b]:
        a, b = b, a
    parent[b] = a
    size[a] += size[b]

def distance(a, b, c, d):
    x = math.radians(c-a)
    y = math.radians(d-b)
    h = (math.sin(x/2)**2 +
         math.cos(math.radians(a)) *
         math.cos(math.radians(c)) *
         math.sin(y/2)**2)
    return 12742000 * math.asin(min(1, math.sqrt(h)))

with p.open() as f:
    for r in csv.DictReader(f):
        a = int(r["from_node"])
        b = int(r["to_node"])
        nodes[a] = (float(r["from_lat"]),
                    float(r["from_lon"]))
        nodes[b] = (float(r["to_lat"]),
                    float(r["to_lon"]))
        union(a, b)

components = Counter(find(n) for n in nodes)
largest = components.most_common(1)[0][0]

grid = defaultdict(list)

for n, (lat, lon) in nodes.items():
    grid[(math.floor(lat*100),
          math.floor(lon*100))].append(n)

with open("data/processed/busan_attractions.csv",
          encoding="utf-8-sig") as f:
    attractions = list(csv.DictReader(f))

results = []

for r in attractions:
    nearest = None
    best = float("inf")

    try:
        lat = float(r["latitude"])
        lon = float(r["longitude"])

        if not (-90 <= lat <= 90 and
                -180 <= lon <= 180):
            raise ValueError("Invalid coordinate")

        x = math.floor(lat*100)
        y = math.floor(lon*100)

        for i in range(x-2, x+3):
            for j in range(y-2, y+3):
                for n in grid[(i,j)]:
                    a,b = nodes[n]
                    d = distance(lat,lon,a,b)

                    if d < best:
                        best = d
                        nearest = n

    except (ValueError, TypeError):
        pass

    matched = nearest is not None and best <= 1000

    results.append({
        "attraction_id": r["uc_seq"],
        "district": r["district"],
        "node_id": nearest if matched else "",
        "snap_distance_m": round(best,2) if matched else "",
        "component": find(nearest) if matched else "",
        "largest_component": matched and find(nearest)==largest
    })

with out.open("x", newline="") as f:
    w = csv.DictWriter(f, fieldnames=results[0].keys())
    w.writeheader()
    w.writerows(results)

matched = [r for r in results if r["node_id"] != ""]

print("\nATTRACTION SNAPPING AUDIT")
print("Total attractions:", len(results))
print("Matched within 1000m:", len(matched))
print("Unmatched:", len(results)-len(matched))

for limit in [50,100,250,500]:
    print("Within", limit, "metres:",
          sum(r["snap_distance_m"] <= limit
              for r in matched))

print("Largest component attractions:",
      sum(r["largest_component"] for r in results))

print("\nAttractions requiring review:")
for r in results:
    if r["node_id"] == "" or r["snap_distance_m"] > 100:
        print(r["attraction_id"], r["district"],
              r["snap_distance_m"])

print("\nSaved:", out)
