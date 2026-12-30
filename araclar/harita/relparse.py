import osmium, pyarrow.parquet as pq, json, time
t0=time.time()
seg=pq.read_table('../data/segment.parquet',columns=['id','sources']).to_pylist()
ways=set()
for s in seg:
    for x in s['sources'] or []:
        r=x.get('record_id') or ''
        if r.startswith('w'): ways.add(int(r[1:].split('@')[0]))
print('ways',len(ways))
out=[]
fp=osmium.FileProcessor('../data/relations.osm.pbf',osmium.osm.RELATION)
n=0
for r in fp:
    n+=1
    t=r.tags
    ty=t.get('type')
    if ty not in('route','route_master','restriction','site','multipolygon','boundary','public_transport','network'): continue
    m=[(x.type,x.ref,x.role) for x in r.members]
    hit=sum(1 for a,b,c in m if a=='w' and b in ways)
    if (ty=='route' and hit) or (ty!='route' and ty!='boundary' and ty!='multipolygon' and hit):
        out.append(dict(id=r.id,tags={k:v for k,v in t},hit=hit,members=m))
json.dump(out,open('../data/rel_ordu.json','w'),ensure_ascii=False)
print(n,'rels',len(out),'hits',round(time.time()-t0,1),'s')
for o in out:
    print(o['id'],o['hit'],len(o['members']),{k:v for k,v in o['tags'].items() if k in('type','route','ref','name','network','operator','restriction','from','to')})
