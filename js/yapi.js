// Bina üretici: gerçek taban çokgeninden Karadeniz kenti cepheleri
import { K, BOY, B_PENCERE, B_VITRIN, B_PARLAK, B_ISIK, kulak, kaydir, yonKutu, alan } from './orgu.js';
const RENK = [[242, 236, 221], [241, 241, 237], [243, 232, 206], [236, 217, 195], [223, 229, 211], [214, 223, 229], [232, 221, 200], [223, 190, 166], [227, 221, 228], [230, 232, 213], [217, 219, 221], [236, 221, 215], [238, 211, 174], [246, 242, 231], [234, 226, 211], [226, 230, 232]];
const VURGU = [[164, 168, 172], [190, 154, 130], [146, 153, 163], [206, 174, 143], [162, 175, 165], [182, 116, 101], [134, 144, 162], [215, 198, 162]];
const ON = [[K.W3, K.W2], [K.W2, K.W3, K.W3, K.W2], [K.W3, K.W3], [K.W7, K.W2, K.W7], [K.W1, K.W3, K.W1], [K.W2, K.W7], [K.W3, K.W1, K.W3], [K.W2, K.W2, K.W3]];
const YAN = [[K.W1, K.SIVA], [K.W5, K.W1], [K.W1, K.W1], [K.SIVA, K.W1, K.W5], [K.W1, K.W6], [K.W5, K.SIVA]];
const DUK = [K.MARKET, K.KAFE, K.ECZANE, K.GIYIM, K.MARKET, K.KEPENK, K.KAFE, K.GIYIM];
const TENTE = [[176, 44, 40], [36, 84, 58], [34, 62, 116], [196, 150, 60], [120, 40, 70], [60, 60, 64], [206, 96, 40]];
const GOKK = [[226, 104, 92], [240, 166, 84], [244, 208, 104], [140, 190, 118], [104, 178, 190], [110, 142, 204], [164, 124, 190], [232, 142, 164]]; // yenilenen Fidangör cepheleri

