import osmium, pyarrow.parquet as pq, json, time, struct, multiprocessing as mp, os
FN='../data/relations.osm.pbf'
def varint(b,p):
    r=s=0
    while True:
        c=b[p]; p+=1; r|=(c&127)<<s; s+=7
        if c<128: return r,p
def index():
    out=[];sz=os.path.getsize(FN)
    with open(FN,'rb') as f:
        pos=0
        while pos<sz:
            f.seek(pos); hl=struct.unpack('>I',f.read(4))[0]; h=f.read(hl)
            p=0; ds=0
            while p<hl:
                k,p=varint(h,p)
                if k&7==2: n,p=varint(h,p); p+=n
                else:
                    v,p=varint(h,p)
                    if k>>3==3: ds=v
            out.append((pos,4+hl+ds)); pos+=4+hl+ds
    return out
def work(a):
    i,parts,ways=a
    fn=f'../data/_p{i}.osm.pbf'
    with open(FN,'rb') as f, open(fn,'wb') as o:
        for pos,n in parts: f.seek(pos); o.write(f.read(n))
    res=[]
    fl=osmium.filter.TagFilter(('type','route'),('type','route_master'))
    for r in osmium.FileProcessor(fn,osmium.osm.RELATION).with_filter(fl):
        t=r.tags; ro=t.get('route') or t.get('route_master')
        if ro not in('bus','share_taxi','minibus','taxi','trolleybus','aerialway'): continue
        m=[(x.type,x.ref,x.role) for x in r.members]
        hit=sum(1 for x in m if x[0]=='w' and x[1] in ways)
        if hit or 'Ordu' in (t.get('name') or '')+(t.get('network') or '')+(t.get('operator') or ''):
            res.append(dict(id=r.id,tags={k:v for k,v in t},hit=hit,members=m))
    os.remove(fn); return res
if __name__=='__main__':
    t0=time.time()
    seg=pq.read_table('../data/segment.parquet',columns=['sources']).to_pylist()
    ways={int(x['record_id'][1:].split('@')[0]) for s in seg for x in (s['sources'] or []) if (x.get('record_id') or '').startswith('w')}
    ix=index(); head,rest=ix[0],ix[1:]
    N=8; k=len(rest)//N+1
    jobs=[(i,[head]+rest[i*k:(i+1)*k],ways) for i in range(N)]
    with mp.Pool(4) as p: out=[r for x in p.imap(work,jobs) for r in x]
    json.dump(out,open('../data/rel_ordu.json','w'),ensure_ascii=False)
    print(len(ix),'blobs',len(out),'hits',round(time.time()-t0,1),'s')
    for o in out: print(o['id'],o['hit'],len(o['members']),{k:v for k,v in o['tags'].items() if k in('type','route','ref','name','network','operator','from','to')})
