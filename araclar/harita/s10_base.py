from common import *
from pack import write
import scipy.ndimage as nd, rasterio.features as rf, rasterio.transform as rt, time, collections
OUT=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../data/'); t0=time.time()
G=pickle.load(open(DD+'graph2.pkl','rb')); E=G['E']; NX=G['NX']; NH=G['NH']; R=pickle.load(open(DD+'routes2.pkl','rb')); PR=pickle.load(open(DD+'props.pkl','rb'))
Z=np.load(DD+'dem16.npz'); gr=Z['ground'].astype('f4'); sea=Z['sea']>0
# --- DEM 32 m, deniz hucreleri en yakin kara ile
W=load('water',['geometry','class']); LND=load('land',['geometry','class']); INF=load('infrastructure',['geometry','class'])
oc=[w['g'] for w in W if w['class'] in('ocean','sea')]; box=shapely.box(WX0-300,WY0-300,WX1+300,WY1+300)
oc=shapely.union_all([shapely.make_valid(o).intersection(box) for o in oc if o.intersects(box)])
RS=4; H4,W4=(WY1-WY0)//RS+1,(WX1-WX0)//RS+1
m=rf.rasterize([(oc,1)],out_shape=(H4,W4),transform=rt.from_origin(WX0-RS/2,WY1+RS/2,RS,RS),dtype='uint8')
print('deniz raster',m.mean().round(3),round(time.time()-t0,1))
sd=(nd.distance_transform_edt(m==0)-nd.distance_transform_edt(m==1))*RS; sd=np.where(sd>0,sd-RS/2,sd+RS/2)
sdf=np.clip(np.round(sd[::4,::4]*2),-127,127).astype('i1')   # 16 m izgara, 0.5 m birim
s16=sd[::4,::4]; bad=(s16<6)
ii=nd.distance_transform_edt(bad,return_distances=False,return_indices=True); g2=np.where(bad,np.maximum(gr[ii[0],ii[1]],1.6),gr)
g2=np.where(s16>0,np.maximum(g2,np.minimum(1.7,0.35*np.maximum(s16,0))),g2)
g2s=nd.gaussian_filter(g2,0.7); dem=g2s[::2,::2]; print('dem',dem.shape,dem.min(),dem.max())
dm=np.round(dem*10).astype('i2'); d2=dm.astype('i4').copy(); d2[:,1:]-=dm[:,:-1]; d2[1:,0]-=dm[:-1,0].astype('i4'); d2=d2.astype('i2')
sdd=sdf.astype('i2').copy(); sdd[:,1:]-=sdf[:,:-1].astype('i2'); sdd=(sdd%256).astype('u1')
# arazi ortusu 32 m
wc=np.load(DD+'wc.npy'); print('wc',wc.shape,open(DD+'wc.txt').read())
wt=eval(open(DD+'wc.txt').read()); H32,W32=dem.shape
xs=WX0+np.arange(W32)*32.0; ys=WY1-np.arange(H32)*32.0; X,Y=np.meshgrid(xs,ys); lo,la=inv.transform(X,Y)
wcr=wc[np.clip(((la-wt[5])/wt[4]).astype(int),0,wc.shape[0]-1),np.clip(((lo-wt[2])/wt[0]).astype(int),0,wc.shape[1]-1)]
wcr=(wcr//10).astype('u1'); print('ortu',dict(zip(*np.unique(wcr,return_counts=True))))
# irmak mesafe alani
riv=[shapely.make_valid(w['g']) for w in W if w['class'] in('river','stream','pond','water','basin','reservoir') and w['g'].geom_type in('Polygon','MultiPolygon') and w['g'].intersects(box) and w['g'].area>150]
rg=shapely.union_all(riv).difference(oc.buffer(1)); mr=rf.rasterize([(rg,1)],out_shape=(H4,W4),transform=rt.from_origin(WX0-RS/2,WY1+RS/2,RS,RS),dtype='uint8',all_touched=False)
rd=(nd.distance_transform_edt(mr==0)-nd.distance_transform_edt(mr==1))*RS; rd=np.where(rd>0,rd-RS/2,rd+RS/2); rdf=np.clip(np.round(rd[::4,::4]*2),-127,127).astype('i1')
rdd=rdf.astype('i2').copy(); rdd[:,1:]-=rdf[:,:-1].astype('i2'); rdd=(rdd%256).astype('u1'); print('irmak',mr.mean().round(5))
# --- yol grafi
CL=['trunk','primary','secondary','tertiary','residential','living_street','unclassified','service','unknown','track','pedestrian','footway','cycleway','path','steps']
names=sorted(set(e['name'] for e in E if e['name'])); ni={n:i+1 for i,n in enumerate(names)}
def sf(e):
    s=str(e.get('surf') or ''); return 1 if 'paving' in s else 2 if 'unpaved' in s or 'gravel' in s or 'dirt' in s else 0
eA=np.array([e['a'] for e in E],'u2'); eB=np.array([e['b'] for e in E],'u2'); eC=np.array([CL.index(e['cls']) for e in E],'u1')
eF=np.array([(1 if e['link'] else 0)|(2 if e['bridge'] else 0)|(4 if e['tunnel'] else 0)|(8 if e['ow'] else 0)|(16 if e['urb'] else 0)|(32 if e.get('dual') else 0)|(sf(e)<<6) for e in E],'u1')
eW=np.array([round(e['hw']*20) for e in E],'u1'); eN=np.array([ni.get(e['name'],0) for e in E],'u2'); eL=np.array([e['lv'] for e in E],'i1'); eK=np.array([len(e['p']) for e in E],'u2')
A=[];
for e in E: A.append(np.round(np.column_stack([e['p'],e['h']])*100).astype('i4'))
P0=np.array([a[0] for a in A],'i4').ravel(); D=np.vstack([np.diff(a,axis=0) for a in A]); print('delta araligi',D.min(0),D.max(0)); assert np.abs(D).max()<32767
# rota
RO=[]
for k,r in R.items():
    RO.append(dict(k=k,ad=r['ad'],uc=r['uc'],tur=r['tur'],renk=r['renk'],yon=[dict(e=[int(i)*2+int(d) for i,d in y['e']],si=y['si'],ss=[round(s,1) for s in y['ss']],ad=[n for n,_ in y['S']]) for y in r['ys']]))
ST=[dict(p=[round(float(v),2) for v in t['p']],b=[round(float(v),2) for v in t['b']],d=[round(float(v),4) for v in t['d']],n=t['name'],L=sorted(t['lines']),sh=int(t['sh']),e=int(t['e'])) for t in PR['stops']]
SG=[dict(c=[round(float(v),1) for v in s['c']],a=[[int(i),int(d),float(o),int(p)] for i,d,o,p in s['arms']]) for s in PR['sig']]
def rings(g,tol,amin):
    o=[]
    for p in shapely.get_parts(shapely.simplify(shapely.make_valid(g),tol)):
        if p.geom_type=='Polygon' and p.area>amin: o.append(np.round(shapely.get_coordinates(p.exterior)[:-1]).astype(int).ravel().tolist())
    return o
LU=load('land_use',['geometry','class']); view=shapely.box(-13500,-7000,16890,7160)
land=view.difference(oc); 
mp=dict(kara=[ [np.round(shapely.get_coordinates(p.exterior)[:-1]).astype(int).ravel().tolist()] for p in shapely.get_parts(shapely.simplify(land,2.5)) if p.geom_type=='Polygon' and p.area>400],
 su=rings(rg.intersection(view),2,300),park=rings(shapely.union_all([shapely.make_valid(l['g']) for l in LU if l['class'] in('park','grass','garden','cemetery') and l['g'].geom_type in('Polygon','MultiPolygon') and l['g'].intersects(view)]),2,250),
 iskele=rings(shapely.union_all([shapely.make_valid(i['g']) for i in INF if i['class'] in('breakwater','pier') and i['g'].geom_type in('Polygon','MultiPolygon') and i['g'].intersects(view)]),1.0,40))
print({k:len(v) for k,v in mp.items()})
meta=dict(w=[WX0,WX1,WY0,WY1],dem=[W32,H32,32],sdf=[sdf.shape[1],sdf.shape[0],16],cls=CL,names=['']+names,rota=RO,durak=ST,isik=SG,harita=mp,nn=len(NX),ne=len(E))
a,b=write(OUT+'temel.bin',meta,dict(dem=d2,sdf=sdd,rdf=rdd,wc=wcr,nx=np.round(NX*100).astype('i4').ravel(),nh=np.round(NH*100).astype('i4'),eA=eA,eB=eB,eC=eC,eF=eF,eW=eW,eN=eN,eL=eL,eK=eK,p0=P0,pd=D.astype('i2').T.ravel()))
print('temel.bin',a,b,round(time.time()-t0,1))
from PIL import Image,ImageEnhance
T=np.load(DD+'tci10.npy'); r0=(14000-WY1)//10; c0=(WX0+20000)//10; im=Image.fromarray(T[int(r0):int(r0)+(WY1-WY0)//10,int(c0):int(c0)+(WX1-WX0)//10])
im=ImageEnhance.Color(im.resize((2560,2200),Image.LANCZOS)).enhance(1.12); im.save(OUT+'uydu.jpg',quality=80,optimize=True,progressive=True); import os; print('uydu',os.path.getsize(OUT+'uydu.jpg'))
