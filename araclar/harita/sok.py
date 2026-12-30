from common import *
import re,collections,sys
G=pickle.load(open(DD+'graph2.pkl','rb')); E=G['E']
def norm(s):
    s=(s or '').replace('İ','i').replace('I','ı').lower(); 
    for a,b in zip('ıçğöşü','icgosu'): s=s.replace(a,b)
    return re.sub(r'[^a-z0-9 ]',' ',s)
D=collections.defaultdict(list)
for i,e in enumerate(E):
    if e['name']: D[norm(e['name'])].append(i)
for q in sys.argv[1:]:
    for k in D:
        if re.search(q,k):
            P=np.vstack([E[i]['p'] for i in D[k]]); L=sum(np.hypot(*np.diff(E[i]['p'],axis=0).T).sum() for i in D[k])
            if P[:,0].min()>-4000 and P[:,1].min()>-4500: print(f"{q:14}|{k:34}| {len(D[k]):3} kenar {L:6.0f} m  x {P[:,0].min():.0f}..{P[:,0].max():.0f}  y {P[:,1].min():.0f}..{P[:,1].max():.0f} {collections.Counter(E[i]['cls'] for i in D[k]).most_common(2)}")
