# -*- coding: utf-8 -*-
"""assemble ep11.py = ep10 framework + dsl11 + shots11_src;  `python build11.py --engine` also patches the engine copies once"""
import json, sys
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)
def sub(s, a, b, n=1):
    assert s.count(a) == n, (a[:70], s.count(a)); return s.replace(a, b)

e = rd('ep10.py'); i = e.index('\n# =================================================================== P0 — gancho (1–29)'); j = e.index('SHOTS = S\n') + len('SHOTS = S\n')
out = e[:i] + '\n' + rd('dsl11.py') + '\n\n' + rd('shots11_src.py') + e[j:]
out = out.replace('EP010 «Rocroi 1643»', 'EP011 «La pica»').replace('EP010_rocroi_1643_v01', 'EP011_la_pica_v01').replace('ep10_{part}', 'ep11_{part}').replace('python ep9.py', 'python ep11.py')
out = sub(out, '    if mode == "list":', '''    bad = cast11.check(YEARS)
    if bad: print("COSTUME ERRORS:"); [print("  ", b) for b in bad]
    if mode == "check": print(len(SC), "shots;", "costume errors:", len(bad), "; shots under 0.7 s:", [(s["name"], round(s["D"], 2)) for s in SC if s["D"] < 0.7])
    elif mode == "list":''')
out = sub(out, 'img = scenery.enhance(img, t, mood, atm, seed)', 'img = scenery.enhance(img, t, ("warmin" if getattr(fn, "key", "") == "interior" else "warmout") if mood == "warm" else mood, atm, seed)')
out = sub(out, '        img = PL.grade(img, {"day"', '        if mood == "paper":   # v9: no dead stills: slow push on every paper shot\n            z = 1 + 0.045 * min(1.0, t / max(D, 0.1)); img = img.transform((W, H), Image.AFFINE, (1 / z, 0, W / 2 * (1 - 1 / z), 0, 1 / z, H / 2 * (1 - 1 / z)), Image.BICUBIC)\n        img = PL.grade(img, {"day"')
wr('ep11.py', out)

