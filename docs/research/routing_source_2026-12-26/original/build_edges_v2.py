import osmium
import csv
import math
from pathlib import Path
from collections import Counter

base = Path.home() / "Desktop/Busan_OSM_2025"
p = base / "south-korea-250101.osm.pbf"
out = base / "pedestrian_edges_jan2025_v2.csv"
tmp = base / "pedestrian_edges_jan2025_v2.partial"

allowed = {
    "residential", "service", "footway",
    "path", "pedestrian", "living_street",
    "steps", "track", "unclassified",
    "secondary", "tertiary",
    "secondary_link", "tertiary_link"
}

public = {"yes", "designated", "permissive"}

def inside(n):
    return (
        n.location.valid()
        and 128.70 <= n.lon <= 129.35
        and 34.95 <= n.lat <= 35.45
    )

def distance(a, b):
    lat1, lat2 = map(math.radians, [a.lat, b.lat])
    dy = lat2 - lat1
    dx = math.radians(b.lon - a.lon)

    h = (math.sin(dy/2)**2 +
         math.cos(lat1)*math.cos(lat2)*
         math.sin(dx/2)**2)

    return 6371000 * 2 * math.asin(min(1, math.sqrt(h)))

class WalkNetwork(osmium.SimpleHandler):
    def __init__(self, writer):
        super().__init__()
        self.writer = writer
        self.blocked = set()
        self.nodes = set()
        self.ways = Counter()
        self.edges = 0
        self.length = 0

    def node(self, n):
        if not inside(n):
            return

        foot = n.tags.get("foot")
        access = n.tags.get("access")
        barrier = n.tags.get("barrier")

        if foot in public:
            return

        if (foot or access in {"no", "private"}
            or barrier not in {None, "bollard", "entrance"}):
            self.blocked.add(n.id)

    def way(self, w):
        t = w.tags
        kind = t.get("highway")
        foot = t.get("foot")
        access = t.get("access")

        if kind not in allowed:
            return

        if foot and foot not in public:
            return

        if access and access not in public and foot not in public:
            return

        if t.get("motorroad") == "yes" or t.get("area") == "yes":
            return

        if t.get("foot:conditional") or t.get("access:conditional"):
            return

        if t.get("oneway:foot") not in {None, "no"}:
            return

        nodes = list(w.nodes)
        used = False

        for a, b in zip(nodes[:-1], nodes[1:]):
            if not (inside(a) and inside(b)):
                continue

            if a.ref in self.blocked or b.ref in self.blocked:
                continue

            length = distance(a, b)

            if length <= 0 or a.ref == b.ref:
                continue

            self.writer.writerow([
                w.id, a.ref, b.ref,
                a.lat, a.lon, b.lat, b.lon,
                kind, round(length, 3)
            ])

            self.nodes.update([a.ref, b.ref])
            self.edges += 1
            self.length += length
            used = True

        if used:
            self.ways[kind] += 1

if out.exists():
    raise FileExistsError(out)

with tmp.open("w", newline="") as f:
    writer = csv.writer(f)

    writer.writerow([
        "way_id", "from_node", "to_node",
        "from_lat", "from_lon",
        "to_lat", "to_lon",
        "highway", "length_m"
    ])

    h = WalkNetwork(writer)
    h.apply_file(str(p), locations=True, idx="flex_mem")

if h.edges == 0:
    raise ValueError("No pedestrian edges found")

tmp.rename(out)

print("\nPEDESTRIAN NETWORK CREATED")
print("Selected ways:", sum(h.ways.values()))
print("Unique nodes:", len(h.nodes))
print("Network edges:", h.edges)
print("Segment length km:", round(h.length/1000, 2))
print("Saved:", out)
