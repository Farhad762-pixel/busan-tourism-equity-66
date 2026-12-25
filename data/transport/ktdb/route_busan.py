"""KTDB March weekday earliest-arrival routing. Run: python route_busan.py FEED.zip OUTPUT_DIR.
Requires pandas, numpy, scipy, pyproj, numba. Estimates, not live travel times."""
import sys,json,zipfile,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from scipy.spatial import cKDTree
from pyproj import Transformer
from numba import njit
INF=10**9
@njit
def scan(c,ptr,dst,dur,origin,departure,nt):
    ready=np.full(len(ptr)-1,INF,np.int64); arrival=ready.copy(); rides=np.zeros(nt,np.bool_)
    ready[origin]=departure; arrival[origin]=departure
    for u,v,t,d,a,p,b in c:
        if d<departure: continue
        if not rides[t]:
            if p!=0 or ready[u]>d: continue
            rides[t]=True
        if b!=0 or a>=arrival[v]: continue
        arrival[v]=a
        for j in range(ptr[v],ptr[v+1]):
            w=dst[j]; r=a+dur[j]
            if r<ready[w]: ready[w]=r
    return arrival

def secs(x):
    v=x.str.split(':',expand=True).astype('int32').to_numpy()
    assert v.shape[1]==3 and (v>=0).all() and (v[:,1:]<60).all()
    return v@np.array([3600,60,1],np.int32)

def load(path):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        def read(n): return pd.read_csv(z.open(n),dtype=str,keep_default_na=False)
        stops=read('stops.txt'); trips=read('trips.txt'); routes=read('routes.txt'); st=read('stop_times.txt'); transfers=read('transfers.txt')
    ids={s:i for i,s in enumerate(stops.stop_id)}; tid={s:i for i,s in enumerate(trips.trip_id)}
    assert len(ids)==len(stops) and len(tid)==len(trips)
    assert set(routes.route_type)<={'0','1'} and set(trips.route_id)<=set(routes.route_id)
    s=st.stop_id.map(ids).to_numpy(dtype=np.int32); t=st.trip_id.map(tid).to_numpy(dtype=np.int32)
    a=secs(st.arrival_time); d=secs(st.departure_time); q=st.stop_sequence.astype(int).to_numpy(); p=st.pickup_type.astype(int).to_numpy(); b=st.drop_off_type.astype(int).to_numpy()
    same=t[:-1]==t[1:]; assert set(p)<={0,1} and set(b)<={0,1}
    assert np.all(q[1:][same]>q[:-1][same]) and np.all(d>=a)
    assert len(np.unique(t[np.r_[True,~same]]))==len(tid)
    assert np.all(a[1:][same]>d[:-1][same]), 'Nonpositive connection time'
    c=np.column_stack([s[:-1][same],s[1:][same],t[:-1][same],d[:-1][same],a[1:][same],p[:-1][same],b[1:][same]]).astype(np.int32)
    c=c[np.argsort(c[:,3],kind='stable')]
    x,y=Transformer.from_crs(4326,5179,always_xy=True).transform(stops.stop_lon.astype(float),stops.stop_lat.astype(float)); xy=np.column_stack([x,y]); assert np.isfinite(xy).all()
    return c,ids,xy,transfers,len(tid),len(routes)

def footpaths(xy,ids,transfers,radius=300,speed=1.2,detour=1.3,buffer=120):
    edges=[{i:buffer} for i in range(len(xy))]
    if radius:
        for i,j in cKDTree(xy).query_pairs(radius,output_type='ndarray'):
            cost=int(np.ceil(np.linalg.norm(xy[i]-xy[j])*detour/speed))+buffer
            edges[i][j]=cost; edges[j][i]=cost
    for r in transfers.itertuples():
        assert r.transfer_type=='2'
        edges[ids[r.from_stop_id]][ids[r.to_stop_id]]=int(r.min_transfer_time)+buffer
    ptr=[0]; dst=[]; dur=[]
    for e in edges:
        for j,v in sorted(e.items()): dst.append(j);dur.append(v)
        ptr.append(len(dst))
    return np.array(ptr,np.int32),np.array(dst,np.int32),np.array(dur,np.int32)

