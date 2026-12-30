// Paket okuyucu + Altınordu coğrafyası (yükseklik, kıyı, yol ağı). Hem ana iş parçacığında hem işçide kullanılır.
const TUR = { i8: Int8Array, u8: Uint8Array, i16: Int16Array, u16: Uint16Array, i32: Int32Array, u32: Uint32Array, f32: Float32Array };

export async function paketOku(url, ilerleme) {
  const r = await fetch(url);
  if (!r.ok) throw new Error('Veri yüklenemedi: ' + url + ' (' + r.status + ')');
  let ham;
  if (ilerleme && r.body) {
    const toplam = +r.headers.get('content-length') || 0, ok = r.body.getReader(), par = [];
    let n = 0;
    for (;;) { const { done, value } = await ok.read(); if (done) break; par.push(value); n += value.length; ilerleme(n, toplam); }
    ham = new Uint8Array(n); let o = 0; for (const p of par) { ham.set(p, o); o += p.length; }
  } else ham = new Uint8Array(await r.arrayBuffer());
  let buf = ham.buffer;
  if (ham[0] === 0x1f && ham[1] === 0x8b) buf = await new Response(new Blob([ham]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  return paketAc(buf);
}
export function paketAc(buf) {
  const hl = new DataView(buf).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl))), b = 4 + hl, o = { m: h.m };
  for (const [ad, t, of, n] of h.s) o[ad] = new TUR[t](buf, b + of, n);
  return o;
}

