# binalar: yola tasanlari kirp, kat/cati/tip ata, bos kalan parselleri uydudan tamamla, tabelalari yerlestir
from common import *
import collections, time, math, random
t0=time.time(); A,R=region(); shapely.prepare(R)
G=pickle.load(open(DD+'graph2.pkl','rb')); E=G['E']; Z=np.load(DD+'dem16.npz'); dens=Z['dens']; ndsm=Z['ndsm']; slope=Z['slope']
tci=np.load(DD+'tci10.npy')
pl=np.array([shapely.LineString(e['p']) for e in E],dtype=object)
drv=np.array([i for i,e in enumerate(E) if not e['tunnel'] and e['cls'] not in('footway','path','steps','cycleway')])
buf=np.array([pl[i].buffer(E[i]['hw']+(0.9 if E[i]['cls']!='pedestrian' else 0.2),quad_segs=2) for i in drv],dtype=object); bt=shapely.STRtree(buf)
at=lambda M,x,y:float(M[min(max(int((WY1-y)/16),0),M.shape[0]-1),min(max(int((x-WX0)/16),0),M.shape[1]-1)])
def rgb(x,y): 
    r=int((14000-y)/10); c=int((x+20000)/10); return tci[r-0:r+1,c:c+1].reshape(-1,3).mean(0)
B=load('building',['names','class','subtype','num_floors','height','geometry'])
out=[]; st=collections.Counter()
P=load('place',['names','confidence','geometry'])
for b in B:
    g=b['g']
    if g.geom_type=='MultiPolygon': g=max(g.geoms,key=lambda q:q.area)
    if g.geom_type!='Polygon' or not R.contains(g.centroid) or g.area<12: continue
    c=g.centroid
    hit=[k for k in bt.query(g) if buf[k].intersects(g)]
    if hit:
        a0=g.area; q=shapely.make_valid(g).difference(shapely.union_all(buf[hit]))
        ps=[p for p in shapely.get_parts(q) if p.geom_type=='Polygon']
        if not ps: st['yolda']+=1; continue
        q=max(ps,key=lambda p:p.area)
        if q.area<0.35*a0 or q.area<14: st['yolda']+=1; continue
        # dar kiymik kalmasin
        q2=q.buffer(-1.2,join_style='mitre').buffer(1.2,join_style='mitre'); ps=[p for p in shapely.get_parts(q2) if p.geom_type=='Polygon']
        if ps: q=max(ps,key=lambda p:p.area)
        g=q; st['kirpildi']+=1
    g=shapely.simplify(shapely.Polygon(g.exterior),0.35); 
    if g.is_empty or g.geom_type!='Polygon' or g.area<12: continue
    g=shapely.orient_polygons(g) if hasattr(shapely,'orient_polygons') else shapely.geometry.polygon.orient(g)
    out.append(dict(g=g,cls=b['class'],sub=b['subtype'],nf=b['num_floors'],h=b['height'],name=b['name']))
print('bina',len(out),st,round(time.time()-t0,1))
# --- eksik binalari doldur: sehirde, uyduda kirmizi/gri catili ama ayak izi olmayan yerler
geo=np.array([o['g'] for o in out],dtype=object); tree=shapely.STRtree(geo)
LU=load('land_use',['class','geometry']); no=[l['g'] for l in LU if l['class'] in('park','grass','pitch','cemetery','plaza','pedestrian','playground','school','construction','track','quarry','greenfield','garden','military','university','hospital')]
WT=[w['g'] for w in load('water',['class','geometry']) if w['g'].geom_type in('Polygon','MultiPolygon')]
no=np.array([shapely.make_valid(g) for g in no+WT if g.geom_type in('Polygon','MultiPolygon')],dtype=object); nt=shapely.STRtree(no)
rng=random.Random(52); add=[]; addt=[]
res=np.array([i for i in drv if E[i]['cls'] in('residential','tertiary','secondary','living_street','trunk','primary','unclassified') and not E[i]['bridge'] and E[i]['d']>0.11] if 'd' in E[0] else [])
if len(res)==0:
    res=np.array([i for i in drv if E[i]['cls'] in('residential','tertiary','secondary','living_street','trunk','primary','unclassified') and not E[i]['bridge'] and at(dens,*pl[i].interpolate(.5,normalized=True).coords[0])>0.11])
