import rasterio, numpy as np, concurrent.futures as cf
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from PIL import Image
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/37/T/'
CRS='+proj=tmerc +lat_0=40.975 +lon_0=37.895 +k=1 +x_0=0 +y_0=0 +ellps=WGS84 +units=m'
X0,X1,Y0,Y1=-20000,17500,-24500,14000
res=10; W,H=int((X1-X0)/res),int((Y1-Y0)/res); T=from_origin(X0,Y1,res,res)
def one(a):
    t,b=a; i=f'S2A_37T{t}_20240603_0_L2A'
    with rasterio.open(f'/vsicurl/{B}{t}/2024/6/{i}/TCI.tif') as s:
        d=np.zeros((H,W),np.uint8); reproject(rasterio.band(s,b),d,dst_transform=T,dst_crs=CRS,resampling=Resampling.cubic)
    return a,d
R={}
with cf.ThreadPoolExecutor(6) as ex:
    for a,d in ex.map(one,[(t,b) for t in('CF','DF') for b in(1,2,3)]): R[a]=d
out=np.zeros((H,W,3),np.uint8)
for t in('CF','DF'):
    x=np.dstack([R[(t,b)] for b in(1,2,3)]); m=x.sum(2)>0; out[m]=x[m]
np.save('../data/tci10.npy',out)
cx0,cy0,cx1,cy1=-3500,-2800,4500,2200
c=out[int((Y1-cy1)/res):int((Y1-cy0)/res),int((cx0-X0)/res):int((cx1-X0)/res)]
Image.fromarray(c).resize((c.shape[1]*2,c.shape[0]*2),3).save('../data/urban.jpg',quality=88); print(out.shape,c.shape)
