// Dünya malzemeleri: yapı/cadde, arazi, uzak binalar, deniz, gökyüzü, bitki, ışık haleleri
import * as THREE from 'three';
import { U, malzeme, golgeMat } from './isik.js';
const add = THREE.AdditiveBlending;
// ---- binalar, yollar, özel yapılar (tek örgü, doku dizisi)
export const yapiMat = () => malzeme({
  vertexShader: /* glsl */`attribute vec4 aC; attribute vec4 aD; varying vec3 vP,vN,vR; varying vec2 vU; varying float vH; flat varying vec4 vD;
void main(){ vP=(modelMatrix*vec4(position,1.)).xyz; vN=mat3(modelMatrix)*normal; vU=uv; vR=pow(aC.rgb,vec3(2.2)); vH=aD.y*.25; vD=vec4(aD.x,aC.a*255.,aD.z,aD.w/255.); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  uniforms: {}, fragmentShader: /* glsl */`uniform sampler2DArray uTexA,uTexB; varying vec3 vP,vN,vR; varying vec2 vU; varying float vH; flat varying vec4 vD;
void main(){
  float k=floor(vD.x+.5); int bay=int(vD.z+.5); vec4 A=texture(uTexA,vec3(vU,k)), M=texture(uTexB,vec3(vU,k)); vec3 N=normalize(vN),V=cameraPosition-vP; float dist=length(V); V/=dist;
  vec3 T=abs(N.y)>.96?vec3(1.,0.,0.):normalize(cross(vec3(0.,1.,0.),N)),B=cross(N,T); vec2 n2=(M.xy*2.-1.)*(1.-smoothstep(60.,220.,dist)); vec3 Nn=normalize(T*n2.x+B*n2.y+N*max(.3,sqrt(max(0.,1.-dot(n2,n2)))));
  bool zem=(bay&2)!=0; float cam=M.a; vec3 alb=A.rgb*mix(vec3(1.),vR,zem?1.:A.a); float ro=M.z,f0=.04; vec3 emi=vec3(0.);
  if(!zem){ alb*=.62+.38*smoothstep(0.,2.2,vH); }
  float gol=golge(vP,N); vec3 gelen=uGunesR*max(dot(Nn,uGunes),0.)*gol + mix(uOrtA,uOrtU,Nn.y*.5+.5) + lambaIsik(vP,Nn,zem?0.:vH) + farIsik(vP,Nn);
  vec3 c; 
  if((bay&17)!=0){ // pencere ve vitrin
    vec2 h=floor(vU+vec2(0.,.001)); float r1=krm(h+vec2(vD.y*1.7,k*3.1)),r2=krm(h*1.7+vec2(k,vD.y+9.)); float yan; vec3 sic;
    if((bay&16)!=0){ yan=step(r1,vD.w*uDukkan); sic=mix(vec3(1.,.86,.66),vec3(.92,.97,1.),step(.6,r2)); c=alb*gelen; emi=A.rgb*cam*sic*yan*(uGece*2.3+.30*uOrtU.b); c*=1.-.65*cam; }
    else { yan=step(r1,vD.w*uAksam*1.05); sic=r2<.62?vec3(1.,.70,.38):r2<.86?vec3(1.,.86,.62):vec3(.72,.84,1.); if(r2>.955) sic*=.55+.45*sin(uZaman*(5.+r1*7.)+r1*40.); c=alb*gelen*(1.-cam*.35); emi=(A.rgb*.8+.20)*cam*sic*yan*uGece*(1.0+1.1*r2); }
    if(cam>.02){ vec3 R=reflect(-V,normalize(N+T*(r1-.5)*.02+T*n2.x*.05)); float F=.06+.94*pow(1.-max(dot(N,V),0.),5.); c+=cevre(R)*F*cam*.9; c+=parla(vP,N,V,.10,.05,gol)*cam; }
  } else {
    c=alb*gelen;
    if((bay&4)!=0) emi=vR*uIsikK*(k>29.5?A.rgb*.9:vec3(1.));
    if((bay&8)!=0){ vec3 R=reflect(-V,Nn); float F=.08+.92*pow(1.-max(dot(Nn,V),0.),5.); c+=cevre(R)*F*.55+parla(vP,Nn,V,.32,.08,gol); }
    if(zem&&N.y>.6){ float sl=uIslak; if(sl>.003){ float g=texture2D(uGurultu,vP.xz*.021).r*.6+texture2D(uGurultu,vP.xz*.11).g*.4; float gol2=smoothstep(.62-.30*sl,.70-.26*sl,g)*sl; c=alb*mix(1.,.50,sl*.85)*gelen; vec2 rp=(texture2D(uGurultu,vP.xz*.9+vec2(0.,uZaman*1.7)).rg-.5)*uYagmur*.10; vec3 W=normalize(mix(Nn,vec3(rp.x+(M.x-.5)*.05,1.,rp.y+(M.y-.5)*.05),gol2)); float ro2=mix(.42,.17,gol2); vec3 R=reflect(-V,W); float F=(.02+.98*pow(1.-max(dot(W,V),0.),5.))*sl; c+=gokRenk(R)*F*mix(.35,1.,gol2)+parla(vP,W,V,ro2,.03,gol)*sl; }
      else if(uGece>0.) c+=parla(vP,Nn,V,.62,.03,0.)*.55; else c+=parla(vP,Nn,V,.55,.03,gol)*.5; }
  }
  if((bay&32)!=0) emi+=alb*vec3(1.,.80,.54)*uGece*((bay&17)!=0?.55*(1.-cam):vD.w)*(.35+.9*exp(-vH*.035));
  gl_FragColor=vec4(sisle(c+emi,vP),1.); }` });
// ---- arazi (yakın parçalar ve uzak bölgeler)
export const araziMat = uzak => { const m = malzeme({ side: uzak ? THREE.DoubleSide : THREE.FrontSide, polygonOffset: true, pof: 1, pou: uzak ? 4 : 2, defines: uzak ? { UZAK: 1 } : {},
  vertexShader: /* glsl */`attribute vec4 aW; varying vec3 vP,vN; varying vec4 vW; void main(){ vP=(modelMatrix*vec4(position,1.)).xyz; vN=normal;
#ifdef UZAK
 vW=vec4(0.);
#else
 vW=aW;
#endif
 gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: /* glsl */`uniform sampler2DArray uTexA,uTexB; uniform sampler2D uUydu,uMaske; uniform vec4 uDunya,uMaskeO; varying vec3 vP,vN; varying vec4 vW;
void main(){ vec2 w=vec2(vP.x,-vP.z);
#ifdef UZAK
  vec2 q=(w-uMaskeO.xy)*uMaskeO.zw; if(texture2D(uMaske,q).r>.5) discard;
#endif
  vec3 N=normalize(vN),V=cameraPosition-vP; float dist=length(V); V/=dist; vec3 uy=texture2D(uUydu,(w-uDunya.xy)*uDunya.zw).rgb; uy=mix(vec3(dot(uy,vec3(.32,.56,.12))),uy,.62)*vec3(1.08,1.,.86); float ln=texture2D(uGurultu,w*.0031).r; vec3 alb=uy*1.18+vec3(.005,.007,.002); float isl=0.;
#ifndef UZAK
  float yk=1.-smoothstep(120.,420.,dist); vec2 t=w; vec3 ci=texture(uTexA,vec3(t/3.,6.)).rgb,c2=texture(uTexA,vec3(t.yx/11.3,6.)).rgb; const vec3 SOL=vec3(1.05,.88,1.35); ci*=SOL; c2*=SOL; vec3 dog=alb*mix(vec3(1.),(ci*.65+c2*.35)/vec3(.066,.082,.024),.72*yk); float top=smoothstep(.62,.78,texture2D(uGurultu,w*.019).g); dog=mix(dog,texture(uTexA,vec3(t/3.,7.)).rgb*.85,top*.55*yk);
  vec3 bet=mix(texture(uTexA,vec3(t/5.,2.)).rgb*.72,texture(uTexA,vec3(t/3.,7.)).rgb*1.25,smoothstep(.52,.72,ln)*.6); bet=mix(bet,ci,smoothstep(.64,.76,texture2D(uGurultu,w*.013).g)*.8);
  vec3 kum=texture(uTexA,vec3(t/3.,8.)).rgb,kay=texture(uTexA,vec3(t/6.,9.)).rgb,par=ci*mix(.85,1.15,ln)*vec3(.95,1.05,.9);
  alb=mix(dog,par,vW.w); alb=mix(alb,bet,smoothstep(.25,.75,vW.x)); alb=mix(alb,kay,smoothstep(.3,.8,vW.z)); alb=mix(alb,kum,smoothstep(.3,.8,vW.y)); isl=uIslak;
  float su=smoothstep(.55,-.1,vP.y); alb*=1.-.45*su; alb*=1.-.28*isl;
  float gol=golge(vP,N); vec3 gelen=uGunesR*max(dot(N,uGunes),0.)*gol+mix(uOrtA,uOrtU,N.y*.5+.5)+lambaIsik(vP,N,0.)+farIsik(vP,N);
#else
  vec3 gelen=uGunesR*max(dot(N,uGunes),0.)+mix(uOrtA,uOrtU,N.y*.5+.5); gelen+=vec3(1.,.66,.36)*uGece*.10*smoothstep(.02,.10,dot(uy,vec3(.33))-uy.g*.55);
#endif
  gl_FragColor=vec4(sisle(alb*gelen,vP),1.); }` }); return m; };
