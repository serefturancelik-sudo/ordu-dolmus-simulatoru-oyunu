# yonlu kenar grafinda durak dizisinden guzergah (katmanli Dijkstra)
from common import *
import re,collections
import scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
G=pickle.load(open(DD+'graph2.pkl','rb')); E=G['E']; NX=G['NX']
def norm(s):
    s=(s or '').replace('İ','i').replace('I','ı').lower()
    for a,b in zip('ıçğöşü','icgosu'): s=s.replace(a,b)
    return re.sub(r'\s+',' ',re.sub(r'[^a-z0-9 ]',' ',s)).strip()
LS=np.array([shapely.LineString(e['p']) for e in E],dtype=object); TR=shapely.STRtree(LS)
LEN=np.array([l.length for l in LS])
W={'trunk':1.0,'primary':1.0,'secondary':1.02,'tertiary':1.08,'residential':1.3,'living_street':1.6,'unclassified':1.35,'unknown':2.6,'service':3.0,'track':6}
names=collections.defaultdict(list)
for i,e in enumerate(E): names[norm(e['name'])].append(i)
# yonlu kenarlar
DE=[]; 
for i,e in enumerate(E):
    w=W.get(e['cls'],14 if e['cls']=='pedestrian' else None)
    if w is None: continue
    DE.append((i,0,LEN[i]*w))
    if not e['ow']: DE.append((i,1,LEN[i]*w))
    elif e['cls'] not in('trunk','primary'): DE.append((i,1,LEN[i]*w*9+60))   # ters yon: ancak zorunluysa
ND=len(DE); byedge=collections.defaultdict(list); out=collections.defaultdict(list)
for k,(i,d,c) in enumerate(DE):
    byedge[i].append(k); out[E[i]['b'] if d else E[i]['a']].append(k)
def heads(i,d):
    p=E[i]['p'] if not d else E[i]['p'][::-1]
    a=p[1]-p[0]; q=p[max(0,len(p)-2)]; b=p[-1]-q; return a/(np.hypot(*a)+1e-9),b/(np.hypot(*b)+1e-9)
H=[heads(i,d) for i,d,c in DE]
r=[];c=[];v=[]
for k,(i,d,w) in enumerate(DE):
    n=E[i]['a'] if d else E[i]['b']
    for m in out[n]:
        j=DE[m][0]
        if j==i and len(out[n])>1: continue
        cs=H[k][1]@H[m][0]; t=0 if cs>0.7 else 8 if cs>-0.3 else 25 if cs>-0.85 else 160
        if j==i: t=300
        r.append(k);c.append(m);v.append(DE[m][2]+t)
def near(xy,tol,cls=None):
    p=shapely.Point(xy); o=[]
    for i in TR.query(p,predicate='dwithin',distance=tol):
        for k in byedge.get(i,[]): o.append((k,LS[i].project(p),LS[i].distance(p)))
    return o
def cand(spec):
    tol=30
    if isinstance(spec[0],(int,float)):
        if len(spec)>2: tol=spec[2]
        return near(spec[:2],tol)
    A=[i for n in names for i in names[n] if re.search(spec[0],n)] 
    if len(spec)==1:
        o=[]
        for i in A:
            for k in byedge.get(i,[]): o.append((k,LEN[i]/2,0))
        return o
    if isinstance(spec[1],str): t=shapely.union_all([LS[i] for n in names for i in names[n] if re.search(spec[1],n)])
    else: t=shapely.Point(spec[1])
    if len(spec)>2: # ayni adli uzak sokaklari ele
        q=shapely.Point(spec[2]); A=[i for i in A if LS[i].distance(q)<900]
    if not A: raise Exception('sokak yok '+str(spec))
    D=np.array([LS[i].distance(t) for i in A]); m=D.min(); o=[]
    for i,dd in zip(A,D):
        if dd<=m+25:
            pt=shapely.shortest_line(LS[i],t).coords[0]
            for k in byedge.get(i,[]): o.append((k,LS[i].project(shapely.Point(pt)),dd-m))
    return o
