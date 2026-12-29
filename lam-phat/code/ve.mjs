// Thu vien ve: net tay, nhan vat, dao cu, lua. Toa do the gioi 1920x1080.
export const INK = '#15171a';
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a, b, k) => a + (b - a) * k;
export const ease = k => { k = clamp(k); return k * k * (3 - 2 * k); };
export const seg = (t, a, b) => ease((t - a) / (b - a));
export const outBack = k => { k = clamp(k); const c = 1.7; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2; };
// keyframes [[t, v], ...]
export function kf(t, ks) {
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) {
    const [a, va] = ks[i - 1], [b, vb] = ks[i], k = ease((t - a) / (b - a));
    return Array.isArray(va) ? va.map((v, j) => lerp(v, vb[j], k)) : lerp(va, vb, k);
  }
  return ks[ks.length - 1][1];
}
export const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

// net rung nhe kieu ve tay: doi hat giong 8 lan/giay
let boil = 0, jc = 0, AMP = 1.3;
export const setBoil = t => { boil = Math.floor(t * 8) % 4; jc = 0; };
export const freezeBoil = () => { boil = 9; jc = 0; };
const jit = (amp = AMP) => (hash(++jc * 1.37 + boil * 91.7) - 0.5) * 2 * amp;

export function trace(ctx, pts, closed, amp) {
  const p = pts.map(([x, y]) => [x + jit(amp), y + jit(amp)]), n = p.length;
  const g = i => closed ? p[(i + n) % n] : p[clamp(i, 0, n - 1)];
  ctx.beginPath(); ctx.moveTo(...p[0]);
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const [a, b, c, d] = [g(i - 1), g(i), g(i + 1), g(i + 2)];
    ctx.bezierCurveTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1]);
  }
  if (closed) ctx.closePath();
}
export function blob(ctx, pts, fill, lw = 5, stroke = INK, amp) {
  trace(ctx, pts, true, amp);
  if (fill) { ctx.fillStyle = fill; ctx.fill(); }
  if (lw) { ctx.lineWidth = lw; ctx.strokeStyle = stroke; ctx.lineJoin = 'round'; ctx.stroke(); }
}
export function line(ctx, pts, lw = 5, stroke = INK, amp) {
  trace(ctx, pts, false, amp); ctx.lineWidth = lw; ctx.strokeStyle = stroke; ctx.lineCap = ctx.lineJoin = 'round'; ctx.stroke();
}
export function poly(ctx, pts, fill, lw = 5, stroke = INK) {
  ctx.beginPath(); pts.forEach(([x, y], i) => { const q = [x + jit(), y + jit()]; i ? ctx.lineTo(...q) : ctx.moveTo(...q); }); ctx.closePath();
  if (fill) { ctx.fillStyle = fill; ctx.fill(); }
  if (lw) { ctx.lineWidth = lw; ctx.strokeStyle = stroke; ctx.lineJoin = 'round'; ctx.stroke(); }
}
export const oval = (x, y, rx, ry, n = 12, rot = 0) => Array.from({ length: n }, (_, i) => {
  const a = i / n * Math.PI * 2, u = Math.cos(a) * rx, v = Math.sin(a) * ry; return [x + u * Math.cos(rot) - v * Math.sin(rot), y + u * Math.sin(rot) + v * Math.cos(rot)];
});
// duong vien long thu: chia nho canh roi day rang cua ra ngoai
export function fur(pts, step = 26, amp = 9, seed = 1) {
  const out = []; let area = 0, n = pts.length;
  for (let i = 0; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n]; area += a[0] * b[1] - b[0] * a[1]; }
  const sg = area > 0 ? 1 : -1;
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, m = Math.max(1, Math.round(L / step));
    const nx = (b[1] - a[1]) / L * sg, ny = -(b[0] - a[0]) / L * sg;
    for (let j = 0; j < m; j++) {
      const k = j / m, h = amp * (0.25 + 1.5 * hash(seed + i * 17 + j * 3));
      out.push([lerp(a[0], b[0], k), lerp(a[1], b[1], k)]);
      const q = (j + 0.4 + 0.45 * hash(seed + i * 5 + j * 7)) / m; out.push([lerp(a[0], b[0], q) + nx * h, lerp(a[1], b[1], q) + ny * h + h * 0.35]);
    }
  }
  return out;
}
// tay chan que: 2 doan, tra ve vi tri dau mut that
export function limb(ctx, a, b, l1, l2, bend, lw = 12, side = 0) {
  let dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1; const max = (l1 + l2) * 0.995;
  if (d > max) { b = [a[0] + dx / d * max, a[1] + dy / d * max]; dx = b[0] - a[0]; dy = b[1] - a[1]; d = max; }
  const u = clamp((l1 * l1 - l2 * l2 + d * d) / (2 * d), -l1, l1), h0 = Math.sqrt(Math.max(0, l1 * l1 - u * u)), low = q => dx * q + side * -dy * q * 0.55, h = h0 * (side ? (low(1) >= low(-1) ? 1 : -1) : bend);
  const m = [a[0] + dx / d * u - dy / d * h, a[1] + dy / d * u + dx / d * h];
  ctx.beginPath(); ctx.moveTo(...a); ctx.quadraticCurveTo(lerp(a[0], m[0], 0.9), lerp(a[1], m[1], 0.9), m[0], m[1]); ctx.lineTo(...b);
  ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.lineCap = ctx.lineJoin = 'round'; ctx.stroke();
  return { end: b, dir: Math.atan2(b[1] - m[1], b[0] - m[0]) };
}
export function hand(ctx, [x, y], dir, open = 1, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(dir); ctx.scale(s, s);
  if (open) for (const a of [-0.55, -0.12, 0.32]) {
    ctx.beginPath(); ctx.moveTo(10, a * 22); ctx.lineTo(10 + Math.cos(a) * 25, a * 22 + Math.sin(a) * 22);
    ctx.lineCap = 'round'; ctx.lineWidth = 17; ctx.strokeStyle = INK; ctx.stroke(); ctx.lineWidth = 10; ctx.strokeStyle = '#f6f2e8'; ctx.stroke();
  }
  blob(ctx, oval(4, 0, 19, 17, 8), '#f6f2e8', 4);
  if (open) { for (const a of [-0.55, -0.12, 0.32]) { ctx.beginPath(); ctx.moveTo(6, a * 20); ctx.lineTo(10 + Math.cos(a) * 24, a * 22 + Math.sin(a) * 21); ctx.lineWidth = 9; ctx.strokeStyle = '#f6f2e8'; ctx.stroke(); } blob(ctx, oval(2, -17, 6, 9, 6, 0.5), '#f6f2e8', 3); }
  else for (const k of [-7, 1, 9]) line(ctx, [[12, k - 3], [22, k - 2]], 3);
  ctx.restore();
}

