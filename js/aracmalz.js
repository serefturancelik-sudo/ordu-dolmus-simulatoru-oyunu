// Araç malzemeleri: kabin içi (önceden hesaplanmış ışık kanalları), dış gövde, camlar, etiketler, ekranlar
import * as THREE from 'three';
import { U, malzeme } from './isik.js';
const v = x => ({ value: x }), V3 = (x, y, z) => new THREE.Vector3(x, y, z);
// oyuncu aracına ait ortak değişkenler
export const AU = { uKabP: v(new THREE.Matrix4()), uKabin: v(0), uAT: v(new THREE.Matrix4()), uCevL: v(V3(.5, .55, .6)), uCevR: v(V3(.5, .55, .6)), uCevF: v(V3(.5, .55, .6)), uSek: v(V3()), uLedI: v(V3()), uLedR: v(V3()), uPanoI: v(V3()), uKapiI: v(V3()), uIcK: v(1), uDurum: v(new Float32Array(40)), uBoya: v([V3(.8, .8, .8), V3(.05, .1, .4), V3(.8, .8, .8)]), uKol: v([V3(.02, .035, .12), V3(.25, .05, .3), V3(.02, .3, .4)]), uKB0: v(V3(-1, .7, -5)), uKB1: v(V3(1, 2.8, 1.5)), uCamY: v(new THREE.Vector2(1.2, 2.24)), uCamO: v(new THREE.Vector2(1.26, 2.34)), uLamY: v(V3(0, 1, 0)), uLamR: v(V3()), uKir: v(.25), uSil: v(new THREE.Vector4(9, 0, 9, 0)), uSilP: v([new THREE.Vector4(), new THREE.Vector4()]), uIslC: v(0) };
const KOD = /* glsl */`
uniform vec3 uCevL,uCevR,uCevF,uSek,uLedI,uLedR,uPanoI,uKapiI,uBoya[3],uKol[3],uKB0,uKB1,uLamY,uLamR; uniform float uIcK,uDurum[40],uKir,uKabin,uIslC; uniform vec2 uCamY,uCamO;
float iF0(float f,float c){ return f+(1.-f)*pow(1.-c,5.); }
// kabin kutusu içinde çözümsel yansıma: camlar, tavan LED'leri, duvarlar
vec3 icYansi(vec3 p, vec3 R, float ro){ vec3 a=(uKB0-p)/R,b=(uKB1-p)/R,m=max(a,b); float t=min(m.x,min(m.y,m.z)); vec3 h=p+R*t; float w=.02+ro*t*.75; vec3 gi=(uCevL+uCevR+uCevF)*.055+uLedI*.30+uLedR*.12; vec3 c;
  if(t==m.x){ float k=smoothstep(uCamY.x-w,uCamY.x+w,h.y)*(1.-smoothstep(uCamY.y-w,uCamY.y+w,h.y)); float d=abs(fract(h.z/1.07)-.5); k*=mix(1.,1.-smoothstep(.44-w*.4,.46+w*.4,d),.8); vec3 o=R.x<0.?uCevL:uCevR; o*=mix(.45,1.15,smoothstep(-.25,.35,R.y)); c=mix(gi*.55,o,k); }
  else if(t==m.z){ float k=smoothstep(uCamO.x-w,uCamO.x+w,h.y)*(1.-smoothstep(uCamO.y-w,uCamO.y+w,h.y)); c=mix(gi*.4,uCevF*mix(.5,1.1,smoothstep(-.2,.3,R.y)),R.z<0.?k:k*.35); }
  else if(R.y>0.){ float x=abs(abs(h.x)-.735); c=gi*.85+uLedI*3.2*(1.-smoothstep(.02,.03+w,x))*.05/(.05+w)+uLedR*2.*(1.-smoothstep(.01,.02+w,abs(abs(h.x)-.655)))*.03/(.03+w); } else c=gi*.22; return c; }
vec2 duz(vec3 p, vec3 n){ vec3 a=abs(n); return a.y>a.x&&a.y>a.z?p.xz:a.x>a.z?p.zy:p.xy; }
`;
const VS = /* glsl */`
attribute vec4 aP,aN,aC,aG0,aG1; uniform mat4 uKabP,uAT; uniform float uKabin,uOl; uniform vec3 uOf; varying vec3 vP,vN,vD,vL,vV; varying vec4 vC,vG,vH; flat varying float vM,vS;
void main(){ vec4 q=vec4(aP.xyz,1.); mat3 nm=mat3(modelMatrix);
#ifdef USE_INSTANCING
 q=instanceMatrix*q; nm=nm*mat3(instanceMatrix);
#endif
 vec4 w=modelMatrix*q, mv=modelViewMatrix*q; vP=w.xyz; vN=normalize(nm*aN.xyz); vV=-(mv.xyz*mat3(viewMatrix)); vD=aP.xyz*uOl+uOf; vL=(uAT*w).xyz; vC=vec4(aC.rgb*aC.rgb,aC.a); vG=aG0*aG0; vH=aG1*aG1; vM=floor(aN.w*127.+.5); vS=aP.w; gl_Position=(uKabin>.5?uKabP:projectionMatrix)*mv; }`;
