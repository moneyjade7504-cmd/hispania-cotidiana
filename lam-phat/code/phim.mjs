// To tien duoi goi (lam phat la gi) - hoat hinh ve bang code, 1920x1080, 24 hinh/giay
import { createRequire } from 'node:module';
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
import * as V from './ve.mjs';
const require = createRequire(path.join(os.homedir(), '.claude/skills/directing-stickman-videos/package.json'));
const { createCanvas, GlobalFonts } = require('@napi-rs/canvas');
GlobalFonts.registerFromPath('C:/Windows/Fonts/arialbd.ttf', 'Chu');
const { INK, blob, poly, line, oval, fur, limb, hand, face, mouth, headBase, clamp, lerp, ease, seg, outBack, hash, kf } = V;
export const FPS = 24, DUR = 50, W = 1920, H = 1080;

// ---- giong doc: [vi tri trong phim, bat dau, ket thuc trong file goc]
export const VO = [[0.8, 0, 3.4], [6.0, 3.66, 6.0], [9.9, 6.28, 8.5], [12.6, 8.8, 9.45], [13.7, 9.65, 10.4], [14.8, 10.52, 11.3], [17.5, 11.72, 13.72], [20.2, 13.82, 15.1], [22.95, 15.66, 16.95], [24.8, 17.06, 18.1], [26.2, 18.27, 22.05], [31.0, 22.84, 23.85], [32.4, 24.13, 26.2], [35.1, 26.36, 28.75], [39.0, 29.25, 32.1], [43.1, 32.82, 33.8], [44.4, 33.95, 35.45], [46.4, 35.72, 36.4], [47.75, 36.54, 37.07]];
export const SUBS = [
  [0.75, 1.95, 'Tờ một trăm nghìn này,'], [2.05, 4.3, 'ông Tư cất kỹ dưới gối suốt mười năm.'], [6.0, 8.4, 'Ngày cất, nó mua được mười ổ bánh mì.'],
  [9.9, 12.2, 'Rồi mỗi năm, ổ bánh đắt thêm một chút.'], [12.6, 13.55, 'Chín ổ.'], [13.7, 14.65, 'Tám ổ.'], [14.8, 15.9, 'Bảy ổ…'],
  [17.5, 19.65, 'Mười năm sau, vẫn tờ tiền ấy,'], [20.2, 21.7, 'chỉ còn năm ổ.'], [22.95, 24.35, 'Không ai lấy trộm đồng nào.'], [24.8, 26.0, 'Đó là lạm phát:'],
  [26.2, 27.78, 'giá cả nhìn chung tăng lên,'], [27.86, 30.2, 'nên cùng một số tiền mua được ít hơn.'], [31.0, 32.1, 'Vì sao giá tăng?'], [32.4, 34.6, 'Có khi bột mì, xăng dầu đắt lên.'],
  [35.1, 36.32, 'Có khi tiền nhiều thêm,'], [36.4, 37.9, 'mà bánh vẫn chừng ấy.'], [39.0, 40.72, 'Đáng lo nhất là khi tiền nằm yên,'], [40.8, 42.1, 'còn giá thì không.'],
  [43.1, 44.15, 'Ông Tư hiểu rồi.'], [44.4, 46.1, 'Ông không cất tiền dưới gối nữa.'], [46.35, 47.55, 'Ông cất…'], [47.75, 49.4, 'bánh mì.'],
];
const CUTS = [0, 5.5, 17.1, 22.7, 24.5, 27.72, 30.7, 32.2, 34.9, 38.6, 42.8, 50];
const PRICE = ['10.000', '10.700', '11.400', '12.300', '13.100', '14.000', '15.000', '16.100', '17.200', '18.400', '19.700'];
const YEARS = [[11.2, 1], [13.7, 2], [14.15, 3], [14.5, 4], [14.8, 5], [15.45, 6], [15.8, 7], [16.1, 8], [16.35, 9], [16.6, 10]];
const LEAVE = [12.6, 13.7, 14.8, 15.45, 16.1]; // o banh bay di

// ---------- CHU + DO VAT ----------
function txt(ctx, s, x, y, size, col = INK, o = {}) { ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); ctx.scale(o.sx || 1, 1); ctx.font = `${size}px Chu`; ctx.textAlign = o.align || 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; if (o.stroke) { ctx.lineWidth = o.lw || size * 0.22; ctx.strokeStyle = o.stroke; ctx.strokeText(s, 0, 0); } ctx.fillStyle = col; ctx.fillText(s, 0, 0); ctx.restore(); }
function shadow(ctx, x, y, rx, ry = rx * 0.13, a = 0.2) { ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, 7); ctx.fillStyle = `rgba(50,28,20,${a})`; ctx.fill(); }
function at(ctx, x, y, rot, s, f) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); Array.isArray(s) ? ctx.scale(...s) : ctx.scale(s, s); f(); ctx.restore(); }
export function bill(ctx, x, y, w, rot = 0, o = {}) {
  at(ctx, x, y, rot, w / 260, () => {
    const b = o.bend || 0; blob(ctx, [[-130, -60], [-65, -62 - b], [0, -61], [65, -60 + b], [130, -60], [130, 0], [130, 60], [65, 60 + b], [0, 61], [-65, 60 - b], [-130, 60], [-130, 0]], '#7fbf93', 6);
    blob(ctx, [[-114, -45], [0, -46], [114, -45], [114, 45], [0, 46], [-114, 45]], '#a9dab4', 3, '#3f7a55');
    blob(ctx, oval(-62, 0, 36, 36, 12), '#d8f0d6', 4, '#3f7a55');
    if (o.face === 'sleep') { for (const k of [-1, 1]) line(ctx, [[-62 + k * 14 - 8, -4], [-62 + k * 14, 2], [-62 + k * 14 + 8, -4]], 4); blob(ctx, oval(-62, 15, 5, 5 + (o.br || 0) * 4, 7), '#3f4d44', 2); }
    else { for (const k of [-1, 1]) { ctx.beginPath(); ctx.arc(-62 + k * 12, -6, 4.5, 0, 7); ctx.fillStyle = INK; ctx.fill(); } line(ctx, [[-76, 8], [-62, 17], [-48, 8]], 4); }
    txt(ctx, '100.000đ', 42, 2, 31, '#22543a');
  });
}
export function bread(ctx, x, y, s = 1, rot = 0, o = {}) {
  at(ctx, x, y, rot, s, () => {
    if (o.wing != null) for (const k of [-1, 1]) at(ctx, k * 34, -20, k * (0.2 + Math.sin(o.wing * 30) * 0.7), [k, 1], () => blob(ctx, [[0, 0], [22, -44], [62, -56], [54, -34], [70, -26], [44, -10], [18, 6]], '#fffdf6', 4.5));
    const c = o.mold ? '#a9a05a' : '#e0a047'; const P = [[-98, 4], [-84, -22], [-40, -34], [0, -36], [42, -34], [84, -22], [98, 4], [82, 26], [40, 32], [0, 33], [-40, 32], [-82, 26]];
    blob(ctx, P, c, 6); ctx.save(); ctx.beginPath(); ctx.ellipse(0, 24, 92, 16, 0, 0, 7); ctx.fillStyle = o.mold ? 'rgba(70,76,30,.4)' : 'rgba(150,80,20,.35)'; ctx.fill(); ctx.beginPath(); ctx.ellipse(0, -22, 66, 7, 0, 0, 7); ctx.fillStyle = 'rgba(255,240,190,.5)'; ctx.fill(); ctx.restore();
    for (const k of [-48, -8, 32]) blob(ctx, [[k - 4, 12], [k + 4, -10], [k + 24, -26], [k + 18, -4], [k + 8, 12]], o.mold ? '#c8c485' : '#f7d696', 3.5, '#8a4f1c');
    if (o.mold) for (const [a, b, r] of [[-66, -6, 17], [-24, -20, 13], [18, 10, 19], [62, -8, 15], [-38, 16, 11], [44, -24, 9]]) { blob(ctx, oval(a, b, r, r * 0.8, 9), '#5f9a6a', 3, '#2f5a3b'); blob(ctx, oval(a - 2, b - 2, r * 0.45, r * 0.35, 6), '#a7d3a4', 0); }
  });
}
export function board(ctx, x, y, s, price, o = {}) {
  at(ctx, x, y, o.rot || 0, s, () => {
    blob(ctx, [[-170, -112], [0, -116], [170, -112], [172, 0], [170, 112], [0, 115], [-170, 112], [-172, 0]], '#8a5a34', 6); blob(ctx, [[-150, -93], [0, -95], [150, -93], [150, 93], [0, 95], [-150, 93]], '#2f4a43', 4);
    txt(ctx, o.title || 'BÁNH MÌ', 0, -52, 42, '#f3e9cf'); const k = 1 + 0.35 * (o.pop || 0); at(ctx, 0, 26, 0, k, () => txt(ctx, price + 'đ', 0, 0, 60, o.pop > 0.05 ? '#ff8d6b' : '#ffd968'));
  });
}
function tag(ctx, x, y, s, rot, o = {}) { // the gia co the co mat + chan
  at(ctx, x, y, rot, s, () => {
    if (o.legs != null) for (const k of [-1, 1]) { const u = Math.sin(o.legs + (k > 0 ? Math.PI : 0)); const f = [k * 24 + 12, 98 - Math.max(0, u) * 40]; limb(ctx, [k * 22, 48], f, 30, 30, k, 9); line(ctx, [f, [f[0] - 18, f[1] + 2]], 10); }
    if (o.arms) for (const k of [-1, 1]) { const u = Math.sin(o.legs + (k < 0 ? Math.PI : 0)); const l = limb(ctx, [k * 58, 4], [k * 40 - 40, -66 - Math.max(0, u) * 34], 48, 48, k, 9, k); hand(ctx, l.end, -1.6, 0, 0.7); }
    blob(ctx, [[-66, -36], [-40, -62], [40, -62], [66, -36], [66, 52], [0, 56], [-66, 52]], o.col || '#ffcf4a', 6); blob(ctx, oval(0, -42, 9, 9, 8), '#fffaf0', 4);
    txt(ctx, o.text || 'GIÁ', 0, 30, 35); if (o.face) { for (const k of [-1, 1]) { blob(ctx, oval(k * 20, -8, 14, 15, 9), '#fff', 4); ctx.beginPath(); ctx.arc(k * 20 - 5, -5 , 5, 0, 7); ctx.fillStyle = INK; ctx.fill(); } line(ctx, [[-32, -30], [-10, -24]], 5); line(ctx, [[32, -30], [10, -24]], 5); }
  });
}
function arrowUp(ctx, x, y, s, col = '#e5482f') { at(ctx, x, y, 0, s, () => poly(ctx, [[0, -60], [44, -10], [20, -10], [20, 50], [-20, 50], [-20, -10], [-44, -10]], col, 6)); }
function pillow(ctx, x, y, s = 1, rot = 0, sq = 0) { at(ctx, x, y, rot, [s * (1 + sq * 0.12), s * (1 - sq * 0.25)], () => { blob(ctx, [[-170, -52], [-90, -66], [0, -72], [90, -66], [172, -54], [160, 0], [176, 52], [88, 60], [0, 62], [-88, 60], [-176, 50], [-160, 0]], '#f7f3ea', 6.5); for (const [a, b] of [[-70, -30], [30, -34], [100, 14], [-110, 18], [-10, 22]]) blob(ctx, oval(a, b, 11, 11, 7), '#9cc3dd', 0); line(ctx, [[-150, -40], [-124, -26], [-112, -10]], 4, '#b9ae98'); line(ctx, [[150, 40], [126, 26], [116, 8]], 4, '#b9ae98'); }); }

