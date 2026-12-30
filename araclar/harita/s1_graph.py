# yol agini baglanti noktalarindan bol, cizge olustur
from common import *
import collections, re
A,R=region(); shapely.prepare(R)
con={r['id']:(r['g'].x,r['g'].y) for r in load('connector',['id','geometry'])}
seg=load('segment')
nodes={}; NX=[]; edges=[]
def nid(x,y):
    k=(round(x*5),round(y*5))
    if k not in nodes: nodes[k]=len(NX); NX.append((x,y))
    return nodes[k]
def flagspans(s):
    out=[]
    for f in s['road_flags'] or []:
        b=f['between'] or [0,1]
        for v in f['values']: out.append((v,b[0],b[1]))
    return out
skip=0
for s in seg:
    g=s['g']
    if g.length<0.5 or not R.intersects(g): continue
    fl=flagspans(s)
    if any(v=='is_under_construction' for v,_,_ in fl): skip+=1; continue
    P=np.array(g.coords); L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; tot=L[-1]
    cuts={0.0,tot}
    for c in s['connectors'] or []:
        q=con.get(c['connector_id']); 
        if q is None: d=c['at']*tot
        else:
            i=np.argmin((P[:,0]-q[0])**2+(P[:,1]-q[1])**2); d=L[i] if np.hypot(P[i,0]-q[0],P[i,1]-q[1])<1.5 else c['at']*tot
        cuts.add(float(d))
    for v,a,b in fl:
        if v in('is_bridge','is_tunnel'): cuts.add(a*tot); cuts.add(b*tot)
    cs=sorted(cuts); cc=[cs[0]]
    for c in cs[1:]:
        if c-cc[-1]>0.6: cc.append(c)
    if len(cc)>1 and tot-cc[-1]>1e-6: cc[-1]=tot
    ow=0
    for r in s['access_restrictions'] or []:
        w=r.get('when') or {}
        if r['access_type']=='denied' and w.get('heading')=='backward': ow=1
        if r['access_type']=='denied' and w.get('heading')=='forward': ow=-1
    lv=0
    for r in s['level_rules'] or []:
        if r['between'] is None: lv=r['value']
    sp=None
    for r in s['speed_limits'] or []:
        if r.get('max_speed'): sp=r['max_speed']['value']
    nm=s['name']; rules=(s['names'] or {}).get('rules') or [] if s['names'] else []
    for a,b in zip(cc[:-1],cc[1:]):
        if b-a<0.5: continue
        m=(L>a+0.05)&(L<b-0.05)
        ip=lambda d:(np.interp(d,L,P[:,0]),np.interp(d,L,P[:,1]))
        pts=[ip(a)]+[tuple(p) for p in P[m]]+[ip(b)]
        mid=(a+b)/2/tot
        br=any(v=='is_bridge' and x<=mid<=y for v,x,y in fl); tn=any(v=='is_tunnel' and x<=mid<=y for v,x,y in fl); lk=any(v=='is_link' and x<=mid<=y for v,x,y in fl)
        n2=nm
        for ru in rules:
            if ru['variant']=='common' and ru['language'] in(None,'tr') and ru['between'] and ru['between'][0]<=mid<=ru['between'][1]: n2=ru['value']
        if ow==-1: pts=pts[::-1]
        a_,b_=nid(*pts[0]),nid(*pts[-1])
        if a_==b_ and len(pts)<4: continue
        edges.append(dict(a=a_,b=b_,cls=s['class'],link=lk,bridge=br,tunnel=tn,ow=1 if ow else 0,lv=lv,name=n2,sp=sp,surf=[x['value'] for x in (s['road_surface'] or [])][:1],pts=np.array(pts)))
pickle.dump((np.array(NX),edges),open(DD+'graph1.pkl','wb'))
print('dugum',len(NX),'kenar',len(edges),'atlanan',skip)
print(collections.Counter(e['cls'] for e in edges))
print('uzunluk km',sum(np.hypot(*np.diff(e['pts'],axis=0).T).sum() for e in edges)/1000,'oneway',sum(e['ow'] for e in edges),'kopru',sum(e['bridge'] for e in edges),'tunel',sum(e['tunnel'] for e in edges))
# bagli bilesen
import scipy.sparse as sp_, scipy.sparse.csgraph as cg
n=len(NX); M=sp_.coo_matrix((np.ones(len(edges)),([e['a'] for e in edges],[e['b'] for e in edges])),(n,n)); k,l=cg.connected_components(M,False); print('bilesen',k,np.sort(np.bincount(l))[-6:])
