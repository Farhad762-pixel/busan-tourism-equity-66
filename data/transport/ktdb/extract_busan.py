"""KTDB local bus/urban rail extraction. Usage: python extract_busan.py ARCHIVE_ROOT OUTPUT_DIR [YEAR ...]. Requires pandas, numpy, pyshp, pyproj, shapely>=2."""
import json, sys, tempfile, zipfile, shutil
from pathlib import Path
from itertools import groupby
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
import numpy as np
import shapefile
import shapely
from shapely.geometry import shape
from pyproj import CRS, Transformer

def archive(root,year,kind):
    paths=list((root/'originals'/str(year)/kind).glob('*'))
    assert len(paths)==1, paths
    return paths[0]

def member(z,name):
    return next(n for n in z.namelist() if n.rsplit('/',1)[-1]==name)

def table(z,name):
    with z.open(member(z,name)) as f:
        return pd.read_csv(f,dtype=str,encoding='utf-8-sig',keep_default_na=False)

def boundaries(root,year):
    with tempfile.TemporaryDirectory() as td, zipfile.ZipFile(archive(root,year,'boundaries')) as z:
        for n in z.namelist():
            if n.lower().endswith(('.shp','.shx','.dbf','.prj')):
                with z.open(n) as src,(Path(td)/Path(n).name).open('wb') as dst:
                    shutil.copyfileobj(src,dst)
        p=next(Path(td).glob('*.shp'))
        crs=CRS.from_wkt(p.with_suffix('.prj').read_text())
        r=shapefile.Reader(str(p),encoding='cp949')
        d={}; repaired=[]
        for i,rec in enumerate(r.iterRecords()):
            if rec['DISTRICT_T']=='3' and rec['UPDISTRICT']=='21':
                g=shape(r.shape(i).__geo_interface__)
                if not g.is_valid:
                    repaired.append(rec['DISTRICT_I']); g=shapely.make_valid(g)
                assert g.is_valid and not g.is_empty
                d[rec['DISTRICT_I']]=(rec['DISTRICT_N'],g)
        assert len(d)==16
        return crs,d,repaired

def extract(root,out,year):
    by=min(year,2024)
    crs,d,repaired=boundaries(root,by)
    with zipfile.ZipFile(archive(root,year,'gtfs')) as z:
        stops=table(z,'stops.txt'); routes=table(z,'routes.txt'); trips=table(z,'trips.txt')
        for df,key in [(stops,'stop_id'),(routes,'route_id'),(trips,'trip_id')]:
            assert df[key].is_unique,(year,key)
        lon=pd.to_numeric(stops.stop_lon,errors='coerce').to_numpy(); lat=pd.to_numeric(stops.stop_lat,errors='coerce').to_numpy()
        x,y=Transformer.from_crs('EPSG:4326',crs,always_xy=True).transform(lon,lat)
        district=np.full(len(stops),'',dtype=object); overlaps=0
        for k,(name,g) in sorted(d.items()):
            m=shapely.intersects_xy(g,x,y); overlaps+=int(np.sum(m & (district!=''))); district[m & (district=='')]=k
        stops['busan_district_id']=district
        seed=set(stops.loc[district!='','stop_id']); seed_b={s.encode() for s in seed}
        buffer=shapely.union_all([v[1] for v in d.values()]).buffer(500)
        buffered=set(stops.loc[shapely.intersects_xy(buffer,x,y),'stop_id'])
        local_routes=set(routes.loc[routes.route_type.isin(['0','1']),'route_id'])
        local_trips=set(trips.loc[trips.route_id.isin(local_routes),'trip_id']); local_b={s.encode() for s in local_trips}
        used_trips=set(); seen=set(); used_stops=set(); n=0; rows=0; inside_rows=0
        target=out/f'{year}_busan_local_gtfs.zip'
        print(f'{year}: {len(seed)} geographic seeds; scanning',flush=True)
        with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as dest:
            with z.open(member(z,'stop_times.txt')) as f,dest.open('stop_times.txt','w',force_zip64=True) as w:
                header=f.readline(); assert header.decode('utf-8-sig').strip().split(',')[:5]==['trip_id','arrival_time','departure_time','stop_id','stop_sequence']
                w.write(header)
                for tid,group in groupby(f,key=lambda line:line.split(b',',1)[0]):
                    if tid in seen: raise ValueError(f'Noncontiguous trip {tid!r}')
                    seen.add(tid)
                    if tid not in local_b:
                        n+=sum(1 for _ in group); continue
                    lines=list(group); n+=len(lines)
                    fields=[line.split(b',',4) for line in lines]
                    if any(len(a)!=5 for a in fields): raise ValueError('Malformed row')
                    ids=[a[3] for a in fields]; count=sum(s in seed_b for s in ids)
                    if not count: continue
                    used_trips.add(tid.decode()); used_stops.update(s.decode() for s in ids)
                    rows+=len(lines); inside_rows+=count; w.writelines(lines)
            t=trips[trips.trip_id.isin(used_trips)]; r=routes[routes.route_id.isin(t.route_id)]; s=stops[stops.stop_id.isin(used_stops)]
            assert len(t)==len(used_trips) and len(s)==len(used_stops)
            for name,df in [('stops.txt',s.drop(columns='busan_district_id')),('routes.txt',r),('trips.txt',t),('stop_districts.csv',s[['stop_id','busan_district_id']])]:
                dest.writestr(name,df.to_csv(index=False).encode('utf-8'))
            for name in ['agency.txt','calendar.txt']:
                dest.writestr(name,z.read(member(z,name)))
            transfer_count=None
            if any(n.endswith('/transfers.txt') for n in z.namelist()):
                tr=table(z,'transfers.txt'); tr=tr[tr.from_stop_id.isin(used_stops)&tr.to_stop_id.isin(used_stops)]; transfer_count=len(tr); dest.writestr('transfers.txt',tr.to_csv(index=False).encode())
        serving=s[s.busan_district_id!='']; counts=serving.groupby('busan_district_id').size().to_dict()
        result=dict(year=year,boundary_year=by,nationwide_stop_time_rows=n,city_seed_stops=len(seed),buffer_500m_seed_stops=len(buffered),served_city_stops=len(serving),network_stops=len(s),external_stops=len(s)-len(serving),bus_routes=int((r.route_type=='0').sum()),rail_routes=int((r.route_type=='1').sum()),trips=len(t),stop_time_rows=rows,city_stop_time_rows=inside_rows,transfer_rows=transfer_count,boundary_repairs=repaired,boundary_overlap_assignments=overlaps,districts=[dict(id=k,name=v[0],served_stops=int(counts.get(k,0))) for k,v in sorted(d.items())],zip_bytes=target.stat().st_size)
        (out/f'{year}_summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)); print(json.dumps(result,ensure_ascii=False),flush=True)
        return result

if __name__=='__main__':
    root=Path(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True); years=list(map(int,sys.argv[3:])) or list(range(2022,2026))
    with ProcessPoolExecutor(max_workers=min(4,len(years))) as pool:
        futures=[pool.submit(extract,root,out,y) for y in years]
        results=[f.result() for f in futures]
    pd.DataFrame([{k:v for k,v in r.items() if k!='districts'} for r in results]).to_csv(out/'annual_summary.csv',index=False)
    pd.DataFrame([dict(year=r['year'],boundary_year=r['boundary_year'],**d) for r in results for d in r['districts']]).to_csv(out/'district_summary.csv',index=False)
