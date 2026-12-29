"""AI-upgraded shots for EP004 ink. Each function takes the restyled code shot and returns it with the AI
background / characters swapped in; texts, counters, map lines, timing and camera intent are kept.
Used by build_ink.py (OVERRIDES)."""
import copy, json, math
from pathlib import Path
from PIL import Image

P = Path(__file__).resolve().parents[1]
CH, SB, PR, RG = '../04_CHARACTER_BIBLE/', '../05_SCENE_BIBLE/', '../06_PROPS/', P / '09_ANIMATION' / 'rigs'
BG = dict(palace=SB + 'ENV_PALACE_01/master_background/ENV_PALACE_01_MASTER_WIDE_v01.jpg',
          palace_cu=SB + 'ENV_PALACE_01/camera_variants/ENV_PALACE_01_CU_SOFT_v01.jpg',
          alps=SB + 'ENV_ALPS_PASS_01/master_background/ENV_ALPS_PASS_01_MASTER_WIDE_v01.jpg',
          alps_cu=SB + 'ENV_ALPS_PASS_01/camera_variants/ENV_ALPS_PASS_01_CU_SOFT_v01.jpg',
          church=SB + 'ENV_CHURCH_FL_01/master_background/ENV_CHURCH_FL_01_MASTER_WIDE_v01.jpg',
          brussels=SB + 'ENV_BRUSSELS_01/master_background/ENV_BRUSSELS_01_MASTER_WIDE_v01.jpg',
          camp=SB + 'ENV_CAMP_NIGHT_01/master_background/ENV_CAMP_NIGHT_01_MASTER_WIDE_v01.jpg',
          sea=SB + 'ENV_SEA_01/master_background/ENV_SEA_01_EMPTY_v02.jpg')
FELIPE, GRANVELA, ALBA_CU = CH + 'CHAR_RULER_01/CHAR_RULER_01_FULL_v02.png', CH + 'CHAR_ADVISOR_01/CHAR_ADVISOR_01_FULL_v02.png', CH + 'CHAR_MAIN_01/CHAR_MAIN_01_CU_v02.png'
HORSE, ICONO = PR + 'PROP_HORSE_ALBA_01_v02.png', CH + 'crowd/CROWD_ICONOCLASTS_A_v02.png'
SHIP_ES, SHIP_NL = PR + 'PROP_SHIP_VICTORIA_01_v02.png', PR + 'PROP_SHIP_DUTCH_01_v02.png'
ASPECT = {SHIP_ES: 1524 / 1218, SHIP_NL: 1124 / 1259}
RIGS = {k: json.loads((RG / f'{k}_rig.json').read_text(encoding='utf-8')) for k in ('CHAR_MAIN_01', 'CHAR_SOLDIER_A')}
INK, PAPER = '#292929', '#E9E5DB'

FACE = {  # eyes (blink), head box + neck pivot (slow head tilt), source-image fractions
    FELIPE: dict(eyes=[[.531, .096, .03, .012], [.588, .095, .025, .012]], head=[.38, 0, .63, .19], neck=[.527, .188]),
    GRANVELA: dict(eyes=[[.535, .106, .03, .012], [.592, .105, .025, .012]], head=[.33, 0, .65, .21], neck=[.543, .21]),
    ALBA_CU: dict(eyes=[[.544, .315, .025, .022], [.607, .315, .02, .022]], head=[.25, 0, .75, .6], neck=[.474, .585]),
}
WALK_ALBA = {"type": "walk", "steps": 1.4, "hip": 13, "knee": 20, "arm": 10, "bob": .01, "sway": 1.0}
WALK_SOLD = {"type": "walk", "steps": 1.6, "hip": 15, "knee": 22, "arm": 12, "bob": .01, "sway": 1.2}
IDLE = {"type": "idle", "speed": .35, "sway": 1.0, "nod": 1.5, "arm": 2}


def _crop_frac(img, box):
    im = Image.open((P / '10_EDIT' / img).resolve()); W, H = im.size; x0, y0, x1, y1 = im.getchannel('A').getbbox()
    f = lambda x, y: [(x * W - x0) / (x1 - x0), (y * H - y0) / (y1 - y0)]
    return f(*box[:2]) + f(*box[2:]) if len(box) == 4 else f(*box)