// ---------- MAT ----------
// f: {turn, look:[x,y], lid, eye, brow, browY, mouth, happy, blush}
export function face(ctx, r, f, o) {
  const fx = (f.turn || 0) * r * 0.3, ey = -r * 0.1, er = r * 0.25 * (f.eye || 1), gap = r * 0.25;
  for (const s of [-1, 1]) {
    const x = fx + s * gap * (1 - 0.1 * Math.abs(f.turn || 0)), rr = er * (s * (f.turn || 0) > 0 ? 0.9 : 1);
    if (f.happy) { line(ctx, [[x - rr * 0.8, ey + 6], [x, ey - rr * 0.55], [x + rr * 0.8, ey + 6]], 5.5); }
    else {
      blob(ctx, oval(x, ey, rr, rr * 1.08, 10), '#fffdf6', 4.5);
      ctx.save(); ctx.beginPath(); ctx.ellipse(x, ey, rr - 2, rr * 1.08 - 2, 0, 0, 7); ctx.clip();
      const [lx, ly] = f.look || [0, 0], pr = (f.eye || 1) > 1.2 ? rr * 0.2 : rr * 0.32;
      ctx.beginPath(); ctx.arc(x + lx * rr * 0.55, ey + ly * rr * 0.55, pr, 0, 7); ctx.fillStyle = INK; ctx.fill();
      if (f.lid) { ctx.fillStyle = o.lid || '#d9d2c4'; ctx.fillRect(x - rr * 1.2, ey - rr * 1.3, rr * 2.4, rr * 2.6 * f.lid); ctx.fillStyle = INK; ctx.fillRect(x - rr * 1.2, ey - rr * 1.3 + rr * 2.6 * f.lid, rr * 2.4, 4.5); }
      ctx.restore();
    }
  }
  if (o.bags) for (const s of [-1, 1]) line(ctx, [[fx + s * gap - er * 0.7, ey + er * 1.35], [fx + s * gap, ey + er * 1.55], [fx + s * gap + er * 0.7, ey + er * 1.35]], 2.5, '#6b665d');
  const by = ey - er * 1.35 - Math.min(f.browY || 0, 1.1) * r * 0.13, ba = (f.brow || 0) * r * 0.13;
  if (o.brow === 'uni') line(ctx, [[fx - r * 0.56, by - ba * 0.4], [fx - r * 0.24, by - 5], [fx, by + ba + 3], [fx + r * 0.24, by - 5], [fx + r * 0.56, by - ba * 0.4]], 17);
  else for (const s of [-1, 1]) line(ctx, [[fx + s * r * 0.13, by + ba], [fx + s * r * 0.3, by - 5], [fx + s * r * 0.5, by - ba * 0.5]], o.browW || 5, o.browC || INK);
  if (f.blush !== 0 && o.blush) for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(fx + s * r * 0.56, r * 0.28, r * 0.16, r * 0.1, 0, 0, 7); ctx.fillStyle = 'rgba(226,120,110,.45)'; ctx.fill(); }
  if (!o.beard) mouth(ctx, fx, r * 0.5, r, f.mouth, o);
  if (o.nose === 'big') blob(ctx, oval(fx, r * 0.24, r * 0.17, r * 0.2, 10), '#e8958a', 4.5);
  else line(ctx, [[fx + r * 0.02, r * 0.1], [fx + r * 0.1, r * 0.22], [fx - r * 0.01, r * 0.26]], 4);
}
export function mouth(ctx, x, y, r, m = 'flat', o = {}) {
  const teeth = (yy, h) => { for (const s of [-1, 1]) poly(ctx, [[x + s * 3, yy], [x + s * r * 0.17, yy], [x + s * r * 0.16, yy + h], [x + s * 4, yy + h]], '#fffdf6', 3); };
  const kid = o.kid;
  if (m === 'flat') { line(ctx, [[x - r * 0.24, y + 2], [x, y], [x + r * 0.24, y + 3]], 5); if (o.gap) teeth(y + 2, r * 0.13); }
  else if (m === 'frown') { line(ctx, [[x - r * 0.24, y + r * 0.1], [x, y - 2], [x + r * 0.24, y + r * 0.1]], 5); if (o.gap) teeth(y, r * 0.14); }
  else if (m === 'grit') {
    blob(ctx, [[x - r * 0.33, y - r * 0.09], [x, y - r * 0.12], [x + r * 0.33, y - r * 0.09], [x + r * 0.35, y + r * 0.08], [x, y + r * 0.12], [x - r * 0.35, y + r * 0.08]], '#fffdf6', 4.5);
    line(ctx, [[x - r * 0.33, y], [x + r * 0.33, y]], 3); for (const k of o.gap ? [-0.18, 0.18] : [-0.18, 0, 0.18]) line(ctx, [[x + k * r, y - r * 0.1], [x + k * r, y + r * 0.1]], 3);
  } else if (m === 'smile') { line(ctx, [[x - r * 0.32, y - r * 0.1], [x - r * 0.15, y + r * 0.08], [x + r * 0.15, y + r * 0.08], [x + r * 0.32, y - r * 0.1]], 5.5); if (o.gap) teeth(y + r * 0.05, r * 0.12); }
  else if (m === 'grin') {
    const pts = [[x - r * 0.4, y - r * 0.16], [x, y - r * 0.1], [x + r * 0.4, y - r * 0.16], [x + r * 0.27, y + r * 0.17], [x, y + r * 0.27], [x - r * 0.27, y + r * 0.17]];
    blob(ctx, pts, '#5a1d1c', 5); ctx.save(); trace(ctx, pts, true, 0); ctx.clip();
    ctx.beginPath(); ctx.ellipse(x, y + r * 0.27, r * 0.2, r * 0.13, 0, 0, 7); ctx.fillStyle = '#d3665e'; ctx.fill();
    ctx.restore(); if (o.gap) teeth(y - r * 0.1, r * 0.13); else if (!kid) poly(ctx, [[x - r * 0.24, y - r * 0.11], [x + r * 0.24, y - r * 0.11], [x + r * 0.2, y - 1], [x - r * 0.2, y - 1]], '#fffdf6', 3);
  } else if (m === 'gasp') { blob(ctx, oval(x, y + r * 0.08, r * 0.2, r * 0.27, 10), '#4a1716', 5); if (o.gap) teeth(y - r * 0.17, r * 0.12); }
}
export function headBase(ctx, r, turn, col = '#f4efe4') {
  for (const s of [-1, 1]) { const ex = s * r * 0.97 + (turn || 0) * r * -0.1; blob(ctx, oval(ex, r * 0.08, r * 0.2, r * 0.25, 9), col, 5); line(ctx, [[ex + s * 2, r * 0.0], [ex + s * 7, r * 0.1], [ex, r * 0.18]], 3); }
  const pts = oval(0, 0, r, r * 0.98, 14); blob(ctx, pts, col, 0); ctx.save(); trace(ctx, pts, true, 0); ctx.clip();
  const g = ctx.createRadialGradient(r * 0.25, -r * 0.3, r * 0.4, 0, 0, r * 1.25); g.addColorStop(0, 'rgba(190,120,80,0)'); g.addColorStop(1, 'rgba(176,110,74,.34)'); ctx.fillStyle = g; ctx.fillRect(-r * 1.2, -r * 1.2, r * 2.4, r * 2.4); ctx.restore();
  blob(ctx, pts, null, 6);
}

