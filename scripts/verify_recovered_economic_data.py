"""Read-only local audit for the recovered 2022–2025 economic data.
Run from repo root. Python standard library only. Stops at the first failure.
No data downloads or writes. Source licensing/authenticity not tested.
"""
import csv
import io
import math
import re
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

BASE = Path("data/raw/direct_datalab")
PROCESSED = Path("data/processed")
TEOS = Path("results/tables/teos_primary_2024_2025.csv")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse(content):
    for encoding in ("utf-8-sig", "cp949"):
        try:
            text = content.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError("Unknown CSV encoding")
    return [{k.strip(): v.strip() for k, v in r.items()}
            for r in csv.DictReader(io.StringIO(text))]


def load(path):
    return parse(path.read_bytes())


def number(value):
    n = Decimal(value.replace(",", ""))
    require(n.is_finite() and n >= 0, "Invalid numeric value")
    return n


def pick(row, keyword):
    keys = [k for k in row if keyword in k]
    require(len(keys) == 1, f"Ambiguous column: {keyword}")
    return row[keys[0]]


def month(row):
    d = re.sub(r"\D", "", pick(row, "기준년월"))
    require(len(d) in (6, 8), f"Invalid date: {d}")
    y, m = int(d[:4]), int(d[4:6])
    require(2022 <= y <= 2025 and 1 <= m <= 12, f"Invalid date: {d}")
    return y, m


def source_values(rows, keyword):
    result = {}
    for r in rows:
        key = (month(r), r["지역"])
        require(key not in result, f"Duplicate source key: {key}")
        result[key] = number(pick(r, keyword))
    return result


def close(a, b):
    return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-9)


def main():
    teos = load(TEOS)
    districts = {r["district"] for r in teos}
    require(len(teos) == len(districts) == 16, "TEOS coverage")
    master = {}
    for r in load(PROCESSED / "busan_foreign_tourism_master_2022_2025.csv"):
        key = (r["district"], int(r["year"]), int(r["month_number"]))
        require(key not in master, f"Duplicate master key: {key}")
        master[key] = r
    expected = {(d, y, m) for d in districts
                for y in range(2022, 2026) for m in range(1, 13)}
    require(set(master) == expected, "Master district-month coverage")
    print("Master coverage: 768/768")

    for kind, keyword, target in (
        ("foreign_visitors", "방문자", "foreign_visitors"),
        ("foreign_spending", "관광소비액", "foreign_spending_million_krw"),
    ):
        panel = load(PROCESSED / f"{kind}_panel_2022_2025.csv")
        groups = defaultdict(list)
        keys = set()
        for r in panel:
            key = (r["district"], *month(r))
            require(key not in keys and key in master, f"{kind}: bad key {key}")
            keys.add(key)
            require(close(number(pick(r, keyword)), number(master[key][target])),
                    f"{kind}: master mismatch {key}")
            name = Path(r["source_file"]).name
            require(name.endswith(".csv"), f"Unexpected source filename: {name}")
            groups[name].append(r)
        require(keys == expected and len(groups) == 64, f"{kind}: coverage")
        archives = {p.name for p in (BASE / kind).glob("*.zip")}
        require(archives == {Path(s).with_suffix(".zip").name for s in groups},
                f"{kind}: archive inventory mismatch")
        for name, rows in groups.items():
            require(len(rows) == 12, f"{name}: expected 12 months")
            want = source_values(rows, keyword)
            extracted = BASE / "extracted" / kind / name
            require(source_values(load(extracted), keyword) == want,
                    f"{name}: extracted mismatch")
            archive = BASE / kind / Path(name).with_suffix(".zip")
            with zipfile.ZipFile(archive) as z:
                require(z.testzip() is None, f"{archive}: corrupt")
                matches = 0
                for entry in z.infolist():
                    if entry.filename.lower().endswith(".csv"):
                        try:
                            matches += int(source_values(parse(z.read(entry)), keyword) == want)
                        except (ValueError, KeyError, ArithmeticError, csv.Error):
                            continue
                require(matches == 1, f"{archive}: expected one matching CSV")
        print(f"{kind}: 64/64 archives, 64/64 CSVs, 768/768 panel values")

    attractions = load(PROCESSED / "busan_attractions.csv")
    require(len(attractions) == 207, "Attraction count")
    ids = [r["uc_seq"] for r in attractions]
    require(all(ids) and len(set(ids)) == 207, "Attraction IDs")
    require(all(r["latitude"] and r["longitude"] for r in attractions),
            "Blank attraction coordinates")
    counts = Counter(r["district"] for r in attractions)
    require(set(counts) == districts, "Attraction district coverage")

    totals = defaultdict(lambda: [Decimal(0), Decimal(0)])
    for (district, year, _), r in master.items():
        if year in (2024, 2025):
            totals[district][0] += number(r["foreign_visitors"])
            totals[district][1] += number(r["foreign_spending_million_krw"])
    v_sum = sum(v[0] for v in totals.values())
    s_sum = sum(v[1] for v in totals.values())
    passed = 0
    for r in teos:
        d = r["district"]
        v, s = totals[d]
        vs, ss = v / v_sum, s / s_sum
        ratio = ss / vs
        under = max(Decimal(0), 1 - ratio)
        c = counts[d]
        ready = (sum(n < c for n in counts.values())
                 + (sum(n == c for n in counts.values()) + 1) / 2) / 16
        for field, value in (
            ("foreign_visitors", v), ("foreign_spending_million_krw", s),
            ("official_attractions", c), ("visitor_share", vs),
            ("spending_share", ss), ("benefit_capture_ratio", ratio),
            ("economic_undercapture", under), ("tourism_supply_readiness", ready),
            ("teos_v1", math.sqrt(float(under) * ready)),
        ):
            require(close(r[field], value), f"{d}: mismatch {field}")
            passed += 1
    print(f"TEOS numerical comparisons: {passed}/144")
    print("PASS: local internal consistency (not source authenticity or model efficacy)")


if __name__ == "__main__":
    main()
