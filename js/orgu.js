// Üçgen örgü kurucu. Plan düzlemi: x doğu, y kuzey, h yukarı. Üç boyutta (x, h, -y).
export const BOY = [5, 5, 5, 2, 2, 2, 3, 3, 3, 6, 3.2, 3.2, 2.4, 5, 2, 3.2, 3.2, 2, 3.2, 3.2, 3.2, 3.2, 3.2, 3.2, 3.2, 3.2, 3.2, 3.2, 3.2, 3.2, 4, 4, 4, 4, 4, 4, 4, 2, 3.2, 3];
export const K = { ASFALT: 0, ASFALT2: 1, BETON: 2, PARKE: 3, KALDIRIM: 4, TASDUVAR: 5, CIM: 6, TOPRAK: 7, KUM: 8, KAYA: 9, SIVA: 10, BLOK: 11, KIREMIT: 12, TERAS: 13, TRAPEZ: 14, AHSAP: 15, TAS: 16, PARKE2: 17, W1: 18, W2: 19, W3: 20, W4: 21, W5: 22, W6: 23, W7: 24, W8: 25, CAM: 26, OKUL: 27, CAMI: 28, HASTANE: 29, MARKET: 30, KAFE: 31, KEPENK: 32, ECZANE: 33, GIYIM: 34, GIRIS: 35, SANAYI: 36, TRIBUN: 37, KOYEV: 38, CIMHALI: 39 };
// bayraklar: 1 pencere (gece yanar), 2 zemin (ıslanır), 4 kendinden ışıklı, 8 parlak metal/cam, 16 vitrin
// 32: gece projektörle aydınlanan özel yapı yüzeyi
export const B_PENCERE = 1, B_ZEMIN = 2, B_ISIK = 4, B_PARLAK = 8, B_VITRIN = 16, B_SEL = 32;