// kırma çatı; dörtgende mahyalı, diğerlerinde kesik
export function cati(B, P, h, sacak, egim, kat, renk, det) {
  const Q = kaydir(P, sacak), n = Q.length / 2, k = yonKutu(Q); B.mal(kat, kat === K.TRAPEZ ? B_PARLAK : 0).renk(renk);
  const tb = BOY[kat], h0 = h - .12, yuz = (a, b, c, d) => { // a,b saçak; c,d üst (d yoksa üçgen)
    const ux = b[0] - a[0], uy = b[1] - a[1], ul = Math.hypot(ux, uy) || 1, tx = ux / ul, ty = uy / ul; const mx = (c[0] - a[0]), my = (c[1] - a[1]), mh = c[2] - a[2], of = mx * -ty + my * tx, nl = Math.hypot(of, mh) || 1, nx = ty * mh / nl, ny = -tx * mh / nl, nh = of / nl;
    const uv = p => [((p[0] - a[0]) * tx + (p[1] - a[1]) * ty) / tb, Math.hypot((p[0] - a[0]) * -ty + (p[1] - a[1]) * tx, p[2] - a[2]) / tb], V = p => { const w = uv(p); return B.v(p[0], p[1], p[2], nx, ny, nh, w[0], w[1]); };
    if (d) B.q(V(a), V(b), V(c), V(d)); else B.t(V(a), V(b), V(c));
  };
  if (n === 4 && k.A < alan(Q) * 1.12) {
    const { dx, dy, w, d, cx, cy } = k, r = Math.max(0, w - d) / 2, H = h0 + d / 2 * egim, A = [cx - dx * r, cy - dy * r, H], C = [cx + dx * r, cy + dy * r, H], s = (a, b) => [cx + dx * w / 2 * a - dy * d / 2 * b, cy + dy * w / 2 * a + dx * d / 2 * b, h0], p = [s(-1, -1), s(1, -1), s(1, 1), s(-1, 1)];
    if (r > .3) { yuz(p[0], p[1], C, A); yuz(p[2], p[3], A, C); yuz(p[1], p[2], C); yuz(p[3], p[0], A); } else { const T = [cx, cy, H]; for (let i = 0; i < 4; i++) yuz(p[i], p[(i + 1) % 4], T); }
  } else {
    const e = Math.min(k.d * .3, 4.2), R = kaydir(Q, -e), H = h0 + e * egim; for (let i = 0; i < n; i++) { const j = (i + 1) % n; yuz([Q[i * 2], Q[i * 2 + 1], h0], [Q[j * 2], Q[j * 2 + 1], h0], [R[j * 2], R[j * 2 + 1], H], [R[i * 2], R[i * 2 + 1], H]); } B.yatay(R, H);
  }
  if (sacak > .2) { B.mal(K.SIVA).renk([214, 206, 192]); for (let i = 0; i < n; i++) { const j = (i + 1) % n; B.q(B.v(P[i * 2], P[i * 2 + 1], h0 - .02, 0, 0, -1, 0, 0), B.v(P[j * 2], P[j * 2 + 1], h0 - .02, 0, 0, -1, 1, 0), B.v(Q[j * 2], Q[j * 2 + 1], h0 - .02, 0, 0, -1, 1, .2), B.v(Q[i * 2], Q[i * 2 + 1], h0 - .02, 0, 0, -1, 0, .2)); if (det) B.duvar(Q[i * 2], Q[i * 2 + 1], Q[j * 2], Q[j * 2 + 1], h0 - .16, h0 + .03, 0, 1, 0, .1); } }
}
// bir duvar yüzünü sütun desenine göre kur
function yuzey(B, ax, ay, bx, by, h0, kat, ks, desen, isik, tohum, renkF) {
  const L = Math.hypot(bx - ax, by - ay), m = Math.max(1, Math.round(L / 3.2)), dx = (bx - ax) / m, dy = (by - ay) / m, sut = []; for (let i = 0; i < m; i++) { const j = i < m / 2 ? i : m - 1 - i; sut.push(desen[j % desen.length]); }
  let i = 0; while (i < m) { let j = i + 1; const t = sut[i]; while (j < m && sut[j] === t) j++; B.mal(t, t === K.SIVA ? 0 : B_PENCERE, isik); if (renkF) renkF(i, m); B.duvar(ax + dx * i, ay + dy * i, ax + dx * j, ay + dy * j, h0, h0 + kat * ks, i, j, 0, kat); i = j; }
  return { m, dx, dy, sut };
}
export function bina(B, P, b, c) {
  const n = P.length / 2, r = c.r, { t, roof, shop, det } = b; let f = b.f; const zs = []; let mn = 1e9, mx = -1e9, top = 0; for (let i = 0; i < n; i++) { const z = c.zemin(P[i * 2], P[i * 2 + 1]); zs.push(z); mn = Math.min(mn, z); mx = Math.max(mx, z); top += z; }
  const kn = []; let on = -1, od = 1e9; for (let i = 0; i < n; i++) { const j = (i + 1) % n, ax = P[i * 2], ay = P[i * 2 + 1], bx = P[j * 2], by = P[j * 2 + 1], L = Math.hypot(bx - ax, by - ay), nx = (by - ay) / (L || 1), ny = -(bx - ax) / (L || 1), mx_ = (ax + bx) / 2 + nx * 1.2, my = (ay + by) / 2 + ny * 1.2, d = L > 1.5 ? c.yol(mx_, my) : 99, kap = L > 1.2 && c.dolu(mx_, my); kn.push({ ax, ay, bx, by, L, nx, ny, d, kap, z: c.zemin(mx_, my) }); if (L > 3 && !kap && d - L * .06 < od) { od = d - L * .06; on = i; } }
  let zf = on >= 0 ? kn[on].z + .06 : top / n; zf = Math.max(zf, mn - .2, mx - 3.4); B.yer = zf; const toh = b.toh & 255, ana = RENK[(r() * r() * 22 | 0) % RENK.length], taban = mn - .9; let vur = VURGU[r() * VURGU.length | 0];
  const plinth = (rk = [150, 146, 140]) => { B.mal(K.SIVA).renk(rk, toh); for (const e of kn) if (e.L > .1 && zf - taban > .05) B.duvar(e.ax, e.ay, e.bx, e.by, taban, zf, 0, e.L / 3.2, 0, (zf - taban) / 3); };
  const kap = (h, kat = K.TERAS, rk = [255, 255, 255]) => { B.mal(kat).renk(rk); B.yatay(P, h); };
  const o = { zf, gh: 3, h: 0, kn, on };
  if (t === 8) { const H = 2.4 + r() * .5; B.mal(K.TRAPEZ, B_PARLAK).renk([170 + r() * 50, 170 + r() * 40, 165 + r() * 40], toh); for (const e of kn) B.duvar(e.ax, e.ay, e.bx, e.by, taban, zf + H, 0, e.L / 2, 0, (zf + H - taban) / 2); kap(zf + H, K.TRAPEZ, r() < .4 ? [150, 80, 64] : [176, 180, 184]); o.h = H; return o; }
  if (t === 3) { const H = Math.max(5.5, f * 4), m = Math.round(H / 3.6), k = [[214, 218, 222], [190, 204, 220], [226, 222, 206], [200, 208, 196]][r() * 4 | 0]; plinth(); B.renk(k, toh); for (const e of kn) { const u = Math.max(1, Math.round(e.L / 4)); B.mal(e.L > 5 ? K.SANAYI : K.TRAPEZ, e.L > 5 ? B_PENCERE : 0, 60); B.duvar(e.ax, e.ay, e.bx, e.by, zf, zf + H, 0, u, 0, m); } cati(B, P, zf + H, .3, .16, K.TRAPEZ, roof === 2 ? [70, 110, 170] : roof === 0 ? [176, 84, 66] : [196, 200, 204], det); o.h = H; return o; }
  // genel yapı
  const okul = t === 4, has = t === 6, kamu = t === 7, tic = t === 2, otel = t === 9, ev = t === 1, ks = okul || has || kamu ? 3.4 : 3.0, eski = c.eski && (ev || f <= 3) && r() < .75; let desO, desY, isik = 120, rk = ana;
  if (okul) { desO = desY = [K.OKUL]; isik = 26; rk = [[242, 236, 214], [240, 222, 180], [236, 206, 178], [226, 232, 220]][r() * 4 | 0]; } else if (has) { desO = desY = [K.HASTANE]; isik = 200; rk = [[232, 236, 238], [222, 230, 232]][r() * 2 | 0]; } else if (kamu) { desO = desY = r() < .5 ? [K.W8] : [K.OKUL]; isik = 40; } else if (tic) { desO = r() < .55 ? [K.CAM] : [K.W8]; desY = [K.W8]; isik = 90; } else if (otel) { desO = [K.W2, K.W7]; desY = [K.W2]; isik = 150; } else if (eski) { desO = [K.W4]; desY = [K.W4, K.SIVA]; isik = 110; } else if (ev) { desO = [K.KOYEV, K.W1]; desY = [K.KOYEV, K.SIVA]; } else { desO = ON[r() * ON.length | 0]; desY = YAN[r() * YAN.length | 0]; }
  if (c.gokk >= 0 && !okul && !has) { rk = GOKK[c.gokk % GOKK.length]; vur = [250, 246, 236]; }
  const duk = shop && !okul && !has && !ev; o.gh = duk ? 3.6 : ks; const ust = f - 1, H = o.gh + ust * ks, tb = zf + o.gh; o.h = H; plinth(okul ? [120, 124, 130] : undefined); const yanR = !eski && r() < .16 ? vur : rk, tas = eski && r() < .5; const ikili = !ev && !eski && !okul && f > 3 && r() < .45;
  for (let i = 0; i < n; i++) {
    const e = kn[i]; if (e.L < .15) continue; const u = e.L / 3.2, onY = e.d < 13 && !e.kap; B.renk(onY ? rk : yanR, toh);
    if (e.kap || e.L < 1.9) { B.mal(K.SIVA); B.duvar(e.ax, e.ay, e.bx, e.by, zf, zf + H, 0, u, 0, H / 3); continue; }
    // zemin kat
    if (duk && onY && e.L > 2.6) {
      const m = Math.max(1, Math.round(e.L / 4)), dx = (e.bx - e.ax) / m, dy = (e.by - e.ay) / m, gir = m > 1 && i === on ? (r() * m | 0) : -1;
      for (let k = 0; k < m; k++) {
        const lay = k === gir ? K.GIRIS : tic ? [K.MARKET, K.GIYIM, K.KAFE][r() * 3 | 0] : DUK[r() * DUK.length | 0], ren = lay === K.GIRIS ? rk : TENTE[r() * TENTE.length | 0]; B.mal(lay, B_VITRIN, lay === K.KEPENK ? 0 : lay === K.GIRIS ? 150 : 235).renk(ren, toh + k * 37 & 255); const ax = e.ax + dx * k, ay = e.ay + dy * k; B.duvar(ax, ay, ax + dx, ay + dy, zf, tb, k, k + 1, 0, 1);
        if (det && lay !== K.KEPENK && lay !== K.GIRIS && r() < .5) { // tente
          const w = Math.hypot(dx, dy) * .92, q = .5, cx = ax + dx * .5, cy = ay + dy * .5, tx = dx / Math.hypot(dx, dy), ty = dy / Math.hypot(dx, dy), p = 1.15 + r() * .5, z0 = zf + 2.78, z1 = zf + 2.35; B.mal(K.SIVA).renk(TENTE[r() * TENTE.length | 0], toh); const A = [cx - tx * w * q, cy - ty * w * q], C = [cx + tx * w * q, cy + ty * w * q], nl = Math.hypot(p, z0 - z1), nh = p / nl, nn = (z0 - z1) / nl;
          B.q(B.v(A[0] + e.nx * p, A[1] + e.ny * p, z1, e.nx * nn, e.ny * nn, nh, 0, 0), B.v(C[0] + e.nx * p, C[1] + e.ny * p, z1, e.nx * nn, e.ny * nn, nh, w / 3.2, 0), B.v(C[0], C[1], z0, e.nx * nn, e.ny * nn, nh, w / 3.2, .4), B.v(A[0], A[1], z0, e.nx * nn, e.ny * nn, nh, 0, .4)); B.q(B.v(A[0], A[1], z0 - .03, 0, 0, -1, 0, 0), B.v(C[0], C[1], z0 - .03, 0, 0, -1, 1, 0), B.v(C[0] + e.nx * p, C[1] + e.ny * p, z1 - .03, 0, 0, -1, 1, .3), B.v(A[0] + e.nx * p, A[1] + e.ny * p, z1 - .03, 0, 0, -1, 0, .3));
          B.duvar(A[0] + e.nx * p, A[1] + e.ny * p, C[0] + e.nx * p, C[1] + e.ny * p, z1 - .24, z1 + .01, 0, w / 3.2, 0, .1);
        }
      }
      c.vitrin && c.vitrin(e);
    } else { const des = i === on ? [K.GIRIS] : null; if (des && e.L > 6 && !okul) { const m = Math.round(e.L / 3.2), k = m >> 1, dx = (e.bx - e.ax) / m, dy = (e.by - e.ay) / m; if (k > 0) yuzey(B, e.ax, e.ay, e.ax + dx * k, e.ay + dy * k, zf, 1, o.gh, desY, isik); B.mal(K.GIRIS, B_VITRIN, 150); B.duvar(e.ax + dx * k, e.ay + dy * k, e.ax + dx * (k + 1), e.ay + dy * (k + 1), zf, tb, 0, 1, 0, 1); if (k + 1 < m) yuzey(B, e.ax + dx * (k + 1), e.ay + dy * (k + 1), e.bx, e.by, zf, 1, o.gh, desY, isik); } else yuzey(B, e.ax, e.ay, e.bx, e.by, zf, 1, o.gh, okul || has || kamu || tic || eski ? desO : desY, isik); }
    if (ust < 1) continue; B.renk(onY ? rk : yanR, toh);
    const s = yuzey(B, e.ax, e.ay, e.bx, e.by, tb, ust, ks, onY ? desO : desY, isik, toh, ikili && onY ? (k, m) => B.renk((k + (m >> 1)) % 3 === 1 ? vur : rk) : null);
    // balkonlar
    if (onY && (det || e.d < 8)) for (let k = 0; k < s.m; k++) if (s.sut[k] === K.W3 || (s.sut[k] === K.W7 && det)) {
      const w = Math.hypot(s.dx, s.dy), tx = s.dx / w, ty = s.dy / w, kapali = s.sut[k] === K.W7, p = kapali ? .55 : 1.15, cx = e.ax + s.dx * (k + .5) + e.nx * p / 2, cy = e.ay + s.dy * (k + .5) + e.ny * p / 2, bw = w * .94, cam = (toh & 3) === 0, br = (toh & 4) ? vur : [236, 234, 228];
      for (let q = 0; q < ust; q++) {
        const z = tb + q * ks; if (kapali) { if (!det) continue; B.mal(K.W7, B_PENCERE, isik).renk(rk, toh); const ax = cx - tx * bw / 2 + e.nx * p / 2, ay = cy - ty * bw / 2 + e.ny * p / 2; B.duvar(ax, ay, ax + tx * bw, ay + ty * bw, z, z + ks, k, k + 1, q, q + 1); B.mal(K.SIVA); B.kutu(cx, cy, z, bw, p, ks, tx, ty, q === 0 ? 42 : 10); continue; }
        B.mal(K.SIVA).renk([224, 222, 216], toh); if (det) B.kutu(cx, cy, z - .14, bw, p, .16, tx, ty, 59); else B.kutu(cx, cy, z - .14, bw, p, 1.1, tx, ty, 59);
        if (det) { const fx = cx + e.nx * (p / 2 - .03), fy = cy + e.ny * (p / 2 - .03); if (cam) B.mal(K.CAM, B_PARLAK).renk([200, 214, 214]); else B.renk(br); B.kutu(fx, fy, z + .06, bw, .05, .84, tx, ty, 21); for (const g of [-1, 1]) B.kutu(cx + tx * g * (bw / 2 - .03), cy + ty * g * (bw / 2 - .03), z + .06, .05, p - .06, .84, tx, ty, 26); B.mal(K.SIVA, B_PARLAK).renk([150, 152, 156]); B.kutu(fx, fy, z + .92, bw + .04, .07, .05, tx, ty, 21); }
      }
    }
  }
  const zt = zf + H;
  if (roof === 0) cati(B, P, zt, eski || ev ? .5 : .65, ev ? .5 : .42, K.KIREMIT, [255 - r() * 30, 250 - r() * 40, 245 - r() * 45], det);
  else if (roof >= 2) cati(B, P, zt, .4, .2, K.TRAPEZ, roof === 2 ? [66, 104, 164] : [188, 192, 198], det);
  else {
    const par = f > 1 ? .85 : .4; B.mal(K.SIVA).renk(ikili ? vur : rk, toh); for (const e of kn) if (e.L > .1) B.duvar(e.ax, e.ay, e.bx, e.by, zt, zt + par, 0, e.L / 3.2, 0, .28); kap(zt + .05); if (n <= 12) { const Q = kaydir(P, -.22); B.mal(K.SIVA).renk([206, 204, 198]); for (let i = 0; i < n; i++) { const j = (i + 1) % n; B.q(B.v(P[i * 2], P[i * 2 + 1], zt + par, 0, 0, 1, 0, 0), B.v(P[j * 2], P[j * 2 + 1], zt + par, 0, 0, 1, 1, 0), B.v(Q[j * 2], Q[j * 2 + 1], zt + par, 0, 0, 1, 1, .1), B.v(Q[i * 2], Q[i * 2 + 1], zt + par, 0, 0, 1, 0, .1)); if (det) B.duvar(Q[j * 2], Q[j * 2 + 1], Q[i * 2], Q[i * 2 + 1], zt, zt + par, 0, 1, 0, .28); } }
  }
  // çatı donanımı
  const k = yonKutu(P); if (f > 2 && !okul && k.d > 7) {
    const top = roof === 0 ? zt + Math.min(k.d / 2 + .5, 4) * .3 : zt; if (roof === 1) { B.mal(K.SIVA).renk(rk, toh); B.kutu(k.cx, k.cy, zt, 3.2, 3, 2.5, k.dx, k.dy, 31); }
    if (det) { const m = 1 + (r() * 3 | 0); for (let i = 0; i < m; i++) { const a = (r() - .5) * k.w * .6, q = (r() - .5) * k.d * (roof === 1 ? .6 : .15), x = k.cx + k.dx * a - k.dy * q, y = k.cy + k.dy * a + k.dx * q, z = roof === 1 ? zt + .05 : top + 1.2; if (r() < .6) { /* güneş enerjisi */ B.mal(K.CAM, B_PARLAK).renk([90, 110, 140]); const s = 1; B.q(B.v(x - s, y - .9, z + .2, 0, -.7, .7, 0, 0), B.v(x + s, y - .9, z + .2, 0, -.7, .7, .6, 0), B.v(x + s, y + .5, z + 1.3, 0, -.7, .7, .6, .5), B.v(x - s, y + .5, z + 1.3, 0, -.7, .7, 0, .5)); B.mal(K.SIVA, B_PARLAK).renk([226, 228, 230]); B.kutu(x, y + .75, z + 1.15, 2, .5, .5); } else { B.mal(K.SIVA).renk([[60, 90, 160], [240, 240, 240], [40, 40, 44]][r() * 3 | 0]); B.silindir(x, y, z, z + 1.5, .6, .6, 8, true); } } }
  }
  if (okul) o.okul = 1; return o;
}
// genel cami: gövde + kubbe + minare
export function cami(B, P, b, c) {
  const n = P.length / 2, r = c.r; let mn = 1e9, mx = -1e9; for (let i = 0; i < n; i++) { const z = c.zemin(P[i * 2], P[i * 2 + 1]); mn = Math.min(mn, z); mx = Math.max(mx, z); } const zf = (mn + mx) / 2 + .3; B.yer = zf; const k = yonKutu(P), kucuk = k.d < 9, H = kucuk ? 5 : Math.min(11, 5.5 + k.d * .28), toh = b.toh & 255, rk = [[250, 246, 236], [244, 236, 214], [236, 232, 222]][r() * 3 | 0];
  for (let i = 0; i < n; i++) { const j = (i + 1) % n, L = Math.hypot(P[j * 2] - P[i * 2], P[j * 2 + 1] - P[i * 2 + 1]), m = Math.max(1, Math.round(L / 3.4)); B.mal(L > 3 ? K.CAMI : K.BLOK, L > 3 ? B_PENCERE : 0, 210).renk(rk, toh); B.duvar(P[i * 2], P[i * 2 + 1], P[j * 2], P[j * 2 + 1], zf, zf + H, 0, m, 0, Math.max(1, Math.round(H / 4.2))); B.mal(K.BLOK); B.duvar(P[i * 2], P[i * 2 + 1], P[j * 2], P[j * 2 + 1], mn - .9, zf, 0, m, 0, .3); }
  const Q = kaydir(P, .35); B.mal(K.BLOK).renk(rk); for (let i = 0; i < n; i++) { const j = (i + 1) % n; B.duvar(Q[i * 2], Q[i * 2 + 1], Q[j * 2], Q[j * 2 + 1], zf + H - .25, zf + H + .3, 0, 3, 0, .15); } B.yatay(Q, zf + H + .3);
  const kur = [118, 134, 140]; if (roof(b) && kucuk) cati(B, P, zf + H + .3, .3, .5, K.KIREMIT, [255, 245, 235], c.det); else {
    const R = Math.min(k.d * .42, 9), z = zf + H + .3; B.mal(K.CAMI, B_PENCERE, 210).renk(rk, toh); B.silindir(k.cx, k.cy, z, z + R * .32, R * 1.02, R * 1.02, 16, false, R * .9); B.mal(K.SIVA, B_PARLAK).renk(kur); B.kubbe(k.cx, k.cy, z + R * .32, R, .82, 20, 6); alem(B, k.cx, k.cy, z + R * 1.14, R * .16);
    if (k.w > k.d * 1.25) for (const s of [-1, 1]) for (const g of [-1, 1]) { const x = k.cx + k.dx * s * (k.w / 2 - 2.2) - k.dy * g * (k.d / 2 - 2.2), y = k.cy + k.dy * s * (k.w / 2 - 2.2) + k.dx * g * (k.d / 2 - 2.2); B.mal(K.SIVA, B_PARLAK).renk(kur); B.kubbe(x, y, z, 2, .8, 10, 4); }
  }
  minare(B, k.cx + k.dx * (k.w / 2 + 1) - k.dy * (k.d / 2 - .8), k.cy + k.dy * (k.w / 2 + 1) + k.dx * (k.d / 2 - .8), c.zemin(k.cx + k.dx * (k.w / 2 + 1), k.cy), kucuk ? 20 : 30 + r() * 8, kucuk ? 1 : r() < .4 ? 2 : 1, 1, rk); return { zf, gh: H, h: H, kn: [], on: -1 };
}
const roof = b => b.roof === 0;
export function alem(B, x, y, h, s = .5) { B.mal(K.SIVA, B_PARLAK).renk([214, 176, 78]); B.donel(x, y, h - s * .4, [[s * .12, 0], [s * .45, s * .4], [s * .12, s * .9], [s * .3, s * 1.3], [s * .08, s * 1.7], [s * .05, s * 2.6]], 6, 1); }
export function minare(B, x, y, z, H, ser, kal, rk) {
  const R = 1.15 * kal; B.yer = z; B.mal(K.BLOK).renk(rk); B.kutu(x, y, z - 1, R * 2.5, R * 2.5, H * .1 + 1, 1, 0, 31); B.silindir(x, y, z + H * .1, z + H * .15, R * 1.25, R, 16); const g0 = H * .15, g1 = H * .78; let a = g0;
  for (let i = 1; i <= ser; i++) { const s = g0 + (g1 - g0) * (ser === 1 ? 1 : (.42 + .58 * (i - 1) / (ser - 1))), r0 = R * (1 - .06 * (i - 1)); B.mal(K.BLOK).renk(rk); B.silindir(x, y, z + a, z + s, r0, r0 * .97, 16); B.donel(x, y, z + s - R * 1.3, [[r0, 0], [r0 * 1.25, R * .4], [r0 * 1.6, R * .9], [r0 * 1.95, R * 1.3], [r0 * 1.95, R * 1.3 + 1.05], [r0 * 1.8, R * 1.3 + 1.05]], 16); B.mal(K.SIVA).renk([210, 206, 196]); B.silindir(x, y, z + s + .02, z + s + .03, r0 * 1.9, r0 * .9, 16); B.mal(K.SIVA, B_ISIK).renk([255, 214, 140]); B.silindir(x, y, z + s + 1.06, z + s + 1.16, r0 * 1.97, r0 * 1.97, 16); a = s; }
  const r1 = R * (1 - .06 * ser); B.mal(K.BLOK).renk(rk); B.silindir(x, y, z + a, z + H * .86, r1 * .92, r1 * .9, 16); B.mal(K.SIVA, B_PARLAK).renk([112, 130, 138]); B.silindir(x, y, z + H * .86, z + H * .985, r1 * 1.12, .06, 16); alem(B, x, y, z + H * .985, .55 * kal);
}
