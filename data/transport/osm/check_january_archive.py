import json,hashlib,struct,zlib,datetime,sys,collections,xml.etree.ElementTree as ET
from pathlib import Path
import pyogrio
from shapely.geometry import box,LineString
from shapely import equals_exact
# Decode standard protobuf wire fields for the PBF header and audit every compressed blob.
def varint(b,i):
    n=0;s=0
    while True:
        v=b[i];i+=1;n|=(v&127)<<s
        if v<128:return n,i
        s+=7
        if s>63:raise ValueError('invalid varint')
def fields(b):
    i=0
    while i<len(b):
        k,i=varint(b,i);w=k&7
        if w==0:v,i=varint(b,i)
        elif w==2:n,i=varint(b,i);v=b[i:i+n];assert len(v)==n;i+=n
        elif w in (1,5):n=8 if w==1 else 4;v=b[i:i+n];i+=n
        else:raise ValueError('unsupported wire type')
        yield k>>3,v

def main(src,plan,pilot,out):
    out.mkdir(exist_ok=True,parents=True);sha=hashlib.file_digest(src.open('rb'),'sha256').hexdigest();counts=collections.Counter();header={}
    with src.open('rb') as f:
        while (p:=f.read(4)):
            assert len(p)==4;n=struct.unpack('>I',p)[0];assert 0<n<=65536;h=dict(fields(f.read(n)));size=h[3];assert 0<size<=32*1024**2
            b=f.read(size);assert len(b)==size;v=dict(fields(b));raw=v[1] if 1 in v else zlib.decompress(v[3]);assert 2 not in v or len(raw)==v[2];kind=h[1].decode();counts[kind]+=1
            if kind=='OSMHeader':
                for k,x in fields(raw):
                    if k in (4,5):header.setdefault(str(k),[]).append(x.decode())
                    elif k in (16,17,34):header[str(k)]=x.decode()
                    elif k in (32,33):header[str(k)]=x
    assert counts['OSMHeader']==1 and counts['OSMData']>0
    header['replication_timestamp_utc']=datetime.datetime.fromtimestamp(header['32'],datetime.timezone.utc).isoformat()
    print('PBF complete',sha,dict(counts),header,flush=True)
    tiles=json.loads(plan.read_text())['tiles'];bbox=(min(x['bbox'][1] for x in tiles),min(x['bbox'][0] for x in tiles),max(x['bbox'][3] for x in tiles),max(x['bbox'][2] for x in tiles))
    df=pyogrio.read_dataframe(src,layer='lines',bbox=bbox,where='highway IS NOT NULL');df=df[df.geometry.intersects(box(*bbox))].copy();print('extracted',len(df),flush=True)
    # GDAL returns lines; closed ways classified as polygons are outside this line-only diagnostic.
    assert df.osm_id.is_unique
    root=ET.parse(pilot).getroot();nodes={n.attrib['id']:(float(n.attrib['lon']),float(n.attrib['lat'])) for n in root.findall('node')};ways={w.attrib['id']:(LineString([nodes[n.attrib['ref']] for n in w.findall('nd')]),{t.attrib['k']:t.attrib['v'] for t in w.findall('tag')}) for w in root.findall('way')}
    # Overpass selected ways with at least one node inside its test bbox.
    small=df[df.geometry.intersects(box(129.050,35.145,129.075,35.165))];jan={str(r.osm_id):r for r in small.itertuples() if any(129.050<=x<=129.075 and 35.145<=y<=35.165 for x,y in r.geometry.coords)};common=jan.keys()&ways.keys();same=sum(equals_exact(jan[k].geometry,ways[k][0],tolerance=1e-8) for k in common);highway_same=sum(jan[k].highway==ways[k][1].get('highway') for k in common)
    result=dict(source_bytes=src.stat().st_size,source_sha256=sha,blocks=dict(counts),header=header,bbox_w_s_e_n=bbox,highway_line_records=len(df),unique_way_ids=int(df.osm_id.nunique()),invalid_geometries=int((~df.geometry.is_valid).sum()),empty_geometries=int(df.geometry.is_empty.sum()),highway_counts={str(k):int(v) for k,v in df.highway.value_counts().items()},pilot=dict(jan_line_ways=len(jan),march_ways=len(ways),shared=len(common),same_ordered_geometry=int(same),same_highway_tag=int(highway_same),jan_only=len(jan.keys()-ways.keys()),march_only=len(ways.keys()-jan.keys())))
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2),flush=True)
    pyogrio.write_dataframe(df,out/'busan_20250101_highway_lines.gpkg',layer='highway_lines',driver='GPKG')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
