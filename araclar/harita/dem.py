import rasterio, numpy as np
from rasterio.merge import merge
from rasterio.windows import from_bounds
B=(37.66,40.76,38.10,41.10)
src=[rasterio.open(f'../data/{f}.tif') for f in('cop','cop2','cop3','cop4')]
a,t=merge(src,bounds=B,nodata=0)
print(a.shape,t,a.min(),a.max())
np.save('../data/dsm.npy',a[0]); open('../data/dsm.txt','w').write(repr(tuple(t)))
from rasterio.transform import rowcol
for n,la,lo in [('Boztepe',40.9914,37.8589),('Teleferik alt',40.98471,37.88452),('Ulu Cami',40.98042,37.89641),('Sehir Hast',40.97129,37.96871),('Atasanayi',40.95738,37.89677),('Sahincili',40.96673,37.88031),('EAH',40.97635,37.87592),('Meydan',40.9851,37.8792)]:
    r,c=rowcol(t,lo,la); print(n,a[0][r-1:r+2,c-1:c+2].round(1).tolist())
w=rasterio.open('../data/wc.tif'); win=from_bounds(*B,w.transform); d=w.read(1,window=win); print('worldcover',d.shape,dict(zip(*np.unique(d,return_counts=True))))
np.save('../data/wc.npy',d); open('../data/wc.txt','w').write(repr(tuple(w.window_transform(win))))