// ---------- NHAN VAT ----------
const SILVER = '#b9bcc0';
export function tu(ctx, p) {
  const r = 92, [hx, hy] = p.hip, a = p.lean || 0, w = (u, v) => [hx + u * Math.cos(a) - v * Math.sin(a), hy + u * Math.sin(a) + v * Math.cos(a)];
  if (p.feet) p.feet.forEach((f, i) => { const s = i ? 1 : -1, l = limb(ctx, w(s * 28, 40), f, 100, 100, p.knee ? p.knee[i] : -s * 0.6, 13), d = p.toe || s; at(ctx, ...l.end, 0, [d, 1], () => { blob(ctx, [[-16, -12], [14, -12], [38, 2], [38, 13], [-18, 13]], '#f4efe4', 4.5); line(ctx, [[-22, 16], [44, 16]], 9, '#2f6db0'); }); });
  const ends = [], arm = i => { const s = i ? 1 : -1, l = limb(ctx, w(s * 52, -138), p.hands[i], 112, 112, s, 12, s); hand(ctx, l.end, p.handDir?.[i] ?? l.dir, p.grip?.[i] ? 0 : 1); ends[i] = l.end; };
  if (p.back != null) arm(p.back);
  at(ctx, hx, hy, a, 1, () => {
    const S = [[-54, -14], [54, -14], [66, 62], [10, 64], [0, 30], [-10, 64], [-66, 62]]; poly(ctx, S, '#3f7fc1', 5.5); ctx.save(); ctx.beginPath(); S.forEach((q, i) => i ? ctx.lineTo(...q) : ctx.moveTo(...q)); ctx.clip(); for (let u = -60; u < 70; u += 26) { ctx.fillStyle = 'rgba(240,246,255,.85)'; ctx.fillRect(u, -20, 9, 90); } ctx.restore(); poly(ctx, S, null, 5.5);
    blob(ctx, [[-48, -4], [-50, -80], [-60, -146], [-24, -172], [24, -172], [60, -146], [50, -80], [48, -4]], '#f4efe4', 5.5);
    const T = [[-52, 2], [-52, -70], [-44, -112], [-36, -170], [-20, -170], [-16, -134], [16, -134], [20, -170], [36, -170], [44, -112], [52, -70], [52, 2]]; poly(ctx, T, '#fffef9', 5.5); for (const u of [-28, 0, 28]) line(ctx, [[u, -110], [u, -10]], 2.5, '#c9cdd2');
    blob(ctx, oval(24, -40, 9, 7, 6), null, 3, '#c9cdd2');
  });
  const hd = p.head || {}, c = w(hd.dx || 0, -170 - r * 0.82 + (hd.dy || 0)); line(ctx, [w(0, -166), [c[0], c[1] + r * 0.6]], 24, '#f4efe4', 0);
  at(ctx, ...c, (hd.rot || 0) + a * 0.35, 1, () => {
    const fx = (p.face.turn || 0) * r * 0.3, o = p.old || 0;
    for (const s of [-1, 1]) poly(ctx, fur([[s * r * 0.72, -r * 0.5], [s * r * 1.08, -r * 0.34], [s * r * (1.14 + o * 0.12), r * 0.16], [s * r * (1.02 + o * 0.12), r * (0.4 + o * 0.5)], [s * r * 0.8, r * 0.2]].slice()[s > 0 ? 'slice' : 'reverse'](), 18, 6 + o * 4, 5), SILVER, 4.5);
    if (o) poly(ctx, fur([[-r * 0.72, r * 0.42], [r * 0.72, r * 0.42], [r * 0.52 + fx, r * (1.0 + o * 0.7)], [fx, r * (1.1 + o * 1.05)], [-r * 0.52 + fx, r * (1.0 + o * 0.7)]], 22, 9, 8), SILVER, 5);
    headBase(ctx, r, p.face.turn, '#f7f1e6'); for (const k of [-0.16, 0, 0.16]) line(ctx, [[k * r, -r * 0.94], [k * r * 1.7 + 5, -r * 1.14], [k * r * 3 + 12, -r * (1.2 + o * 0.12)]], 5, '#8d9196');
    if (o) { ctx.save(); ctx.beginPath(); ctx.arc(0, 0, r - 3, 0, 7); ctx.clip(); poly(ctx, fur([[-r, r * 0.5], [-r * 0.4 + fx, r * 0.62], [fx, r * 0.66], [r * 0.4 + fx, r * 0.62], [r, r * 0.5], [r, r * 1.2], [-r, r * 1.2]], 20, 6, 9), SILVER, 4.5); ctx.restore(); }
    face(ctx, r, p.face, { beard: 1, brow: 'two', browW: 9, browC: '#8d9196', bags: 1 });
    mouth(ctx, fx, r * 0.66, r * 0.9, p.face.mouth, {});
    poly(ctx, fur([[fx - r * 0.06, r * 0.34], [fx + r * 0.06, r * 0.34], [fx + r * 0.52, r * 0.44], [fx + r * 0.62, r * 0.6], [fx + r * 0.3, r * 0.56], [fx, r * 0.5], [fx - r * 0.3, r * 0.56], [fx - r * 0.62, r * 0.6], [fx - r * 0.52, r * 0.44]], 18, 5, 14), SILVER, 4.5);
    blob(ctx, oval(fx, r * 0.24, r * 0.17, r * 0.16, 10), '#f0b3a0', 4.5);
    if (p.face.green) { ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fillStyle = `rgba(110,160,70,${p.face.green * 0.4})`; ctx.fill(); }
  });
  [0, 1].forEach(i => i !== p.back && arm(i)); return { ends, head: c };
}
export function co(ctx, p) {
  const r = 84, { x, y } = p, ends = [];
  const arm = i => { const s = i ? 1 : -1, l = limb(ctx, [x + s * 56, y - 150], p.hands[i], 112, 112, s, 12, s); hand(ctx, l.end, l.dir, p.grip?.[i] ? 0 : 1, 0.92); ends[i] = l.end; };
  const c = [x + (p.dx || 0), y - 262 + (p.dy || 0)];
  at(ctx, ...c, p.rot || 0, 1, () => { blob(ctx, oval(0, -r * 1.24, r * 0.42, r * 0.36, 10), '#3a2a2a', 5.5); line(ctx, [[-20, -r * 1.05], [0, -r * 0.98], [20, -r * 1.05]], 9, '#e5482f'); blob(ctx, oval(0, -r * 0.12, r * 1.12, r * 1.02, 14), '#3a2a2a', 5.5); });
  blob(ctx, [[x - 58, y], [x - 64, y - 90], [x - 66, y - 156], [x - 26, y - 184], [x + 26, y - 184], [x + 66, y - 156], [x + 64, y - 90], [x + 58, y]], '#5aa6a0', 5.5);
  poly(ctx, [[x - 40, y - 134], [x + 40, y - 134], [x + 56, y - 60], [x + 58, y + 10], [x - 58, y + 10], [x - 56, y - 60]], '#e2543c', 5.5); for (const s of [-1, 1]) line(ctx, [[x + s * 36, y - 134], [x + s * 28, y - 182]], 9, '#e2543c');
  at(ctx, ...c, p.rot || 0, 1, () => { headBase(ctx, r, p.face.turn, '#f9efe2'); poly(ctx, [[-r * 0.98, -r * 0.1], [-r * 0.9, -r * 0.62], [-r * 0.4, -r], [r * 0.4, -r], [r * 0.9, -r * 0.62], [r * 0.98, -r * 0.1], [r * 0.62, -r * 0.62], [r * 0.1, -r * 0.74], [-r * 0.5, -r * 0.52]], '#3a2a2a', 4); face(ctx, r, p.face, { brow: 'two', browW: 6, blush: 1, kid: 1 }); });
  arm(0); arm(1); return { ends, head: c };
}
function mini(ctx, x, y, s, i, t, up) { // nguoi trong dam dong
  const j = Math.abs(Math.sin(t * 7 + i * 1.7)) * 26, col = ['#e98a5b', '#6aa7d8', '#d7b13e', '#9a78c2', '#6fb37a', '#d96f86'][i % 6];
  at(ctx, x, y - j, 0, s, () => { for (const k of [-1, 1]) limb(ctx, [k * 20, -70], [k * 28, j], 44, 44, k, 11); blob(ctx, [[-44, -66], [-48, -150], [0, -172], [48, -150], [44, -66]], col, 5.5); const L = [], n = up > 0.5 ? 2 : 1; for (const k of [-1, 1]) { const h = [k * 78, -300 - Math.sin(t * 9 + i + k) * 18]; L.push(limb(ctx, [k * 42, -146], h, 84, 84, k, 10, k).end); } at(ctx, 0, -226, Math.sin(t * 5 + i) * 0.08, 0.8, () => { headBase(ctx, 80, 0, '#f7f1e6'); blob(ctx, [[-76, -30], [-60, -72], [0, -92], [60, -72], [76, -30], [30, -56], [-30, -56]], ['#2f2624', '#6d4426', '#443a55'][i % 3], 4); face(ctx, 80, { look: [i % 2 ? -0.6 : 0.6, 0.6], eye: 1.15, browY: 0.8, mouth: 'grin' }, { brow: 'two', kid: 1 }); }); if (up > 0.05) L.slice(0, n).forEach((e, q) => { bill(ctx, e[0], e[1] - 24, 130 * Math.min(1, up * 2), (q ? 0.2 : -0.2) + Math.sin(t * 8 + i) * 0.1); }); L.forEach(e => hand(ctx, e, -1.57, 0, 0.8)); });
}

