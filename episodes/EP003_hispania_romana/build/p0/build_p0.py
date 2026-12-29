"""Build project_p0.json, subs_p0.srt and sfx_p0.json for EP003 part P0 (0:00-0:55)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = '../../maps/'; G = '../../gfx/'
RED = '#a8322b'; BOX = '#2b201add'


def T(text, x=.5, y=.14, size=.085, **k):
    return dict(text=text, x=x, y=y, size=size, box=k.pop('box', BOX), color=k.pop('color', '#f5ecd2'), **k)


def full(img, **k):
    return dict(image=img, full=True, **k)


def line(pts, **k):
    return dict(line=pts, color=k.pop('color', RED), outline='#2b201a', width=k.pop('width', .009), draw=k.pop('draw', 1.4), **k)


LEG = {"vector": "defender", "palette": {"headgear": "montefortino", "prop": "scutum", "footwear": "caligae", "tunic": "#9a9890",
                                         "quilt": "#6f6d66", "trousers": "#dca27c", "belt": "#7a2a20", "boot": "#6b4a2f"}}


def legion(x, ground, h, phase, dx=.55):
    return {"puppet": LEG, "anim": {"type": "walk", "steps": 2.0, "hip": 22, "knee": 34, "arm": 16, "arm_f": .25},
            "height": h, "path": [[x, ground], [x + dx, ground]], "move_ease": "linear", "phase": phase}


S = []


def sc(i, a, b, bg, **k):
    S.append(dict(id=i, start=a, end=b, background=bg, **k))


sc('S001', 0, 2.45, M + 'galia.png', zoom_start=1.0, zoom=1.05, layers=[T('58 antes de Cristo', pop=True)])
mas = [.6367, .8632]
sc('S002', 2.45, 5.43, M + 'galia.png', zoom_start=1.05, zoom=1.08, layers=[T('58 antes de Cristo'),
   line([mas, [.60, .66], [.5828, .4821]], draw=1.2), line([mas, [.66, .62], [.6014, .4168]], draw=1.5, appear=.4),
   line([mas, [.55, .55], [.5142, .30], [.5609, .1158]], draw=1.8, appear=.8)])
sc('S003', 5.43, 8.75, M + 'galia.png', zoom_start=1.08, zoom=1.0, layers=[full(M + 'galia_roma.png', wipe='up', wipe_time=2.2),
   dict(counter=[58, 50], fmt='{} antes de Cristo', count=[0, 2.4], x=.5, y=.14, size=.085, box=BOX, color='#f5ecd2'),
   T('ROMANA', x=.5, y=.5, size=.13, appear=2.3, pop=True, box='#a8322bee', rotate=8)])
sc('S004', 8.75, 10.96, M + 'iberia_clean.png', zoom_start=1.15, zoom=1.0,
   layers=[T('H I S P A N I A', y=.5, size=.1, box=None, fade=.6, color='#2b201a', stroke='#f5ecd2')])
emp = [.7971, .2407]
sc('S005', 10.96, 15.12, M + 'iberia_clean.png', zoom_start=1.0, zoom=1.18, focus_x=.82, focus_y=.25, layers=[
   line([[.99, .30], [.88, .27], emp], draw=1.6, dash=[.02, .01]), T('218 antes de Cristo', x=.22, appear=.3, pop=True),
   dict(text='•', x=emp[0], y=emp[1] + .012, size=.09, color=RED, box=None, appear=1.7, pop=True, world=True)])


def st(n, a, dis=None):
    return full(M + f'hisp_st{n}.png', appear=a, fade=.45, **({'disappear': dis} if dis else {}))


sc('S006', 15.12, 19.19, M + 'iberia_clean.png', zoom_start=1.0, zoom=1.03, layers=[st(1, 0, 1.5), st(2, 1.0, 2.5), st(3, 2.0, 3.5), st(4, 3.0),
   dict(counter=[218, 19], fmt='{} antes de Cristo', count=[0, 3.7], x=.5, y=.12, size=.085, box=BOX, color='#f5ecd2')])
sc('S007', 19.19, 21.14, M + 'iberia_clean.png', zoom_start=1.03, zoom=1.07,
   layers=[st(4, 0), full(G + 'dark.png', fade=.3), T('≈ 200 AÑOS', y=.5, size=.15, pop=True, box='#a8322bee')])
back = [legion(-.5 + i * .09, .80, .19, (i + 1) % 3) for i in range(11)]
front = [legion(-.55 + i * .11, .87, .27, i % 3) for i in range(10)]
sc('S008', 21.14, 23.63, 'paint:../../paint/meseta_march.json', zoom_start=1.0, zoom=1.04,
   fx=[{"type": "motes", "box": [0, .6, 1, 1], "count": 20, "size": .003, "color": "#e8d9b0", "alpha": .4, "front": True}],
   layers=back + front + [T('+6 generaciones', x=.5, y=.13, size=.07, appear=.4, pop=True)])


def med(n, a, fade=.4):
    return full(M + f'med_{n}.png', appear=a, fade=fade)


sc('S009a', 23.63, 27.6, M + 'mediterraneo.png', zoom_start=1.0, zoom=1.04,
   layers=[med('italia', 0), med('cartago', .7), med('grecia', 1.6), med('egipto', 2.6)])
sc('S009b', 27.6, 31.93, M + 'mediterraneo.png', zoom_start=1.04, zoom=1.35, focus_x=0.0, focus_y=.45,
   layers=[med('italia', 0, 0), med('cartago', 0, 0), med('grecia', 0, 0), med('egipto', 0, 0), med('hispania', .2, 1.4)])
CAL = dict(image=G + 'calendar.png', x=.5, ground=.93, height=.76)


def cloth(**k):
    return dict(image=G + 'cloth.png', x=.5, ground=.955, height=.87, **k)


sc('S010a', 31.93, 35.3, G + 'bg_blur.png', zoom_start=1.0, zoom=1.05, layers=[dict(CAL, pop=True), cloth(pop=True, appear=.05)])
seg = [.5627, .3349]
sc('S010b', 35.3, 38.648, M + 'iberia_clean.png', zoom_start=1.0, zoom=1.25, focus_x=.56, focus_y=.33, layers=[full(M + 'celtiberos.png', fade=.5),
   dict(text='?', x=seg[0], y=seg[1], size=.12, color='#f5ecd2', box='#a8322bee', appear=1.0, pop=True, world=True),
   T('una ciudad celtíbera', y=.13, size=.055, appear=1.4, fade=.3)])
sc('S011', 38.648, 41.51, G + 'bg_blur.png', zoom_start=1.05, zoom=1.1,
   layers=[CAL, cloth(path=[[.5, .95], [.5, -.05]], appear=0, disappear=2.0, move_ease='smooth')])
sc('S012', 41.51, 44.9, G + 'bg_blur.png', zoom_start=1.1, zoom=1.0,
   layers=[CAL, cloth(path=[[.5, -.05], [.5, .95]], appear=1.2, disappear=3.4), T('Al final del vídeo', y=.12, size=.06, appear=1.8, pop=True)])
dark = full(G + 'dark.png')
sc('S013', 44.9, 47.21, M + 'iberia_clean.png', zoom_start=1.0, zoom=1.06, layers=[dark, T('¿POR QUÉ?', y=.5, size=.16, pop=True, box='#a8322bee')])


def seal(n, x, g, h, a=0, **k):
    return dict(image=G + f'seal_{n}.png', x=x, ground=g, height=h, appear=a, pop=True, **k)


sc('S014', 47.21, 49.4, M + 'iberia_clean.png', zoom_start=1.06, zoom=1.06,
   layers=[dark, dict(seal('I', .5, .72, .42), wobble=4, bob_speed=7), T('¿una sola razón?', y=.14, size=.06, appear=.3)])
xs = [.18, .34, .5, .66, .82]; ns = ['I', 'II', 'III', 'IV', 'V']
sc('S015', 49.4, 51.18, M + 'iberia_clean.png', zoom_start=1.06, zoom=1.0,
   layers=[dark] + [seal(n, x, .66, .26, i * .18) for i, (n, x) in enumerate(zip(ns, xs))] + [T('5 RAZONES', y=.16, size=.09, appear=1.0, pop=True)])
sc('S016', 51.18, 55.31, M + 'iberia_clean.png', zoom_start=1.0, zoom=1.0,
   layers=[dark] + [dict(image=G + f'seal_{n}.png', x=x, ground=.4, height=.16) for n, x in zip(ns[:4], [.14, .3, .7, .86])] +
   [dict(seal('V', .5, .78, .5, .1), warps=[{"type": "shake", "box": [0, 0, 1, 1], "amp": .008, "feather": .05}]),
    T('Roma contra Roma', y=.14, size=.07, appear=1.2, pop=True, box='#a8322bee')])

proj = {"width": 1920, "height": 1080, "fps": 25, "language": "es", "audio": "mix_p0.wav", "lip": "rms", "subtitles": "subs_p0.srt", "scenes": S}
(HERE / 'project_p0.json').write_text(json.dumps(proj, ensure_ascii=False, indent=1), encoding='utf-8')
sfx = [(2.45, 'whoosh'), (5.6, 'whoosh_hi'), (7.73, 'thud'), (8.75, 'whoosh'), (12.7, 'pop'), (19.19, 'ding'), (23.63, 'whoosh'),
       (31.93, 'pop'), (38.75, 'sting'), (44.9, 'whoosh'), (47.3, 'pop')] + [(49.4 + i * .18, 'pop') for i in range(5)] + [(51.3, 'boom')]
(HERE / 'sfx_p0.json').write_text(json.dumps([{"t": t, "file": f"../../../EP001_pilot_constantinopla_1min/audio/sfx/{n}.wav", "db": -9} for t, n in sfx], indent=1))


def sec(x):
    h, m, s = x.replace(',', '.').split(':'); return int(h) * 3600 + int(m) * 60 + float(s)


blocks = (HERE.parent / 'subtitles.srt').read_text(encoding='utf-8').strip().split('\n\n')
out = [b for b in blocks if sec(b.splitlines()[1].split('-->')[0].strip()) < 55.3]
(HERE / 'subs_p0.srt').write_text('\n\n'.join(out) + '\n', encoding='utf-8')
print(len(S), 'scenes', len(out), 'captions')
