/* common.js — G.FX: physics helpers, camera, paper props, stamps, captions, page finish. */
(function (G) {
  const T = G.Toon, { P, INK, W, H, clamp, lerp, prog, ease } = T;
  /* closed-form physics: t = seconds since the event */
  const settle = (t, f = 2.2, d = 5) => t <= 0 ? 0 : 1 - Math.exp(-d * t) * (Math.cos(2 * Math.PI * f * t) + d / (2 * Math.PI * f) * Math.sin(2 * Math.PI * f * t));
  const ring = (t, f = 3, d = 4) => t <= 0 ? 0 : Math.exp(-d * t) * Math.sin(2 * Math.PI * f * t);
  const pendulum = (t, a = .12, f = .5, d = .25) => t <= 0 ? a : a * Math.exp(-d * t) * Math.cos(2 * Math.PI * f * t);
  const approach = (t, k = 6) => t <= 0 ? 0 : 1 - Math.exp(-k * t);
  /* height above the floor of something dropped from h; e = bounce */
  const dropBounce = (t, h, g = 5200, e = .35) => {
    if (t <= 0) return h; let tf = Math.sqrt(2 * h / g); if (t < tf) return h - g * t * t / 2; t -= tf; let v = g * tf * e;
    for (let i = 0; i < 4; i++) { const d = 2 * v / g; if (t < d) return v * t - g * t * t / 2; t -= d; v *= e; } return 0;
  };
  /* toss from a to b over d seconds with an arc of height h */
  const toss = (k, a, b, h) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k) - 4 * h * k * (1 - k)];
  const cam = (ctx, c, fn) => { ctx.save(); ctx.translate(W / 2, H / 2); ctx.rotate(c.rot || 0); ctx.scale(c.z || 1, c.z || 1); ctx.translate(-(c.x ?? W / 2), -(c.y ?? H / 2)); fn(ctx); ctx.restore(); };
  const push = (u, from = 1, to = 1.06) => lerp(from, to, ease.sine(clamp(u)));
  const shake = (t, amp = 14) => [ring(t, 11, 9) * amp, ring(t, 8, 9) * amp * .7];
  const blink = (t, ...times) => { let b = 0; for (const x of times) { const d = Math.abs(t - x); if (d < .08) b = Math.max(b, 1 - d / .08); } return b; };

  /* flat colour with a crescent of shadow; outline only on the outside. path may be made of several pieces */
  function cel(ctx, path, col, o = {}) {
    const lw = o.lw ?? 6; ctx.save();
    if (lw) { ctx.lineJoin = ctx.lineCap = 'round'; ctx.lineWidth = lw * 1.5; ctx.strokeStyle = o.ink || INK; ctx.stroke(path); }
    if (o.flat) { ctx.fillStyle = col; ctx.fill(path); }
    else { ctx.fillStyle = o.dark || T.dark(col, o.k ?? .2); ctx.fill(path); ctx.clip(path); ctx.translate(o.dx ?? -9, o.dy ?? -7); ctx.fillStyle = o.fill || col; ctx.fill(path); }
    ctx.restore();
    if (o.detail) { ctx.save(); ctx.clip(path); o.detail(ctx); ctx.restore(); }
  }
  /* paper */
  function paper(ctx, x, y, w, h, o = {}) {
    const col = o.col || '#fbeecb', r = T.rng(o.seed || 7), e = o.rough ?? 5, pts = [], n = Math.max(2, Math.round(w / 90)), m = Math.max(1, Math.round(h / 90)), j = () => (r() - .5) * e;
    for (let i = 0; i < n; i++) pts.push([x + w * i / n + (i ? j() : 0), y + j()]); for (let i = 0; i < m; i++) pts.push([x + w + j(), y + h * i / m + (i ? j() : 0)]);
    for (let i = 0; i < n; i++) pts.push([x + w - w * i / n + (i ? j() : 0), y + h + j()]); for (let i = 0; i < m; i++) pts.push([x + j(), y + h - h * i / m + (i ? j() : 0)]);
    const p = P.poly(pts);
    ctx.save(); ctx.translate(o.sh ?? 8, (o.sh ?? 8) * 1.3); ctx.fillStyle = 'rgba(50,20,40,.28)'; ctx.fill(p); ctx.restore();
    ctx.fillStyle = col; ctx.fill(p); ctx.save(); ctx.clip(p); ctx.fillStyle = T.grad(ctx, x, y, x + w, y + h, 'rgba(255,255,255,.35)', 'rgba(210,150,70,.16)'); ctx.fillRect(x - 9, y - 9, w + 18, h + 18); ctx.restore();
    ctx.lineWidth = o.lw ?? 5; ctx.strokeStyle = INK; ctx.lineJoin = 'round'; ctx.stroke(p);
  }
  /* date tag, top left: hangs from a string and swings as it settles. te = seconds since it appears */
  function dateTag(ctx, te, place, year) {
    if (te <= 0) return; const w = Math.max(T.measure(ctx, place, { size: 34 }), T.measure(ctx, year, { size: 62, big: 1 })) + 96, k = settle(te, 1.7, 5);
    T.at(ctx, 70 + w / 2, lerp(-260, 0, k), { rot: pendulum(te, .05, .8, 1.6) - .015 }, c => {
      T.line(c, [[-w / 2 + 34, -60], [-w / 2 + 34, 78]], 5, '#7b5a3a'); T.line(c, [[w / 2 - 34, -60], [w / 2 - 34, 78]], 5, '#7b5a3a');
      paper(c, -w / 2, 56, w, 146, { seed: 3 }); [-1, 1].forEach(s => T.shape(c, P.ell(s * (w / 2 - 34), 80, 8), '#8a4b2c', { lw: 4 }));
      T.text(c, place, 0, 102, { size: 34, col: '#8a3b22' }); T.text(c, year, 0, 160, { size: 62, big: 1 });
    });
  }
  /* caption strip, bottom right */
  function caption(ctx, te, s, o = {}) {
    if (te <= 0) return; const size = o.size || 42, w = T.measure(ctx, s, { size }) + 90, k = settle(te, 1.5, 6);
    T.at(ctx, lerp(W + w, W - 64 - w / 2, k), 976, { rot: -.012 }, c => { paper(c, -w / 2, -42, w, 84, { seed: s.length + 2 }); T.shape(c, P.rect(-w / 2 + 16, -26, 10, 52, 4), '#d8452e', { lw: 0 }); T.text(c, s, 8, 1, { size }); });
  }
  /* rubber stamp: comes from the camera, hits at te = 0 */
  function stamp(ctx, te, s, x, y, o = {}) {
    if (te < -.16) return; const size = o.size || 150, col = o.col || '#d3271c', w = T.measure(ctx, s, { size, big: 1 }) + size * .7, k = clamp((te + .16) / .16), sc = lerp(2.6, 1, k * k) * (1 + ring(te, 6, 11) * .05);
    T.at(ctx, x, y, { rot: o.rot ?? -.12, s: sc, a: k }, c => {
      const h = size * 1.35; c.globalAlpha *= .95; c.lineWidth = size * .085; c.strokeStyle = col; c.fillStyle = 'rgba(255,244,214,.82)'; const p = P.rect(-w / 2, -h / 2, w, h, 16); c.fill(p); c.stroke(p); c.lineWidth = size * .03; c.stroke(P.rect(-w / 2 + size * .1, -h / 2 + size * .1, w - size * .2, h - size * .2, 9));
      T.text(c, s, 0, 0, { size, big: 1, col }); const r = T.rng(s.length + 5); c.fillStyle = 'rgba(255,244,214,.8)'; for (let i = 0; i < 46; i++) c.fill(P.ell((r() - .5) * w, (r() - .5) * h, 1 + r() * 3.4));
    });
  }
  const bigText = (ctx, te, s, x, y, o = {}) => { if (te > 0) T.at(ctx, x, y, { s: settle(te, 2.4, 7), rot: o.rot || 0 }, c => T.text(c, s, 0, 0, { size: 120, big: 1, col: '#ffe27a', stroke: INK, lw: 22, ...o })); };
  /* word bubble; tail points to (tx,ty) */
  function bubble(ctx, te, s, x, y, tx, ty, o = {}) {
    if (te <= 0) return; const size = o.size || 46, w = T.measure(ctx, s, { size }) + 80, h = size * 2.1;
    T.at(ctx, x, y, { s: settle(te, 2.6, 8) }, c => { const a = Math.atan2(ty - y, tx - x), q = [Math.cos(a) * 26, 0]; const p = P.rect(-w / 2, -h / 2, w, h, h * .45), tl = P.poly([[-26 + q[0], h * .3], [26 + q[0], h * .3], [clamp(tx - x, -w, w), Math.min(ty - y, h * 1.2)]]); T.union(c, [p, tl], '#fffdf4'); T.text(c, s, 0, 2, { size }); });
  }
  const cross = (ctx, te, x, y, r, col = '#d3271c') => { const a = prog(te, 0, .13, 'out'), b = prog(te, .14, .27, 'out'); if (a > 0) T.line(ctx, [[x - r, y - r], [lerp(x - r, x + r, a), lerp(y - r, y + r, a)]], r * .32, col); if (b > 0) T.line(ctx, [[x + r, y - r], [lerp(x + r, x - r, b), lerp(y - r, y + r, b)]], r * .32, col); };
  /* label with a leader line that draws itself */
  function callout(ctx, te, s, px, py, lx, ly, o = {}) {
    if (te <= 0) return; const k = prog(te, 0, .3, 'out'), col = o.col || '#fff'; T.line(ctx, [[px, py], [lerp(px, lx, k), lerp(py, ly, k)]], 5, col); T.shape(ctx, P.ell(px, py, 9), col, { lw: 0 });
    const m = T.measure(ctx, s, { size: o.size || 46 }), left = lx < px; T.at(ctx, lx + (left ? -1 : 1) * (m / 2 + 34), ly, { s: settle(te - .22, 2.4, 8) }, c => { paper(c, -m / 2 - 24, -38, m + 48, 76, { seed: s.length }); T.text(c, s, 0, 2, { size: o.size || 46 }); });
  }
  /* newspaper that spins in and lands at te = 0. Use an invented masthead. */
  function newspaper(ctx, te, o) {
    if (te < -.45) return; const k = clamp((te + .45) / .45), sc = lerp(.05, 1, k * k) * (1 + ring(te, 5, 9) * .04) * (o.s || 1);
    T.at(ctx, o.x ?? W / 2, o.y ?? H / 2, { rot: lerp(-7, o.rot ?? -.05, ease.out(k)), s: sc }, c => {
      paper(c, -430, -480, 860, 960, { col: '#f6ead0', seed: 11, sh: 16 }); T.text(c, o.mast, 0, -420, { size: 62, big: 1 }); T.line(c, [[-390, -376], [390, -376]], 5); T.text(c, o.sub, 0, -350, { size: 26, w: 500 }); T.line(c, [[-390, -324], [390, -324]], 3);
      o.head.forEach((s, i) => T.text(c, s, 0, -262 + i * 88, { size: o.size || 86, big: 1 })); const y = -210 + (o.head.length - 1) * 88;
      c.save(); const f = P.rect(-390, y, 440, 470 - y - 40, 4); T.shape(c, f, '#e9d3a0', { lw: 5 }); c.clip(f); if (o.pic) T.at(c, -170, 440, {}, o.pic); c.restore(); c.lineWidth = 5; c.strokeStyle = INK; c.stroke(f);
      const r = T.rng(4); for (let i = 0, yy = y + 14; yy < 430; i++, yy += 26) T.line(c, [[86, yy], [86 + (i % 6 === 5 ? 160 : 270 + r() * 30), yy]], 9, '#a8977a');
    });
  }
  /* page finish: soft centre glow, vignette, grain */
  let grainTiles;
  function finish(ctx, t, o = {}) {
    const f = { grain: .02, vignette: .2, ...(G.TOON_FINISH || {}), ...o };
    let g = ctx.createRadialGradient(W / 2, H * .46, 100, W / 2, H / 2, 1180); g.addColorStop(0, 'rgba(255,246,214,.10)'); g.addColorStop(.55, 'rgba(255,246,214,0)'); g.addColorStop(1, `rgba(52,16,50,${f.vignette})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    if (f.grain && G.document) {
      grainTiles ||= [1, 2, 3, 4].map(s => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), d = x.createImageData(256, 256), r = T.rng(s * 77); for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = r() < .5 ? 0 : 255; d.data[i + 3] = 255; } x.putImageData(d, 0, 0); return c; });
      ctx.save(); ctx.globalAlpha = f.grain; ctx.fillStyle = ctx.createPattern(grainTiles[Math.floor(t * 12) % 4], 'repeat'); ctx.fillRect(0, 0, W, H); ctx.restore();
    }
  }
  G.FX = { settle, ring, pendulum, approach, dropBounce, toss, cam, push, shake, blink, cel, paper, dateTag, caption, stamp, bigText, bubble, cross, callout, newspaper, finish };
})(globalThis);
