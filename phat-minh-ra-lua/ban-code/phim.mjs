// Phat minh ra lua - ban ve bang code, 30 giay, 1920x1080, 24 hinh/giay.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import * as V from './ve.mjs';
const require = createRequire(path.join(os.homedir(), '.claude/skills/directing-stickman-videos/package.json'));
const { createCanvas, GlobalFonts } = require('@napi-rs/canvas');
GlobalFonts.registerFromPath('C:/Windows/Fonts/arialbd.ttf', 'ChuPhuDe');
const { kf, seg, lerp, clamp, ease, hash, outBack, PIT } = V;
export const FPS = 24, DUR = 30, W = 1920, H = 1080;
const BS = 1.6, BX = -320, BY = -320;
let bg;
function getBg() { if (!bg) { bg = createCanvas(2620 * BS, 1720 * BS); const c = bg.getContext('2d'); c.scale(BS, BS); c.translate(-BX, -BY); V.background(c); } return bg; }
let grain;
function getGrain() { if (!grain) { grain = createCanvas(480, 270); const c = grain.getContext('2d'), d = c.createImageData(480, 270); for (let i = 0; i < 480 * 270; i++) { const v = 128 + (hash(i * 0.731) - 0.5) * 60; d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = v; d.data[i * 4 + 3] = 255; } c.putImageData(d, 0, 0); } return grain; }

export const SUBS = [
  [0.30, 3.22, 'Ngày xửa ngày xưa, phát minh vĩ đại nhất'], [3.30, 5.40, 'của loài người bắt đầu từ…'], [5.95, 7.30, '…hai que củi.'],
  [8.00, 9.55, 'Lần đầu tiên, cả bộ lạc được sưởi ấm.'], [9.70, 11.30, 'Ục thành người hùng.'],
  [15.28, 17.50, 'Nhưng ấm rồi lại muốn ấm hơn.'], [17.68, 18.70, 'Lửa to thêm.'], [18.85, 20.30, 'To thêm nữa…'],
  [24.38, 27.25, 'Đêm đó, cả bộ lạc ấm nhất từ trước tới nay.'], [27.48, 29.90, 'Chỉ có điều… không còn nhà.'],
];
// chieu cao ngon lua theo thoi gian
export const fireH = t => t < 5.92 ? 0 : kf(t, [[5.92, 0], [6.0, 74], [6.25, 52], [7.7, 66], [8.5, 250], [13.4, 235], [14.6, 135], [16.62, 130], [16.85, 430], [17.4, 310], [18.36, 310], [18.6, 640], [19.3, 500], [22.9, 440]]);
const curtainBurn = t => t < 19.75 ? 0 : kf(t, [[19.75, 0], [20.6, 0.12], [21.6, 0.42], [23, 0.75], [23.01, 1]]);
const caveH = t => t < 20.8 ? 0 : t < 23 ? kf(t, [[20.8, 0], [21.6, 150], [23, 330]]) : 470;
const blinkAt = (t, ...a) => a.some(b => t > b && t < b + 0.13) ? 1 : 0;
const shiver = (t, k, a = 2.6) => Math.sin(t * 74 + k * 2) * a;

const CUTS = [0, 3.28, 4.3, 5.72, 7.8, 11.6, 15.2, 17.6, 18.8, 21, 23, 27.32, 28.36, 30];
function cam(t) {
  const s = CUTS.findIndex((c, i) => t >= c && t < CUTS[i + 1]), k = (t - CUTS[s]) / (CUTS[s + 1] - CUTS[s]), e = ease(k), m = (a, b) => a.map((v, i) => lerp(v, b[i], i === 2 ? e : e));
  const T = [
    [[985, 600, 1.0], [985, 620, 1.12]], [[545, 640, 1.8], [545, 632, 1.88]], [[1085, 800, 2.2], [1085, 808, 2.75]], [[1040, 690, 1.95], [1035, 670, 1.72]],
    [[1000, 480, 0.84], [985, 470, 0.88]], [[960, 640, 1.1], [975, 660, 1.24]], [[1270, 690, 1.42], [1265, 670, 1.36]], [[800, 640, 1.34], [830, 620, 1.28]],
    [[930, 560, 1.06], [860, 530, 0.95]], [[800, 560, 1.08], [760, 570, 1.18]], [[1080, 520, 0.88], [1100, 560, 0.93]], [[1450, 790, 1.62], [1440, 796, 1.76]], [[1380, 720, 1.14], [1330, 690, 1.0]],
  ][s];
  let [x, y, z] = m(T[0], T[1]);
  const hw = W / 2 / z, hh = H / 2 / z; x = clamp(x, BX + hw + 14, BX + 2620 - hw - 14); y = clamp(y, BY + hh + 14, BY + 1720 - hh - 14);
  return { x, y, z, s };
}