// ---------- NHAN VAT ----------
const ARMW = 12;
// UC: hip, lean, feet[2], hands[2], head{dx,dy,rot}, face, grip
export function ug(ctx, p) {
  const r = 92, [hx, hy] = p.hip, a = p.lean || 0, W = (u, v) => [hx + u * Math.cos(a) - v * Math.sin(a), hy + u * Math.sin(a) + v * Math.cos(a)];
  p.feet.forEach((f, i) => { const s = i ? 1 : -1, l = limb(ctx, W(s * 26, 6), f, 122, 122, p.knee ? p.knee[i] : -s, 13), e = l.end; ctx.save(); ctx.translate(...e); ctx.scale(p.toe || s, 1); blob(ctx, [[-16, -15], [12, -15], [36, 0], [38, 13], [0, 16], [-18, 10]], '#f1ebdf', 4.5); ctx.restore(); });
  const back = p.backArm ?? -1, arms = [0, 1].map(i => ({ i, s: i ? 1 : -1 }));
  const doArm = ({ i, s }) => { const l = limb(ctx, W(s * 48, -146), p.hands[i], 118, 118, s, ARMW, s); hand(ctx, l.end, p.handDir ? p.handDir[i] : l.dir, p.grip?.[i] ? 0 : 1); return l.end; };
  const ends = []; if (back >= 0) ends[back] = doArm(arms[back]);
  ctx.save(); ctx.translate(hx, hy); ctx.rotate(a);
  blob(ctx, [[-46, 0], [-52, -90], [-60, -150], [-26, -178], [28, -178], [60, -150], [50, -90], [46, 0]], '#efe8da', 5.5);
  line(ctx, [[-20, -128], [-12, -122]], 3); line(ctx, [[-8, -136], [-2, -128]], 3);
  const T = [[-60, -86], [-20, -100], [22, -132], [38, -178], [62, -156], [54, -90], [52, -20], [68, 48], [48, 34], [38, 62], [18, 38], [2, 66], [-16, 40], [-34, 62], [-46, 36], [-66, 48], [-54, -10]];
  poly(ctx, T, '#dd9a2c', 5.5);
  ctx.save(); ctx.beginPath(); T.forEach((q, i) => i ? ctx.lineTo(...q) : ctx.moveTo(...q)); ctx.clip();
  const g = ctx.createLinearGradient(-70, 0, 70, 0); g.addColorStop(0, 'rgba(70,30,0,.38)'); g.addColorStop(0.55, 'rgba(70,30,0,0)'); ctx.fillStyle = g; ctx.fillRect(-80, -190, 160, 270);
  [[-36, -66], [-4, -76], [30, -96], [44, -140], [-42, -26], [-10, -36], [24, -50], [38, -14], [6, -4], [-24, 8], [-46, 24], [26, 22], [-6, 32], [52, 30]].forEach(([x, y], i) => { blob(ctx, oval(x, y, 9.5, 7.5, 6, i), '#6d3b12', 3.5, '#2b1708'); });
  ctx.restore(); poly(ctx, T, null, 5.5); ctx.restore();
  const h = p.head || {}, c = W((h.dx || 0), -178 - r * 0.82 + (h.dy || 0));
  line(ctx, [W(0, -172), [c[0], c[1] + r * 0.6]], 24, '#efe8da', 0);
  ctx.save(); ctx.translate(...c); ctx.rotate((h.rot || 0) + a * 0.35);
  const sw = (p.hair || 0);
  for (const [x, y, rot, k] of [[-r * 0.7, -r * 0.66, -0.85, 0.72], [0, -r * 0.97, 0, 0.86], [r * 0.7, -r * 0.66, 0.85, 0.72]]) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot + sw * 0.2); ctx.scale(k, k); poly(ctx, [[-22, 14], [-38, -16], [-20, -10], [-22, -46], [-4, -18], [6, -56], [12, -18], [30, -40], [24, -8], [40, -10], [22, 14]], INK, 3); ctx.restore(); }
  headBase(ctx, r, p.face.turn);
  const fx = (p.face.turn || 0) * r * 0.3; ctx.save(); ctx.beginPath(); ctx.arc(0, 0, r - 4, 0, 7); ctx.clip(); ctx.beginPath(); ctx.ellipse(fx, r * 0.66, r * 0.66, r * 0.46, 0, 0, 7); ctx.fillStyle = 'rgba(120,112,104,.26)'; ctx.fill();
  for (let i = 0; i < 26; i++) { const u = fx + (hash(i * 3 + 1) - 0.5) * r * 1.2, v = r * (0.42 + hash(i * 7 + 2) * 0.5); ctx.fillStyle = 'rgba(40,38,36,.55)'; ctx.fillRect(u, v, 3, 5); } ctx.restore();
  face(ctx, r, p.face, { brow: 'uni', gap: 1 }); if (p.sweat) sweat(ctx, r, p.sweat); ctx.restore();
  arms.forEach(q => { if (q.i !== back) ends[q.i] = doArm(q); });
  return { ends, head: c };
}
function sweat(ctx, r, t) { for (let i = 0; i < 6; i++) { const k = (t * 1.9 + hash(i * 5)) % 1, s = i % 2 ? 1 : -1, x = s * (r * 1.0 + k * 60), y = -r * 0.55 - Math.sin(k * 3) * 46 + (i >> 1) * 22; ctx.globalAlpha = 1 - k; blob(ctx, oval(x, y, 9, 5, 6, s * -0.5), '#9fe4ee', 2.5, '#2b6b78'); ctx.globalAlpha = 1; } }

