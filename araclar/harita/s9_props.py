# lambalar, agaclar, park etmis araclar, duraklar, trafik isiklari
from common import *
import collections,math,time,random
t0=time.time(); rng=np.random.default_rng(52); random.seed(52)
G=pickle.load(open(DD+'graph2.pkl','rb')); E=G['E']; NX=G['NX']; R=pickle.load(open(DD+'routes.pkl','rb')); B=pickle.load(open(DD+'build.pkl','rb'))
LS=np.array([shapely.LineString(e['p']) for e in E],dtype=object); ET=shapely.STRtree(LS)
BG=np.array([b['g'] for b in B],dtype=object); BT=shapely.STRtree(BG)
DR={'trunk','primary','secondary','tertiary','residential','living_street','unclassified','service','unknown'}
HWs=np.array([e['hw'] for e in E]); drv=np.array([e['cls'] in DR for e in E]); brg=np.array([e['bridge'] or e['tunnel'] for e in E])
def clear(P,rb,rr,skip=None,ped=False):
    """P Nx2: binaya rb, herhangi bir yol serit kenarina rr mesafe birak"""
    pts=shapely.points(P); ok=np.ones(len(P),bool)
    q=BT.query(pts,predicate='dwithin',distance=rb); ok[q[0]]=False
    q=ET.query(pts,predicate='dwithin',distance=14)
    d=shapely.distance(pts[q[0]],LS[q[1]]); m=(drv[q[1]]|ped)&(d<HWs[q[1]]+rr); ok[q[0][m]]=False
    return ok
def along(i,step,start,off):
    l=LS[i]; L=l.length; s=np.arange(start,L-start*0.6,step)
    if not len(s): return np.zeros((0,2)),np.zeros(0),s
    p=shapely.get_coordinates(shapely.line_interpolate_point(l,s)); q=shapely.get_coordinates(shapely.line_interpolate_point(l,np.minimum(s+1,L))); r=shapely.get_coordinates(shapely.line_interpolate_point(l,np.maximum(s-1,0)))
    d=q-r; d/=np.hypot(d[:,0],d[:,1])[:,None]+1e-9; n=np.column_stack([d[:,1],-d[:,0]])  # sag
    return p+n*np.asarray(off).reshape(-1,1),np.arctan2(d[:,1],d[:,0]),s
# ---- lambalar: x,y,aci(yola dogru),tip
lam=[]
for i,e in enumerate(E):
    c=e['cls']
    if not e['urb'] and c not in('trunk','primary'): continue
    if e['tunnel']: continue
    if c=='trunk' or c=='primary': st,tp,o=(32,0,e['hw']+0.9)
    elif c in('secondary','tertiary'): st,tp,o=(30,1,e['hw']+0.7)
    elif c in('residential','living_street','unclassified'): st,tp,o=(34,1,e['hw']+0.55)
    elif c=='pedestrian': st,tp,o=(20,2,max(1.6,e['hw']-0.5))
    elif c in('footway','cycleway') and LS[i].centroid.y>800 and abs(LS[i].centroid.x)<2800: st,tp,o=(24,2,e['hw']+0.7)
    else: continue
    if e['link']: st=36
    P,a,s=along(i,st,st*0.42,o)
    if not len(P): continue
    if tp==1 and not e['ow']:
        fl=(np.arange(len(P))+i)%2==0; Q,_,_=along(i,st,st*0.42,-o); P=np.where(fl[:,None],P,Q); a=np.where(fl,a,a+math.pi)
    for p,aa in zip(P,a): lam.append((p[0],p[1],aa+math.pi/2,tp,1 if e['bridge'] else 0,i))
P=np.array([l[:2] for l in lam]); ok=np.ones(len(P),bool); tp=np.array([l[3] for l in lam]); br=np.array([l[4] for l in lam])
g=clear(P,0.45,0.25); ok&=g|(br==1)
# birbirine cok yakin olanlari ele
T=shapely.STRtree(shapely.points(P)); q=T.query(shapely.points(P),predicate='dwithin',distance=13); 
for a,b in zip(*q):
    if a>b and ok[a] and ok[b]: ok[a if tp[a]>=tp[b] else b]=False
