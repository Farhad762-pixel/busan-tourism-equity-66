"""Compare already-computed original and replay CSVs (no recalculation)."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

FILES = ("attraction_network_snapping.csv", "walking_distances_jan2025.csv",
         "busan_station_alternative_routes.csv")

def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--original", required=True, type=Path)
    p.add_argument("--reproduced", required=True, type=Path)
    args = p.parse_args()
    results = {}
    for name in FILES:
        a, b = args.original / name, args.reproduced / name
        ah, ar = read(a)
        bh, br = read(b)
        results[name] = {"original_rows": len(ar), "reproduced_rows": len(br),
                         "exact_csv_match": ah == bh and ar == br,
                         "original_sha256": digest(a), "reproduced_sha256": digest(b)}
    print(json.dumps(results, indent=2))
    if not all(r["exact_csv_match"] for r in results.values()):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
