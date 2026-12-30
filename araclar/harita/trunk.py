from common import *
import collections
G=pickle.load(open(DD+'graph2.pkl','rb')); E=G['E']; NX=G['NX']
# trunk zinciri: x araligina gore isim ve yon
rows=[]
for i,e in enumerate(E):
    if e['cls']=='trunk' and not e['link']:
        p=e['p']; rows.append((p[0][0],i,e['name'],bool(e['ow']),e['bridge'],e['tunnel'],p[0].round(),p[-1].round()))
rows.sort(key=lambda r:r[0])
for r in rows:
    if r[0]>5200 or r[0]<-1700: print(r[1],r[2],'TEK' if r[3] else 'CIFT','BR' if r[4] else '','TN' if r[5] else '',r[6],r[7])
