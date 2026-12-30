# yukseklik: DSM -> zemin (bina/agac kabartisini at), deniz maskesi, 32 m izgara
from common import *
import scipy.ndimage as nd, rasterio.features as rf, time
from rasterio.transform import from_origin
t0=time.time()
dsm=np.load(DD+'dsm.npy').astype(np.float32); tt=eval(open(DD+'dsm.txt').read())
RES=16
W,H=(WX1-WX0)//RES,(WY1-WY0)//RES
xs=WX0+np.arange(W+1)*RES; ys=WY1-np.arange(H+1)*RES
X,Y=np.meshgrid(xs,ys); lo,la=inv.transform(X,Y)
c=(lo-tt[2])/tt[0]-0.5; r=(la-tt[5])/tt[4]-0.5
G=nd.map_coordinates(dsm,[r,c],order=1,mode='nearest').astype(np.float32)
print('izgara',G.shape,round(time.time()-t0,1))
T16=from_origin(WX0-RES/2,WY1+RES/2,RES,RES)
b=load('building',['geometry','num_floors','class','height'])
gb=np.array([x['g'] for x in b],dtype=object)
cov=rf.rasterize(((g,1) for g in gb),out_shape=(G.shape[0]*2,G.shape[1]*2),transform=from_origin(WX0-RES/2,WY1+RES/2,RES/2,RES/2),fill=0,dtype=np.uint8).reshape(G.shape[0],2,G.shape[1],2).mean((1,3)).astype(np.float32)
dens=nd.gaussian_filter(cov,6)      # ~100 m
w=load('water',['subtype','class','geometry'])
seaP=[x['g'] for x in w if x['class'] in('sea','ocean') and x['g'].geom_type in('Polygon','MultiPolygon')]
sea=rf.rasterize(((g,1) for g in seaP),out_shape=G.shape,transform=T16,fill=0,dtype=np.uint8)
print('deniz orani',sea.mean(),'yogunluk maks',dens.max(),round(time.time()-t0,1))
# zemin: sehirde acilim (opening)
land=np.where(sea>0,0,G)
op=nd.grey_opening(nd.gaussian_filter(land,0.7),footprint=nd.generate_binary_structure(2,1).repeat(1,0) if False else (np.hypot(*np.mgrid[-5:6,-5:6])<=5))
op=nd.gaussian_filter(op,2.2)
sm=nd.gaussian_filter(land,1.0)
gy,gx=np.gradient(nd.gaussian_filter(land,4),RES); slope=np.hypot(gx,gy)
wu=np.clip((dens-0.05)/0.10,0,1)*np.clip((0.22-slope)/0.14,0,1)
wu=nd.gaussian_filter(wu,2)
ground=sm*(1-wu)+(op+0.6)*wu
nd_=np.clip(G-op,0,60)
np.savez_compressed(DD+'dem16.npz',ground=ground.astype(np.float32),sea=sea,ndsm=nd_.astype(np.float32),dens=dens,slope=slope.astype(np.float32),cov=cov)
smp=lambda a,x,y:a[int(round((WY1-y)/RES)),int(round((x-WX0)/RES))]
import collections
for n,x,y in [('Meydan',-1330,1120),('UluCami',120,600),('Yeni Mah',-600,300),('Adliye',2010,20),('Karsiyaka',1000,-500),('Atasanayi',150,-1950),('Boztepe',-3030,1830),('Sahincili',-1230,-900),('Univ',6190,130),('Durugol',2440,790),('EAH',-1600,150)]:
    print(n,'dsm',round(float(smp(G,x,y)),1),'zemin',round(float(smp(ground,x,y)),1),'ndsm',round(float(smp(nd_,x,y)),1),'dens',round(float(smp(dens,x,y)),3),'egim',round(float(smp(slope,x,y)),3))
# bilinen katlarla ndsm iliskisi
R=[]
for q in b:
    if q['num_floors']:
        ce=q['g'].centroid; R.append((q['num_floors'],float(smp(nd.maximum_filter(nd_,3) if False else nd_,ce.x,ce.y)),q['g'].area,q['class']))
R.sort(key=lambda t:t[0]); 
d=collections.defaultdict(list); [d[int(a)].append(b_) for a,b_,_,_ in R]; print({k:(len(v),round(float(np.mean(v)),1)) for k,v in d.items()})
print(round(time.time()-t0,1),'s')
