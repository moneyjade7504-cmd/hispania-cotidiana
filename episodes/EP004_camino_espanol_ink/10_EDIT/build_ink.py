"""EP004 «El Camino Español» — full episode in the Historical Ink Animatic V1 standard, code-first.

Starts from the code-drawn EP004 build (../../EP004_camino_espanol/build/full/project_full.json: 155 shots,
painted backgrounds, vector puppets, maps) and restyles it to the kit:
  * hook rebuilt as 4 distinct shots in the first 10 s
  * text: bold sans, Ink Black boxes / Warm Paper letters, no pop or rotation; stamps -> Night Blue Gray
  * route lines Dusty Indigo; nothing in the subtitle band
  * calm camera (no comic punches/shakes), dissolve into each part, fade in/out
  * 24 fps + whole-frame ink grade
AI shots (when approved) are swapped in by id via OVERRIDES below.
    <studio .venv>/python build_ink.py  ->  project.json
"""
import copy, json
from pathlib import Path

HERE = Path(__file__).resolve().parent; P = HERE.parent
SRC = Path('D:/claude/episodes/EP004_camino_espanol'); FULLDIR = SRC / 'build' / 'full'
FULL = json.loads((FULLDIR / 'project_full.json').read_text(encoding='utf-8'))
PTS = json.loads((SRC / 'maps' / 'points.json').read_text(encoding='utf-8'))['eur']
PARTS = json.loads((P / '02_VOICEOVER' / 'parts.json').read_text(encoding='utf-8'))

INK, PAPER, INDIGO, NIGHT = '#292929', '#E9E5DB', '#596C87', '#303B4B'
GRADE = {"type": "ink", "sat": .30, "contrast": 1.15, "lines": .45, "grain": .028, "vignette": .16}


def absp(p):
    """Paths in project_full are relative to build/full; make them absolute so this project can live anywhere."""
    if not isinstance(p, str):
        return p
    pre = 'paint:' if p.startswith('paint:') else ''
    q = p[len(pre):]
    return pre + (FULLDIR / q).resolve().as_posix()


def restyle(L):
    L = copy.deepcopy(L)
    if 'text' in L or 'counter' in L:
        stamp = 'rotate' in L
        for k in ('pop', 'rotate', 'wobble', 'squash'): L.pop(k, None)
        L.update(font='sans', color=PAPER, stroke=INK, stroke_w=.04, box=(NIGHT + 'ee') if stamp else (INK + 'd9'))
        L.setdefault('fade', .35); L.setdefault('rise', .015)
        if L.get('y', .5) > .8: L['y'] = .76  # keep the subtitle band clear
    if L.get('line'):
        L.update(color=INDIGO, outline=INK)
    for k in ('image',):
        if k in L: L[k] = absp(L[k])
    if 'frames' in L and isinstance(L['frames'], list) and L['frames'] and isinstance(L['frames'][0], str):
        L['frames'] = [absp(f) for f in L['frames']]
    if L.get('pop') and 'puppet' not in L and 'image' in L: L.pop('pop')  # no comic pop-ins
    return L


def at(p, k=1.6, z0=None):
    x, y = p; z0 = z0 or k * .9
    return dict(zoom_start=z0, zoom=k, focus_x=min(1, max(0, (x - .5 / k) / (1 - 1 / k))), focus_y=min(1, max(0, (y - .5 / k) / (1 - 1 / k))))


def T(text, y=.13, size=.065, **k):
    return restyle(dict(text=text, x=k.pop('x', .5), y=y, size=size, **k))


src = FULL['scenes']; by = {s['id']: s for s in src}
L1, L2 = by['L001'], by['L002']
march = [l for l in L1['layers'] if 'puppet' in l]
pike = next(l for l in L2['layers'] if 'puppet' in l)

# ---- hook: 4 distinct shots in the first 10 s ---------------------------------------------
hook = []
s = copy.deepcopy(L1); s.update(id='H1', start=0.0, end=2.60, zoom_start=1.0, zoom=1.03, fade_in=.6,
                                layers=[dict(l, height=l['height'] * .75, path=[[x, y + .02] for x, y in l['path']]) for l in march]); hook.append(s)
s = copy.deepcopy(L1); s.pop('fx', None); three = []
for i, l in enumerate(march[:3]):
    l = copy.deepcopy(l); x0 = .30 - i * .17; l.update(height=.62, path=[[x0, .99], [x0 + .22, .99]], t_off=.31 * i); three.append(l)
s.update(id='H2', start=2.60, end=5.93, zoom_start=1.0, zoom=1.04, layers=three + [T('«poner una pica en Flandes»', y=.13, appear=.25)]); hook.append(s)
s = copy.deepcopy(L2); cu = copy.deepcopy(pike); cu.update(height=1.45, path=[[.42, 1.55], [.42, 1.55]])
s.update(id='H3', start=5.93, end=7.60, zoom_start=1.0, zoom=1.05, layers=[cu]); hook.append(s)
s = dict(id='H4', start=7.60, end=10.11, background='../../maps/europa.png', layers=[T('¿de dónde viene la frase?', y=.13)], **at(PTS['pb'], 2.2, 1.6)); hook.append(s)

rest = [s for s in src if s['start'] >= 10.11 - 1e-6]
scenes = []
for s in hook + rest:
    s = copy.deepcopy(s)
    s['background'] = absp(s['background'])
    s['layers'] = [restyle(l) for l in s.get('layers', [])]
    for k in ('punch', 'shake'): s.pop(k, None)
    scenes.append(s)

# ---- part openings dissolve; the episode fades in and out -----------------------------------
starts = {round(p['start'], 2) for p in PARTS[1:]}
for s in scenes:
    if round(s['start'], 2) in starts: s['dissolve'] = .5
scenes[-1]['fade_out'] = 1.2

# ---- AI shots swapped in by scene id (filled after review) ----------------------------------
import sys; sys.path.insert(0, str(HERE))
import ai_shots
OVERRIDES = ai_shots.overrides({s['id']: s for s in scenes})
scenes = [OVERRIDES.get(s['id'], s) for s in scenes]

for a, b in zip(scenes, scenes[1:]): assert abs(a['end'] - b['start']) < 1e-4, (a['id'], b['id'])
proj = dict(width=1920, height=1080, fps=24, language='es', audio=absp(FULL['audio']), lip='rms',
            subtitles=(P / '03_SRT' / 'subtitles.srt').as_posix(), caption_color=PAPER, grade=GRADE, scenes=scenes)
(HERE / 'project.json').write_text(json.dumps(proj, ensure_ascii=False, indent=1), encoding='utf-8')
print(f"{len(scenes)} shots, {scenes[-1]['end']:.2f}s; dissolves at {sum(1 for s in scenes if s.get('dissolve'))} part openings")
