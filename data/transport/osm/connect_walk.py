"""Candidate pedestrian access: January 2025 OSM + March weekday KTDB.
Run: python connect_walk.py GRAPH_DIR FEED.zip ATTRACTION_AUDIT.csv OUTPUT_DIR
Requires scipy, shapely>=2, pandas, numpy, pyproj. OSM (c) contributors ODbL.
Stop IDs and detailed distance tables are private pending KTDB reuse permission.
"""
import sys, json, hashlib, zipfile
from pathlib import Path
import numpy as np, pandas as pd, shapely
from shapely.strtree import STRtree
from scipy.sparse import load_npz, csr_matrix, coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from pyproj import Transformer

SNAP=50.; EGRESS=1500.; TRANSFER=600.
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def project(lon,lat):
    return np.column_stack(Transformer.from_crs(4326,5179,always_xy=True).transform(np.asarray(lon,float),np.asarray(lat,float)))
def stats(x):
    x=np.asarray(x,float);x=x[np.isfinite(x)]
    return {'n':len(x),'median':round(float(np.median(x)),3) if len(x) else None,'p90':round(float(np.quantile(x,.9)),3) if len(x) else None,'max':round(float(x.max()),3) if len(x) else None}
def attach(g,xy,points):
    # Prior graph outputs are symmetric; fail rather than silently ignoring directional rules.
    assert (g!=g.T).nnz==0 and np.isfinite(g.data).all() and (g.data>0).all()
    a,b=g.nonzero();keep=a<b;a=a[keep];b=b[keep];delta=xy[b]-xy[a];lens=np.linalg.norm(delta,axis=1)
    assert (lens>0).all()
    geom=shapely.linestrings(np.stack([xy[a],xy[b]],axis=1));tree=STRtree(geom)
    pair,dist=tree.query_nearest(shapely.points(points),all_matches=True,return_distance=True)
    # Deterministic tie: lexicographically first edge, node order is original OSM ID order.
    order=np.lexsort((pair[1],dist,pair[0]));pair=pair[:,order];dist=dist[order];first=np.r_[True,pair[0,1:]!=pair[0,:-1]]
    edge=pair[1,first];off=dist[first];assert np.array_equal(pair[0,first],np.arange(len(points)))
    frac=np.clip(np.einsum('ij,ij->i',points-xy[a[edge]],delta[edge])/lens[edge]**2,0,1)
    proj=xy[a[edge]]+frac[:,None]*delta[edge];assert np.allclose(np.linalg.norm(proj-points,axis=1),off,atol=1e-6)
    # Add snap vertices along the selected edge, not at coincident geometries on other edges.
    # Keep original graph arcs; subdivision preserves their original metric length.
    snapid=np.full(len(points),-1,np.int32);newu=[];newv=[];neww=[];n=len(xy)
    use=np.flatnonzero(off<=SNAP);order=use[np.lexsort((frac[use],edge[use]))]
    for group in np.split(order,np.flatnonzero(np.diff(edge[order]))+1):
        if not len(group):continue
        e=edge[group[0]];last=a[e];prev=0.
        for i in group:
            t=frac[i]
            if t<=1e-12:snapid[i]=a[e];continue
            if t>=1-1e-12:snapid[i]=b[e];continue
            if abs(t-prev)<=1e-12:snapid[i]=last;continue
            k=n;n+=1;snapid[i]=k;newu.extend([last,k]);newv.extend([k,last]);neww.extend([(t-prev)*lens[e]]*2);last=k;prev=t
        if last!=a[e]:newu.extend([last,b[e]]);newv.extend([b[e],last]);neww.extend([(1-prev)*lens[e]]*2)
    old=g.tocoo();aug=coo_matrix((np.r_[old.data,neww],(np.r_[old.row,newu].astype(int),np.r_[old.col,newv].astype(int))),shape=(n,n)).tocsr()
    assert (aug!=aug.T).nnz==0 and (aug.data>0).all()
    return aug,snapid,off,a[edge],b[edge],frac

def synthetic():
    # Two crossing but unconnected edges. Two projections onto same edge retain direct distance.
    xy=np.array([[0.,0],[100.,0],[50.,-40],[50.,40]])
    g=csr_matrix(([100.,100.,80.,80.],([0,1,2,3],[1,0,3,2])),shape=(4,4))
    a,s,o,*_=attach(g,xy,np.array([[20.,2.],[80.,3.],[51.,20.],[200.,200.]]))
    d=dijkstra(a,indices=s[0],limit=200)
    assert abs(d[s[1]]+o[0]+o[1]-65)<1e-8 and np.isinf(d[s[2]]) and s[3]==-1

