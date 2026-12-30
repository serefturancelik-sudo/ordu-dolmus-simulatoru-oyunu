# yerel harita cizimi: python lm.py x0 y0 x1 y1 cikti olcek
import sys, pyarrow.parquet as pq, shapely, numpy as np, pickle, os
from shapely import wkb
from pyproj import Transformer
from PIL import Image, ImageDraw, ImageFont
tr=Transformer.from_crs('EPSG:4326','+proj=tmerc +lat_0=40.975 +lon_0=37.895 +k=1 +ellps=WGS84 +units=m',always_xy=True)
def T(g): return shapely.transform(g,lambda a: np.column_stack(tr.transform(a[:,0],a[:,1])))
C='../data/lm.pkl'
if not os.path.exists(C):
    D={}
    for n,cols in(('building',['names','class','num_floors','geometry']),('segment',['names','class','geometry','road_flags']),('land_use',['names','subtype','class','geometry']),('water',['names','subtype','class','geometry']),('infrastructure',['names','subtype','class','geometry']),('place',['names','confidence','geometry']),('land',['names','subtype','class','geometry'])):
        t=pq.read_table(f'../data/{n}.parquet',columns=cols).to_pylist()
        gs=T(np.array([wkb.loads(r['geometry']) for r in t],dtype=object))
        D[n]=[((r['names'] or {}).get('primary'),r.get('class') or r.get('confidence'),r.get('subtype'),g) for r,g in zip(t,gs)]
    pickle.dump(D,open(C,'wb'))
D=pickle.load(open(C,'rb'))
x0,y0,x1,y1=map(float,sys.argv[1:5]); S=float(sys.argv[6])
W,H=int((x1-x0)*S),int((y1-y0)*S)
im=Image.new('RGB',(W,H),(245,243,238)); d=ImageDraw.Draw(im)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13); f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
box=shapely.box(x0,y0,x1,y1)
P=lambda c:[((x-x0)*S,(y1-y)*S) for x,y in c]
def polys(g): return [g] if g.geom_type=='Polygon' else list(getattr(g,'geoms',[]))
for n,c,s,g in D['land_use']:
    if g.intersects(box):
        for p in polys(g):
            if p.geom_type=='Polygon': d.polygon(P(p.exterior.coords),fill={'school':(255,232,190),'university':(255,232,190),'park':(200,232,190),'grass':(210,235,200)}.get(c,(235,235,225)),outline=(200,190,170))
for n,c,s,g in D['water']:
    if g.intersects(box):
        for p in polys(g):
            if p.geom_type=='Polygon': d.polygon(P(p.exterior.coords),fill=(170,205,235))
col={'trunk':(240,120,90),'primary':(250,170,90),'secondary':(250,200,110),'tertiary':(250,230,130),'residential':(255,255,255),'pedestrian':(220,200,240),'footway':(230,160,160),'living_street':(235,235,255)}
for n,c,s,g in D['segment']:
    if g.intersects(box):
        w={'trunk':9,'primary':8,'secondary':8,'tertiary':7,'residential':6,'footway':2,'pedestrian':5}.get(c,4)*S
        d.line(P(g.coords),fill=(150,150,150),width=int(w+2)); d.line(P(g.coords),fill=col.get(c,(230,230,230)),width=int(max(1,w)))
for n,c,s,g in D['building']:
    if g.intersects(box):
        for p in polys(g): d.polygon(P(p.exterior.coords),fill={'school':(255,150,90),'mosque':(120,200,160),'university':(255,150,90)}.get(c,(205,195,190)),outline=(120,110,105))
seen=set()
for n,c,s,g in D['segment']:
    if n and g.intersects(box):
        q=g.intersection(box); m=q.interpolate(.5,normalized=True); k=(n,int(m.x//120),int(m.y//120))
        if k in seen: continue
        seen.add(k); X,Y=P([(m.x,m.y)])[0]; d.text((X-3*len(n),Y-6),n,fill=(40,60,160),font=f2)
for t,cc in(('building',(160,20,20)),('land_use',(20,110,20)),('infrastructure',(110,20,120))):
    for n,c,s,g in D[t]:
        if n and g.intersects(box): X,Y=P([(g.centroid.x,g.centroid.y)])[0]; d.text((X-3*len(n),Y-6),n,fill=cc,font=f)
if len(sys.argv)>7:
    for n,c,s,g in D['place']:
        if n and c>float(sys.argv[7]) and g.intersects(box): X,Y=P([(g.x,g.y)])[0]; d.ellipse([X-2,Y-2,X+2,Y+2],fill=(0,0,0)); d.text((X+3,Y-5),n[:34],fill=(0,0,0),font=f2)
im.save(sys.argv[5]); print(W,H)
