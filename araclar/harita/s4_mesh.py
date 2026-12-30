# sehir ici yol / kaldirim / refuj cokgenleri, 256 m parcalara bolunmus
from common import *
import multiprocessing as mp, time, collections
G=pickle.load(open(DD+'graph2.pkl','rb')); E=G['E']; CH=256
pl=np.array([shapely.LineString(e['p']) for e in E],dtype=object)
Z=np.load(DD+'dem16.npz'); dens=Z['dens']
mids=[l.interpolate(.5,normalized=True) for l in pl]
def dn(x,y): return float(dens[int((WY1-y)/16),int((x-WX0)/16)])
for e,m in zip(E,mids): e['d']=dn(min(max(m.x,WX0+20),WX1-20),min(max(m.y,WY0+20),WY1-20)); e['urb']=e['d']>0.055
FOOT={'footway','pedestrian','cycleway','path','steps'}
SW={'trunk':2.4,'primary':2.2,'secondary':2.2,'tertiary':1.9,'residential':1.4,'living_street':1.2,'unclassified':1.2}
use=np.array([ (e['urb'] or e['cls'] in FOOT) and not e['bridge'] and not e['tunnel'] and e['cls'] not in('path','steps','track') for e in E])
ui=np.where(use)[0]; tree=shapely.STRtree(pl[ui])
B=load('building',['geometry']); BG=np.array([shapely.make_valid(b['g']) for b in B],dtype=object); btree=shapely.STRtree(BG)
W=load('water',['subtype','class','geometry']); WP=np.array([shapely.make_valid(w['g']) for w in W if w['g'].geom_type in('Polygon','MultiPolygon') and w['class']!='swimming_pool'],dtype=object); wt=shapely.STRtree(WP)
LU=load('land_use',['class','geometry']); PZ=np.array([shapely.make_valid(l['g']) for l in LU if l['class'] in('pedestrian','plaza') and l['g'].geom_type in('Polygon','MultiPolygon')],dtype=object); pt=shapely.STRtree(PZ)
def clean(g,a=1.0,o=0.0):
    if o: g=g.buffer(-o,quad_segs=1,join_style='mitre').buffer(o,quad_segs=1,join_style='mitre')
    ps=[p for p in shapely.get_parts(shapely.make_valid(g)) if p.geom_type=='Polygon' and p.area>a]
    out=[]
    for p in ps:
        p=shapely.simplify(p,0.06); 
        if p.is_empty or p.geom_type!='Polygon' or p.area<a: continue
        p=shapely.Polygon(p.exterior,[r for r in p.interiors if shapely.Polygon(r).area>0.6]); out.append(p)
    return out
def job(c):
    cx,cy=c; bx=shapely.box(WX0+cx*CH,WY0+cy*CH,WX0+(cx+1)*CH,WY0+(cy+1)*CH); big=bx.buffer(26,join_style='mitre')
    ids=ui[tree.query(big)]
    if len(ids)==0: return c,None
    U=[];TR=[];MI=[];S=[];F=[]
    for i in ids:
        e=E[i]
        if not pl[i].intersects(big): continue
        L=pl[i].intersection(big)
        if e['cls'] in FOOT: F.append(L.buffer(e['hw'],quad_segs=2)); continue
        b=L.buffer(e['hw'],quad_segs=3); U.append(b)
        (TR if e.get('dual') else MI).append(b)
        if e['d']>0.075 and e['cls'] in SW and not (e['link'] and e['d']<0.12): S.append(L.buffer(e['hw']+SW[e['cls']],quad_segs=3))
    un=shapely.union_all
    if U:
        u=un(U); C=u.buffer(3.0,quad_segs=3).buffer(-3.0,quad_segs=3); M=shapely.Polygon()
        if TR:
            t=un(TR); M=t.buffer(8.5,quad_segs=2).buffer(-8.6,quad_segs=2).difference(t.buffer(0.02))
            if MI: M=M.difference(un(MI).buffer(0.5,quad_segs=2))
            M=M.difference(u); M=un(clean(M,10,0.45)) if not M.is_empty else M
        road=C.union(u).difference(M)
    else: road=M=shapely.Polygon()
    bi=btree.query(big); bu=un(BG[bi]) if len(bi) else shapely.Polygon()
    wi=wt.query(big); wa=un(WP[wi]) if len(wi) else shapely.Polygon()
    pz=pt.query(big); F+=list(PZ[pz])
    P=un(F).intersection(big).difference(road).difference(M).difference(bu) if F else shapely.Polygon()
    if S:
        s=un(S); s=s.buffer(1.5,quad_segs=2).buffer(-1.5,quad_segs=2)
        s=s.difference(road.buffer(0.01)).difference(M).difference(P).difference(bu.buffer(0.02)).difference(wa)
    else: s=shapely.Polygon()
    road=road.difference(shapely.Polygon())
    res=[]
    for ty,g,a,o in((0,road,0.5,0),(4,s,1.2,0.3),(5,M,6,0),(3,P,1.5,0.25)):
        if g.is_empty: continue
        for p in clean(g.intersection(bx),a,o):
            q=p.intersection(bx)
            for r in shapely.get_parts(q):
                if r.geom_type!='Polygon' or r.area<a: continue
                r=shapely.segmentize(r,16.0)
                tri=shapely.constrained_delaunay_triangles(r)
                res.append((ty,shapely.to_wkb(r),shapely.get_parts(tri)))
    out=[]
    for ty,w,tr_ in res:
        r=shapely.from_wkb(w); rings=[np.array(r.exterior.coords)[:-1]]+[np.array(h.coords)[:-1] for h in r.interiors]
        V=np.vstack(rings); key={(round(a*64),round(b*64)):i for i,(a,b) in enumerate(V)}
        cc=shapely.get_coordinates(tr_).reshape(-1,4,2)[:,:3]
        T_=[]
        for t in cc:
            k=[key.get((round(a*64),round(b*64))) for a,b in t]
            if None in k or len(set(k))<3: continue
            ar=(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(t[1,1]-t[0,1])
            if abs(ar)<0.002: continue
            T_.append(k if ar>0 else k[::-1])
        out.append((ty,[len(a) for a in rings],V.astype(np.float64),np.array(T_,np.int32).reshape(-1,3)))
    return c,out
if __name__=='__main__':
    t0=time.time()
    cs=set()
    for i in ui:
        x0,y0,x1,y1=pl[i].bounds
        for a in range(int((x0-8-WX0)//CH),int((x1+8-WX0)//CH)+1):
            for b in range(int((y0-8-WY0)//CH),int((y1+8-WY0)//CH)+1):
                if 0<=a<(WX1-WX0)//CH and 0<=b<(WY1-WY0)//CH: cs.add((a,b))
    cs=sorted(cs); print('parca',len(cs),'sehir ici km',round(sum(l.length for l in pl[ui])/1000)); R={}
    with mp.Pool(4) as p:
        for c,o in p.imap_unordered(job,cs,chunksize=8):
            if o: R[c]=o
    pickle.dump(R,open(DD+'mesh.pkl','wb'))
    nv=sum(len(x[2]) for o in R.values() for x in o); nt=sum(len(x[3]) for o in R.values() for x in o)
    print('kose',nv,'ucgen',nt,collections.Counter(x[0] for o in R.values() for x in o),round(time.time()-t0,1),'s')