def tests():
    c=np.array([[0,1,0,100,200,0,0],[1,2,0,205,300,1,0],[1,3,1,220,250,0,0],[1,3,2,330,400,0,0],[0,4,3,110,190,1,0],[0,5,4,120,180,0,1],[5,4,4,185,290,1,0]],np.int32); c=c[np.argsort(c[:,3])]
    ptr=np.arange(7,dtype=np.int32); dst=np.arange(6,dtype=np.int32); dur=np.full(6,120,np.int32)
    assert list(scan(c,ptr,dst,dur,0,90,5))==[90,200,300,400,290,INF]
    a=scan(c,ptr,dst,dur,0,101,5); assert a[2]==INF and a[3]==INF
    c=np.array([[0,1,0,100,200,0,0],[2,3,1,300,400,0,0]],np.int32)
    ptr=np.array([0,1,3,4,5],np.int32); dst=np.array([0,1,2,2,3],np.int32); dur=np.array([120,120,90,120,120],np.int32)
    assert scan(c,ptr,dst,dur,0,90,2)[3]==400
    dur[2]=101; assert scan(c,ptr,dst,dur,0,90,2)[3]==INF

ANCHORS={'Busan Station':'RS_ACC1_S-2-0113','Seomyeon L1':'RS_ACC1_S-2-0119','Haeundae':'RS_ACC1_S-2-0203','Gwangan':'RS_ACC1_S-2-0209','Dadaepo Beach':'RS_ACC1_S-2-0095','Osiria':'RS_ACC1_S-2-8012','Gijang':'RS_ACC1_S-2-8013','Sasang L2':'RS_ACC1_S-2-0227','Gimhae Airport LRT':'RS_ACC1_S-2-4804'}
def run(path,out):
    tests(); c,ids,xy,tr,nt,nr=load(path); out.mkdir(parents=True,exist_ok=True)
    anchors={k:ids[v] for k,v in ANCHORS.items()}; rows=[]; configs=[]
    for radius in [0,300,500]:
        fp=footpaths(xy,ids,tr,radius); configs.append({'radius_m':radius,'edges_including_self':len(fp[1]),'explicit_transfer_rows':len(tr)})
        for hr in [9,12,17]:
            for o,i in anchors.items():
                a=scan(c,*fp,i,hr*3600,nt)
                for d,j in anchors.items():
                    if o==d: continue
                    val=None if a[j]>=INF else int(a[j]-hr*3600)
                    rows.append(dict(radius_m=radius,departure=f'{hr:02}:00',origin=o,destination=d,elapsed_seconds=val))
    df=pd.DataFrame(rows); df.to_csv(out/'station_benchmark.csv',index=False)
    summary=df.groupby('radius_m').elapsed_seconds.agg(['size','count','median','min','max']).reset_index(); summary.to_csv(out/'routing_summary.csv',index=False)
    pivot=df.pivot(index=['departure','origin','destination'],columns='radius_m',values='elapsed_seconds'); assert ((pivot[300]<=pivot[0])|pivot[0].isna()).all(); assert ((pivot[500]<=pivot[300])|pivot[300].isna()).all()
    report={'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'stops':len(ids),'routes':nr,'trips':nt,'connections':len(c),'synthetic_assertions':'passed','monotonic_radius_check':'passed','configs':configs,'station_pairs_per_departure':len(anchors)*(len(anchors)-1),'departure_hours':[9,12,17]}
    (out/'routing_validation.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2)); print(summary.to_string(index=False)); print(df[(df.radius_m==300)&(df.departure=='09:00')&(df.origin=='Busan Station')].to_string(index=False))
if __name__=='__main__': run(Path(sys.argv[1]),Path(sys.argv[2]))
