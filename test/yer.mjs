import fs from 'fs';import zlib from 'zlib';import {paketAc,Cografya} from '../js/veri.js';
const D=new URL('../data/',import.meta.url).pathname;globalThis.fetch=async u=>{const f=D+String(u).split('/').pop();return new Response(fs.readFileSync(f));};
const src=fs.readFileSync(new URL('../js/isci.js',import.meta.url).pathname,'utf8');console.error(src.slice(0,900));
const {islem}=await import(new URL('../js/isci.js',import.meta.url).pathname);
const b=zlib.gunzipSync(fs.readFileSync(D+'temel.bin'));const ab=b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength);const uz=zlib.gunzipSync(fs.readFileSync(D+'uzak.bin'));const um=paketAc(uz.buffer.slice(uz.byteOffset,uz.byteOffset+uz.byteLength)).m;
const mod=await import(new URL('../js/parca.js',import.meta.url).pathname);await islem({t:'bas',buf:ab,kok:'file://'+D,bolge:um.bolge});
const P=Object.values(mod).find(c=>c.prototype&&c.prototype.ozelPlan);const g=new Cografya(paketAc(ab));const p=new P(g,'file://'+D,um.bolge);const o=await p.ozelPlan();
for(const k in o){let A=0,x=0,y=0;for(const q of o[k]){const n=q.P.length/2;let a=0,cx=0,cy=0;for(let i=0;i<n;i++){const j=(i+1)%n,w=q.P[i*2]*q.P[j*2+1]-q.P[j*2]*q.P[i*2+1];a+=w;cx+=(q.P[i*2]+q.P[j*2]);cy+=(q.P[i*2+1]+q.P[j*2+1]);}a=Math.abs(a/2);A+=a;x+=cx/n/2*a;y+=cy/n/2*a;}console.log(k,(x/A)|0,(y/A)|0);}
const f=g.ad.map((a,i)=>[a,i]).filter(a=>/fidang/i.test(a[0]));console.log(f);for(const [a,i] of f){for(let e=0;e<g.ne;e++)if(g.eN[e]===i){const q={};g.nokta(e,g.el[e]/2,0,q);console.log(a,q.x|0,q.y|0,g.el[e]|0);}}
