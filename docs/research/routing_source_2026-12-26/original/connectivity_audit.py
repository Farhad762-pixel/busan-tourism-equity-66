import csv
import math
from pathlib import Path
from collections import Counter

p = Path.home() / "Desktop/Busan_OSM_2025/pedestrian_edges_jan2025_v2.csv"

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

edges = 0
invalid = 0

with p.open() as f:
    for r in csv.DictReader(f):
        edges += 1
        a = int(r["from_node"])
        b = int(r["to_node"])
        length = float(r["length_m"])

        if not math.isfinite(length) or length <= 0 or a == b:
            invalid += 1
            continue

        union(a, b)

components = Counter(find(n) for n in parent)
largest = max(components.values())

print("\nNETWORK CONNECTIVITY AUDIT")
print("Total edges:", edges)
print("Unique nodes:", len(parent))
print("Invalid edges:", invalid)
print("Connected components:", len(components))
print("Largest component nodes:", largest)
print("Largest component coverage:", round(100*largest/len(parent), 2), "%")
print("Five largest components:", components.most_common(5))
print("File size MB:", round(p.stat().st_size/1024**2, 2))
