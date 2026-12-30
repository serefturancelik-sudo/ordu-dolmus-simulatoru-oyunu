# genislik, puruzsuz egri, yol kotlari
from common import *
import scipy.sparse as sp, scipy.sparse.linalg as sl, scipy.ndimage as nd, collections, time
t0=time.time()
NX,E=pickle.load(open(DD+'graph1.pkl','rb')); Z=np.load(DD+'dem16.npz'); RES=16
gr=Z['ground'].copy(); sea=Z['sea']; dens=Z['dens']
gr=np.where(sea>0,np.minimum(gr,0.3),gr); 
def samp(A,x,y,order=1): return nd.map_coordinates(A,[(WY1-np.asarray(y))/RES,(np.asarray(x)-WX0)/RES],order=order,mode='nearest')
HW={'trunk':5.0,'primary':4.6,'secondary':4.3,'tertiary':3.7,'residential':3.0,'living_street':2.7,'unclassified':2.6,'unknown':2.3,'service':2.2,'track':1.7,'pedestrian':3.0,'footway':1.2,'cycleway':1.3,'steps':1.3,'path':0.9}
HWO={'trunk':4.9,'primary':4.2,'secondary':3.9,'tertiary':3.5,'residential':2.8}
lines=np.array([shapely.LineString(e['pts']) for e in E],dtype=object); tree=shapely.STRtree(lines)
bl=load('building',['geometry']); BG=np.array([b['g'] for b in bl],dtype=object); btree=shapely.STRtree(BG)
def spline(P):
    n=len(P)
    if n<3: return P
    d=np.diff(P,axis=0); L=np.hypot(d[:,0],d[:,1]); d=d/np.maximum(L,1e-6)[:,None]
    turn=np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1)))
    out=[P[0]]
    for i in range(n-1):
        p1,p2=P[i],P[i+1]; l=L[i]
        s1=i==0 or turn[i-1]>55; s2=i==n-2 or turn[i]>55
        k=int(np.ceil(l/9)) if l>10 else 1
        if (s1 and s2) or l<3 or k==1: out.append(p2); continue
        t1=np.zeros(2) if s1 else (P[i+1]-P[i-1])/(L[i]+L[i-1])
        t2=np.zeros(2) if s2 else (P[i+2]-P[i])/(L[i+1]+L[i])
        if s1: t1=d[i]
        if s2: t2=d[i]
        t=np.linspace(0,1,k+1)[1:,None]; h=l*0.95
        q=(2*t**3-3*t**2+1)*p1+(t**3-2*t**2+t)*h*t1+(-2*t**3+3*t**2)*p2+(t**3-t**2)*h*t2
        out.extend(q)
    return np.array(out)
def thin(P,tol=0.07,mx=16.0):
    ls=shapely.simplify(shapely.LineString(P),tol); ls=shapely.segmentize(ls,mx); return np.array(ls.coords)
trunk=[i for i,e in enumerate(E) if e['ow'] and not e['link'] and e['cls'] in('trunk','primary','secondary','tertiary')]
tl=lines[trunk]; tt=shapely.STRtree(tl)
for i,e in enumerate(E):
    c=e['cls']; hw=(HWO if e['ow'] else HW).get(c,HW[c]); mx=samp(dens,*lines[i].interpolate(.5,normalized=True).coords[0]).item() if False else float(samp(dens,[lines[i].interpolate(.5,normalized=True).x],[lines[i].interpolate(.5,normalized=True).y])[0])
    e['urb']=mx>0.06
    if e['link']: hw=min(hw,3.1)
    if not e['urb']: hw={'tertiary':2.9,'residential':2.1,'unclassified':2.2,'secondary':3.7,'living_street':2.2}.get(c,hw) if not e['ow'] else hw
    e['hw0']=hw
    if i in set() : pass
ts=set(trunk)
for k,i in enumerate(trunk):
    e=E[i]; m=lines[i].interpolate(.5,normalized=True); v=e['pts'][-1]-e['pts'][0]; v=v/(np.hypot(*v)+1e-9)
    for j in tt.query(m.buffer(26)):
        f=E[trunk[j]]
        if trunk[j]==i: continue
        u=f['pts'][-1]-f['pts'][0]; u=u/(np.hypot(*u)+1e-9)
        if u@v<-0.75:
            s=tl[j].distance(m)
            if s>5: e['hw0']=min(e['hw0'],max(3.3,(s-2.2)/2)); e['dual']=True
# binaya gore daralt
q=btree.query(lines,predicate='dwithin',distance=5.2)
mind=np.full(len(E),99.0)
for li,bi in zip(*q):
    d=shapely.distance(lines[li],BG[bi]); mind[li]=min(mind[li],d)
nar=0
for i,e in enumerate(E):
    hw=e['hw0']
    if e['cls'] in('trunk','primary') : e['hw']=hw; continue
    lim=max({'secondary':3.4,'tertiary':3.0,'residential':2.35}.get(e['cls'],1.6 if e['cls'] not in('footway','path','cycleway','steps') else 0.8),mind[i]-0.7)
    if lim<hw: nar+=1; hw=lim
    e['hw']=round(float(hw),2)