const FS = KOD + /* glsl */`
varying vec3 vP,vN,vD,vL,vV; varying vec4 vC,vG,vH; flat varying float vM,vS; uniform float uDis;
void main(){ int m=int(vM+.5), s=int(vS+.5); vec3 N=normalize(vN),V=normalize(vV); if(!gl_FrontFacing) N=-N; vec3 a=vC.rgb; float ro=.55,f0=.04,me=0.,dis=uDis,emK=0.; vec3 em=vec3(0.); vec2 q=duz(vD,abs(N)); float uz=length(vV), yk=1.-smoothstep(2.,7.,uz);
  vec4 n1=texture2D(uGurultu,q*7.),n2=texture2D(uGurultu,q*1.3+.37); vec3 T=abs(N.y)>.8?vec3(1.,0.,0.):normalize(cross(vec3(0.,1.,0.),N)),B=cross(N,T); vec2 bu=vec2(0.);
  if(m==0){ ro=.50+.12*n1.r; bu=(n1.gb-.5)*.10; a*=.93+.14*n2.r; if(dis<.5) a=a*1.15+.006; }
  else if(m==1){ vec4 g=texture2D(uGurultu,q*11.); ro=.60; bu=(g.rg-.5)*.32+(n1.gb-.5)*.12; a*=.86+.28*g.b; a=a*1.5+.010; }
  else if(m==2||m==20){ vec2 k=q*vec2(1.,1.)*1.; vec3 c=m==20?a:uKol[0]; if(m==2){ vec2 z=q*8.5; vec2 i=floor(z),f=fract(z)-.5; float h=krm(i+3.); float an=h*6.28; f+=(vec2(krm(i+7.),krm(i+11.))-.5)*.35; f=mat2(cos(an),-sin(an),sin(an),cos(an))*f; float sh=h<.5?max(abs(f.x)-.05,abs(f.y)-.26):h<.8?abs(length(f)-.17)-.035:max(abs(f.x)+abs(f.y)-.16,-1.); float aa=fwidth(z.x)+.004; if(s==1) c=mix(c,c*.35,.0); float e=1.-smoothstep(-aa,aa,sh); vec3 r2=krm(i+19.)<.55?uKol[1]:uKol[2]; c=mix(c,r2,e*(s==1?.0:.9)*(1.-smoothstep(.25,.7,aa))); if(s==1) c=mix(uKol[0]*.6,uKol[1],.12); }
    vec2 w2=q*620.; float dk=1.-smoothstep(.3,1.4,fwidth(w2.x)+fwidth(w2.y)); float wv=sin(w2.x+w2.y)*sin(w2.x-w2.y); c*=1.+wv*.22*dk; c*=.82+.36*n2.g; a=c; ro=.92; f0=.02; bu=(n1.rg-.5)*.22; float fz=pow(1.-max(dot(N,V),0.),3.); a+=c*fz*1.2+vec3(.012)*fz; }
  else if(m==3){ vec4 g=texture2D(uGurultu,q*9.); ro=.40+.15*g.r; bu=(g.gb-.5)*.42; a*=.80+.40*g.b; }
  else if(m==4){ ro=.24; bu=(n2.rg-.5)*.03; }
  else if(m==5){ ro=.34+.1*n1.r; me=.85; f0=.6; a*=.9+.2*texture2D(uGurultu,vec2(q.x*2.,q.y*60.)).r; }
  else if(m==6){ float g=texture2D(uGurultu,q*23.).r; ro=.50+.2*n2.r; a*=.78+.35*n2.b; a+=vec3(.10,.105,.11)*step(.80,g)*yk; bu=(n1.rg-.5)*.10; }
  else if(m==7){ float g=texture2D(uGurultu,vec2(q.x*1.2,q.y*22.)).r*.6+texture2D(uGurultu,vec2(q.x*4.,q.y*70.)).g*.4; a*=.45+1.1*g; ro=.28; }
  else if(m==8){ ro=.62; a*=.95+.1*n2.r; bu=(n1.rg-.5)*.05; }
  else if(m==9){ em=uLedI*5.; a=vec3(.75); }
  else if(m==10){ em=uLedR*6.; a=vec3(.6); }
  else if(m==11){ float d=s==0?.55:uDurum[clamp(s,0,39)]; em=vC.rgb*d*(s==0?.9*uPanoI.g*3.+.25:2.6); a=vC.rgb*.25+.02; ro=.3; }
  else if(m==12){ ro=.85; f0=.03; a*=.9+.2*n1.r; }
  else if(m==13){ ro=1.; a*=.6+.8*n1.r; }
  else if(m==14){ vec2 w2=q*500.; float dk=1.-smoothstep(.3,1.4,fwidth(w2.x)+fwidth(w2.y)); a*=(1.+.25*dk*sin(w2.x)*sin(w2.y))*(.85+.3*n2.g); ro=.95; f0=.02; }
  else if(m==15){ a=uBoya[clamp(s,0,2)]; ro=.16; dis=1.; float kr=smoothstep(1.3,.3,vL.y)*uKir*(.4+.9*n2.r); a=mix(a,vec3(.16,.135,.105),kr*.55); ro=mix(ro,.7,kr); }
  else if(m==16){ dis=1.; float d=uDurum[clamp(s,0,39)]; if(s==4) d=max(d,uDurum[3]*.10); em=vC.rgb*d*(s==1||s==2?9.:s==0?4.:3.2); a=vC.rgb*.22+.03; ro=.08; f0=.06; }
  else if(m==17){ ro=.10; f0=.05; }
  else if(m==18){ ro=.10; me=1.; f0=.75; }
  else if(m==19){ ro=.09; f0=.05; }
  else if(m==21){ dis=1.; ro=.8; f0=.03; float g=texture2D(uGurultu,vec2(atan(vD.y,vD.z)*3.,vD.x*8.)).r; a*=.7+.5*g; a=mix(a,vec3(.12,.10,.08),.3*uKir); }
  if(dis<.5||m!=15) N=normalize(N+(T*bu.x+B*bu.y)*yk); vec3 R=reflect(-V,N); float nv=max(dot(N,V),0.02); vec3 c; vec3 df=a*(1.-me), F0=mix(vec3(f0),a,me);
  float gd=dot(N,uGunes)>0.?golge(vP,normalize(vN)*(gl_FrontFacing?1.:-1.)):0.; float ndl=max(dot(N,uGunes),0.);
  if(dis>.5){ float ao=vG.w; vec3 l=mix(uOrtA,uOrtU,N.y*.5+.5)*ao*(.35+.65*smoothstep(-.1,1.2,vL.y)); l+=uGunesR*ndl*gd+lambaIsik(vP,N,2.); c=df*l; float yr=iF0(f0,nv); vec3 e=cevre(R)*mix(.45,1.,ao); e=mix(e,(uOrtU+uOrtA)*.3,smoothstep(.2,.9,ro)); c+=e*mix(F0,vec3(1.),pow(1.-nv,5.)*(1.-ro))*(m==15?1.25:1.)*ao; c+=parla(vP,N,V,ro,f0,gd)*(me>.5?a*1.5:vec3(1.)); if(uIslak>.1) c+=e*uIslak*.06; }
  else { vec3 gi=vG.x*uCevL+vG.y*uCevR+vG.z*uCevF; float ao=vG.w; gi*=1.+.8*(1.-ao); vec3 ic=gi*uIcK+uSek*ao*ao+vH.x*uLedI+vH.y*uLedR+vH.z*uPanoI+vH.w*uKapiI; ic+=(uLedI*.10+uLedR*.05+(uCevL+uCevR+uCevF)*.006*uIcK)*ao; float ll=max(dot(N,uLamY),0.); vec3 dl=uGunesR*ndl*gd; if(uGolL>.5&&ll>0.) dl+=uLamR*ll*golgeL(vP,normalize(vN)); c=df*(ic+dl);
    vec3 e=icYansi(vL,mat3(uATd)*R,ro)*mix(1.,uIcK*.75,.6)*mix(.35,1.,ao); c+=e*mix(F0,vec3(1.),pow(1.-nv,5.)*(1.-ro)*.75)*(1.-ro*.55); vec3 H=normalize(uGunes+V); float al=max(ro*ro,.006),a2=al*al,nh=max(dot(N,H),0.),d=nh*nh*(a2-1.)+1.; c+=uGunesR*ndl*gd*min(a2/(3.14*d*d)*.25,30.)*iF0(f0,max(dot(V,H),0.))*mix(vec3(1.),a,me)/max(.2,nv); if(uGolL>.5){ H=normalize(uLamY+V); nh=max(dot(N,H),0.); d=nh*nh*(a2-1.)+1.; c+=uLamR*ll*golgeL(vP,N)*min(a2/(3.14*d*d)*.25,20.)*f0/max(.2,nv); } }
  c+=em; if(uKabin<.5) c=sisle(c,vP); gl_FragColor=vec4(c,1.); }`;