def main(graphdir,feed,audit,out):
    synthetic();out.mkdir(parents=True,exist_ok=True);private=out/'private';private.mkdir(exist_ok=True)
    with zipfile.ZipFile(feed) as z:
        assert z.testzip() is None
        s=pd.read_csv(z.open('stops.txt'),dtype={'stop_id':str});tr=pd.read_csv(z.open('transfers.txt'),dtype=str)
        st=pd.read_csv(z.open('stop_times.txt'),usecols=['trip_id','stop_id','pickup_type','drop_off_type'],dtype={'trip_id':str,'stop_id':str})
    assert len(s)==10411 and s.stop_id.is_unique and len(tr)==22
    hasprev=st.trip_id.eq(st.trip_id.shift());hasnext=st.trip_id.eq(st.trip_id.shift(-1))
    alight=s.stop_id.isin(st.loc[hasprev & st.drop_off_type.eq(0),'stop_id']).to_numpy();board=s.stop_id.isin(st.loc[hasnext & st.pickup_type.eq(0),'stop_id']).to_numpy()
    a=pd.read_csv(audit);assert len(a)==207 and a.uc_seq.is_unique
    good=a.status.eq('match').to_numpy();sxy=project(s.stop_lon,s.stop_lat);axy=project(a.longitude,a.latitude);pts=np.vstack([sxy,axy]);ns=len(s)
    assert np.isfinite(pts).all(); tree=cKDTree(sxy); ac=tree.query_ball_point(axy,800.000001);sc=tree.query_ball_point(sxy,300.000001)
    ebase=sum(sum(alight[j] for j in v) for i,v in enumerate(ac) if good[i]);tbase=sum(sum(j!=i and board[j] for j in v) for i,v in enumerate(sc) if alight[i]);report={'source_feed_sha256':digest(feed),'audit_sha256':digest(audit),'stops':ns,'boarding_stops':int(board.sum()),'alighting_stops':int(alight.sum()),'attractions':len(a),'district_consistent':int(good.sum()),'published_transfer_records':len(tr),'snap_cap_m':SNAP,'egress_candidate_geometric_m':800,'egress_search_limit_m':EGRESS,'transfer_candidate_geometric_m':300,'transfer_search_limit_m':TRANSFER,'egress_candidate_pairs':int(ebase),'transfer_candidate_pairs':int(tbase),'synthetic_assertions':'passed','profiles':{}};details=[];all_pairs={};all_trans={}
    for profile in ('conservative','broader'):
        gp=graphdir/(profile+'_graph.npz');npf=graphdir/(profile+'_nodes.npz');g=load_npz(gp);n=np.load(npf);xy=n['xy'];ids=n['ids'];aug,snap,off,u,v,f=attach(g,xy,pts);ok=snap>=0
        print(profile,'snapped',int(ok[:ns].sum()),int((ok[ns:]&good).sum()),'augmented nodes',aug.shape[0],flush=True)
        # private snap diagnostics; no raw transit stop coordinates or identifiers published.
        pd.DataFrame({'kind':['stop']*ns+['catalog']*len(a),'id':list(s.stop_id)+list(a.uc_seq.astype(str)),'offset_m':off,'accepted':ok,'edge_start_osm_id':ids[u],'edge_end_osm_id':ids[v],'edge_fraction':f}).to_csv(private/(profile+'_snap.csv'),index=False)
        es=[];eall=[];distances=[];counts={r:0 for r in (300,500,800)};covered={r:0 for r in counts}
        for i,vv in enumerate(ac):
            cand=np.array([j for j in vv if alight[j]],int);valid=cand[ok[cand]];vals=np.full(len(cand),np.nan);idx=np.flatnonzero(ok[cand]);
            if good[i] and ok[ns+i] and len(valid):
                dd=dijkstra(aug,indices=snap[ns+i],limit=EGRESS);ds=dd[snap[valid]]+off[valid]+off[ns+i];vals[idx]=np.where(ds<=EGRESS,ds,np.nan)
            if not good[i]:continue
            geo=np.linalg.norm(sxy[cand]-axy[i],axis=1);finite=np.isfinite(vals);assert np.all(vals[finite]>=geo[finite]-1e-5)
            for j,x,y in zip(cand,geo,vals):es.append((int(a.uc_seq.iloc[i]),s.stop_id.iloc[j],x,y));eall.append((int(a.uc_seq.iloc[i]),int(j),y))
            distances.extend(vals[finite]);ct={r:int(np.sum(vals<=r)) for r in counts};
            for r in counts:counts[r]+=ct[r];covered[r]+=int(ct[r]>0)
            details.append({'profile':profile,'uc_seq':int(a.uc_seq.iloc[i]),'status':'candidate_snap' if ok[ns+i] else 'offset_over_50m','offset_m':round(float(off[ns+i]),3),'geometric_candidate_stops':len(cand),'finite_within_1500m':int(finite.sum()),'nearest_modeled_distance_m':round(float(np.nanmin(vals)),3) if finite.any() else None,**{f'stops_within_{r}m':ct[r] for r in counts}})
        for i in np.flatnonzero(~good):details.append({'profile':profile,'uc_seq':int(a.uc_seq.iloc[i]),'status':'coordinate_exception','offset_m':round(float(off[ns+i]),3)})
        pd.DataFrame(es,columns=['uc_seq','stop_id','straight_m','candidate_walk_m']).to_csv(private/(profile+'_egress.csv'),index=False);all_pairs[profile]={(i,j):x for i,j,x in eall}
        # Route only for alighting -> boarding candidates. Bounded graph search; same-platform and official transfers separate.
        ts=[];tf=[];tc={r:0 for r in (300,500,600)};cache={};
        for i in np.flatnonzero(alight & ok[:ns]):
            js=np.array([j for j in sc[i] if j!=i and board[j] and ok[j]],int)
            if not len(js):continue
            dd=dijkstra(aug,indices=snap[i],limit=TRANSFER);ds=dd[snap[js]]+off[js]+off[i];geo=np.linalg.norm(sxy[js]-sxy[i],axis=1);valid=ds<=TRANSFER
            assert np.all(ds[valid]>=geo[valid]-1e-5)
            for j,x,y in zip(js[valid],geo[valid],ds[valid]):ts.append((s.stop_id.iloc[i],s.stop_id.iloc[j],x,y));tf.append((int(i),int(j),y))
            for r in tc:tc[r]+=int(np.sum(ds<=r))
        pd.DataFrame(ts,columns=['from_stop_id','to_stop_id','straight_m','candidate_walk_m']).to_csv(private/(profile+'_transfers.csv'),index=False);all_trans[profile]={(i,j):x for i,j,x in tf}
        report['profiles'][profile]={'graph_sha256':digest(gp),'nodes_sha256':digest(npf),'stop_snap_counts':{str(r):int(np.sum(off[:ns]<=r)) for r in (25,50,100)},'eligible_attraction_snap_counts':{str(r):int(np.sum((off[ns:]<=r)&good)) for r in (25,50,100)},'stop_offset_m':stats(off[:ns]),'attraction_offset_m':stats(off[ns:][good]),'egress_finite_within_1500m':len(distances),'egress_distance_m':stats(distances),'egress_pairs_by_total_walk_m':counts,'attractions_with_any_egress_by_total_walk_m':covered,'transfer_finite_within_600m':len(ts),'transfer_distance_m':stats([t[3] for t in ts]),'transfer_pairs_by_total_walk_m':tc}
        print(json.dumps(report['profiles'][profile]),flush=True)
    # Same input pair universe, conditional on finite routes in both profiles.
    for name,dd in [('egress',all_pairs),('transfer',all_trans)]:
        c=dd['conservative'];b=dd['broader'];shared=[k for k in c.keys()&b.keys() if np.isfinite(c[k]) and np.isfinite(b[k])];cv={k for k,v in c.items() if np.isfinite(v)};bv={k for k,v in b.items() if np.isfinite(v)};report[name+'_matched']={'both':len(shared),'conservative_only':len(cv-bv),'broader_only':len(bv-cv),'absolute_difference_m':stats([abs(c[k]-b[k]) for k in shared])}
    pd.DataFrame(details).to_csv(out/'attraction_walk_summary.csv',index=False);(out/'walk_summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