export class Orgu {
  constructor(n = 6144) { this.kap = n; this.kapI = n * 2; this.nv = 0; this.ni = 0; this.P = new Float32Array(n * 3); this.N = new Int8Array(n * 4); this.U = new Float32Array(n * 2); this.C = new Uint8Array(n * 4); this.D = new Uint8Array(n * 4); this.I = new Uint32Array(this.kapI); this.r = this.g = this.b = 255; this.a = 0; this.kat = 10; this.bay = 0; this.oran = 0; this.yer = 0; this.sel = 0; }
  _b(A, n) { const B = new A.constructor(n); B.set(A); return B; }
  _v() { if (this.nv >= this.kap) { const n = this.kap *= 2; this.P = this._b(this.P, n * 3); this.N = this._b(this.N, n * 4); this.U = this._b(this.U, n * 2); this.C = this._b(this.C, n * 4); this.D = this._b(this.D, n * 4); } }
  renk(c, a) { this.r = c[0]; this.g = c[1]; this.b = c[2]; if (a !== undefined) this.a = a; return this; }
  mal(kat, bay = 0, oran = 0) { this.kat = kat; this.bay = this.sel && !(bay & 6) ? bay | 32 : bay; this.oran = this.sel && !(bay & 17) ? this.sel : oran; return this; }
  v(x, y, h, nx, ny, nh, u, w) {
    this._v(); const i = this.nv++, p = i * 3, q = i * 4, d = h - this.yer;
    this.P[p] = x; this.P[p + 1] = h; this.P[p + 2] = -y; this.N[q] = nx * 127; this.N[q + 1] = nh * 127; this.N[q + 2] = -ny * 127; this.U[i * 2] = u; this.U[i * 2 + 1] = w;
    this.C[q] = this.r; this.C[q + 1] = this.g; this.C[q + 2] = this.b; this.C[q + 3] = this.a; this.D[q] = this.kat; this.D[q + 1] = d < 0 ? 0 : d > 63 ? 252 : d * 4; this.D[q + 2] = this.bay; this.D[q + 3] = this.oran; return i;
  }
  t(a, b, c) { if (this.ni + 3 > this.kapI) this.I = this._b(this.I, this.kapI *= 2); this.I[this.ni++] = a; this.I[this.ni++] = b; this.I[this.ni++] = c; }
  q(a, b, c, d) { this.t(a, b, c); this.t(a, c, d); }
  // a->b yönünde duvar; dış yüz yönün sağında
  duvar(ax, ay, bx, by, h0, h1, u0, u1, v0, v1, ha = 0, hb = 0) {
    const dx = bx - ax, dy = by - ay, l = Math.hypot(dx, dy) || 1, nx = dy / l, ny = -dx / l;
    this.q(this.v(ax, ay, h0 + ha, nx, ny, 0, u0, v0), this.v(bx, by, h0 + hb, nx, ny, 0, u1, v0), this.v(bx, by, h1, nx, ny, 0, u1, v1), this.v(ax, ay, h1, nx, ny, 0, u0, v1));
  }
  // yönlü kutu: merkez (cx,cy), yön (dx,dy) boyunca w, dik d, tabandan h yükseklik. yuz: 1 ön 2 sağ 4 arka 8 sol 16 üst 32 alt
  kutu(cx, cy, h0, w, d, h, dx = 1, dy = 0, yuz = 31, tb = BOY[this.kat]) {
    const px = -dy, py = dx, a = w / 2, b = d / 2, X = (s, t) => cx + dx * a * s + px * b * t, Y = (s, t) => cy + dy * a * s + py * b * t, h1 = h0 + h, U = w / tb, V = d / tb, H = h / tb;
    if (yuz & 1) this.duvar(X(-1, -1), Y(-1, -1), X(1, -1), Y(1, -1), h0, h1, 0, U, 0, H); if (yuz & 2) this.duvar(X(1, -1), Y(1, -1), X(1, 1), Y(1, 1), h0, h1, 0, V, 0, H);
    if (yuz & 4) this.duvar(X(1, 1), Y(1, 1), X(-1, 1), Y(-1, 1), h0, h1, 0, U, 0, H); if (yuz & 8) this.duvar(X(-1, 1), Y(-1, 1), X(-1, -1), Y(-1, -1), h0, h1, 0, V, 0, H);
    if (yuz & 16) this.q(this.v(X(-1, -1), Y(-1, -1), h1, 0, 0, 1, 0, 0), this.v(X(1, -1), Y(1, -1), h1, 0, 0, 1, U, 0), this.v(X(1, 1), Y(1, 1), h1, 0, 0, 1, U, V), this.v(X(-1, 1), Y(-1, 1), h1, 0, 0, 1, 0, V));
    if (yuz & 32) this.q(this.v(X(-1, 1), Y(-1, 1), h0, 0, 0, -1, 0, 0), this.v(X(1, 1), Y(1, 1), h0, 0, 0, -1, U, 0), this.v(X(1, -1), Y(1, -1), h0, 0, 0, -1, U, V), this.v(X(-1, -1), Y(-1, -1), h0, 0, 0, -1, 0, V));
  }
  silindir(cx, cy, h0, h1, r0, r1, n = 12, kapak = false, tb = BOY[this.kat], a0 = 0, a1 = Math.PI * 2) {
    const s = this.nv, k = (r0 - r1) / ((h1 - h0) || 1), l = Math.hypot(1, k), L = (a1 - a0) * Math.max(r0, r1) / tb;
    for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n, c = Math.cos(a), t = Math.sin(a); this.v(cx + c * r0, cy + t * r0, h0, c / l, t / l, k / l, L * i / n, h0 / tb); this.v(cx + c * r1, cy + t * r1, h1, c / l, t / l, k / l, L * i / n, h1 / tb); }
    for (let i = 0; i < n; i++) { const a = s + i * 2; this.q(a, a + 2, a + 3, a + 1); }
    if (kapak) { const o = this.v(cx, cy, h1, 0, 0, 1, 0, 0), b = this.nv; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; this.v(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1, h1, 0, 0, 1, Math.cos(a) * r1 / tb, Math.sin(a) * r1 / tb); } for (let i = 0; i < n; i++) this.t(o, b + i, b + i + 1); }
  }
  // dönel yüzey: [[yarıçap, kot],...] aşağıdan yukarı
  donel(cx, cy, h, pr, n = 16, tb = BOY[this.kat], a0 = 0, a1 = Math.PI * 2) {
    const m = pr.length, s = this.nv; let L = 0;
    for (let j = 0; j < m; j++) {
      const p = pr[Math.max(0, j - 1)], q = pr[Math.min(m - 1, j + 1)], tr = q[0] - p[0], th = q[1] - p[1], l = Math.hypot(tr, th) || 1; if (j) L += Math.hypot(pr[j][0] - pr[j - 1][0], pr[j][1] - pr[j - 1][1]);
      for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n, c = Math.cos(a), t = Math.sin(a); this.v(cx + c * pr[j][0], cy + t * pr[j][0], h + pr[j][1], c * th / l, t * th / l, -tr / l, i / n * Math.max(1, Math.round((a1 - a0) * pr[0][0] / tb)), L / tb); }
    }
    for (let j = 0; j < m - 1; j++) for (let i = 0; i < n; i++) { const a = s + j * (n + 1) + i, b = a + n + 1; this.q(a, a + 1, b + 1, b); }
  }
  kubbe(cx, cy, h, r, yk = 1, n = 20, m = 7) { const p = []; for (let j = 0; j <= m; j++) { const a = j / m * Math.PI / 2; p.push([Math.cos(a) * r, Math.sin(a) * r * yk]); } this.donel(cx, cy, h, p, n); }
  // düz çokgen (saat yönü tersine), kot fonksiyon ya da sayı
  yatay(P, h, tb = BOY[this.kat], ox = 0, oy = 0) { const n = P.length / 2, s = this.nv, f = typeof h === 'function'; for (let i = 0; i < n; i++) this.v(P[i * 2], P[i * 2 + 1], f ? h(P[i * 2], P[i * 2 + 1]) : h, 0, 0, 1, (P[i * 2] + ox) / tb, (P[i * 2 + 1] + oy) / tb); for (const [a, b, c] of kulak(P)) this.t(s + a, s + b, s + c); }
  // bir eğri boyunca şerit: noktalar [x,y,h], sol/sağ ofset
  serit(L, a, b, dh, tb, uTile, ters) {
    const s = this.nv, n = L.length; let k = 0;
    for (let i = 0; i < n; i++) {
      const p = L[Math.max(0, i - 1)], q = L[Math.min(n - 1, i + 1)]; let dx = q[0] - p[0], dy = q[1] - p[1]; const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l; if (i) k += Math.hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1]);
      const nx = dy, ny = -dx; this.v(L[i][0] + nx * a, L[i][1] + ny * a, L[i][2] + dh, 0, 0, 1, uTile ? 0 : a / tb, k / tb); this.v(L[i][0] + nx * b, L[i][1] + ny * b, L[i][2] + dh, 0, 0, 1, uTile ? 1 : b / tb, k / tb);
    }
    for (let i = 0; i < n - 1; i++) { const c = s + i * 2; if (ters) this.q(c, c + 2, c + 3, c + 1); else this.q(c, c + 1, c + 3, c + 2); }
  }
  cikar() { const n = this.nv; return { P: this.P.slice(0, n * 3), N: this.N.slice(0, n * 4), U: this.U.slice(0, n * 2), C: this.C.slice(0, n * 4), D: this.D.slice(0, n * 4), I: n < 65536 ? new Uint16Array(this.I.subarray(0, this.ni)) : this.I.slice(0, this.ni) }; }
}
export function alan(P) { let s = 0; for (let i = 0, n = P.length; i < n; i += 2) { const j = (i + 2) % n; s += P[i] * P[j + 1] - P[j] * P[i + 1]; } return s / 2; }
// basit kulak kesme (delik yok)
export function kulak(P) {
  const n = P.length / 2, V = [], T = []; for (let i = 0; i < n; i++) V.push(i); const X = i => P[i * 2], Y = i => P[i * 2 + 1], cr = (a, b, c) => (X(b) - X(a)) * (Y(c) - Y(a)) - (Y(b) - Y(a)) * (X(c) - X(a));
  let g = 0;
  while (V.length > 3 && g < 4000) {
    let ok = false; const m = V.length;
    for (let i = 0; i < m; i++) {
      g++; const a = V[(i + m - 1) % m], b = V[i], c = V[(i + 1) % m]; if (cr(a, b, c) <= 1e-7) continue; let ic = false;
      for (const k of V) { if (k === a || k === b || k === c) continue; if (cr(a, b, k) > 1e-9 && cr(b, c, k) > 1e-9 && cr(c, a, k) > 1e-9) { ic = true; break; } }
      if (ic) continue; T.push([a, b, c]); V.splice(i, 1); ok = true; break;
    }
    if (!ok) { // yozlaşmış köşeyi at
      let bi = 0, bv = 1e18; for (let i = 0; i < V.length; i++) { const w = Math.abs(cr(V[(i + V.length - 1) % V.length], V[i], V[(i + 1) % V.length])); if (w < bv) { bv = w; bi = i; } } V.splice(bi, 1);
    }
  }
  if (V.length === 3 && cr(V[0], V[1], V[2]) > 0) T.push([V[0], V[1], V[2]]); return T;
}
// çokgeni açıortay boyunca kaydır (d>0 dışa)
export function kaydir(P, d) {
  const n = P.length / 2, o = new Array(n * 2);
  for (let i = 0; i < n; i++) {
    const a = (i + n - 1) % n, c = (i + 1) % n; let ax = P[i * 2] - P[a * 2], ay = P[i * 2 + 1] - P[a * 2 + 1], bx = P[c * 2] - P[i * 2], by = P[c * 2 + 1] - P[i * 2 + 1]; const la = Math.hypot(ax, ay) || 1, lb = Math.hypot(bx, by) || 1; ax /= la; ay /= la; bx /= lb; by /= lb;
    const nx = ay + by, ny = -ax - bx, k = Math.max(.35, 1 + ax * bx + ay * by); o[i * 2] = P[i * 2] + nx / k * d; o[i * 2 + 1] = P[i * 2 + 1] + ny / k * d;
  } return o;
}
// en küçük alanlı yönlü kutu (kenar yönleri üzerinden)
export function yonKutu(P) {
  const n = P.length / 2; let best = null;
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n; let dx = P[j * 2] - P[i * 2], dy = P[j * 2 + 1] - P[i * 2 + 1]; const l = Math.hypot(dx, dy); if (l < .8) continue; dx /= l; dy /= l; let a = 1e9, b = -1e9, c = 1e9, d = -1e9;
    for (let k = 0; k < n; k++) { const u = P[k * 2] * dx + P[k * 2 + 1] * dy, v = -P[k * 2] * dy + P[k * 2 + 1] * dx; a = Math.min(a, u); b = Math.max(b, u); c = Math.min(c, v); d = Math.max(d, v); }
    const A = (b - a) * (d - c); if (!best || A < best.A - 1e-3) { const u = (a + b) / 2, v = (c + d) / 2; best = { A, dx, dy, w: b - a, d: d - c, cx: u * dx - v * dy, cy: u * dy + v * dx }; }
  }
  if (!best) best = { A: 1, dx: 1, dy: 0, w: 1, d: 1, cx: P[0], cy: P[1] };
  if (best.w < best.d) { const { dx, dy, w, d } = best; best.dx = -dy; best.dy = dx; best.w = d; best.d = w; } return best;
}
export function icinde(P, x, y) { let c = false; for (let i = 0, n = P.length / 2, j = n - 1; i < n; j = i++) { const yi = P[i * 2 + 1], yj = P[j * 2 + 1]; if ((yi > y) !== (yj > y) && x < (P[j * 2] - P[i * 2]) * (y - yi) / (yj - yi) + P[i * 2]) c = !c; } return c; }
