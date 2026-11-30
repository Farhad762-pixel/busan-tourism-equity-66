#!/usr/bin/env python3
"""Generate seven offline, blinded relevance survey drafts. No responses are collected by this script."""
import argparse
import csv
import hashlib
import html
import json
import random
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiments/human_relevance"
QUERIES = {
    "Q01": "I want to walk beside the ocean and take scenic photographs.",
    "Q02": "I want to spend a quiet afternoon in a green park or forest.",
    "Q03": "I want to learn about Busan's history and Korean traditions.",
    "Q04": "I want to discover a creative neighborhood with murals or public art.",
    "Q05": "I want to visit a market where I can experience local food.",
    "Q06": "I want to visit a peaceful Buddhist temple.",
    "Q07": "I want to visit a museum and learn something about the city.",
    "Q08": "I want to find a cafe with an attractive view and a relaxing atmosphere.",
    "Q09": "I want to enjoy a scenic evening view of the city.",
}
POLICIES = {"standard", "geographic", "integrated"}
SEED = 20261201
K = 5

def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path, rows, fields):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

def preview_rankings(attractions):
    # Exact current baseline/prototype scoring conventions; NOT economic equity.
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    fields = ("main_title", "subtitle", "place", "district", "address", "transport_info")
    v = TfidfVectorizer(stop_words="english")
    matrix = v.fit_transform([" ".join(a.get(k) or "" for k in fields) for a in attractions])
    counts = Counter(a["district"] for a in attractions)
    lo, hi = min(counts.values()), max(counts.values())
    out = []
    for qid, query in QUERIES.items():
        scores = cosine_similarity(v.transform([query]), matrix)[0]
        order = sorted(range(len(attractions)), key=lambda i: -float(scores[i]))
        pos = [i for i in order[:50] if scores[i] > 0]
        proto = sorted(pos, key=lambda i: -(0.8*float(scores[i]) + 0.2*((hi-counts[attractions[i]["district"]])/(hi-lo) if hi!=lo else 0)))
        for policy, ranking in (("preview_standard", order), ("preview_distribution_proxy", proto)):
            for rank, i in enumerate(ranking[:K], 1):
                out.append(dict(query_id=qid, policy=policy, rank=rank, attraction_id=attractions[i]["uc_seq"]))
    return out

def pool_rows(rankings, attractions, preview):
    lookup = {a["uc_seq"]: a for a in attractions}
    groups = defaultdict(list)
    for r in rankings:
        qid, policy, aid, rank = r["query_id"], r["policy"], r["attraction_id"], int(r["rank"])
        if qid not in QUERIES or aid not in lookup or rank < 1:
            raise ValueError("Invalid query, attraction or rank")
        groups[qid, policy].append((rank, aid))
    policies = {"preview_standard", "preview_distribution_proxy"} if preview else POLICIES
    if set(groups) != {(q,p) for q in QUERIES for p in policies} and not preview:
        raise ValueError("Final rankings must contain every query for each of the three policies")
    if any(p not in policies for _,p in groups):
        raise ValueError("Unexpected policy")
    keys = []
    for (q,p), ranking in sorted(groups.items()):
        ranks = sorted(ranking)
        if [r for r,_ in ranks] != list(range(1,len(ranks)+1)) or len({a for _,a in ranks}) != len(ranks):
            raise ValueError("Repeated or missing rank / attraction in a policy list")
        if not preview and len(ranks) < K:
            raise ValueError("Final lists must contain at least five results; predeclare an alternative for short lists")
        for rank, aid in ranks[:K]:
            keys.append(dict(query_id=q, policy=p, rank=rank, attraction_id=aid))
    pairs = sorted({(r["query_id"],r["attraction_id"]) for r in keys})
    if not pairs or len(pairs)>140:
        raise ValueError("Pool must contain 1–140 items; no silent truncation")
    rng = random.Random(SEED)
    rng.shuffle(pairs)
    items = []
    pair_ids = {}
    for i,(q,aid) in enumerate(pairs,1):
        a=lookup[aid]
        pair_ids[q,aid]=f"I{i:03}"
        items.append(dict(item_id=f"I{i:03}",query_id=q,query=QUERIES[q],attraction_id=aid,
                          name=a["place"] or a["main_title"],title=a["main_title"],
                          description=a.get("subtitle") or "",district=a["district"]))
    for r in keys:
        r["item_id"]=pair_ids[r["query_id"],r["attraction_id"]]
    return items,keys

