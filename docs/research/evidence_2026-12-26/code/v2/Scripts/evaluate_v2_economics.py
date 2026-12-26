#!/usr/bin/env python3
"""Development-only evaluation for Busan Search V2 + economic reranking.

This script uses the already-inspected 48/36 queries and privately held combined
JSON. It must NOT be described as independent held-out or human validation.
"""
from __future__ import annotations
import argparse, collections, csv, hashlib, json, math, random, sys
from pathlib import Path
from statistics import mean
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SCRIPT_DIR=Path(__file__).resolve().parent
ROOT=SCRIPT_DIR.parent if (SCRIPT_DIR.parent/'retrieval_v2'/'src'/'hybrid_search.py').is_file() else SCRIPT_DIR
sys.path.insert(0,str(ROOT/'retrieval_v2'/'src'))
from hybrid_search import HybridRetriever

POLICIES=['A_relevance','B_attraction_count','B_development_exposure','C_historical_economic']
GRID=[round(i*.05,2) for i in range(41)]
RATING_RNG_SEED=20261128

def csvrows(path):
    with open(path,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def writecsv(path,rows):
    if not rows:return
    with open(path,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def economic(monthly,ys):
    totals=collections.defaultdict(lambda:[0.,0.])
    for r in monthly:
        if int(r['year']) in ys:
            t=totals[r['district']];t[0]+=float(r['foreign_visitors']);t[1]+=float(r['foreign_spending_million_krw'])
    visits=sum(x for x,y in totals.values());spend=sum(y for x,y in totals.values())
    assert len(totals)==16 and visits>0 and spend>0
    return {d:max(0.,1-(s/spend)/(v/visits)) for d,(v,s) in totals.items()}

def gini(values):
    xs=sorted(values);tot=sum(xs);n=len(xs)
    return sum((2*i-n-1)*v for i,v in enumerate(xs,1))/(n*tot) if tot else 0.

def weight(rank):return 1/math.log2(rank+1)

def ranker(candidates,signal,lam):
    return sorted(candidates,key=lambda x:-(x['score']*(1+lam*signal[x['district']])))[:10]

def meanness(rankings):
    vals=[mean(x['score'] for x in items) for items in rankings if items]
    return mean(vals) if vals else 0.

def metrics(rankings,districts,later,base_relevance=None):
    exposure={d:0. for d in districts};all_weights=0.;n=0
    for ranking in rankings:
        for j,item in enumerate(ranking,1):
            exposure[item['district']]+=weight(j);all_weights+=weight(j);n+=1
    all_queries=len(rankings);with_results=sum(bool(lst) for lst in rankings)
    shares={d:exposure[d]/all_weights if all_weights else 0 for d in districts}
    rel=meanness(rankings)
    return {'queries':all_queries,'queries_with_supported_results':with_results,'queries_without_supported_results':all_queries-with_results,
            'queries_with_at_least_5_supported_results':sum(len(lst)>=5 for lst in rankings),
            'recommended_items':n, 'mean_hybrid_score':rel,
            'retention_vs_relevance':(rel/base_relevance if base_relevance else 1),
            'later_positive_undercapture_exposure':sum(shares[d] for d in districts if later[d]>0),
            'later_score_weighted_exposure':sum(shares[d]*later[d] for d in districts),
            'exposure_gini':gini(list(shares.values())),
            'district_coverage':sum(exposure[d]>0 for d in districts)}

def scorepool(retriever,queries):
    result={}
    for q in queries:
        res=retriever.search_with_alternatives(q['query'],limit=50)
        result[q['query_id']]=[{'id':hit.attraction_id,'district':hit.district,'score':float(hit.score)} for hit in res['supported']]
    return result

def evaluate(pool,queries,signal,lam):
    return [ranker(pool[q['query_id']],signal,lam) for q in queries]

def tune(pool,dev,signal,baseline_mean):
    ok=[]
    for lam in GRID:
        if meanness(evaluate(pool,dev,signal,lam)) >= .99*baseline_mean - 1e-12:
            ok.append(lam)
    return max(ok),len(ok)

def bootdiff(rank1,rank0,districts,later,key='later_score_weighted_exposure',boot=1500):
    rng=random.Random(20261128);dif=[];n=len(rank1)
    for _ in range(boot):
        picks=[rng.randrange(n) for __ in range(n)]
        x=metrics([rank1[i] for i in picks],districts,later)[key]
        y=metrics([rank0[i] for i in picks],districts,later)[key]
        dif.append(x-y)
    return {'point_difference':metrics(rank1,districts,later)[key]-metrics(rank0,districts,later)[key],
            'paired_bootstrap_95_interval':list(np.percentile(dif,[2.5,97.5]).round(7)),
            'bootstrap_replications':boot,'resampling_unit':'query (36 previously inspected development searches)'}

def audit_source_text(original_rows,query):
    # Legacy original paper TF-IDF, positive-score retrieval count, not independent quality.
    docs=[' '.join(str(row.get(f) or '') for f in ('main_title','subtitle','place','district','address','transport_info')) for row in original_rows]
    vec=TfidfVectorizer(stop_words='english');m=vec.fit_transform(docs)
    ret={}
    for item in query:
        vals=cosine_similarity(vec.transform([item['query']]),m)[0]
        pos=sorted([i for i in range(len(vals)) if vals[i]>0],key=lambda i:-float(vals[i]))[:10]
        ret[item['query_id']]=[{'id':str(original_rows[i]['uc_seq']),'district':original_rows[i]['district'],'score':float(vals[i])} for i in pos]
    return ret

def create_blind_study(output_dir,queries,pools,model_rankings,original,byid):
    # All 36 already-inspected queries: avoid outcome-dependent cherry-picking.
    selected=list(queries)
    assert len(selected)==36
    items=[];researcher=[]
    for q in selected:
        qid=q['query_id'];a={}
        for policy in list(model_rankings)+['original_word_tfidf']:
            ranking=original[qid] if policy=='original_word_tfidf' else model_rankings[policy][queries.index(q)]
            for j,item in enumerate(ranking,1):
                pid=item['id']; a[pid]=True
                researcher.append({'query_id':qid,'attraction_id':pid,'policy':policy,'rank':j})
        for pid in sorted(a):
            r=byid[pid]
            items.append({'pair_code':f'{qid}-{pid}','query':q['query'],'query_id':qid,
                          'attraction_id':pid,'attraction_name':str(r.get('main_title') or ''),
                          'english_place':str(r.get('place') or ''),
                          'official_description':str(r.get('subtitle') or ''),
                          'rating_1_5_or_0_cannot_judge':'','reviewer_confidence_1_3':'',
                          'comment_optional':''})
    random.Random(RATING_RNG_SEED).shuffle(items)
    writecsv(output_dir/'BLINDED_RATING_FORM_SHARE_WITH_REVIEWERS.csv',items)
    # The key must not be given to a rater; keep it outside public GitHub.
    writecsv(output_dir/'RESEARCHER_ONLY_RANKING_KEY_DO_NOT_SHARE.csv',researcher)
    return {'selected_queries':len(selected),'unique_pairs_to_rate':len(items),'rating_key_entries':len(researcher),
            'queries_used':'all 36 previously inspected development queries (not an untouched set)',
            'rating_status':'NO REAL HUMAN RATINGS COLLECTED'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--database',required=True);p.add_argument('--development',required=True);p.add_argument('--natural',required=True);p.add_argument('--output',required=True)
    a=p.parse_args();out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    db=json.loads(Path(a.database).read_text(encoding='utf-8'))
    rows=db['datasets']['attractions']['records']; monthly=db['datasets']['foreign_tourism_monthly']['records']
    assert len(rows)==207 and len(monthly)==768
    districts=sorted({r['district'] for r in rows});assert len(districts)==16
    dev=csvrows(a.development);natural=csvrows(a.natural)
    assert len(dev)==48 and len(natural)==36
    assert len(set(q['query'].casefold() for q in dev+natural))==84
    retriever=HybridRetriever(rows)
    pool=scorepool(retriever,dev+natural)
    base_signal={d:0 for d in districts}
    bdev=evaluate(pool,dev,base_signal,0)
    baseline_dev=meanness(bdev)
    exposure=collections.defaultdict(float)
    for lst in bdev:
        for i,x in enumerate(lst,1):exposure[x['district']]+=weight(i)
    mx=max(exposure.values())
    count=collections.Counter(x['district'] for x in rows)
    sig={'A_relevance':base_signal,
         'B_attraction_count':{d:1-count[d]/max(count.values()) for d in districts},
         'B_development_exposure':{d:1-exposure[d]/mx for d in districts},
         'C_historical_economic':economic(monthly,{2022,2023})}
    later=economic(monthly,{2024,2025})
    tuned={'A_relevance':0.};tested={};for_dev={}
    for policy in POLICIES[1:]:
        tuned[policy],tested[policy]=tune(pool,dev,sig[policy],baseline_dev)
        for_dev[policy]=metrics(evaluate(pool,dev,sig[policy],tuned[policy]),districts,later,baseline_dev)
    outcomes={k:evaluate(pool,natural,sig[k],tuned[k]) for k in POLICIES}
    base_nat=meanness(outcomes['A_relevance'])
    metrics_by={k:metrics(outcomes[k],districts,later,base_nat) for k in POLICIES}
    output=[{'policy':p,'lambda_dev_selected':tuned[p],**metrics_by[p]} for p in POLICIES]
    writecsv(out/'V2_ECONOMIC_COMPARISON_DEVELOPMENT_ONLY.csv',output)
    availability=[]
    for q in natural:
        src=retriever.search_with_alternatives(q['query'],limit=50)
        availability.append({'query_id':q['query_id'],'category':q['category'],'query':q['query'],
                             'v2_supported':len(src['supported']),'v2_related_unverified':len(src['related_unverified'])})
    writecsv(out/'V2_QUERY_COVERAGE_DEVELOPMENT_ONLY.csv',availability)
    boot={p:bootdiff(outcomes['C_historical_economic'],outcomes[p],districts,later) for p in ('A_relevance','B_attraction_count','B_development_exposure')}
    # Source read-only blind rating sheet. One query/category; aggregated, no fabricated responses.
    byid={str(x['uc_seq']):x for x in rows}
    old=audit_source_text(rows,natural)
    study=create_blind_study(out,natural,pool,outcomes,old,byid)
    # Example ranked lists keep only attraction IDs/score/district, no private counts.
    rows_out=[]
    for i,q in enumerate(natural):
        for pcy in POLICIES:
            for rank,item in enumerate(outcomes[pcy][i],1):
                rows_out.append({'query_id':q['query_id'],'query':q['query'],'policy':pcy,'rank':rank,
                                 'attraction_id':item['id'],'place':str(byid[item['id']].get('place') or ''),
                                 'district':item['district'],'hybrid_retrieval_score':item['score']})
    writecsv(out/'V2_RANKINGS_DERIVED_DEVELOPMENT_ONLY.csv',rows_out)
    # Fixed score random-label diagnostic, explicitly not human validity test.
    permute_rng=random.Random(20261128)
    historic_values=list(sig['C_historical_economic'].values());nul=[];k='later_score_weighted_exposure'
    for j in range(500):
        vals=historic_values.copy();permute_rng.shuffle(vals)
        random_signal=dict(zip(districts,vals))
        ran=evaluate(pool,natural,random_signal,tuned['C_historical_economic'])
        nul.append(metrics(ran,districts,later)[k])
    observed=metrics_by['C_historical_economic'][k]
    random_label={'observed_historic_economic_weighted_exposure':observed,'random_label_mean':mean(nul),
                  'random_label_central_95_interval':list(np.percentile(nul,[2.5,97.5]).round(7)),
                  'n_random_assignments':len(nul),
                  'fraction_random_equal_or_higher_adjusted':(sum(x>=observed for x in nul)+1)/(len(nul)+1),
                  'warning':'Same economic score family defines targeting and evaluation: NOT proof of economic value; diagnostic only.'}
    check={'dataset_monthly_rows':len(monthly),'dataset_attractions':len(rows),'development_queries':len(dev),'natural_queries_already_inspected':len(natural),
            'chosen_lambda':tuned,'development_accepted_lambda_count':tested,
            'results':metrics_by,'comparisons_C_minus_other':boot,
            'permutation':random_label,'human_study':study,
            'method':'V2 strict source-supported retrieval only, top50 candidates, top10 output, multiplier relevance*(1+lambda*district signal)',
            'artifact_status':'DEVELOPMENT ONLY; NOT held out, NOT independently human-rated, not real visits or spending',
            'source_checksums':{'private_database_sha256':hashlib.sha256(Path(a.database).read_bytes()).hexdigest(),
                                'development_queries_sha256':hashlib.sha256(Path(a.development).read_bytes()).hexdigest(),
                                'natural_queries_sha256':hashlib.sha256(Path(a.natural).read_bytes()).hexdigest()}}
    (out/'AUDIT_DEVELOPMENT_ONLY.json').write_text(json.dumps(check,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({'results':output,'blind_rating':study,'permutation':random_label},indent=2,ensure_ascii=False))

if __name__=='__main__':main()