// BO: x,y(chan), sit 0..1, hands, head, face, club(goc) | null
export function bo(ctx, p) {
  const r = 90, s = p.sit || 0, x = p.x, y = p.y, hy = y - 150 + s * 98 + (p.dy || 0), lx = p.leanX || 0;
  const sh = hy - 196, L = -1, bot = y - 26 + s * 14;
  blob(ctx, oval(x, y + 12, 200, 26, 12), 'rgba(8,12,18,.32)', 0);
  poly(ctx, fur([[x - 84 + lx, sh - 28], [x + 84 + lx, sh - 28], [x + 142, sh + 90], [x + 164 + s * 34, bot], [x - 164 - s * 34, bot], [x - 142, sh + 90]], 30, 11, 3), '#3d2d24', 5.5);
  for (const k of [-1, 1]) { const f = [x + k * (56 + s * 62), y - 4]; limb(ctx, [x + k * 40, hy + 26], f, 78, 78, -k, 15); poly(ctx, fur([[f[0] - 34, f[1] - 34], [f[0] + 34, f[1] - 34], [f[0] + 38 + (k > 0 ? 14 : 0), f[1] + 14], [f[0] - 38 - (k < 0 ? 14 : 0), f[1] + 14]], 22, 6, 9), '#7a5638', 4.5); }
  const B = oval(x + lx * 0.6, hy - 92, 112, 128, 14); blob(ctx, B, '#efe8da', 6);
  ctx.save(); trace(ctx, B, true, 0); ctx.clip(); const g = ctx.createLinearGradient(x - 120, 0, x + 120, 0); g.addColorStop(0, 'rgba(60,66,86,.36)'); g.addColorStop(0.6, 'rgba(60,66,86,0)'); ctx.fillStyle = g; ctx.fillRect(x - 140, hy - 240, 280, 300); ctx.restore();
  line(ctx, [[x + 8 + lx * 0.6, hy - 56], [x + 16 + lx * 0.6, hy - 48], [x + 7 + lx * 0.6, hy - 43]], 4);
  poly(ctx, fur([[x - 104, hy - 22], [x, hy - 2], [x + 104, hy - 22], [x + 96, hy + 48], [x + 20, hy + 40], [x - 20, hy + 40], [x - 96, hy + 48]], 28, 9, 5), '#4b382c', 5);
  for (const k of [-1, 1]) { const P = [[x + k * 34 + lx, sh - 40], [x + k * 98 + lx, sh - 18], [x + k * 146, sh + 96], [x + k * (166 + s * 34), bot], [x + k * (104 + s * 30), bot - 8], [x + k * 98, sh + 120], [x + k * 80, sh + 40]]; poly(ctx, fur(P, 28, 9, 11 + k), '#4d392c', 5.5); for (const [u, v] of [[118, 60], [128, 120], [140, 168], [104, 30]]) line(ctx, [[x + k * u, sh + v], [x + k * (u + 5), sh + v + 16]], 3.5, '#2b1f18'); }
  const cl = (e, d) => { if (p.club != null) club(ctx, e[0], e[1], p.club); };
  const hd = p.head || {}, c = [x + lx * 1.5 + (hd.dx || 0), sh - 74 + (hd.dy || 0)], ends = [];
  const arm = i => { const k = i ? 1 : -1, l = limb(ctx, [x + k * 88 + lx, sh + 4], p.hands[i], 134, 134, k, ARMW + 1, k); if (p.club != null && i === (p.clubHand ?? 1)) cl(l.end); hand(ctx, l.end, p.handDir ? p.handDir[i] : l.dir, p.grip?.[i] || (p.club != null && i === (p.clubHand ?? 1)) ? 0 : 1, 1.1); ends[i] = l.end; };
  if (p.armsBack) { arm(0); arm(1); }
  ctx.save(); ctx.translate(...c); ctx.rotate(hd.rot || 0);
  headBase(ctx, r, p.face.turn);
  // vong xuong tren dau
  const fx = (p.face.turn || 0) * r * 0.12;
  for (const k of [-1, 1]) { blob(ctx, oval(k * r * 0.92 + fx, -r * 0.6, 12, 12, 7), '#e9dfc6', 4); blob(ctx, oval(k * r * 0.99 + fx, -r * 0.45, 12, 12, 7), '#e9dfc6', 4); }
  blob(ctx, [[-r * 0.9 + fx, -r * 0.58], [-r * 0.4 + fx, -r * 0.71], [r * 0.4 + fx, -r * 0.71], [r * 0.9 + fx, -r * 0.58], [r * 0.9 + fx, -r * 0.42], [r * 0.4 + fx, -r * 0.55], [-r * 0.4 + fx, -r * 0.55], [-r * 0.9 + fx, -r * 0.42]], '#e9dfc6', 4.5);
  for (const k of [-0.5, -0.2, 0.1, 0.4]) line(ctx, [[k * r + fx, -r * 0.7], [k * r + 6 + fx, -r * 0.55]], 3, '#7f7560');
  const bx = (p.face.turn || 0) * r * 0.26;
  poly(ctx, fur([[-r * 0.92, r * 0.1], [-r * 0.5 + bx, r * 0.24], [bx, r * 0.28], [r * 0.5 + bx, r * 0.24], [r * 0.92, r * 0.1], [r * 0.86, r * 0.76], [r * 0.45 + bx, r * 1.24], [bx, r * 1.44], [-r * 0.45 + bx, r * 1.24], [-r * 0.86, r * 0.76]], 24, 10, 21), '#9b9c9d', 5.5);
  for (const [u, v] of [[-0.5, 0.8], [-0.2, 1.05], [0.2, 1.05], [0.5, 0.8], [0, 0.88]]) line(ctx, [[u * r + bx, v * r], [u * r + bx + 4, v * r + 16]], 3.5, '#65676a');
  face(ctx, r, p.face, { beard: 1, brow: 'two', browW: 13, browC: '#77797b', nose: 'big', bags: 1 });
  mouth(ctx, (p.face.turn || 0) * r * 0.3, r * 0.6, r * 0.92, p.face.mouth, {}); blob(ctx, oval((p.face.turn || 0) * r * 0.3, r * 0.24, r * 0.19, r * 0.21, 10), '#e8958a', 4.5);
  ctx.restore();
  if (!p.armsBack) { arm(0); arm(1); }
  return { ends, head: c };
}

