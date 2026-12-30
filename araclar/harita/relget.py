import requests, struct, concurrent.futures as cf, time, os
U='https://osm-pds.s3.amazonaws.com/planet-latest.osm.pbf'
lo,size=map(int,open('../data/relstart.txt').read().split())
t0=time.time()
def rng(a,b):
    for i in range(6):
        try:
            r=requests.get(U,headers={'Range':f'bytes={a}-{b}'},timeout=90)
            if r.status_code==206 and len(r.content)==b-a+1: return r.content
        except Exception as e: err=e
        time.sleep(1+i)
    raise SystemExit('fail')
h=rng(0,200000)
hl=struct.unpack('>I',h[:4])[0]
# header blob boyu
def varint(b,p):
    r=s=0
    while True:
        c=b[p]; p+=1; r|=(c&127)<<s; s+=7
        if c<128: return r,p
p=4; end=4+hl; ds=0
while p<end:
    k,p=varint(h,p)
    if k&7==2: n,p=varint(h,p); p+=n
    else:
        v,p=varint(h,p)
        if k>>3==3: ds=v
head=h[:4+hl+ds]
fn='../data/relations.osm.pbf'
f=open(fn,'wb'); f.write(head); f.truncate(len(head)+size-lo); f.close()
step=16<<20
fd=os.open(fn,os.O_WRONLY)
def job(a):
    b=min(size-1,a+step-1); os.pwrite(fd,rng(a,b),len(head)+a-lo)
with cf.ThreadPoolExecutor(16) as ex: list(ex.map(job,range(lo,size,step)))
print('done',round(time.time()-t0,1),'s',os.path.getsize(fn)/1e9)
