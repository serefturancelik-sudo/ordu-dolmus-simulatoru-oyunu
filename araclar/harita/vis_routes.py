from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sys
from matplotlib.collections import LineCollection
G=pickle.load(open(DD+'graph2.pkl','rb')); R=pickle.load(open(DD+'routes.pkl','rb'))
x0,y0,x1,y1=map(float,sys.argv[1:5]); out=sys.argv[5]; sel=sys.argv[6].split(',')
f,ax=plt.subplots(figsize=(15,15*(y1-y0)/(x1-x0)),dpi=100); ax.add_collection(LineCollection([e['p'] for e in G['E']],colors='#c9c5bd',linewidths=.8))
for n,k in enumerate(sel):
    r=R[k]
    for q,y in enumerate(r['ys'][:1] if len(sel)>1 else r['ys']):
        P=y['P']+np.array([n*5,-n*5]); ax.plot(P[:,0],P[:,1],color=r['renk'],lw=2.4,alpha=.85,ls='-' if q==0 else '--',label=k if q==0 else None)
        D=np.r_[0,np.cumsum(np.hypot(*np.diff(y['P'],axis=0).T))]
        for i,(nm,s) in enumerate(y['S']):
            px,py=np.interp(s,D,P[:,0]),np.interp(s,D,P[:,1]); ax.plot(px,py,'o',color='k',ms=3)
            if len(sel)==1 and q==0: ax.annotate(f'{i+1} {nm}',(px,py),fontsize=7)
ax.set_xlim(x0,x1);ax.set_ylim(y0,y1);ax.set_aspect('equal');ax.legend(); plt.tight_layout(); plt.savefig(DD+out)
