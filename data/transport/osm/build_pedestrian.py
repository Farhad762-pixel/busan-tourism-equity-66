"""January 2025 candidate pedestrian graph; not a validated pedestrian router.
Usage: python build_pedestrian.py topology.osm.gz march_pilot.osm attraction_audit.csv OUTPUT_DIR
Data (c) OpenStreetMap contributors, ODbL 1.0. Requires numpy, scipy, pandas, pyproj.
"""
import collections,gzip,hashlib,json,sys,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,pandas as pd
from pyproj import Transformer
from scipy.sparse import csr_matrix,save_npz
from scipy.sparse.csgraph import connected_components,dijkstra
from scipy.spatial import cKDTree
YES={'yes','designated','permissive','official'}
LOCAL={'residential','living_street','unclassified','service','footway','path','pedestrian','steps','track','corridor'}
MAIN={'primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','cycleway'}
SIDE={'yes','both','left','right'}
def tags(e):return {t.get('k'):t.get('v') for t in e.findall('tag')}
def read(p):
    nodes={};ways={};f=gzip.open(p,'rb') if p.suffix=='.gz' else p.open('rb')
    with f:
        it=ET.iterparse(f,events=('start','end'));_,root=next(it)
        for event,e in it:
            if event!='end':continue
            if e.tag=='node':
                k=int(e.get('id'));assert k not in nodes;nodes[k]=(float(e.get('lon')),float(e.get('lat')),tags(e));root.remove(e)
            elif e.tag=='way':
                k=int(e.get('id'));assert k not in ways;ways[k]=([int(x.get('ref')) for x in e.findall('nd')],tags(e));root.remove(e)
    assert all(r in nodes for refs,t in ways.values() for r in refs)
    return nodes,ways

def permission(t):return t.get('foot',t.get('access','yes')) in YES

def conditional(t):return any('conditional' in k and k.split(':')[0] in {'foot','access','oneway'} for k in t)
def node_ok(t):
    return permission(t) and not conditional(t) and (t.get('barrier') in (None,'no','entrance') or t.get('foot') in YES and t.get('locked')!='yes') and t.get('locked')!='yes'
def directions(t,broad):
    h=t.get('highway');foot=t.get('foot');explicit=foot in YES
    if not permission(t) or conditional(t) or t.get('motorroad')=='yes':return 0,'access_or_conditional'
    if t.get('area')=='yes' or t.get('indoor')=='yes' or h in {'corridor','elevator'} or t.get('conveying') not in (None,'no'):return 0,'area_indoor_vertical'
    if h not in LOCAL|MAIN:return 0,'unsupported_class'
    if t.get('sidewalk')=='separate' or foot=='use_sidepath':return 0,'separate_sidepath'
    if h in MAIN and not (explicit or (h!='cycleway' and (t.get('sidewalk') in SIDE or any(t.get(k)=='yes' for k in ('sidewalk:left','sidewalk:right','sidewalk:both')))) or (broad and h!='cycleway')):return 0,'uncertain_main_access'
    # General vehicle oneway is not used for foot; explicit foot directions only.
    f=t.get('oneway:foot','no');d={'no':3,'yes':1,'1':1,'true':1,'-1':2,'false':3,'0':3}.get(f,0)
    for k,bit in [('forward',1),('backward',2)]:
        if t.get('foot:'+k,t.get('access:'+k,'yes')) not in YES:d &= ~bit
    return d,'included' if d else 'direction_blocked'

