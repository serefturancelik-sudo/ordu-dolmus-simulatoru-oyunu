# python3 near.py x y r : cevredeki kenarlar
from common import *
import sys
G=pickle.load(open(DD+'graph2.pkl','rb')); E=G['E']
x,y,r=map(float,sys.argv[1:4]); L=np.array([shapely.LineString(e['p']) for e in E],dtype=object); t=shapely.STRtree(L); p=shapely.Point(x,y)
for i in sorted(t.query(p,predicate='dwithin',distance=r),key=lambda i:L[i].distance(p)):
    e=E[i]; print(i,e['cls'],e['name'],'ow' if e['ow'] else '','link' if e['link'] else '','BR' if e['bridge'] else '','TN' if e['tunnel'] else '',f"{L[i].distance(p):.0f}m  ({e['p'][0][0]:.0f},{e['p'][0][1]:.0f})->({e['p'][-1][0]:.0f},{e['p'][-1][1]:.0f}) hw {e['hw']}")