// ---- uzak binalar: örneklenmiş kutular
export const uzakBinaMat = () => malzeme({
  vertexShader: /* glsl */`attribute vec4 iA; attribute vec4 iB; uniform sampler2D uMaske; uniform vec4 uMaskeO; varying vec3 vP,vN; varying vec3 vU; flat varying vec2 vS; 
void main(){ float c=cos(iB.x),s=sin(iB.x); vec3 p=vec3(position.x*iA.z,position.y*iB.y,position.z*iA.w); vec3 q=vec3(p.x*c+p.z*s,p.y+iB.z,-p.x*s+p.z*c); q.x+=iA.x; q.z-=iA.y; vP=(modelMatrix*vec4(q,1.)).xyz; vN=vec3(normal.x*c+normal.z*s,normal.y,-normal.x*s+normal.z*c); vU=vec3(abs(normal.x)>.5?p.z+iA.w*.5:p.x+iA.z*.5,p.y,normal.y); vS=vec2(iB.w,krm0(iA.xy)); 
 vec2 g=(vec2(modelMatrix[3].x+iA.x,-modelMatrix[3].z+iA.y)-uMaskeO.xy)*uMaskeO.zw; gl_Position=projectionMatrix*modelViewMatrix*vec4(q,1.); if(textureLod(uMaske,g,0.).r>.5) gl_Position=vec4(0.,0.,2.,1.); }`.replace('void main', 'float krm0(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }\nvoid main'),
  fragmentShader: /* glsl */`varying vec3 vP,vN,vU; flat varying vec2 vS; 
void main(){ vec3 N=normalize(vN); float tip=floor(vS.x/8.),cat=vS.x-tip*8.,r=vS.y; vec3 a; vec3 emi=vec3(0.);
 if(vU.z>.5) a=cat<.5?vec3(.42,.13,.07)*(.8+.4*r):cat<1.5?vec3(.24,.235,.225):cat<2.5?vec3(.08,.16,.38):vec3(.52,.55,.58);
 else { a=r<.18?vec3(.80,.74,.60):r<.36?vec3(.80,.80,.77):r<.48?vec3(.82,.68,.38):r<.58?vec3(.76,.46,.32):r<.68?vec3(.56,.64,.46):r<.78?vec3(.48,.58,.66):r<.88?vec3(.68,.58,.42):vec3(.55,.24,.15); a*=a*.35+.62;
  vec2 h=vec2(vU.x/3.2,vU.y/3.),f=fract(h),c=floor(h); float fw=fwidth(h.y)+fwidth(h.x)*.5; float k=1.-smoothstep(.35,1.1,fw); float pen=step(.22,f.x)*step(f.x,.78)*step(.28,f.y)*step(f.y,.80); float ort=.27; float p=mix(ort,pen,k); a=mix(a,vec3(.045,.06,.075)+uOrtU*.10,p*.85); a*=.72+.28*smoothstep(0.,3.,vU.y);
  float y=step(krm(c+r*311.),(tip==8.||tip==3.?.12:.24+.36*fract(r*7.3))*uAksam); vec3 sic=mix(vec3(1.,.70,.38),vec3(1.,.88,.68),step(.6,krm(c*1.3+r*17.))); emi=sic*uGece*mix(uAksam*ort*(.10+.42*fract(r*7.3)),y*pen*1.6,k)*(tip==8.?.0:1.); if(vU.y<3.5&&tip==0.) emi+=vec3(1.,.85,.62)*uGece*uDukkan*.10; }
 vec3 g=uGunesR*max(dot(N,uGunes),0.)+mix(uOrtA,uOrtU,N.y*.5+.5); g+=vec3(1.,.68,.38)*uGece*.16*exp(-vU.y*.18)*(1.-step(.5,vU.z)); gl_FragColor=vec4(sisle(a*g+emi,vP),1.); }` });