function actors(ctx, t, s) {
  const F = fireH(t), wv = Math.sin(t * 3.1) * 7, wv2 = Math.sin(t * 3.1 + 1.6) * 7;
  const pit = (burnt, lay) => { V.pitBack(ctx); if (!lay) V.grass(ctx, burnt); };
  const sticksGround = () => { V.stick(ctx, 1322, 962, 1444, 948); V.stick(ctx, 1336, 984, 1452, 978); };

  if (s <= 3) { // danh lua
    const lit = t >= 5.92, sh = shiver(t, 0), rub = Math.sin(t * 34);
    V.bo(ctx, { x: 535 + shiver(t, 1), y: 930, hands: [[462, 838], [636, 776]], club: 0.34, clubHand: 1, elbow: [-1, 1], face: lit && t > 6.35 ? { turn: 0.55, look: [0.8, 0.4], eye: 1.25, browY: 1, mouth: 'gasp' } : s === 1 ? { turn: kf(t, [[3.3, 0.35], [3.9, 0.35], [4.2, 0]]), look: kf(t, [[3.28, [0.8, 0.3]], [3.5, [0.7, 0.2]], [3.72, [0.4, -0.9]], [4.0, [-0.6, -0.8]], [4.2, [-0.8, 0]]]), lid: 0.26, brow: 0, browY: 0.6, mouth: 'flat' } : { turn: 0.4, look: [0.7, 0.2], lid: 0.38, browY: 0.2, mouth: t < 3.2 ? 'grit' : 'flat' }, head: { dy: Math.abs(shiver(t, 3, 2)) } });
    pit(0);
    let hs, grip = [0, 0], dirs;
    if (!lit) { V.stick(ctx, 1030, 896, 1146, 884, 20); hs = [[1070 + rub * 5, 786 + rub * 14], [1102 - rub * 5, 786 - rub * 14]]; dirs = [0.1, 0.1]; }
    else hs = kf(t, [[5.92, [1070, 786, 1102, 786]], [6.2, [988, 812, 1176, 792]], [7.8, [984, 806, 1182, 784]]]), hs = [[hs[0], hs[1]], [hs[2], hs[3]]], grip = [1, 1];
    if (s >= 2) V.smoke(ctx, 1088, 880, lit ? 260 : lerp(60, 230, seg(t, 4.3, 5.7)), t, lit ? 5 : Math.round(lerp(2, 8, seg(t, 4.3, 5.7))), 34, 2, lit ? 0.2 : 0.42);
    if (!lit) V.stick(ctx, 1086 + rub * 2, 888, 1086, 668, 17);
    if (lit) { V.stick(ctx, hs[0][0] - 8, hs[0][1] + 76, hs[0][0] + 4, hs[0][1] - 118); V.stick(ctx, hs[1][0] + 4, hs[1][1] + 74, hs[1][0] + 40, hs[1][1] - 112); }
    const pop = lit ? outBack((t - 6.0) / 0.3) : 0;
    V.ug(ctx, { hip: [884, 826], lean: 0.34 - pop * 0.12, feet: [[786, 922], [932, 926]], knee: [-1, -1], toe: -1, hands: hs, elbow: [1, 1], grip, handDir: dirs, hair: sh * 0.12 + pop * 0.2, sweat: !lit && t, head: { dx: lit ? 0 : rub * 2, dy: -pop * 6, rot: 0.06 }, face: lit ? { turn: 0.34, look: t < 6.05 ? [0.4, 0.8] : [0.35, 0.8], eye: 1 + 0.42 * clamp(pop, 0, 1.15), browY: 1.5 * pop, mouth: t < 6.02 ? 'grit' : 'gasp' } : { turn: 0.42, look: [0.5, 0.75], lid: 0.2, brow: 1.1, mouth: 'grit' } });
    if (lit) V.fire(ctx, PIT.x, PIT.y - 4, 48, F, t, 4);
    V.pitFront(ctx);
    V.ti(ctx, { x: 1440 + shiver(t, 2), y: 930, blanket: 1, hands: [[1462, 826], [1418, 822]], elbow: [1, -1], hair: shiver(t, 5, 0.25), face: lit && t > 6.35 ? { turn: -0.6, look: [-0.8, 0.5], eye: 1.2, browY: 0.8, mouth: t > 6.9 ? 'grin' : 'gasp' } : { turn: -0.3, look: [-0.6, 0.4], lid: blinkAt(t, 0.9, 2.3) || 0.25, brow: -0.8, mouth: Math.sin(t * 40) > 0 ? 'grit' : 'frown' } });
    if (lit && t < 6.5) { const k = (t - 5.92) / 0.5; for (let i = 0; i < 9; i++) { const a = i / 9 * 6.28; ctx.globalAlpha = clamp(1 - k); V.line(ctx, [[1090 + Math.cos(a) * (30 + k * 90), 856 + Math.sin(a) * (24 + k * 70)], [1090 + Math.cos(a) * (52 + k * 150), 856 + Math.sin(a) * (40 + k * 118)]], 7, '#ffd66b'); } ctx.globalAlpha = 1; }
  } else if (s === 4) { // nguoi hung
    const up = outBack(seg(t, 7.95, 8.75) * 1), b = t > 8.8 ? Math.abs(Math.sin((t - 8.8) * 5.2)) * 26 : 0, hy = lerp(600, 292, up) - b, cx = 640;
    pit(0);
    const fly = i => { const a = 8.75 + i * 0.12, k = clamp((t - a) / 0.75), ex = i ? 1394 : 1383, ey = i ? 981 : 955; return { k, x: lerp(cx + 190, ex, k), y: lerp(hy - 170, ey, k) - Math.sin(k * Math.PI) * 170, r: (1 - k) * 9 - 0.1 }; };
    V.ug(ctx, { hip: [cx + 6, hy], lean: Math.sin(t * 5.2) * 0.07, feet: [[cx - 96 + Math.sin(t * 11) * 34, hy + 168], [cx + 118 + Math.cos(t * 11) * 34, hy + 158]], hands: [[cx - 236, hy - 262 + Math.sin(t * 9) * 26], [cx + 246, hy - 256 + Math.cos(t * 9) * 26]], elbow: [-1, 1], hair: Math.sin(t * 10) * 0.8, face: { turn: 0.15, look: [0.3, 0.2], happy: t > 8.9 && t < 11, browY: 1, mouth: t < 8.15 ? 'gasp' : 'grin' }, grip: [t < 8.85, t < 8.75] });
    V.bo(ctx, { x: cx, y: 930, dy: b * 0.25, hands: [[cx - 62, hy + 20], [cx + 70, hy + 20]], elbow: [-1, 1], face: { turn: 0.25, look: [0.2, -0.7], happy: t > 9.1, browY: 1, mouth: 'grin' }, handDir: [-1.5, -1.6] });
    V.club(ctx, 420, 972, 1.42);
    for (const i of [0, 1]) { const q = fly(i); if (q.k > 0) V.stick(ctx, q.x - Math.cos(q.r) * 60, q.y - Math.sin(q.r) * 60, q.x + Math.cos(q.r) * 60, q.y + Math.sin(q.r) * 60); }
    V.fire(ctx, PIT.x, PIT.y, lerp(50, 118, seg(t, 7.8, 8.6)), F, t, 4); V.pitFront(ctx);
    const j = Math.abs(Math.sin(t * 6.2)); V.ti(ctx, { x: 1600 + Math.sin(t * 3.1) * 40, y: 950, jump: j * 62, blanket: 1, flap: 0.25 + j * 0.75, hands: [[1600 + Math.sin(t * 3.1) * 40 - 122, 742 - j * 92], [1600 + Math.sin(t * 3.1) * 40 + 122, 742 - j * 92]], hair: Math.sin(t * 6.2), face: { turn: -0.35, happy: t > 8.6, look: [-0.5, -0.3], browY: 1, mouth: 'grin' } });
  } else if (s >= 5 && s <= 9) { // suoi am, them lua, chay rem
    const know = seg(t, 21.65, 22.0), bk = t > 21.7, ug2 = t > 21.95, ti2 = t > 21.45, cold = t > 13.9 && t < 16.6, joy = F > 380 || (t > 16.9 && !bk);
    pit(1, t > 8); V.blob(ctx, V.oval(PIT.x, PIT.y - 4, 128, 28, 10), '#2a2220', 0);
    V.stick(ctx, 1010, 900, 1150, 862, 20); V.stick(ctx, 1040, 858, 1176, 902, 20);
    // Bo
    const tb = clamp((t - 17.95) / 0.42), thr = t > 17.6 && t < 18.5;
    const boH = bk ? [[lerp(640, 330, know), 776 - know * 90], [lerp(690, 668, know), 800 - know * 120]] : thr ? [[470, 860], kf(t, [[17.6, [640, 800]], [17.78, [668, 540]], [17.98, [742, 610]], [18.3, [760, 740]]])] : [[628 + wv, 776], [700 + wv2, 800]];
    const held = t < 17.98 && t >= 17.6, onGround = t < 17.6;
    if (onGround) V.club(ctx, 300, 968, 1.42);
    V.bo(ctx, { x: 500, y: 934, sit: 1, leanX: bk ? -10 : 8, hands: boH, elbow: [-1, thr ? 1 : 1], club: held ? kf(t, [[17.6, 0.25], [17.78, -0.5], [17.98, 0.9]]) : null, clubHand: 1, head: { dy: Math.sin(t * 2.1) * 3 }, face: bk ? { turn: lerp(0.4, -0.75, know), look: [-0.8, -0.3], eye: 1.35, browY: 1.4, mouth: 'gasp' } : thr ? { turn: 0.45, look: t < 17.8 ? [0.2, -0.5] : [0.8, 0], happy: t > 18.36, browY: 0.8, mouth: 'grin' } : cold ? { turn: 0.45, look: [0.7, 0.5], lid: 0.3, browY: 0, brow: -0.6, mouth: 'flat' } : { turn: 0.4, happy: t < 13.7 || t > 18.5, look: [0.8, 0.2], lid: 0.2, browY: 0.8, mouth: joy ? 'grin' : 'smile' } });
    // Uc
    V.ug(ctx, { hip: [806, 862], lean: ug2 ? -0.06 : 0.1, feet: [[742, 944], [890, 950]], knee: [1, -1], toe: 1, hands: ug2 ? [[lerp(870, 668, seg(t, 21.95, 22.2)), 716], [936, 704]] : [[922 + wv2, 772], [952 + wv, 806]], elbow: [1, 1], hair: Math.sin(t * 2.6) * 0.15, head: { dy: Math.sin(t * 2.3 + 1) * 3 }, face: ug2 ? { turn: lerp(0.4, -0.65, seg(t, 21.95, 22.2)), look: [-0.8, -0.1], eye: 1.42, browY: 1.6, mouth: 'gasp' } : cold ? { turn: 0.5, look: [0.7, 0.6], lid: 0.2, brow: -0.6, mouth: 'flat' } : { turn: 0.42, happy: t < 13.7 || (t > 18.6 && !ug2), look: t > 16.5 ? [0.8, -0.3] : [0.7, 0.3], browY: 0.8, mouth: joy ? 'grin' : 'smile' } });
    // rung tan lua: bui chan/gay bay vao
    V.fire(ctx, PIT.x, PIT.y, lerp(112, 172, seg(F, 280, 560)), F, t, 4, t > 19.2 ? -0.13 : 0); V.pitFront(ctx); sticksGround();
    // Ti
    const hasB = t < 15.95, tk = clamp((t - 16.18) / 0.44);
    const tiHands = t < 15.55 ? (cold ? [[1410 + shiver(t, 2, 1.5), 812], [1462, 815]] : [[1356 + wv, 806], [1384 + wv2, 826]]) : t < 16.62 ? kf(t, [[15.55, [1410, 812, 1470, 815]], [15.9, [1510, 832, 1562, 822]], [16.18, [1318, 776, 1352, 790]], [16.6, [1322, 826, 1356, 838]]]) : bk || ti2 ? [[1362, 812], [1540, 812]] : joy ? [[1318, 716 + wv * 2], [1582, 716 - wv * 2]] : [[1356 + wv, 806], [1384 + wv2, 826]];
    const th = tiHands.length === 4 ? [[tiHands[0], tiHands[1]], [tiHands[2], tiHands[3]]] : tiHands;
    if (t >= 15.95 && t < 16.18) { const q = kf(t, [[15.95, [1560, 830]], [16.18, [1330, 762]]]); V.furRug(ctx, q[0], q[1], -0.3 + (t - 15.95) * 2, 0.9); }
    V.ti(ctx, { x: 1450 + (cold ? shiver(t, 3, 2) : 0), y: 944, sit: t > 15.5 && t < 19 ? 0.2 : 0.75, blanket: hasB, hands: th, elbow: [1, t > 16.9 && !ti2 ? 1 : 1], jump: joy && t < 18 && t > 16.95 ? Math.abs(Math.sin(t * 8)) * 24 : 0, hair: Math.sin(t * 3) * 0.3, face: ti2 ? { turn: -0.6, look: [-0.8, -0.2], eye: 1.35, browY: 1.2, mouth: 'gasp' } : cold && t < 15.9 ? { turn: t > 14.55 ? 0 : -0.4, look: t > 14.55 ? [0, 0.9] : [-0.8, 0.5], lid: blinkAt(t, 14.4, 15.3), browY: t > 15.0 ? 1 : 0, brow: t > 15 ? 0 : -0.8, mouth: t > 15.0 ? 'smile' : 'frown' } : { turn: -0.45, happy: t < 13.6 || t > 17.1, look: [-0.8, 0], browY: 1, mouth: joy || t > 15.9 ? 'grin' : 'smile' } });
    if (tk > 0 && tk < 1) V.furRug(ctx, lerp(1330, 1092, tk), lerp(762, 846, tk) - Math.sin(tk * 3.14) * 170, -0.2 - tk * 5, 0.9 - tk * 0.15);
    if (tb > 0 && tb < 1 && t > 17.98) V.club(ctx, lerp(790, 1090, tb), lerp(560, 900, tb) - Math.sin(tb * 3.14) * 210, 0.9 + tb * 8);
  } else { // mat nha
    const sitK = seg(t, 25.35, 25.95), s11 = s === 12, take = seg(t, 28.78, 28.98), pick = t > 26.7;
    V.pitBack(ctx); V.grass(ctx, 1); V.smoke(ctx, PIT.x, PIT.y - 10, 190, t, 4, 34, 6, 0.28); V.pitFront(ctx);
    const wm = sitK > 0.9;
    const bulge = t > 28.46;
    V.bo(ctx, { x: 1862 - take * 26, y: 960, sit: sitK, leanX: -8 - take * 14, hands: s11 && bulge ? [[lerp(1700, 1680, take), 742], [2010, 730]] : wm ? [[1724 + wv, 806], [1762 + wv2, 836]] : [[1784, 868], [1942, 868]], elbow: [wm || bulge ? -1 : -1, wm ? -1 : 1], face: s11 && bulge ? { turn: -0.5, look: [-0.7, 0.4], eye: 1.4, browY: 1.5, mouth: 'gasp' } : wm ? { turn: -0.6, happy: t > 26.2, look: [-0.8, 0], browY: 0.8, mouth: 'smile' } : { turn: -0.55, look: [-0.8, 0], lid: blinkAt(t, 23.9, 24.9) || 0.36, browY: 0.1, mouth: 'flat' } });
    const uhip = [1634 - take * 46 + seg(t, 28.98, 29.25) * 24, lerp(726, 882, sitK) - take * 8], got = t > 28.92;
    const ugH = got ? [[uhip[0] + 28, uhip[1] - 78], [uhip[0] - 14, uhip[1] - 108]] : s11 && bulge ? [[lerp(1490, 1400, take), lerp(806, 846, take)], [lerp(1520, 1424, take), lerp(836, 868, take)]] : wm ? [[1512 + wv, 806], [1534 + wv2, 842]] : [[1580, 852], [1690, 852]];
    V.ug(ctx, { hip: uhip, lean: -0.04 - sitK * 0.06 - take * 0.18 + (got ? 0.2 : 0), feet: sitK > 0.5 ? [[1536, 962], [1590, 972]] : [[1598, 958], [1672, 958]], knee: sitK > 0.3 ? [1, 1] : [1, -1], toe: -1, hands: ugH, elbow: got ? [-1, 1] : wm ? [-1, -1] : [-1, 1], grip: [got, got], hair: bulge ? 0.5 : 0, face: s11 && bulge ? { turn: got ? 0.05 : -0.5, look: got ? [-0.85, 0.3] : [-0.7, 0.7], eye: 1.42, browY: 1.5, mouth: got ? 'grit' : 'gasp' } : wm ? { turn: -0.55, happy: t > 26, look: [-0.8, 0], browY: 0.8, mouth: 'smile' } : { turn: -0.55, look: [-0.8, 0], lid: blinkAt(t, 24.1, 25.0) || 0.26, mouth: 'flat' } });
    if (got) { const [a, b] = uhip; V.stick(ctx, a - 66, b - 28, a + 38, b - 168); V.stick(ctx, a + 58, b - 34, a - 44, b - 160); for (const [q, d] of [[[a + 28, b - 78], 2.9], [[a - 14, b - 108], 3.1]]) V.hand(ctx, q, d, 0); }
    if (!pick) sticksGround();
    const rub = Math.sin(t * 38), rx = 1352, tix = 1430;
    let h = pick && !got ? [[rx + rub * 24, 856], [rx + 26 - rub * 10, 880]] : got ? [[tix - 62, 846], [tix + 62, 846]] : t > 26.2 ? kf(t, [[26.2, [1330, 820, 1356, 846]], [26.65, [1360, 944, 1404, 948]]]) : wm ? [[1322 + wv, 818], [1348 + wv2, 846]] : [[1394, 882], [1470, 882]]; if (h.length === 4) h = [[h[0], h[1]], [h[2], h[3]]];
    if (pick && !got) { V.stick(ctx, rx - 40, 902, rx + 74, 872); V.smoke(ctx, rx + 6, 866, 120, t, 4, 20, 9, seg(t, 27.3, 28) * 0.45); }
    V.ti(ctx, { x: tix, y: 962, sit: sitK * 0.85, leanX: t > 26.2 && !pick ? -16 * seg(t, 26.2, 26.6) : 0, hands: h, elbow: got ? [1, -1] : [-1, -1], grip: [pick && !got, pick && !got], hair: Math.sin(t * 3) * 0.2, face: got ? { turn: 0.3, look: [0.75, -0.3], lid: blinkAt(t, 29.35), brow: -0.8, browY: 0.4, mouth: 'frown' } : pick ? { turn: -0.25, look: [-0.5, 0.85], browY: 0.9, mouth: 'grin' } : wm ? { turn: -0.55, happy: t < 26.2, look: [-0.7, 0.8], browY: 0.8, mouth: 'smile' } : { turn: -0.55, look: [-0.8, 0], lid: blinkAt(t, 23.7, 24.8) || 0.2, mouth: 'flat' } });
    if (pick && !got) { V.stick(ctx, h[0][0] - 58, h[0][1] - 40, h[0][0] + 40, h[0][1] + 34, 14); V.hand(ctx, h[0], 2.6, 0, 0.82); }
  }
}

