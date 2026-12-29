/* teeth.js — G.Teeth: tooth characters, side view of the jaw row, view down on the lower jaw with a tongue, jawbone. Adds outfits and hats to G.Chars.
   tooth(ctx, x, y, {s, sx, rot, face, col, noRoots})  origin on the gum line, crown up; face: {eyes: open|happy|dizzy|shut|angry, look:[x,y], mouth: smile|flat|wavy|o|frown}
   row(ctx, t, {third: full|lean|gap|none, k, face, m2face})  origin = gum line under the second molar; last tooth sits at x = THIRD
   arch(ctx, t, {tip:[x,y], third, eyes, pop:[index, amount]})  toothPos(side, i) -> [x, y, angle, width]; i 0 = front tooth, 7 = wisdom tooth */
(function (G) {
  const T = G.Toon, FX = G.FX, C = G.Chars, { P, INK, W, H, clamp, lerp, line, shape, at, text } = T, { cel } = FX;
  const ENAMEL = '#fffaf0', BONE = '#f3e3bd', GUM = '#f0808a';
  const FULL = 'M -88 0 C -106 -60 -100 -124 -70 -134 C -52 -140 -44 -122 -30 -122 C -16 -122 -14 -138 0 -138 C 14 -138 16 -122 30 -122 C 44 -122 52 -140 70 -134 C 100 -124 106 -60 88 0 C 84 60 76 150 54 176 C 38 186 30 112 0 84 C -30 112 -38 186 -54 176 C -76 150 -84 60 -88 0 Z';
  const CROWN = 'M -88 0 C -106 -60 -100 -124 -70 -134 C -52 -140 -44 -122 -30 -122 C -16 -122 -14 -138 0 -138 C 14 -138 16 -122 30 -122 C 44 -122 52 -140 70 -134 C 100 -124 106 -60 88 0 Q 0 26 -88 0 Z';
  function face(c, f = {}, y = -66) {
    const [lx, ly] = f.look || [0, 0], e = f.eyes || 'open';
    [-1, 1].forEach(s => {
      const x = s * 31;
      if (e === 'happy') line(c, [[x - 15, y + 6], [x, y - 9], [x + 15, y + 6]], 7, INK, true); else if (e === 'shut') line(c, [[x - 15, y - 3], [x, y + 6], [x + 15, y - 3]], 7, INK, true);
      else if (e === 'dizzy') { const p = []; for (let i = 0; i < 16; i++) p.push([x + Math.cos(i * .75) * i * 1.15, y + Math.sin(i * .75) * i * 1.15]); shape(c, P.ell(x, y, 20, 21), '#fff', { lw: 5 }); line(c, p, 4, INK, true); }
      else { const b = 1 - (f.blink || 0) * .92; shape(c, P.ell(x, y, 19, 22 * b), '#fff', { lw: 5, shade: d => { d.fillStyle = INK; d.fill(P.ell(x + lx * 8, y + ly * 9, 10)); d.fillStyle = '#fff'; d.fill(P.ell(x + lx * 8 - 3, y + ly * 9 - 4, 3.4)); } }); }
      if (e === 'angry') line(c, [[x - s * 20, y - 20], [x + s * 18, y - 34]], 9);
    });
    const m = f.mouth || 'smile', my = y + 40; if (m === 'smile') line(c, [[-20, my - 6], [0, my + 7], [20, my - 6]], 7, INK, true); else if (m === 'flat') line(c, [[-17, my], [17, my]], 7); else if (m === 'wavy') line(c, [[-26, my], [-13, my - 7], [0, my + 2], [13, my - 7], [26, my]], 7, INK, true); else if (m === 'frown') line(c, [[-20, my + 6], [0, my - 5], [20, my + 6]], 7, INK, true); else if (m === 'o') shape(c, P.ell(0, my + 2, 10, 13), '#7a1f22', { lw: 5 });
    c.save(); c.globalAlpha *= .35; [-1, 1].forEach(s => { c.fillStyle = '#ff8a7a'; c.fill(P.ell(s * 60, my - 12, 14, 9)); }); c.restore();
  }
  const tooth = (c, x, y, o = {}) => at(c, x, y, { rot: o.rot || 0, sx: (o.s || 1) * (o.sx || 1), sy: o.s || 1 }, d => {
    cel(d, P.svg(o.noRoots ? CROWN : FULL), o.col || ENAMEL, { dx: -12, dy: -6, dark: '#d9c9a8', detail: q => { if (!o.noRoots) { q.fillStyle = 'rgba(230,190,110,.55)'; q.fill(P.svg('M -120 14 Q 0 44 120 14 L 120 220 L -120 220 Z')); } q.fillStyle = 'rgba(255,255,255,.9)'; q.fill(P.ell(-62, -88, 9, 26, .15)); if (o.detail) o.detail(q); } });
    if (o.face) face(d, o.face);
  });
  const THIRD = 212;
  /* cutaway of the back of a lower jaw */
  function row(c, t, o = {}) {
    const k = o.k ?? 1, th = o.third || 'full', br = Math.sin(t * 2) * 1.5;
    cel(c, P.svg('M -900 40 L 560 30 C 640 24 676 -60 700 -190 L 900 -190 L 900 520 L -900 520 Z'), BONE, { dy: -14, detail: d => { const r = T.rng(5); d.fillStyle = 'rgba(200,150,90,.35)'; for (let i = 0; i < 70; i++) d.fill(P.ell(-880 + r() * 1760, 210 + r() * 300, 5 + r() * 13, 4 + r() * 8)); } });
    [[-600, .74, .72], [-428, .8, .82], [-214, 1.0, 1.06], [0, .98, 1.03]].forEach(([x, s, sx], i) => tooth(c, x, 0 + br * (i % 2 ? 1 : -1) * .4, { s: s * 1.02, sx: sx * .98, face: i === 3 ? o.m2face : i === 2 ? o.m1face : null }));
    if (th === 'full') tooth(c, THIRD, (1 - k) * 130, { s: 1.06 * (o.big || 1), face: o.face, rot: o.rot || 0 });
    if (th === 'lean') tooth(c, THIRD + 4, 4 + (1 - Math.min(1, o.up ?? 1)) * 150, { s: .96, rot: lerp(.04, -.44, k) + (o.rot || 0), face: o.face });
    const g = [[-900, -16]]; [-600, -428, -214, 0, THIRD].forEach((x, i) => { const w = [66, 70, 96, 94, 98][i]; if (i === 4 && (th === 'none' || th === 'gap')) return th === 'gap' ? g.push([x - 60, -6], [x, 20 * k + 2], [x + 62, -8]) : g.push([x - 40, -22], [x + 60, -30]); if (i === 4 && th === 'lean') return g.push([x - 70, -22], [x - 20, 6], [x + 96, -4], [x + 140, -62]); g.push([x - w, -30], [x - w * .5, 4], [x + w * .5, 4], [x + w, -30]); });
    g.push([420, -44], [560, -60], [650, -120], [690, -250], [900, -260], [900, 96], [640, 112], [-900, 96]); cel(c, P.smooth(g, true, .42), GUM, { dx: 0, dy: -13, dark: '#cf5a6c', detail: d => { d.fillStyle = 'rgba(255,255,255,.35)'; [[-320, 40], [-110, 44], [110, 40], [430, 0]].forEach(([x, y]) => d.fill(P.ell(x, y, 34, 7, -.05))); } });
  }
  /* view down on the lower jaw: front teeth at the bottom of the screen */
  const WD = [47, 46, 54, 58, 60, 92, 88, 86].map(w => w * 1.36), CV = []; for (let i = 0; i <= 200; i++) { const a = Math.PI / 2 * (1 - i / 200); CV.push([Math.cos(a) * 440, 300 + Math.sin(a) * 500]); } for (let i = 1; i < 40; i++) CV.push([440, 300 - i * 6]);
  const LEN = [0]; for (let i = 1; i < CV.length; i++) LEN.push(LEN[i - 1] + Math.hypot(CV[i][0] - CV[i - 1][0], CV[i][1] - CV[i - 1][1]));
  const along = d => { let i = LEN.findIndex(v => v >= d); if (i < 1) i = i < 0 ? CV.length - 1 : 1; const a = CV[i - 1], b = CV[i], k = clamp((d - LEN[i - 1]) / (LEN[i] - LEN[i - 1])); return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), Math.atan2(b[1] - a[1], b[0] - a[0])]; };
  const toothPos = (side, i) => { const n = Math.floor(clamp(i, 0, 7)), f = clamp(i, 0, 7) - n, m = j => WD.slice(0, j).reduce((s, w) => s + w, 0) + WD[j] / 2, d = n === 7 ? m(7) : lerp(m(n), m(n + 1), f), [x, y, a] = along(d); return [960 + side * x, y, side > 0 ? a : Math.PI - a, WD[n]]; };
  function arch(c, t, o = {}) {
    c.fillStyle = T.grad(c, 0, 0, 0, H, '#5a1426', '#a8324a'); c.fillRect(-400, -400, W + 800, H + 800); T.glow(c, 960, 60, 560, '#2a0614', .9);
    const base = P.svg('M 330 -300 L 330 320 C 330 1010 1590 1010 1590 320 L 1590 -300 Z'); cel(c, base, '#f28e98', { lw: 9, dy: -16, dx: 0, dark: '#c9566a' });
    cel(c, P.svg('M 640 -300 L 640 300 C 650 640 1270 640 1280 300 L 1280 -300 Z'), '#8e2138', { lw: 7, flat: 1 });
    [-1, 1].forEach(s => { for (let i = 0; i < 8; i++) { const [x, y, a, w] = toothPos(s, i), pop = o.pop && s > 0 ? Math.max(0, 1 - Math.abs(o.pop[0] - i)) * o.pop[1] : 0;
      if (i === 7 && (o.third || 'q') !== 'full') { at(c, x, y, { rot: a }, d => { d.save(); d.setLineDash([16, 12]); d.lineWidth = 6; d.strokeStyle = '#fff3d0'; d.stroke(P.rect(-w * .48, -58, w * .96, 116, 40)); d.restore(); }); if (s > 0 && o.q) at(c, x, y, { s: o.q }, d => text(d, '?', 0, 0, { size: 110, big: 1, col: '#ffe27a', stroke: INK, lw: 16 })); continue; }
      at(c, x, y, { rot: a, s: 1 + pop * .16 }, d => { const h = i < 2 ? 52 : i < 3 ? 66 : i < 5 ? 84 : 118; cel(d, i < 3 ? P.rect(-w * .47, -h / 2, w * .94, h, 24) : P.rect(-w * .48, -h / 2, w * .96, h, i < 5 ? 34 : 38), pop > .3 ? '#fff7b8' : ENAMEL, { dark: '#dccba9', dx: -7, dy: -6 }); if (i > 4) { line(d, [[-w * .28, 0], [w * .28, 0]], 6, '#c9b48a'); line(d, [[-w * .08, -h * .3], [-w * .08, h * .3]], 6, '#c9b48a'); [-1, 1].forEach(u => { d.fillStyle = 'rgba(255,255,255,.9)'; d.fill(P.ell(u * w * .24, -h * .24, 8, 6)); }); } else if (i > 2) line(d, [[-w * .2, 0], [w * .2, 0]], 6, '#c9b48a'); }); } });
    if (o.tip) { const [x, y] = o.tip, m = [lerp(960, x, .35), lerp(150, y, .55)]; const p = P.limb([960, -120], m, [x, y], 520, 380, 190); cel(c, p, '#f4667c', { dx: -14, dy: -12, dark: '#cf4460', lw: 8, detail: d => { line(d, [[960, -120], m, [lerp(m[0], x, .55), lerp(m[1], y, .55)]], 10, '#cf4460', true); const r = T.rng(9); d.fillStyle = 'rgba(255,200,205,.55)'; for (let i = 0; i < 60; i++) { const k = r(); d.fill(P.ell(lerp(960, x, k) + (r() - .5) * 380 * (1 - k * .6), lerp(-60, y, k) + (r() - .5) * 90, 6, 5)); } } });
      const e = o.eyes || {}, dx = lerp(x, m[0], .2), dy = lerp(y, m[1], .2); at(c, dx, dy, { rot: e.rot || 0 }, d => [-1, 1].forEach(s => { const b = 1 - (e.blink || 0) * .9; shape(d, P.ell(s * 34, 0, 29 + (e.wide || 0) * 5, (32 + (e.wide || 0) * 6) * b), '#fff', { lw: 6, shade: q => { q.fillStyle = INK; q.fill(P.ell(s * 34 + (e.look?.[0] || 0) * 13, (e.look?.[1] || 0) * 14, 14)); q.fillStyle = '#fff'; q.fill(P.ell(s * 34 + (e.look?.[0] || 0) * 13 - 5, (e.look?.[1] || 0) * 14 - 5, 4.5)); } }); })); }
  }
  /* lower jawbone from the side, front to the left; len stretches the tooth row. origin = middle of the row */
  function jaw(c, o = {}) {
    const L = o.len || 1, w = 250 * L; cel(c, P.svg(`M ${-w - 60} -20 C ${-w - 96} 70 ${-w - 50} 128 ${-w + 30} 132 L ${w + 40} 138 C ${w + 130} 140 ${w + 176} 80 ${w + 180} -40 L ${w + 196} -210 C ${w + 190} -250 ${w + 150} -246 ${w + 140} -206 C ${w + 126} -160 ${w + 96} -166 ${w + 84} -214 C ${w + 70} -250 ${w + 40} -226 ${w + 38} -170 L ${w + 30} -20 Z`), BONE, { dy: -12, detail: d => { d.fillStyle = 'rgba(190,140,80,.4)'; d.fill(P.ell(-w + 40, 62, 9)); [[w + 110, -60], [w + 120, 20], [0, 90]].forEach(([x, y]) => d.fill(P.ell(x, y, 26, 6, .3))); } });
    const n = [.42, .42, .5, .54, .56, .84, .82], s = 2 * w / (n.reduce((a, b) => a + b, 0) + (o.third === false ? 0 : .8)); let x = -w; [...n, ...(o.third === false ? [] : [.8])].forEach((q, i) => { const last = i === 7, st = last && o.stuck; tooth(c, x + q * s / 2, st ? 44 : -14, { s: Math.min(.5, q * s / 176), sx: q * s / 184 / Math.min(.5, q * s / 176), rot: st ? -.75 : 0, noRoots: !st, col: last && o.hi ? '#ffe27a' : undefined }); x += q * s; });
  }

  /* ---- new outfits, hats and people ---- */
  C.BODY.hide = (c, w) => { const p = []; for (let i = 0; i <= 12; i++) p.push([lerp(104, -104, i / 12), 66 + (i % 2) * 26]); cel(c, P.poly([[-88, -160], [-34, -200], [34, -200], [88, -160], [94, 0], ...p, [-94, 0]]), w.coat, { detail: d => { const r = T.rng(6), q = T.dark(w.coat, .32); for (let i = 0; i < 46; i++) { const x = (r() - .5) * 190, y = -170 + r() * 240; line(d, [[x, y], [x + 4, y + 13]], 4, q); } d.fillStyle = T.dark(w.coat, .18); d.fill(P.svg('M 34 -210 L 70 -196 L -40 110 L -84 110 Z')); } }); const f = []; for (let i = 0; i <= 16; i++) { const a = Math.PI * i / 16; f.push([Math.cos(a) * 82, -182 + Math.sin(a) * 40 + (i % 2) * 11]); } for (let i = 16; i >= 0; i--) { const a = Math.PI * i / 16; f.push([Math.cos(a) * 54, -194 + Math.sin(a) * 16]); } cel(c, P.poly(f), w.trim, { lw: 5 }); [-44, -22, 0, 22, 44].forEach((x, i) => cel(c, P.svg(`M ${x - 7} ${-124 - Math.abs(i - 2) * 9} L ${x + 7} ${-124 - Math.abs(i - 2) * 9} L ${x} ${-98 - Math.abs(i - 2) * 9} Z`), '#fff6dc', { lw: 4, flat: 1 })); };
  C.HAT.mirror = c => { cel(c, P.svg('M -92 -44 Q 0 -78 92 -44 L 92 -66 Q 0 -100 -92 -66 Z'), '#5a6a78', { lw: 5 }); cel(c, P.ell(0, -92, 34, 34), '#e3f1f6', { lw: 6 }); shape(c, P.ell(0, -92, 9), '#5a6a78', { lw: 4 }); };
  C.HAT.visor = c => { cel(c, P.svg('M -98 -40 C -60 -92 60 -92 98 -40 C 60 -58 -60 -58 -98 -40 Z'), '#3fae7c', { lw: 6 }); };
  C.HAT.bowler = c => { cel(c, P.svg('M -72 -62 C -76 -150 76 -150 72 -62 Z'), '#4a3b36', { detail: d => { d.fillStyle = '#2b1b17'; d.fillRect(-90, -84, 180, 20); } }); cel(c, P.ell(0, -60, 108, 17), '#4a3b36'); };
  Object.assign(C.CAST, {
    iceWoman: { skin: '#b9794f', hair: 'long', hairCol: '#3a241c', lash: 1, body: 'hide', coat: '#a8703f', trim: '#f0e0bd', cuff: '#f0e0bd', pants: '#8a5a34', boot: '#5f3c26' },
    dentist: { skin: '#e7b08a', hair: 'bun', hairCol: '#4a2f3a', lash: 1, body: 'suit', coat: '#eef8fb', vest: '#58b9c9', pants: '#58b9c9', boot: '#f4f4f0', hat: 'mirror' },
    evolution: { skin: '#d79a72', hair: 'bun', hairCol: '#8b8fa0', glasses: '#2b1b17', lash: 1, body: 'suit', coat: '#8a7bb8', vest: '#f2c14b', tie: 'bow', tieCol: '#3fae7c', pants: '#4a4668', boot: '#3b3448', hat: 'visor' },
    ana: { skin: '#8a5636', hair: 'bun', hairCol: '#2b1b17', lash: 1, body: 'work', coat: '#f0b13c', pants: '#3f6f9a', boot: '#fffaf0', cuff: '#f0b13c' },
    ben: { skin: '#f3c39a', hair: 'short', hairCol: '#c9612f', body: 'work', coat: '#5aa66a', pants: '#4a4668', boot: '#6b3d2a', cuff: '#5aa66a' },
    chi: { skin: '#eab98c', hair: 'long', hairCol: '#2b2233', lash: 1, body: 'work', coat: '#e0644f', pants: '#48688c', boot: '#fffaf0', cuff: '#e0644f' },
    dev: { skin: '#a8693f', hair: 'side', hairCol: '#d8d2c8', stache: 1, body: 'work', coat: '#4f93c4', pants: '#6b5a48', boot: '#3b2a22', cuff: '#4f93c4' },
    expertA: { skin: '#f0c4a0', hair: 'side', hairCol: '#b9b1ab', beard: 'trim', glasses: '#2b1b17', body: 'suit', coat: '#7a5a3e', vest: '#c9a25a', tie: 1, tieCol: '#7c3f5c', pants: '#5a4434', boot: '#2f2530' },
    expertB: { skin: '#eeb893', hair: 'short', hairCol: '#4a3226', stache: 1, body: 'suit', coat: '#4a5f7a', vest: '#8a9ab0', tie: 'bow', tieCol: '#d3271c', pants: '#3b4658', boot: '#2f2530', hat: 'bowler' },
  });
  G.Teeth = { tooth, face, row, arch, toothPos, jaw, THIRD, ENAMEL, BONE, GUM };
})(globalThis);