// TI: x,y, sit, blanket, hands, head, face
export function ti(ctx, p) {
  const r = 84, s = p.sit || 0, x = p.x, y = p.y + (p.jump ? -p.jump : 0), hy = y - 92 + s * 52, lx = p.leanX || 0;
  blob(ctx, oval(p.x, p.y + 10, 100, 18, 10), 'rgba(8,12,18,.30)', 0);
  for (const k of [-1, 1]) { const f = p.feet ? p.feet[k > 0 ? 1 : 0] : [x + k * (30 + s * 34), y - 2]; limb(ctx, [x + k * 24, hy], f, 52, 52, -k, 11); line(ctx, [[f[0] - 4, f[1]], [f[0] + k * 24, f[1] + 3]], 12); }
  if (p.blanket) { const w = p.flap || 0; poly(ctx, fur([[x - 60 + lx, hy - 122], [x + 60 + lx, hy - 122], [x + 112 + w * 60, hy - 20 - w * 40], [x + 100 + w * 74, hy + 30 - w * 46], [x - 100 - w * 74, hy + 30 - w * 46], [x - 112 - w * 60, hy - 20 - w * 40]], 24, 9, 31), '#7b5f3c', 5.5); }
  poly(ctx, [[x - 40 + lx, hy - 112], [x + 40 + lx, hy - 112], [x + 60, hy - 6], [x + 70, hy + 34], [x + 48, hy + 20], [x + 32, hy + 42], [x + 10, hy + 22], [x - 10, hy + 44], [x - 30, hy + 22], [x - 48, hy + 40], [x - 70, hy + 24], [x - 60, hy - 6]], '#cb934b', 5.5);
  if (p.blanket && !p.flap) for (const k of [-1, 1]) poly(ctx, fur([[x + k * 12 + lx, hy - 116], [x + k * 62 + lx, hy - 120], [x + k * 108, hy - 20], [x + k * 98, hy + 28], [x + k * 40, hy + 18], [x + k * 30, hy - 50]], 22, 8, 41 + k), '#94744b', 5);
  if (p.blanket) poly(ctx, fur([[x - 72 + lx, hy - 122], [x + lx, hy - 134], [x + 72 + lx, hy - 122], [x + 58 + lx, hy - 90], [x + lx, hy - 82], [x - 58 + lx, hy - 90]], 18, 9, 51), '#d8c39a', 5);
  const hd = p.head || {}, c = [x + lx * 1.4 + (hd.dx || 0), hy - 184 + (hd.dy || 0)], ends = [];
  const arm = i => { const k = i ? 1 : -1, l = limb(ctx, [x + k * 42 + lx, hy - 88], p.hands[i], 84, 84, k, 10, k); hand(ctx, l.end, p.handDir ? p.handDir[i] : l.dir, p.grip?.[i] ? 0 : 1, 0.82); ends[i] = l.end; };
  if (p.armsBack) { arm(0); arm(1); }
  ctx.save(); ctx.translate(...c); ctx.rotate(hd.rot || 0);
  ctx.save(); ctx.translate(0, -r * 0.92); ctx.rotate((p.hair || 0) * 0.4 + 0.18); poly(ctx, [[-10, 6], [-14, -20], [-34, -52], [-8, -36], [-2, -74], [12, -38], [40, -62], [26, -28], [50, -26], [18, -12], [10, 6]], INK, 3); blob(ctx, oval(1, -6, 15, 9, 8), '#b5532a', 4); ctx.restore();
  headBase(ctx, r, p.face.turn); line(ctx, [[-20, -r * 0.93], [-8, -r * 0.8], [-2, -r * 0.94], [10, -r * 0.82], [20, -r * 0.93]], 5);
  face(ctx, r, p.face, { brow: 'two', browW: 5.5, blush: 1, kid: 1 }); ctx.restore();
  if (!p.armsBack) { arm(0); arm(1); }
  return { ends, head: c };
}

