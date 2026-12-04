"""Screen full January PBF for entrance/gate nodes and building/area way membership. Candidates only; OSM contributors, ODbL 1.0."""
import sys,json,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from scipy.spatial import cKDTree
from pyproj import Transformer
sys.path.insert(0,sys.argv[1]);from extract_topology_v2 import blocks,tags
src,summary,audit,graph,out=map(Path,sys.argv[2:]);out.mkdir(exist_ok=True,parents=True)
a=pd.read_csv(summary);a=a[(a.profile=='broader')&(a.status=='offset_over_50m')&(a.geometric_candidate_stops>0)].merge(pd.read_csv(audit)[['uc_seq','latitude','longitude','district']],on='uc_seq',validate='one_to_one');assert len(a)==30
tr=Transformer.from_crs(4326,5179,always_xy=True);xy=np.array(tr.transform(a.longitude.values,a.latitude.values)).T;tree=cKDTree(xy)
ids={p:set(np.load(graph/(p+'_nodes.npz'))['ids']) for p in ('conservative','broader')}
lat0,lat1=a.latitude.min()-.004,a.latitude.max()+.004;lon0,lon1=a.longitude.min()-.005,a.longitude.max()+.005
found={};parents={};gate=('gate','entrance','lift_gate','swing_gate','kissing_gate','stile','turnstile')
def check(k,lat,lon,t):
 if not ('entrance' in t or t.get('barrier') in gate):return
 pt=tr.transform(lon,lat);near=tree.query_ball_point(pt,300)
 if near:found[k]=(lat,lon,t,near,pt)
for p in blocks(src):
 st=p.st.s;g=p.gran or 100
 if b'entrance' in st or b'barrier' in st:
  for group in p.groups:
   for n in group.nodes:
    lat=(p.lat_off+g*n.lat)*1e-9;lon=(p.lon_off+g*n.lon)*1e-9
    if lat0<=lat<=lat1 and lon0<=lon<=lon1:check(n.id,lat,lon,tags(st,n.keys,n.vals))
   if not group.HasField('dense'):continue
   d=group.dense;kv=np.asarray(d.kv,dtype=np.int64)
   if not len(kv):continue
   z=np.flatnonzero(kv==0);starts=np.r_[0,z[:-1]+1];tagged=np.flatnonzero(z>starts)
   if not len(tagged):continue
   lat=(p.lat_off+g*np.cumsum(np.asarray(d.lat,dtype=np.int64)))*1e-9;lon=(p.lon_off+g*np.cumsum(np.asarray(d.lon,dtype=np.int64)))*1e-9
   ix=tagged[(lat[tagged]>=lat0)&(lat[tagged]<=lat1)&(lon[tagged]>=lon0)&(lon[tagged]<=lon1)]
   if not len(ix):continue
   ni=np.cumsum(np.asarray(d.id,dtype=np.int64))
   for i in ix:
    v=kv[starts[i]:z[i]];check(int(ni[i]),float(lat[i]),float(lon[i]),tags(st,v[::2],v[1::2]))
 if found and any(k in st for k in (b'building',b'leisure',b'amenity',b'tourism')):
  for group in p.groups:
   for w in group.ways:
    t=tags(st,w.keys,w.vals)
    if not any(k in t for k in ('building','leisure','amenity','tourism')):continue
    v=0;matches=set()
    for delta in w.refs:
     v+=delta
     if v in found:matches.add(v)
    for k in matches:parents.setdefault(k,[]).append({'way_id':w.id,**{q:t[q] for q in ('name','name:ko','name:en','building','leisure','amenity','tourism','addr:housenumber','addr:street') if q in t}})
rows=[]
for k,(lat,lon,t,near,pt) in found.items():
 for i in near:rows.append(dict(uc_seq=int(a.iloc[i].uc_seq),osm_node_id=k,latitude=lat,longitude=lon,distance_to_catalog_m=round(float(np.linalg.norm(np.array(pt)-xy[i])),3),entrance=t.get('entrance',''),barrier=t.get('barrier',''),name=t.get('name',''),foot=t.get('foot',''),access=t.get('access',''),locked=t.get('locked',''),conservative_node=k in ids['conservative'],broader_node=k in ids['broader'],parent_ways=json.dumps(parents.get(k,[]),ensure_ascii=False),status='unverified_candidate'))
f=pd.DataFrame(rows).sort_values(['uc_seq','distance_to_catalog_m']);f.to_csv(out/'full_pbf_entrance_candidates.csv',index=False)
s=a[['uc_seq','district','latitude','longitude','offset_m','geometric_candidate_stops']].copy();s['tagged_candidates_300m']=s.uc_seq.map(f.groupby('uc_seq').size()).fillna(0).astype(int);s['broader_graph_node_candidates']=s.uc_seq.map(f[f.broader_node].groupby('uc_seq').size()).fillna(0).astype(int);s['parent_way_candidates']=s.uc_seq.map(f[f.parent_ways!='[]'].groupby('uc_seq').size()).fillna(0).astype(int);s['exact_entrance_verified']=False;s.to_csv(out/'full_pbf_entrance_summary.csv',index=False)
print(s.to_string(index=False));print('TOTAL',len(f),'unique nodes',len(found),'with candidates',(s.tagged_candidates_300m>0).sum(),'graph node candidates',(s.broader_graph_node_candidates>0).sum(),'parent candidates',(s.parent_way_candidates>0).sum(),flush=True)
