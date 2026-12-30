// Arka plan işçisi: dünya parçalarını ve özel yapıları üretir
import { paketAc, paketOku, Cografya } from './veri.js';
import { ParcaUretici } from './parca.js';
import { ozelUret } from './ozel.js';
let U = null, g = null;
export const aktar = o => { const t = new Set(), gez = v => { if (!v || typeof v !== 'object') return; if (ArrayBuffer.isView(v)) t.add(v.buffer); else for (const k in v) gez(v[k]); }; gez(o); return [...t]; };
export async function islem(m) {
  if (m.t === 'bas') { g = new Cografya(paketAc(m.buf)); U = new ParcaUretici(g, k => paketOku(m.kok + 'b_' + k + '.bin'), m.bolge); return { t: 'hazir' }; }
  if (m.t === 'parca') { await U.hazirla(m.cx, m.cy); return { t: 'parca', s: U.uret(m.cx, m.cy, m.det) }; }
  if (m.t === 'ozel') return { t: 'ozel', s: ozelUret(g, U, await U.ozelPlan()) };
}
if (typeof WorkerGlobalScope !== 'undefined' && self instanceof WorkerGlobalScope) self.onmessage = async e => { const m = e.data; try { const y = await islem(m); y.id = m.id; self.postMessage(y, aktar(y)); } catch (h) { self.postMessage({ t: 'hata', id: m.id, h: String(h && h.stack || h) }); } };