// ---------- DAO CU ----------
export function stick(ctx, x1, y1, x2, y2, w = 15) { ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.lineWidth = w + 9; ctx.strokeStyle = INK; ctx.stroke(); ctx.lineWidth = w; ctx.strokeStyle = '#8f5a30'; ctx.stroke(); ctx.beginPath(); ctx.moveTo(lerp(x1, x2, 0.12), lerp(y1, y2, 0.12)); ctx.lineTo(lerp(x1, x2, 0.7), lerp(y1, y2, 0.7)); ctx.lineWidth = 3; ctx.strokeStyle = '#5e3718'; ctx.stroke(); }
export function club(ctx, x, y, rot) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  blob(ctx, [[-13, 34], [-15, -20], [-24, -80], [-42, -140], [-30, -184], [4, -198], [36, -180], [42, -136], [22, -80], [14, -20], [13, 34]], '#7d4d2b', 5.5);
  for (const [a, b, c] of [[-14, -150, 10], [14, -120, 8], [6, -170, 7], [-8, -98, 7]]) blob(ctx, oval(a, b, c, c * 1.2, 7), '#54301a', 3.5); line(ctx, [[-3, 20], [-5, -40], [-10, -76]], 3, '#54301a'); ctx.restore();
}
export function furRug(ctx, x, y, rot, s = 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); poly(ctx, fur([[-92, -44], [-10, -62], [84, -50], [104, 10], [66, 58], [-24, 48], [-98, 38]], 24, 10, 61), '#94744b', 5.5); poly(ctx, fur([[-88, -48], [80, -56], [84, -28], [-86, -20]], 20, 8, 71), '#d8c39a', 5); ctx.restore(); }

// ---------- LUA ----------
export function fire(ctx, x, y, w, h, t, seed = 0, lean = 0, ink = true) {
  if (h < 4) return;
  const lay = (k, kw, col, lw, ph) => {
    const n = 5, pts = [[x - w * kw, y]], H = h * k;
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n * 2 - 1, env = (1 - Math.abs(u) ** 1.7 * 0.78), f = 0.8 + 0.2 * Math.sin(t * (9 + i * 1.7) + i * 2.1 + seed + ph) + 0.1 * Math.sin(t * 17 + i * 5 + seed);
      const tip = H * env * f, sway = Math.sin(t * 6.3 + i * 1.3 + seed + ph) * w * 0.13 + lean * tip;
      pts.push([x + (u - 0.12) * w * kw * 0.95 + sway * 0.35, y - tip * 0.55], [x + u * w * kw * 0.72 + sway, y - tip]);
      if (i < n - 1) pts.push([x + (u + 0.2) * w * kw * 0.86 + sway * 0.4, y - tip * (0.46 + 0.08 * Math.sin(t * 11 + i))]);
    }
    pts.push([x + w * kw, y], [x + w * kw * 0.6, y + w * 0.13], [x - w * kw * 0.6, y + w * 0.13]);
    blob(ctx, pts, col, lw, '#a8330d', 1);
  };
  lay(1, 1, '#f0701b', ink ? 6 : 0, 0); lay(0.74, 0.76, '#fba524', 0, 1.3); lay(0.48, 0.5, '#ffe06a', 0, 2.2); lay(0.24, 0.28, '#fff6cf', 0, 3);
  for (let i = 0; i < 3; i++) { const k = (t * 0.95 + hash(seed + i * 3.3)) % 1, s = Math.min(1, h / 260) * (1 - k) * 22; if (s > 3) { const a = x + (hash(seed + i * 9) - 0.5) * w * 0.9 + Math.sin(t * 5 + i) * 14 + lean * h * (1 + k * 0.4), b = y - h * (0.88 + k * 0.42); blob(ctx, [[a, b - s * 1.7], [a + s * 0.8, b], [a, b + s * 0.8], [a - s * 0.8, b]], '#fba524', 4, '#a8330d'); } }
}
export function embers(ctx, x, y, w, h, t, n, seed = 0, drift = 0) {
  for (let i = 0; i < n; i++) { const life = 1.1 + hash(seed + i) * 0.9, k = ((t + hash(seed + i * 2.7) * life) % life) / life; const a = x + (hash(seed + i * 5.1) - 0.5) * w + Math.sin(k * 7 + i) * 22 + drift * k * h, b = y - k * h; ctx.globalAlpha = (1 - k) * 0.95; ctx.beginPath(); ctx.arc(a, b, 2.2 + 3 * hash(i * 1.9) * (1 - k), 0, 7); ctx.fillStyle = i % 3 ? '#ffb23e' : '#ffe58a'; ctx.fill(); }
  ctx.globalAlpha = 1;
}
export function smoke(ctx, x, y, h, t, n, w = 40, seed = 0, a0 = 0.4, col = '190,196,204') { n *= 3; a0 *= 0.5; for (let i = 0; i < n; i++) { const k = (t * 0.42 + i / n + hash(seed) * 0.5) % 1; ctx.beginPath(); ctx.arc(x + Math.sin(k * 5 + i * 1.7 + seed) * w * k + k * w * 0.6, y - k * h, 6 + k * w * 0.85, 0, 7); ctx.fillStyle = `rgba(${col},${a0 * (1 - k) * Math.min(1, k * 7)})`; ctx.fill(); } }
export function glow(ctx, x, y, r, a, col = '255,150,50') { const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(0.45, `rgba(${col},${a * 0.38})`); g.addColorStop(1, `rgba(${col},0)`); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); }