if '--engine' in sys.argv:
    q = rd('pica.py')
    q = sub(q, 'ACTS = {"guardia", "bote", "calar", "alto", "recibe"}', 'ACTS = {"guardia", "bote", "calar", "alto", "recibe", "descarga", "bayoneta"}')
    q = sub(q, '    k = hum.kw; h, d, g, a = hum.h, hum.d, hum.g, hum.act; x = hum.x;', '''    if hum.act in ("descarga", "bayoneta"): return _gunner(hum, pen, t, key)
    k = hum.kw; h, d, g, a = hum.h, hum.d, hum.g, hum.act; x = hum.x; mov = 0.0
    if k.get("path"): dx, dy, mov = _along(k["path"], t); x += dx; g += dy      # [(t, dx, dy)] relative to the actor's place
    if k.get("slide"): x += k["slide"]["x"] * _h(t, k["slide"]["a"], 0.7)
    if k.get("hit_at") is not None and t >= k["hit_at"]:                          # struck on the word: drops the pike, goes down
        dx, dy, _ = _along(k["path"], k["hit_at"]) if k.get("path") else (0, 0, 0); x1, g1 = hum.x + dx, hum.g + dy
        from acts import Hum
        yy = g1 + h * 0.02
        for c_, w_ in ((OUT, 0.02), (ren.WOOD, 0.011)): pen.line([(x1 - d * h * 0.3, yy), (x1 + d * h * 1.9, yy - h * 0.05)], c_, h * w_)
        return Hum(hum.who, x1, g1, h, d, "hit", at=0.0, t0=k["hit_at"]).draw(pen, t, D, key)
   ''')
    q = sub(q, '    f = (math.cos(math.radians(ang)), math.sin(math.radians(ang))); rx =', '''    if k.get("wobble"): ang += k["wobble"] * (math.sin(t * 3.1 + sd) + 0.5 * math.sin(t * 5.3)); lean += 3 * math.sin(t * 2.3)
    if mov > 1: ph = x / (h * 0.26) * math.pi / 2 + sd; legs = [(0.16 * math.sin(ph), 0.05 * max(0, math.cos(ph))), (-0.16 * math.sin(ph), 0.05 * max(0, -math.cos(ph)))]
    f = (math.cos(math.radians(ang)), math.sin(math.radians(ang))); rx =''')
    q += '''

def _along(pt, t):
    if t <= pt[0][0]: return pt[0][1], pt[0][2], 0.0
    for p, r in zip(pt, pt[1:]):
        if t <= r[0]: u = (t - p[0]) / max(1e-6, r[0] - p[0]); return lerp(p[1], r[1], u), lerp(p[2], r[2], u), abs(r[1] - p[1]) / max(1e-6, r[0] - p[0])
    return pt[-1][1], pt[-1][2], 0.0


def _gunner(hum, pen, t, key):
    """descarga: rank fire as at La Bicoca — aim, shoot at each time in `fires`, kneel to clear the line and reload, rise
    bayoneta: fusilier at rest; at `at` the piece comes down level, bayonet forward, like a short pike"""
    import actions3
    k = hum.kw; h, d, g, x = hum.h, hum.d, hum.g, hum.x; sd = k.get("seed", 0.3); P = pose(bob=breathe(t, h, sd), eyes=blink(t, sd), brow="focused")
    if hum.act == "bayoneta":
        e = _h(t, k.get("at", 0.5), 0.6); rear = (x + d * h * lerp(0.08, -0.10, e), g - h * lerp(0.50, 0.60, e)); ang = lerp(84, 3, e); lead = (rear[0] + d * math.cos(math.radians(ang)) * h * 0.30, rear[1] - math.sin(math.radians(ang)) * h * 0.30)
        P.update(lean=10 * e, legs=((-0.04 - 0.10 * e, 0), (0.05 + 0.12 * e, 0)), handN=rear, handF=lead, brow="angry" if e > 0.8 else "focused")
        o = civ(pen, hum.who, P, x, g, h, d, key=key or hum.key, shadow=True, view="side"); ren.fusil(pen, rear, ang, h, d, bayo=1.0); return o
    last = max([f for f in (k.get("fires") or []) if f <= t], default=None); s = None if last is None else t - last
    kn = 0.0 if s is None else _h(s, 0.35, 0.35) * (1 - _h(s, 2.6, 0.5)); rec = math.exp(-s * 8) if s is not None else 0.0; sy = 0.79 - 0.20 * kn
    P.update(lean=6 - rec * 12, hip=(0, 0.42 * kn), legs=((0.10, 0), (-0.10 - 0.12 * kn, 0)), tilt=8 * (1 - kn), handN=(x + d * h * lerp(0.06, 0.12, kn), g - h * lerp(sy - 0.07, 0.42, kn)), handF=(x + d * h * lerp(0.29, 0.20, kn), g - h * lerp(sy - 0.05, 0.62, kn)))
    o = civ(pen, hum.who, P, x, g, h, d, key=key or hum.key, shadow=True, view="side"); g_ = actions3._gun_from_hands(pen, o, h, d, t, musket=False)
    if s is not None and s < 0.5: ren.muzzle_blast(pen, g_["muzzle"], g_["f"], h * 1.1, s / 0.5)
    return o
'''
    wr('pica.py', q)
    c = rd('acts.py')
    c = sub(c, '        import actions2, actions3\n', '''        ti = self.kw.get("t_in")
        if ti is not None:   # v9: steps into the shot on the word that names him
            if t < ti: return dict(handN=(self.x, self.g), handF=(self.x, self.g), head=(self.x, self.g))
            kw = self.kw; self.kw = {a_: b_ for a_, b_ in kw.items() if a_ != "t_in"}
            try:
                if t >= ti + 0.3: return self.draw(pen, t, D, key)
                from ink import Pen
                p2 = Pen(); u = (t - ti) / 0.3; o = self.draw(p2, t, D, key); im = p2.img; im.putalpha(im.getchannel("A").point(lambda v: int(v * u))); pen.img.alpha_composite(im); return o
            finally: self.kw = kw
        import actions2, actions3
'''); wr('acts.py', c)
    u = rd('audio9.py'); u = sub(u, '        if k[0] == "file": return sfx_file(k[1])\n        return synth', '        if k[0] == "file": return sfx_file(k[1])\n        if k[0] == "gun": return gunshot(int(k[1]) + 3)\n        return synth')
    a = u.index('GUN_SHOTS = {'); b = u.index('}', a) + 1; wr('audio9.py', u[:a] + 'GUN_SHOTS = {}   # v9: shots are cued on words through gags ("sfx", t, "gun:n", gain)' + u[b:])
    f = rd('cast11.py'); wr('cast11.py', sub(f, '"lansquenete22": (1500, 1545)', '"lansquenete22": (1500, 1555)'))
    T = {l['line']: l for l in json.load(open('../02_VOICEOVER/timings.json', encoding='utf-8'))['lines']}
    B = [(1, 25, 'La Bicoca y qué es una pica'), (26, 32, 'El origen'), (33, 43, 'Seminara y Ceriñola'), (44, 55, 'De vuelta a La Bicoca'), (56, 75, 'Pica y arcabuz: los tercios'), (76, 83, 'Quién llevaba la pica'), (84, 97, 'Cómo se manejaba'),
         (98, 119, 'Cuatro razones y el idioma'), (120, 139, 'Rocroi, la bayoneta y cierre')]
    json.dump([dict(id=f'P{n}', title=s, lines=[a, b], start=T[a]['start'], end=T[b]['end']) for n, (a, b, s) in enumerate(B)], open('../02_VOICEOVER/parts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('built')