function snow(ctx, t, z, front) { for (let i = 0; i < (front ? 20 : 110); i++) { const sp = (front ? 130 : 62) * (0.7 + 0.6 * hash(i * 3)), L = 1500, x0 = front ? -200 + hash(i * 1.7) * 2500 : 1060 + hash(i * 1.7) * 1300, y = (hash(i * 2.9) * L + t * sp) % L - 260, x = x0 - y * 0.12 + Math.sin(t * 0.9 + i) * 16; if (!front && x < 1060 + y * 0.18) continue; const r = (front ? 4.5 : 2.4) + hash(i * 7) * (front ? 4 : 3); ctx.globalAlpha = front ? 0.62 : 0.9; ctx.beginPath(); ctx.ellipse(x, y, r * 1.15, r, 0, 0, 7); ctx.fillStyle = '#f2f7fa'; ctx.fill(); } ctx.globalAlpha = 1; }

export function render(t, scale = 1) {
  const cv = createCanvas(W * scale, H * scale), ctx = cv.getContext('2d'); ctx.scale(scale, scale); V.setBoil(t);
  const c = cam(t), F = fireH(t), last = t >= 23, B = curtainBurn(t), CH = caveH(t), flick = 1 + Math.sin(t * 21) * 0.05 + Math.sin(t * 33) * 0.04;
  let qx = 0, qy = 0; for (const [a, m] of [[16.62, 7], [18.36, 11]]) if (t > a && t < a + 0.4) { const k = 1 - (t - a) / 0.4; qx += Math.sin(t * 90) * m * k; qy += Math.cos(t * 77) * m * k; }
  ctx.save(); ctx.translate(W / 2 + qx, H / 2 + qy); ctx.scale(c.z, c.z); ctx.translate(-c.x, -c.y);
  ctx.drawImage(getBg(), BX, BY, 2620, 1720);
  snow(ctx, t, c.z, false);
  if (CH) { V.glow(ctx, 300, 600, 900, 0.6 * clamp(CH / 330)); const L = last ? [[40, 1, 150], [250, 1.16, 170], [470, 1.05, 165], [660, 0.72, 110]] : [[60, 1, 120], [210, 0.7, 90]]; L.forEach(([x, k, w], i) => V.fire(ctx, x, last ? 815 : 760, w, CH * k, t + i * 0.37, 10 + i * 4)); }
  V.curtain(ctx, t, B);
  if (B > 0 && !last) { const g = seg(t, 19.75, 21.2), yb = 790 - B * 480; V.fire(ctx, 610, yb, 40 + g * 30, 90 + g * 200, t, 31); if (t > 20.3) V.fire(ctx, 480, yb - 16, 66 * seg(t, 20.3, 21.4), 250 * seg(t, 20.3, 21.4), t, 37); if (t > 20.8) V.fire(ctx, 385, yb - 30, 54 * seg(t, 20.8, 21.8), 210 * seg(t, 20.8, 21.8), t, 43); }
  if (last) { V.smoke(ctx, 520, 130, 420, t, 9, 130, 12, 0.5, '46,50,56'); V.embers(ctx, 380, 760, 700, 760, t, 46, 5, 0.1); }
  actors(ctx, t, c.s);
  if (F > 90 && !last) V.embers(ctx, PIT.x, PIT.y - F * 0.6, 170, 330 + F * 0.4, t, F > 380 ? 34 : 14, 2);
  if (t > 19.2 && t < 20.6) for (let i = 0; i < 9; i++) { const k = clamp((t - 19.15 - i * 0.09) / 0.62); if (k > 0 && k < 1) { ctx.beginPath(); ctx.arc(lerp(1050, 612, k), lerp(480, 640 + (i % 4) * 26, k) - Math.sin(k * 3.14) * 190, 7, 0, 7); ctx.fillStyle = '#ffd35c'; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = '#c4420f'; ctx.stroke(); } }
  // anh sang: dem xanh + anh lua
  const lit = clamp(Math.max(F / 320, last ? 1 : 0, CH / 300));
  ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = `rgb(${lerp(202, 222, lit) | 0},${lerp(214, 214, lit) | 0},${lerp(232, 216, lit) | 0})`; ctx.fillRect(BX, BY, 2620, 1720);
  ctx.globalCompositeOperation = 'overlay';
  if (F > 0 && !last) V.glow(ctx, PIT.x, PIT.y - 60 - F * 0.3, (260 + F * 1.7) * flick, clamp(0.34 + F / 620, 0, 0.92));
  if (last || CH) V.glow(ctx, 330, 560, (last ? 1700 : 1000) * flick, last ? 0.95 : 0.7 * clamp(CH / 300));
  ctx.globalCompositeOperation = 'screen';
  if (F > 0 && !last) V.glow(ctx, PIT.x, PIT.y - F * 0.45, (120 + F * 0.95) * flick, 0.32); if (last) V.glow(ctx, 330, 540, 820 * flick, 0.3);
  ctx.globalCompositeOperation = 'source-over';
  snow(ctx, t, c.z, true); ctx.restore();
  let g = ctx.createRadialGradient(W / 2, H / 2, 560, W / 2, H / 2, 1180); g.addColorStop(0, 'rgba(6,10,18,0)'); g.addColorStop(1, 'rgba(6,10,18,.38)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = 0.2; ctx.drawImage(getGrain(), 0, 0, W, H); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  const sb = SUBS.find(q => t >= q[0] && t < q[1]);
  if (sb) { ctx.font = '54px ChuPhuDe'; ctx.textAlign = 'center'; ctx.lineJoin = 'round'; ctx.lineWidth = 13; ctx.strokeStyle = '#0c0e11'; ctx.strokeText(sb[2], W / 2, 1012); ctx.fillStyle = '#fff'; ctx.fillText(sb[2], W / 2, 1012); }
  if (t < 0.25) { ctx.fillStyle = `rgba(0,0,0,${1 - t / 0.25})`; ctx.fillRect(0, 0, W, H); }
  return cv;
}

const [mode, a, b, out] = process.argv.slice(2);
if (mode === 'sheet') { // a = "t1,t2,...", b = so cot, out
  const ts = a.split(',').map(Number), col = +b, s = 1 / (col > 2 ? col - 0.5 : 2), w = Math.round(W * s), h = Math.round(H * s), sh = createCanvas(w * col, h * Math.ceil(ts.length / col)), c = sh.getContext('2d');
  ts.forEach((t, i) => { c.drawImage(render(t, s), (i % col) * w, Math.floor(i / col) * h); c.fillStyle = '#fff'; c.font = '18px ChuPhuDe'; c.fillText(t.toFixed(2), (i % col) * w + 8, Math.floor(i / col) * h + 22); }); fs.writeFileSync(out, sh.toBuffer('image/png'));
} else if (mode === 'xuat') { // xuat khung a..b thanh doan mp4
  const { spawn } = await import('node:child_process'), { once } = await import('node:events');
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-threads', '2', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = once(ff, 'close');
  for (let f = +a; f < +b; f++) { const c = render(f / FPS); const d = Buffer.from(c.data()); for (let o = 0; o < d.length; o += 262144) if (!ff.stdin.write(d.subarray(o, o + 262144))) await once(ff.stdin, 'drain'); }
  ff.stdin.end(); const [code] = await done; process.exit(code);
}
