import csv
import math
import ast
from pathlib import Path
from collections import Counter

base = Path.home() / "Desktop/Busan_OSM_2025"

tree = ast.parse(Path(
    "experiments/accessibility/run_accessibility_experiment.py"
).read_text())

origins = next(
    ast.literal_eval(n.value)
    for n in tree.body
    if isinstance(n, ast.Assign)
    and any(isinstance(t, ast.Name)
            and t.id == "ORIGINS" for t in n.targets)
)

parent = {}
size = {}
nodes = {}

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

with (base / "pedestrian_edges_jan2025_v2.csv").open() as f:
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

def distance(a,b,c,d):
    x = math.radians(c-a)
    y = math.radians(d-b)
    h = (math.sin(x/2)**2 +
         math.cos(math.radians(a)) *
         math.cos(math.radians(c)) *
         math.sin(y/2)**2)
    return 12742000 * math.asin(min(1,math.sqrt(h)))

lat, lon = origins["Busan Station"]

nearest = min(nodes,
    key=lambda n: distance(lat,lon,*nodes[n]))

main = min(
    (n for n in nodes if find(n)==largest),
    key=lambda n: distance(lat,lon,*nodes[n])
)

print("\nBUSAN STATION DIAGNOSIS")
print("Original coordinates:", lat, lon)
print("Original nearest node:", nearest)
print("Original component size:", components[find(nearest)])
print("Original snap distance:", round(distance(lat,lon,*nodes[nearest]),2))

print("\nMAIN NETWORK CANDIDATE")
print("Node ID:", main)
print("Coordinates:", nodes[main])
print("Snap distance:", round(distance(lat,lon,*nodes[main]),2))
print("Component size:", components[find(main)])
