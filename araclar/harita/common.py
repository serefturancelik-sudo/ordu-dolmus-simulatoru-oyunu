import numpy as np, shapely, pickle, os
from shapely import wkb
from pyproj import Transformer
import pyarrow.parquet as pq
DD=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../data/')
PROJ='+proj=tmerc +lat_0=40.975 +lon_0=37.895 +k=1 +x_0=0 +y_0=0 +ellps=WGS84 +units=m'
tr=Transformer.from_crs('EPSG:4326',PROJ,always_xy=True)
inv=Transformer.from_crs(PROJ,'EPSG:4326',always_xy=True)
def T(g): return shapely.transform(g,lambda a: np.column_stack(tr.transform(a[:,0],a[:,1])))
def load(name,cols=None):
    t=pq.read_table(DD+name+'.parquet',columns=cols).to_pylist()
    gs=T(np.array([wkb.loads(r['geometry']) for r in t],dtype=object))
    for r,g in zip(t,gs): r['g']=g; r['name']=(r['names'] or {}).get('primary') if 'names' in r else None
    return t
# dunya sinirlari (256 m kati)
WX0,WX1,WY0,WY1=-19456,16896,-24064,7168
def region():
    d=pq.read_table(DD+'division_area.parquet').to_pylist()
    a=[r for r in d if r['id']=='5cdb6097-32e0-40dc-88a5-6a0e1c0fa4fc'][0]
    A=T(wkb.loads(a['geometry']))
    ext=shapely.box(6600,-2600,16500,1500)   # havalimanina giden sahil seridi
    return A,shapely.union_all([A.buffer(450),ext])
