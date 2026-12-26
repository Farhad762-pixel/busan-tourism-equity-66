"""Replay the recovered route pipeline using locally held inputs only."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ORIGINS = {
    "Busan Station": (35.1151, 129.0414),
    "Seomyeon Station": (35.1577, 129.0591),
    "Haeundae Station": (35.1631, 129.1589),
}
HERE = Path(__file__).resolve().parent
EDGE = "pedestrian_edges_jan2025_v2.csv"
PBF = "south-korea-250101.osm.pbf"
OUTPUTS = ["attraction_network_snapping.csv",
           "walking_distances_jan2025.csv",
           "busan_station_alternative_routes.csv"]


def digest(path):
    with path.open("rb") as f:
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
        return h.hexdigest()


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--edges", type=Path)
    source.add_argument("--pbf", type=Path)
    p.add_argument("--attractions", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path,
                   help="New private directory; refuses an existing directory")
    p.add_argument("--reference-dir", type=Path,
                   help="Optional original saved CSV directory for exact row comparison")
    args = p.parse_args()
    input_file = (args.edges or args.pbf).resolve(strict=True)
    catalog = args.attractions.resolve(strict=True)
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    dest = out / "Desktop/Busan_OSM_2025"
    dest.mkdir(parents=True)
    (out / "data/processed").mkdir(parents=True)
    (out / "experiments/accessibility").mkdir(parents=True)
    (out / "data/processed/busan_attractions.csv").symlink_to(catalog)
    # Recovered station script reads only this literal via ast; no old code is executed.
    (out / "experiments/accessibility/run_accessibility_experiment.py").write_text(
        "ORIGINS = " + repr(ORIGINS) + "\n", encoding="utf-8")
    (dest / (EDGE if args.edges else PBF)).symlink_to(input_file)
    env = dict(os.environ, HOME=str(out))
    scripts = ["connectivity_audit.py", "snap_attractions.py", "station_distances.py",
               "diagnose_station.py", "alternative_station.py"]
    if args.pbf:
        scripts.insert(0, "build_edges_v2.py")
    for script in scripts:
        subprocess.run([sys.executable, str(HERE / "original" / script)],
                       cwd=out, env=env, check=True)
    report = {"inputs_sha256": {input_file.name: digest(input_file),
                                 catalog.name: digest(catalog)},
              "edges_sha256": digest(dest / EDGE),
              "outputs": {}, "origin_coordinates": ORIGINS}
    all_match = True
    for name in OUTPUTS:
        actual = dest / name
        entry = {"rows": len(records(actual)), "sha256": digest(actual)}
        if args.reference_dir:
            ref = args.reference_dir / name
            if ref.is_file():
                entry["exact_row_match"] = records(actual) == records(ref)
                entry["reference_sha256"] = digest(ref)
                all_match &= entry["exact_row_match"]
            else:
                entry["exact_row_match"] = None
                all_match = False
        report["outputs"][name] = entry
    if args.reference_dir and args.pbf:
        ref = args.reference_dir / EDGE
        report["rebuilt_edges_match"] = ref.is_file() and digest(ref) == report["edges_sha256"]
        all_match &= report["rebuilt_edges_match"]
    (out / "replay_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    if args.reference_dir and not all_match:
        raise SystemExit("Reference comparison incomplete or differs; inspect report.")


if __name__ == "__main__":
    main()
