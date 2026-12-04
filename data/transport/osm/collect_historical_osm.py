#!/usr/bin/env python3
"""Sequential historical OSM collector. Python 3 standard library only.
OSM data (c) OpenStreetMap contributors, ODbL 1.0.
https://www.openstreetmap.org/copyright
"""
import argparse
import datetime as dt
import gzip
import hashlib
import json
import os
from pathlib import Path
import time
import urllib.parse
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET

SNAPSHOT = "2025-03-15T00:00:00Z"
API = "https://overpass-api.de/api/interpreter"
DAILY_BYTES = 400_000_000
MAX_RESPONSE = 50_000_000
DAILY_REQUESTS = 200
MIN_GAP = 15

def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def sha(data):
    return hashlib.sha256(data).hexdigest()

def atomic(path, data):
    part = path.with_name(path.name + ".part")
    part.write_bytes(data)
    part.replace(path)

def save_json(path, value):
    atomic(path, (json.dumps(value, indent=2, ensure_ascii=False)+"\n").encode())

def query(tile):
    b = ",".join(str(v) for v in tile["bbox"])
    return f'[out:xml][timeout:180][date:"{SNAPSHOT}"];\nway["highway"]({b});\n(._;>;);\nout meta;\n'

def validate(raw, tile):
    root = ET.fromstring(raw)
    if root.tag != "osm" or root.find("remark") is not None or root.find("error") is not None:
        raise ValueError("Not a complete OSM response; inspect server message.")
    meta = root.find("meta")
    if meta is None or not meta.get("osm_base"):
        raise ValueError("Missing Overpass source metadata.")
    nodes, ways = {}, {}
    for e in root:
        if e.tag not in ("node", "way"):
            continue
        oid = e.attrib["id"]
        timestamp = e.get("timestamp")
        if not timestamp or not e.get("version"):
            raise ValueError("Missing historical element metadata.")
        if dt.datetime.fromisoformat(timestamp.replace("Z","+00:00")) > dt.datetime.fromisoformat(SNAPSHOT.replace("Z","+00:00")):
            raise ValueError("Element modified after requested historical date.")
        target = nodes if e.tag == "node" else ways
        if oid in target:
            raise ValueError("Duplicate element ID within tile.")
        target[oid] = e
    south, west, north, east = tile["bbox"]
    for w in ways.values():
        refs = [e.attrib["ref"] for e in w.findall("nd")]
        if len(refs) < 2 or any(r not in nodes for r in refs):
            raise ValueError("Invalid way or missing referenced node.")
        if not any(south <= float(nodes[r].attrib["lat"]) <= north and west <= float(nodes[r].attrib["lon"]) <= east for r in refs):
            raise ValueError("Way has no node inside query tile.")
        if not any(t.get("k") == "highway" for t in w.findall("tag")):
            raise ValueError("Unexpected non-highway way.")
    # Strip contributor metadata from research copy, retain version and timestamp.
    for e in list(nodes.values()) + list(ways.values()):
        for k in ("uid","user","changeset"):
            e.attrib.pop(k, None)
    clean = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    return clean, len(nodes), len(ways), meta.get("osm_base")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--plan", type=Path, default=Path(__file__).with_name("busan_tiles_20250315.json"))
    p.add_argument("--output", type=Path, default=Path.home()/"Desktop"/"Busan_OSM_2025")
    p.add_argument("--limit", type=int, default=138, help="Maximum new tiles this run; use 1 for first test.")
    p.add_argument("--verify-only", action="store_true")
    args = p.parse_args()
    plan_bytes = args.plan.read_bytes()
    plan = json.loads(plan_bytes)
    if plan["snapshot_utc"] != SNAPSHOT or len(plan["tiles"]) != 138:
        raise ValueError("Unexpected plan.")
    tiles = sorted(plan["tiles"], key=lambda t: (t["id"] != "tile_054",t["id"]))
    if len({t["id"] for t in tiles}) != len(tiles):
        raise ValueError("Duplicate planned tile.")
    out = args.output.expanduser()
    raw_dir, share = out/"raw_private", out/"shareable"
    raw_dir.mkdir(parents=True,exist_ok=True)
    share.mkdir(parents=True,exist_ok=True)
    atomic(share/"busan_tiles_20250315.json", plan_bytes)
    atomic(share/"ATTRIBUTION.txt", b"Data (c) OpenStreetMap contributors, ODbL 1.0.\nhttps://www.openstreetmap.org/copyright\nhttps://opendatacommons.org/licenses/odbl/1-0/\n")
    ledger_file = out/"request_ledger.json"
    ledger = json.loads(ledger_file.read_text()) if ledger_file.exists() else []
    done, pending = [], []
    for tile in tiles:
        name = tile["id"]
        receipt = share/(name+".json")
        geo = share/(name+".osm.gz")
        original = raw_dir/(name+".osm.gz")
        if receipt.exists():
            rec = json.loads(receipt.read_text())
            if rec["query"] != query(tile) or rec["plan_sha256"] != sha(plan_bytes):
                raise ValueError("Existing receipt does not match current plan: "+name)
            if sha(geo.read_bytes()) != rec["shareable_gzip_sha256"]:
                raise ValueError("Saved tile checksum mismatch: "+name)
            if sha(original.read_bytes()) != rec["original_gzip_sha256"]:
                raise ValueError("Original checksum mismatch: "+name)
            done.append(name)
        else:
            pending.append(tile)
    print(f"Verified saved tiles: {len(done)}/{len(tiles)}",flush=True)
    if args.verify_only:
        return
    count=0
    for tile in pending:
        if count >= args.limit:
            break
        day = now()[:10]
        today = [x for x in ledger if x["utc"].startswith(day)]
        if len(today) >= DAILY_REQUESTS or sum(x["bytes_reserved"] for x in today)+MAX_RESPONSE > DAILY_BYTES:
            print("Conservative daily budget reached. Resume on a later UTC day.",flush=True)
            break
        if ledger:
            last = dt.datetime.fromisoformat(ledger[-1]["utc"].replace("Z","+00:00")).timestamp()
            time.sleep(max(0,MIN_GAP-(time.time()-last)))
        name=tile["id"]
        q=query(tile)
        request=urllib.request.Request(API,data=urllib.parse.urlencode({"data":q}).encode(),headers={"User-Agent":"BusanTourismResearch/1.0 (sequential historical data collection)","Accept":"application/xml"})
        entry={"utc":now(),"tile":name,"bytes_reserved":MAX_RESPONSE,"status":"started"}
        ledger.append(entry)
        save_json(ledger_file,ledger)
        print(f"Requesting {name} | {len(done)}/{len(tiles)} already saved",flush=True)
        try:
            with urllib.request.urlopen(request,timeout=260) as response:
                raw=response.read(MAX_RESPONSE+1)
            entry["bytes_reserved"]=len(raw)
            if len(raw)>MAX_RESPONSE:
                raise ValueError("Response exceeded conservative size cap.")
            clean,n,w,osm_base=validate(raw,tile)
            original=gzip.compress(raw,mtime=0)
            public=gzip.compress(clean,mtime=0)
            atomic(raw_dir/(name+".osm.gz"),original)
            atomic(share/(name+".osm.gz"),public)
            rec={"tile_id":name,"bbox":tile["bbox"],"requested_snapshot_utc":SNAPSHOT,
                 "retrieved_utc":now(),"endpoint":API,"query":q,"plan_sha256":sha(plan_bytes),
                 "osm_base":osm_base,"nodes":n,"ways":w,"original_bytes":len(raw),
                 "original_sha256":sha(raw),"original_gzip_sha256":sha(original),
                 "shareable_gzip_sha256":sha(public),"checks":"timestamp cutoff, unique IDs, highway tags, bbox node and complete references"}
            save_json(share/(name+".json"),rec)
            entry["status"]="verified"
            done.append(name)
            count+=1
            print(f"Saved {name}: {n:,} nodes, {w:,} ways | {len(done)}/{len(tiles)}",flush=True)
        except (OSError,ValueError,ET.ParseError) as error:
            entry["status"]="failed"
            entry["error"]=str(error)
            if isinstance(error,urllib.error.HTTPError):
                print("Server status:",error.code,"Retry-After:",error.headers.get("Retry-After","not provided"),flush=True)
            print("Stopped safely:",error,flush=True)
            print("Do not repeat failed requests rapidly. Resume after the service recovers.",flush=True)
            break
        finally:
            save_json(ledger_file,ledger)
    print(f"Progress: {len(done)}/{len(tiles)} verified tile files.",flush=True)
    print(f"Local directory: {out}",flush=True)
    if len(done)==len(tiles):
        print("All planned tiles saved. Cross-tile deduplication, spatial completeness and pedestrian access checks still required.",flush=True)
    else:
        print("Collection incomplete. Re-run the same command to resume.",flush=True)

if __name__=="__main__":
    main()
