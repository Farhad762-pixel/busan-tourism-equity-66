"""Extract original OSM node IDs and complete highway ways from the source PBF.
Usage: python extract_topology.py source.pbf tiles.json pilot.osm outdir
Requires numpy, protobuf. Data (c) OpenStreetMap contributors, ODbL 1.0.
"""
import sys, struct, zlib, json, hashlib, gzip, collections, xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from google.protobuf import descriptor_pb2 as dp, descriptor_pool, message_factory
s=dp.FileDescriptorProto(name='minimal_osm.proto',package='osm',syntax='proto2')
def msg(name,fields):
    m=s.message_type.add(name=name)
    for num,name,typ in fields:
        rep=typ.startswith('*');typ=typ.lstrip('*');sub=typ not in ('s','b','i','l','z','u')
        f=m.field.add(name=name,number=num,type=11 if sub else dict(s=9,b=12,i=5,l=3,z=18,u=13)[typ],label=3 if rep else 1)
        if sub:f.type_name='.osm.'+typ
        elif rep and typ not in ('s','b'):f.options.packed=True
msg('BH',[(1,'type','s'),(3,'datasize','i')]);msg('Blob',[(1,'raw','b'),(2,'raw_size','i'),(3,'zlib_data','b')]);msg('ST',[(1,'s','*b')]);msg('Node',[(1,'id','z'),(2,'keys','*u'),(3,'vals','*u'),(8,'lat','z'),(9,'lon','z')]);msg('Dense',[(1,'id','*z'),(8,'lat','*z'),(9,'lon','*z'),(10,'kv','*i')]);msg('Way',[(1,'id','l'),(2,'keys','*u'),(3,'vals','*u'),(8,'refs','*z')]);msg('Group',[(1,'nodes','*Node'),(2,'dense','Dense'),(3,'ways','*Way')]);msg('Block',[(1,'st','ST'),(2,'groups','*Group'),(17,'gran','i'),(19,'lat_off','l'),(20,'lon_off','l')]);pool=descriptor_pool.DescriptorPool();pool.Add(s)
classes={m.name:message_factory.GetMessageClass(pool.FindMessageTypeByName('osm.'+m.name)) for m in s.message_type}
def blocks(path):
    with path.open('rb') as f:
        while (n:=f.read(4)):
            assert len(n)==4;length=struct.unpack('>I',n)[0];assert 0<length<=65536
            h=classes['BH'].FromString(f.read(length));assert 0<h.datasize<=32*1024**2
            raw=f.read(h.datasize);assert len(raw)==h.datasize;b=classes['Blob'].FromString(raw);data=b.raw if b.HasField('raw') else zlib.decompress(b.zlib_data)
            if b.HasField('raw_size'):assert len(data)==b.raw_size
            if h.type=='OSMData':yield classes['Block'].FromString(data)
            else:assert h.type=='OSMHeader'
def tags(st,k,v):return {st[a].decode():st[b].decode() for a,b in zip(k,v)}
def nodes_in(p,bbox=None,needed=None):
    st=p.st.s;g=p.gran or 100
    for group in p.groups:
        for n in group.nodes:
            lat=(p.lat_off+g*n.lat)*1e-9;lon=(p.lon_off+g*n.lon)*1e-9
            if (needed is not None and n.id in needed) or (bbox is not None and bbox[0]<=lat<=bbox[2] and bbox[1]<=lon<=bbox[3]):yield n.id,(lat,lon,tags(st,n.keys,n.vals))
        if not group.HasField('dense'):continue
        d=group.dense;ids=np.cumsum(np.asarray(d.id,dtype=np.int64));lat=(p.lat_off+g*np.cumsum(np.asarray(d.lat,dtype=np.int64)))*1e-9;lon=(p.lon_off+g*np.cumsum(np.asarray(d.lon,dtype=np.int64)))*1e-9
        if bbox is not None:
            sel=np.flatnonzero((lat>=bbox[0])&(lat<=bbox[2])&(lon>=bbox[1])&(lon<=bbox[3]))
        else:
            if not len(ids):continue
            lo=np.searchsorted(needed,ids.min());hi=np.searchsorted(needed,ids.max(),side='right')
            if lo==hi:continue
            target=needed[lo:hi];ix=np.searchsorted(ids,target)
            safe=np.minimum(ix,len(ids)-1)
            if np.any(ids[1:]<ids[:-1]):
                sel=np.flatnonzero(np.isin(ids,target,kind='sort'))
            else:sel=ix[(ix<len(ids))&(ids[safe]==target)]
        if not len(sel):continue
        kv=np.asarray(d.kv,dtype=np.int64);ends=np.flatnonzero(kv==0) if len(kv) else None
        if ends is not None:assert len(ends)==len(ids),'Unexpected dense tag encoding'
        for i in sel:
            a=kv[0 if i==0 else ends[i-1]+1:ends[i]] if ends is not None else []
            yield int(ids[i]),(float(lat[i]),float(lon[i]),tags(st,a[::2],a[1::2]))
