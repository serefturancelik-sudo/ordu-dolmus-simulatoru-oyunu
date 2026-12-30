# gercek isletme/kurum tabelalarini en yakin bina cephesine yerlestir
from common import *
import collections, math, re, time
t0=time.time()
B=pickle.load(open(DD+'build.pkl','rb')); P=load('place',['names','confidence','geometry'])
g=np.array([b['g'] for b in B],dtype=object); t=shapely.STRtree(g)
G=pickle.load(open(DD+'graph2.pkl','rb')); E=G['E']; rl=np.array([shapely.LineString(e['p']) for e in E if not e['tunnel'] and e['cls'] not in('path','steps')],dtype=object); rt=shapely.STRtree(rl)
P=[p for p in P if p['name'] and p['confidence']>0.45 and 3<=len(p['name'])<=44]; P.sort(key=lambda p:-p['confidence'])
bad=re.compile(r'masaj|escort|gece kul|bahis|casino|iddaa|tekel|avukat|hukuk|\bdr\b|\bdt\b|doç|prof\b|uzm|dyt|psk|psikolog|diyetisyen|fizyoterapist|muayenehane|ATM|http|www|\.com|sokak$|caddesi$|mahallesi$|köyü$',re.I)
use=collections.defaultdict(list); out=[]; seen=set()
for p in P:
    n=re.sub(r'\s+',' ',p['name']).strip()
    if bad.search(n): continue
    if (n.lower(),int(p['g'].x//60),int(p['g'].y//60)) in seen: continue
    i=t.query_nearest(p['g'],max_distance=28)
    if not len(i): continue
    i=int(i[0]); b=B[i]
    if b['t'] in(5,8,10): continue
    c=np.array(b['g'].exterior.coords); best=None
    for k in range(len(c)-1):
        a,z=c[k],c[k+1]; L=math.hypot(*(z-a))
        if L<2.6: continue
        u=(z-a)/L; nx,ny=u[1],-u[0]; m=(a+z)/2; s=min(max((np.array([p['g'].x,p['g'].y])-a)@u,1.3),L-1.3)
        q=a+u*s; o=shapely.Point(q[0]+nx*4,q[1]+ny*4)
        j=rt.query_nearest(o,max_distance=30,return_distance=True)
        dr=j[1][0] if len(j[0]) else 30
        sc=math.hypot(q[0]-p['g'].x,q[1]-p['g'].y)*0.8+dr*1.3
        if best is None or sc<best[0]: best=(sc,k,s,L,u,(nx,ny),q)
    if not best: continue
    _,k,s,L,u,nn,q=best; w=min(max(2.4,0.26*len(n)+0.9),7.5,L-0.2)
    lv=0; ok=False
    for lv in range(0,min(3,max(1,b['f']))):
        for ds in(0,1.5,-1.5,3,-3,5,-5,8,-8):
            s2=s+ds
            if s2-w/2<0.05 or s2+w/2>L-0.05: continue
            if all(abs(s2-x)>(w+y)/2+0.15 or l!=lv for x,y,l in use[(i,k)]): ok=True; break
        if ok: break
    if not ok: continue
    use[(i,k)].append((s2,w,lv)); q=c[k]+u*s2; seen.add((n.lower(),int(p['g'].x//60),int(p['g'].y//60)))
    out.append((q[0],q[1],math.atan2(u[1],u[0]),w,lv,n,i)); b['shop']=max(b['shop'],1 if b['t'] in(0,2,9) else 0)
print('tabela',len(out),collections.Counter(o[4] for o in out),round(time.time()-t0,1))
pickle.dump(out,open(DD+'signs.pkl','wb')); pickle.dump(B,open(DD+'build.pkl','wb'))
import random; print([o[5] for o in random.sample(out,40)])