lam=[l for l,o in zip(lam,ok) if o]; print('lamba',len(lam),collections.Counter(l[3] for l in lam),round(time.time()-t0,1))
LP=shapely.STRtree(shapely.points([l[:2] for l in lam]))
# ---- duraklar
stops=[]; 
for k,r in R.items():
    for q,y in enumerate(r['ys']):
        D=np.r_[0,np.cumsum(np.hypot(*np.diff(y['P'],axis=0).T))]; el=np.r_[0,np.cumsum([LS[i].length for i,_ in y['e']])]
        for si,(nm,s) in enumerate(y['S']):
            s=min(max(s,2),D[-1]-2); p=np.array([np.interp(s,D,y['P'][:,0]),np.interp(s,D,y['P'][:,1])]); a=np.array([np.interp(s+2,D,y['P'][:,0])-np.interp(s-2,D,y['P'][:,0]),np.interp(s+2,D,y['P'][:,1])-np.interp(s-2,D,y['P'][:,1])]); a/=np.hypot(*a)+1e-9
            j=min(np.searchsorted(el,s,side='right')-1,len(y['e'])-1); ei=y['e'][j][0]
            hit=None
            for t in stops:
                if np.hypot(*(t['p']-p))<26 and t['d']@a>0.7: hit=t;break
            if hit is None:
                hit=dict(p=p,d=a,e=ei,name=nm.replace(' (son durak)','').replace(' (kalkış)',''),lines=set()); stops.append(hit)
            hit['lines'].add(k); y.setdefault('si',[]).append(next(i for i,t in enumerate(stops) if t is hit)); y.setdefault('ss',[]).append(float(s))
print('durak',len(stops))
for t in stops:
    n=np.array([t['d'][1],-t['d'][0]]); e=E[t['e']]; o=e['hw'] if e['ow'] else e['hw']
    if e['ow']:
        # serit ortasindan sag kenara
        pass
    t['b']=t['p']+n*(o+0.35)     # bordur noktasi
    room=clear(np.array([t['p']+n*(o+1.9)]),1.3,0.2)[0]; t['sh']=1 if room and e['cls'] in('trunk','primary','secondary','tertiary','residential') else 0
SP=shapely.points([t['b'] for t in stops]); ST=shapely.STRtree(SP); print('barinakli',sum(t['sh'] for t in stops))
# ---- trafik isiklari
inf=load('infrastructure'); sig=np.array([shapely.get_coordinates(r['g'])[0] for r in inf if r.get('class')=='traffic_signals'])
lab=-np.ones(len(sig),int); c=0
for i in range(len(sig)):
    if lab[i]>=0: continue
    st=[i]; lab[i]=c
    while st:
        k=st.pop()
        for j in np.where((np.hypot(*(sig-sig[k]).T)<42)&(lab<0))[0]: lab[j]=c; st.append(j)
    c+=1
NT=shapely.STRtree(shapely.points(NX)); SIG=[]
for k in range(c):
    pts=sig[lab==k]; hull=shapely.MultiPoint(pts).convex_hull.buffer(17); S=set(int(n) for n in NT.query(hull,predicate='contains'))
    inc=[]
    for i,e in enumerate(E):
        if e['cls'] not in DR or e['tunnel'] : continue
        for d,(a,b) in enumerate(((e['a'],e['b']),(e['b'],e['a']))):
            if d and e['ow']: continue
            if b in S and a not in S: 
                p=e['p'] if not d else e['p'][::-1]; v=p[-1]-shapely.get_coordinates(LS[i].interpolate(LS[i].length-12 if not d else 12))[0]; inc.append((i,d,math.atan2(v[1],v[0]),e['cls'],LS[i].length))
    if len(inc)<2: continue
    main=max(inc,key=lambda q:(['unknown','service','unclassified','living_street','residential','tertiary','secondary','primary','trunk'].index(q[3]),q[4]))[2]
    cen=pts.mean(0); ar=[]
    for i,d,a,cl,L in inc:
        da=abs((a-main+math.pi/2)%math.pi-math.pi/2); ph=0 if da<0.62 else 1
        # durus cizgisi: diger yollarin asfaltindan cikana kadar geri
        s=1.0; l=LS[i]; oth=[j for j in ET.query(l.buffer(1)) if j!=i and drv[j] and not brg[j]]
        while s<min(L*0.6,24):
            p=l.interpolate(L-s if not d else s); f=[j for j in oth if LS[j].distance(p)<HWs[j]+2.2 and not(E[j]['a'] in S and E[j]['b'] in S and False) and abs(math.sin(a-math.atan2(*(E[j]['p'][-1]-E[j]['p'][0])[::-1])))>0.45]
            if not f: break
            s+=1.0
        ar.append((i,d,round(s,1),ph))
    SIG.append(dict(c=cen,arms=ar))
