"""Run inside extracted evidence directory after adding the five referenced CSV inputs. See README."""
import pandas as pd,numpy as np,hashlib
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
def read(pattern):
    f,=Path('.').glob(pattern)
    return pd.read_csv(f)
h='new_query_evaluation_fixed*/'
for f in read(h+'input_fingerprints.csv').itertuples():
    name=Path(f.file).name
    files=list(Path('.').glob('**/'+name)) if name!='heldout_queries_draft.csv' else list(Path('.').glob(h+'frozen_queries.csv'))
    assert any(hashlib.sha256(p.read_bytes()).hexdigest()==f.sha256 for p in files),name
print('All nine fingerprints matched')
a=read('busan_attractions.csv')
t=read('temporal_val*.csv').set_index('district')
old=read('teos_primary_2024_2025.csv').set_index('district')
d=a.district.to_numpy()
hist=a.district.map(t.historical_2022_2024).to_numpy()
target=a.district.map(t.evaluation_2025).to_numpy()
geo=1-a.district.map(old.official_attractions).to_numpy()/old.official_attractions.max()
r=read('walking_distances_jan2025.csv')
alt=read('busan_station_alternative_routes.csv')
print(r.groupby(['origin','status']).size(),alt.groupby(['origin','status','scenario']).size())
r=pd.concat([r[r.origin!='Busan Station'],alt])
assert not r.duplicated(['origin','attraction_id']).any()
assert all(set(g.attraction_id)==set(a.uc_seq) for _,g in r.groupby('origin'))
dist={k:a.uc_seq.map(g[g.status=='screened'].set_index('attraction_id').network_distance_m).values for k,g in r.groupby('origin')}
v=TfidfVectorizer(stop_words='english')
X=v.fit_transform(a['main_title subtitle place district address transport_info'.split()].fillna('').astype(str).agg(' '.join,axis=1))
sim=cosine_similarity(X)
def diversify(alpha,mode):
    left=list(pool);pick=[]
    while left and len(pick)<10:
        def key(i):
            pen=0 if not pick else max(sim[i,j] for j in pick) if mode=='mmr' else sum(d[j]==d[i] for j in pick)/len(pick)
            return alpha*s[i]/s[pool[0]]-(1-alpha)*pen
        i=max(left,key=key);pick.append(i);left.remove(i)
    return pick
def optimum(items):
    # Process items in decreasing target order. At each fixed length,
    # discard a partial list only if another is at least as good on both axes.
    byneed=sorted(items,key=lambda i:(-target[i],-s[i]))
    states=[[(0.,0.)]]+[[] for _ in range(k)]
    for n,i in enumerate(byneed):
        for j in range(min(k,n+1),0,-1):
            rows=states[j]+[(u+s[i],y+w[j-1]*target[i]) for u,y in states[j-1]]
            best=-1;keep=[]
            for u,y in sorted(rows,reverse=True):
                if y>best:
                    keep.append((u,y));best=y
            states[j]=keep
    return max(y for u,y in states[k] if u>=floor-1e-10)
keys=['origin','cap','query_id']
for new in [False,True]:
    data=read(h+'frozen_queries.csv' if new else 'rq2_benchmark_query_quality.csv')
    expected=read((h if new else 'stronger*424/')+'scenario_results.csv')
    if new: expected['parameter']=expected.policy.map(dict(economic=.8,geographic=.8,mmr=.99,district_diversity=.8,relevance=0))
    expected.cap=expected.cap.str.replace(' km','',regex=False)
    params=list(expected[['policy','parameter']].drop_duplicates().itertuples(index=False,name=None))
    rows=[];ceil=[];cov=[]
    for q in data.itertuples():
        s=cosine_similarity(v.transform([q.query]),X).ravel()
        pos=[i for i in np.argsort(-s,kind='stable') if s[i]>0]
        cache={}
        for origin,x in dist.items():
            net=[i for i in pos if np.isfinite(x[i])]
            for cap in [5,10,15,25,'No cap']:
                reach=[i for i in net if cap=='No cap' or x[i]<=cap*1000]
                pool=reach[:50];k=min(10,len(pool))
                key=(origin,str(cap),q.query_id)
                cov.append((*key,len(pool),k>=5))
                if k<5:continue
                w=1/np.log2(np.arange(2,k+2));w/=w.sum()
                for p,z in params:
                    if p=='relevance':pick=pool[:k]
                    elif p in ('economic','geographic'):
                        factor=hist if p=='economic' else geo
                        pick=sorted(pool,key=lambda i:-s[i]*(1+z*factor[i]))[:k]
                    else:pick=diversify(z,p)
                    if p=='economic' and z==.8:floor=s[pick].sum()
                    y=target[pick]
                    rows.append((*key,p,z,w@y,100*(w@(y>0)),100*s[pick].mean()/s[pool[:k]].mean(),len(set(d[pick])),w@x[pick]/1000,';'.join(map(str,a.uc_seq.iloc[pick]))))
                if not new:
                    vals=[]
                    for group in (pos,net,reach,pool):
                        ck=(tuple(group),floor,k)
                        if ck not in cache:cache[ck]=optimum(group)
                        vals.append(cache[ck])
                    ceil.append((*key,*vals))
    ix=keys+['policy','parameter']
    metrics=['weighted_need_2025','economic_exposure_pct','retention_pct','district_diversity','walking_distance_km']
    out=pd.DataFrame(rows,columns=ix+metrics+['recommended_ids'])
    A=out.set_index(ix).sort_index();B=expected.set_index(ix).sort_index()
    print('New queries?',new,'rows',len(A),'index mismatch',len(A.index.symmetric_difference(B.index)))
    assert A.index.equals(B.index)
    print('Max errors', (A[metrics]-B[metrics]).abs().max())
    np.testing.assert_allclose(A[metrics],B[metrics],rtol=0,atol=1e-9)
    if new:
        assert (A.recommended_ids==B.recommended_ids).all()
        C=pd.DataFrame(cov,columns=keys+['candidate_count','eligible']).set_index(keys).sort_index()
        E=read(h+'scenario_coverage.csv');E.cap=E.cap.str.replace(' km','',regex=False)
        pd.testing.assert_frame_equal(C,E.set_index(keys).sort_index()[C.columns])
        print('All 510 ID lists and 720 coverage records match')
    else:
        C=pd.DataFrame(ceil,columns=keys+['ceiling_'+x for x in 'ABCD']).set_index(keys).sort_index()
        E=read('constrained*Z/scenario_results.csv').set_index(keys).sort_index()[C.columns]
        print('ceiling errors',(C-E).abs().max(),C.groupby(level='query_id').mean().mean())
        assert C.index.equals(E.index)
        np.testing.assert_allclose(C,E,atol=1e-8,rtol=0)
    for mode in ['all','exclude Busan Station']:
        f=out if mode=='all' else out[out.origin!='Busan Station']
        sub=f[(f.parameter==.8)&f.policy.isin(['economic','geographic'])]
        wide=sub.groupby(['query_id','policy']).weighted_need_2025.mean().unstack()
        delta=(wide.economic-wide.geographic).values
        print(mode,len(sub)//2,len(wide),wide.mean().to_dict(),delta.mean(),np.percentile(np.random.default_rng(42).choice(delta,(10000,len(wide))).mean(1),[2.5,97.5]))
print('PASS')
