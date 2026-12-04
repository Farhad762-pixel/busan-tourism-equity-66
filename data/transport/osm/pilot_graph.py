"""Exploratory OSM node-topology diagnostic; not a pedestrian router."""
import sys, json, xml.etree.ElementTree as ET
from collections import defaultdict

def tags(e): return {t.attrib['k']:t.attrib['v'] for t in e.findall('tag')}
root=ET.parse(sys.argv[1]).getroot()
nodes={e.attrib['id']:tags(e) for e in root.findall('node')}
ways=root.findall('way')
local={'residential','service','living_street','unclassified','footway','path','pedestrian','steps','track'}
extra={'primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','cycleway'}
blocked={'no','private','customers','destination','permit','use_sidepath'}
for label,allowed in [('local_candidate',local),('broader_candidate',local|extra)]:
    adj=defaultdict(set); kept=0; edges=set()
    for w in ways:
        t=tags(w); foot=t.get('foot'); access=t.get('access')
        if foot in blocked or t.get('motorroad')=='yes' or (foot not in {'yes','designated','permissive'} and access in blocked): continue
        if t.get('highway') not in allowed: continue
        ids=[n.attrib['ref'] for n in w.findall('nd')]; assert all(n in nodes for n in ids)
        kept+=1
        for a,b in zip(ids,ids[1:]):
            if a==b:continue
            # Do not traverse explicitly tagged barrier nodes in this simple test.
            if any(nodes[n].get('barrier') not in (None,'no','entrance') for n in (a,b)):continue
            adj[a].add(b);adj[b].add(a);edges.add(tuple(sorted((a,b))))
    remaining=set(adj);sizes=[]
    while remaining:
        stack=[remaining.pop()];n=0
        while stack:
            u=stack.pop();n+=1
            for v in adj[u]:
                if v in remaining:remaining.remove(v);stack.append(v)
        sizes.append(n)
    print(json.dumps(dict(scenario=label,candidate_ways=kept,connected_nodes=len(adj),unique_undirected_segments=len(edges),components=len(sizes),largest_component=max(sizes,default=0),largest_share=round(max(sizes,default=0)/max(1,len(adj)),6))))