export const CH = 256, RG = 4096;
export const BAY = { baglanti: 1, kopru: 2, tunel: 4, tek: 8, sehir: 16, cift: 32 };
export const karma = (x, y) => { let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
export function rasgele(t) { let a = t >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let x = Math.imul(a ^ (a >>> 15), 1 | a); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }
export const sik = (v, a, b) => v < a ? a : v > b ? b : v;
export const yumusak = (a, b, x) => { x = sik((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };

export class Cografya {
  constructor(p) {
    const m = p.m; this.m = m;[this.X0, this.X1, this.Y0, this.Y1] = m.w;
    // yükseklik (32 m, dm)
    const [W, H] = m.dem; this.W = W; this.H = H; const d = p.dem, z = this.dem = new Int16Array(W * H);
    for (let r = 0, i = 0, bas = 0; r < H; r++) { bas += d[i]; let v = bas; z[i++] = v; for (let c = 1; c < W; c++) { v += d[i]; z[i++] = v; } }
    // kıyı ve ırmak mesafe alanları (16 m, 0.5 m)
    const [sw, sh] = m.sdf; this.sw = sw; this.sh = sh;
    const coz = a => { const o = new Int8Array(sw * sh); for (let r = 0, i = 0; r < sh; r++) { let v = 0; for (let c = 0; c < sw; c++, i++) { v = (v + a[i]) & 255; o[i] = v; } } return o; };
    this.sdf = coz(p.sdf); this.rdf = coz(p.rdf); this.wc = p.wc;
    // yol ağı
    const ne = m.ne; this.ne = ne; this.nn = m.nn; this.eA = p.eA; this.eB = p.eB; this.eC = p.eC; this.eF = p.eF; this.eN = p.eN; this.eL = p.eL; this.eK = p.eK;
    this.hw = new Float32Array(ne); for (let i = 0; i < ne; i++) this.hw[i] = p.eW[i] / 20;
    this.nx = new Float32Array(m.nn); this.ny = new Float32Array(m.nn); this.nh = new Float32Array(m.nn);
    for (let i = 0; i < m.nn; i++) { this.nx[i] = p.nx[i * 2] / 100; this.ny[i] = p.nx[i * 2 + 1] / 100; this.nh[i] = p.nh[i] / 100; }
    const eo = this.eo = new Uint32Array(ne + 1); for (let i = 0; i < ne; i++) eo[i + 1] = eo[i] + p.eK[i];
    const np = eo[ne], px = this.px = new Float32Array(np), py = this.py = new Float32Array(np), pz = this.pz = new Float32Array(np), ps = this.ps = new Float32Array(np);
    const nd = np - ne; this.el = new Float32Array(ne);
    for (let i = 0, k = 0; i < ne; i++) {
      let x = p.p0[i * 3], y = p.p0[i * 3 + 1], h = p.p0[i * 3 + 2], o = eo[i], s = 0; px[o] = x / 100; py[o] = y / 100; pz[o] = h / 100;
      for (let j = o + 1; j < eo[i + 1]; j++, k++) { x += p.pd[k]; y += p.pd[k + nd]; h += p.pd[k + 2 * nd]; px[j] = x / 100; py[j] = y / 100; pz[j] = h / 100; s += Math.hypot(px[j] - px[j - 1], py[j] - py[j - 1]); ps[j] = s; }
      this.el[i] = s;
    }
    this.ad = m.names; this.sinif = m.cls;
    this._izgara();
  }
  // yol parçaları için 64 m'lik uzaysal dizin
  _izgara() {
    const G = 64, gw = this.gw = Math.ceil((this.X1 - this.X0) / G), gh = this.gh = Math.ceil((this.Y1 - this.Y0) / G), say = new Uint32Array(gw * gh + 1), { px, py, eo, ne } = this;
    const gez = f => { for (let e = 0; e < ne; e++) for (let j = eo[e]; j < eo[e + 1] - 1; j++) { const a = Math.min(px[j], px[j + 1]), b = Math.max(px[j], px[j + 1]), c = Math.min(py[j], py[j + 1]), d = Math.max(py[j], py[j + 1]); for (let y = sik((c - this.Y0) / G | 0, 0, gh - 1); y <= sik((d - this.Y0) / G | 0, 0, gh - 1); y++) for (let x = sik((a - this.X0) / G | 0, 0, gw - 1); x <= sik((b - this.X0) / G | 0, 0, gw - 1); x++) f(y * gw + x, e, j); } };
    gez(c => say[c + 1]++); for (let i = 0; i < gw * gh; i++) say[i + 1] += say[i];
    const E = this.gE = new Uint16Array(say[gw * gh]), J = this.gJ = new Uint32Array(say[gw * gh]), p = say.slice(); gez((c, e, j) => { const k = p[c]++; E[k] = e; J[k] = j; }); this.gs = say;
  }
  h0(x, y) { // ham arazi (yumuşak ikinci derece örnekleme)
    const W = this.W, z = this.dem; let u = (x - this.X0) / 32, v = (this.Y1 - y) / 32; u = sik(u, 1, W - 2.001); v = sik(v, 1, this.H - 2.001);
    const c = Math.floor(u + .5), r = Math.floor(v + .5), a = u - c, b = v - r, w0 = .5 * (.5 - a) ** 2, w1 = .75 - a * a, w2 = .5 * (.5 + a) ** 2, q0 = .5 * (.5 - b) ** 2, q1 = .75 - b * b, q2 = .5 * (.5 + b) ** 2;
    const i = r * W + c; return ((z[i - W - 1] * w0 + z[i - W] * w1 + z[i - W + 1] * w2) * q0 + (z[i - 1] * w0 + z[i] * w1 + z[i + 1] * w2) * q1 + (z[i + W - 1] * w0 + z[i + W] * w1 + z[i + W + 1] * w2) * q2) / 10;
  }
  _sd(A, x, y) { const W = this.sw; let u = sik((x - this.X0) / 16, 0, W - 1.001), v = sik((this.Y1 - y) / 16, 0, this.sh - 1.001); const c = u | 0, r = v | 0; u -= c; v -= r; const i = r * W + c; return ((A[i] * (1 - u) + A[i + 1] * u) * (1 - v) + (A[i + W] * (1 - u) + A[i + W + 1] * u) * v) / 2; }
  kiyi(x, y) { return this._sd(this.sdf, x, y); }   // + kara, - deniz (metre)
  irmak(x, y) { return this._sd(this.rdf, x, y); }
  suSeviye(x, y) { return Math.max(.12, this.h0(x, y) - 1.9); }
  arazi(x, y) { // kıyı ve ırmak biçimlendirmeli arazi
    let h = this.h0(x, y); const d = this.kiyi(x, y);
    if (d < 40) h = d <= 0 ? Math.max(-7, d * .22) : Math.min(h, d * .22 + h * yumusak(4, 40, d));
    const r = this.irmak(x, y);
    if (r < 22 && d > -4) { const s = this.suSeviye(x, y); h = r <= 0 ? s + Math.max(-2.2, r * .35) : Math.min(h, s + r * .28 + (h - s) * yumusak(3, 22, r)); }
    return h;
  }
  ortu(x, y) { const c = sik(Math.round((x - this.X0) / 32), 0, this.W - 1), r = sik(Math.round((this.Y1 - y) / 32), 0, this.H - 1); return this.wc[r * this.W + c]; }
  // yakın yollardan ağırlıklı kot. sonuç: {h: yol kotu, d: en yakın yol kenarına mesafe, w}
  yolKot(x, y, o, hepsi = false) {
    const { px, py, pz, gw, gh, gs, gE, gJ, hw, eF } = this, G = 64, R = 46; let sw = 0, sh = 0, dm = 1e9, em = -1, jm = 0, tm = 0;
    const x0 = sik((x - R - this.X0) / G | 0, 0, gw - 1), x1 = sik((x + R - this.X0) / G | 0, 0, gw - 1), y0 = sik((y - R - this.Y0) / G | 0, 0, gh - 1), y1 = sik((y + R - this.Y0) / G | 0, 0, gh - 1);
    for (let cy = y0; cy <= y1; cy++) for (let cx = x0; cx <= x1; cx++) {
      const c = cy * gw + cx;
      for (let k = gs[c]; k < gs[c + 1]; k++) {
        const e = gE[k]; if (!hepsi && (eF[e] & 6)) continue; const j = gJ[k], ax = px[j], ay = py[j], bx = px[j + 1] - ax, by = py[j + 1] - ay; let t = ((x - ax) * bx + (y - ay) * by) / (bx * bx + by * by + 1e-9); t = t < 0 ? 0 : t > 1 ? 1 : t;
        const dx = x - ax - bx * t, dy = y - ay - by * t, dd = dx * dx + dy * dy; if (dd > R * R) continue; const d = Math.sqrt(dd) - hw[e], de = d > 0 ? d : 0;
        if (d < dm) { dm = d; em = e; jm = j; tm = t; }
        const q = de + .6, w = 1 / (q * q * q); sw += w; sh += w * (pz[j] + (pz[j + 1] - pz[j]) * t);
      }
    }
    o.d = dm; o.e = em; o.j = jm; o.t = tm; o.h = sw > 0 ? sh / sw : 0; return o;
  }
  // düzeltilmiş zemin kotu: yollara uyan arazi
  zemin(x, y, o = this._o || (this._o = {})) {
    const h = this.arazi(x, y); this.yolKot(x, y, o); if (o.d > 46) return h;
    const seh = this.eF[o.e] & 16, k = seh ? yumusak(5, 44, o.d) : yumusak(1.5, 15, o.d); let q = o.h + (h - o.h) * k;
    const d = this.kiyi(x, y); if (d < 9 && o.d > 1) q = Math.min(q, h + (q - h) * yumusak(0, 9, d) * (1 - yumusak(1, 9, o.d) * .3)); return q;
  }
  // kenar üzerinde s mesafesindeki nokta (yön=1 ise ters)
  nokta(e, s, yon, o) {
    const L = this.el[e]; let q = yon ? L - s : s; q = sik(q, 0, L); let a = this.eo[e], b = this.eo[e + 1] - 1; const { ps, px, py, pz } = this;
    while (b - a > 1) { const m = (a + b) >> 1; if (ps[m] <= q) a = m; else b = m; }
    const l = ps[b] - ps[a] || 1e-6, t = (q - ps[a]) / l, k = yon ? -1 : 1; o.x = px[a] + (px[b] - px[a]) * t; o.y = py[a] + (py[b] - py[a]) * t; o.z = pz[a] + (pz[b] - pz[a]) * t; o.dx = (px[b] - px[a]) / l * k; o.dy = (py[b] - py[a]) / l * k; o.e = (pz[b] - pz[a]) / l * k; return o;
  }
}
// ---------- şerit ortası ve hat güzergâhı örnekleri
export function serit(g, e, kac = 0) { const hw = g.hw[e]; if (g.eF[e] & 8) { const n = Math.max(1, Math.round(2 * hw / 3.5)); return hw - (Math.min(kac, n - 1) + .5) * 2 * hw / n; } const n = Math.max(1, Math.round(hw / 3.5)); return n === 1 ? Math.min(1.95, hw * .5) : hw - (Math.min(kac, n - 1) + .5) * hw / n; }
export function hatNokta(g, yon) {
  const X = [], Y = [], Z = [], S = [], E = [], o = {}; let top = 0;
  for (const q of yon.e) { const e = q >> 1, ters = q & 1, L = g.el[e], of = serit(g, e), n = Math.max(1, Math.ceil(L / 5)); for (let i = 0; i < n; i++) { const s = L * (i + .5) / n; g.nokta(e, s, ters, o); X.push(o.x + o.dy * of); Y.push(o.y - o.dx * of); Z.push(o.z); S.push(top + s); E.push(e); } top += L; }
  for (let t = 0; t < 3; t++) { const a = X.slice(), b = Y.slice(); for (let i = 1; i < X.length - 1; i++) { X[i] = (a[i - 1] + a[i] * 2 + a[i + 1]) / 4; Y[i] = (b[i - 1] + b[i] * 2 + b[i + 1]) / 4; } }
  return { X, Y, Z, S, E, top };
}
