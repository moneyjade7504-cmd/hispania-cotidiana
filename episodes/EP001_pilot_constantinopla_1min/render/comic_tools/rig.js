// Code-drawn puppet rig shared by all characters. Char-local coords: ground y=0, up = negative, unit ≈ px at scale 1.
// Requires global canvas context `g`.
const RIG = (() => {
  const LINE = '#292827', LW = 7;
  const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  function shape(path, fill, lw = LW) { g.fillStyle = fill; g.strokeStyle = LINE; g.lineWidth = lw; g.lineJoin = 'round'; path(); g.fill(); g.stroke(); }
  function ell(x, y, rx, ry, rot = 0) { g.beginPath(); g.ellipse(x, y, rx, ry, rot, 0, Math.PI * 2); }
  function ik(S, T, L1, L2, bend) {
    const dx = T[0] - S[0], dy = T[1] - S[1]; const d = Math.max(1, Math.hypot(dx, dy)); const dm = Math.min(d, L1 + L2 - 1); const ux = dx / d, uy = dy / d;
    const a = (L1 * L1 - L2 * L2 + dm * dm) / (2 * dm); const h = Math.sqrt(Math.max(0, L1 * L1 - a * a));
    return [[S[0] + ux * a - uy * h * bend, S[1] + uy * a + ux * h * bend], [S[0] + ux * dm, S[1] + uy * dm]];
  }
  function limb(A, B, w, fill) { g.lineCap = 'round'; g.strokeStyle = LINE; g.lineWidth = w + LW * 2; g.beginPath(); g.moveTo(...A); g.lineTo(...B); g.stroke(); g.strokeStyle = fill; g.lineWidth = w; g.beginPath(); g.moveTo(...A); g.lineTo(...B); g.stroke(); }

  // ---------- characters ----------
  const CH = {
    mehmed: { body: 'robe', robe: '#39483D', robe2: '#2E3B32', trim: '#D8AC53', inner: '#F1E5CE', sash: '#F1EBDD', sleeve: '#39483D', cuff: '#D8AC53', skin: '#C99A72', shoe: '#A23D35',
      head: 'turban', beard: 'short', hairC: '#2B1E18', headScale: 1.3 },
    const: { body: 'cloak', robe: '#41647C', cloak: '#8E2F2A', trim: '#D8AC53', sleeve: '#8E2F2A', cuff: '#D8AC53', skin: '#D2A27E', shoe: '#5A3B26',
      head: 'crown', beard: 'long', hairC: '#6B5644', headScale: 1.3, tired: 1 },
    defender: { body: 'tunic', tunic: '#C7B18A', quilt: '#A8946E', belt: '#5E3E26', trousers: '#6E6A45', boot: '#5A3B26', sleeve: '#C7B18A', cuff: '#C7B18A', skin: '#D2A27E',
      head: 'helmet', beard: 'mustache', hairC: '#3A2A20', headScale: 1.3 },
    worker: { body: 'tunic', tunic: '#7A6A45', quilt: null, belt: '#5E3E26', trousers: '#6B4F35', boot: '#5A3B26', sleeve: '#C99A72', cuff: '#7A6A45', skin: '#C99A72', wraps: '#E8E0CC',
      head: 'cap', beard: 'stubble', hairC: '#2B1E18', headScale: 1.3 },
  };

  // ---------- body ----------
  function body(c, st) {
    if (c.body === 'robe') {
      shape(() => ell(-70, -12, 48, 20), c.shoe); shape(() => ell(75, -12, 50, 20), c.shoe);
      shape(() => { g.beginPath(); g.moveTo(-118, -560); g.quadraticCurveTo(-150, -300, -205, -28); g.lineTo(205, -28); g.quadraticCurveTo(150, -300, 118, -560); g.quadraticCurveTo(0, -600, -118, -560); g.closePath(); }, c.robe);
      shape(() => { g.beginPath(); g.moveTo(-26, -575); g.lineTo(26, -575); g.lineTo(46, -28); g.lineTo(-46, -28); g.closePath(); }, c.inner);
      g.strokeStyle = c.trim; g.lineWidth = 16; [-1, 1].forEach(s => { g.beginPath(); g.moveTo(s * 30, -572); g.lineTo(s * 52, -32); g.stroke(); });
      g.lineWidth = 14; g.beginPath(); g.moveTo(-195, -50); g.lineTo(195, -50); g.stroke();
      shape(() => { g.beginPath(); g.moveTo(-142, -370); g.lineTo(142, -370); g.lineTo(146, -315); g.lineTo(-146, -315); g.closePath(); }, c.sash);
      shape(() => { g.beginPath(); g.moveTo(-20, -320); g.lineTo(-45, -230); g.lineTo(-5, -238); g.closePath(); }, c.sash);
    } else if (c.body === 'cloak') {
      shape(() => ell(-62, -12, 44, 19), c.shoe); shape(() => ell(66, -12, 46, 19), c.shoe);
      shape(() => { g.beginPath(); g.moveTo(-100, -560); g.lineTo(-150, -30); g.lineTo(150, -30); g.lineTo(100, -560); g.closePath(); }, c.robe);
      g.strokeStyle = c.trim; g.lineWidth = 14; g.beginPath(); g.moveTo(-146, -52); g.lineTo(146, -52); g.stroke(); g.beginPath(); g.moveTo(0, -560); g.lineTo(0, -40); g.stroke();
      // cloak: two panels open at the front
      [-1, 1].forEach(s => shape(() => { g.beginPath(); g.moveTo(s * 20, -585); g.quadraticCurveTo(s * 150, -585, s * 175, -520); g.lineTo(s * 225, -80); g.quadraticCurveTo(s * 160, -60, s * 95, -90); g.lineTo(s * 60, -540); g.closePath(); }, c.cloak));
      // gold edge + simplified double-headed eagle motif as dots/diamonds
      g.strokeStyle = c.trim; g.lineWidth = 12; [-1, 1].forEach(s => { g.beginPath(); g.moveTo(s * 60, -540); g.lineTo(s * 95, -90); g.stroke(); });
      g.fillStyle = c.trim; [[-150, -420], [150, -420], [-170, -250], [170, -250], [-135, -160], [140, -160]].forEach(([x, y]) => { g.save(); g.translate(x, y); g.rotate(Math.PI / 4); g.fillRect(-13, -13, 26, 26); g.restore(); });
      shape(() => ell(0, -548, 26, 26), c.trim); g.fillStyle = '#B23A36'; ell(0, -548, 12, 12); g.fill();
    } else { // tunic + legs
      const legs = st.legs || { L: [-62, 0], R: [62, 0] };
      [['L', -46, 1], ['R', 46, -1]].forEach(([k, hx, bend]) => {
        const H = [hx, -320]; const [K, F] = ik(H, legs[k], 170, 160, bend * (st.kneeBend ?? 0.3) >= 0 ? 1 : -1);
        limb(H, K, 66, c.trousers); limb(K, F, 56, c.wraps || c.trousers);
        if (c.wraps) { g.strokeStyle = '#BFB59C'; g.lineWidth = 4; for (let i = 1; i < 4; i++) { const u = i / 4; g.beginPath(); g.moveTo(K[0] + (F[0] - K[0]) * u - 26, K[1] + (F[1] - K[1]) * u); g.lineTo(K[0] + (F[0] - K[0]) * u + 26, K[1] + (F[1] - K[1]) * u - 8); g.stroke(); } }
        shape(() => ell(F[0] + 18 * (st.face ?? 1), F[1] - 8, 50, 22), c.boot);
      });
      shape(() => { g.beginPath(); g.moveTo(-112, -560); g.quadraticCurveTo(-126, -420, -140, -280); g.lineTo(140, -280); g.quadraticCurveTo(126, -420, 112, -560); g.quadraticCurveTo(0, -592, -112, -560); g.closePath(); }, c.tunic);
      if (c.quilt) { g.save(); g.beginPath(); g.moveTo(-112, -560); g.lineTo(-140, -280); g.lineTo(140, -280); g.lineTo(112, -560); g.closePath(); g.clip(); g.strokeStyle = c.quilt; g.lineWidth = 4; for (let i = -10; i < 10; i++) { g.beginPath(); g.moveTo(i * 45, -600); g.lineTo(i * 45 + 340, -260); g.stroke(); g.beginPath(); g.moveTo(i * 45, -600); g.lineTo(i * 45 - 340, -260); g.stroke(); } g.restore(); }
      shape(() => { g.beginPath(); g.rect(-134, -372, 268, 36); }, c.belt); shape(() => { g.beginPath(); g.rect(-18, -376, 36, 44); }, '#B49A5A');
      shape(() => { g.beginPath(); g.moveTo(-36, -588); g.lineTo(36, -588); g.lineTo(30, -556); g.lineTo(-30, -556); g.closePath(); }, c.tunic);
    }
    shape(() => { g.beginPath(); g.rect(-30, -628, 60, 64); }, c.skin);
  }

  // ---------- arms & hands ----------
  function arm(c, S, T, bend, hand, back) {
    const [E, Wr] = ik(S, T, 175, 165, bend);
    limb(S, E, 74, c.sleeve === c.skin ? c.cuff : c.sleeve); limb(E, Wr, 64, c.sleeve);
    const fx = Wr[0] - E[0], fy = Wr[1] - E[1], fl = Math.max(1, Math.hypot(fx, fy)), fa = Math.atan2(fy, fx);
    if (c.cuff !== c.sleeve || c.sleeve === c.skin) { g.save(); g.translate(Wr[0] - fx / fl * (c.sleeve === c.skin ? 150 : 22), Wr[1] - fy / fl * (c.sleeve === c.skin ? 150 : 22)); g.rotate(fa); shape(() => { g.beginPath(); g.rect(-14, -40, 28, 80); }, c.cuff); g.restore(); }
    const hx = Wr[0] + Math.cos(fa) * 22, hy = Wr[1] + Math.sin(fa) * 22; const ang = hand.dir ?? fa;
    g.save(); g.translate(hx, hy); g.rotate(ang);
    if (hand.hammer) { shape(() => { g.beginPath(); g.rect(-8, -150, 16, 170); }, '#8A5A32'); shape(() => { g.beginPath(); g.rect(-34, -178, 68, 40); }, '#6F6F72'); }
    if (hand.spear) { shape(() => { g.beginPath(); g.rect(-7, -560, 14, 760); }, '#7A5230'); shape(() => { g.beginPath(); g.moveTo(0, -660); g.lineTo(18, -560); g.lineTo(-18, -560); g.closePath(); }, '#9A9CA0'); }
    if (hand.finger) shape(() => { g.beginPath(); g.roundRect(10, -11, 62, 22, 11); }, c.skin);
    if (hand.open) { shape(() => ell(10, 0, 40, 30), c.skin); shape(() => { g.beginPath(); g.roundRect(-6, -42, 18, 30, 9); }, c.skin); }
    else shape(() => ell(0, 0, 32, 28), c.skin);
    g.restore();
  }

  // ---------- head ----------
  function head(c, st, t) {
    g.save(); g.translate(0, -604); g.rotate(st.headRot || 0); g.scale(c.headScale, c.headScale); const fx = 14 * (st.face ?? 1);
    if (c.head === 'crown' || c.head === 'helmet' || c.head === 'cap') { // hair at sides/back
      shape(() => { g.beginPath(); g.moveTo(fx - 92, -170); g.quadraticCurveTo(fx - 110, -40, fx - 80, c.head === 'crown' ? 20 : -70); g.lineTo(fx + 80, c.head === 'crown' ? 20 : -70); g.quadraticCurveTo(fx + 110, -40, fx + 92, -170); g.closePath(); }, c.hairC); }
    shape(() => ell(fx, -110, 86, 104), c.skin);
    if (c.tired) { g.strokeStyle = '#A97C5C'; g.lineWidth = 4; [[-150], [-160]].forEach(([y]) => { g.beginPath(); g.moveTo(fx - 36, y + 8); g.quadraticCurveTo(fx + 8, y, fx + 50, y + 8); g.stroke(); }); }
    // facial hair
    const BC = c.hairC;
    if (c.beard === 'short') shape(() => { g.beginPath(); g.moveTo(fx - 84, -125); g.quadraticCurveTo(fx - 92, -10, fx - 20, 18); g.quadraticCurveTo(fx + 10, 34, fx + 40, 18); g.quadraticCurveTo(fx + 98, -10, fx + 86, -125); g.quadraticCurveTo(fx + 72, -60, fx + 40, -50); g.quadraticCurveTo(fx, -40, fx - 40, -50); g.quadraticCurveTo(fx - 72, -60, fx - 84, -125); g.closePath(); }, BC);
    if (c.beard === 'long') shape(() => { g.beginPath(); g.moveTo(fx - 84, -120); g.quadraticCurveTo(fx - 90, 10, fx - 40, 90); g.lineTo(fx - 10, 150); g.lineTo(fx + 4, 100); g.lineTo(fx + 24, 150); g.lineTo(fx + 50, 90); g.quadraticCurveTo(fx + 98, 10, fx + 86, -120); g.quadraticCurveTo(fx + 72, -60, fx + 40, -50); g.quadraticCurveTo(fx, -40, fx - 40, -50); g.quadraticCurveTo(fx - 72, -60, fx - 84, -120); g.closePath(); }, BC);
    if (c.beard === 'stubble') shape(() => { g.beginPath(); g.moveTo(fx - 80, -100); g.quadraticCurveTo(fx - 80, -10, fx, 0); g.quadraticCurveTo(fx + 80, -10, fx + 82, -100); g.quadraticCurveTo(fx + 60, -50, fx + 30, -46); g.quadraticCurveTo(fx, -40, fx - 30, -46); g.quadraticCurveTo(fx - 60, -50, fx - 80, -100); g.closePath(); }, BC);
    // mouth
    const mo = st.mouth || 0, sm = st.smile ?? 0.4;
    if (st.shock) { shape(() => ell(fx + 4, -40, 26, 30 + 10 * mo), '#5A1E1E'); g.fillStyle = '#C9575A'; ell(fx + 4, -24, 16, 10); g.fill(); }
    else if (mo < 0.08) { g.strokeStyle = LINE; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath(); g.moveTo(fx - 28, -48 + (sm < 0 ? 6 : 0)); g.quadraticCurveTo(fx + 2, -48 + 22 * sm, fx + 32, -52 + (sm < 0 ? 6 : 0)); g.stroke(); if (st.grit) { shape(() => { g.beginPath(); g.roundRect(fx - 34, -62, 70, 26, 8); }, '#fff', 5); g.beginPath(); g.moveTo(fx - 34, -49); g.lineTo(fx + 36, -49); g.stroke(); } }
    else { shape(() => { g.beginPath(); g.moveTo(fx - 32, -54); g.quadraticCurveTo(fx, -54 + 10 * sm, fx + 34, -56); g.quadraticCurveTo(fx + 2, -50 + 70 * mo, fx - 32, -54); g.closePath(); }, '#5A1E1E'); g.save(); g.clip(); g.fillStyle = '#fff'; g.fillRect(fx - 40, -64, 80, 16); g.fillStyle = '#C9575A'; ell(fx + 2, -50 + 55 * mo, 22, 14); g.fill(); g.restore(); }
    if (c.beard !== 'stubble') shape(() => { g.beginPath(); g.moveTo(fx + 2, -70); g.quadraticCurveTo(fx - 30, -80, fx - (c.beard === 'mustache' ? 66 : 52), -52); g.quadraticCurveTo(fx - 26, -66, fx + 2, -60); g.quadraticCurveTo(fx + 30, -66, fx + (c.beard === 'mustache' ? 70 : 56), -54); g.quadraticCurveTo(fx + 34, -82, fx + 2, -70); g.closePath(); }, BC);
    g.strokeStyle = LINE; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); g.moveTo(fx + 18 * (st.face ?? 1), -126); g.quadraticCurveTo(fx + 40 * (st.face ?? 1), -95, fx + 14 * (st.face ?? 1), -86); g.stroke();
    // eyes
    const lk = st.look || [0.3, 0];
    [[fx - 30, 1], [fx + 40, 0.92]].forEach(([ex, s], i) => {
      g.save(); g.translate(ex, -128);
      if (st.squeeze) { g.strokeStyle = LINE; g.lineWidth = 7; g.beginPath(); const d = i ? -1 : 1; g.moveTo(-18, -12); g.lineTo(14 * d - (d < 0 ? -2 : 0), 0); g.lineTo(-18 + (d < 0 ? 36 : 0), 12); g.stroke(); g.restore(); return; }
      const eo = (st.eyeOpen ?? 1) * (st.shock ? 1.35 : 1); g.scale(s, Math.max(0.08, st.blink ?? 1) * eo);
      shape(() => ell(0, 0, 24, 29), '#fff'); g.fillStyle = LINE; const pr = st.shock ? 7 : 12; ell(4 + lk[0] * 8, 2 + lk[1] * 9, pr, pr + 2); g.fill();
      if (st.sparkle) { g.fillStyle = '#fff'; ell(9 + lk[0] * 8, -4 + lk[1] * 9, 5, 5); g.fill(); }
      if (c.tired && !st.shock) { g.fillStyle = c.skin; g.fillRect(-28, -34, 56, 20); g.strokeStyle = LINE; g.lineWidth = 5; g.beginPath(); g.moveTo(-24, -14); g.lineTo(24, -14); g.stroke(); }
      g.restore(); });
    // headgear
    if (c.head === 'turban') {
      shape(() => ell(4, -274, 132, 86), '#F1E5CE'); g.strokeStyle = '#D8CDB8'; g.lineWidth = 7; for (let i = 0; i < 4; i++) { g.beginPath(); g.ellipse(4, -286 + i * 22, 120 - i * 6, 46, 0.12 * (i % 2 ? 1 : -1), 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); }
      shape(() => ell(4, -352, 52, 34), '#A23D35'); shape(() => ell(40, -300, 15, 18), '#D8AC53'); g.fillStyle = '#B23A36'; ell(40, -300, 7, 8); g.fill();
      g.save(); g.translate(46, -330); g.rotate(0.35 + Math.sin(t * 3) * 0.12 + (st.plume || 0)); shape(() => { g.beginPath(); g.moveTo(-6, 0); g.quadraticCurveTo(-30, -90, 10, -150); g.quadraticCurveTo(26, -80, 8, 0); g.closePath(); }, '#FBF8F0'); g.restore();
    } else if (c.head === 'crown') {
      g.save(); g.translate(fx * 0.3, 0); g.rotate(st.crownTilt || 0);
      shape(() => { g.beginPath(); g.moveTo(-84, -186); g.lineTo(-90, -250); g.quadraticCurveTo(0, -330, 90, -250); g.lineTo(84, -186); g.closePath(); }, '#D8AC53');
      shape(() => { g.beginPath(); g.rect(-92, -210, 184, 34); }, '#E5BE62');
      [['#B23A36', -55], ['#2F6FA0', 0], ['#B23A36', 55]].forEach(([col, x]) => { g.fillStyle = col; ell(x, -193, 10, 11); g.fill(); });
      shape(() => { g.beginPath(); g.rect(-7, -345, 14, 60); g.rect(-24, -328, 48, 14); }, '#D8AC53', 5);
      [-1, 1].forEach(s => { g.strokeStyle = '#D8AC53'; g.lineWidth = 5; g.beginPath(); g.moveTo(s * 86, -186); g.lineTo(s * 92, -130); g.stroke(); g.fillStyle = '#F1E5CE'; ell(s * 92, -126, 7, 7); g.fill(); });
      g.restore();
    } else if (c.head === 'helmet') {
      shape(() => { g.beginPath(); g.moveTo(-104, -170); g.quadraticCurveTo(-100, -320, 4, -322); g.quadraticCurveTo(108, -320, 112, -170); g.closePath(); }, '#8D8A86');
      shape(() => ell(4, -168, 122, 20), '#7A7773'); g.strokeStyle = '#6C6A66'; g.lineWidth = 6; g.beginPath(); g.moveTo(4, -320); g.lineTo(4, -186); g.stroke();
      g.fillStyle = '#B7B3AD'; ell(-40, -260, 14, 30, 0.3); g.fill();
    } else if (c.head === 'cap') {
      shape(() => { g.beginPath(); g.moveTo(-92, -170); g.quadraticCurveTo(-90, -290, 6, -292); g.quadraticCurveTo(100, -290, 102, -170); g.closePath(); }, '#EFE8D8');
      g.strokeStyle = '#D5CCB8'; g.lineWidth = 6; g.beginPath(); g.moveTo(-90, -196); g.quadraticCurveTo(6, -214, 100, -196); g.stroke();
    }
    // brows
    if (!st.squeeze) { const b = st.brow || 0, sg = st.smug || 0, an = st.angry || 0; g.strokeStyle = c.head === 'crown' ? '#5A4636' : c.hairC; g.lineWidth = 11; g.lineCap = 'round';
      g.beginPath(); g.moveTo(fx - 56, -170 - 14 * b + 10 * sg - 6 * an); g.quadraticCurveTo(fx - 32, -186 - 18 * b + 8 * sg, fx - 8, -176 - 10 * b + 14 * sg + 14 * an); g.stroke();
      g.beginPath(); g.moveTo(fx + 20, -178 - 14 * b - 10 * sg + 14 * an); g.quadraticCurveTo(fx + 44, -192 - 18 * b - 14 * sg, fx + 66, -172 - 10 * b - 6 * sg - 6 * an); g.stroke(); }
    if (st.sweat) { const k = (t * 1.6) % 1; [[fx + 100, -170], [fx - 100, -150]].forEach(([x, y], i) => drop(x + (i ? -1 : 1) * 30 * k, y + 60 * k * k, 16, 1 - k)); }
    g.restore();
  }
  function drop(x, y, r, al) { g.save(); g.globalAlpha = al; g.fillStyle = '#8FD3FF'; g.strokeStyle = LINE; g.lineWidth = 4; g.beginPath(); g.moveTo(x, y - r * 1.8); g.quadraticCurveTo(x + r * 1.1, y - r * 0.2, x, y + r); g.quadraticCurveTo(x - r * 1.1, y - r * 0.2, x, y - r * 1.8); g.fill(); g.stroke(); g.restore(); }

  // ---------- poses (hand targets; char-local) ----------
  const POSES = {
    rest: { R: [170, -260], L: [-170, -260] }, hips: { R: [160, -380], L: [-160, -380] }, hang: { R: [150, -230], L: [-150, -230], rb: 1, lb: -1 },
    chin: { R: [40, -560], L: [-160, -380] }, idea: { R: [330, -800], L: [-160, -380], rh: { finger: 1, dir: -Math.PI / 2 } },
    shrug: { R: [340, -500], L: [-340, -500], rb: 1, lb: -1, rh: { open: 1, dir: -0.5 }, lh: { open: 1, dir: Math.PI + 0.5 } },
    point: { R: [470, -640], L: [-160, -380], rh: { finger: 1, dir: -0.12 } }, pointUp: { R: [300, -820], L: [-160, -380], rh: { finger: 1, dir: -1.2 } },
    fists: { R: [200, -330], L: [-200, -330], rb: 1, lb: -1 }, headScratch: { R: [150, -880], L: [-160, -380], rb: -1 },
    cheeks: { R: [130, -700], L: [-100, -700], rb: 1, lb: -1, rh: { open: 1, dir: -1.6 }, lh: { open: 1, dir: -1.5 } },
    hold: { R: [35, -390], L: [-35, -390], rb: 1, lb: -1 }, // clasped
    pull: { R: [-300, -520], L: [-220, -480], rb: 1, lb: 1 }, // rope over shoulder, pulling left
    hammerUp: { R: [230, -820], L: [-160, -380], rh: { hammer: 1, dir: -0.4 } }, hammerDown: { R: [380, -380], L: [-160, -380], rh: { hammer: 1, dir: 1.2 } },
    spear: { R: [170, -260], L: [-200, -420], lb: -1, lh: { spear: 1, dir: -Math.PI / 2 } },
    wave: { R: [300, -820], L: [-170, -260], rh: { open: 1, dir: -1.4 } },
  };
  const lerp = (a, b, k) => a + (b - a) * k; const io = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  // keys: [[time, poseName], ...]
  function poseAt(keys, t, ovr = {}) { // pose i holds from keys[i][0]; blends in from the previous pose over 0.25 s
    let i = 0; while (i < keys.length - 1 && t >= keys[i + 1][0]) i++;
    const cur = keys[i], prev = keys[Math.max(0, i - 1)]; const k = i ? io(cl((t - cur[0]) / 0.25)) : 1;
    const A = { ...POSES[prev[1]], ...(ovr[prev[1]] || {}) }, B = { ...POSES[cur[1]], ...(ovr[cur[1]] || {}) }; const kk = k < 0.5 ? A : B;
    return { R: [lerp(A.R[0], B.R[0], k), lerp(A.R[1], B.R[1], k)], L: [lerp(A.L[0], B.L[0], k), lerp(A.L[1], B.L[1], k)], rh: kk.rh || {}, lh: kk.lh || {}, rb: kk.rb ?? -1, lb: kk.lb ?? 1 };
  }
  // draw a character. o: {x,y,s,flip,rot,st,pose,breath,t}
  function draw(name, o) {
    const c = CH[name]; const st = o.st || {}; const p = o.pose; const t = o.t;
    const RS = [108, -540], LS = [-108, -540];
    g.save(); g.translate(o.x, o.y); g.rotate(o.rot || 0); g.scale((o.flip ? -1 : 1) * o.s, o.s * (1 + 0.012 * Math.sin(t * 3.2 + (o.phase || 0))));
    const backArmFirst = p.lb === -1 && p.L[0] < -250; // shrug arms outside
    body(c, st); arm(c, LS, p.L, p.lb, p.lh); head(c, st, t); arm(c, RS, p.R, p.rb, p.rh);
    g.restore();
  }
  function walkLegs(t, speed = 2.4, stride = 70) { const ph = t * speed * Math.PI; return { L: [-50 + stride * Math.sin(ph), -Math.max(0, Math.cos(ph)) * 40], R: [50 - stride * Math.sin(ph), -Math.max(0, -Math.cos(ph)) * 40] }; }
  return { draw, poseAt, walkLegs, drop, CH };
})();