def main(src,plan,pilot,out):
    out.mkdir(exist_ok=True,parents=True);tiles=json.loads(plan.read_text())['tiles'];b=[min(t['bbox'][0] for t in tiles),min(t['bbox'][1] for t in tiles),max(t['bbox'][2] for t in tiles),max(t['bbox'][3] for t in tiles)]
    nodes={};ways={};counts=collections.Counter();seen_ways=False
    for p in blocks(src):
        st=p.st.s
        for group in p.groups:
            if len(group.nodes)+len(group.dense.id):assert not seen_ways
            if len(group.ways):seen_ways=True
        nodes.update(nodes_in(p,bbox=b))
        for group in p.groups:
            counts['national_nodes']+=len(group.nodes)+len(group.dense.id);counts['national_ways']+=len(group.ways)
            for w in group.ways:
                t=tags(st,w.keys,w.vals)
                if 'highway' not in t:continue
                refs=[];r=0
                for delta in w.refs:r+=delta;refs.append(r)
                if any(r in nodes for r in refs):ways[w.id]=(refs,t)
    used={r for refs,t in ways.values() for r in refs};missing=used-nodes.keys();nodes={k:v for k,v in nodes.items() if k in used};print('first pass',len(ways),len(nodes),'external needed',len(missing),flush=True)
    if missing:
        needed=np.array(sorted(missing),dtype=np.int64);remaining=set(missing)
        for p in blocks(src):
            recovered=dict(nodes_in(p,needed=needed));nodes.update(recovered);remaining.difference_update(recovered)
            if not remaining:break
    assert used==nodes.keys(),len(used-nodes.keys());assert all(len(refs)>=2 for refs,t in ways.values())
    root=ET.parse(pilot).getroot();pn={int(e.attrib['id']):(float(e.attrib['lat']),float(e.attrib['lon']),{t.attrib['k']:t.attrib['v'] for t in e.findall('tag')}) for e in root.findall('node')};pw={int(e.attrib['id']):([int(n.attrib['ref']) for n in e.findall('nd')],{t.attrib['k']:t.attrib['v'] for t in e.findall('tag')}) for e in root.findall('way')}
    pb=[35.145,129.050,35.165,129.075];jw={k:v for k,v in ways.items() if any(pb[0]<=nodes[r][0]<=pb[2] and pb[1]<=nodes[r][1]<=pb[3] for r in v[0])};jn={r:nodes[r] for refs,t in jw.values() for r in refs}
    def compare(j,m,node=False):
        common=j.keys()&m.keys();same=sum((abs(j[k][0]-m[k][0])<1e-8 and abs(j[k][1]-m[k][1])<1e-8 and j[k][2]==m[k][2]) if node else j[k]==m[k] for k in common);return dict(january=len(j),march=len(m),shared=len(common),unchanged=same,changed=len(common)-same,january_only=len(j.keys()-m.keys()),march_only=len(m.keys()-j.keys()))
    summary=dict(source_bytes=src.stat().st_size,source_sha256=hashlib.file_digest(src.open('rb'),'sha256').hexdigest(),counts=dict(counts),bbox_s_w_n_e=b,ways=len(ways),nodes=len(nodes),missing_refs=0,external_nodes_recovered=len(missing),highway_types=dict(collections.Counter(t['highway'] for refs,t in ways.values())),pilot_ways=compare(jw,pw),pilot_nodes=compare(jn,pn,True))
    (out/'topology_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
    with gzip.GzipFile(filename=str(out/'busan_20250101_highways.osm.gz'),mode='wb',compresslevel=3,mtime=0) as f:
        f.write(b'<?xml version="1.0" encoding="UTF-8"?><osm version="0.6" generator="research-extract"><note>Data (c) OpenStreetMap contributors, ODbL 1.0</note>\n')
        for k,(lat,lon,t) in sorted(nodes.items()):
            e=ET.Element('node',id=str(k),lat=f'{lat:.7f}',lon=f'{lon:.7f}');[ET.SubElement(e,'tag',k=a,v=v) for a,v in t.items()];f.write(ET.tostring(e,encoding='utf-8')+b'\n')
        for k,(refs,t) in sorted(ways.items()):
            e=ET.Element('way',id=str(k));[ET.SubElement(e,'nd',ref=str(r)) for r in refs];[ET.SubElement(e,'tag',k=a,v=v) for a,v in t.items()];f.write(ET.tostring(e,encoding='utf-8')+b'\n')
        f.write(b'</osm>\n')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