def assign(items):
    # Each item goes to three different reviewers; counts differ by at most one.
    by_reviewer={f"R{i:02}":[] for i in range(1,8)}
    ids=list(by_reviewer)
    rng=random.Random(SEED+1)
    rng.shuffle(ids)
    for i,item in enumerate(items):
        for j in range(3):
            by_reviewer[ids[(3*i+j)%7]].append(item)
    for i,rows in enumerate(by_reviewer.values()):
        random.Random(SEED+100+i).shuffle(rows)
    assert all(n==3 for n in Counter(a["item_id"] for rows in by_reviewer.values() for a in rows).values())
    assert max(map(len,by_reviewer.values()))-min(map(len,by_reviewer.values()))<=1
    return by_reviewer

def survey_html(reviewer, items, preview):
    esc=lambda s:html.escape(str(s),quote=True)
    status="PREVIEW ONLY — not research data" if preview else "RESEARCH DRAFT — distribute only after approval"
    cards=[]
    for i,a in enumerate(items,1):
        item=esc(a["item_id"])
        options="".join(f'<label><input type="radio" name="{item}" value="{v}" required> {label}</label>' for v,label in [(1,"1 – Completely irrelevant"),(2,"2 – Slightly relevant"),(3,"3 – Moderately relevant"),(4,"4 – Very relevant"),(5,"5 – Excellent match"),(0,"Cannot judge from the information provided")])
        desc=esc(a["description"] or "No additional description supplied by the source.")
        cards.append(f'<section><small>Item {i} of {len(items)} · {item}</small><h2>Tourist request</h2><p>{esc(a["query"])}</p><h2>Attraction</h2><p><b>{esc(a["name"])}</b> · {esc(a["district"])}</p><p>{desc}</p><fieldset><legend>How well does this attraction match the request?</legend>{options}</fieldset></section>')
    script = """
const form=document.getElementById('survey');
const radios=[...form.querySelectorAll('input[type=radio]')];
const ids=[...new Set(radios.map(x=>x.name))];
const progress=document.getElementById('progress');
function update(){progress.textContent=ids.filter(x=>form.querySelector('input[name="'+x+'"]:checked')).length+' / '+ids.length+' answered';}
form.addEventListener('change',update);
form.addEventListener('submit',e=>{
 e.preventDefault();
 if(!form.reportValidity())return;
 const rows=['reviewer_id,item_id,rating'];
 for(const id of ids){rows.push(REVIEWER+','+id+','+form.querySelector('input[name="'+id+'"]:checked').value);}
 const blob=new Blob([rows.join('\\n')+'\\n'],{type:'text/csv;charset=utf-8'});
 const u=URL.createObjectURL(blob); const a=document.createElement('a');
 a.href=u;a.download=REVIEWER+'_ratings.csv';a.click();
 setTimeout(()=>URL.revokeObjectURL(u),1000);
 document.getElementById('done').textContent='Your ratings were saved as a CSV on your device. Send it privately to the researcher using the approved return method. Nothing was automatically submitted.';
});
update();
"""
    return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Busan attraction relevance survey</title><style>
