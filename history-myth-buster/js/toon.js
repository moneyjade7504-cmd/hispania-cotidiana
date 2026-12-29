/* toon.js — canvas primitives. Everything is drawn in a 1920x1080 space and depends only on t. */
(function (G) {
  const INK = '#2b1b17', W = 1920, H = 1080;
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = {
    lin: k => k, in: k => k * k * k, out: k => 1 - Math.pow(1 - k, 3),
    io: k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2,
    sine: k => .5 - .5 * Math.cos(Math.PI * k),
    back: k => 1 + 2.2 * Math.pow(k - 1, 3) + 1.2 * Math.pow(k - 1, 2),
  };
  const prog = (t, a, b, e = 'io') => ease[e](clamp((t - a) / Math.max(1e-6, b - a)));
  const rng = seed => { let s = (seed * 2654435761) >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; };
  const mix = (a, b, k) => { const p = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)); const x = p(a), y = p(b); return '#' + x.map((v, i) => Math.round(lerp(v, y[i], k)).toString(16).padStart(2, '0')).join(''); };
  const dark = (c, k = .22) => mix(c, '#2a1430', k), light = (c, k = .25) => mix(c, '#fff6dc', k);

  /* paths */
  const P = {
    poly: (pts, close = true) => { const p = new Path2D(); pts.forEach((q, i) => i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1])); if (close) p.closePath(); return p; },
    smooth: (pts, close = true, k = .5) => {           // Catmull-Rom through the points
      const p = new Path2D(), n = pts.length, g = i => close ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
      p.moveTo(pts[0][0], pts[0][1]);
      for (let i = 0; i < (close ? n : n - 1); i++) {
        const a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2), f = k / 3;
        p.bezierCurveTo(b[0] + (c[0] - a[0]) * f, b[1] + (c[1] - a[1]) * f, c[0] - (d[0] - b[0]) * f, c[1] - (d[1] - b[1]) * f, c[0], c[1]);
      }
      if (close) p.closePath(); return p;
    },
    rect: (x, y, w, h, r = 0) => { const p = new Path2D(); p.roundRect(x, y, w, h, r); return p; },
    ell: (x, y, rx, ry = rx, rot = 0, a = 0, b = 7) => { const p = new Path2D(); p.ellipse(x, y, Math.max(0, rx), Math.max(0, ry), rot, a, Math.min(b, a + Math.PI * 2)); return p; },
    svg: s => new Path2D(s),
    /* tapered limb a->b->c, widths wa wb wc; round ends */
    limb: (a, b, c, wa, wb, wc) => {
      const p = new Path2D(), seg = (u, v, r1, r2) => { const A = Math.atan2(v[1] - u[1], v[0] - u[0]), q = Math.PI / 2; const s = new Path2D(); s.arc(u[0], u[1], r1, A + q, A - q); s.arc(v[0], v[1], r2, A - q, A + q); s.closePath(); p.addPath(s); };
      seg(a, b, wa / 2, wb / 2); seg(b, c, wb / 2, wc / 2); return p;
    },
  };
  /* fill + outline. shade: draws `shade(ctx)` clipped inside the shape, under the outline */
  function shape(ctx, path, fill, o = {}) {
    const lw = o.lw ?? 6;
    if (fill) { ctx.fillStyle = fill; ctx.fill(path, o.rule || 'nonzero'); }
    if (o.shade) { ctx.save(); ctx.clip(path, o.rule || 'nonzero'); o.shade(ctx); ctx.restore(); }
    if (lw) { ctx.lineWidth = lw; ctx.strokeStyle = o.ink || INK; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.stroke(path); }
  }
  /* several pieces that read as one: outline outside only */
  function union(ctx, paths, fill, o = {}) {
    const lw = o.lw ?? 6; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.strokeStyle = o.ink || INK; ctx.lineWidth = lw * 2 * .55 + (o.grow || 0);
    paths.forEach(p => ctx.stroke(p)); ctx.fillStyle = fill; paths.forEach(p => ctx.fill(p));
    if (o.shade) paths.forEach(p => { ctx.save(); ctx.clip(p); o.shade(ctx); ctx.restore(); });
  }
  const line = (ctx, pts, lw = 6, col = INK, smooth = false) => { ctx.lineWidth = lw; ctx.strokeStyle = col; ctx.lineJoin = ctx.lineCap = 'round'; ctx.stroke(smooth ? P.smooth(pts, false) : P.poly(pts, false)); };
  const grad = (ctx, x0, y0, x1, y1, ...stops) => { const g = ctx.createLinearGradient(x0, y0, x1, y1); stops.forEach((s, i) => Array.isArray(s) ? g.addColorStop(s[0], s[1]) : g.addColorStop(i / (stops.length - 1), s)); return g; };
  const glow = (ctx, x, y, r, col, a = 1) => { const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col); g.addColorStop(1, col.length === 7 ? col + '00' : 'rgba(0,0,0,0)'); ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); ctx.restore(); };
  const at = (ctx, x, y, o, fn) => { ctx.save(); ctx.translate(x, y); if (o.rot) ctx.rotate(o.rot); if (o.s != null || o.sx != null || o.sy != null) ctx.scale(o.sx ?? o.s ?? 1, o.sy ?? o.s ?? 1); if (o.a != null) ctx.globalAlpha *= clamp(o.a); fn(ctx); ctx.restore(); };
  const text = (ctx, s, x, y, o = {}) => {
    ctx.save(); ctx.font = `${o.w || 600} ${o.size || 40}px ${o.big ? '"Luckiest Guy"' : 'Fredoka'}, "Segoe UI", sans-serif`; ctx.textAlign = o.align || 'center'; ctx.textBaseline = o.base || 'middle';
    if (o.big) ctx.letterSpacing = (o.ls ?? 2) + 'px';
    const yy = o.big ? y + (o.size || 40) * .07 : y;
    if (o.stroke) { ctx.lineWidth = o.lw || 14; ctx.strokeStyle = o.stroke; ctx.lineJoin = 'round'; ctx.strokeText(s, x, yy); }
    ctx.fillStyle = o.col || INK; ctx.fillText(s, x, yy); const m = ctx.measureText(s).width; ctx.restore(); return m;
  };
  const measure = (ctx, s, o = {}) => { ctx.save(); ctx.font = `${o.w || 600} ${o.size || 40}px ${o.big ? '"Luckiest Guy"' : 'Fredoka'}, "Segoe UI", sans-serif`; if (o.big) ctx.letterSpacing = (o.ls ?? 2) + 'px'; const m = ctx.measureText(s).width; ctx.restore(); return m; };
  G.Toon = { INK, W, H, clamp, lerp, ease, prog, rng, mix, dark, light, P, shape, union, line, grad, glow, at, text, measure };
})(globalThis);
