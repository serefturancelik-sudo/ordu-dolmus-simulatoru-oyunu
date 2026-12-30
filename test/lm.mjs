import fs from 'fs'; import { paketAc, Cografya } from '../js/veri.js'; import { gunzipSync } from 'zlib';
const D=new URL('../data/',import.meta.url).pathname; const ac=f=>{ const b=gunzipSync(fs.readFileSync(D+f)); return paketAc(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)); };
const g=new Cografya(ac('temel.bin')); const o={};
for(const f of fs.readdirSync(D).filter(f=>f.startsWith('b_'))){ const p=ac(f); let b=0,v=0; for(let i=0;i<p.ix.length;i+=9){ const cx=p.ix[i],cy=p.ix[i+1],nb=p.ix[i+3]; for(let j=0;j<nb;j++,b++){ const q=p.bI.subarray(b*8,b*8+8),n=q[4]; let x=g.X0+cx*256,y=g.Y0+cy*256; const P=[]; for(let k=0;k<n;k++,v++){ x+=p.bV[v*2]/64; y+=p.bV[v*2+1]/64; P.push(+x.toFixed(1),+y.toFixed(1)); } if(q[6]) (o[q[6]]=o[q[6]]||[]).push({t:q[0],roof:q[1],f:q[2],shop:q[3],h2:q[7],P,z:+g.zemin(P[0],P[1]).toFixed(1)}); } } }
for(const k in o) for(const q of o[k]) console.log(k,'t',q.t,'roof',q.roof,'f',q.f,'h',q.h2/2,'z',q.z,'n',q.P.length/2,JSON.stringify(q.P));