print('isikli kavsak',len(SIG),[len(s['arms']) for s in SIG],[len(set(a[3] for a in s['arms'])) for s in SIG],round(time.time()-t0,1))
# ---- park etmis araclar
redge=collections.Counter()
for r in R.values():
    for y in r['ys']:
        for i,_ in y['e']: redge[i]+=1
sigE={a[0] for s in SIG for a in s['arms']}
deg=collections.Counter(); 
for i,e in enumerate(E):
    if e['cls'] in DR: deg[e['a']]+=1; deg[e['b']]+=1
cars=[]
for i,e in enumerate(E):
    if not e['urb'] or e['bridge'] or e['tunnel'] or e['link'] or e['cls'] not in('residential','tertiary','living_street','secondary','unclassified'): continue
    W=2*e['hw']; need=6.7 if (redge[i] or e['cls'] in('secondary','tertiary')) else 5.0; 
    sides=[1]
    if W-2.0<need: 
        if redge[i]: continue
        if W<4.6: continue
        o=e['hw']-0.35         # yari kaldirimda
        if rng.random()<0.45: continue
    else: o=e['hw']-1.05
    if W-4.1>=need and rng.random()<0.7: sides=[1,-1]
    for sd in sides:
        if e['ow'] and sd==-1 and W<9: continue
        P,a,s=along(i,6.1,9 if deg[e['a']]>2 else 5,o*sd)
        if len(P)<1: continue
        keep=rng.random(len(P))<(0.62 if e['cls']!='secondary' else 0.35); keep&=(LS[i].length-s)>9
        if i in sigE: keep&=(LS[i].length-s)>30
        P,a=P[keep],a[keep]
        if not len(P): continue
        n=rng.normal(0,0.35,(len(P),2)); 
        for p,aa in zip(P,a): cars.append((p[0],p[1],aa+(0 if sd==1 else math.pi)+rng.normal(0,0.015),i))
P=np.array([c[:2] for c in cars]); pts=shapely.points(P); ok=np.ones(len(P),bool)
ok[BT.query(pts,predicate='dwithin',distance=1.15)[0]]=False; ok[ST.query(pts,predicate='dwithin',distance=17)[0]]=False; ok[LP.query(pts,predicate='dwithin',distance=1.0)[0]]=False
q=ET.query(pts,predicate='dwithin',distance=12); d=shapely.distance(pts[q[0]],LS[q[1]]); ci=np.array([c[3] for c in cars]); m=(q[1]!=ci[q[0]])&drv[q[1]]&(d<HWs[q[1]]+1.6)
# ayni yolun devami olan kenar haric
same=np.array([ (E[a]['a'] in(E[b]['a'],E[b]['b'])) or (E[a]['b'] in(E[b]['a'],E[b]['b'])) for a,b in zip(ci[q[0]],q[1])]); m&=~(same&(d>0.5)&(d>HWs[ci[q[0]]]-1.3)&(np.array([deg[E[a]['a']]<=2 or deg[E[a]['b']]<=2 for a in ci[q[0]]])))
ok[q[0][m]]=False
cars=[c for c,o in zip(cars,ok) if o]; print('park etmis arac',len(cars),round(time.time()-t0,1))
CT=shapely.STRtree(shapely.points([c[:2] for c in cars]))
# ---- agaclar: x,y,tip(0 genis yaprak,1 palmiye,2 ladin/selvi,3 cinar buyuk, 4 cali)
tr_=[]
land=load('land'); lu=load('land_use')
for r in land:
    if r.get('class')=='tree': p=shapely.get_coordinates(r['g'])[0]; tr_.append((p[0],p[1],0,1))
    if r.get('class')=='tree_row':
        for s in np.arange(2,r['g'].length,8): p=shapely.get_coordinates(r['g'].interpolate(s))[0]; tr_.append((p[0],p[1],3,1))
