/* chars.js — G.Chars: posable cartoon people.
   Figure space: feet at (0,0), y goes up as negative, about 640 tall. Characters look at the camera; `turn` (-1..1) moves the face sideways.
   Chars.draw(ctx, who, pose): x y s flip | lean bob breath | headRot turn | handL handR [x,y] or null (arm rests) | footL footR | shapeL shapeR | holdL holdR(ctx) | face{look,brow,mouth,blink}
   L = the hand on screen-left when not flipped. With flip:true every x is mirrored, look and hands included. */
(function (G) {
  const T = G.Toon, FX = G.FX, { P, INK, clamp, lerp } = T, cel = FX.cel;
  const A1 = 94, A2 = 90, L1 = 99, L2 = 98, HIP = -226, SH = 184;
  function ik(a, b, l1, l2, bend) {
    let dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1e-6, m = l1 + l2 - 1; if (d > m) { dx *= m / d; dy *= m / d; d = m; } if (d < 20) d = 20;
    const c = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1), q = Math.atan2(dy, dx) + bend * Math.acos(c);
    return [[a[0] + Math.cos(q) * l1, a[1] + Math.sin(q) * l1], [a[0] + dx, a[1] + dy]];
  }
  /* natural elbow: the solution that is further out and lower */
  const elbow = (a, g, s, bend) => { if (bend) return ik(a, g, A1, A2, bend); const p = ik(a, g, A1, A2, 1), q = ik(a, g, A1, A2, -1), v = r => s * r[0][0] + .9 * r[0][1]; return v(p) > v(q) ? p : q; };
  /* ---- hands: origin at the wrist, +x along the forearm ---- */
  function hand(ctx, kind, skin, side) {
    if (kind === 'none') return; const p = [P.ell(18, 0, 23, 21)], f = (x, y, r, l, w) => { const q = new Path2D(); q.addPath(P.rect(0, -w / 2, l, w, w / 2), new DOMMatrix().translate(x, y).rotate(r)); return q; };
    if (kind === 'open') p.push(f(26, -13, -22, 34, 14), f(30, -4, -6, 39, 14), f(30, 6, 9, 37, 14), f(26, 14, 24, 30, 13), f(8, side * -14, side * -62, 30, 15));
    else if (kind === 'point') p.push(f(28, -8, 0, 46, 15), f(10, side * -12, side * -40, 26, 14));
    else p.push(P.ell(27, 0, 20, 21));
    T.union(ctx, p, skin, { lw: 6 });
    if (kind === 'fist' || kind === 'grip') [-9, 1, 11].forEach(y => T.line(ctx, [[33, y - 3], [43, y - 2]], 3.4, T.dark(skin, .45)));
  }
  /* ---- headgear, drawn round a head centred on 0,0 (radius ~88). Also usable as props ---- */
  const IRON = '#93a3b4', BRONZE = '#d99a3a';
  const hornPath = (s, k, tall = 1) => P.svg(`M ${s * 66} -46 C ${s * (66 + 72 * k)} ${-50} ${s * (66 + 98 * k)} ${-46 - 70 * k * tall} ${s * (66 + 72 * k)} ${-46 - 138 * k * tall} C ${s * (66 + 62 * k)} ${-46 - 92 * k * tall} ${s * (66 + 34 * k)} ${-46 - 62 * k} ${s * 58} ${-84} Z`);
  const HAT = {
    gjermundbu(c, o = {}) {
      const p = P.svg('M -92 -26 C -98 -112 -46 -148 0 -148 C 46 -148 98 -112 92 -26 Z'); cel(c, p, IRON, { detail: d => { d.fillStyle = 'rgba(255,255,255,.35)'; d.fill(P.ell(-42, -98, 20, 34, .5)); } });
      cel(c, P.svg('M -11 -150 L 11 -150 L 13 -30 L -13 -30 Z'), '#74859a', { lw: 5, flat: 1 }); cel(c, P.svg('M -92 -76 C -40 -92 40 -92 92 -76 L 92 -56 C 40 -72 -40 -72 -92 -56 Z'), '#74859a', { lw: 5, flat: 1 });
      cel(c, P.poly([[-9, -146], [0, -176], [9, -146]]), '#74859a', { lw: 5, flat: 1 }); cel(c, P.rect(-98, -42, 196, 24, 8), '#7f90a5', { lw: 5 });
      if (!o.noGuard) { // spectacle guard
        const g = new Path2D(); [-1, 1].forEach(s => { g.addPath(P.ell(s * 34, -4, 33, 29)); g.addPath(P.ell(s * 34, -1, 21, 18)); }); c.lineWidth = 6; c.strokeStyle = INK; c.stroke(g); c.fillStyle = '#74859a'; c.fill(g, 'evenodd');
        cel(c, P.svg('M -9 -14 L 9 -14 L 12 34 L 0 46 L -12 34 Z'), '#74859a', { lw: 5, flat: 1 });
      }
    },
    horned(c, o = {}) {
      const k = o.k ?? 1; if (k > .02) [-1, 1].forEach(s => cel(c, hornPath(s, k), '#fbe7b6', { dx: -6, detail: d => { [.35, .55, .74].forEach(q => T.line(d, [[s * (66 + 100 * k * q), -40 - 150 * k * q * q], [s * (66 + 44 * k * q + 10), -78 - 90 * k * q * q]], 4, '#cfa565')); } }));
      const p = P.svg('M -92 -26 C -98 -112 -46 -148 0 -148 C 46 -148 98 -112 92 -26 Z'); cel(c, p, o.col || '#a8a294', { detail: d => { d.fillStyle = 'rgba(255,255,255,.3)'; d.fill(P.ell(-42, -98, 18, 32, .5)); } });
      cel(c, P.svg('M -10 -149 L 10 -149 L 12 -30 L -12 -30 Z'), '#c98b34', { lw: 5, flat: 1 }); cel(c, P.rect(-98, -48, 196, 30, 9), '#c98b34', { lw: 5 }); [-74, -37, 0, 37, 74].forEach(x => T.shape(c, P.ell(x, -33, 5.5), '#fbe7b6', { lw: 3 }));
      if (k > .02) [-1, 1].forEach(s => cel(c, P.ell(s * 72, -66, 17, 23, s * .5), '#c98b34', { lw: 5 }));
    },
    winged(c, o = {}) {
      const k = o.k ?? 1; [-1, 1].forEach(s => { [[0, 118, 62], [1, 98, 50], [2, 74, 40]].forEach(([i, l, w]) => cel(c, P.svg(`M ${s * 70} ${-40 - i * 4} C ${s * (70 + w * k * 1.5)} ${-50 + i * 14} ${s * (74 + w * k * 1.6)} ${-60 - l * k * .8 + i * 26} ${s * (82 + w * k)} ${-66 - l * k + i * 22} C ${s * (70 + w * k * .4)} ${-60 - l * k * .5 + i * 14} ${s * 66} -80 ${s * 64} -62 Z`), i % 2 ? '#e8eef6' : '#fffaf0', { lw: 5, dx: -4 })); });
      cel(c, P.svg('M -92 -26 C -98 -112 -46 -148 0 -148 C 46 -148 98 -112 92 -26 Z'), '#e9b949', { detail: d => { d.fillStyle = 'rgba(255,255,255,.45)'; d.fill(P.ell(-42, -98, 18, 32, .5)); } }); cel(c, P.svg('M -98 -20 L -98 -48 Q 0 -66 98 -48 L 98 -20 Q 0 -44 -98 -20 Z'), '#c98b34', { lw: 5 }); T.shape(c, P.ell(0, -58, 12), '#d3271c', { lw: 4 });
    },
    /* Bronze Age, Denmark: bulging eyes, beak, long S-curved horns */
    vekso(c) {
      [-1, 1].forEach(s => cel(c, P.svg(`M ${s * 44} -118 C ${s * 70} -200 ${s * 158} -196 ${s * 150} -262 C ${s * 146} -300 ${s * 118} -318 ${s * 100} -322 C ${s * 122} -296 ${s * 128} -270 ${s * 112} -246 C ${s * 88} -212 ${s * 32} -200 ${s * 20} -128 Z`), BRONZE, { lw: 6, dx: -5 }));
      cel(c, P.svg('M -94 6 C -104 -106 -50 -148 0 -148 C 50 -148 104 -106 94 6 C 50 22 -50 22 -94 6 Z'), BRONZE, { detail: d => { d.fillStyle = 'rgba(255,240,180,.5)'; d.fill(P.ell(-50, -96, 16, 34, .5)); for (let i = -4; i <= 4; i++) T.shape(d, P.ell(i * 20, 0 + Math.abs(i) * -1.5, 5), '#b87324', { lw: 0 }); } });
      cel(c, P.rect(-9, -152, 18, 84, 8), '#b87324', { lw: 5, flat: 1 }); [-1, 1].forEach(s => { cel(c, P.ell(s * 42, -46, 26, 24), '#e8b458', { lw: 5 }); T.shape(c, P.ell(s * 42, -46, 11), '#7a4a1c', { lw: 4 }); T.line(c, [[s * 16, -78], [s * 44, -86], [s * 72, -76]], 9, '#b87324', true); }); cel(c, P.svg('M -11 -62 Q 0 -72 11 -62 L 8 -30 Q 0 -8 -8 -30 Z'), '#e8b458', { lw: 5 });
    },
    flatcap(c) { cel(c, P.svg('M -94 -34 C -110 -96 -50 -128 8 -122 C 72 -122 104 -84 94 -40 Z'), '#8b6a48', { detail: d => { for (let i = -5; i < 6; i++) T.line(d, [[i * 26, -140], [i * 26 - 30, 0]], 2.5, '#6d5036'); } }); cel(c, P.svg('M -100 -34 C -60 -58 60 -58 100 -34 C 70 -18 -70 -18 -100 -34 Z'), '#74553a', { lw: 5 }); },
    tophat(c) { cel(c, P.svg('M -66 -56 L -72 -196 Q 0 -212 72 -196 L 66 -56 Z'), '#3b3448', { detail: d => { d.fillStyle = '#a8352a'; d.fillRect(-90, -92, 180, 30); } }); cel(c, P.ell(0, -56, 116, 19), '#3b3448', { lw: 6 }); },
  };
  /* ---- head ---- */
  function hairBack(c, w) {
    const h = w.hair, col = w.hairCol;
    if (h === 'long') cel(c, P.svg('M -88 -40 C -122 20 -112 96 -98 124 C -60 132 60 132 98 124 C 112 96 122 20 88 -40 Z'), col);
    if (h === 'braids') [-1, 1].forEach(s => { for (let i = 0; i < 6; i++) cel(c, P.ell(s * (94 + i * 3), 26 + i * 34, 25 - i * 1.6, 22, s * .4), col, { lw: 5 }); cel(c, P.rect(s * 111 - 13, 220, 26, 14, 5), '#d3271c', { lw: 5 }); cel(c, P.svg(`M ${s * 111 - 11} 234 L ${s * 111 + 11} 234 L ${s * 111 + 15} 262 L ${s * 111 - 13} 262 Z`), col, { lw: 5 }); });
    if (h === 'bun') cel(c, P.ell(0, -104, 44, 40), col);
  }
  const HAIR = {
    short: 'M -92 -8 C -110 -92 -60 -122 0 -118 C 66 -122 108 -88 92 -8 C 84 -34 76 -50 58 -64 C 20 -48 -40 -46 -64 -62 C -80 -46 -84 -28 -92 -8 Z',
    long: 'M -94 24 C -116 -80 -62 -120 0 -116 C 62 -120 116 -80 94 24 C 82 -20 66 -52 0 -72 C -66 -52 -82 -20 -94 24 Z',
    braids: 'M -94 24 C -112 -84 -58 -118 0 -114 C 58 -118 112 -84 94 24 C 82 -20 66 -52 0 -76 C -66 -52 -82 -20 -94 24 Z',
    bun: 'M -94 4 C -112 -84 -58 -116 0 -112 C 58 -116 112 -84 94 4 C 82 -30 50 -56 0 -72 C -50 -56 -82 -30 -94 4 Z',
    swept: 'M -92 0 C -112 -80 -70 -134 -8 -128 C 60 -138 118 -88 92 4 C 86 -30 78 -46 66 -58 C 30 -44 -30 -52 -52 -76 C -62 -50 -86 -40 -92 0 Z',
    side: 'M -94 14 C -106 -30 -92 -60 -78 -66 C -84 -40 -82 -10 -84 14 Z M 94 14 C 106 -30 92 -60 78 -66 C 84 -40 82 -10 84 14 Z',
  };
  const BEARD = {
    full: x => `M -90 8 C -96 70 -76 142 ${x} 168 C 76 142 96 70 90 8 C 78 40 58 38 ${x + 34} 32 C ${x + 14} 26 ${x - 14} 26 ${x - 34} 32 C -58 38 -78 40 -90 8 Z`,
    trim: x => `M -90 6 C -92 62 -62 108 ${x} 112 C 62 108 92 62 90 6 C 80 34 60 36 ${x + 34} 32 C ${x + 14} 26 ${x - 14} 26 ${x - 34} 32 C -60 36 -80 34 -90 6 Z`,
  };
  function head(ctx, w, f, turn) {
    const x = turn * 24, lk = f.look || [0, 0], hc = w.hairCol, big = w.beard && BEARD[w.beard]; hairBack(ctx, w);
    [-1, 1].forEach(s => { const k = 1 - Math.max(0, s * turn) * .75; cel(ctx, P.ell(s * 90 - turn * 7, 10, 17 * k, 23), w.skin, { lw: 6 }); });
    cel(ctx, P.svg('M -88 -20 C -92 -84 -46 -104 0 -104 C 46 -104 92 -84 88 -20 C 90 44 58 102 0 104 C -58 102 -90 44 -88 -20 Z'), w.skin, { dx: -10, dy: -6 });
    ctx.save(); ctx.globalAlpha = .3; [-1, 1].forEach(s => T.shape(ctx, P.ell(s * 54 + x, 36, 18, 12), '#ee5a4a', { lw: 0 })); ctx.restore();
    if (big) cel(ctx, P.svg(big(x)), hc, { detail: d => { const q = T.dark(hc, .28);[-44, -16, 14, 42].forEach((v, i) => T.line(d, [[x + v, 84 + (i % 2) * 10], [x + v * .8, 128 + (i % 2) * 12]], 4.5, q)); } });
    if (w.hair && HAIR[w.hair]) cel(ctx, P.svg(HAIR[w.hair]), hc, { dx: -7 });
    /* mouth */
    const m = f.mouth || 'smile', mx = x * 1.05, my = big ? 62 : 56, dk = '#7a1f22';
    const open = (p, tongue = 1) => T.shape(ctx, p, dk, { lw: 5, shade: d => { d.fillStyle = '#fff8ea'; d.fillRect(mx - 40, my - 24, 80, 14); if (tongue) { d.fillStyle = '#e8645a'; d.fill(P.ell(mx, my + 27, 20, 12)); } } });
    if (m === 'smile') T.line(ctx, [[mx - 25, my - 4], [mx, my + 9], [mx + 25, my - 4]], 6, INK, true); else if (m === 'flat') T.line(ctx, [[mx - 20, my], [mx + 20, my]], 6); else if (m === 'smirk') T.line(ctx, [[mx - 20, my + 3], [mx + 4, my + 5], [mx + 26, my - 9]], 6, INK, true); else if (m === 'frown') T.line(ctx, [[mx - 22, my + 8], [mx, my - 4], [mx + 22, my + 8]], 6, INK, true);
    else if (m === 'o') T.shape(ctx, P.ell(mx, my + 3, 13, 17), dk, { lw: 5 }); else if (m === 'grin') open(P.svg(`M ${mx - 34} ${my - 12} Q ${mx} ${my} ${mx + 34} ${my - 12} Q ${mx + 28} ${my + 28} ${mx} ${my + 28} Q ${mx - 28} ${my + 28} ${mx - 34} ${my - 12} Z`)); else if (m === 'sing') open(P.ell(mx, my + 8, 23, 29)); else if (typeof m === 'number') m < .15 ? T.line(ctx, [[mx - 17, my], [mx, my + 4], [mx + 17, my]], 6, INK, true) : open(P.ell(mx, my + 3, 20 - m * 3, 4 + m * 15), m > .6);
    if (w.beard === 'full' || w.beard === 'trim' || w.stache) cel(ctx, P.svg(`M ${mx} ${my - 26} C ${mx + 18} ${my - 38} ${mx + 48} ${my - 20} ${mx + 58} ${my + 2} C ${mx + 38} ${my - 2} ${mx + 14} ${my - 6} ${mx} ${my - 12} C ${mx - 14} ${my - 6} ${mx - 38} ${my - 2} ${mx - 58} ${my + 2} C ${mx - 48} ${my - 20} ${mx - 18} ${my - 38} ${mx} ${my - 26} Z`), T.light(hc, .08), { lw: 5, dx: -3, dy: -4 });
    /* eyes */
    const b = f.blink || 0, wide = f.wide || 0;
    [-1, 1].forEach(s => {
      const ex = s * 34 + x, ey = -6, ry = (22 + wide * 5) * (1 - b * .93), rx = 18 + wide * 2;
      if (b > .85) return T.line(ctx, [[ex - 17, ey], [ex, ey + 6], [ex + 17, ey]], 6, INK, true);
      T.shape(ctx, P.ell(ex, ey, rx, ry), '#fffdf6', { lw: 5, shade: d => { const px = ex + lk[0] * 8, py = ey + lk[1] * 10; d.fillStyle = '#2b1b17'; d.fill(P.ell(px, py, 10.5)); d.fillStyle = '#fff'; d.fill(P.ell(px - 3.5, py - 4, 3.6)); if (w.lash) return; } });
      if (w.lash) T.line(ctx, [[ex + s * 15, ey - 10], [ex + s * 27, ey - 18]], 5);
      const br = { calm: [0, 0], up: [-13, 0], angry: [4, 11], sad: [-4, -11], skeptic: s > 0 ? [-16, -3] : [4, 5] }[f.brow || 'calm'];
      T.line(ctx, [[ex - s * 19, ey - 35 + br[0] + br[1]], [ex, ey - 40 + br[0]], [ex + s * 20, ey - 34 + br[0] - br[1] * .5]], 10, T.dark(hc, .3), true);
    });
    cel(ctx, P.svg(`M ${x * 1.2 - 7} 6 C ${x * 1.5 - 26} 30 ${x * 1.5 - 14} 40 ${x * 1.5} 39 C ${x * 1.5 + 14} 40 ${x * 1.5 + 26} 30 ${x * 1.2 + 7} 6`), w.skin, { lw: 5, dx: -4, dy: -5 });
    ctx.lineWidth = 0; T.shape(ctx, P.ell(x * 1.2, 6, 9, 7), w.skin, { lw: 0 });
    if (w.glasses) { [-1, 1].forEach(s => { ctx.fillStyle = 'rgba(220,245,255,.1)'; const g = P.ell(s * 35 + x, -5, 29); ctx.fill(g); ctx.lineWidth = 6; ctx.strokeStyle = w.glasses; ctx.stroke(g); }); T.line(ctx, [[x - 6, -8], [x + 6, -8]], 6, w.glasses); }
    if (w.hat) T.at(ctx, turn * 6, w.hat === 'horned' || w.hat === 'winged' ? -20 : 0, {}, c => HAT[w.hat](c, w.hatOpt || {}));
  }
  /* ---- bodies: origin at the hips, shoulders at y=-184 ---- */
  const tors = (wd, wh, b = 26) => P.svg(`M ${-wd} -166 Q ${-wd + 4} -194 -30 -198 L 30 -198 Q ${wd - 4} -194 ${wd} -166 L ${wh} ${b} Q 0 ${b + 14} ${-wh} ${b} Z`);
  const BODY = {
    tunic(c, w) {
      cel(c, P.svg('M -84 -166 Q -80 -194 -30 -198 L 30 -198 Q 80 -194 84 -166 L 92 70 Q 0 96 -92 70 Z'), w.coat, { detail: d => { d.fillStyle = w.trim; d.fill(P.svg('M -110 52 Q 0 80 110 52 L 110 110 L -110 110 Z')); T.line(d, [[-100, 52], [0, 68], [100, 52]], 5, INK, true); for (let i = -4; i < 5; i++) T.shape(d, P.poly([[i * 24 - 8, 70], [i * 24, 60], [i * 24 + 8, 70], [i * 24, 80]]), w.coat, { lw: 0 }); d.fillStyle = w.trim; d.fill(P.svg('M -34 -200 L 0 -130 L 34 -200 Z')); T.line(d, [[-34, -200], [0, -130], [34, -200]], 5); d.fillStyle = w.skin; d.fill(P.svg('M -20 -204 L 0 -156 L 20 -204 Z')); } });
      cel(c, P.svg('M -90 -14 Q 0 6 90 -14 L 91 14 Q 0 36 -91 14 Z'), '#6b4128', { lw: 5 }); cel(c, P.rect(-22, -8, 44, 38, 7), '#e9b949', { lw: 5 }); T.shape(c, P.rect(-9, 3, 18, 15, 3), '#6b4128', { lw: 4 });
    },
    fur(c, w) { const p = []; for (let i = 0; i <= 12; i++) { const a = Math.PI * (1 + i / 12); p.push([Math.cos(a) * 112, -156 + Math.sin(a) * 50], [Math.cos(a + .13) * 98, -152 + Math.sin(a + .13) * 36]); } for (let i = 0; i <= 10; i++) { const k = i / 10; p.push([lerp(112, -112, k), -128 + Math.sin(k * Math.PI) * 26 + (i % 2) * 16]); } cel(c, P.poly(p), w.fur || '#8a6a4c', { detail: d => { const r = T.rng(3); for (let i = 0; i < 34; i++) { const x = (r() - .5) * 200, y = -190 + r() * 90; T.line(d, [[x, y], [x + 5, y + 13]], 4, T.dark(w.fur || '#8a6a4c', .3)); } } }); T.shape(c, P.ell(-52, -126, 15), '#e9b949', { lw: 5 }); },
    suit(c, w) {
      cel(c, tors(82, 76, 34), w.coat, { detail: d => {
        d.fillStyle = '#fffaf0'; d.fill(P.svg('M -34 -204 L 34 -204 L 10 -92 L -10 -92 Z')); d.fillStyle = w.vest || T.dark(w.coat, .2); d.fill(P.svg('M -30 -146 L 0 -104 L 30 -146 L 26 50 L -26 50 Z')); T.line(d, [[-30, -146], [0, -104], [30, -146]], 4.5); T.line(d, [[0, -104], [0, 50]], 4); [-76, -46, -16].forEach(y => T.shape(d, P.ell(9, y, 4.5), '#e9b949', { lw: 2.5 }));
        [-1, 1].forEach(s => { T.shape(d, P.svg(`M ${s * 26} -204 L ${s * 56} -176 L ${s * 48} -138 L ${s * 54} -128 L ${s * 20} -30 L ${s * 30} -146 Z`), T.light(w.coat, .12), { lw: 5 }); }); } });
      if (w.tie === 'bow') T.union(c, [P.poly([[0, -178], [-30, -194], [-30, -160]]), P.poly([[0, -178], [30, -194], [30, -160]]), P.ell(0, -177, 9)], w.tieCol || '#d3271c', { lw: 6 }); else if (w.tie) T.shape(c, P.svg('M -9 -190 L 9 -190 L 14 -132 L 0 -112 L -14 -132 Z'), w.tieCol || '#d3271c', { lw: 5 });
    },
    work(c, w) { cel(c, tors(82, 74, 30), w.coat, { detail: d => { d.fillStyle = w.pants; d.fillRect(-100, -6, 200, 60);[-1, 1].forEach(s => T.shape(d, P.poly([[s * 38, -206], [s * 54, -206], [s * 46, 0], [s * 32, 0]]), '#6b4128', { lw: 4 })); T.line(d, [[-100, -6], [100, -6]], 6); T.line(d, [[0, -190], [0, -6]], 4, T.dark(w.coat, .35)); } }); cel(c, P.svg('M -34 -200 L 0 -172 L 34 -200 L 26 -158 L 0 -172 L -26 -158 Z'), T.light(w.coat, .2), { lw: 5, flat: 1 }); },
    gown(c, w) {
      cel(c, P.svg('M -60 -20 C -100 60 -140 160 -152 226 Q 0 250 152 226 C 140 160 100 60 60 -20 Z'), w.coat, { dx: -14, detail: d => { [-70, -24, 26, 74].forEach(x => T.line(d, [[x * .5, 0], [x * 1.4, 240]], 5, T.dark(w.coat, .22))); T.line(d, [[-170, 204], [0, 222], [170, 204]], 12, w.trim, true); } });
      cel(c, tors(74, 58, 4), '#e9b949', { detail: d => { [-1, 1].forEach(s => { T.line(d, [[s * 8, -120], [s * 36, -88], [s * 66, -116]], 5, '#a86f1e', true); }); [-60, -36, -12].forEach(y => T.line(d, [[-80, y], [0, y + 9], [80, y]], 5, '#a86f1e', true)); } }); cel(c, P.rect(-62, -14, 124, 24, 8), w.trim, { lw: 5 });
    },
  };
  const CAST = {
    curator: { skin: '#f3c39a', hair: 'swept', hairCol: '#6a4a8c', glasses: '#2b1b17', body: 'suit', coat: '#2f8f86', vest: '#f0b13c', tie: 'bow', tieCol: '#e0452f', pants: '#4a4668', boot: '#6b3d2a' },
    viking: { skin: '#f0b58c', hair: 'long', hairCol: '#d9772b', beard: 'full', body: 'tunic', coat: '#2f7fb5', trim: '#f2c14b', fur: '#8d6b4b', cape: 1, pants: '#7a5a3e', boot: '#5a3826', hat: 'horned', w: 1.1 },
    farmer: { skin: '#eeb893', hair: 'short', hairCol: '#8a5a34', stache: 1, body: 'work', coat: '#e9e2c8', pants: '#48688c', boot: '#5a3826', hat: 'flatcap', cuff: '#e9e2c8' },
    designer: { skin: '#f2c6a2', hair: 'side', hairCol: '#a9a3a8', beard: 'trim', body: 'suit', coat: '#7c3f5c', vest: '#d8a94a', tie: 1, tieCol: '#2b4f73', pants: '#463a52', boot: '#2f2530' },
    singer: { skin: '#f6cba6', hair: 'braids', hairCol: '#f3c53d', lash: 1, body: 'gown', coat: '#e8e4f4', trim: '#c6392f', sleeve: '#f6cba6', hat: 'horned', hatOpt: { k: 1, col: '#e9b949' } },
  };
  function draw(ctx, who, o = {}) {
    const w = { ...(typeof who === 'string' ? CAST[who] : who), ...(o.w || {}) }, br = Math.sin((o.breath || 0) * 2.1) * 2.5, W2 = w.w || 1;
    T.at(ctx, o.x || 0, o.y || 0, { sx: (o.s || 1) * (o.flip ? -1 : 1), sy: o.s || 1, rot: o.rot || 0 }, c => {
      const hip = [o.hipX || 0, HIP + (o.bob || 0)], ln = o.lean || 0, co = Math.cos(ln), si = Math.sin(ln), tp = (x, y) => [hip[0] + x * co - y * si, hip[1] + x * si + y * co];
      if (!o.noShadow) { c.fillStyle = 'rgba(45,15,45,.25)'; c.fill(P.ell(hip[0], 4, 135, 17)); }
      if (w.cape) { const sw = o.cape || 0; T.at(c, hip[0], hip[1], { rot: ln }, d => cel(d, P.svg(`M -78 -176 C -124 -60 ${-132 + sw} 80 ${-124 + sw * 1.6} 168 Q ${sw} 196 ${118 + sw * 1.6} 168 C ${128 + sw} 80 124 -60 78 -176 Z`), '#a83a34', { detail: e => [-60, 0, 60].forEach(x => T.line(e, [[x, -100], [x * 1.3 + sw, 190]], 5, '#7e2430')) })); }
      if (w.body !== 'gown') [[-1, o.footL || [-44, 0], o.bendFL ?? 1], [1, o.footR || [44, 0], o.bendFR ?? -1]].forEach(([s, f, bd]) => {
        const a = [hip[0] + s * 38 * W2, hip[1] + 8], [k, e] = ik(a, [f[0], f[1] - 26], L1, L2, bd); cel(c, P.limb(a, k, e, 62 * W2, 52, 44), w.pants); T.at(c, e[0], e[1], { rot: f[2] || 0 }, d => { cel(d, P.svg(`M -25 -34 L 25 -34 L 26 2 Q ${s * 28 + 28} 6 ${s > 0 ? 52 : 28} 26 L ${s > 0 ? -28 : -52} 26 Q ${s * 28 - 28} 6 -26 2 Z`), w.boot, { lw: 6 }); T.line(d, [[-24, -18], [24, -18]], 4.5, T.dark(w.boot, .4)); });
      });
      const arm = (s, tgt, bend, kind, hold) => {
        const a = tp(s * 72 * W2, -160 + br), g = tgt || [hip[0] + s * 104 * W2, hip[1] + 6], [e, h] = elbow(a, g, s, bend), an = o['ang' + (s < 0 ? 'L' : 'R')] ?? Math.atan2(h[1] - e[1], h[0] - e[0]), sl = w.sleeve || w.coat;
        cel(c, P.limb(a, e, h, 54, 46, 38), sl); const q = Math.atan2(h[1] - e[1], h[0] - e[0]);
        if (!w.sleeve) T.at(c, h[0], h[1], { rot: q }, d => cel(d, P.rect(-20, -23, 20, 46, 6), w.cuff || w.trim || '#fffaf0', { lw: 5 })); else T.at(c, h[0], h[1], { rot: q }, d => cel(d, P.rect(-34, -22, 20, 44, 6), '#e9b949', { lw: 5 }));
        T.at(c, h[0], h[1], { rot: an }, d => { if (hold) T.at(d, 24, 0, { rot: -an }, x => hold(x, o)); hand(d, kind || (tgt ? 'open' : 'fist'), w.skin, s < 0 ? 1 : -1); });
      };
      if (o.backL) arm(-1, o.handL, o.bendL, o.shapeL, o.holdL); if (o.backR) arm(1, o.handR, o.bendR, o.shapeR, o.holdR);
      T.at(c, hip[0], hip[1], { rot: ln, sx: W2 }, d => { cel(d, P.rect(-24, -226, 48, 50, 10), T.dark(w.skin, .12), { lw: 6 }); T.at(d, 0, 0, { sy: 1 - br * .002 }, e => BODY[w.body](e, w)); });
      const hd = tp((o.headX || 0), -SH - 96 + br + (o.headY || 0)), drawHead = () => T.at(c, hd[0], hd[1], { rot: ln * .6 + (o.headRot || 0), s: w.head || 1 }, d => head(d, w, o.face || {}, o.turn || 0));
      if (w.cape) T.at(c, hip[0], hip[1], { rot: ln, sx: W2 }, d => BODY.fur(d, w));
      if (!o.headFront) drawHead();
      if (!o.backL) arm(-1, o.handL, o.bendL, o.shapeL, o.holdL); if (!o.backR) arm(1, o.handR, o.bendR, o.shapeR, o.holdR);
      if (o.headFront) drawHead();
      if (o.over) o.over(c, { hip, head: hd });
    });
  }
  /* walk cycle: feet, arms and bob for phase p (1 = two steps); stride in figure units. Move x by 2*stride per cycle so feet do not slide */
  const walk = (p, stride = 80) => { const f = q => { q = ((q % 1) + 1) % 1; return q < .5 ? [lerp(stride / 2, -stride / 2, q * 2), 0, 0] : [lerp(-stride / 2, stride / 2, T.ease.sine(q * 2 - 1)), -34 * Math.sin((q - .5) * 2 * Math.PI), -.25 * Math.sin((q - .5) * 2 * Math.PI)]; }; const a = Math.sin(p * 2 * Math.PI); return { footL: f(p), footR: f(p + .5), bendFL: -1, bendFR: -1, bob: 7 * Math.cos(p * 4 * Math.PI), handL: [-78 - a * 46, HIP - 4], handR: [78 - a * 46, HIP - 4], shapeL: 'fist', shapeR: 'fist' }; };
  /* mouth opening from the word times */
  const talk = (t, words) => { for (const w of words) if (t >= w.t0 && t <= w.t1) return .2 + .8 * Math.abs(Math.sin((t - w.t0) * 15)); return 'smile'; };
  G.Chars = { CAST, HAT, BODY, draw, head, hand, ik, walk, talk, HIP };
})(globalThis);
