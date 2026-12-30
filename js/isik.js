// Işık sistemi: ortak değişkenler, GLSL kitaplığı, gün döngüsü, gölge haritaları
import * as THREE from 'three';
const V3 = THREE.Vector3, C3 = THREE.Color, v = x => ({ value: x });
export const YAKIN_LAMBA = 10;
export const U = {
  uZaman: v(0), uGunes: v(new V3(0, 1, 0)), uGunesR: v(new V3(3, 3, 3)), uGok: v(new V3()), uUfuk: v(new V3()), uHale: v(new V3()), uOrtU: v(new V3()), uOrtA: v(new V3()),
  uGolN: v(null), uGolF: v(null), uGolNM: v(new THREE.Matrix4()), uGolFM: v(new THREE.Matrix4()), uGolT: v(new THREE.Vector4(1 / 1024, 1 / 1024, .02, .2)), uGolK: v(1), uGolL: v(0),
  uLamba: v(null), uGece: v(0), uAksam: v(0), uDukkan: v(1), uIsikK: v(1), uSis: v(new THREE.Vector4(6e-5, 0, 0, 0)), uIslak: v(0), uYagmur: v(0), uBulut: v(.35),
  uFarP: v(new THREE.Vector4(0, 0, 0, 0)), uFarD: v(new V3(0, 0, -1)), uFarS: v(new V3(1, 0, 0)), uFarY: v(new V3(0, 1, 0)), uFarU: v(0),
  uYakP: v(Array.from({ length: YAKIN_LAMBA }, () => new THREE.Vector4(0, -999, 0, 0))), uYakR: v(Array.from({ length: YAKIN_LAMBA }, () => new V3())),
  uTexA: v(null), uTexB: v(null), uUydu: v(null), uGurultu: v(null), uDunya: v(new THREE.Vector4()), uMaske: v(null), uMaskeO: v(new THREE.Vector4()), uKiyi: v(null), uKiyiO: v(new THREE.Vector4()), uAy: v(new V3(0, 1, 0)), uAyR: v(0)
};
export const ORTAK = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler2DShadow;
uniform float uZaman,uGolK,uGolL,uGece,uAksam,uDukkan,uIsikK,uIslak,uYagmur,uBulut,uFarU,uAyR; uniform vec3 uGunes,uGunesR,uGok,uUfuk,uHale,uOrtU,uOrtA,uFarD,uFarS,uFarY,uAy;
uniform sampler2DShadow uGolN,uGolF; uniform mat4 uGolNM,uGolFM; uniform vec4 uGolT,uSis,uFarP; uniform sampler2D uLamba,uGurultu;
uniform vec4 uYakP[${YAKIN_LAMBA}]; uniform vec3 uYakR[${YAKIN_LAMBA}];
float krm(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float krm3(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
vec3 gokRenk(vec3 d){ float h=max(d.y,0.); vec3 c=mix(uUfuk,uGok,1.-exp(-h*4.)); float s=max(dot(d,uGunes),0.); float s2=s*s,s4=s2*s2; c+=uHale*(s4*.26*(1.-h*.7)+pow(s,36.)*.32+pow(s,300.)*.6); return c; }
float pcf(sampler2DShadow m, vec3 c, float t){ float s=texture(m,c)*.28; s+=texture(m,c+vec3(t*1.1,t*.4,0.))*.18; s+=texture(m,c+vec3(-t*.4,t*1.1,0.))*.18; s+=texture(m,c+vec3(-t*1.1,-t*.4,0.))*.18; s+=texture(m,c+vec3(t*.4,-t*1.1,0.))*.18; return s; }
bool icte(vec3 q){ return all(greaterThan(q,vec3(.003)))&&all(lessThan(q,vec3(.997))); }
// yakın harita yalnız oyuncunun aracını, uzak harita sabit dünyayı içerir; gece yakın harita sokak lambasına döner (uGolL)
float golge(vec3 P, vec3 N){ if(uGolK<=0.) return 1.; float s=1.; vec3 q; if(uGolL<.5){ q=(uGolNM*vec4(P+N*uGolT.z,1.)).xyz; if(icte(q)) s=pcf(uGolN,q,uGolT.x); }
  q=(uGolFM*vec4(P+N*uGolT.w,1.)).xyz; if(icte(q)){ vec2 e=abs(q.xy-.5)*2.; float k=1.-smoothstep(.86,1.,max(e.x,e.y)); s=min(s,mix(1.,pcf(uGolF,q,uGolT.y),k)); } return mix(1.,s,uGolK); }
float golgeL(vec3 P, vec3 N){ vec3 q=(uGolNM*vec4(P+N*uGolT.z,1.)).xyz; return icte(q)?pcf(uGolN,q,uGolT.x*1.6):1.; }
// yere düşen lamba ışığı haritasından aydınlanma; y: yerden yükseklik
vec3 lambaIsik(vec3 P, vec3 N, float y){ if(uGece<=0.) return vec3(0.); vec3 l=texture2D(uLamba,(vec2(P.x,-P.z)+vec2(N.x,-N.z)*1.6)/2048.).rgb; l=l*l*2.5; return l*uGece*3.0*(.62+.38*N.y)*exp(-max(y-5.5,0.)*.24); }
vec3 farIsik(vec3 P, vec3 N){ if(uFarP.w<=0.) return vec3(0.); float r=0.; for(int i=0;i<2;i++){ vec3 d=P-uFarP.xyz-uFarS*(i==0?-.78:.78); float z=dot(d,uFarD); if(z<.25) continue; float l=length(d),x=dot(d,uFarS)/z,y=dot(d,uFarY)/z; float k=-.014+max(x-.02,0.)*.16*step(x,.35)+max(x-.35,0.)*-.1;
    float v=smoothstep(k+.012,k-.022,y), a=v*(exp(-x*x*3.2)*.55+exp(-x*x*16.)*.75)*exp(-max(-y-.05,0.)*3.4); a+=uFarU*(exp(-(x*x*22.+y*y*70.))*2.2+exp(-(x*x*4.+y*y*16.))*.5);
    r+=a*mix(max(dot(N,-d/l),0.),1.,.30)*(1.-smoothstep(70.,150.,l))/(1.+l*l*.0032); } return vec3(1.,.93,.80)*r*uFarP.w; }
vec3 sisle(vec3 c, vec3 P){ vec3 d=P-cameraPosition; float l=length(d); d/=l; float h=max(.15,exp(-max(P.y+cameraPosition.y,0.)*.0011)); float f=1.-exp(-l*uSis.x*h); vec3 s=gokRenk(normalize(vec3(d.x,max(d.y,.0)*.6+.03,d.z))); return mix(c,s,f); }
vec3 cevre(vec3 R){ vec3 s=gokRenk(vec3(R.x,abs(R.y),R.z)); float a=atan(R.z,R.x); float n=texture2D(uGurultu,vec2(a*.9,.31)).r*.55+texture2D(uGurultu,vec2(a*3.1,.77)).g*.45; float k=smoothstep(.02+n*.26,n*.26-.03,R.y); vec3 b=(uOrtU*.35+uOrtA*.5+uGunesR*.05)*(.45+.5*n)+vec3(1.,.7,.42)*uGece*.22*step(.62,krm(floor(vec2(a*42.,R.y*60.))))*step(-.02,R.y); return mix(s,b,k); }
vec3 parla(vec3 P, vec3 N, vec3 V, float ro, float f0, float gol){ // güneş + yakın lambaların parıltısı
  float a=max(ro*ro,.004),a2=a*a; vec3 H=normalize(uGunes+V); float nh=max(dot(N,H),0.),d=nh*nh*(a2-1.)+1.; float F=f0+(1.-f0)*pow(1.-max(dot(V,H),0.),5.); vec3 s=uGunesR*gol*max(dot(N,uGunes),0.)*min(a2/(3.14*d*d)*.25,60.)*F/max(.12,dot(N,V));
  if(uGece>0.) for(int i=0;i<${YAKIN_LAMBA};i++){ vec3 L=uYakP[i].xyz-P; float l2=dot(L,L); if(uYakP[i].w<=0.||l2>3600.) continue; L*=inversesqrt(l2); H=normalize(L+V); nh=max(dot(N,H),0.); d=nh*nh*(a2-1.)+1.; F=f0+(1.-f0)*pow(1.-max(dot(V,H),0.),5.); s+=uYakR[i]*uGece*min(a2/(3.14*d*d),220.)*F*uYakP[i].w*(1.-l2/3600.)/(l2+18.); } return s; }
`;
// malzeme fabrikası: ortak değişkenler paylaşılır
export function malzeme(o) {
  const m = new THREE.ShaderMaterial({ uniforms: Object.assign({}, U, o.uniforms || {}), vertexShader: 'precision highp float; precision highp int;\n' + o.vertexShader, fragmentShader: ORTAK + o.fragmentShader, side: o.side ?? THREE.FrontSide, transparent: !!o.transparent, depthWrite: o.depthWrite ?? true, depthTest: o.depthTest ?? true, blending: o.blending ?? THREE.NormalBlending, polygonOffset: !!o.polygonOffset, polygonOffsetFactor: o.pof || 0, polygonOffsetUnits: o.pou || 0, defines: o.defines || {} });
  m.toneMapped = false; return m;
}
// ---------- gün döngüsü: güneş yüksekliğine göre anahtar kareler
const A = [ // derece, tepe, ufuk, hale, güneş/ay, ortam üst, ortam alt, pozlama, lamba
  [-18, [.0045, .0075, .017], [.017, .021, .034], [0, 0, 0], [.036, .048, .076], [.034, .044, .072], [.026, .026, .032], 1.6, 1],
  [-10, [.008, .014, .036], [.040, .040, .062], [.05, .025, .02], [.034, .044, .070], [.042, .053, .086], [.029, .029, .035], 1.55, 1],
  [-5, [.028, .050, .125], [.21, .135, .13], [.36, .15, .06], [.006, .007, .012], [.075, .095, .155], [.040, .040, .048], 1.32, 1],
  [-1, [.075, .13, .28], [.56, .31, .21], [.95, .38, .12], [.25, .09, .03], [.16, .19, .28], [.085, .075, .075], 1.14, .8],
  [3, [.125, .22, .45], [.86, .55, .34], [1.25, .58, .20], [1.65, .82, .32], [.28, .33, .45], [.17, .14, .115], 1.0, .12],
  [9, [.145, .29, .62], [.80, .69, .58], [1.05, .66, .34], [2.65, 1.85, 1.12], [.37, .46, .62], [.24, .205, .165], .92, 0],
  [20, [.145, .32, .74], [.68, .77, .86], [.70, .56, .42], [3.15, 2.65, 2.05], [.43, .56, .78], [.29, .265, .22], .84, 0],
  [45, [.125, .31, .79], [.60, .75, .93], [.50, .46, .40], [3.45, 3.15, 2.72], [.46, .61, .87], [.33, .31, .27], .80, 0],
  [90, [.12, .30, .79], [.58, .74, .93], [.5, .46, .4], [3.5, 3.2, 2.8], [.46, .61, .87], [.33, .31, .27], .80, 0]];
const gri = (a, k, t) => { const l = a[0] * .3 + a[1] * .5 + a[2] * .2; return a.map((x, i) => (x + (l * t[i] - x) * k)); };
export const DURUM = { saat: 10.5, yagis: 0, bulut: .35, sis: 0, poz: 1, elev: 40, lamba: 0 };
export function gunGuncelle(s) {
  const enl = 40.98 * Math.PI / 180, dek = 16 * Math.PI / 180, t = (s.saat - 12.65) / 24 * Math.PI * 2, sy = Math.sin(enl) * Math.sin(dek) + Math.cos(enl) * Math.cos(dek) * Math.cos(t), el = Math.asin(sy), az = Math.atan2(-Math.sin(t) * Math.cos(dek), Math.cos(enl) * Math.sin(dek) - Math.sin(enl) * Math.cos(dek) * Math.cos(t)), e = el * 180 / Math.PI; s.elev = e;
  let i = 0; while (i < A.length - 2 && A[i + 1][0] < e) i++; const a = A[i], b = A[i + 1], k = Math.min(1, Math.max(0, (e - a[0]) / (b[0] - a[0]))), kar = j => a[j].map((x, q) => x + (b[j][q] - x) * k), B = Math.min(1, Math.max(0, (s.bulut - .45) / .5));
  const gunduz = Math.min(1, Math.max(0, (e + 6) / 12)); let tepe = kar(1), ufuk = kar(2), hale = kar(3), gun = kar(4), ou = kar(5), oa = kar(6); tepe = gri(tepe, B * .9, [1.25, 1.3, 1.4]).map(x => x * (1 - .25 * B)); ufuk = gri(ufuk, B * .85, [.92, .97, 1.05]).map(x => x * (1 - .38 * B)); hale = hale.map(x => x * (1 - .93 * B)); gun = gun.map(x => x * (1 - .94 * B)); ou = gri(ou, B * .7, [.98, 1, 1.05]).map(x => x * (1 - .18 * B)); oa = oa.map(x => x * (1 - .15 * B));
  const S = U.uGunes.value, sv = [Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)]; const ay = U.uAy.value.set(-sv[0] * .7 + .25, Math.max(.35, -sv[1] + .25), -sv[2] * .7 - .3).normalize(); s.gece = e < -3.2; if (s.gece) S.copy(ay); else S.set(sv[0], Math.max(sv[1], .035), sv[2]).normalize();
  U.uGok.value.fromArray(tepe); U.uUfuk.value.fromArray(ufuk); U.uHale.value.fromArray(s.gece ? [.012, .014, .02] : hale); U.uGunesR.value.fromArray(gun); U.uOrtU.value.fromArray(ou); U.uOrtA.value.fromArray(oa); U.uAyR.value = Math.max(0, Math.min(1, (-e - 2) / 8)) * (1 - B);
  s.lamba = Math.min(1, Math.max(a[8] + (b[8] - a[8]) * k, B > .8 && e < 14 ? .5 : 0)); U.uGece.value = s.lamba; s.poz = (a[7] + (b[7] - a[7]) * k) * (1 + .12 * B * gunduz); const h = s.saat; U.uAksam.value = s.lamba * (h > 16 ? 1 - .35 * Math.max(0, Math.min(1, (h - 22) / 2)) : h < 5 ? .22 + .43 * Math.max(0, 1 - h) : .4); U.uDukkan.value = (h > 8 && h < 22.5) ? 1 : h < 1 ? .4 : .22; U.uIsikK.value = .9 + 2.4 * s.lamba; U.uBulut.value = s.bulut; U.uSis.value.x = 4.5e-5 + s.sis * 9e-4 + s.yagis * 3.2e-4 + B * 4e-5; U.uYagmur.value = s.yagis; U.uGolK.value = gun[0] < .01 ? 0 : 1 - .75 * B;
}
// ---------- gölge haritaları (yakın: araç ve kabin, uzak: cadde)
export class Golgeler {
  constructor(r, n, f) {
    this.r = r; const rt = s => { const d = new THREE.DepthTexture(s, s, THREE.UnsignedIntType); d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; const t = new THREE.WebGLRenderTarget(s, s, { depthTexture: d, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, format: THREE.RedFormat, generateMipmaps: false }); return t; };
    this.n = rt(n); this.f = rt(f); U.uGolN.value = this.n.depthTexture; U.uGolF.value = this.f.depthTexture; U.uGolT.value.set(1 / n, 1 / f, .012, .16); this.kn = new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 400); this.kf = this.kn.clone(); this.kn.layers.set(2); this.kf.layers.set(3); this.sayac = 0; this.bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
    this.fark = 1e9; this.son = new V3(); this.sonG = new V3();
  }
  _kur(k, m, yar, uz, hedef, n, otur, S = U.uGunes.value) { // otur: dünya teksellerine oturt (titreşimsiz gölge)
    k.left = k.bottom = -yar; k.right = k.top = yar; k.near = 1; k.far = uz * 2; k.up.set(Math.abs(S.y) > .99 ? 1 : 0, Math.abs(S.y) > .99 ? 0 : 1, 0); k.position.copy(hedef).addScaledVector(S, uz); k.lookAt(hedef); k.updateMatrixWorld();
    if (otur) { const e = k.matrixWorld.elements, t = 2 * yar / n; for (const c of [0, 4]) { const d = hedef.x * e[c] + hedef.y * e[c + 1] + hedef.z * e[c + 2], f = Math.round(d / t) * t - d; k.position.x += e[c] * f; k.position.y += e[c + 1] * f; k.position.z += e[c + 2] * f; } k.updateMatrixWorld(); }
    k.matrixWorldInverse.copy(k.matrixWorld).invert(); k.updateProjectionMatrix(); m.multiplyMatrices(this.bias, k.projectionMatrix).multiply(k.matrixWorldInverse);
  }
  ciz(sahne, yakin, yarY, uzak, yarU, zorla, lamba = null) { // lamba: gece yakın haritanın bakacağı yön
    U.uGolL.value = lamba ? 1 : 0; if (U.uGolK.value <= 0 && !lamba) return; const r = this.r, e = r.getRenderTarget(), S = U.uGunes.value, ac = r.autoClear; r.autoClear = true; const sm = sahne.matrixWorldAutoUpdate; sahne.matrixWorldAutoUpdate = false;
    this._kur(this.kn, U.uGolNM.value, yarY, 160, yakin, this.n.width, false, lamba || undefined); r.setRenderTarget(this.n); r.render(sahne, this.kn);
    if (U.uGolK.value > 0 && (zorla || ++this.sayac >= this.aralik || this.son.distanceTo(uzak) > yarU * .12 || this.sonG.distanceTo(S) > .01)) { this.sayac = 0; this.son.copy(uzak); this.sonG.copy(S); this._kur(this.kf, U.uGolFM.value, yarU, 420, uzak, this.f.width, true); r.setRenderTarget(this.f); r.render(sahne, this.kf); }
    r.setRenderTarget(e); r.autoClear = ac; sahne.matrixWorldAutoUpdate = sm;
  }
}
Golgeler.prototype.aralik = 8;
export const golgeMat = (() => { const y = (vs, o = {}) => { const m = new THREE.ShaderMaterial({ vertexShader: 'precision highp float; precision highp int;\n' + vs, fragmentShader: o.fs || 'precision highp float; void main(){ gl_FragColor=vec4(1.); }', uniforms: o.u || {}, side: o.side ?? THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 4 }); m.colorWrite = false; return m; }; return { y, duz: y('void main(){ gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }'), ornek: y('void main(){ gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.); }') }; })();
void C3;