// ---- deniz ve ırmak
export const suMat = irmak => malzeme({ transparent: true, depthWrite: true, defines: irmak ? { IRMAK: 1 } : {}, side: THREE.DoubleSide,
  vertexShader: /* glsl */`varying vec3 vP; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: /* glsl */`uniform sampler2D uKiyi; uniform vec4 uKiyiO; varying vec3 vP;
void main(){ vec3 V=cameraPosition-vP; float dist=length(V); V/=dist; vec2 w=vP.xz; float t=uZaman;
 vec2 w2=mat2(.8,.6,-.6,.8)*w; vec2 a=(texture2D(uGurultu,w*.0113+vec2(t*.006,-t*.004)).ba+texture2D(uGurultu,w2*.0067+vec2(-t*.004,t*.003)).ba-1.)*.75,b=texture2D(uGurultu,w*.043+vec2(-t*.013,t*.010)).ba-.5,c=texture2D(uGurultu,w*.17+vec2(t*.03,t*.022)).ba-.5; float u=exp(-dist*.0012);
 float gu=.55+uYagmur*.6; vec2 e=(a*.55*mix(1.,.25,smoothstep(400.,3500.,dist))+b*.65*u+c*.55*exp(-dist*.012))*gu;
#ifdef IRMAK
 e=(texture2D(uGurultu,w*.06+vec2(t*.01,t*.03)).ba-.5)*.35+c*.25; float d=30.; float kopuk=0.; vec3 derin=vec3(.035,.060,.050),sig=vec3(.10,.115,.080);
#else
 float d=-(texture2D(uKiyi,(vec2(vP.x,-vP.z)-uKiyiO.xy)*uKiyiO.zw).r*127.5-63.75)*2.; d=d<-120.?200.:d; float dl=sin(d*.42+t*.9+(a.x+b.y)*9.); float kopuk=smoothstep(9.,0.,d)*smoothstep(.15,.95,dl*.5+.5+c.x*1.3)*.75+smoothstep(2.4,.2,d)*.6; vec3 derin=vec3(.006,.040,.062),sig=vec3(.035,.150,.140);
#endif
 vec3 N=normalize(vec3(-e.x,1.,-e.y)); float nv=max(dot(N,V),.0); float F=.02+.98*pow(1.-nv,5.)*.92; vec3 R=reflect(-V,N); R.y=abs(R.y)+.02; vec3 gel=uGunesR*max(uGunes.y,0.)*.75+uOrtU; vec3 govde=mix(sig,derin,1.-exp(-max(d,0.)*.05))*gel; 
 vec3 col=mix(govde,gokRenk(normalize(R)),F); float a2=.0016+min(dist*2.5e-6,.02); vec3 H=normalize(uGunes+V); float nh=max(dot(N,H),0.),q=nh*nh*(a2-1.)+1.; col+=uGunesR*min(a2/(3.14*q*q),180.)*.055*(uAyR>0.&&uGunesR.r<.1?6.:1.); 
 // kıyı ışıklarının sudaki izi
 col+=vec3(1.,.66,.34)*uGece*.16*exp(-max(d,0.)*.012)*(.4+.9*step(.55,texture2D(uGurultu,vec2(w.x*.02+e.x*.6,.5)).r));
 col=mix(col,vec3(.82,.86,.88)*(gel*.75),clamp(kopuk,0.,1.)); gl_FragColor=vec4(sisle(col,vP),
#ifdef IRMAK
 .93);
#else
 clamp(.55+max(d,0.)*.12+kopuk,0.,1.));
#endif
 }` });
// ---- gökyüzü
export const gokMat = () => malzeme({ side: THREE.BackSide, depthWrite: false, depthTest: true,
  vertexShader: /* glsl */`varying vec3 vY; void main(){ vY=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`,
  fragmentShader: /* glsl */`varying vec3 vY;
void main(){ vec3 d=normalize(vY); vec3 c=gokRenk(d); float h=d.y;
 if(uAyR>0.&&h>0.){ vec3 p=d*180.; vec3 g=floor(p); float r=krm3(g); if(r>.985){ vec3 f=fract(p)-.5; float s=smoothstep(.42,.0,length(f)); c+=vec3(.9,.95,1.)*s*(r-.985)*46.*uAyR*smoothstep(.02,.35,h)*(.75+.25*sin(uZaman*3.+r*900.)); } float m=dot(d,uAy); vec3 q=normalize(cross(uAy,vec3(0.,1.,0.))); vec2 yz=vec2(dot(d,q),dot(d,cross(q,uAy)))*80.; float dk=smoothstep(.99988,.99993,m); c+=vec3(1.,.96,.86)*uAyR*(dk*(1.35-.5*texture2D(uGurultu,yz*.12).r)+pow(max(m,0.),420.)*.20+pow(max(m,0.),28.)*.022); }
 else { float s=dot(d,uGunes); c+=uGunesR*(smoothstep(.99988,.99996,s)*22.+pow(max(s,0.),1800.)*1.2)*(1.-smoothstep(.5,.9,uBulut)); }
 if(h>.0){ vec2 u=d.xz/(h+.13); vec2 z=vec2(uZaman*.0016,uZaman*.0007); float n=texture2D(uGurultu,u*.055+z).r*.62+texture2D(uGurultu,u*.17+z*1.8).g*.27+texture2D(uGurultu,u*.55-z).b*.11; float e=1.-uBulut; float k=smoothstep(e*.62+.18,e*.62+.42,n)*smoothstep(.0,.16,h); 
  float n2=texture2D(uGurultu,(u+uGunes.xz*.45)*.055+z).r*.62+texture2D(uGurultu,(u+uGunes.xz*.45)*.17+z*1.8).g*.27+.05; float gol=clamp((n-n2)*2.6+.62,0.,1.); float sg=pow(max(dot(d,uGunes),0.),6.); vec3 bc=uGunesR*(.10+.22*gol+.35*sg*(1.-k))+uOrtU*(.62+.35*gol)+uHale*.18*sg; bc=mix(bc,bc*.62,smoothstep(.6,1.,uBulut)*k); c=mix(c,bc,k*.93); }
 // kent parıltısı
 c+=vec3(1.,.62,.34)*uGece*.035*exp(-max(h,0.)*7.); gl_FragColor=vec4(c,1.); }` });
// ---- ışık haleleri (sokak lambaları: tüm kent tek çizimde)
export const haleMat = () => malzeme({ transparent: true, depthWrite: false, blending: add, uniforms: { uPx: { value: 900 }, uTek: { value: new THREE.Vector2(.55, 1) } },
  vertexShader: /* glsl */`attribute vec4 aL; uniform float uPx,uGece; uniform vec2 uTek; uniform vec4 uSis; varying vec3 vR; varying float vK; void main(){ vec4 w=modelMatrix*vec4(position,1.); w.y+=clamp((distance(w.xyz,cameraPosition)-350.)*.03,0.,14.); vec4 m=viewMatrix*w; gl_Position=projectionMatrix*m; float d=-m.z; vR=aL.rgb; float s=uPx*uTek.x*aL.w/max(d,.1); vK=uGece*clamp(s/2.2,0.,1.)*exp(-d*uSis.x*.55)*(d<1.?0.:1.); if(d>900.) vK*=1.6; gl_PointSize=uGece<=0.?0.:clamp(s,1.7,uPx*.12)*(1.+uSis.x*260.); if(uGece<=0.) gl_Position=vec4(0.,0.,2.,1.); }`,
  fragmentShader: /* glsl */`varying vec3 vR; varying float vK; void main(){ vec2 p=gl_PointCoord*2.-1.; float r=dot(p,p); if(r>1.) discard; float a=exp(-r*22.)*2.6+exp(-r*5.)*.34*(1.-r)+pow(1.-r,3.)*.05; gl_FragColor=vec4(vR*a*vK,1.); }` });
// ---- yazılı tabelalar
export const tabelaMat = doku => malzeme({ uniforms: { uYazi: { value: doku } }, vertexShader: /* glsl */`attribute float aI; varying vec3 vP,vN; varying vec2 vU; varying float vI; void main(){ vP=(modelMatrix*vec4(position,1.)).xyz; vN=normal; vU=uv; vI=aI; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: /* glsl */`uniform sampler2D uYazi; varying vec3 vP,vN; varying vec2 vU; varying float vI; void main(){ vec3 N=normalize(vN),V=normalize(cameraPosition-vP),a=texture2D(uYazi,vU).rgb; float g=golge(vP,N); vec3 l=uGunesR*max(dot(N,uGunes),0.)*g+mix(uOrtA,uOrtU,.5)+lambaIsik(vP,N,2.8)+farIsik(vP,N)*2.2; vec3 c=a*l+a*uGece*uDukkan*vI*1.9+cevre(reflect(-V,N))*(.03+.4*pow(1.-max(dot(N,V),0.),5.)); gl_FragColor=vec4(sisle(c,vP),1.); }` });
void U; void golgeMat;
