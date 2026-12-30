import sys; from common import *
from PIL import Image, ImageDraw
R=pickle.load(open(DD+'mesh.pkl','rb')); x0,y0,x1,y1,S=map(float,sys.argv[1:6]); tri=len(sys.argv)>7
W,H=int((x1-x0)*S),int((y1-y0)*S); im=Image.new('RGB',(W,H),(214,208,196)); d=ImageDraw.Draw(im); P=lambda a:[((x-x0)*S,(y1-y)*S) for x,y in a]
col={0:(80,82,88),4:(176,172,166),5:(110,160,90),3:(200,170,150)}
for r in load('building',['class','geometry']):
    g=r['g']
    if g.intersects(shapely.box(x0,y0,x1,y1)):
        for p in shapely.get_parts(g): d.polygon(P(p.exterior.coords),fill=(228,140,110) if r['class']!='school' else (250,190,60),outline=(120,70,60))
for (cx,cy),o in R.items():
    if WX0+cx*256>x1 or WX0+(cx+1)*256<x0 or WY0+cy*256>y1 or WY0+(cy+1)*256<y0: continue
    for ty,rl,V,T_ in o:
        for t in T_: d.polygon(P(V[t]),fill=col[ty],outline=(255,60,60) if tri else None)
im.save(sys.argv[6])
