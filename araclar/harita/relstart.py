# planet pbf icinde iliski (relation) bolumunun basini ikili arama ile bul
import requests, struct, zlib, os, re
U='https://osm-pds.s3.amazonaws.com/planet-latest.osm.pbf'
S=requests.Session()
def rng(a,b):
    for i in range(4):
        r=S.get(U,headers={'Range':f'bytes={a}-{b}'},timeout=60)
        if r.status_code in(200,206): return r.content
    raise SystemExit(r.status_code)
size=int(S.head(U,timeout=30).headers['Content-Length'])
def varint(b,p):
    r=s=0
    while True:
        c=b[p]; p+=1; r|=(c&127)<<s; s+=7
        if c<128: return r,p
def fields(b):
    p=0
    while p<len(b):
        k,p=varint(b,p); t=k&7; f=k>>3
        if t==0: v,p=varint(b,p)
        elif t==2:
            n,p=varint(b,p); v=b[p:p+n]; p+=n
        elif t==5: v=b[p:p+4]; p+=4
        elif t==1: v=b[p:p+8]; p+=8
        yield f,v
def block_at(off):
    n=1<<20
    while True:
        b=rng(off,min(size-1,off+n))
        i=b.find(b'\x0a\x07OSMData')
        if i>=4: break
        n*=2
        if n>1<<27: return None
    hl=struct.unpack('>I',b[i-4:i])[0]
    hd=dict(fields(b[i:i+hl])); ds=hd[3]
    st=off+i+hl
    d=b[i+hl:i+hl+ds]
    if len(d)<ds: d=rng(st,st+ds-1)
    bl=dict(fields(d)); raw=zlib.decompress(bl[3]) if 3 in bl else bl.get(1)
    for f,v in fields(raw):
        if f==2:
            for g,_ in fields(v): return off+i-4,{1:'n',2:'n',3:'w',4:'r'}.get(g,'?')
lo,hi=0,size
while hi-lo>4<<20:
    m=(lo+hi)//2; r=block_at(m)
    if r is None: hi=m; continue
    if r[1]=='r': hi=m
    else: lo=r[0]
r=block_at(lo)
print('size',size,'relations from',hi,'len GB',(size-hi)/1e9, 'lo',r)
open('../data/relstart.txt','w').write(f'{lo} {size}')
