"""March 2025 weekday station-to-catalog-point accessibility, exploratory.
Usage: python match_accessibility.py ATTR.csv ARCHIVE_ROOT FEED.zip OUTPUT
Requires sibling route_busan.py and extract_busan.py and their dependencies.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np,pandas as pd,shapely
from scipy.spatial import cKDTree
from pyproj import Transformer
from numba import njit
from route_busan import load,footpaths,scan,tests,ANCHORS,INF
from extract_busan import boundaries
CODES=dict(zip('Jung-gu Seo-gu Dong-gu Yeongdo-gu Busanjin-gu Dongnae-gu Nam-gu Buk-gu Haeundae-gu Saha-gu Geumjeong-gu Gangseo-gu Yeonje-gu Suyeong-gu Sasang-gu Gijang-gun'.split(),'21010 21020 21030 21040 21050 21060 21070 21080 21090 21100 21110 21120 21130 21140 21150 21510'.split()))
@njit
def reference(c,ptr,dst,dur,origin,departure):
    ready=np.full(len(ptr)-1,INF,np.int64);arr=ready.copy();ready[origin]=departure;arr[origin]=departure
    for k in range(100):
        nr=ready.copy();last=-1;onboard=False;changed=False
        for u,v,t,d,a,p,b in c:
            if t!=last:last=t;onboard=False
            if d<departure:continue
            if not onboard and p==0 and ready[u]<=d:onboard=True
            if not onboard or b!=0 or a>=arr[v]:continue
            arr[v]=a;changed=True
            for j in range(ptr[v],ptr[v+1]):
                w=dst[j];r=a+dur[j]
                if r<nr[w]:nr[w]=r
        if not changed:return arr,k+1
        ready=nr
    raise ValueError('Reference did not converge')
def run(catalog,root,feed,out):
    out.mkdir(parents=True,exist_ok=True);tests()
    a=pd.read_csv(catalog,dtype={'uc_seq':str})[['uc_seq','district','latitude','longitude']].copy()
    assert len(a)==207 and a.uc_seq.is_unique and set(a.district)<=set(CODES)
    assert np.isfinite(a[['latitude','longitude']]).all().all()
    crs,ds,repairs=boundaries(root,2024);assert not repairs
    x,y=Transformer.from_crs(4326,crs,always_xy=True).transform(a.longitude.to_numpy(),a.latitude.to_numpy())
    matches=[[] for _ in range(len(a))]
    for key,(name,g) in ds.items():
        for i in np.flatnonzero(shapely.intersects_xy(g,x,y)):matches[i].append(key)
    a['polygon_district_id']=['|'.join(sorted(m)) for m in matches]
    a['status']=['match' if m==[CODES[d]] else 'outside' if not m else 'district_mismatch' if len(m)==1 else 'ambiguous' for m,d in zip(matches,a.district)]
    print('coordinate audit',a.status.value_counts().to_dict(),flush=True);print(a[a.status!='match'].to_string(index=False),flush=True)
    c,ids,xy,tr,nt,nr=load(feed);fp=footpaths(xy,ids,tr,300)
    eligible=np.unique(c[c[:,6]==0,1]);tree=cKDTree(xy[eligible]);px,py=Transformer.from_crs(4326,5179,always_xy=True).transform(a.longitude.to_numpy(),a.latitude.to_numpy());points=np.column_stack([px,py]);nearest,idx=tree.query(points)
    radii=[300,500,800];candidates={r:tree.query_ball_point(points,r) for r in radii}
    a['nearest_alight_m']=np.round(nearest,2)
    for r in radii:a[f'alight_stops_{r}m']=[len(v) for v in candidates[r]]
    a['eligible_500m']=(a.status=='match')&(a.alight_stops_500m>0)
    a.to_csv(out/'attraction_coordinate_audit.csv',index=False)
    triporder=c[np.argsort(c[:,2],kind='stable')];records=[];checks=[]
    for hr in [9,12,17]:
        for origin,stop_id in ANCHORS.items():
            start=hr*3600;oi=ids[stop_id];arr=scan(c,*fp,oi,start,nt);ref,rounds=reference(triporder,*fp,oi,start)
            mismatch=int(np.sum(arr!=ref));checks.append(dict(origin=origin,hour=hr,mismatches=mismatch,rounds=rounds));assert mismatch==0,(origin,hr,mismatch)
            for i,point in enumerate(points):
                for r in radii:
                    cand=eligible[np.asarray(candidates[r][i],dtype=int)];val=None
                    if a.status.iloc[i]=='match' and len(cand):
                        walking=np.ceil(np.linalg.norm(xy[cand]-point,axis=1)*1.3/1.2).astype(int);elapsed=arr[cand]-start+walking;valid=arr[cand]<INF
                        if valid.any():val=int(elapsed[valid].min())
                    records.append(dict(uc_seq=a.uc_seq.iloc[i],origin=origin,departure_hour=hr,egress_radius_m=r,elapsed_seconds=val))
    df=pd.DataFrame(records);df.to_csv(out/'accessibility_matrix.csv',index=False)
    pivot=df.pivot(index=['uc_seq','origin','departure_hour'],columns='egress_radius_m',values='elapsed_seconds');assert ((pivot[500]<=pivot[300])|pivot[300].isna()).all();assert ((pivot[800]<=pivot[500])|pivot[500].isna()).all()
    summary=df.groupby('egress_radius_m').elapsed_seconds.agg(['size','count','median','min','max']);print(summary.to_string(),flush=True)
    by=df[df.egress_radius_m==500].groupby('uc_seq').elapsed_seconds.agg(['count','median']).reset_index().rename(columns={'count':'reachable_cases','median':'median_seconds'});a=a.merge(by,on='uc_seq');a.to_csv(out/'attraction_accessibility.csv',index=False)
    report={'feed_sha256':hashlib.sha256(feed.read_bytes()).hexdigest(),'boundary_year':2024,'catalog_count':len(a),'coordinate_status':a.status.value_counts().to_dict(),'coverage':{str(r):{'all':int((a[f'alight_stops_{r}m']>0).sum()),'district_match':int(((a.status=='match')&(a[f'alight_stops_{r}m']>0)).sum())} for r in radii},'reference_checks':checks,'summary':summary.reset_index().to_dict('records'),'full_coverage_500':int((a.reachable_cases==27).sum()),'partial_coverage_500':int(((a.reachable_cases>0)&(a.reachable_cases<27)).sum()),'unreachable_500':int((a.reachable_cases==0).sum()),'nearest_median':float(np.median(nearest)),'nearest_max':float(np.max(nearest))}
    (out/'accessibility_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
