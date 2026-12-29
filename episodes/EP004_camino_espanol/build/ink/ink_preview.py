"""EP004 preview in the Historical Ink Animatic V1 standard (D:/claude/historical-ink-animatic-v1).

Takes the first part (P0, 0:00-1:01) of ../full/project_full.json and restyles it:
  * hook rebuilt as 4 distinct shots in the first 10 s (wide / medium / close-up / map insert)
  * text: bold sans, Ink Black boxes, Warm Paper letters, no pop/rotation; stamps -> Night Blue Gray
  * route lines in Dusty Indigo (the scene's one accent)
  * 24 fps, whole-frame "ink" grade (duotone + muted colour + charcoal lines + paper grain)
    python -I ink_preview.py   ->  project_ink_p0.json (+ p0_mix.wav)
"""
import copy, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; EP = HERE.parents[1]
FULL = json.loads((EP / 'build' / 'full' / 'project_full.json').read_text(encoding='utf-8'))
PTS = json.loads((EP / 'maps' / 'points.json').read_text(encoding='utf-8'))['eur']
END = 61.38  # end of L011 (channel title) = end of P0

INK, CHAR, PAPER, SEPIA, INDIGO, NIGHT = '#292929', '#505050', '#E9E5DB', '#9B8064', '#596C87', '#303B4B'
GRADE = {"type": "ink", "sat": .30, "contrast": 1.15, "lines": .45, "grain": .028, "vignette": .16}


def restyle(L):
    L = copy.deepcopy(L)
    if 'text' in L or 'counter' in L:
        stamp = 'rotate' in L
        for k in ('pop', 'rotate'): L.pop(k, None)
        L.update(font='sans', color=PAPER, stroke=INK, stroke_w=.04, box=(NIGHT + 'ee') if stamp else (INK + 'd9'))
        L.setdefault('fade', .35)
    if L.get('line'):
        L.update(color=INDIGO, outline=INK)
    return L


def at(p, k=1.6, z0=None):
    x, y = p; z0 = z0 or k * .9
    return dict(zoom_start=z0, zoom=k, focus_x=min(1, max(0, (x - .5 / k) / (1 - 1 / k))), focus_y=min(1, max(0, (y - .5 / k) / (1 - 1 / k))))


def T(text, y=.13, size=.065, **k):
    return restyle(dict(text=text, x=k.pop('x', .5), y=y, size=size, **k))


src = [s for s in FULL['scenes'] if s['start'] < END - 1e-6]
assert abs(src[-1]['end'] - END) < 1e-3, src[-1]['end']
by = {s['id']: s for s in src}
L1, L2 = by['L001'], by['L002']
march = [l for l in L1['layers'] if 'puppet' in l]
pike = next(l for l in L2['layers'] if 'puppet' in l)

hook = []
# SH1 wide establishing: the column small in the Flemish landscape, birds
s = copy.deepcopy(L1); s.update(id='H1', start=0.0, end=2.60, zoom_start=1.0, zoom=1.03, layers=[dict(l, height=l['height'] * .75, path=[[x, y + .02] for x, y in l['path']]) for l in march]); hook.append(s)
# SH2 medium: three pikemen pass close to camera, the saying appears
s = copy.deepcopy(L1); s.pop('fx', None)
three = []
for i, l in enumerate(march[:3]):
    l = copy.deepcopy(l); x0 = .30 - i * .17
    l.update(height=.62, path=[[x0, .99], [x0 + .22, .99]], t_off=.31 * i); three.append(l)
s.update(id='H2', start=2.60, end=5.93, zoom_start=1.0, zoom=1.04, layers=three + [T('«poner una pica en Flandes»', y=.13, appear=.25)]); hook.append(s)
# SH3 close-up: one pikeman, chest-up, thinking (no stamp, no gag)
s = copy.deepcopy(L2); cu = copy.deepcopy(pike); cu.update(height=1.45, path=[[.42, 1.55], [.42, 1.55]])
s.update(id='H3', start=5.93, end=7.60, zoom_start=1.0, zoom=1.05, layers=[cu]); hook.append(s)
# SH4 map insert: push to Flanders on the map of Europe
s = dict(id='H4', start=7.60, end=10.11, background='../../maps/europa.png', layers=[T('¿de dónde viene la frase?', y=.13)], **at(PTS['pb'], 2.2, 1.6)); hook.append(s)

rest = [s for s in src if s['start'] >= 10.11 - 1e-6]
scenes = hook + [dict(copy.deepcopy(s), layers=[restyle(l) for l in s.get('layers', [])]) for s in rest]
for s in scenes:
    for l in s.get('layers', []):  # keep the lower band free for subtitles
        if ('text' in l or 'counter' in l) and l.get('y', .5) > .8 and s['id'] == 'L010': l['y'] = .13
for s in scenes:  # calm camera: no comic beats in this standard
    s.pop('punch', None); s.pop('shake', None)

mix = HERE / 'p0_mix.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(EP / 'build' / 'full' / FULL['audio']), '-t', f'{END:.3f}',
                '-af', f'afade=t=out:st={END - .8:.3f}:d=0.8', '-c:a', 'pcm_s16le', str(mix)], check=True)
proj = dict(width=1920, height=1080, fps=24, language='es', audio=mix.name, lip='rms', subtitles='../subtitles.srt',
            caption_color=PAPER, grade=GRADE, scenes=scenes)
(HERE / 'project_ink_p0.json').write_text(json.dumps(proj, ensure_ascii=False, indent=1), encoding='utf-8')
print(f'{len(scenes)} scenes, 0-{END}s, hook shots: ' + ', '.join(f"{s['id']} {s['end'] - s['start']:.1f}s" for s in hook))
