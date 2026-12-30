import rasterio, numpy as np, requests, concurrent.futures as cf, os
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from rasterio.windows import from_bounds
from PIL import Image
os.environ.setdefault('GDAL_DISABLE_READDIR_ON_OPEN','EMPTY_DIR')
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/37/T/'
CRS='+proj=tmerc +lat_0=40.975 +lon_0=37.895 +k=1 +x_0=0 +y_0=0 +ellps=WGS84 +units=m'
X0,X1,Y0,Y1=-20000,17500,-24500,14000
def probe(d):
    y,m=d[:4],int(d[4:6]); out=[]
    for t in('CF','DF'):
        for s in('S2A','S2B','S2C'):
            for n in(0,1):
                i=f'{s}_37T{t}_{d}_{n}_L2A'; u=f'{B}{t}/{y}/{m}/{i}/'
                r=requests.get(u+i+'.json',timeout=20)
                if r.status_code==200:
                    q=r.json()['properties']; out.append((t,i,round(q.get('eo:cloud_cover',-1),3),q.get('s2:nodata_pixel_percentage'),u))
    return out
ds=['20240603','20260723','20240613','20250718','20240703']
with cf.ThreadPoolExecutor(5) as ex:
    P=dict(zip(ds,ex.map(probe,ds)))
for d in ds:
    for x in P[d]: print(d,x[:4])
def scene(d,res):
    W,H=int((X1-X0)/res),int((Y1-Y0)/res); T=from_origin(X0,Y1,res,res); acc=np.zeros((3,H,W),np.uint8)
    for t,i,c,n,u in sorted(P[d],key=lambda x:-(x[3] or 0)):
        with rasterio.open('/vsicurl/'+u+'TCI.tif') as s:
            tmp=np.zeros((3,H,W),np.uint8)
            win=None
            for b in range(3):
                reproject(rasterio.band(s,b+1),tmp[b],dst_transform=T,dst_crs=CRS,resampling=Resampling.average if res>15 else Resampling.cubic)
            m=tmp.sum(0)>0; acc[:,m]=tmp[:,m]
    return acc
def prev(d):
    a=scene(d,60); Image.fromarray(a.transpose(1,2,0)).save(f'../data/prev_{d}.jpg',quality=85); return d,(a.sum(0)==0).mean()
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(prev,ds[:3]): print(r)