export const PIT = { x: 1090, y: 888, rx: 196, ry: 56 };
function stones(ctx, front) {
  const n = 13; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2 + 0.2, v = Math.sin(a); if ((v > -0.05) !== front) continue; const x = PIT.x + Math.cos(a) * PIT.rx, y = PIT.y + v * PIT.ry, s = 34 + hash(i) * 12 + v * 7, c = ['#454c54', '#3b4249', '#525a62'][i % 3]; blob(ctx, oval(x, y, s * 1.12, s * 0.8, 9, hash(i * 4) - 0.5), c, 5.5); line(ctx, [[x - s * 0.5, y - s * 0.35], [x, y - s * 0.5], [x + s * 0.4, y - s * 0.38]], 4, '#7d868d'); }
}
export function pitBack(ctx) { blob(ctx, oval(PIT.x, PIT.y + 22, PIT.rx + 60, PIT.ry + 26, 14), 'rgba(6,10,16,.36)', 0); stones(ctx, false); blob(ctx, oval(PIT.x, PIT.y, PIT.rx - 16, PIT.ry - 8, 12), '#1d1f22', 0); }
export function grass(ctx, burnt = 0) { const c = burnt ? '#2b2622' : '#b48c3c'; for (let i = 0; i < 24; i++) { const u = (hash(i * 2.2) - 0.5) * 230, v = (hash(i * 3.1) - 0.5) * 38, a = -0.4 - hash(i * 1.3) * 2.3, L = 34 + hash(i * 6) * 42; const p = [[PIT.x + u, PIT.y + v], [PIT.x + u + Math.cos(a) * L * 0.5, PIT.y + v + Math.sin(a) * L * 0.42], [PIT.x + u + Math.cos(a) * L, PIT.y + v + Math.sin(a) * L * 0.62]]; line(ctx, p, 7, INK); line(ctx, p, 3.5, c); } }
export const pitFront = ctx => stones(ctx, true);

