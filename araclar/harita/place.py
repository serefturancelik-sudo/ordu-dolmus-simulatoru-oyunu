import pyarrow.parquet as pq, re, sys
from shapely import wkb
from pyproj import Transformer
tr=Transformer.from_crs('EPSG:4326','+proj=tmerc +lat_0=40.975 +lon_0=37.895 +k=1 +ellps=WGS84 +units=m',always_xy=True)
p=pq.read_table('../data/place.parquet').to_pylist()
pat=re.compile(sys.argv[1],re.I)
for r in p:
    n=(r['names'] or {}).get('primary') or ''
    ad=' '.join((a.get('freeform') or '') for a in (r['addresses'] or []))
    if pat.search(n) or (len(sys.argv)>2 and re.search(sys.argv[2],ad,re.I)):
        g=wkb.loads(r['geometry']); x,y=tr.transform(g.x,g.y); print(f'{n[:60]:60} x={x:.0f} y={y:.0f} {ad[:80]} c={r["confidence"]:.2f}')