def actor(img, x, ground, height, tilt=1.4, seed=0, **k):
    """One-piece AI character: breathing, slow head tilt, eye blinks."""
    r = FACE[img]; hb = _crop_frac(img, r['head']); nk = _crop_frac(img, r['neck'])
    return dict(image=img, x=x, ground=ground, height=height, faces=[dict(eyes=r['eyes'], blink=True, seed=seed)],
                warps=[{"type": "breathe", "box": [0, .15, 1, .8], "amp": .005, "speed": .28, "feather": .3},
                       {"type": "nod", "box": [max(0, hb[0] - .05), 0, min(1, hb[2] + .05), min(1, hb[3] + .06)], "x": nk[0], "y": nk[1],
                        "angle": tilt, "speed": .16, "feather": .25, "phase": seed}], **k)


def puppet(rig, anim, x0, x1, ground, height, **k):
    return {"puppet": RIGS[rig], "anim": anim, "height": height, "path": [[x0, ground], [x1, ground]], "move_ease": k.pop('ease', 'linear'), **k}


def sprite_ship(img, path, height, flip=False, t_off=0.0, **k):
    return dict(image=img, height=height, path=path, move_ease='linear', flip=flip,
                warps=[{"type": "nod", "box": [0, 0, 1, 1], "x": .5, "y": .97, "angle": 1.4, "speed": .2, "feather": .02, "phase": t_off},
                       {"type": "bob", "box": [0, 0, 1, 1], "amp": .006, "speed": .27, "feather": .02, "phase": t_off}], **k)


def wake(img, path, height, dur, flip=False, k=1.0):
    L = height * 1080 * ASPECT[img] / 1920; pth = [[x, y - .004] for x, y in path]; bow = -1 if flip else 1
    return [{"type": "wake", "path": pth, "dur": dur, "length": L, "strength": .8 * k, "bow": bow},
            {"type": "wake", "path": pth, "dur": dur, "length": L, "strength": k, "bow": bow, "hull": True, "front": True}]


def keep(s):
    """Texts, counters, map lines and plain overlays of the original shot."""
    return [l for l in s['layers'] if 'text' in l or 'counter' in l or l.get('line') or (l.get('image') and l.get('full'))]


def T(text, x=.5, y=.13, size=.03, **k):
    return dict(text=text, x=x, y=y, size=size, font='sans', color=PAPER, stroke=INK, stroke_w=.04, box=INK + 'd9', fade=.35, rise=.015, **k)


def on(pts, s):
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; L = sum(seg) * min(max(s, 0), 1)
    for (a, b), d in zip(zip(pts, pts[1:]), seg):
        if L <= d: u = L / d; return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]
        L -= d
    return list(pts[-1])


TRACK = [[-.02, .885], [.1, .83], [.2, .78], [.3, .72], [.4, .66], [.5, .60], [.6, .55], [.7, .49], [.8, .42], [.87, .35]]  # Mont Cenis mule track (ENV_ALPS_PASS_01)


def climb(n, s0, ds, gap=.06, h0=.27, h1=.12):
    """Column of pikemen climbing the track with perspective (smaller higher up)."""
    hh = lambda s: h0 * (1 - s) + h1 * s; out = []
    for i in range(n):
        a, b = max(0, s0 - i * gap), max(0, s0 - i * gap) + ds
        out.append(dict(puppet(RIGS and 'CHAR_SOLDIER_A', WALK_SOLD, 0, 0, 0, hh(a), t_off=.37 * i), path=[on(TRACK, a), on(TRACK, b)], scale_end=hh(b) / hh(a)))
    return out


# ---------------------------------------------------------------------------------------------
def palace(s, chars, extra=(), cam=None):
    s = copy.deepcopy(s); s['background'] = BG['palace']; s['layers'] = list(chars) + keep(s) + list(extra)
    s.update(cam or dict(zoom_start=1.0, zoom=1.04)); s.pop('focus_x', None) if not cam else None; return s


def alps(s, layers, keep_fx=True, bg='alps', cam=None):
    s = copy.deepcopy(s); s['background'] = BG[bg]; s['layers'] = list(layers) + keep(s)
    if not keep_fx: s.pop('fx', None)
    s.update(cam or dict(zoom_start=1.0, zoom=1.04)); return s