def graph(nodes,ways,broad):
    ids=np.array(sorted(nodes),dtype=np.int64);ix={int(k):i for i,k in enumerate(ids)}
    lon,lat=np.array([nodes[k][:2] for k in ids]).T;x,y=Transformer.from_crs(4326,5179,always_xy=True).transform(lon,lat);xy=np.column_stack([x,y]);ok=np.array([node_ok(nodes[k][2]) for k in ids]);u=[];v=[];reasons=collections.Counter();cuts=0;zero=0;retained=0
    for refs,t in ways.values():
        d,reason=directions(t,broad);reasons[reason]+=1
        if not d:continue
        retained+=1
        for a,b in zip(refs,refs[1:]):
            i,j=ix[a],ix[b]
            if i==j:continue
            if not (ok[i] and ok[j]):cuts+=1;continue
            if d&1:u.append(i);v.append(j)
            if d&2:u.append(j);v.append(i)
    u=np.array(u,np.int32);v=np.array(v,np.int32);w=np.linalg.norm(xy[u]-xy[v],axis=1);zero=int((w==0).sum());w=np.maximum(w,0.01)
    order=np.lexsort((w,v,u));u=u[order];v=v[order];w=w[order];keep=np.r_[True,(u[1:]!=u[:-1])|(v[1:]!=v[:-1])];u=u[keep];v=v[keep];w=w[keep]
    active=np.unique(np.r_[u,v]);g=csr_matrix((w,(np.searchsorted(active,u),np.searchsorted(active,v))),shape=(len(active),len(active)));ids=ids[active];xy=xy[active];n,lab=connected_components(g,directed=True,connection='weak');s=np.bincount(lab);sn,sl=connected_components(g,directed=True,connection='strong');ss=np.bincount(sl)
    stats=dict(candidate_ways=retained,active_nodes=len(ids),directed_edges=g.nnz,weak_components=n,largest_weak=int(s.max()),largest_weak_share=float(s.max()/len(ids)),strong_components=sn,largest_strong=int(ss.max()),total_directed_km=float(g.data.sum()/1000),blocked_segment_occurrences=cuts,zero_length_directed_occurrences=zero,way_decisions=dict(reasons))
    return ids,xy,g,stats

def main(src,pilot,audit,out):
    out.mkdir(exist_ok=True,parents=True);nodes,ways=read(src);assert len(nodes)==908580 and len(ways)==107094
    pn,pw=read(pilot);jw={k:(refs,t) for k,(refs,t) in ways.items() if any(129.050<=nodes[r][0]<=129.075 and 35.145<=nodes[r][1]<=35.165 for r in refs)};jn={r:nodes[r] for refs,t in jw.values() for r in refs}
    a=pd.read_csv(audit);assert len(a)==207;x,y=Transformer.from_crs(4326,5179,always_xy=True).transform(a.longitude.to_numpy(),a.latitude.to_numpy());points=np.column_stack([x,y]);summary={'input_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'profiles':{}};records=[]
    for name,broad in [('conservative',False),('broader',True)]:
        ids,xy,g,stats=graph(nodes,ways,broad);save_npz(out/(name+'_graph.npz'),g);np.savez_compressed(out/(name+'_nodes.npz'),ids=ids,xy=xy)
        dist,i=cKDTree(xy).query(points);match=a.status.eq('match').to_numpy();stats['catalog_nearest_node_median_m']=float(np.median(dist));stats['district_consistent_nearest_node_within_50m']=int(((dist<=50)&match).sum());stats['district_consistent_nearest_node_within_100m']=int(((dist<=100)&match).sum())
        for k,d,j in zip(a.uc_seq,dist,i):records.append(dict(uc_seq=int(k),profile=name,nearest_node_id=int(ids[j]),distance_m=round(float(d),3)))
        ji,jxy,jg,js=graph(jn,jw,broad);mi,mxy,mg,ms=graph(pn,pw,broad);common=np.intersect1d(ji,mi);common=np.array([k for k in common if 129.050<=jn[k][0]<=129.075 and 35.145<=jn[k][1]<=35.165]);rng=np.random.default_rng(20250315);pairs=[rng.choice(common,2,replace=False) for _ in range(100)];jd=[];md=[]
        for u,v in pairs:
            jd.append(dijkstra(jg,indices=np.searchsorted(ji,u),directed=True)[np.searchsorted(ji,v)]);md.append(dijkstra(mg,indices=np.searchsorted(mi,u),directed=True)[np.searchsorted(mi,v)])
        jd=np.array(jd);md=np.array(md);both=np.isfinite(jd)&np.isfinite(md);stats['pilot']={'january':js,'march':ms,'shared_internal_active_nodes':len(common),'pairs':100,'finite_both':int(both.sum()),'january_only_finite':int((np.isfinite(jd)&~np.isfinite(md)).sum()),'march_only_finite':int((~np.isfinite(jd)&np.isfinite(md)).sum()),'neither_finite':int((~np.isfinite(jd)&~np.isfinite(md)).sum()),'median_absolute_distance_difference_m':float(np.median(abs(jd[both]-md[both]))) if both.any() else None,'max_absolute_distance_difference_m':float(np.max(abs(jd[both]-md[both]))) if both.any() else None}
        summary['profiles'][name]=stats;print(name,json.dumps(stats),flush=True)
    pd.DataFrame(records).to_csv(out/'catalog_node_diagnostic.csv',index=False);(out/'graph_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