// ---------- PHONG NEN (ve mot lan) ----------
export function background(ctx) {
  freezeBoil();
  let g = ctx.createLinearGradient(0, -300, 0, 760); g.addColorStop(0, '#16222c'); g.addColorStop(0.55, '#2d434f'); g.addColorStop(1, '#5b7682'); ctx.fillStyle = g; ctx.fillRect(-320, -320, 2620, 1720);
  for (let i = 0; i < 7; i++) { const y = -190 + i * 118, p = [[700, y + 60]]; for (let x = 760; x <= 2320; x += 130) p.push([x, y + Math.sin(x * 0.006 + i * 2) * 26 + hash(x + i) * 18]); p.push([2320, y + 105], [700, y + 118]); blob(ctx, p, `rgba(${20 + i * 7},${34 + i * 9},${44 + i * 10},.42)`, 0); }
  const mt = (x, y, w, h, c) => { const p = [[x - w, y], [x - w * 0.55, y - h * 0.48], [x - w * 0.2, y - h * 0.9], [x + w * 0.08, y - h], [x + w * 0.42, y - h * 0.6], [x + w, y]]; poly(ctx, p, c, 5); poly(ctx, [[x - w * 0.36, y - h * 0.7], [x - w * 0.2, y - h * 0.9], [x + w * 0.08, y - h], [x + w * 0.35, y - h * 0.68], [x + w * 0.2, y - h * 0.6], [x + w * 0.08, y - h * 0.72], [x - w * 0.08, y - h * 0.58], [x - w * 0.2, y - h * 0.7]], '#b9cad2', 4); line(ctx, [[x + w * 0.1, y - h * 0.5], [x + w * 0.22, y - h * 0.3], [x + w * 0.2, y - h * 0.12]], 4, '#2d3a43'); };
  mt(1420, 715, 190, 140, '#4a5c67'); mt(2120, 715, 270, 250, '#43545f'); mt(1790, 720, 230, 210, '#526570');
  g = ctx.createLinearGradient(0, 690, 0, 1100); g.addColorStop(0, '#8ea5b0'); g.addColorStop(1, '#6d8592');
  blob(ctx, [[600, 740], [1200, 700], [1700, 716], [2320, 690], [2400, 1450], [600, 1450]], g, 5);
  // nen da truoc hang
  blob(ctx, [[-340, 770], [300, 752], [900, 752], [1180, 790], [1330, 850], [1520, 930], [1420, 1030], [1540, 1120], [1300, 1420], [-340, 1420]], '#535d65', 0);
  for (let i = 0; i < 46; i++) { const x = -250 + hash(i) * 1650, y = 800 + hash(i * 3) * 470; line(ctx, [[x, y], [x + 22 + hash(i * 5) * 40, y + 3], [x + 60 + hash(i * 5) * 50, y - 2]], 3.5, 'rgba(32,38,44,.6)'); }
  // khoi da hang
  const rock = [[-340, -340], [980, -340], [985, -120], [1010, 60], [1060, 250], [1090, 420], [1150, 600], [1215, 760], [1120, 792], [900, 770], [760, 780], [-340, 820]];
  g = ctx.createLinearGradient(0, 0, 1200, 0); g.addColorStop(0, '#39424a'); g.addColorStop(1, '#69737c'); blob(ctx, rock, g, 7);
  const cr = [[[820, -330], [800, -100], [850, 90], [840, 260], [900, 430], [890, 610], [940, 760]], [[920, -330], [930, -60], [960, 140], [980, 330], [1040, 520], [1060, 700]], [[640, -330], [690, -160], [740, 0], [770, 190]], [[380, -330], [300, -220], [120, -120], [-40, 60], [-120, 260]], [[1000, 260], [1030, 420], [1100, 590]]];
  cr.forEach((c, i) => { line(ctx, c.map(([x, y]) => [x + 9, y]), 13, 'rgba(24,30,36,.35)'); line(ctx, c, 5); }); line(ctx, [[1010, 90], [1052, 260], [1082, 430], [1140, 600]], 9, 'rgba(176,196,206,.4)');
  // long hang
  const mouth = [[-340, 830], [-340, 420], [-150, 230], [40, 70], [260, -10], [470, 20], [610, 130], [690, 310], [730, 520], [770, 700], [800, 800], [300, 812]];
  g = ctx.createRadialGradient(300, 780, 60, 300, 560, 760); g.addColorStop(0, '#353c42'); g.addColorStop(1, '#0e1216'); blob(ctx, mouth, g, 7);
  for (const c of [[[90, 160], [50, 330], [90, 520], [40, 720]], [[250, 90], [230, 260], [262, 420]], [[610, 250], [636, 420], [668, 610]]]) line(ctx, c, 5, '#0a0d10');
  // o nam
  poly(ctx, fur([[-330, 720], [-160, 640], [60, 650], [230, 720], [330, 800], [300, 856], [-330, 868]], 30, 13, 81), '#5f4a34', 5.5); poly(ctx, fur([[-330, 700], [-190, 606], [0, 622], [120, 700], [40, 756], [-330, 780]], 28, 12, 83), '#8b7150', 5.5); poly(ctx, fur([[60, 740], [190, 700], [330, 770], [300, 826], [90, 830]], 26, 11, 85), '#a58c66', 5);
  // tuyet tren da, tang da
  const snowRock = (x, y, w, h) => { poly(ctx, [[x - w, y], [x - w * 0.8, y - h * 0.6], [x - w * 0.2, y - h], [x + w * 0.5, y - h * 0.86], [x + w * 0.96, y - h * 0.4], [x + w, y]], '#47525b', 6); blob(ctx, [[x - w * 0.84, y - h * 0.56], [x - w * 0.2, y - h * 1.08], [x + w * 0.52, y - h * 0.94], [x + w * 0.98, y - h * 0.44], [x + w * 0.55, y - h * 0.56], [x + w * 0.3, y - h * 0.4], [x, y - h * 0.62], [x - w * 0.4, y - h * 0.42]], '#c3d2d9', 5); };
  snowRock(1255, 800, 92, 104); snowRock(1890, 830, 160, 130); snowRock(130, 1120, 180, 128); snowRock(1960, 1130, 210, 160);
  for (const [x, y, w, h] of [[1700, 1050, 300, 52], [1560, 880, 150, 22], [640, 1130, 260, 40], [2050, 940, 190, 28]]) { blob(ctx, oval(x, y + 9, w, h, 14), 'rgba(58,80,94,.5)', 0); blob(ctx, oval(x, y, w, h, 14), '#b4c6ce', 0); }
  for (const [x, y, s] of [[760, 1010, 20], [840, 1024, 11], [1420, 1010, 15], [420, 1000, 14], [1600, 985, 10]]) blob(ctx, oval(x, y, s * 1.5, s, 8), '#3d464d', 4.5);
}
export function curtain(ctx, t, burn = 0) {
  const X = 345, Y = 176, W = 300, H = 590, sway = i => Math.sin(t * 1.5 + i) * 6;
  if (burn < 0.97) {
    const L = H * (1 - burn * 0.9), top = [], bot = []; for (let i = 0; i <= 8; i++) { const k = i / 8; top.push([X + k * W, Y + k * 42 + (i % 2 ? 26 : 8)]); bot.unshift([X + 4 + k * W + sway(k * 3) * 1.6, Y + k * 42 + L + (hash(i + Math.floor(burn * 14)) - 0.5) * (30 + burn * 120)]); }
    poly(ctx, [...top, ...bot], burn > 0.05 ? '#a07c50' : '#bb9766', 5.5);
    ctx.save(); ctx.beginPath(); [...top, ...bot].forEach((q, i) => i ? ctx.lineTo(...q) : ctx.moveTo(...q)); ctx.clip();
    [[60, 90], [190, 130], [110, 240], [240, 300], [50, 350], [170, 430], [255, 480], [80, 520]].forEach(([u, v], i) => blob(ctx, oval(X + u, Y + v, 26 + hash(i) * 16, 36, 8, hash(i * 2)), '#7d5b38', 0));
    for (const u of [70, 150, 230]) line(ctx, [[X + u, Y + 30], [X + u + 10, Y + 260], [X + u - 4, Y + 640]], 6, 'rgba(50,34,18,.35)');
    if (burn > 0.02) { bot.forEach(([a, b]) => { ctx.beginPath(); ctx.arc(a, b, 46, 0, 7); ctx.fillStyle = 'rgba(22,14,10,.75)'; ctx.fill(); }); } ctx.restore();
  }
  line(ctx, [[X - 82, Y - 32], [X + 160, Y + 6], [X + W + 86, Y + 46]], 27); line(ctx, [[X - 82, Y - 32], [X + 160, Y + 6], [X + W + 86, Y + 46]], 17, burn > 0.6 ? '#3a2a20' : '#7b5a3a', 0);
  for (const k of [0, 0.33, 0.66, 1]) blob(ctx, oval(X + 6 + k * (W - 12), Y + k * 40 + 6, 9, 21, 8), null, 6, '#c9b183');
}