export const aracMat = (ol, of, dis) => malzeme({ side: THREE.DoubleSide, uniforms: { ...AU, uATd: v(AU.uAT.value), uOl: v(ol), uOf: v(new THREE.Vector3(...of)), uDis: v(dis ? 1 : 0) }, vertexShader: VS, fragmentShader: 'uniform mat4 uATd;\n' + FS });
// ---------- cam
export const camMat = (sil) => malzeme({ side: THREE.DoubleSide, transparent: true, depthWrite: false, uniforms: { ...AU, uATd: v(AU.uAT.value) }, vertexShader: /* glsl */`attribute vec4 aP,aN; attribute vec2 aU; attribute vec3 aB; uniform mat4 uKabP,uAT; uniform float uKabin; varying vec3 vP,vN,vL,vV,vB; varying vec2 vU; flat varying float vM; void main(){ vec4 q=vec4(aP.xyz,1.),w=modelMatrix*q,mv=modelViewMatrix*q; vP=w.xyz; vN=normalize(mat3(modelMatrix)*aN.xyz); vV=-(mv.xyz*mat3(viewMatrix)); vL=(uAT*w).xyz; vU=aU; vB=aB; vM=floor(aN.w*127.+.5); gl_Position=(uKabin>.5?uKabP:projectionMatrix)*mv; }`,
  fragmentShader: 'uniform mat4 uATd; uniform vec4 uSil,uSilP[2];\n' + KOD + /* glsl */`
varying vec3 vP,vN,vL,vV,vB; varying vec2 vU; flat varying float vM;
float yuv(vec2 p, vec2 b, float r){ vec2 d=abs(p)-b+r; return length(max(d,0.))+min(max(d.x,d.y),0.)-r; }
// damlalar: xy eğim, z ıslaklık
vec3 damla(vec2 u, float t, float mik){ vec3 o=vec3(0.); vec2 g=u*vec2(46.,46.); vec2 i=floor(g),f=fract(g)-.5; for(int k=0;k<2;k++){ float h=krm(i+float(k)*17.); if(h<mik*.8){ vec2 c=(vec2(krm(i+3.1+float(k)),krm(i+9.7))-.5)*.6; float yas=fract(h*7.+t*(.05+.1*krm(i))); float r=(.10+.24*krm(i+5.))*smoothstep(0.,.08,yas)*(1.-smoothstep(.7,1.,yas)); vec2 d=f-c; float l=length(d*vec2(1.,.85)); float e=1.-smoothstep(r*.8,r,l); o+=vec3(d/max(r,.02),1.)*e; } g=u*vec2(23.,23.)+7.; i=floor(g); f=fract(g)-.5; }
  float sx=u.x*13.; float ii=floor(sx); float hh=krm(vec2(ii,4.)); float yy=fract(u.y*.55+t*(.10+.22*hh)+hh*9.); float dx=fract(sx)-.5-(sin(u.y*23.+hh*30.)*.12); float tr=smoothstep(.10,.03,abs(dx))*smoothstep(0.,.05,yy)*(1.-smoothstep(.05,.45,yy))*step(hh,mik*.75); o+=vec3(dx*7.,0.,1.)*tr*.8; return o; }
void main(){ vec3 N=normalize(vN),V=normalize(vV); bool ic=dot(N,V)<0.; int m=int(vM+.5); vec3 Ns=ic?-N:N; float nv=max(dot(Ns,V),.02); float fr=vB.z; float d=yuv(vU,vB.xy-fr*.55,.075); float aa=fwidth(d)+.0005; float cer=smoothstep(-aa,aa,d+fr*.45);
  float nok=length(fract(vU*62.)-.5)-.36*smoothstep(-.045,.0,d+fr*.45); cer=max(cer,(1.-smoothstep(-.12,.12,nok))*step(-.045,d+fr*.45)*(1.-smoothstep(.2,.8,fwidth(vU.x*62.)))*step(.02,fr));
  float ton=m==0?.07:m==4?.12:m==2?.20:m==5?.05:.30; vec3 tr=vec3(.012,.016,.018); vec3 c; float al;
  float F=iF0(.045,nv); vec3 R=reflect(-V,Ns);
  if(ic){ vec3 e=icYansi(vL,mat3(uATd)*R,.02)*.9; vec3 pn=m==0?vec3(.012,.013,.015)*(uCevF+uSek*3.):vec3(0.); al=ton; c=tr*al; c+=(e*F*1.6+pn*.5); al=max(al,F*.5); }
  else { float gd=1.; vec3 e=cevre(R); al=mix(m==0?.34:.58,.95,F); c=tr*al*2.+e*F*1.1+(uLedI*.05+uLedR*.05)*(1.-F); c+=parla(vP,Ns,V,.05,.045,gd)*.8; if(m==5){ al=.08; c=e*F*.4; } }
  // toz ve güneş huzmesi
  float gs=max(dot(-V,uGunes),0.); if(ic&&m!=5){ float tz=texture2D(uGurultu,vU*2.3).r*texture2D(uGurultu,vU*9.).g; float k=(pow(gs,8.)*.9+pow(gs,60.)*1.5)*tz*uKir*(uGece<.5?1.:.2); c+=uGunesR*k*.10; al+=k*.02; }
  if(uYagmur>.01&&m!=5){ float mik=uYagmur; vec2 u=vU+vec2(float(m)*3.,0.);
#ifdef SILECEK
    float te=1.; for(int i=0;i<2;i++){ vec4 p=uSilP[i]; vec2 q=vU-p.xy; float r=length(q); float g=atan(q.x,q.y); float ls=i==0?uSil.x:uSil.z, ang=i==0?uSil.y:uSil.w; if(r>.10&&r<p.z&&g>p.w-.03&&g<p.w+1.62){ float ot=ls; float ge=clamp((g-p.w)/1.6,0.,1.); float s0=ang>=0.?ot-(ge<ang?0.:1.):ot; te=min(te,smoothstep(.0,2.4,max(s0,0.)+.05)); } } mik*=te;
#endif
    vec3 w=damla(u,uZaman,mik); if(w.z>.01){ vec3 T=normalize(cross(vec3(0.,1.,0.),Ns)),B=cross(Ns,T); vec2 e=clamp(w.xy,-1.,1.)*(ic?1.:1.); vec3 n=normalize(Ns+(T*e.x+B*e.y)*.85); vec3 r2=normalize(-V+n*-.35*(ic?-1.:1.)); vec3 bak=gokRenk(vec3(r2.x,abs(r2.y)*.6+.05,r2.z)); vec3 kn=mix(uOrtA*.5,bak,smoothstep(-.5,.7,-e.y)); kn+=parla(vP,n,V,.18,.05,1.)*.12; float k=min(w.z,1.)*.62; c=mix(c,kn*.85,k); al=mix(al,.80,k); } float bu=mik*.10*(1.-uIslC); c+=(uOrtU*.12+uOrtA*.08)*bu; al+=bu*.5; }
  vec3 cc=vec3(.008,.009,.010); cc+=(ic?icYansi(vL,mat3(uATd)*R,.35)*.03:cevre(R)*F); c=mix(c,cc,cer); al=mix(al,1.,cer); if(uKabin<.5) c=mix(c,sisle(c,vP),al*.0+.0); gl_FragColor=vec4(c,clamp(al,0.,1.)); }`, defines: sil ? { SILECEK: 1 } : {}, blending: THREE.CustomBlending });