A_,RG=region()
for i,e in enumerate(E):
    if not e['urb'] or e['bridge'] or e['tunnel']: continue
    c=e['cls']; mid=LS[i].centroid
    if c in('trunk','primary') and e['ow'] and not e['link']:
        coast=(mid.y>300 and c=='trunk')
        P,a,s=along(i,17,8,-(e['hw']+0.9)); tr_+= [(p[0],p[1],1 if coast else 4 if k%2 else 2,0) for k,p in enumerate(P)]        # refuj
        P,a,s=along(i,14,11,e['hw']+1.6); tr_+= [(p[0],p[1],1 if coast and k%3==0 else 0,0) for k,p in enumerate(P)]
    elif c in('secondary','tertiary') and rng.random()<0.75:
        for sd in(1,-1): P,a,s=along(i,15,9,sd*(e['hw']+1.15)); tr_+= [(p[0],p[1],3 if c=='secondary' else 0,0) for p in P]
    elif c=='residential' and rng.random()<0.3: P,a,s=along(i,18,9,e['hw']+1.0); tr_+=[(p[0],p[1],0,0) for p in P]
    elif c=='pedestrian' and rng.random()<0.7: P,a,s=along(i,14,6,max(1.2,e['hw']-1.0)); tr_+=[(p[0],p[1],0,0) for p in P]
    elif c in('footway','cycleway') and mid.y>600: P,a,s=along(i,11,5,e['hw']+1.8); tr_+=[(p[0],p[1],int(rng.choice([0,1,2,3],p=[.4,.3,.15,.15])),0) for p in P]
def scatter(g,dn,types,p=None):
    n=int(g.area*dn); 
    if n<1: return
    x0,y0,x1,y1=g.bounds; k=int(n*(x1-x0)*(y1-y0)/max(g.area,1)*1.0)+1; k=min(k,6000); Q=np.column_stack([rng.uniform(x0,x1,k),rng.uniform(y0,y1,k)]); shapely.prepare(g); m=shapely.contains_xy(g,Q[:,0],Q[:,1])
    for q in Q[m]: tr_.append((q[0],q[1],int(rng.choice(types,p=p)),0))
for r in lu:
    if r['g'].geom_type not in('Polygon','MultiPolygon') or not r['g'].intersects(RG): continue
    c=r.get('class'); g=r['g']
    if g.area>4e5: continue
    if c=='park': scatter(g,1/210,[0,1,2,3,4],[.4,.15,.15,.2,.1])
    elif c in('grass','garden'): scatter(g,1/420,[0,2,4,1],[.4,.15,.3,.15])
    elif c in('cemetery','grave_yard'): scatter(g,1/120,[2,0,4],[.6,.25,.15])
    elif c in('school','hospital','university','kindergarten'): scatter(g,1/650,[0,2,3],[.45,.3,.25])
P=np.array([t[:2] for t in tr_]); tt=np.array([t[2] for t in tr_]); src=np.array([t[3] for t in tr_])
ok=clear(P,1.7,0.55); pts=shapely.points(P)
ok[LP.query(pts,predicate='dwithin',distance=2.4)[0]]=False; ok[ST.query(pts,predicate='dwithin',distance=6)[0]]=False; ok[CT.query(pts,predicate='dwithin',distance=2.0)[0]]=False
q=ET.query(pts,predicate='dwithin',distance=6); d=shapely.distance(pts[q[0]],LS[q[1]]); ok[q[0][(~drv[q[1]])&(d<np.minimum(HWs[q[1]],1.6)*0.9+0.2)]]=False
idx=np.where(ok)[0]; T=shapely.STRtree(pts[idx]); q=T.query(pts[idx],predicate='dwithin',distance=4.2); kill=set()
for a,b in zip(*q):
    if a<b and a not in kill and b not in kill: kill.add(b)
tr_=[tr_[i] for j,i in enumerate(idx) if j not in kill]; print('agac',len(tr_),collections.Counter(t[2] for t in tr_),round(time.time()-t0,1))
pickle.dump(dict(lam=lam,stops=stops,sig=SIG,cars=cars,trees=tr_),open(DD+'props.pkl','wb')); pickle.dump(R,open(DD+'routes2.pkl','wb')); print(round(time.time()-t0,1),'s')