*{box-sizing:border-box}body{font:16px system-ui,sans-serif;background:#f0f5f5;color:#183534;margin:0}main{max-width:700px;margin:auto;padding:18px}header,section{background:white;border:1px solid #d9e5e2;border-radius:14px;padding:20px;margin:14px 0}h1{font-size:26px}h2{font-size:18px;margin-bottom:6px}p{line-height:1.5}small{color:#496765}fieldset{border:0;padding:0;margin:16px 0 0}legend{font-weight:bold;margin-bottom:8px}label{display:block;padding:12px;border:1px solid #d9e5e2;border-radius:8px;margin:6px 0}input{accent-color:#17665e}button{width:100%;padding:15px;background:#17665e;color:white;border:0;border-radius:10px;font:inherit;font-weight:bold}.sticky{position:sticky;top:0;background:#e1efeb;padding:12px;border-radius:10px;z-index:1} </style><main><header><small>""" + status + """ · """+esc(reviewer)+"""</small><h1>Busan attraction relevance survey</h1><p>Read each tourist request and judge only how well the attraction matches it. Do not judge the district's popularity, economic benefit, or travel time. Use the same scale throughout. Choose Cannot judge rather than guessing. There are no right answers.</p><p>Participation is voluntary. Do not enter your name or contact details. You can stop at any time. Your ratings are saved to your device and are not automatically sent. Read the supervisor-approved participant information separately before participating.</p></header><div id="progress" class="sticky"></div><form id="survey"><section><label><input type="checkbox" required> I am 18 or older, have read the approved participant information, and voluntarily agree to participate.</label></section>""" + "".join(cards) + """<button type="submit">Download my ratings CSV</button><p id="done" role="status"></p></form><script>const REVIEWER="""+json.dumps(reviewer)+";"+script+"</script></main></html>"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--attractions", type=Path,default=ROOT/"data/processed/busan_attractions.csv")
    p.add_argument("--rankings",type=Path,help="Frozen CSV: query_id,policy,rank,attraction_id; three policies standard/geographic/integrated.")
    p.add_argument("--preview",action="store_true",help="Existing prototype only; do not recruit or analyze as final evidence.")
    p.add_argument("--output",type=Path,default=ROOT/"work/seven_reviewer_survey")
    args=p.parse_args()
    if args.preview == bool(args.rankings):
        p.error("Choose exactly one of --preview or --rankings")
    a=read_csv(args.attractions)
    if len(a)!=207 or len({x["uc_seq"] for x in a})!=207:
        p.error("Expected 207 unique attraction IDs from the project snapshot")
    rankings=preview_rankings(a) if args.preview else read_csv(args.rankings)
    items,key=pool_rows(rankings,a,args.preview)
    assigned=assign(items)
    out=args.output
    out.mkdir(parents=True,exist_ok=False)
    private=out/"researcher_only"; private.mkdir()
    forms=out/"participant_forms"; forms.mkdir()
    for reviewer,rows in assigned.items():
        (forms/(reviewer+".html")).write_text(survey_html(reviewer,rows,args.preview),encoding="utf-8")
    write_csv(private/"RESEARCHER_ONLY_POLICY_KEY.csv",key,["item_id","query_id","policy","rank","attraction_id"])
    write_csv(private/"items.csv",items,["item_id","query_id","query","attraction_id","name","title","description","district"])
    write_csv(private/"assignments.csv",[{"reviewer_id":r,"item_id":a["item_id"]} for r,rows in assigned.items() for a in rows],["reviewer_id","item_id"])
    metadata={"status":"PREVIEW_NOT_RESEARCH" if args.preview else "DRAFT_PENDING_ETHICS_APPROVAL","seed":SEED,"top_k":K,"query_count":len(QUERIES),"pool_items":len(items),"planned_ratings":len(items)*3,"reviewer_counts":{r:len(rows) for r,rows in assigned.items()},"attractions_sha256":hashlib.sha256(args.attractions.read_bytes()).hexdigest(),"rankings_sha256":hashlib.sha256(args.rankings.read_bytes()).hexdigest() if args.rankings else None}
    (private/"manifest.json").write_text(json.dumps(metadata,indent=2)+"\n")
    print(json.dumps(metadata,indent=2))
    print("Open participant_forms/R01.html for a preview. Keep researcher_only private. No responses have been collected.")
if __name__=="__main__":
    main()