grid=collections.defaultdict(list)
def freeadd(p):
    k=(int(p.centroid.x//40),int(p.centroid.y//40))
    for a in(-1,0,1):
        for b_ in(-1,0,1):
            for q in grid[(k[0]+a,k[1]+b_)]:
                if q.distance(p)<2.2: return False
    grid[k].append(p); return True
for i in res:
    L=pl[i].length; hw=E[i]['hw']
    for side in(1,-1):
        s=6+rng.random()*4
        while s<L-6:
            w=rng.uniform(11,17); dp=rng.uniform(10,14); p=pl[i].interpolate(s); q=pl[i].interpolate(min(L,s+0.5)); dx,dy=q.x-p.x,q.y-p.y; l=math.hypot(dx,dy) or 1; dx/=l; dy/=l; nx,ny=-dy*side,dx*side
            off=hw+2.2+dp/2; cx,cy=p.x+nx*off,p.y+ny*off
            r=rgb(cx,cy); red=(r[0]>r[1]*1.02) and r[0]>78 ; s+=w*0.5+3
            if not red: continue
            sq=shapely.Polygon([(cx+dx*a*w/2+nx*b_*dp/2,cy+dy*a*w/2+ny*b_*dp/2) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))])
            if len(tree.query(sq.buffer(2.5),predicate='intersects')) or len(bt.query(sq,predicate='intersects')) or len(nt.query(sq,predicate='intersects')): continue
            if not freeadd(sq): continue
            add.append(shapely.orient_polygons(sq)); s+=w*0.5+1
print('tamamlanan bina',len(add),round(time.time()-t0,1))
for g in add: out.append(dict(g=g,cls='apartments',sub=None,nf=None,h=None,name=None,fill=1))
# --- tip, kat, cati
TY={'apartments':0,'residential':0,'dormitory':7,'house':1,'detached':1,'terrace':1,'commercial':2,'retail':2,'office':2,'industrial':3,'warehouse':3,'hangar':3,'school':4,'kindergarten':4,'mosque':5,'hospital':6,'university':7,'public':7,'civic':7,'government':7,'shed':8,'roof':8,'shelter':8,'garage':8,'greenhouse':8,'barn':8,'hut':8,'cowshed':8,'outbuilding':8,'hotel':9,'church':10,'stadium':11,'parking':3,'library':7,'sports_centre':3,'post_office':7}
main=np.array([i for i in drv if E[i]['cls'] in('trunk','primary','secondary','tertiary')]); mt=shapely.STRtree(pl[main])
for k,o in enumerate(out):
    g=o['g']; c=g.centroid; ar=g.area; d=at(dens,c.x,c.y); r=random.Random(k*7919+13); n=at(ndsm,c.x,c.y)
    t=TY.get(o['cls'])
    if t is None:
        if d<0.055: t=1 if ar<260 else (3 if ar>900 else 1)
        elif ar>1100: t=3 if d<0.45 and c.x>2300 and c.y<-300 else 2
        elif ar<42: t=8 if r.random()<.5 else 1
        else: t=0 if ar>85 else 1
    base=2.0+4.6*min(1,max(0,(d-0.06)/0.16))
    if c.x<-1500 and c.y>900: base=min(base,3.1)      # Tasbasi / Zaferimilli: eski, alcak doku
    if t==0: f=base+r.gauss(0,1.0)+(0.5 if ar>220 else 0)+(2.6 if ar>380 and d<0.3 else 0)
    elif t==1: f=1+r.random()*1.9 if d<0.08 else 1.5+r.random()*2.3
    elif t==2: f=2.2+r.random()*2.4 if ar>700 else 3+r.random()*3
    elif t==3: f=2
    elif t==4: f=3 if r.random()<.6 else 4
    elif t==6: f=6
    elif t==7: f=4+r.random()*2
    elif t==8: f=1
    elif t==9: f=7
    else: f=3
    if n>9 and t==0 and d>0.1: f+=1.6
    if o['nf']: f=o['nf']
    elif o['h']: f=o['h']/3
    f=int(max(1,min(18,round(f))))
    R_,G_,B_=rgb(c.x,c.y); red=R_/(G_+1e-3); lum=(R_+G_+B_)/3
    if t in(0,1,4) and (red>1.0 or r.random()<.45): roof=0            # kiremit
    elif B_>R_*1.12 and B_>95: roof=2                               # mavi sac
    elif lum>150: roof=3                                            # beyaz/acik sac
    else: roof=1                                                    # gri / teras
    if t==3 and roof==1 and r.random()<.3: roof=3
    shop=0
    if t in(0,2,9) and d>0.09:
        j=mt.query_nearest(c,return_distance=True); 
        if len(j[1]) and j[1][0]<24+math.sqrt(ar)/2: shop=1
        elif d>0.3 and r.random()<.25: shop=1
    o.update(t=t,f=f,roof=roof,shop=shop,d=d)
print(collections.Counter(o['t'] for o in out),collections.Counter(o['roof'] for o in out),'dukkan',sum(o['shop'] for o in out),round(time.time()-t0,1))
pickle.dump(out,open(DD+'build.pkl','wb'))