print('daraltilan',nar,round(time.time()-t0,1))
for e in E: e['p']=thin(spline(e['pts']))
print('nokta',sum(len(e['p']) for e in E),round(time.time()-t0,1))
# --- kot cozumu
nn=len(NX); off=[]; k=nn
for e in E: off.append(k); k+=len(e['p'])-2
N=k
X=np.zeros(N); Y=np.zeros(N); X[:nn],Y[:nn]=NX[:,0],NX[:,1]; W=np.full(N,1.0)
idx=[]
for e,o in zip(E,off):
    m=len(e['p'])-2; ii=np.r_[e['a'],np.arange(o,o+m),e['b']]; idx.append(ii); X[ii[1:-1]],Y[ii[1:-1]]=e['p'][1:-1,0],e['p'][1:-1,1]
    if e['bridge'] or e['tunnel']: W[ii[1:-1]]=1e-6
nb=np.zeros(nn,int); br_node=np.zeros(nn,bool)
for e in E:
    if e['bridge'] or e['tunnel']: 
        for n in(e['a'],e['b']): br_node[n]=True
g=samp(gr,X,Y); W[:nn][br_node]=0.35
SM={'trunk':60000,'primary':22000,'secondary':9000,'tertiary':4500,'residential':1300,'living_street':900,'unclassified':1500}
def solve(extra=None):
    rows=[];cols=[];vals=[];r=0
    # ikinci turev
    adj=collections.defaultdict(list)
    for e,ii in zip(E,idx):
        s=SM.get(e['cls'],700)**0.5; P=np.column_stack([X[ii],Y[ii]]); d=np.maximum(np.hypot(*np.diff(P,axis=0).T),0.8)
        if len(ii)>2:
            m=len(ii)-2; a,b=d[:-1],d[1:]; q=s/np.sqrt((a+b)/2)
            rr=np.arange(r,r+m); rows+= [rr,rr,rr]; cols+=[ii[:-2],ii[1:-1],ii[2:]]; vals+=[q/a,-q/a-q/b,q/b]; r+=m
        adj[e['a']].append((ii[1],d[0],P[1]-P[0],s)); adj[e['b']].append((ii[-2],d[-1],P[-2]-P[-1],s))
    R2=[];C2=[];V2=[]
    for n,l in adj.items():
        for i in range(len(l)):
            for j in range(i+1,len(l)):
                u,v=l[i][2],l[j][2]; c=(u@v)/(np.hypot(*u)*np.hypot(*v)+1e-9)
                if c<-0.80:
                    a,b=l[i][1],l[j][1]; q=min(l[i][3],l[j][3])/np.sqrt((a+b)/2)
                    R2+=[r]*3; C2+=[l[i][0],n,l[j][0]]; V2+=[q/a,-q/a-q/b,q/b]; r+=1
    A=sp.csr_matrix((np.concatenate(vals+[np.array(V2)]),(np.concatenate(rows+[np.array(R2)]),np.concatenate(cols+[np.array(C2)]))),(r,N))
    w=W.copy(); b=g.copy()
    if extra:
        for n,h,ww in extra: w[n]=ww; b[n]=h
    M=A.T@A+sp.diags(w); return sl.spsolve(M.tocsc(),w*b)
h=solve(); print('kot1',round(time.time()-t0,1))
# koprulerin altindan gecen yollar
pl=np.array([shapely.LineString(e['p']) for e in E],dtype=object); pt=shapely.STRtree(pl)
def hat(i,p,h):
    d=pl[i].project(p); P=E[i]['p']; L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; return float(np.interp(d,L,h[idx[i]])),int(np.argmin(abs(L-d)))
def crossings():
    out=[]
    for i,e in enumerate(E):
        if not e['bridge']: continue
        for j in pt.query(pl[i],predicate='crosses'):
            f=E[j]
            if f['tunnel'] or {e['a'],e['b']}&{f['a'],f['b']} or (f['bridge'] and f['lv']>=e['lv']): continue
            if f['cls'] in('footway','path','steps','cycleway','pedestrian'): need=3.2
            else: need=5.6
            for p in shapely.get_parts(pl[i].intersection(pl[j])):
                if p.geom_type=='Point': out.append((i,j,p,need))
    return out
cr=crossings(); print('kesisme',len(cr))
for it in range(3):
    ex={}
    for i,j,p,need in cr:
        hu,k=hat(i,p,h); hl,_=hat(j,p,h)
        if hu-hl<need-0.1:
            n=idx[i][k]; ex[n]=max(ex.get(n,-1e9),hl+need+0.3)
            for kk in(k-1,k+1):
                if 0<=kk<len(idx[i]): n=idx[i][kk]; ex[n]=max(ex.get(n,-1e9),hl+need)
    print(' ek kisit',len(ex))
    if not ex: break
    h=solve([(n,v,60.0) for n,v in ex.items()])
for i,j,p,need in cr[:60]: print(E[i]['name'],'/',E[j]['name'],E[j]['cls'],round(p.x),round(p.y),'fark',round(hat(i,p,h)[0]-hat(j,p,h)[0],1))
for e,ii in zip(E,idx): e['h']=h[ii]; del e['pts']
sl_=collections.defaultdict(list)
for e in E:
    d=np.maximum(np.hypot(*np.diff(e['p'],axis=0).T),1); s=np.abs(np.diff(e['h']))/d; sl_[e['cls']].append((s*d).sum()/d.sum()); sl_['mx_'+e['cls']].append(s.max())
print({k:(round(np.mean(v),3),round(np.percentile(v,95),3),round(np.max(v),2)) for k,v in sl_.items()})
print('sapma',np.percentile(np.abs(h-g)[W>0.5],[50,90,99,100]).round(2))
pickle.dump(dict(NX=NX,NH=h[:nn],E=E),open(DD+'graph2.pkl','wb')); print(round(time.time()-t0,1),'s')
