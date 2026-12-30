# Kaplama dizisi: A (renk 512), N (nx,ny,puruz 256), M (cam, boya, ao 256)
import numpy as np, scipy.ndimage as nd, math, random, os, time, multiprocessing as mp
from PIL import Image, ImageDraw, ImageFilter
OUT=(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../data/'); S=1024; F=512; NC=8; NR=5
def fbm(seed,scale=6,oct=5,pers=.55,n=S,aniso=(1,1)):
    r=np.random.default_rng(seed); o=np.zeros((n,n),'f4'); a=1;t=0
    for k in range(oct):
        fx=max(1,int(scale*2**k*aniso[0])); fy=max(1,int(scale*2**k*aniso[1])); g=r.random((fy,fx),'f4'); g=np.pad(g,((2,3),(2,3)),mode='wrap')
        y=(np.arange(n)+.5)/n*fy+1.5; x=(np.arange(n)+.5)/n*fx+1.5; z=nd.map_coordinates(g,np.meshgrid(y,x,indexing='ij'),order=1 if k>2 else 2,mode='nearest'); o+=a*z; t+=a; a*=pers
    o/=t; return (o-o.mean())/(o.std()+1e-6)
def white(seed,s=0.7,n=S): r=np.random.default_rng(seed); w=nd.gaussian_filter(r.standard_normal((n,n)).astype('f4'),s,mode='wrap'); return w/w.std()
class C:
    def __init__(s,w,h,col=(1,1,1),tint=1,rough=.9,hgt=0):
        s.w,s.h=w,h; s.rgb=np.ones((S,S,3),'f4')*np.array(col,'f4'); s.t=np.full((S,S),float(tint),'f4'); s.r=np.full((S,S),float(rough),'f4'); s.z=np.full((S,S),float(hgt),'f4'); s.g=np.zeros((S,S),'f4')
    def px(s,x,y): return x/s.w*S,(1-y/s.h)*S
    def mask(s,fn): im=Image.new('L',(S,S),0); fn(ImageDraw.Draw(im)); return np.asarray(im,'f4')/255
    def put(s,m,col=None,t=None,r=None,z=None,g=None,dz=None):
        mm=m[...,None]
        if col is not None: s.rgb=s.rgb*(1-mm)+np.array(col,'f4')*mm
        for k,v in(('t',t),('r',r),('z',z),('g',g)):
            if v is not None: setattr(s,k,getattr(s,k)*(1-m)+v*m)
        if dz is not None: s.z=s.z+dz*m
    def rect(s,x0,y0,x1,y1,rad=0,**k):
        a=s.px(x0,y1);b=s.px(x1,y0); q=(a[0],a[1],b[0]-1,b[1]-1); m=s.mask(lambda d:d.rounded_rectangle(q,rad/s.w*S,fill=255) if rad else d.rectangle(q,fill=255)); s.put(m,**k); return m
    def poly(s,P,**k): m=s.mask(lambda d:d.polygon([s.px(*p) for p in P],fill=255)); s.put(m,**k); return m
    def circ(s,x,y,r,**k): a=s.px(x-r,y+r);b=s.px(x+r,y-r); m=s.mask(lambda d:d.ellipse((*a,*b),fill=255)); s.put(m,**k); return m
    def line(s,P,wd,**k): m=s.mask(lambda d:d.line([s.px(*p) for p in P],fill=255,width=max(1,int(wd/s.w*S)),joint='curve')); s.put(m,**k); return m
    def shade(s,m,a): s.rgb*=(1+a*m)[...,None]
    def done(s,ns=1.0,aoS=6,aoK=1.0):
        d=lambda a: a.reshape(F,2,F,2,*a.shape[2:]).mean((1,3))
        z=nd.gaussian_filter(s.z,1.0,mode='wrap'); px=s.w/S; py=s.h/S
        gx=(np.roll(z,-1,1)-np.roll(z,1,1))/(2*px)*ns; gy=(np.roll(z,-1,0)-np.roll(z,1,0))/(2*py)*ns   # gy: asagi dogru
        l=np.sqrt(gx*gx+gy*gy+1); nx=-gx/l; ny=gy/l
        ao=np.clip(1-aoK*np.maximum(0,nd.gaussian_filter(s.z,aoS*3,mode='wrap')-s.z)/(px*aoS*6),.45,1)
        rgb=np.clip(s.rgb,0,1)
        A=d(rgb); q=lambda a: a.reshape(F//2,4,F//2,4).mean((1,3))
        return A,np.stack([q(nx)*.5+.5,q(ny)*.5+.5,q(np.clip(s.r,0,1))],-1),np.stack([q(s.g),q(s.t),q(ao)],-1)
def grain(c,seed,a=.03,b=.05,sc=5): c.rgb*=(1+a*white(seed)+b*fbm(seed+1,sc))[...,None]
# ---------------- zemin
def asfalt(seed,old):
    c=C(5,5,(.300,.300,.305),0,.88); n=white(seed,.8); f=fbm(seed+1,4); st=(white(seed+2,1.1)>1.7).astype('f4'); st=nd.gaussian_filter(st,.6)
    c.rgb*=(1+.10*n+.07*f)[...,None]; c.rgb+=st[...,None]*.10; c.z+=.0018*n+.002*st
    big=fbm(seed+3,2,3); c.rgb*=(1+.06*big)[...,None]
    r=random.Random(seed)
    if old:
        for k in range(7):
            x,y=r.random()*5,r.random()*5; a=r.random()*6.28; P=[(x,y)]
            for i in range(r.randint(10,26)): a+=r.gauss(0,.45); x+=math.cos(a)*.13; y+=math.sin(a)*.13; P.append((x,y))
            for ox in(-5,0,5):
                for oy in(-5,0,5): c.line([(p[0]+ox,p[1]+oy) for p in P],r.choice([.008,.012,.03]),col=(.18,.18,.185),r=.75,dz=-.004)
        for k in range(3):
            x,y,w,h=r.random()*4,r.random()*4,.5+r.random()*1.2,.5+r.random()*1.3; m=c.rect(x,y,min(4.95,x+w),min(4.95,y+h),r=.85,dz=.002); c.shade(m,-.18 if r.random()<.6 else .14)
    return c.done(1.6)
def beton():
    c=C(5,5,(.56,.55,.52),0,.86); grain(c,11,.035,.06); f=fbm(17,3); c.rgb*=(1-.05*np.maximum(f,0))[...,None]; c.z+=.001*white(12); 
    br=nd.gaussian_filter1d(np.random.default_rng(5).standard_normal((S,S)).astype('f4'),30,axis=1,mode='wrap'); br/=br.std(); c.z+=.0012*br; c.rgb*=(1+.03*br)[...,None]
    c.rect(0,0,5,.03,col=(.25,.25,.24),dz=-.01); c.rect(2.48,0,2.51,5,col=(.3,.3,.29),dz=-.008); return c.done(1.6)
def parke(a,b,seed):
    c=C(2,2,a,0,.85); r=random.Random(seed); n=10; w=2/n; h=.1
    for j in range(20):
        for i in range(n):
            x=(i+(.5 if j%2 else 0))*w; k=1+r.gauss(0,.07); col=np.array(b if (j//2+i)%5==0 else a)*k
            for ox in(0,-2): c.rect(x+ox+.004,j*h+.004,x+ox+w-.004,j*h+h-.004,.008,col=tuple(col),z=.006+r.random()*.001)
    grain(c,seed,.05,.06); return c.done(1.2)
def kaldirim():
    c=C(2,2,(.40,.39,.37),0,.88); r=random.Random(3)
    for j in range(5):
        for i in range(5):
            k=1+r.gauss(0,.045); b=np.array((.60,.585,.55))*k; c.rect(i*.4+.004,j*.4+.004,i*.4+.396,j*.4+.396,.004,col=tuple(b),z=.006)
            for q in range(4): 
                m=c.rect(i*.4+.02+q*.09,j*.4+.02,i*.4+.10+q*.09-.012,j*.4+.38,.006,dz=.003); c.shade(m,.05)
    grain(c,31,.04,.07); return c.done(1.0)
def cim(seed,cA,cB):
    c=C(3,3,cA,0,.95); f=fbm(seed,8,5); w=white(seed+1,.9); g=nd.gaussian_filter(np.random.default_rng(seed).standard_normal((S,S)).astype('f4'),(3.2,.8),mode='wrap'); g/=g.std()
    k=np.clip(.5+.25*f+.18*g,0,1)[...,None]; c.rgb=np.array(cA,'f4')*(1-k)+np.array(cB,'f4')*k; c.rgb*=(1+.10*w+.10*g)[...,None]; c.z+=.01*g+.006*f; return c.done(.8)
def toprak():
    c=C(3,3,(.36,.29,.21),0,.95); f=fbm(41,6); w=white(42,1.2); st=nd.gaussian_filter((white(43,2.5)>1.5).astype('f4'),1); c.rgb*=(1+.10*f+.09*w)[...,None]; c.rgb+=st[...,None]*np.array((.13,.13,.12)); c.z+=.006*f+.012*st+.003*w; return c.done(1)
def kum():
    c=C(3,3,(.50,.455,.38),0,.95); f=fbm(51,4); w=white(52,1.0); p=nd.gaussian_filter((white(53,4)>1.2).astype('f4'),1.5); q=white(54,5)
    c.rgb*=(1+.08*w+.05*f)[...,None]; c.rgb=c.rgb*(1-p[...,None])+p[...,None]*(np.array((.42,.41,.40))*(1+.18*q)[...,None]); c.z+=.012*p+.004*f; return c.done(1)
def voronoi(seed,n,jit=1.0):
    r=np.random.default_rng(seed); g=int(math.sqrt(n)); P=np.stack(np.meshgrid(np.arange(g),np.arange(g)),-1).reshape(-1,2)+.5+(r.random((g*g,2))-.5)*jit; P=P/g
    Q=np.concatenate([P+np.array((a,b)) for a in(-1,0,1) for b in(-1,0,1)]); from scipy.spatial import cKDTree
    y,x=np.mgrid[0:S,0:S]; X=np.stack([(x+.5)/S,(y+.5)/S],-1).reshape(-1,2); d,i=cKDTree(Q).query(X,k=2,workers=1); return (d[:,1]-d[:,0]).reshape(S,S)*g,(i[:,0]%len(P)).reshape(S,S),d[:,0].reshape(S,S)*g
def tas(seed,n,base,w,mort,jz,var=.16):
    e,i,d=voronoi(seed,n); r=np.random.default_rng(seed); k=1+var*r.standard_normal(i.max()+1); hue=r.standard_normal((i.max()+1,3))*.009
    m=np.clip((e-.05)/.07,0,1); c=C(w,w,mort,0,.92); col=np.clip(np.array(base,'f4')*k[i][...,None]+hue[i],0,1); f=fbm(seed+3,10); col*=(1+.10*f+.05*white(seed))[...,None]; c.rgb=c.rgb*(1-m[...,None])+col*m[...,None]
    c.z=jz*np.clip(e*2.2,0,1)**.5*(.8+.3*r.random(i.max()+1)[i])+.006*f; return c.done(1)
def siva(seed,g=.02):
    c=C(3.2,3,(.90,.90,.90),1,.93); f=fbm(seed,3); v=fbm(seed+5,5,4,aniso=(2.2,.3)); c.rgb*=(1+g*white(seed+1)+.022*f-.03*np.maximum(v,0))[...,None]; c.z+=.0012*white(seed+2,1.5); return c
def blok():
    c=C(3.2,3,(.60,.58,.53),0,.8); r=random.Random(9)
    for j in range(8):
        h=3/8; n=4
        for i in range(n+1):
            x=(i-(.5 if j%2 else 0))*.8; k=1+r.gauss(0,.035)
            c.rect(x+.004,j*h+.004,x+.796,j*h+h-.004,.004,col=tuple(np.array((.84,.815,.76))*k),z=.01)
    grain(c,91,.02,.035); return c.done(1)
def kiremit():
    c=C(2.4,2.4,(.55,.24,.16),0,.85); y,x=np.mgrid[0:S,0:S]; n=12; m=8
    ph=(x/S*n)%1; row=(y/S*m); rr=row%1; ri=row.astype(int)%m; ci=((x/S*n).astype(int))%n; r=np.random.default_rng(4); k=1+.13*r.standard_normal((m,n))
    z=.035*np.sin(ph*math.pi)**.8+.03*rr; c.z=z.astype('f4'); col=np.array((.66,.36,.27),'f4')*k[ri,ci][...,None]*(.60+.45*np.sin(ph*math.pi)[...,None]**.7)*(1-.35*np.clip(1-rr*7,0,1))[...,None]; f=fbm(5,4); col=col*(1+.10*f)[...,None]; col=col*(1-.18*np.clip(f-.5,0,1))[...,None]; c.rgb=col.astype('f4'); return c.done(.9)
def teras():
    c=C(5,5,(.46,.455,.44),0,.9); f=fbm(61,3); c.rgb*=(1+.09*f+.04*white(62))[...,None]; 
    for k in range(5): c.rect(0,k,5,k+.03,col=(.36,.36,.355),dz=.004)
    p=np.clip(fbm(63,2)-.9,0,1); c.rgb*=(1-.2*p)[...,None]; return c.done(1)
def trapez():
    c=C(2,2,(.80,.80,.80),1,.45); y,x=np.mgrid[0:S,0:S]; ph=(x/S*8)%1; z=.03*np.clip(np.minimum(ph,1-ph)*5-.4,0,1); c.z=z.astype('f4'); sh=np.where((ph>.08)&(ph<.28),-.18,np.where((ph>.72)&(ph<.92),.10,0)); c.rgb*=(1+sh+.03*fbm(71,3))[...,None]; c.rect(0,0,2,.02,dz=-.01,col=(.4,.4,.4)); return c.done(1)
def ahsap(horizontal=True):
    c=C(3.2,3,(.80,.80,.80),1,.8); r=random.Random(8); n=16
    for j in range(n):
        k=1+r.gauss(0,.05); m=c.rect(0,j*3/n,3.2,(j+1)*3/n,z=.0); c.shade(m,k-1); y0=j*3/n; 
    y,x=np.mgrid[0:S,0:S]; rr=((S-1-y)/S*n)%1; c.z=(.02*(1-rr)).astype('f4'); c.rgb*=(1-.45*np.clip(1-(1-rr)*12,0,1)-.12*np.clip(1-rr*5,0,1))[...,None]
    g=nd.gaussian_filter(np.random.default_rng(3).standard_normal((S,S)).astype('f4'),(.8,40),mode='wrap'); g/=g.std(); c.rgb*=(1+.05*g)[...,None]; return c.done(1)
# ---------------- cepheler (modul 3.2 x 3.0)
FR=(.93,.93,.92)
def cam(c,x0,y0,x1,y1,seed,perde=None,fr=FR,fw=.05,bolme=None,yat=None,koyu=(.13,.16,.19)):
    c.rect(x0-.03,y0-.03,x1+.03,y1+.03,z=-.10,col=(.62,.62,.62),t=.6)
    c.rect(x0,y0,x1,y1,col=fr,t=0,r=.4,z=-.08,g=0)
    xs=[x0]+[x0+(x1-x0)*b for b in(bolme or [])]+[x1]; r=random.Random(seed)
    for i in range(len(xs)-1):
        a,b=xs[i]+fw,xs[i+1]-fw; ys=[y0]+[y0+(y1-y0)*q for q in(yat or [])]+[y1]
        for j in range(len(ys)-1):
            d,e=ys[j]+fw,ys[j+1]-fw; c.rect(a,d,b,e,col=koyu,t=0,r=.06,z=-.10,g=1)
            if perde=='tul':
                w=b-a; m=c.mask(lambda dd:dd.rectangle((*c.px(a,e),*c.px(b,d)),fill=255)); y,x=np.mgrid[0:S,0:S]; pl=.5+.5*np.sin(x/S*c.w*70+r.random()*6); c.rgb=c.rgb*(1-m[...,None]*.80)+m[...,None]*.80*(np.array((.74,.735,.71),'f4')*(.72+.28*pl)[...,None])
            elif perde=='yan':
                w=(b-a)*.33
                for u,v in((a,a+w),(b-w,b)): m=c.rect(u,d,v,e,col=(.66,.55,.42)); 
            elif perde=='stor': c.rect(a,d+(e-d)*.45,b,e,col=(.70,.69,.64))
    c.rect(x0-.10,y0-.09,x1+.10,y0-.02,col=(.86,.86,.85),t=.35,z=.05); m=c.rect(x0-.06,y0-.40,x1+.06,y0-.09); c.shade(m*np.clip(fbm(seed+9,8,3,aniso=(3,.3))*.5+.4,0,1),-.07)
def w1(): c=siva(101); cam(c,.75,.92,2.45,2.42,1,'tul',bolme=[.5]); return c.done()
def w2(): c=siva(102); cam(c,.40,.92,2.80,2.42,2,'yan',bolme=[.3,.7]); return c.done()
def korkuluk(c,x0,x1,y0,y1,col=(.25,.25,.27)):
    c.rect(x0,y1-.05,x1,y1,col=col,t=0,z=.02,r=.4,g=0); c.rect(x0,y0,x1,y0+.04,col=col,t=0,z=.02,g=0)
    n=int((x1-x0)/.12)
    for i in range(n+1): x=x0+(x1-x0)*i/n; c.rect(x-.009,y0,x+.009,y1,col=col,t=0,z=.02,g=0)
def w3(): 
    c=siva(103); cam(c,.35,.12,1.25,2.38,3,'tul',yat=[.30]); cam(c,1.35,.92,2.85,2.38,4,'yan',bolme=[.5]); return c.done()
def w4():
    c=siva(104); fr=(.36,.22,.13)
    cam(c,1.02,.75,2.18,2.45,5,'tul',fr=fr,bolme=[.5],yat=[.62],fw=.045)
    for a,b in((.42,.98),(2.22,2.78)):
        c.rect(a,.75,b,2.45,col=(.33,.21,.13),t=0,r=.7,z=.03)
        for k in range(15): m=c.rect(a+.06,.82+k*.107,b-.06,.88+k*.107,dz=.012); c.shade(m,.22)
    c.rect(.92,2.47,2.28,2.62,col=(.88,.87,.84),t=.2,z=.06); return c.done()
def w5():
    c=siva(105); cam(c,.45,1.45,1.15,2.35,6,'stor'); cam(c,1.75,1.15,2.75,2.35,7,'tul',bolme=[.5])
    c.rect(.35,.45,1.20,1.02,.03,col=(.88,.88,.86),t=0,z=.16,r=.6); c.circ(.70,.735,.22,col=(.30,.30,.31)); 
    for k in range(5): c.circ(.70,.735,.20-k*.04,col=(.24,.24,.25) if k%2 else (.52,.52,.52))
    c.line([(1.2,.6),(1.32,.6),(1.32,2.9)],.03,col=(.8,.8,.78),t=0,z=.02); return c.done()
def w6(): c=siva(106); c.line([(2.75,0),(2.75,3)],.10,col=(.80,.80,.79),t=.1,z=.08,r=.5); cam(c,1.25,1.1,1.85,2.2,8,None); return c.done()
def w7():
    c=siva(107); c.rect(.12,.0,3.08,.98,col=(.78,.78,.78),t=.9,z=.04); cam(c,.15,1.02,3.05,2.62,9,'tul',bolme=[.25,.5,.75],fw=.035,fr=(.90,.90,.90)); return c.done()
def w8(): 
    c=C(3.2,3,(.80,.80,.80),1,.6); grain(c,108,.015,.02); cam(c,.0,1.0,3.2,2.55,10,'stor',bolme=[.25,.5,.75],fw=.03,fr=(.22,.23,.25)); c.rect(0,.96,3.2,1.0,col=(.3,.3,.3),t=0,z=.03); return c.done()
def curtain():
    c=C(3.2,3,(.12,.17,.21),0,.05); c.g[:]=1; y,x=np.mgrid[0:S,0:S]; c.rgb*=(1+.10*fbm(109,3))[...,None]
    c.rect(0,.0,3.2,.75,col=(.10,.13,.16),g=.55,r=.12)
    for k in range(3): c.rect(k*1.0667-.03,0,k*1.0667+.03,3,col=(.42,.44,.46),g=0,r=.3,z=.03)
    c.rect(3.17,0,3.2,3,col=(.42,.44,.46),g=0,r=.3,z=.03)
    for h in(0,.75,2.95): c.rect(0,h,3.2,h+.05,col=(.42,.44,.46),g=0,r=.3,z=.03)
    c.rect(.15,2.35,3.0,2.45,col=(.55,.55,.5)); return c.done()
def okul():
    c=siva(110); c.rect(0,0,3.2,.92,col=(.98,.98,.98),t=1,z=.03); cam(c,.18,.98,3.02,2.62,11,'stor',bolme=[.25,.5,.75],yat=[.68],fw=.035); c.rect(0,2.80,3.2,3,col=(.98,.98,.98),t=.35,z=.05); return c.done()
def camiw():
    c=C(3.2,3,(.86,.83,.77),0,.7); r=random.Random(6)
    for j in range(6): 
        for i in range(5): x=(i-(.5 if j%2 else 0))*.8; c.rect(x+.004,j*.5+.004,x+.796,j*.5+.496,col=tuple(np.array((.87,.845,.785))*(1+r.gauss(0,.02))),z=.006)
    def ark(x,w,y0,y1,**k):
        P=[(x-w,y0),(x-w,y1)]+[(x-w*math.cos(a),y1+w*1.18*math.sin(a)) for a in np.linspace(0,math.pi,24)]+[(x+w,y0)]; return c.poly(P,**k)
    ark(1.6,.82,.25,1.75,col=(.93,.91,.86),z=.04); ark(1.6,.66,.32,1.75,col=(.10,.13,.16),z=-.10,g=1,r=.08)
    for a in np.arange(.4,2.7,.24): c.rect(.94,a,2.26,a+.025,col=(.80,.78,.72),g=0,z=-.07) if a<1.8 else None
    for x in np.arange(1.0,2.3,.2): c.rect(x-.012,.32,x+.012,1.8,col=(.80,.78,.72),g=0,z=-.07)
    grain(c,112,.015,.02); return c.done()
def hastane(): c=C(3.2,3,(.90,.90,.90),1,.5); c.rect(0,0,3.2,.02,col=(.6,.6,.6),z=-.01); c.rect(1.59,0,1.61,3,col=(.65,.65,.65),z=-.01); cam(c,.25,.95,2.95,2.35,13,'stor',bolme=[.5],fr=(.30,.32,.35)); return c.done()
# ---------------- dukkan (modul 4.0 x 3.6)
def dukkan(seed,tip):
    c=C(4,3.6,(.72,.72,.72),.6,.6); r=random.Random(seed); fr={'market':(.75,.76,.78),'kafe':(.20,.17,.15),'eczane':(.93,.93,.93),'giyim':(.12,.12,.13)}[tip]
    c.rect(0,0,4,.32,col=(.42,.41,.40),t=0,z=.03); x0,x1,y0,y1=.12,3.88,.32,2.72; c.rect(x0,y0,x1,y1,col=fr,t=0,r=.35,z=-.12)
    W=[(.18,1.38),(1.44,2.50),(2.56,3.82)]
    bg={'market':(.62,.60,.52),'kafe':(.46,.33,.21),'eczane':(.70,.74,.72),'giyim':(.52,.50,.48)}[tip]
    for a,b in W:
        lo=.38 if not(a>1.4 and a<1.5) else .05
        c.rect(a,lo,b,2.66,col=bg,t=0,r=.05,z=-.14,g=1); m=c.rect(a,2.35,b,2.66,g=1); c.shade(m,.45); m=c.rect(a,lo,b,lo+.35); c.shade(m,-.4)
        if tip in('market','eczane'):
            for k in range(5):
                yy=.55+k*.36; c.rect(a+.05,yy,b-.05,yy+.03,col=(.80,.80,.78),g=1); x=a+.08
                while x<b-.14:
                    w=.05+r.random()*.09; h=.10+r.random()*.18; pal=[(.75,.15,.12),(.85,.65,.12),(.12,.40,.22),(.15,.28,.60),(.88,.86,.80),(.65,.32,.10),(.55,.12,.35)] if tip=='market' else [(.85,.9,.88),(.3,.6,.5),(.4,.55,.75),(.9,.6,.4)]
                    c.rect(x,yy+.03,x+w,yy+.03+h,col=r.choice(pal),g=1); x+=w+.015
        elif tip=='giyim':
            for k in range(2):
                x=a+.32+k*.52
                if x>b-.2: continue
                col=r.choice([(.60,.14,.16),(.15,.22,.42),(.80,.76,.68),(.10,.10,.11),(.30,.42,.30)]); c.poly([(x-.16,1.05),(x-.17,1.72),(x-.08,1.80),(x+.08,1.80),(x+.17,1.72),(x+.16,1.05)],col=col,g=1); c.rect(x-.13,.42,x+.13,1.06,col=tuple(np.array(col)*.6+.05),g=1); c.circ(x,1.93,.085,col=(.80,.70,.60),g=1)
        else:
            for k in range(2): x=a+.25+k*.6; c.rect(x,.95,x+.4,1.0,col=(.25,.15,.08),g=1) if x+.4<b else None; c.circ(x+.2,2.15,.09,col=(1,.86,.55),g=1); c.line([(x+.2,2.2),(x+.2,2.66)],.012,col=(.1,.1,.1),g=1)
            c.rect(a+.05,1.15,b-.05,1.75,col=(.35,.24,.15),g=1)
            for k in range(4): c.rect(a+.12+k*.27,1.22,a+.30+k*.27,1.42,col=r.choice([(.80,.58,.30),(.70,.42,.18),(.86,.75,.55)]),g=1)
    c.rect(2.38,.9,2.42,1.5,col=(.85,.85,.85),g=0,r=.2,z=-.05); c.rect(0,2.76,4,3.5,col=(.80,.80,.80),t=1,z=.05,r=.5); grain(c,seed,.012,.02); return c.done()
def kepenk():
    c=C(4,3.6,(.72,.72,.72),.6,.7); c.rect(0,0,4,.15,col=(.42,.41,.40),t=0,z=.03); c.rect(.15,.12,3.85,2.78,col=(.62,.63,.63),t=.25,r=.45,z=-.06)
    y,x=np.mgrid[0:S,0:S]; ph=((S-1-y)/S*3.6/.09)%1; m=c.rect(.2,.12,3.8,2.74); c.z+=(m*.012*np.sin(ph*math.pi)).astype('f4'); c.rgb*=(1-m*.28*np.clip(1-ph*4,0,1))[...,None]; c.rect(1.85,.14,2.15,.24,col=(.3,.3,.3),t=0); grain(c,120,.02,.05); return c.done()
def giris():
    c=siva(121); c.w,c.h=4,3.6; c.rect(0,0,4,.5,col=(.45,.44,.43),t=0,z=.03); c.rect(1.05,0,2.95,2.75,col=(.50,.47,.44),t=0,z=.05)
    c.rect(1.2,.05,2.8,2.6,col=(.22,.17,.13),t=0,r=.4,z=-.15)
    for a,b in((1.28,1.96),(2.04,2.72)): c.rect(a,.55,b,1.95,col=(.30,.28,.22),g=1,r=.08); c.rect(a,.12,b,.48,col=(.28,.21,.16))
    for k in range(5): c.line([(1.28+k*.17,.55),(1.28+k*.17,1.95)],.015,col=(.15,.12,.1),g=0); c.line([(2.04+k*.17,.55),(2.04+k*.17,1.95)],.015,col=(.15,.12,.1),g=0)
    c.rect(1.28,2.05,2.72,2.5,col=(.55,.48,.34),g=1); c.rect(3.12,1.2,3.34,1.75,col=(.75,.75,.77),t=0,r=.3,z=.03)
    for k in range(6): c.rect(3.16,1.27+k*.075,3.30,1.31+k*.075,col=(.95,.92,.75)); 
    return c.done()
def sanayi():
    c=C(4,3.6,(.80,.80,.80),1,.5); y,x=np.mgrid[0:S,0:S]; ph=(x/S*16)%1; c.z=(.02*(np.abs(ph-.5)>.25)).astype('f4'); c.rgb*=(1-.10*(np.abs(ph-.5)<.25))[...,None]; cam(c,.3,2.3,3.7,3.2,14,None,bolme=[.2,.4,.6,.8],fr=(.5,.5,.5)); c.rect(0,0,4,.4,col=(.5,.5,.48),t=0,z=.03); grain(c,130,.02,.05); return c.done()
def tribun():
    c=C(2,2,(.62,.62,.60),0,.8); grain(c,140,.03,.05)
    for i in range(4): c.rect(i*.5+.05,.25,i*.5+.45,.95,.05,col=(.42,.20,.62) if i%2==0 else (.86,.86,.88),r=.4,z=.1); c.rect(i*.5+.05,1.25,i*.5+.45,1.95,.05,col=(.42,.20,.62) if i%2 else (.86,.86,.88),r=.4,z=.1)
    return c.done()
def koyev():
    c=siva(150); cam(c,.9,.9,2.3,2.2,15,'tul',fr=(.5,.32,.18),bolme=[.5]); return c.done()
L=[lambda:asfalt(1,0),lambda:asfalt(2,1),beton,lambda:parke((.50,.49,.47),(.52,.27,.22),3),kaldirim,lambda:tas(5,64,(.62,.61,.58),2,(.45,.45,.43),.004,.05),lambda:cim(6,(.21,.26,.12),(.35,.38,.19)),toprak,
   kum,lambda:tas(9,30,(.43,.42,.41),6,(.10,.10,.10),.35,.18),lambda:siva(10).done(),blok,kiremit,teras,trapez,ahsap,
   lambda:tas(16,90,(.55,.50,.43),3.2,(.62,.60,.55),.03,.16),lambda:parke((.55,.50,.44),(.46,.30,.24),17),w1,w2,w3,w4,w5,w6,
   w7,w8,curtain,okul,camiw,hastane,lambda:dukkan(30,'market'),lambda:dukkan(31,'kafe'),
   kepenk,lambda:dukkan(33,'eczane'),lambda:dukkan(34,'giyim'),giris,sanayi,tribun,koyev,lambda:cim(39,(.10,.22,.07),(.16,.31,.10))]
def job(i): return i,L[i]()
if __name__=='__main__':
    t0=time.time(); H=F//2; A=np.zeros((NR*F,NC*F,3),'f4'); N=np.zeros((NR*H,NC*H,3),'f4'); M=np.zeros_like(N)
    with mp.Pool(4) as p:
        for i,(a,n,m) in p.imap_unordered(job,range(len(L))): r,c=divmod(i,NC); A[r*F:r*F+F,c*F:c*F+F]=a; N[r*H:r*H+H,c*H:c*H+H]=n; M[r*H:r*H+H,c*H:c*H+H]=m
    sv=lambda a,n,q,ss: Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(OUT+n,quality=q,subsampling=ss,optimize=True)
    sv(A,'kaplama_a.jpg',80,2); sv(N,'kaplama_n.jpg',84,0); sv(M,'kaplama_m.jpg',86,0)
    Image.fromarray((np.clip(A,0,1)*255).astype('u1')).resize((1536,960),Image.LANCZOS).save('../data/tex.png'); print(len(L),round(time.time()-t0,1),[os.path.getsize(OUT+f) for f in('kaplama_a.jpg','kaplama_n.jpg','kaplama_m.jpg')])
