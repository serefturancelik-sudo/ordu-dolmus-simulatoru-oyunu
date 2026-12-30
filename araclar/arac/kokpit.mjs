// Sürücü kokpiti (üç araçta ortak); yerel ölçüler dolmuşa göredir, kaydırılır
import { M, karis, sik, yastik, egri } from './ortak.mjs'; import * as p from './parcalar.mjs';
const PI = Math.PI, ys = (a, b, x) => { const t = sik((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export function kokpit(A, G, I, o) { const { W, zF } = G, dx = o.dx || 0, dy = o.dy || 0, dz = o.dz || 0, Z = .70, zb = zF + .10 - dz, P3 = (x, y, z) => [x + dx, y + dy, z + dz]; I.it().tasi(dx, dy, dz);
  // ---- ön pano
  const kes = x => { const d = [[zb, 1.285], [-5.52, 1.335], [-5.33, 1.355], [-5.20, 1.345], [-5.155, 1.30], [-5.165, 1.20], [-5.18, 1.08], [-5.24, .96], [-5.38, .88], [-5.50, Z]], y = [[zb, 1.265], [-5.60, 1.285], [-5.50, 1.285], [-5.43, 1.27], [-5.405, 1.23], [-5.405, 1.12], [-5.41, 1.0], [-5.42, .88], [-5.43, .78], [-5.44, Z]], t = ys(.20, .42, x), l = ys(-.84, -1.04, x); return d.map((a, i) => [karis(a[0], y[i][0], t) + (i > 1 ? .42 * l * Math.min(1, (i - 1) / 2) : 0), karis(a[1], y[i][1], t) - .02 * l * (i > 2 ? 1 : 0)]); };
  I.mal(M.PANO, 0x3f434a); const kesE = new Map(), kx = x => { const k = Math.round(x * 1e4); if (!kesE.has(k)) kesE.set(k, egri(kes(x), 3)); return kesE.get(k); }; I.yuzey((u, v) => { const x = karis(-W + .055 - dx, W - .055 - dx, u), T = kx(x), f = v * (T.length - 1), i = Math.min(T.length - 2, f | 0), q = f - i; let z = karis(T[i][0], T[i + 1][0], q); const e = G.P(G.a * 0 + 0, 1.27)[2]; void e; const xw = Math.abs(x) / W; z = Math.max(z, zF - dz + .07 + .34 * Math.pow(xw, 6) + .1 * xw * xw); return [x, karis(T[i][1], T[i + 1][1], q), z]; }, 44, 27);
  // ahşap görünümlü süs şeridi
  I.mal(M.AHSAP, 0x5a3218); I.yuzey((u, v) => { const x = karis(.44, W - .07 - dx, u), a = v * PI; return [x, 1.165 - .03 * Math.cos(a), -5.402 + .008 * Math.sin(a) + .0]; }, 10, 6);
  // gösterge
  I.ic(k => { k.tasi(-.62, 1.392, -5.235).dx(-.52); p.gosterge(A, k); A.meta.gost = 1; });
  // direksiyon mili ve direksiyon
  I.mal(M.PLASTIK, 0x1a1b1f).ic(k => { k.tasi(-.62, 1.30, -5.02).dx(.62); yastik(k, .13, .30, .13, .5, .6, 16, 10); }); I.mal(M.LASTIK, 0x0e0f11).boru([[-.62, 1.2, -5.08], [-.62, .98, -5.2], [-.62, Z, -5.3]], .035, 10, .06);
  { const P = A.p('direksiyon', { t: 'direksiyon', p: P3(-.62, 1.425, -4.925), egim: .62 }); p.direksiyon(A, P, .232, o.dolmus ? 0 : 1); for (const [ad, s, e] of [['kolSol', -1, 'kolSinyal'], ['kolSag', 1, 'kolSilecek']]) { const K = A.p(ad, { t: 'kol2', p: P3(-.62, 1.352, -4.985), egim: .62 }); p.kumandaKolu(A, K, s, e); } }
  // orta konsol: ekran, düğmeler, menfezler, radyo
  I.ic(k => { k.tasi(-.155, 1.315, -5.158).dx(-.36); k.ic(q => { q.tasi(0, -.008, 0); q.mal(M.SIYAH, 0x0a0b0d).kutu(.245, .155, .016, .006); q.tasi(0, 0, .0088); A.etiket(q, 'surucuEkran', .222, .132, '', 2); }); });
  I.ic(k => { k.tasi(-.155, 1.185, -5.150).dx(-.04); k.mal(M.PLASTIK, 0x17181b).ic(q => q.tasi(0, 0, -.004).kutu(.25, .062, .014, .004)); k.ic(q => { q.tasi(0, .004, .0036); A.etiket(q, 'radyo', .235, .05, '', 2); }); for (const s of [-1, 1]) k.ic(q => { q.tasi(s * .108, 0, .010).dx(PI / 2).mal(M.KROM, 0x7f858d).silindir(.0135, .018, 20, .002); }); });
  I.ic(k => { k.tasi(-.155, 1.125, -5.155).dx(.12); p.sira(A, k, [['klima', 27], ['icisik', 21], ['ambiyans', 22, [.9, .2, 1]], ['silecek', 26], ['buzcoz'], ['dortlu', 20, [1, .12, .05]]], .040); });
  I.ic(k => { k.tasi(-.155, 1.075, -5.17).dx(.18); p.sira(A, k, [['kapiOn', 23], ['kapiArka', 24], ['farlar', 28], ['uzunlar', 12, [.15, .4, 1]], ['anons'], ['korna']], .040); });
  for (const x of o.dolmus ? [-.345, .035] : [.035]) I.ic(k => { k.tasi(x, 1.30, -5.163).dx(-.30); p.menfez(k, .036); }); I.ic(k => { k.tasi(-.955, 1.315, -4.93).dx(-.30).dy(.35); p.menfez(k, .034); }); for (const x of [.62, .92]) I.ic(k => { k.tasi(x, 1.215, -5.397).dx(-.1); p.menfez(k, .036); });
  I.ic(k => { k.tasi(-.965, 1.205, -4.80).dy(.30).dx(-.12); p.sira(A, k, [['ayna'], ['isitma']], .036); });
  // el freni ve sol konsol
  I.ic(k => { k.tasi(-.99, 1.235, -4.62); k.mal(M.PANO, 0x26282d).ic(q => { q.tasi(0, -.10, 0); yastik(q, .15, .22, .42, .35, .25, 16, 8); }); k.tasi(.0, .015, .05); p.elFreni(A, k); });
  if (o.dolmus) {
  // motor kaputu (kapitone) ve üstü
  I.mal(M.DERI, 0x5c1f1d); I.yuzey((u, v) => { const x = (u - .5) * .60, z = karis(-3.94, -5.17, v), ux = Math.abs(x) / .30, e = Math.pow(ux, 5), kz = Math.pow(Math.abs(v - .5) * 2, 9); const kap = .012 * Math.abs(Math.sin((x * 9 + z * 4.5) * PI / 1.0) * Math.sin((x * 9 - z * 4.5) * PI / 1.0)); const y = Z + (.385 + kap) * (1 - Math.pow(Math.max(e, kz), 1.6) * .28); return [.06 + x * (1 + .04 * (1 - (y - Z) / .4)), y, z]; }, 26, 36); I.mal(M.DERI, 0x47181a); for (const s of [-1, 1]) I.yuzey((u, v) => { const z = karis(s > 0 ? -3.94 : -5.17, s > 0 ? -5.17 : -3.94, u); return [.06 + s * (.312 + .02 * (1 - v)), Z + v * .285, z]; }, 10, 3); I.yuzey((u, v) => [.06 + (u - .5) * .64, Z + v * .285, -3.935 + .015 * (1 - v)], 5, 3); I.mal(M.KROM, 0x8d929a); for (const s of [-1, 1]) I.boru([[.06 + s * .318, Z + .275, -5.15], [.06 + s * .318, Z + .275, -3.95]], .005, 6);
  I.ic(k => { k.tasi(-.135, 1.075, -4.80).dy(.1); p.vitesKolu(A, k); }); I.ic(k => { k.tasi(.115, 1.100, -4.47).dy(-.08); p.paraTablasi(A, k); }); I.ic(k => { k.tasi(.13, 1.135, -4.86).dy(-.25); p.mendilKutusu(A, k); });
  // bardak ve çay
  I.ic(k => { k.tasi(-.10, 1.095, -4.30); k.mal(M.PLASTIK, 0x26282d).silindir(.045, .02, 22, .003); k.tasi(0, .012, 0).mal(M.KROM, 0xc9ccd1).donel([[.036, 0], [.040, .003], [.037, .006]], 22); k.mal(M.BONCUK, 0x7a2408).donel([[.015, .004], [.0175, .02], [.0155, .035], [.019, .052], [0, .0525]], 18); k.mal(M.BONCUK, 0xdfe6ea).donel([[.0195, .05], [.0205, .062], [.0195, .0625]], 18); });
  } else I.ic(k => { k.tasi(-.345, 1.235, -5.13).dx(-.3); p.vitesDugme(A, k); });
  // pano üstü eşya
  I.ic(k => { k.tasi(.07, 1.352, -5.40).dy(-.3); p.koltukBayrak(A, k); }); I.ic(k => { k.tasi(-.235, 1.50, -5.27).dy(.34).dx(-.16); p.telefon(A, k); }); I.ic(k => { k.tasi(.36, 1.335, -5.42).dy(-.35); k.mal(M.PLASTIK, 0xb7161c).ic(q => q.tasi(0, .02, 0).kutu(.06, .035, .05, .008)); k.tasi(0, .05, 0).mal(M.BONCUK, 0xd9b45a).kure(.018, 12, 8); }); I.ic(k => { k.tasi(-.345, 1.215, -5.135); p.telsiz(k); });
  // ---- sürücü koltuğu, pedallar
  I.ic(k => { k.tasi(-.62, Z + .47, -4.36); p.koltukSofor(A, k, .47, { bon: o.dolmus, r1: o.r1 ?? 0x2b3550 }); }); I.ic(k => { k.tasi(-.62, Z + .02, -5.13); p.pedallar(A, k, !!o.dolmus); }); I.mal(M.LASTIK, 0x15161a).ic(k => { k.tasi(-.62, Z + .012, -4.95).kutu(.62, .016, .62, .006); for (let i = 0; i < 9; i++) k.ic(q => q.tasi(0, .009, (i - 4) * .06).kutu(.56, .006, .018, .002)); });
  // sürücü üstü raf, güneşlikler
  I.mal(M.PANEL, 0xbfc3c8).ic(k => k.tasi(0, 2.60, -5.20).kutu(1.7, .05, .34, .02)); I.ic(k => { k.tasi(-.52, 2.43, -5.13).dx(.55); p.gunesligi(A, k, .92, !!o.dolmus); }); I.ic(k => { k.tasi(.52, 2.43, -5.13).dx(.55); p.gunesligi(A, k, .92, !!o.dolmus); }); I.ic(k => { k.tasi(-1.045 - (W - 1.14) - dx, 2.20, -4.87).dy(PI / 2); p.gunesligi(A, k, .74, false); });
  // iç ayna
  I.mal(M.PLASTIK, 0x101113).boru([[.06, 2.56, -5.20], [.06, 2.36, -5.16], [.06, 2.27, -5.145]], .009, 8, .04); { const P = A.p('aynaIc', { t: 'ayna', p: P3(.06, 2.205, -5.13), don: [-.12, -.50, 0], w: .44, h: .125 }); P.mal(M.PLASTIK, 0x0e0f11).ic(k => { k.tasi(0, 0, -.012); yastik(k, .475, .16, .03, .3, .25, 24, 8); }); }
  { p.nazarlik(A); A.p('nazar').o.p = P3(.125, 2.145, -5.14); p.tespih(A); A.p('tespih').o.p = P3(-.005, 2.145, -5.14); }
  I.cek(); }
export function disParca(A, G, D, o) { const W = G.W, dy = o.dy || 0, dz = o.dz || 0;
  // dış aynalar
  for (const s of [-1, 1]) { const P = A.p('aynaDis' + (s < 0 ? 'Sol' : 'Sag'), { t: 'ayna', p: [s * (W + .245), 1.86 + dy, -5.33 + dz], don: [.0, s < 0 ? .30 : -.68, 0], w: .205, h: .40 }); P.mal(M.SIYAH, 0x0a0b0d).ic(k => { k.tasi(0, 0, -.04); yastik(k, .25, .47, .10, .35, .35, 18, 10); }); D.mal(M.SIYAH, 0x0a0b0d).boru([[s * (W - .12), 2.30 + dy, -5.28 + dz], [s * (W + .11), 2.33 + dy, -5.36 + dz], [s * (W + .245), 2.24 + dy, -5.36 + dz], [s * (W + .245), 2.02 + dy, -5.36 + dz]], .018, 10, .08); }
  // silecekler
  for (const [i, x] of [[0, -.80], [1, .10]]) { const h = o.sh ?? 1.285, q = x, b = G.P(q, h, .02), n = G.N(q, 1.7), K = A.p('silecek' + i, { t: 'silecek', p: b, n, uz: .74 }); K.mal(M.PLASTIK, 0x0b0c0d).ic(k => k.dx(PI / 2).silindir(.022, .035, 14, .004)); K.boru([[0, 0, .01], [0, .32, .026], [0, .46, .020]], .008, 8); K.mal(M.LASTIK, 0x050506).ic(k => k.tasi(0, .42, .012).kutu(.014, .62, .016, .003)); K.mal(M.PLASTIK, 0x0b0c0d).ic(k => k.tasi(0, .42, .022).kutu(.018, .30, .008, .003)); }
}
