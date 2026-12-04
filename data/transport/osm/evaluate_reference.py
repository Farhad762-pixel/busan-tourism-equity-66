"""Score matched walking references, without publishing restricted rows.
Usage: python evaluate_reference.py benchmark_PRIVATE.csv references_PRIVATE.csv
References contain one row per case for ONE independent source/date cohort.
"""
import csv, hashlib, json, math, statistics as st, sys
from pathlib import Path
from datetime import date

FROZEN_SHA = '99b6f940afbf285ce0c0169ec09db440298b1fdb6c7224af9d842bd58ce4147e'
FIELDS = ['case_id','status','source','observed_date','distance_m','duration_s','endpoint_match','evidence_id','notes']

def read(p):
    with p.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def score(base, refs):
    ids = {x['case_id'] for x in base}
    assert len(base) == len(ids) == 24
    assert len(refs) == len({x['case_id'] for x in refs}) and all(x['case_id'] in ids for x in refs)
    matched = {}
    counts = {k: 0 for k in ['matched','no_route_reported','endpoint_conflict','unavailable','pending']}
    sources = set()
    for r in refs:
        status = r['status'] or 'pending'
        assert status in counts
        if status != 'pending':
            assert r['source'] and r['evidence_id'] and r['observed_date']
            date.fromisoformat(r['observed_date']); sources.add(r['source'])
        if status == 'matched':
            assert r['endpoint_match'] == 'yes'
            d = float(r['distance_m']); assert math.isfinite(d) and d > 0
            if r['duration_s']:
                t = float(r['duration_s']); assert math.isfinite(t) and t > 0
            matched[r['case_id']] = d
        counts[status] += 1
    counts['pending'] += 24-len(refs)
    assert len(sources) <= 1, 'Evaluate each reference source separately'
    both = [x for x in base if x['case_id'] in matched and x['candidate_walk_m_c'] and x['candidate_walk_m_b']]
    def metrics(rows, key):
        errors = [float(x[key])-matched[x['case_id']] for x in rows]
        if not errors: return {'n':0,'mae_m':None,'median_absolute_error_m':None,'bias_m':None}
        return dict(n=len(errors),mae_m=st.mean(map(abs,errors)),median_absolute_error_m=st.median(map(abs,errors)),bias_m=st.mean(errors))
    result = {'frozen_cases':24,'reference_status_counts':counts,'source':next(iter(sources),None),'common_finite_cases':len(both),'profiles':{}}
    for name,key in [('conservative','candidate_walk_m_c'),('broader','candidate_walk_m_b')]:
        valid = [x for x in base if x['case_id'] in matched and x[key]]
        result['profiles'][name] = {'matched_finite':metrics(valid,key),'common_finite':metrics(both,key),'matched_reference_without_model':len(matched)-len(valid),'strata':{s:metrics([x for x in valid if x['stratum']==s],key) for s in ['both','one','neither']}}
    return result

def main():
    b,r = map(Path,sys.argv[1:])
    assert hashlib.sha256(b.read_bytes()).hexdigest() == FROZEN_SHA
    base = read(b)
    if not r.exists():
        with r.open('x',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows({'case_id':x['case_id'],'status':'pending'} for x in base)
    print(json.dumps(score(base,read(r)),indent=2,allow_nan=False))

if __name__ == '__main__': main()
