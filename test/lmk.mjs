import fs from 'fs';import zlib from 'zlib';import {paketAc} from '../js/veri.js';
let n={};for(const f of fs.readdirSync(new URL('../data',import.meta.url).pathname).filter(f=>/^b_/.test(f))){let b=zlib.gunzipSync(fs.readFileSync(new URL('../data/',import.meta.url).pathname+f));const p=paketAc(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength));n[f]=[Object.keys(p.m),JSON.stringify(p.m).slice(0,300)];}
console.log(Object.keys(n).length,Object.entries(n).slice(0,2));
