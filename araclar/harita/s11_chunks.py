# bolge dosyalari (4096 m) : cadde agi cokgenleri, binalar, tabelalar, lambalar, agaclar, park etmis araclar, zemin sinifi
from common import *
from pack import write
import mapbox_earcut as ec, collections, math, time, multiprocessing as mp, rasterio.features as rf, rasterio.transform as rt, os, sys
OUT=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../data/'); CH=256; RG=4096; t0=time.time()
M=pickle.load(open(DD+'mesh.pkl','rb')); B=pickle.load(open(DD+'build.pkl','rb')); SI=pickle.load(open(DD+'signs.pkl','rb')); PR=pickle.load(open(DD+'props.pkl','rb')); Z=np.load(DD+'dem16.npz')
gr,dens=Z['ground'],Z['dens']
LMK={36686:1,36687:2,36688:3,36843:4,36773:5,36769:6,36833:7,36775:8,36768:9,35371:10,35349:11,35264:12,32715:13,25641:14,37652:15,37687:16,26275:17,26434:18,23335:19,26379:20,35006:21,35656:22,35305:23,37752:24,36930:25,29042:26}
def ck(x,y): return int((x-WX0)//CH),int((y-WY0)//CH)
C=collections.defaultdict(lambda: dict(s=[],b=[],l=[],c=[],t=[],g=[],gc=None))
for k,l in M.items(): C[k]['s']=[(t,[int(v) for v in rl],np.asarray(V),np.asarray(T)) for t,rl,V,T in l]
def tri(p):
    p=shapely.geometry.polygon.orient(p); rs=[np.array(p.exterior.coords)[:-1]]+[np.array(r.coords)[:-1] for r in p.interiors]; V=np.vstack(rs); e=np.cumsum([len(r) for r in rs]).astype(np.uint32); T=ec.triangulate_float64(V,e).reshape(-1,3); return [len(r) for r in rs],V,T
# ek cokgenler
LU=load('land_use',['geometry','class','surface']); W=load('water',['geometry','class']); INF=load('infrastructure',['geometry','class']); LD=load('land',['geometry','class'])
X=[]
def addp(g,t):
    for p in shapely.get_parts(shapely.make_valid(g)):
        if p.geom_type=='Polygon' and p.area>12: X.append((p,t))
for l in LU:
    c=l['class']; s=str(l.get('surface') or '')
    if l['g'].geom_type not in('Polygon','MultiPolygon'): continue
    if c=='pitch': addp(l['g'],6 if l['g'].area>1500 or 'grass' in s else 7)
    elif c=='playground': addp(l['g'],7)
    elif c=='school' and l['g'].area<60000: addp(l['g'],14)
for w in W:
    if w['g'].geom_type not in('Polygon','MultiPolygon'): continue
    if w['class'] in('river','stream'): addp(w['g'],10)
    elif w['class'] in('pond','water','basin','reservoir','swimming_pool'): addp(w['g'],8)
for i in INF:
    if i['class']=='parking' and i['g'].geom_type in('Polygon','MultiPolygon'): addp(i['g'],9)
    if i['class']=='breakwater': addp(i['g'] if i['g'].geom_type!='LineString' else i['g'].buffer(4,cap_style='flat'),12)
    if i['class']=='pier': addp(i['g'] if i['g'].geom_type!='LineString' else i['g'].buffer(1.6,cap_style='flat'),13)
for l in LD:
    if l['class']=='beach': addp(l['g'],11)
BG=np.array([b['g'] for b in B],dtype=object); BT=shapely.STRtree(BG)
def streets(k): 
    o=[]
    for t,rl,V,T in M.get(k,[]):
        i=0; rs=[]
        for n in rl: rs.append(V[i:i+n]); i+=n
        o.append(shapely.Polygon(rs[0],rs[1:]))
    return o
order={14:0,9:1,7:2,6:2}; bych=collections.defaultdict(list)
for p,t in X:
    x0,y0,x1,y1=p.bounds; a,b=ck(x0,y0),ck(x1,y1)
    for cx in range(a[0],b[0]+1):
        for cy in range(a[1],b[1]+1): bych[(cx,cy)].append((p,t))
nx=0
for k,l in bych.items():
    bx=shapely.box(WX0+k[0]*CH,WY0+k[1]*CH,WX0+(k[0]+1)*CH,WY0+(k[1]+1)*CH); us=None
    l=sorted(l,key=lambda q:-order.get(q[1],9)); used=[]
    for p,t in l:
        g=p.intersection(bx)
        if g.is_empty: continue
        if t in(6,7,9,14):
            if us is None: us=shapely.make_valid(shapely.union_all([shapely.make_valid(s) for s in streets(k)])) if k in M else shapely.Polygon()
            g=g.difference(us)
            if used: g=g.difference(shapely.union_all(used))
            if t in(14,9): q=BT.query(g); g=g.difference(shapely.union_all(BG[q])) if len(q) else g
            used.append(p)
        for q in shapely.get_parts(shapely.make_valid(shapely.simplify(g,0.15))):
            if q.geom_type=='Polygon' and q.area>3: 
                rl,V,T=tri(q)
                if len(T): C[k]['s'].append((t,rl,V,T)); nx+=1
print('ek cokgen',len(X),nx,round(time.time()-t0,1))
for i,b in enumerate(B): c=b['g'].centroid; C[ck(c.x,c.y)]['b'].append(i)
for s in SI: C[ck(s[0],s[1])]['g'].append(s)
for l in PR['lam']:
    if not l[4]: C[ck(l[0],l[1])]['l'].append(l)
for c in PR['cars']: C[ck(c[0],c[1])]['c'].append(c)
for t in PR['trees']: C[ck(t[0],t[1])]['t'].append(t)
# zemin sinifi 8 m
T10=np.load(DD+'tci10.npy').astype('f4'); GN=8; NXg,NYg=(WX1-WX0)//GN+1,(WY1-WY0)//GN+1
tf=rt.from_origin(WX0-GN/2,WY1+GN/2,GN,GN); cls=np.zeros((NYg,NXg),'u1')
xs=WX0+np.arange(NXg)*GN; ys=WY1-np.arange(NYg)*GN
ri=np.clip(((14000-ys)/10).astype(int),0,T10.shape[0]-1); ci=np.clip(((xs+20000)/10).astype(int),0,T10.shape[1]-1); rgb=T10[ri][:,ci]; s=rgb.sum(2)+1; gi=(rgb[:,:,1]-(rgb[:,:,0]+rgb[:,:,2])/2)/s; dd=dens[np.clip((WY1-ys)/16,0,dens.shape[0]-1).astype(int)][:,np.clip((xs-WX0)/16,0,dens.shape[1]-1).astype(int)]
cls[(dd>0.13)&(gi<0.045)]=1; cls[(dd>0.06)&(dd<=0.13)&(gi<0.005)&(s>230)]=1
def burn(gs,v,m=None):
    gs=[g for g in gs if g.geom_type in('Polygon','MultiPolygon')]
    if gs: a=rf.rasterize([(g,1) for g in gs],out_shape=cls.shape,transform=tf,dtype='uint8'); cls[a>0]=v
burn([l['g'] for l in LU if l['class'] in('park','grass','garden')],2); burn([l['g'] for l in LU if l['class'] in('cemetery','grave_yard')],5); burn([l['g'] for l in LU if l['class'] in('construction','greenfield')],6)
burn([l['g'] for l in LU if l['class'] in('industrial','commercial')],1); burn([l['g'] for l in LD if l['class']=='beach'],3)
print('zemin',dict(zip(*np.unique(cls,return_counts=True))),round(time.time()-t0,1))
Q=64.0; tot=[0,0]; FAR=collections.defaultdict(list)
regs=collections.defaultdict(list)
for k in C: regs[(k[0]//16,k[1]//16)].append(k)
idx=[]
for r,ks in sorted(regs.items()):
    ks.sort(); ix=[];sP=[];sR=[];sV=[];sT=[];bI=[];bV=[];la=[];lA=[];ca=[];cA=[];tr=[];tT=[];sg=[];sA=[];gc=[];names=[];nmi={}
    for k in ks:
        c=C[k]; o=np.array([WX0+k[0]*CH,WY0+k[1]*CH],float); n0=[len(sP)//4,len(bI)//8,len(la)//2,len(ca)//2,len(tr)//2,len(sg)//2]
        for t,rl,V,T in sorted(c['s'],key=lambda q:q[0]):
            v=np.round((V-o)*Q).astype('i4'); sP+=[t,len(rl),len(v),len(T)]; sR+=rl; d=np.diff(v,axis=0,prepend=0*v[:1]); sV.append(d.astype('i2').ravel()); T=np.asarray(T,'i4'); sT.append(T.astype('u2').ravel()); assert len(v)<65535
        for i in c['b']:
            b=B[i]; g=shapely.geometry.polygon.orient(b['g']); v=np.array(g.exterior.coords)[:-1]; v=np.round((v-o)*Q).astype('i4'); 
            if len(v)>255: print('cok kose',len(v)); v=v[:255]
            hh=0
            if b['h']: 
                try: hh=min(255,int(float(b['h'])*2))
                except: hh=0
            bI+=[b['t'],b['roof'],min(60,max(1,b['f'])),b['shop'],len(v),1 if b.get('fill') else 0,LMK.get(i,0),hh]; d=np.diff(v,axis=0,prepend=0*v[:1]); assert np.abs(d).max()<32767; bV.append(d.astype('i2').ravel())
            e=shapely.oriented_envelope(b['g']); q=shapely.get_coordinates(e)[:4]; e1,e2=q[1]-q[0],q[2]-q[1]; l1,l2=np.hypot(*e1),np.hypot(*e2)
            if l1<l2: l1,l2=l2,l1; e1=e2
            cx=q.mean(0); f=min(1,g.area/max(l1*l2,1))**.5; H=b['f']*3.0+(1.0 if b['roof']==0 else 0.6)
            if b['t']==3: H=max(6,b['f']*4)
            gy=float(gr[int(np.clip((WY1-cx[1])/16,0,gr.shape[0]-1)),int(np.clip((cx[0]-WX0)/16,0,gr.shape[1]-1))])
            FAR[r].append((cx[0],cx[1],l1*f,l2*f,math.atan2(e1[1],e1[0])%math.pi,H,b['t'],b['roof'],gy,LMK.get(i,0)))
        for l in c['l']: la+=list(np.round((np.array(l[:2])-o)*Q).astype(int)); lA+=[int(round(l[2]/(2*math.pi)*256))%256,l[3]]
        for l in c['c']: ca+=list(np.round((np.array(l[:2])-o)*Q).astype(int)); cA.append(int(round(l[2]/(2*math.pi)*256))%256)
        for l in c['t']: tr+=list(np.round((np.array(l[:2])-o)*Q).astype(int)); tT.append(l[2])
        for l in c['g']:
            if l[5] not in nmi: nmi[l[5]]=len(names); names.append(l[5])
            sg+=list(np.round((np.array([l[0],l[1]])-o)*Q).astype(int)); sA+=[int(round(l[2]/(2*math.pi)*65536))%65536,min(255,int(l[3]*10)),l[4],nmi[l[5]]]
        rr=int((WY1-(o[1]))//GN); cc=int((o[0]-WX0)//GN); a=cls[rr-32:rr+1,cc:cc+33][::-1]; f=1 if a.any() else 0
        if f: gc.append(a.ravel())
        ix+=[k[0],k[1],len(sP)//4-n0[0],len(bI)//8-n0[1],len(la)//2-n0[2],len(ca)//2-n0[3],len(tr)//2-n0[4],len(sg)//2-n0[5],f]
    cat=lambda l,d: np.concatenate(l).astype(d) if l else np.zeros(0,d)
    a,b=write(OUT+f'b_{r[0]}_{r[1]}.bin',dict(r=list(r),n=len(ks),ad=names),dict(ix=np.array(ix,'i4'),sP=np.array(sP,'u2'),sR=np.array(sR,'u2'),sV=cat(sV,'i2'),sT=cat(sT,'u2'),bI=np.array(bI,'u1'),bV=cat(bV,'i2'),la=np.array(la,'i2'),lA=np.array(lA,'u1'),ca=np.array(ca,'i2'),cA=np.array(cA,'u1'),tr=np.array(tr,'i2'),tT=np.array(tT,'u1'),sg=np.array(sg,'i2'),sA=np.array(sA,'u2'),gc=cat(gc,'u1')))
    tot[0]+=a;tot[1]+=b; idx.append((r,b))
print('bolge',len(regs),'ham',tot[0],'gz',tot[1],'en buyuk',sorted(idx,key=lambda q:-q[1])[:4],round(time.time()-t0,1))
# uzak kutular
F=[];I=[]
for r,l in sorted(FAR.items()):
    l.sort(key=lambda q:-(q[2]*q[3]*q[5]+ (1e7 if q[9] else 0))); I+=[r[0],r[1],len(l)]; ox,oy=WX0+r[0]*RG,WY0+r[1]*RG
    for x,y,a,b,an,H,t,rf_,gy,lm in l: F.append((min(65535,max(0,round((x-ox)*8))),min(65535,max(0,round((y-oy)*8))),min(65535,round(a*8)),min(65535,round(b*8)),round(an/math.pi*65535),min(255,round(H*2))*256+t*8+rf_,round(gy*10)))
F=np.array(F); LA=np.array([(round((l[0]-WX0)),round((l[1]-WY0)),l[3]) for l in PR['lam']]); a,b=write(OUT+'uzak.bin',dict(bolge=[list(r) for r in sorted(regs)]),dict(ix=np.array(I,'i4'),f=(F.T.ravel()&65535).astype('u2'),lx=LA[:,0].astype('u2'),ly=LA[:,1].astype('u2'),lt=LA[:,2].astype('u1'))); print('uzak',len(F),a,b,round(time.time()-t0,1))
