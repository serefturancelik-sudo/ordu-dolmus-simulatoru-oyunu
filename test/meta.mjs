import fs from 'fs';import zlib from 'zlib';import {paketAc,Cografya} from '../js/veri.js';
const oku=f=>{let b=fs.readFileSync(f);if(b[0]==0x1f)b=zlib.gunzipSync(b);return paketAc(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength))};
const p=oku(new URL('../data/temel.bin',import.meta.url).pathname);const g=new Cografya(p),m=p.m;console.log(Object.keys(p),Object.keys(m),m.cls,m.ne,m.nn);
for(const r of m.rota)console.log(r.k,r.ad,r.uc,r.tur,r.renk,r.yon.map(y=>[y.ad,y.e.length,y.si.length,y.ss.length,JSON.stringify(y.si.slice(0,4)),JSON.stringify(y.ss.slice(0,4)),(y.e.reduce((a,e)=>a+g.el[e>>1],0)/1000).toFixed(2)].join('|')));
console.log(JSON.stringify(m.durak.slice(0,3)),JSON.stringify(m.isik).slice(0,900));console.log(Object.keys(m.harita),JSON.stringify(m.harita).slice(0,300));for(const k in m)console.log(k,JSON.stringify(m[k]).length,JSON.stringify(m[k]).slice(0,160));
const c={};for(let e=0;e<g.ne;e++){c[m.cls[g.eC[e]]]=(c[m.cls[g.eC[e]]]||0)+1}console.log(c);console.log([...g.eF.slice(0,30)],[...g.hw.slice(0,10)],[...g.eL.slice(0,10)]);
let mk=0;for(const r of m.rota)for(const y of r.yon)for(let i=1;i<y.e.length;i++){const A=y.e[i-1],B=y.e[i];const u=(A&1)?g.eA[A>>1]:g.eB[A>>1],v=(B&1)?g.eB[B>>1]:g.eA[B>>1];if(u!==v)mk++}console.log('kopuk',mk);