export const camKur = m => { m.blending = THREE.CustomBlending; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendEquation = THREE.AddEquation; return m; };
// ---------- etiket (durağan atlas) ve ekranlar
const EVS = /* glsl */`attribute float aI; uniform mat4 uKabP,uAT; uniform float uKabin; varying vec3 vP,vN,vL,vV; varying vec2 vU; varying float vI; void main(){ vec4 q=vec4(position,1.),w=modelMatrix*q,mv=modelViewMatrix*q; vP=w.xyz; vN=normalize(mat3(modelMatrix)*normal); vV=-(mv.xyz*mat3(viewMatrix)); vL=(uAT*w).xyz; vU=uv; vI=aI; gl_Position=(uKabin>.5?uKabP:projectionMatrix)*mv; }`;
export const etiketMat = (dk, dis) => malzeme({ transparent: true, depthWrite: false, polygonOffset: true, pof: -2, pou: -2, uniforms: { ...AU, uDk: v(dk), uDis: v(dis ? 1 : 0) }, vertexShader: EVS, fragmentShader: KOD + /* glsl */`uniform sampler2D uDk; uniform float uDis; varying vec3 vP,vN,vL,vV; varying vec2 vU; varying float vI; void main(){ vec4 t=texture2D(uDk,vU); if(t.a<.01) discard; vec3 N=normalize(vN),V=normalize(vV); vec3 l; float gd=dot(N,uGunes)>0.?golge(vP,N):0.; if(uDis>.5) l=mix(uOrtA,uOrtU,N.y*.5+.5)*.9+uGunesR*max(dot(N,uGunes),0.)*gd+lambaIsik(vP,N,2.); else { float sx=clamp(vL.x/uKB1.x,-1.,1.); l=(uCevL*(.10-.06*sx)+uCevR*(.10+.06*sx)+uCevF*.06)*uIcK*.75+uLedI*.32+uLedR*.12+uPanoI*.08+uSek*.6+uGunesR*max(dot(N,uGunes),0.)*gd; if(uGolL>.5) l+=uLamR*max(dot(N,uLamY),0.)*golgeL(vP,N); } vec3 c=t.rgb*l; if(vI>.5) c+=t.rgb*uPanoI*1.1; float F=iF0(.04,max(dot(N,V),0.)); gl_FragColor=vec4(c+F*.02*(uCevF),t.a); }` });
// ekran: tip 0 renkli LCD, 1 LED matris (düşük çözünürlüklü doku), kaydırma uK.x, pencere oranı uK.y
export const ekranMat = (dk, tip, renk, K) => malzeme({ uniforms: { ...AU, uDk: v(dk), uRn: v(new THREE.Vector3(...(renk || [1, 1, 1]))), uK: v(K || new THREE.Vector4(0, 1, 1, 1)), uATd: v(AU.uAT.value) }, polygonOffset: true, pof: -2, pou: -2, defines: { TIP: tip }, vertexShader: EVS, fragmentShader: KOD + /* glsl */`uniform sampler2D uDk; uniform vec3 uRn; uniform vec4 uK; varying vec3 vP,vN,vL,vV; varying vec2 vU; varying float vI; void main(){ vec3 N=normalize(vN),V=normalize(vV); vec3 c; 
#if TIP==1
 vec2 z=vec2(vU.x*uK.z,vU.y*uK.w),i=floor(z),f=fract(z)-.5; vec2 t=vec2((i.x+.5+floor(uK.x))/uK.y,(i.y+.5)/uK.w); float on=texture2D(uDk,t).r*step(0.,t.x)*step(t.x,1.); float aa=clamp(fwidth(z.x)*1.2,.0,1.); float dt=1.-smoothstep(.34,.46,length(f)); dt=mix(dt,.55,smoothstep(.25,.9,aa)); c=uRn*on*dt*(1.6+1.6*uGece)+vec3(.012)*dt*(uOrtU+.1);
#else
 vec3 t=texture2D(uDk,vU).rgb; c=t*mix(.95,.55,uGece)*uK.x*(uGece<.5?1.35:1.)+vec3(.004);
#endif
 float nv=max(dot(N,V),0.); vec3 R=reflect(-V,N); c+=icYansi(vL,mat3(uATd)*R,.12)*iF0(.04,nv)*.7; if(dot(N,uGunes)>0.) c+=uGunesR*golge(vP,N)*max(dot(N,uGunes),0.)*.018; gl_FragColor=vec4(c,1.); }` .replace('varying vec3 vP', 'uniform mat4 uATd; varying vec3 vP') });
export const aynaMat = dk => malzeme({ uniforms: { ...AU, uDk: v(dk), uVar: v(0) }, vertexShader: EVS, fragmentShader: KOD + /* glsl */`uniform sampler2D uDk; uniform float uVar; varying vec3 vP,vN,vL,vV; varying vec2 vU; varying float vI; void main(){ vec3 N=normalize(vN),V=normalize(vV),R=reflect(-V,N); vec3 c=uVar>.5?texture2D(uDk,vec2(1.-vU.x,vU.y)).rgb*.92:cevre(R)*.8; vec2 e=abs(vU-.5)*2.; c*=1.-.35*smoothstep(.9,1.,max(e.x,e.y)); gl_FragColor=vec4(c,1.); }` });
export { U };