// ---------- PHONG NEN ----------
const cache = {};
function bg(ctx, key, f) { if (!cache[key]) { const c = createCanvas(W * 1.5 + 300, H * 1.5 + 300), g = c.getContext('2d'); g.scale(1.5, 1.5); g.translate(100, 100); V.freezeBoil(); f(g); cache[key] = c; } ctx.drawImage(cache[key], -100, -100, W + 200, H + 200); }
const room = ctx => bg(ctx, 'room', g => {
  let k = g.createLinearGradient(0, 0, 0, 800); k.addColorStop(0, '#d99a62'); k.addColorStop(1, '#f1c98c'); g.fillStyle = k; g.fillRect(-100, -100, 2120, 1000); for (let x = -80; x < 2020; x += 118) { g.fillStyle = 'rgba(255,240,205,.22)'; g.fillRect(x, -100, 56, 960); }
  g.fillStyle = '#9a6238'; g.fillRect(-100, 842, 2120, 400); for (let i = 0; i < 5; i++) line(g, [[-100, 884 + i * 52], [900, 886 + i * 52], [2020, 884 + i * 52]], 4, '#6f4224'); poly(g, [[-100, 812], [2020, 812], [2020, 846], [-100, 846]], '#7d4d2b', 5);
  // cua so
  poly(g, [[150, 130], [540, 130], [540, 540], [150, 540]], '#7d4d2b', 6); k = g.createLinearGradient(0, 150, 0, 520); k.addColorStop(0, '#8ec7e6'); k.addColorStop(1, '#dff0ec'); poly(g, [[176, 156], [514, 156], [514, 514], [176, 514]], k, 5); blob(g, oval(420, 246, 40, 40, 12), '#ffe58a', 0); blob(g, [[190, 440], [250, 400], [310, 424], [380, 380], [450, 420], [512, 404], [512, 512], [178, 512]], '#8fbf7f', 4); line(g, [[345, 156], [345, 514]], 13, '#7d4d2b'); line(g, [[176, 335], [514, 335]], 13, '#7d4d2b');
  for (const s of [-1, 1]) poly(g, [[345 + s * 226, 104], [345 + s * 130, 104], [345 + s * 150, 300], [345 + s * 182, 566], [345 + s * 236, 566]], '#c9533f', 5.5); line(g, [[100, 104], [590, 104]], 13, '#5e3a20');
  // tranh
  at(g, 860, 250, -0.03, 1, () => { poly(g, [[-90, -110], [90, -110], [90, 110], [-90, 110]], '#a26a3a', 6); poly(g, [[-70, -90], [70, -90], [70, 90], [-70, 90]], '#f6e8c8', 4); bread(g, 0, 10, 0.62, -0.5); });
});
function bed(ctx) {
  shadow(ctx, 1290, 984, 640, 40, 0.28); poly(ctx, [[1836, 470], [1900, 456], [1908, 980], [1842, 980]], '#7a4a2a', 6.5); blob(ctx, oval(1868, 452, 34, 30, 10), '#8f5a34', 6); poly(ctx, [[700, 640], [744, 640], [744, 984], [700, 984]], '#7a4a2a', 6.5); blob(ctx, oval(722, 630, 28, 26, 10), '#8f5a34', 6);
  poly(ctx, [[738, 850], [1846, 850], [1846, 926], [738, 926]], '#8f5a34', 6.5); blob(ctx, [[738, 740], [1000, 728], [1500, 728], [1848, 736], [1848, 860], [1300, 866], [738, 860]], '#fbf4e4', 6.5);
  poly(ctx, [[738, 738], [1290, 728], [1330, 790], [1300, 900], [1180, 884], [1040, 906], [900, 886], [738, 908]], '#4f92a8', 6.5); for (const [a, b] of [[800, 790], [930, 830], [1060, 780], [1190, 830], [860, 868], [1130, 868], [1250, 770]]) blob(ctx, oval(a, b, 15, 15, 7), '#e9d7a2', 0);
}
const street = ctx => bg(ctx, 'street', g => {
  const k = g.createLinearGradient(0, 0, 0, 760); k.addColorStop(0, '#7cc0dc'); k.addColorStop(1, '#fdeecb'); g.fillStyle = k; g.fillRect(-100, -100, 2120, 1000); for (const [x, y, s] of [[330, 130, 1], [900, 80, 0.7], [1650, 150, 1.1]]) blob(g, [[x - 120 * s, y + 24 * s], [x - 80 * s, y - 20 * s], [x - 20 * s, y - 40 * s], [x + 50 * s, y - 26 * s], [x + 120 * s, y + 20 * s], [x, y + 34 * s]], '#fffaf0', 0);
  [['#e8a86a', 120, 420], ['#d9786a', 420, 330], ['#efd08a', 700, 460], ['#8db7a8', 1010, 360], ['#e3946d', 1330, 440], ['#d8c190', 1650, 340], ['#c98579', 1930, 430]].forEach(([c, x, h], i) => { const y = 770 - h; poly(g, [[x - 160, 790], [x - 160, y], [x + 150, y], [x + 150, 790]], c, 5.5); poly(g, [[x - 180, y], [x - 130, y - 62], [x + 122, y - 62], [x + 172, y]], '#a5543a', 5.5); for (const u of [-86, 60]) for (let v = y + 60; v < 640; v += 150) { poly(g, [[x + u - 36, v], [x + u + 36, v], [x + u + 36, v + 84], [x + u - 36, v + 84]], (i + v) % 2 > 1 ? '#5b7f8d' : '#fbe7a8', 5); line(g, [[x + u, v], [x + u, v + 84]], 4); } });
  g.fillStyle = '#c9b594'; g.fillRect(-100, 772, 2120, 460); line(g, [[-100, 772], [900, 774], [2020, 772]], 6); for (let i = 0; i < 9; i++) line(g, [[-60 + i * 260, 776], [-150 + i * 280, 960]], 4, '#a08a68'); g.fillStyle = '#7a7672'; g.fillRect(-100, 1010, 2120, 300); poly(g, [[-120, 972], [2040, 972], [2040, 1014], [-120, 1014]], '#e3d6bb', 5.5);
});
const plain = (ctx, key, c1, c2, t) => { const g = ctx.createRadialGradient(960, 480, 100, 960, 540, 1150); g.addColorStop(0, c1); g.addColorStop(1, c2); ctx.fillStyle = g; ctx.fillRect(-300, -300, 2520, 1680); ctx.save(); ctx.translate(960, 520); ctx.rotate(t * 0.05); ctx.fillStyle = 'rgba(255,255,255,.13)'; for (let i = 0; i < 12; i++) { ctx.rotate(Math.PI / 6); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(1500, -170); ctx.lineTo(1500, 170); ctx.fill(); } ctx.restore(); };
function cart(ctx, t, price, n, o = {}) { // xe banh, co ban hang ve truoc khi goi
  for (const x of [1130, 1720]) line(ctx, [[x, 250], [x, 700]], 15, '#7a4a2a');
  ctx.save(); ctx.translate(0, -136); const top = [[1060, 392], [1130, 268], [1720, 268], [1790, 392]]; poly(ctx, top, '#fff6e6', 6.5); for (let i = 0; i < 8; i += 2) { const a = i / 8, b = (i + 1) / 8; poly(ctx, [[lerp(1060, 1790, a), 392], [lerp(1130, 1720, a), 268], [lerp(1130, 1720, b), 268], [lerp(1060, 1790, b), 392]], '#e2543c', 4); } for (let i = 0; i < 8; i++) { const x = 1060 + (i + 0.5) * 91.25; blob(ctx, [[x - 45, 390], [x + 45, 390], [x + 40, 420], [x, 436], [x - 40, 420]], i % 2 ? '#fff6e6' : '#e2543c', 5.5); } ctx.restore();
  shadow(ctx, 1425, 962, 420, 34, 0.28); for (const x of [1210, 1640]) { blob(ctx, oval(x, 904, 60, 60, 14), '#4a4440', 6.5); blob(ctx, oval(x, 904, 34, 34, 12), '#d9cdb8', 5); for (let i = 0; i < 6; i++) line(ctx, [[x, 904], [x + Math.cos(i * 1.05) * 34, 904 + Math.sin(i * 1.05) * 34]], 4); }
  poly(ctx, [[1070, 668], [1780, 668], [1760, 880], [1090, 880]], '#f0b94a', 6.5); poly(ctx, [[1046, 640], [1804, 640], [1804, 676], [1046, 676]], '#8f5a34', 6.5);
  board(ctx, 1425, 778, 0.8, price, { pop: o.pop });
}
const holdBread = (ctx, x, y, n, t) => { const P = [[0, 0, 0.05], [-14, -46, -0.06], [16, -92, 0.08], [-10, -138, -0.05], [8, -184, 0.06]]; for (let i = 0; i < n; i++) bread(ctx, x + P[i][0], y + P[i][1], 0.82, P[i][2]); };

