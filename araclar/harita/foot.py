from common import *
import sys,math
B=pickle.load(open(DD+'build.pkl','rb')); g=np.array([b['g'] for b in B],dtype=object); t=shapely.STRtree(g)
C=dict(ulucami=(122,604),altinordu_oo=(-353,909),hst_oo=(-221,825),ordu_lisesi=(-191,894),ataturk_mtal=(-306,824),altinfindik=(-103,857),altinordu_io=(-105,904),yalicamii=(-1339,1201),bbb=(-1213,1150),tel_alt=(-865,1110),tel_ust=(-3131,1621),adliye=(2027,16),stadyum=(2437,788),rks=(2391,936),medical=(870,373),migros=(355,410),otogar=(727,-1747),eah=(-1609,150),devlet=(-520,-470),univ=(6190,137),sehirh=(6195,-412),valilik=(595,72),emniyet=(841,230),ptt=(334,472),eski_oto=(-150,485),taskilise=(-1671,1883),hampton=(1624,937),oksm=(881,927))
lo=dict(ortacami=(40.98443,37.87846),novada=(40.98409,37.88231),taskil2=(40.99196,37.87519))
for k,(a,b) in lo.items(): x,y=tr.transform(b,a); C[k]=(x,y)
for k,(x,y) in C.items():
    p=shapely.Point(x,y); ids=sorted(t.query(p,predicate='dwithin',distance=45),key=lambda i:g[i].distance(p))[:3]
    for i in ids:
        b=B[i]; r=shapely.oriented_envelope(g[i]); c=shapely.get_coordinates(r)[:4]; e1=c[1]-c[0];e2=c[2]-c[1]; l1,l2=np.hypot(*e1),np.hypot(*e2); v=e1 if l1>l2 else e2
        print(f"{k:12} #{i} uzak {g[i].distance(p):.0f} t{b['t']} f{b['f']} nf{b['nf']} alan {g[i].area:.0f} kutu {max(l1,l2):.1f}x{min(l1,l2):.1f} aci {math.degrees(math.atan2(v[1],v[0]))%180:.1f} merkez ({g[i].centroid.x:.0f},{g[i].centroid.y:.0f}) {b['name']} n{len(g[i].exterior.coords)-1}")