def ships(s, bg=None):
    s = copy.deepcopy(s); dur = s['end'] - s['start']; fx = list(s.get('fx', [])); out = []
    if bg: s['background'] = BG[bg]
    for l in s['layers']:
        if 'puppet' in l and l['puppet'].get('vector') == 'ship':
            pal = l['puppet'].get('palette', {}); img = SHIP_NL if pal.get('sail_band') == '#e07a20' else SHIP_ES
            h = l['height'] * (1.25 if img == SHIP_ES else 1.35); flip = bool(l.get('flip'))
            out.append(sprite_ship(img, l['path'], h, flip, l.get('t_off', 0), **({k: l[k] for k in ('appear', 'disappear') if k in l})))
            fx += wake(img, l['path'], h, dur, flip, .8)
        else:
            out.append(l)
    s['layers'] = out; s['fx'] = fx; return s


def overrides(by):
    O = {}
    O['H3'] = dict(copy.deepcopy(by['H3']), layers=[puppet('CHAR_SOLDIER_A', IDLE, .45, .45, 1.62, 1.55)])
    O['L013'] = palace(by['L013'], [actor(FELIPE, .5, .99, .86, seed=1)], [T('retrato imaginado', x=.25, y=.19)])
    O['L019'] = palace(by['L019'], [actor(FELIPE, .45, .99, .86, seed=2)], cam=dict(zoom_start=1.0, zoom=1.09, focus_y=.25))
    O['L020'] = palace(by['L020'], [actor(FELIPE, .3, .99, .84, seed=3), puppet('CHAR_MAIN_01', IDLE, .68, .68, .99, .88, flip=True)],
                       [T('retrato imaginado', x=.73, y=.19)])
    O['L034'] = palace(by['L034'], [actor(GRANVELA, .3, .99, .86, seed=4), actor(FELIPE, .73, .99, .84, seed=5, flip=True)])
    O['L040'] = palace(by['L040'], [actor(FELIPE, .32, .99, .84, seed=6), puppet('CHAR_MAIN_01', IDLE, .68, .68, .99, .88, flip=True)])
    O['L088'] = palace(by['L088'], [actor(FELIPE, .55, .99, .86, seed=7)])
    O['L140'] = palace(by['L140'], [actor(FELIPE, .45, .99, .86, seed=8)], cam=dict(zoom_start=1.02, zoom=1.08, focus_y=.3))
    O['L017'] = dict(copy.deepcopy(by['L017']), background=BG['church'], zoom_start=1.0, zoom=1.04,
                     layers=[dict(image=ICONO, x=.4, ground=.98, height=.56, warps=[{"type": "bob", "box": [0, 0, 1, .45], "amp": .012, "speed": 1.3, "feather": .2}])] + keep(by['L017']))
    for sid, n, s0, ds in (('L004', 8, .62, .22), ('L058', 9, .66, .2), ('L059', 7, .55, .2), ('L080', 8, .62, .22), ('L174', 9, .66, .2), ('L184-185', 8, .62, .2)):
        if sid in by: O[sid] = alps(by[sid], climb(n, s0, ds))
    O['L060'] = alps(by['L060'], [puppet('CHAR_SOLDIER_A', IDLE, .45, .45, 1.5, 1.45)], bg='alps_cu')
    O['L061'] = alps(by['L061'], [dict(image=HORSE, height=.3, path=[[.06, .865], [.2, .795]], move_ease='linear', bob=.004, bob_speed=5)])
    O['L050'] = dict(copy.deepcopy(by['L050']), background=BG['alps_cu'], zoom_start=1.0, zoom=1.06, focus_y=.3,
                     layers=[actor(ALBA_CU, .48, 1.02, 1.0, tilt=1.0, seed=9)] + keep(by['L050']))
    b = copy.deepcopy(by['L070']); dur = b['end'] - b['start']
    O['L070'] = dict(b, background=BG['brussels'], zoom_start=1.0, zoom=1.04,
                     layers=[puppet('CHAR_SOLDIER_A', WALK_SOLD, -.42 + .09 * i, -.04 + .09 * i, .985, .36, t_off=.37 * i) for i in range(4)] +
                            [dict(image=HORSE, height=.5, path=[[-.05, .96], [.45, .96]], move_ease='linear', bob=.004, bob_speed=5)] + keep(by['L070']))
    for sid in ('L067', 'L106-107', 'L120', 'L127'):
        if sid in by: O[sid] = dict(copy.deepcopy(by[sid]), background=BG['camp'])
    for sid, bg in (('L015', 'sea'), ('L025-026', None), ('L028', 'sea'), ('L029', None), ('L039', 'sea'), ('L134', 'sea'), ('L141-142', None), ('L164', None)):
        if sid in by: O[sid] = ships(by[sid], bg)
    return O