// ---------- CANH ----------
const pops = (t, a, d = 0.32) => t < a ? 0 : outBack((t - a) / d);
const blink = (t, ...a) => a.some(b => t > b && t < b + 0.13) ? 1 : 0;
const SCN = [
  // 0: giau tien duoi goi
  (ctx, t) => {
    room(ctx); const look = t < 1.3 ? 0 : Math.sin((t - 1.3) * 4.6), sn = t > 1.3 && t < 2.6, lift = seg(t, 2.6, 2.95) * (1 - seg(t, 3.55, 3.7)), slide = seg(t, 2.95, 3.45), pat = t > 3.85 && t < 5.2 ? Math.max(0, Math.sin((t - 3.85) * 14)) : 0;
    const px = 1560, py = 700, bx = kf(t, [[0, [1370, 560]], [1.2, [1374, 540]], [1.6, [1190, 700]], [2.6, [1230, 700]], [2.95, [1330, 706]], [3.45, [1500, 742]]]);
    const L = t < 2.6 ? [1020, 620] : [lerp(1020, 1010, lift), 690], R = t < 1.5 ? [bx[0] - 70, bx[1] + 50] : [bx[0] + 14, bx[1] + 14], R2 = t > 3.5 ? kf(t, [[3.5, [1500, 742]], [3.8, [1470, 560]]]) : R;
    tu(ctx, { hip: [t > 2.4 ? lerp(1160, 1250, seg(t, 2.4, 2.9)) : 1160, 790], lean: seg(t, 2.4, 2.9) * 0.2, hands: [L, t > 3.8 ? [1490, 600 + pat * 34] : R2], grip: [0, t < 3.5], face: sn ? { turn: look * 0.8, look: [look, 0], eye: 1.15, browY: 0.6, mouth: 'flat' } : t < 1.3 ? { turn: 0.1, look: [0, 0.3], happy: t > 0.5, browY: 0.8, mouth: 'grin' } : { turn: 0.5, look: [0.6, 0.6], happy: t > 3.8, browY: 0.8, mouth: t > 3.6 ? 'grin' : 'smile' } });
    bed(ctx); if (t > 1.5 && t < 3.6) bill(ctx, bx[0], bx[1], 150, 0.05 + (1 - slide) * -0.15); pillow(ctx, px, py - lift * 58, 1, lift * 0.24, pat * 0.8);
    if (t <= 1.5) { bill(ctx, bx[0], bx[1], 220, Math.sin(t * 6) * 0.06, { bend: Math.sin(t * 9) * 4 }); hand(ctx, [bx[0] - 66, bx[1] + 46], -0.6, 0); for (let i = 0; i < 5; i++) { const a = i * 1.26 + t, q = 150 + Math.sin(t * 7 + i) * 14; blob(ctx, [[bx[0] + Math.cos(a) * q, bx[1] + Math.sin(a) * q * 0.8 - 14], [bx[0] + Math.cos(a) * q + 6, bx[1] + Math.sin(a) * q * 0.8], [bx[0] + Math.cos(a) * q, bx[1] + Math.sin(a) * q * 0.8 + 14], [bx[0] + Math.cos(a) * q - 6, bx[1] + Math.sin(a) * q * 0.8]], '#fff3a8', 3); } } else if (t < 3.45) hand(ctx, [bx[0] - 60, bx[1] + 10], 0.1, 0); else if (t > 3.8) hand(ctx, [1490, 620 + pat * 34], 0.9, 1);
    if (pat > 0.5) for (const k of [-1, 1]) line(ctx, [[1490 + k * 90, 610], [1490 + k * 124, 586]], 6);
  },
  // 1: thap 10 o banh, moi nam mat dan
  (ctx, t) => {
    plain(ctx, 'y', '#ffe9a9', '#f3b257', t); let y = 0, ty = 0; for (const [a, b] of YEARS) if (t >= a) { y = b; ty = a; } const pop = y ? clamp(1 - (t - ty) / 0.3) : 0;
    poly(ctx, [[-60, 800], [1980, 800], [1980, 846], [-60, 846]], '#a86a3c', 6.5); poly(ctx, [[-60, 846], [1980, 846], [1980, 1200], [-60, 1200]], '#8a5230', 5);
    const bk = pops(t, 5.6); if (bk) { bill(ctx, 330, 560 + Math.sin(t * 2.5) * 8, 380 * bk, -0.04, { bend: Math.sin(t * 3) * 3 }); shadow(ctx, 330, 796, 150, 14); }
    const ar = pops(t, 6.1); if (ar) at(ctx, 640, 560, Math.PI / 2, [0.9 * ar, 1.1 * ar], () => arrowUp(ctx, 0, 0, 1, '#4f92a8'));
    const row = [[0, 0], [1, 0], [2, 0], [3, 0], [0.5, 1], [1.5, 1], [2.5, 1], [1, 2], [2, 2], [1.5, 3]];
    row.forEach(([u, v], i) => { const px = 800 + u * 172, py = 768 - v * 62, k = pops(t, 6.55 + i * 0.13), out = 9 - i; if (!k) return; const fl = out < 5 && t > LEAVE[out] ? t - LEAVE[out] : 0; if (fl > 1.6) return; if (fl) bread(ctx, px + fl * 180 + Math.sin(fl * 9) * 24, py - 60 * Math.min(1, fl * 5) - fl * fl * 640, 0.86, Math.sin(fl * 8) * 0.2, { wing: t }); else bread(ctx, px, py - (1 - Math.min(1, k)) * 90, 0.86 * Math.min(1.08, k)); });
    // bang gia + lich
    if (t > 7.9) { const k = pops(t, 7.9); board(ctx, 1640, 520, 1.12 * k, PRICE[y], { pop, rot: Math.sin(t * 40) * 0.03 * pop }); line(ctx, [[1640, 646], [1640, 800]], 14, '#8a5a34'); }
    if (t > 9.6) { const k = pops(t, 9.6); at(ctx, 330, 250, -0.03, k, () => { for (const q of [16, 8]) poly(ctx, [[-128 + q, -92 + q], [128 + q, -92 + q], [128 + q, 108 + q], [-128 + q, 108 + q]], '#efe3c8', 4.5); poly(ctx, [[-128, -100], [128, -100], [128, 108], [-128, 108]], '#fffaf0', 6); poly(ctx, [[-128, -100], [128, -100], [128, -46], [-128, -46]], '#e2543c', 6); for (const u of [-70, 70]) line(ctx, [[u, -118], [u, -82]], 11); txt(ctx, y ? 'NĂM ' + y : 'HÔM CẤT', 0, 34, y ? 66 : 46); });
      if (y && t - ty < 0.55) { const f = (t - ty) / 0.55; at(ctx, 330 - f * 330, 250 - Math.sin(f * 3) * 130 + f * 330, -0.03 - f * 2.2, 1, () => { poly(ctx, [[-128, -46], [128, -46], [118, 108], [-122, 100]], '#fffaf0', 5.5); txt(ctx, y > 1 ? 'NĂM ' + (y - 1) : 'HÔM CẤT', 0, 34, y > 1 ? 66 : 46); }); } }
    const n = 10 - LEAVE.filter(a => t > a).length; if (t > 12.6) { const la = LEAVE.filter(a => t > a).pop(), k = 1 + 0.4 * clamp(1 - (t - la) / 0.3); txt(ctx, n + ' ổ', 1058, 300, 120 * k, '#e2543c', { stroke: '#fffaf0', lw: 26 }); } else if (t > 7.95) txt(ctx, '10 ổ', 1058, 420, 104 * pops(t, 7.95), '#e2543c', { stroke: '#fffaf0', lw: 24 });
    if (t > 9.8) txt(ctx, 'Ví dụ minh họa: giá tăng khoảng 7% mỗi năm', 1850, 62, 36, '#6b431f', { align: 'right' });
  },
  // 2: muoi nam sau di mua banh
  (ctx, t) => {
    street(ctx); const wk = seg(t, 17.1, 18.6), x = lerp(120, 800, wk), step = t < 18.6 ? t * 11 : 0, give = seg(t, 18.9, 19.3), n = t < 20.2 ? 0 : Math.min(5, 1 + Math.floor((t - 20.2) / 0.17)), dead = t > 21.15;
    co(ctx, { x: 1440, y: 700, rot: t > 20 && t < 21.1 ? Math.sin(t * 18) * 0.03 : 0, hands: t < 19.3 ? [[lerp(1330, 1110, seg(t, 18.6, 18.95)), 600], [1540, 640]] : n && !dead ? [[1090 + Math.sin(t * 37) * 60, 560], [1200 + Math.sin(t * 37) * 60, 600]] : [[1350, 630], [1530, 630]], face: { turn: -0.45, look: [-0.7, 0.1], lid: blink(t, 18.1), happy: t > 19.4 && !dead, brow: dead ? -0.7 : 0, browY: 0.7, mouth: dead ? 'smile' : 'grin' } });
    cart(ctx, t, PRICE[10], 0); bread(ctx, 1160, 616, 0.8); bread(ctx, 1690, 616, 0.8); bread(ctx, 1230, 590, 0.8, 0.06);
    at(ctx, 1890, 250, 0, 1, () => {}); const cap = 1 - seg(t, 18.7, 19.0); if (cap > 0) at(ctx, 560, 170, 0, cap, () => { poly(ctx, [[-250, -62], [250, -62], [250, 62], [-250, 62]], '#fffaf0', 6.5); txt(ctx, '10 NĂM SAU', 0, 2, 70, '#e2543c'); });
    shadow(ctx, x, 948, 110, 16, 0.26); const a = Math.sin(step), bob = t < 18.6 ? Math.abs(a) * 14 : 0, bh = [lerp(x + 200, 1040, give), lerp(600, 590, give)];
    const hd = n ? [[x + 92, 778], [x + 226, 778]] : [[x - 80, 740 + a * 20], t < 19.3 ? bh : [x + 130, 740]];
    tu(ctx, { hip: [x, 792 - bob], old: 1, feet: t < 18.6 ? [[x - a * 74, 942 - Math.max(0, Math.cos(step)) * 34], [x + a * 74, 942 - Math.max(0, -Math.cos(step)) * 34]] : [[x - 40, 944], [x + 40, 944]], toe: 1, lean: t < 18.6 ? 0.06 : 0, hands: hd, handDir: n ? [0.1, 0.1] : undefined, grip: [0, t < 19.3], face: dead ? { turn: kf(t, [[21.15, 0.5], [21.45, 0]]), look: t < 21.5 ? [0.4, 0.4] : [0, 0], lid: blink(t, 21.75) || 0.3, browY: 0, mouth: 'flat' } : n ? { turn: 0.5, look: [0.6, 0.5], eye: 1.2, browY: 1, mouth: 'smile' } : { turn: 0.45, happy: t < 18.7, look: [0.8, 0], browY: 1, mouth: 'grin' } });
    if (t < 19.35) { bill(ctx, bh[0] + 14, bh[1] - 30, 190, 0.08 + Math.sin(t * 9) * 0.08); hand(ctx, [bh[0] - 14, bh[1] + 4], -0.4, 0); }
    if (n) holdBread(ctx, x + 160, 744, n, t); if (n) for (const q of hd) hand(ctx, q, q === hd[0] ? 0.3 : -2.9, 1);
    if (dead) txt(ctx, 'chỉ 5 ổ?', x + 20, 330, 58 * pops(t, 21.4), INK, { stroke: '#fffaf0', lw: 18, rot: -0.05 });
  },
  // 3: kinh lup tim trom
  (ctx, t) => {
    room(ctx); const s = Math.sin(t * 5), mx = 1450 + s * 110, my = 560 + Math.cos(t * 7) * 24;
    tu(ctx, { hip: [1180 + s * 30, 790], old: 1, lean: 0.16 + s * 0.05, hands: [[1040, 690], [mx - 40, my + 100]], grip: [0, 1], face: { turn: 0.5 + s * 0.2, look: [0.7, 0.4], eye: 1.15, brow: 0.9, mouth: 'grit' } }); bed(ctx); pillow(ctx, 1560, 700, 1, 0.1 + s * 0.05); bill(ctx, 1330, 756, 130, 0.12);
    line(ctx, [[mx - 48, my + 118], [mx - 28, my + 62]], 24); line(ctx, [[mx - 48, my + 118], [mx - 28, my + 62]], 13, '#8f5a34'); blob(ctx, oval(mx, my, 78, 78, 14), 'rgba(205,236,246,.55)', 13); line(ctx, [[mx - 40, my - 30], [mx - 16, my - 50]], 8, '#fff'); hand(ctx, [mx - 44, my + 106], -1.1, 0);
    txt(ctx, '?', 1010 - s * 14, 330, 120, '#e2543c', { stroke: '#fffaf0', lw: 24, rot: -0.2 });
  },
  // 4: LAM PHAT = moi thu cung len gia
  (ctx, t) => {
    plain(ctx, 'r', '#ffd9b0', '#e8825a', t); const k = t < 24.72 ? 0 : lerp(2.4, 1, ease((t - 24.72) / 0.2)), up = seg(t, 26.2, 27.6);
    if (k) txt(ctx, 'LẠM PHÁT', 960, lerp(480, 190, seg(t, 25.6, 26.05)), lerp(230, 140, seg(t, 25.6, 26.05)) * k, '#fffaf0', { stroke: '#8c2f1c', lw: 44 });
    if (t > 25.7) [0, 1, 2, 3].forEach(i => { const p = pops(t, 25.75 + i * 0.09), x = 330 + i * 420, y = 850; if (!p) return; at(ctx, x, y, 0, p, () => { shadow(ctx, 0, 8, 140, 18, 0.25);
      if (i === 0) bread(ctx, 0, -30, 1.25); if (i === 1) { poly(ctx, [[-86, -118], [86, -118], [62, 0], [-62, 0]], '#fffaf0', 6.5); blob(ctx, oval(0, -118, 86, 20, 14), '#6b3f22', 6); blob(ctx, [[84, -96], [124, -90], [118, -44], [72, -36]], null, 12); V.smoke(ctx, -10, -130, 120, t, 3, 26, 2, 0.5, '255,250,240'); } if (i === 2) { blob(ctx, oval(-52, -44, 48, 58, 12), '#f3d9b5', 6); blob(ctx, oval(52, -44, 48, 58, 12), '#ecc79a', 6); blob(ctx, oval(0, -52, 50, 62, 12), '#fbe9cf', 6); } if (i === 3) { blob(ctx, [[-96, -70], [-60, -118], [0, -134], [60, -118], [96, -70]], '#fffdf6', 6); blob(ctx, [[-112, -72], [0, -66], [112, -72], [80, -12], [0, 0], [-80, -12]], '#4f92a8', 6.5); } });
      const ty = lerp(620, 420, clamp(up * 1.25 - i * 0.08)) + Math.sin(t * 6 + i) * 6; line(ctx, [[x, 700], [x, ty + 60]], 5); tag(ctx, x, ty, 1.15 * p, Math.sin(t * 5 + i) * 0.06, { col: '#ffcf4a' }); if (up > 0.05) arrowUp(ctx, x + 118, ty - 4, 0.62 + 0.1 * Math.sin(t * 9 + i)); });
  },
  // 5: can can
  (ctx, t) => {
    plain(ctx, 'b', '#d6ecdf', '#6fae9f', t); const drops = [28.1, 28.45, 28.8, 29.15, 29.45], n = 10 - drops.filter(a => t > a).length, tilt = kf(t, [[28.05, 0], [29.7, 0.2]]) + Math.sin(t * 7) * 0.012;
    shadow(ctx, 960, 902, 260, 26, 0.25); poly(ctx, [[760, 900], [1160, 900], [1060, 850], [860, 850]], '#8f5a34', 6.5); line(ctx, [[960, 860], [960, 330]], 34); line(ctx, [[960, 860], [960, 330]], 22, '#a86a3c', 0);
    const P = s => [960 + s * Math.cos(tilt) * 480, 340 - s * Math.sin(tilt) * 480]; line(ctx, [P(-1), P(1)], 30); line(ctx, [P(-1), P(1)], 18, '#a86a3c', 0); blob(ctx, oval(960, 336, 32, 32, 12), '#ffcf4a', 6.5);
    for (const s of [-1, 1]) { const [x, y] = P(s), by = y + 330; for (const k of [-1, 1]) line(ctx, [[x, y], [x + k * 215, by]], 5); if (s < 0) { bill(ctx, x, by - 76, 330); } else { const R = [[-1, 0], [0, 0], [1, 0], [-0.5, 1], [0.5, 1], [-1, 2], [0, 2], [1, 2], [-0.5, 3], [0.5, 3]]; for (let i = 0; i < 10; i++) { const [u, v] = R[i], bx = x + u * 128, b = by - 34 - v * 46; if (i < n) bread(ctx, bx, b, 0.63); else { const f = t - drops[9 - i]; if (f < 1.2) bread(ctx, bx + 40 + f * 420, b - f * 300 - f * f * 500, 0.63, f, { wing: t }); } } } blob(ctx, [[x - 238, by - 8], [x, by - 2], [x + 238, by - 8], [x + 150, by + 48], [x, by + 58], [x - 150, by + 48]], '#ffcf4a', 6.5); }
    txt(ctx, 'vẫn 100.000đ', 470, 200, 56, '#22543a', { stroke: '#fffaf0', lw: 16 }); txt(ctx, n + ' ổ', 1450, 170, 92 * (1 + 0.35 * clamp(1 - (t - (drops.filter(a => t > a).pop() ?? -9)) / 0.25)), '#e2543c', { stroke: '#fffaf0', lw: 20 });
  },
  // 6: vi sao gia tang?
  (ctx, t) => {
    plain(ctx, 'q', '#fff0c4', '#e9a95c', t); shadow(ctx, 960, 942, 200, 24); const s = Math.sin(t * 13);
    tu(ctx, { hip: [960, 780], old: 1, feet: [[915, 930], [1005, 930]], hands: [[850, 780], [1056 + s * 8, 420 + s * 6]], face: { turn: 0, look: [0.4, -0.7], browY: 1, brow: -0.4, mouth: 'flat' }, head: { rot: 0.08 } });
    [[560, 420, 210, -0.2], [1370, 380, 250, 0.18], [730, 210, 130, 0.1], [1200, 190, 120, -0.1]].forEach(([x, y, z, r], i) => txt(ctx, '?', x, y + Math.sin(t * 4 + i) * 14, z * pops(t, 30.78 + i * 0.12), ['#e2543c', '#4f92a8', '#8f5a34', '#5f9a6a'][i], { stroke: '#fffaf0', lw: z * 0.18, rot: r }));
  },
  // 7: bot mi, xang dau len gia
  (ctx, t) => {
    plain(ctx, 'o', '#ffe3bd', '#d98b5a', t); const a = seg(t, 32.55, 33.1), b = seg(t, 33.5, 34.1), c = seg(t, 34.0, 34.5); shadow(ctx, 480, 880, 220, 24); shadow(ctx, 1010, 880, 200, 24);
    const pu = (k, u) => 1 + 0.16 * k + 0.05 * Math.sin(t * 22) * u; at(ctx, 480, 876, 0, [pu(a, t > 32.55 && t < 33.3 ? 1 : 0), pu(a, 0)], () => { blob(ctx, [[-150, 0], [-168, -150], [-140, -300], [-90, -330], [90, -330], [140, -300], [168, -150], [150, 0]], '#f7ecd4', 7); poly(ctx, [[-96, -326], [-120, -386], [-40, -366], [0, -392], [46, -366], [120, -386], [96, -326]], '#f7ecd4', 6); line(ctx, [[-104, -324], [104, -324]], 15, '#c98a4a'); txt(ctx, 'BỘT MÌ', 0, -176, 66, '#8f5a34'); line(ctx, [[-30, -60], [0, -118], [30, -60]], 6, '#c98a4a'); line(ctx, [[0, -40], [0, -118]], 6, '#c98a4a'); });
    at(ctx, 1010, 876, 0, [pu(b, t > 33.5 && t < 34.3 ? 1 : 0), pu(b, 0)], () => { poly(ctx, [[-140, 0], [-140, -270], [-90, -320], [140, -320], [140, 0]], '#d9402e', 7); poly(ctx, [[-60, -320], [-60, -372], [80, -372], [80, -320]], null, 18); poly(ctx, [[-150, -290], [-206, -360], [-176, -380], [-104, -318]], '#ffcf4a', 6); line(ctx, [[-96, -50], [96, -230]], 13, '#a32a1c'); line(ctx, [[96, -50], [-96, -230]], 13, '#a32a1c'); txt(ctx, 'XĂNG', 0, -142, 70, '#fffaf0', { stroke: '#8c2416', lw: 16 }); });
    tag(ctx, 480, 410 - a * 70, 1.2, Math.sin(t * 6) * 0.07); if (a > 0.1) arrowUp(ctx, 620, 400 - a * 70, 0.9 * a); tag(ctx, 1010, 420 - b * 70, 1.2, Math.sin(t * 6 + 1) * 0.07); if (b > 0.1) arrowUp(ctx, 1150, 410 - b * 70, 0.9 * b);
    at(ctx, 1300, 640, Math.PI / 2, 1.3, () => arrowUp(ctx, 0, 0, 1, '#8f5a34')); shadow(ctx, 1600, 880, 200, 24); bread(ctx, 1600, 830, 1.5); tag(ctx, 1600, lerp(650, 420, c), 1.35 + c * 0.35, Math.sin(t * 7) * 0.07, { face: 1 }); if (c > 0.1) arrowUp(ctx, 1770, lerp(640, 410, c), 1.1 * c);
  },
  // 8: nhieu tien tranh it banh
  (ctx, t) => {
    street(ctx); const up = clamp((t - 35.1) / 1.1), pr = t < 35.6 ? 0 : Math.min(10, Math.floor((t - 35.6) / 0.22)), pop = t > 35.6 && t < 37.9 ? 1 - ((t - 35.6) / 0.22 % 1) : 0;
    if (up > 0.6) for (let i = 0; i < 12; i++) { const k = (t * 0.5 + hash(i)) % 1; bill(ctx, hash(i * 3) * 1920, -80 + k * 760, 110, Math.sin(t * 3 + i) * 0.6); }
    poly(ctx, [[930, 150], [990, 150], [990, 420], [930, 420]], '#8f5a34', 6); board(ctx, 960, 230, 1.25, PRICE[pr], { pop: pop * 0.5 });
    [[250, 830, 0.92], [520, 800, 0.86], [1400, 800, 0.86], [1670, 830, 0.92]].forEach(([x, y, s], i) => mini(ctx, x, y, s, i, t, up));
    shadow(ctx, 960, 960, 330, 30, 0.28); for (const x of [740, 1180]) line(ctx, [[x, 740], [x, 954]], 22, '#7a4a2a'); poly(ctx, [[680, 712], [1240, 712], [1240, 752], [680, 752]], '#a86a3c', 6.5); const g = t > 36.4 ? 1 + 0.12 * Math.sin((t - 36.4) * 9) * clamp(1 - (t - 36.4) / 1.2) : 1; [[-160, 0], [0, 0], [160, 0]].forEach(([u]) => bread(ctx, 960 + u, 682, 0.8 * g));
    [[120, 1010, 1.12], [440, 1040, 1.12], [1490, 1040, 1.12], [1810, 1010, 1.12]].forEach(([x, y, s], i) => mini(ctx, x, y, s, i + 4, t, up));
  },
  // 9: tien ngu, gia leo thang
  (ctx, t) => {
    room(ctx); const LX = 1130, climb = kf(t, [[38.8, 0], [40.7, 0.3], [42.7, 1]]), hop = t > 40.7 ? t * 15 : t * 8;
    for (const x of [LX - 70, LX + 70]) { line(ctx, [[x + 40, 900], [x - 20, 60]], 24); line(ctx, [[x + 40, 900], [x - 20, 60]], 13, '#c98a4a', 0); } for (let i = 0; i < 10; i++) { const y = 110 + i * 82, d = lerp(-20, 40, (y - 60) / 840); line(ctx, [[LX - 70 + d, y], [LX + 70 + d, y]], 19); line(ctx, [[LX - 70 + d, y], [LX + 70 + d, y]], 9, '#e0a865', 0); }
    tag(ctx, lerp(LX + 22, LX - 8, climb), lerp(610, 210, climb) - Math.abs(Math.sin(hop)) * 10, 1.3, Math.sin(hop) * 0.09, { legs: hop, arms: 1, face: 1, text: PRICE[Math.min(10, Math.round(climb * 10))].replace('.000', 'K').replace(/\.(\d)00/, ',$1K') });
    bed(ctx); const br = (Math.sin(t * 2.6) + 1) / 2; pillow(ctx, 1560, 700, 1.05, 0, br * 0.15);
    at(ctx, 1560, 612 - br * 7, -0.05, 1 + br * 0.03, () => { bill(ctx, 0, 0, 300, 0, { face: 'sleep', br }); at(ctx, -76, -52, -0.12, 1, () => { poly(ctx, [[-42, 6], [42, 6], [18, -50], [70, -66 + br * 6], [24, -86], [-14, -58]], '#4f92a8', 5.5); blob(ctx, oval(76, -66 + br * 6, 14, 14, 9), '#fffaf0', 5); poly(ctx, [[-50, -2], [50, -2], [50, 16], [-50, 16]], '#fffaf0', 5); }); });
    for (let i = 0; i < 3; i++) { const k = (t * 0.45 + i / 3) % 1; ctx.globalAlpha = Math.min(1, (1 - k) * 2); txt(ctx, 'Z', 1590 + k * 130 + Math.sin(k * 7) * 16, 510 - k * 240, 40 + k * 56, '#fffaf0', { stroke: INK, lw: 13, rot: 0.15 }); ctx.globalAlpha = 1; }
  },
  // 10: ong cat... banh mi
  (ctx, t) => {
    room(ctx); const nod = t < 44.1 ? Math.sin((t - 42.8) * 10) * 7 : 0, no = t > 44.4 && t < 46, lift = pops(t, 47.45, 0.35), sm = seg(t, 48.5, 48.9), hx = lerp(1160, 1250, seg(t, 46.1, 46.6)), R = t < 44.2 ? [1330, 520] : no ? [1290 + Math.sin(t * 15) * 46, 540] : kf(t, [[46, [1300, 600]], [46.6, [1430, 690]], [47.45, [1430, 690]], [47.7, [1440, 560]]]);
    tu(ctx, { hip: [hx, 790], old: 1, lean: seg(t, 46.1, 46.6) * 0.14 - sm * 0.12, hands: [t < 46 ? [1040, 690] : sm > 0.5 ? [1010, 600] : [1040, 700], R], grip: [0, t < 44.2], handDir: t < 44.2 ? [undefined, -1.5] : undefined, head: { dy: nod }, face: t < 44.2 ? { turn: 0.1, look: [0, 0], lid: 0.15, browY: 0.9, mouth: 'smile' } : no ? { turn: Math.sin(t * 9) * 0.3, look: [0, 0], lid: 0.3, browY: 0.5, mouth: 'flat' } : sm > 0.3 ? { turn: 0.35, look: [0.6, 0.6], lid: 0.2, brow: -0.8, browY: 0.2, mouth: 'frown', green: sm } : { turn: 0.45, look: t < 47.4 ? [0, 0] : [0.7, 0.6], happy: t > 47.7, browY: 1, mouth: t > 46.4 ? 'grin' : 'smile' } });
    if (t < 44.2) { const e = [1330, 512]; line(ctx, [e, [e[0] + 4, e[1] - 40]], 15); line(ctx, [e, [e[0] + 4, e[1] - 38]], 8, '#f6f2e8'); }
    bed(ctx); if (lift) { shadow(ctx, 1570, 752, 130, 14); bread(ctx, 1580, 716, 1.22, -0.04, { mold: 1 }); for (let i = 0; i < 4; i++) { const a = t * (5 + i) + i * 2, x = 1580 + Math.cos(a) * (110 + i * 14), y = 630 + Math.sin(a * 1.3) * 54; for (const k of [-1, 1]) blob(ctx, oval(x + k * 9, y - 9, 9, 6, 6, k), 'rgba(235,245,250,.9)', 2.5); blob(ctx, oval(x, y, 9, 7, 7), INK, 0); } for (const k of [-1, 0, 1]) { const p = []; for (let j = 0; j < 6; j++) p.push([1580 + k * 80 + Math.sin(j * 1.2 + t * 6) * 13, 640 - j * 24]); line(ctx, p, 7, '#7aa84e'); } }
    pillow(ctx, lerp(1560, 1600, Math.min(1, lift)), 700 - lift * 268, 1, lift * 0.32); if (t > 46.6) hand(ctx, [R[0] + 8, R[1] - 2], t > 47.6 ? -0.7 : 0.4, 0);
  },
];
const CAM = [[[1180, 560, 1.06], [1330, 610, 1.28]], [[960, 540, 1], [960, 540, 1.03]], [[930, 540, 1.02], [880, 560, 1.12]], [[1220, 580, 1.2], [1240, 570, 1.26]], [[960, 540, 1], [960, 540, 1.04]], [[960, 540, 1], [960, 540, 1.04]], [[960, 540, 1], [960, 540, 1.07]], [[960, 540, 1], [980, 540, 1.04]], [[960, 540, 1], [960, 540, 1.07]], [[1280, 560, 1.12], [1290, 500, 1.04]], [[1230, 560, 1.12], [1330, 590, 1.34]]];
let grain; function getGrain() { if (!grain) { grain = createCanvas(480, 270); const c = grain.getContext('2d'), d = c.createImageData(480, 270); for (let i = 0; i < 129600; i++) { const v = 128 + (hash(i * 0.731) - 0.5) * 50; d.data.set([v, v, v, 255], i * 4); } c.putImageData(d, 0, 0); } return grain; }
export function render(t, scale = 1) {
  const cv = createCanvas(W * scale, H * scale), ctx = cv.getContext('2d'); ctx.scale(scale, scale); V.setBoil(t);
  const s = CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]), k = ease((t - CUTS[s]) / (CUTS[s + 1] - CUTS[s])); let [x, y, z] = CAM[s][0].map((v, i) => lerp(v, CAM[s][1][i], k)); const hw = 960 / z, hh = 540 / z; x = clamp(x, hw - 80, 2000 - hw); y = clamp(y, hh - 80, 1160 - hh);
  const sh = s === 4 && t > 24.9 && t < 25.2 ? (25.2 - t) * 40 : 0; ctx.save(); ctx.translate(960 + Math.sin(t * 90) * sh, 540 + Math.cos(t * 80) * sh); ctx.scale(z, z); ctx.translate(-x, -y); SCN[s](ctx, t); ctx.restore();
  let g = ctx.createRadialGradient(960, 520, 620, 960, 540, 1200); g.addColorStop(0, 'rgba(60,25,15,0)'); g.addColorStop(1, 'rgba(60,25,15,.3)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = 0.2; ctx.drawImage(getGrain(), 0, 0, W, H); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  const sb = SUBS.find(q => t >= q[0] && t < q[1]); if (sb) txt(ctx, sb[2], 960, 1006, 56, '#fff', { stroke: '#17120f', lw: 14 });
  const f = Math.max(1 - t / 0.25, (t - 49.65) / 0.35); if (f > 0) { ctx.fillStyle = `rgba(20,12,8,${clamp(f)})`; ctx.fillRect(0, 0, W, H); } return cv;
}
const [mode, a, b, out] = process.argv.slice(2);
if (mode === 'sheet') { const ts = a.split(',').map(Number), col = +b, s = 0.36, w = Math.round(W * s), h = Math.round(H * s), sh = createCanvas(w * col, h * Math.ceil(ts.length / col)), c = sh.getContext('2d'); ts.forEach((t, i) => { c.drawImage(render(t, s), (i % col) * w, Math.floor(i / col) * h); c.font = '18px Chu'; c.fillStyle = '#c00'; c.fillText(t.toFixed(2), (i % col) * w + 6, Math.floor(i / col) * h + 20); }); fs.writeFileSync(out, sh.toBuffer('image/png')); }
else if (mode === 'xuat') {
  const { spawn } = await import('node:child_process'), { once } = await import('node:events');
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-threads', '2', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] }), done = once(ff, 'close');
  for (let f = +a; f < +b; f++) { const d = Buffer.from(render(f / FPS).data()); for (let o = 0; o < d.length; o += 262144) if (!ff.stdin.write(d.subarray(o, o + 262144))) await once(ff.stdin, 'drain'); }
  ff.stdin.end(); const [code] = await done; process.exit(code);
}