def route(stops):
    big=sp.csr_matrix((v,(r,c)),shape=(ND,ND)).tocoo()
    R0,C0,V0=big.row,big.col,np.maximum(big.data,1e-3)
    cur=None; back=[]
    for si,(nm,spec) in enumerate(stops):
        cs=cand(spec)
        if not cs: raise Exception('aday yok: '+nm)
        P={}
        for k,off,dist in cs:
            i,d,_=DE[k]; pos=LEN[i]-off if d else off
            P[k]=(pos,dist*3)
        if cur is None: cur={k:(P[k][1]-P[k][0]*1.0,P[k][0]) for k in P}; back.append((None,None,{k:None for k in P})); continue
        ks=np.array(list(cur)); base=np.array([cur[k][0] for k in ks]); mn=base.min()
        R=np.r_[R0,np.full(len(ks),ND)]; C=np.r_[C0,ks]; V=np.r_[V0,base-mn+1.0]
        M=sp.csr_matrix((V,(R,C)),shape=(ND+1,ND+1))
        dist,pred=dijkstra(M,directed=True,indices=ND,return_predecessors=True)
        new={};bk={}
        for k,(pos,pen) in P.items():
            best=None
            # ayni kenarda ileri
            if k in cur and pos>=cur[k][1]-3: best=(cur[k][0]+pen,('ayni',k))
            # kenara disaridan giris
            col=dist[k]; pk=pred[k]
            if np.isfinite(col) and pk!=ND and pk>=0:
                cst=col+mn-1.0+pen
                if best is None or cst<best[0]: best=(cst,('yol',k))
            elif pk==ND:
                # k kendisi kaynak: baska kenardan donen yolu ara
                best2=None
                inc=np.where(C0==k)[0]
                for q in inc:
                    a=R0[q]
                    if np.isfinite(dist[a]):
                        cst=dist[a]+V0[q]+mn-1.0+pen
                        if best2 is None or cst<best2[0]: best2=(cst,('dolan',a,k))
                if best2 and (best is None or best2[0]<best[0]): best=best2
            if best: new[k]=(best[0],pos); bk[k]=best[1]
        if not new: raise Exception('ulasilamadi: '+nm)
        cur=new; back.append((dist,pred,bk))
    k=min(cur,key=lambda k:cur[k][0]+0.0); ends=[k]; path=[]; seq=[]
    # geri izleme
    chain=[]
    for si in range(len(stops)-1,0,-1):
        dist,pred,bk=back[si]; b=bk[k]
        if b[0]=='ayni': chain.append([k]); continue
        if b[0]=='yol': seg=[k]; q=pred[k]
        else: seg=[k,b[1]]; q=pred[b[1]]
        while q!=ND: seg.append(q); q=pred[q]
        chain.append(seg[::-1]); k=seg[-1]
    chain=chain[::-1]
    full=[chain[0][0]] if chain else [k]; idx=[0]
    for seg in chain:
        full+=[int(x) for x in seg[1:]] if len(seg)>1 else []
        idx.append(len(full)-1)
    return full,idx
def geom(full):
    pts=[];hs=[]
    for k in full:
        i,d,_=DE[k]; p=E[i]['p'];h=E[i]['h']
        if d: p=p[::-1];h=h[::-1]
        pts.append(p if not len(pts) else p[1:]); hs.append(h if not len(hs) else h[1:])
    return np.vstack(pts),np.concatenate(hs)
def build(stops):
    full,idx=route(stops); P,h=geom(full); 
    L=np.r_[0,np.cumsum(LEN[[DE[k][0] for k in full]])]
    S=[]
    for (nm,spec),j in zip(stops,idx):
        i,d,_=DE[full[j]]; cs=[(o,dd) for k,o,dd in cand(spec) if DE[k][0]==i]; off=min(cs,key=lambda q:q[1])[0]
        S.append((nm,L[j]+(LEN[i]-off if d else off)))
    return full,P,h,S
