"""Reproduce sensitivity tests. python validate_sensitivity.py ARCHIVE_ROOT FEED.zip AUDIT.csv MATRIX.csv OUT
Requires sibling extract_busan.py/route_busan.py and their dependencies. No raw data export."""
import sys,zipfile
from pathlib import Path
import numpy as np,pandas as pd,shapely
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
from pyproj import Transformer
from extract_busan import boundaries,archive,table
from route_busan import load,footpaths,scan,ANCHORS,INF
root,feed,audit,matrix,out=map(Path,sys.argv[1:])
out.mkdir(parents=True,exist_ok=True)
a=pd.read_csv(audit);m=pd.read_csv(matrix)
assert len(a)==207 and len(m)==16767
assert not m.duplicated(['uc_seq','origin','departure_hour','egress_radius_m']).any()
with zipfile.ZipFile(archive(root,2025,'gtfs')) as z:s=table(z,'stops.txt')
pts=pd.concat([a[['longitude','latitude']],s[['stop_lon','stop_lat']].rename(columns={'stop_lon':'longitude','stop_lat':'latitude'})],ignore_index=True).astype(float)
labels={};years=[]
for y in [2022,2023,2024]:
    crs,d,rep=boundaries(root,y)
    x,yy=Transformer.from_crs(4326,crs,always_xy=True).transform(pts.longitude.to_numpy(),pts.latitude.to_numpy())
    lab=np.full(len(pts),'',dtype=object);overlap=0
    for k,(_,g) in sorted(d.items()):
        hit=shapely.intersects_xy(g,x,yy);overlap+=int(np.sum(hit&(lab!='')));lab[hit&(lab=='')]=k
    labels[y]=lab;years.append(dict(year=y,attractions_inside=int(np.sum(lab[:207]!='')),national_2025_stops_inside=int(np.sum(lab[207:]!='')),overlaps=overlap))
for row in years:
    b=labels[row['year']];c=labels[2024]
    row.update(attraction_label_changes_vs_2024=int(np.sum(b[:207]!=c[:207])),stop_label_changes_vs_2024=int(np.sum(b[207:]!=c[207:])),stop_city_membership_changes_vs_2024=int(np.sum((b[207:]!='')!=(c[207:]!=''))))
pd.DataFrame(years).to_csv(out/'boundary_sensitivity.csv',index=False)
base=m[m.egress_radius_m.eq(500)].pivot(index='uc_seq',columns=['origin','departure_hour'],values='elapsed_seconds').dropna()
assert len(base)==176
ref=base.median(axis=1);rows=[]
def add(name,sub):
    v=sub.median(axis=1);ix=v.index.intersection(ref.index).sort_values();v=v.loc[ix];r=ref.loc[ix]
    rows.append(dict(scenario=name,common_attractions=len(ix),median_minutes=round(v.median()/60,3),spearman_vs_base=round(spearmanr(v,r).statistic,6),median_absolute_change_minutes=round((v-r).abs().median()/60,3),max_absolute_change_minutes=round((v-r).abs().max()/60,3),top20_overlap=len(set(v.sort_values(kind='stable').index[:20])&set(r.sort_values(kind='stable').index[:20]))))
add('all_9_origins_3_times',base)
for o in sorted(base.columns.get_level_values(0).unique()):
    add('omit_'+o,base.loc[:,base.columns.get_level_values(0)!=o]);add('only_'+o,base.loc[:,base.columns.get_level_values(0)==o])
for h in [9,12,17]:add('only_hour_'+str(h),base.loc[:,base.columns.get_level_values(1)==h])
for r in [300,800]:add('egress_'+str(r),m[m.egress_radius_m.eq(r)].pivot(index='uc_seq',columns=['origin','departure_hour'],values='elapsed_seconds').dropna())
pd.DataFrame(rows).to_csv(out/'origin_sensitivity.csv',index=False)
rows=[]
for r,g in m.groupby('egress_radius_m'):
    for limit in [30,45,60,90]:
        finite=g.elapsed_seconds.notna();rows.append(dict(radius_m=r,limit_minutes=limit,total_cases=len(g),finite_cases=int(finite.sum()),within_limit=int(g.elapsed_seconds.le(limit*60).sum()),unknown_cases=int((~finite).sum())))
pd.DataFrame(rows).to_csv(out/'threshold_sensitivity.csv',index=False)
a=a[a.eligible_500m].copy();assert len(a)==176
c,ids,xy,tr,nt,nr=load(feed);eligible=np.unique(c[c[:,6]==0,1]);tree=cKDTree(xy[eligible])
x,y=Transformer.from_crs(4326,5179,always_xy=True).transform(a.longitude.to_numpy(),a.latitude.to_numpy());points=np.column_stack([x,y])
candidates=[eligible[np.asarray(ix,dtype=int)] for ix in tree.query_ball_point(points,500)]
dist=[np.linalg.norm(xy[ix]-pt,axis=1) for ix,pt in zip(candidates,points)]
res={};configs=[('base',1.2,1.3,120),('fast',1.5,1.1,60),('slow',0.8,1.6,180)]
for name,speed,detour,buffer in configs:
    fp=footpaths(xy,ids,tr,300,speed,detour,buffer);cols=[]
    for h in [9,12,17]:
        for origin,stop in ANCHORS.items():
            arr=scan(c,*fp,ids[stop],h*3600,nt);vals=[]
            for ix,d in zip(candidates,dist):
                ok=arr[ix]<INF;vals.append(np.min(arr[ix][ok]-h*3600+np.ceil(d[ok]*detour/speed)) if ok.any() else np.nan)
            cols.append(vals)
    res[name]=np.array(cols).T
b=res['base'];p=m[m.egress_radius_m.eq(500)].set_index(['uc_seq','origin','departure_hour']).elapsed_seconds
expected=np.array([[p.loc[(i,o,h)] for h in [9,12,17] for o in ANCHORS] for i in a.uc_seq])
assert np.array_equal(b,expected)
assert (res['fast']<=b).all() and (res['slow']>=b).all()
rows=[]
for name,speed,detour,buffer in configs:
    v=res[name];mask=np.isfinite(v)&np.isfinite(b);bm=np.median(b,axis=1);r=np.median(v,axis=1)
    rows.append(dict(scenario=name,speed_m_s=speed,detour_factor=detour,boarding_buffer_seconds=buffer,finite_cases=int(np.isfinite(v).sum()),median_minutes=float(np.median(v[mask])/60),median_paired_change_minutes=float(np.median((v-b)[mask])/60),max_absolute_change_minutes=float(np.max(np.abs(v-b)[mask])/60),spearman_attraction_medians=float(spearmanr(bm,r).statistic),top20_overlap=int(len(set(np.argsort(bm,kind='stable')[:20])&set(np.argsort(r,kind='stable')[:20])))))
pd.DataFrame(rows).to_csv(out/'walking_sensitivity.csv',index=False)
