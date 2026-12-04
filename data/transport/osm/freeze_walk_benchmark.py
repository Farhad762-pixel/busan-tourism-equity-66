"""Freeze an exploratory validation sample before collecting reference distances.
Usage: python freeze_walk_benchmark.py PRIVATE_DIR AUDIT.csv OUTPUT_DIR
Private output contains KTDB stop IDs/coordinates; do not publish it.
"""
import hashlib,sys,zipfile
from pathlib import Path
import pandas as pd

def run(private,audit,out):
    out.mkdir(parents=True,exist_ok=True)
    keys=['uc_seq','stop_id']
    a=pd.read_csv(private/'conservative_egress.csv'); b=pd.read_csv(private/'broader_egress.csv')
    assert len(a)==len(b)==8443
    x=a.merge(b,on=keys,suffixes=('_c','_b'),validate='one_to_one');assert len(x)==8443
    x=x.merge(pd.read_csv(audit)[['uc_seq','district','status','latitude','longitude']],on='uc_seq',validate='many_to_one');assert x.status.eq('match').all()
    c=x.candidate_walk_m_c.notna();b=x.candidate_walk_m_b.notna()
    x['stratum']=['both' if i and j else 'one' if i or j else 'neither' for i,j in zip(c,b)]
    x['sortkey']=[hashlib.sha256(f'20261204:{i}:{j}'.encode()).hexdigest() for i,j in zip(x.uc_seq,x.stop_id)]
    chosen=[];used=set()
    for stratum in ['both','one','neither']:
        q=x[x.stratum.eq(stratum)].sort_values('sortkey');districts=set();n=0
        for _,r in q.iterrows():
            if r.district in districts or r.uc_seq in used:continue
            chosen.append(r);districts.add(r.district);used.add(r.uc_seq);n+=1
            if n==8:break
        assert n==8
    f=pd.DataFrame(chosen).drop(columns='sortkey').reset_index(drop=True)
    f.insert(0,'case_id',[f'W{i:02d}' for i in range(1,25)])
    with zipfile.ZipFile(private/'2025_busan_local_gtfs.zip') as z:s=pd.read_csv(z.open('stops.txt'))
    f=f.merge(s,on='stop_id',validate='many_to_one');f['reference_distance_m']='';f['reference_source']='';f['reference_date']='';f['reference_status']='pending'
    f.to_csv(out/'benchmark_PRIVATE.csv',index=False)
    print(x.stratum.value_counts().to_dict()); print(f.groupby('stratum').district.nunique().to_dict());print('Unique districts',f.district.nunique()); print('private_sha256',hashlib.sha256((out/'benchmark_PRIVATE.csv').read_bytes()).hexdigest())
    print(f[['case_id','uc_seq','district','stop_name','stratum']].to_string(index=False))
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
