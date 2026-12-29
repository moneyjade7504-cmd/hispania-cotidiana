# sky with modelled clouds, farm wall order, audio15, build15 and QC scripts (run once inside 10_EDIT)
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8', newline='').write(s)
def patch(p, subs):
    s = rd(p)
    for a, b, *n in subs: n = n[0] if n else 1; assert s.count(a) == n, (p, a[:80], s.count(a)); s = s.replace(a, b)
    wr(p, s)


s = rd('tod.py'); i = s.index('    ccol = M["cloud"]; n = 9 if M.get("heavy") else 4\n'); j = s.index('    out = img.convert("RGBA"); out.alpha_composite(pen.result()); return out.convert("RGB")\n')
s = s[:i] + '    out = img.convert("RGBA"); out.alpha_composite(pen.result()); import light15; light15.clouds(out, mode, M, t, seed); return out.convert("RGB")\n' + s[j:].split('\n', 1)[1]; wr('tod.py', s)
wr('light15.py', rd('light15.py') + '''

# ------------------------------------------------------------------ clouds with a lit side and a shadowed belly
_C = {}
def _cloud(mode, M, i):
    k = (mode, i)
    if k in _C: return _C[k]
    r = random.Random(i * 31 + 7); hv = M.get("heavy"); w, h = (900, 300) if hv else (620, 250); im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); n = 15; base = h * .74
    for j in range(n): u = (j + .5) / n; e = math.sin(math.pi * u) ** .8; R = h * (.10 + .26 * e * r.uniform(.6, 1.1)); x = w * (.10 + .80 * u); d.ellipse((x - R * 1.15, base - R * 1.7 * (.5 + e * .5), x + R * 1.15, base + R * .35), fill=255)
    for j in range(7): x = w * r.uniform(.3, .7); R = h * r.uniform(.14, .24); y = base - h * r.uniform(.28, .46); d.ellipse((x - R * 1.2, y - R, x + R * 1.2, y + R), fill=255)
    d.rectangle((w * .16, base, w * .84, base + h * .06), fill=255); im = im.filter(ImageFilter.GaussianBlur(3)); A = np.asarray(im).astype(float) / 255; sx, sy, _, _ = SUN.get(mode, (.3, .1, 0, 0)); dx = -18 if sx < .5 else 18; sh_ = np.roll(np.roll(A, dx // 2, 1), -16, 0); sh2 = np.asarray(Image.fromarray((A * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(16))).astype(float) / 255
    Y = np.linspace(0, 1, h)[:, None]; c = np.array(M["cloud"], float); lit = np.clip(c * 1.10 + 14, 0, 255); dark = c * (.80 if not hv else .74) + np.array((6, 8, 20)); t_ = np.clip((Y - .22) / .60, 0, 1) * .75 + .35 * (1 - np.clip(sh2 * 1.1, 0, 1)) * 0; edge = np.clip(A - np.roll(np.roll(A, -dx // 2, 1), 12, 0), 0, 1); rgb = lit * (1 - t_)[..., None] + dark * t_[..., None]; rgb = rgb + (np.array((255, 252, 240)) - rgb) * (edge * .55)[..., None]
    o = np.dstack([np.broadcast_to(rgb, (h, w, 3)), A * (235 if hv else 214)]); _C[k] = Image.fromarray(np.clip(o, 0, 255).astype("uint8"), "RGBA"); return _C[k]
def clouds(out, mode, M, t, seed=4):
    r = random.Random(seed); hv = M.get("heavy"); n = 9 if hv else 6; dim_ = {"night": .55, "bluehour": .7}.get(mode, 1.0)
    for i in range(n):
        far = i < n // 2; k = r.uniform(.34, .55) if far else r.uniform(.75, 1.15); c = _cloud(mode, M, i % 5); y = r.uniform(250, 360) if far else r.uniform(20, 170); x = (r.uniform(0, W + 900) + t * (3 if far else 8)) % (W + 900) - 650; c = c.resize((int(c.width * k * (1.5 if hv else 1)), int(c.height * k)), Image.BILINEAR)
        if far or dim_ < 1: b = c.split(); c = Image.merge("RGBA", list(b[:3]) + [b[3].point(lambda v: int(v * (.62 if far else 1) * dim_))])
        bx, by = int(x), int(y); cx, cy = max(0, -bx), max(0, -by)
        if bx < W and cx < c.width: out.alpha_composite(c, (max(0, bx), max(0, by)), (cx, cy))
''')
s = rd('world15.py'); a = "    for i in range(60): pen.ellipse(-20 + i * 34, 640 + 8 * math.sin(i * .6), 22, 13, fill=sh((176, 168, 150), r.uniform(.85, 1.1)), outline=OUT, w=2)\n"; assert a in s
s = s.replace(a, ''); b = "    for x, z, rr in ((-13, 9, 3.2), (-21, 16, 2.8), (15, 12, 3.4)):\n"; assert b in s; s = s.replace(b, "    r = random.Random(3); [pen.ellipse(-20 + i * 34, 600 + 8 * math.sin(i * .6), 22, 13, fill=sh((176, 168, 150), r.uniform(.85, 1.1)), outline=OUT, w=2) for i in range(60)]\n" + b); wr('world15.py', s)
wr('audio15.py', '''# -*- coding: utf-8 -*-
"""EP015 mix = audio14 + wood on wood (the post), morning birds, coins, a river"""
import numpy as np
import audio8, audio12, audio14
from audio8 import SR
_movavg = audio14._movavg
audio8.SCORE.update({"P0": (92, "dorian", 0.8, 0.7, 0.8, 73.4), "P1": (86, "dorian", 0.5, 0.8, 0.6, 69.3), "P2": (80, "aeolian", 0.5, 0.6, 0.9, 65.4), "P3": (104, "dorian", 0.9, 0.6, 0.7, 73.4), "P4": (100, "phrygian", 0.9, 0.5, 0.8, 69.3),
                     "P5": (96, "phrygian", 0.8, 0.5, 0.9, 73.4), "P6": (94, "dorian", 0.7, 0.8, 0.6, 82.4), "P7": (70, "phrygian", 0.6, 0.4, 1.0, 65.4), "P8": (88, "dorian", 0.6, 0.8, 0.7, 73.4)})
_old = audio12.extra
def extra(kind, v):
    r = np.random.default_rng(int(v * 10) + 9); N = lambda d: (int(d * SR), np.arange(int(d * SR)) / SR)
    if kind == "poste":
        n, t = N(float(v)); y = np.zeros(n)
        for k in range(max(1, int(v / .48))): i = int((k * .48 + r.uniform(0, .08)) * SR); m = min(int(.2 * SR), n - i); tt = np.arange(max(m, 0)) / SR; f = r.uniform(210, 290); y[i:i + m] += (np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 2.7 * tt)) * np.exp(-tt * 34) * r.uniform(.6, 1) + .5 * r.normal(0, 1, len(tt)) * np.exp(-tt * 120)
        return y
    if kind == "pajaros":
        n, t = N(float(v)); y = np.zeros(n)
        for _ in range(int(v * 2.4)): i = int(r.uniform(0, .9) * n); d = r.uniform(.06, .16); m = min(int(d * SR), n - i); tt = np.arange(m) / SR; f0 = r.uniform(2400, 4200); y[i:i + m] += np.sin(2 * np.pi * (f0 * tt + r.uniform(-4000, 6000) * tt ** 2)) * np.sin(np.pi * tt / d) * r.uniform(.2, .5)
        return y * np.minimum(1, t * 2) * np.minimum(1, (float(v) - t) * 2)
    if kind == "monedas":
        n, t = N(.9); y = np.zeros(n)
        for k in range(int(v)): o = k * .14; tt = np.maximum(0, t - o); f = r.uniform(3200, 4600); y += (t >= o) * np.exp(-tt * 16) * (np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 1.52 * tt)) * .5
        return y
    if kind == "rio": n, t = N(float(v)); x = r.normal(0, 1, n); return (_movavg(x, 8) - _movavg(x, 60)) * 1.6 * (.7 + .3 * np.sin(2 * np.pi * .9 * t)) * np.minimum(1, t * 2) * np.minimum(1, (float(v) - t) * 2)
    return _old(kind, v)
audio12.extra = extra; audio12._NEW = audio12._NEW + ("poste", "pajaros", "monedas", "rio")
build = audio12.build
''')
wr('build15.py', '''# -*- coding: utf-8 -*-
"""assemble ep15.py = ep14 framework + dsl15 + shots15a/b/c"""
def rd(p): return open(p, encoding='utf-8').read()
e = rd('ep14.py'); d = rd('dsl14.py'); i = e.index(d) + len(d); b = rd('shots14b_src.py'); j = e.index(b) + len(b)
out = e[:i] + '\\n\\n' + rd('dsl15.py') + '\\n\\n' + '\\n\\n'.join(rd(f'shots15{c}_src.py') for c in 'abc') + '\\n' + e[j:]
a = '        img = PL.grade(img, {"day"'; assert out.count(a) == 1
out = out.replace(a, '        if mood == "plain": img = light15.wash(img, getattr(fn, "key", "day"), t)      # v15: the sun of the shot\\n' + a)
for a, b in (('EP014 «Campamento romano de noche»', 'EP015 «Legionario en cuatro meses»'), ('EP014_campamento_romano_v01', 'EP015_legionario_cuatro_meses_v01'), ('python ep14.py', 'python ep15.py'), ('ep14_{part}', 'ep15_{part}'), ('audio14', 'audio15')): out = out.replace(a, b)
open('ep15.py', 'w', encoding='utf-8').write(out); print('built')
''')
for f in ('qc', 'one', 'preview', 'qc_motion'): wr(f'{f}_15.py', rd(f'{f}_14.py').replace('ep14', 'ep15').replace('EP014', 'EP015').replace('audio14', 'audio15'))
wr('../12_QC/bad.py', rd('../12_QC/bad.py').replace('ep14', 'ep15'))
import json
T = {d['line']: d for d in json.load(open('../02_VOICEOVER/timings.json', encoding='utf-8'))['lines']}
P = [("P0", "Marco", 1, 26), ("P1", "El recluta", 27, 60), ("P2", "La marca y el juramento", 61, 81), ("P3", "Marchar", 82, 108), ("P4", "El poste", 109, 133), ("P5", "De punta", 134, 150), ("P6", "La pala", 151, 167), ("P7", "Disciplina y premios", 168, 190), ("P8", "La trampa y el cierre", 191, 227)]
json.dump([dict(id=i, title=t, lines=[a, b], start=T[a]['start'], end=T[b]['end']) for i, t, a, b in P], open('../02_VOICEOVER/parts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('ok')
