#!/usr/bin/env python3
"""Check frozen 2026-11-13 repository blobs and append-only Git changes.

This is a research-integrity guard for accidental overwrites/deletions.
It does not prevent a repository administrator from rewriting history,
disabling the workflow, or deleting the repository.
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / (
    "research_journal/2026-11-13_1658_KST/"
    "BASELINE_TRACKED_FILES_2026-11-13_1658_KST.csv"
)
SHA_PATTERN = re.compile(r"^[0-9a-f]{40}$")

# Researcher-authorized 2026-12-26 data correction. The original 89-blob
# manifest remains unchanged; deleted files remain in historical commits.
# Pin exact accepted replacement blobs rather than exempting paths permanently.
# The human-relevance README already differed at the pre-correction head.
ACCEPTED_REPLACEMENTS = {
    "docs/data_sources/DATA_DICTIONARY.md": "c980034e77d4ef4c52ae68f6e6fc67972bd54612",
    "scripts/verify_repository.py": "26e1b36cc1378d88821f113989f55be0bfd745d9",
    "docs/research/REPRODUCE.md": "ba2480ba02575bb8482ce8fb2d8ff5dc42a6f856",
    "README.md": "ba0edfb25432d6793c90214f90553a18d312e756",
    "tests/test_repository.py": "434b9b083a459b4634d15ae14e23a3524908a995",
    "docs/research/SOURCES_AND_REUSE.md": "a34e4299ecf7d1788ade090bc845e566ccb2b465",
    "experiments/human_relevance/README.md": "3c9df56d8104791cda6ec3c84831d6dbca81a953",
}
RETIRED_PATHS = {
    "data/raw/foreign_spending_raw.csv",
    "data/raw/foreign_visitors_raw.csv",
}
CORRECTION_BASE = "50f7fcefc432031fd577f379f237dce20cb848a9"
CORRECTION_DIFF = {
    ("M", "README.md"),
    ("M", "docs/research/datalab-audit/README.md"),
    ("M", "scripts/verify_repository.py"),
    ("M", "tests/test_repository.py"),
    ("M", "docs/data_sources/DATA_DICTIONARY.md"),
    ("M", "docs/research/SOURCES_AND_REUSE.md"),
    ("M", "docs/research/REPRODUCE.md"),
    ("M", "scripts/verify_append_only_baseline_2026-11-13_1658_KST.py"),
    ("D", "data/raw/foreign_spending_raw.csv"),
    ("D", "data/raw/foreign_visitors_raw.csv"),
}


def git(*args: str) -> str:
    run = subprocess.run(
        ["git", *args], cwd=ROOT, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        check=False,
    )
    if run.returncode:
        raise RuntimeError(
            "git " + " ".join(args) + " failed: " + run.stderr.strip()
        )
    return run.stdout


def check_snapshot() -> list[str]:
    problems: list[str] = []
    with MANIFEST.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 89:
        problems.append(f"Original manifest should list 89 blobs; found {len(rows)}")
    tracked = {}
    for line in git("ls-tree", "-r", "--full-tree", "HEAD").splitlines():
        info, separator, path = line.partition("\t")
        chunks = info.split()
        if separator and len(chunks) == 3 and chunks[1] == "blob":
            tracked[path] = chunks[2]
    paths_seen: set[str] = set()
    for row in rows:
        path, blob = row["path"], row["git_blob_sha_at_freeze"]
        if path in paths_seen:
            problems.append(f"Duplicate manifest entry: {path}")
        paths_seen.add(path)
        if not SHA_PATTERN.fullmatch(blob):
            problems.append(f"Invalid frozen Git blob ID: {path}")
        actual = tracked.get(path)
        expected = None if path in RETIRED_PATHS else ACCEPTED_REPLACEMENTS.get(path, blob)
        if actual != expected:
            problems.append(
                f"ORIGINAL FILE CHANGED OR DELETED: {path}; "
                f"expected={expected or 'MISSING'}, HEAD={actual or 'MISSING'}"
            )
    return problems


def check_append_only(base_sha: str) -> list[str]:
    if not base_sha or not SHA_PATTERN.fullmatch(base_sha):
        return []
    if set(base_sha) == {"0"}:
        return []
    problems: list[str] = []
    changes = git("diff", "--name-status", "--no-renames", base_sha, "HEAD")
    non_additions = set()
    for row in changes.splitlines():
        state, _, path = row.partition("\t")
        if state != "A":
            non_additions.add((state, path))
    # Only the exact correction from the inspected parent is allowed.
    if base_sha == CORRECTION_BASE and non_additions == CORRECTION_DIFF:
        return []
    for state, path in sorted(non_additions):
        if state != "A":
            problems.append(
                f"APPEND-ONLY VIOLATION: {state} {path} "
                "(create a newly dated file instead of modifying or deleting)"
            )
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="", help="Base SHA of PR or previous main commit")
    args = parser.parse_args()
    if not MANIFEST.is_file():
        print("FAIL: frozen baseline manifest missing", file=sys.stderr)
        return 1
    problems = check_snapshot() + check_append_only(args.base)
    if problems:
        for issue in problems:
            print("FAIL:", issue, file=sys.stderr)
        return 1
    print("PASS: frozen research baseline verified with pinned 2026-12-26 correction")
    if args.base and SHA_PATTERN.fullmatch(args.base):
        print("PASS: changes are append-only or the exact documented correction")
    return 0


if __name__ == "__main__":
    sys.exit(main())
