"""PV01 «La Victoria y el día perdido» — Historical Ink Animatic V1 preview.
Scene map (07_SCENE_MAP/scene_map.md) -> project.json + subtitles + ambience/SFX mix.
    <studio .venv>/python build.py        (needs prep_assets.py run first)
"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent; P = HERE.parent
STUDIO = Path('D:/claude/unfolded-history-studio-v2'); sys.path.insert(0, str(STUDIO))
from engine.geomap import project as geo  # noqa: E402

LINES = json.loads((P / '02_VOICEOVER' / 'lines.json').read_text())
SCRIPT = [l.strip() for l in (P / '01_SCRIPT' / 'script.txt').read_text(encoding='utf-8').splitlines() if l.strip()]
T = [a for a, d in LINES] + [LINES[-1][0] + LINES[-1][1]]  # line start times + end
END = T[-1]
INK, PAPER, SEPIA, INDIGO, NIGHT = '#292929', '#E9E5DB', '#9B8064', '#596C87', '#303B4B'
SB, CH, PR = '../05_SCENE_BIBLE/', '../04_CHARACTER_BIBLE/', '../06_PROPS/'
BG = dict(sea=SB + 'ENV_SEA_01/master_background/ENV_SEA_01_EMPTY_v02.jpg', sea_fb=SB + 'ENV_SEA_01/camera_variants/ENV_SEA_01_FLASHBACK_v01.jpg',
          port=SB + 'ENV_PORT_01/master_background/ENV_PORT_01_EMPTY_v02.jpg', deck=SB + 'ENV_DECK_01/master_background/ENV_DECK_01_MASTER_WIDE_v01.jpg',
          deck_cu=SB + 'ENV_DECK_01/camera_variants/ENV_DECK_01_CU_SOFT_v01.jpg', sevilla=SB + 'ENV_SEVILLA_01/master_background/ENV_SEVILLA_01_MASTER_WIDE_v02.jpg',
          world=SB + 'ENV_MAP_01/ENV_MAP_01_WORLD_v01.png', log=PR + 'PROP_LOGBOOK_01_v01.jpg', days=PR + 'GFX_DAYS_01_v01.jpg', globe=PR + 'GFX_GLOBE_01_v01.jpg')
ELCANO, ELCANO_CU = CH + 'CHAR_MAIN_01/CHAR_MAIN_01_FULL_v02.png', CH + 'CHAR_MAIN_01/CHAR_MAIN_01_CU_v02.png'
SAILOR, SURV = CH + 'supporting/CHAR_SAILOR_A_FULL_v02.png', CH + 'crowd/CROWD_SURVIVORS_A_v02.png'
BLACK = PR + 'GFX_BLACK.png'
Image.new('RGB', (64, 36), '#000').save(P / '06_PROPS' / 'GFX_BLACK.png')
WORLD = json.loads((P / '05_SCENE_BIBLE' / 'ENV_MAP_01' / 'world.json').read_text(encoding='utf-8'))
GLOBE = json.loads((P / '06_PROPS' / 'globe_ring.json').read_text()); MARKS = json.loads((P / '06_PROPS' / 'logbook_marks.json').read_text())


def g(lon, lat):
    return list(geo(WORLD, lon, lat))


def txt(text, y=.13, size=.06, appear=.2, **k):
    return dict(text=text, x=k.pop('x', .5), y=y, size=size, font='sans', color=PAPER, stroke=INK, stroke_w=.04, box=k.pop('box', INK + 'd9'),
                appear=appear, fade=k.pop('fade', .4), **k)


def spr(img, x, ground, height, breathe=True, **k):
    L = dict(image=img, x=x, ground=ground, height=height, **k)
    if breathe:  # limited animation: only the chest/shoulders rise, the head rides along
        L['warps'] = [{"type": "breathe", "box": [0, .15, 1, .75], "amp": .006, "speed": 1.6, "feather": .3}]
    return L


def at(x, y, k, z0):
    return dict(zoom_start=z0, zoom=k, focus_x=min(1, max(0, (x - .5 / k) / (1 - 1 / k))), focus_y=min(1, max(0, (y - .5 / k) / (1 - 1 / k))))


WATER = lambda y0: {"type": "water", "box": [0, y0, 1, 1], "amp": .0045, "wavelength": .06, "speed": .8}
SAIL = {"type": "sway", "box": [.12, 0, .9, .45], "amp": .004, "speed": 1.1}

# route of the first circumnavigation, two pieces either side of the 180° meridian (approximate)
ROUTE_A = [g(*p) for p in [(-6.35, 36.78), (-15.5, 28), (-21, 12), (-30, 0), (-38, -12), (-43.2, -22.9), (-56, -35), (-67.7, -49.3), (-70.5, -52.8),
                           (-76, -48), (-82, -36), (-95, -26), (-120, -16), (-150, -6), (-179.5, 6)]]
ROUTE_B = [g(*p) for p in [(179.5, 8), (160, 12), (144.8, 13.4), (126, 10.5), (123.9, 10.3), (127.4, 0.7), (125, -9), (110, -24), (75, -38), (19, -36.5),
                           (9, -22), (-6, -5), (-23.5, 15), (-17, 28), (-6.35, 36.78)]]
CV = g(-23.5, 15.0)
mb = MARKS['miercoles_box']; cx, cy = (mb[0] + mb[2]) / 2, (mb[1] + mb[3]) / 2; rx, ry = (mb[2] - mb[0]) / 2 + .02, (mb[3] - mb[1]) / 2 + .03
CIRCLE = [[cx + rx * math.cos(a), cy + ry * math.sin(a)] for a in np.linspace(math.pi, 3 * math.pi + .3, 50)]

C1, C2, C3 = 10.90, 23.20, 34.20  # cuts inside long lines
SHIP = PR + 'PROP_SHIP_ICON_01_v01.png'
VICTORIA = PR + 'PROP_SHIP_VICTORIA_01_v02.png'
RIGS = {k: json.loads((P / '09_ANIMATION' / 'rigs' / f'{k}_rig.json').read_text(encoding='utf-8')) for k in ('CHAR_MAIN_01', 'CHAR_SAILOR_A')}


def sail(x0, x1, ground, height, rock=1.2, **k):
    """PROP_SHIP_VICTORIA_01 sailing: slides along the water, pitches about the waterline, rises and falls on the swell."""
    return dict(image=VICTORIA, height=height, path=[[x0, ground], [x1, ground]], move_ease=k.pop('ease', 'smooth'),
                warps=[{"type": "nod", "box": [0, 0, 1, 1], "x": .5, "y": .97, "angle": rock, "speed": .2, "feather": .02, "phase": k.pop('phase', 0)},
                       {"type": "bob", "box": [0, 0, 1, 1], "amp": .006, "speed": .27, "feather": .02}], **k)


def puppet(rig, anim, x0, x1, ground, height, **k):
    """Cut-out puppet from the approved art (09_ANIMATION/rigs): walks, idles, points."""
    return {"puppet": RIGS[rig], "anim": anim, "height": height, "path": [[x0, ground], [x1, ground]], "move_ease": k.pop('ease', 'linear'), **k}


SHIP_ASPECT = 1524 / 1218  # PROP_SHIP_VICTORIA_01 v02 (cropped)


def wake(x0, x1, ground, height, dur, k=1.0, until=None):
    """Ripples behind the moving ship + foam along its waterline (pair with sail())."""
    L = height * 1080 * SHIP_ASPECT / 1920
    path = [[x0, ground - .004], [x1, ground - .004]]
    return [{"type": "wake", "path": path, "dur": dur, "length": L, "strength": .8 * k, "bow": 1, "until": until},
            {"type": "wake", "path": path, "dur": dur, "length": L, "strength": k, "bow": 1, "hull": True, "front": True, "until": until}]


WALK_E = {"type": "walk", "steps": 1.5, "hip": 17, "knee": 24, "arm": 12, "bob": .01, "sway": 1.2}
WALK_S = {"type": "walk", "steps": 1.15, "hip": 13, "knee": 18, "arm": 4, "arm_f": .6, "bob": .012, "sway": 2.6}  # exhausted, limp arms
POINT_E = {"type": "point", "speed": .4, "ramp": .7}
IDLE = {"type": "idle", "speed": .35, "sway": 1.0, "nod": 1.5, "arm": 2}
SEAFRONT = lambda y0: {"type": "water", "box": [0, y0, 1, 1], "amp": .0045, "wavelength": .05, "speed": .9, "front": True}


# ---- character rigs (source-image fractions, measured on the v01/v02 art) --------------------
def crop_frac(img, box):
    """Source-image fractions -> fractions of the auto-cropped sprite (warps work on the sprite)."""
    im = Image.open(P / img.replace('../', '')); W, H = im.size; x0, y0, x1, y1 = im.getchannel('A').getbbox()
    f = lambda x, y: [(x * W - x0) / (x1 - x0), (y * H - y0) / (y1 - y0)]
    return f(*box[:2]) + f(*box[2:]) if len(box) == 4 else f(*box)


RIG = {  # eyes for blinking; head box + neck pivot for a slow head tilt
    ELCANO: dict(eyes=[[.545, .087, .028, .014], [.607, .087, .02, .014]], head=[.34, 0, .7, .17], neck=[.53, .165]),
    ELCANO_CU: dict(eyes=[[.268, .28, .05, .02], [.41, .273, .055, .02]], head=[.05, .1, .92, .48], neck=[.45, .47]),
    SAILOR: dict(eyes=[[.561, .092, .022, .019], [.619, .092, .018, .019]], head=[.3, 0, .74, .17], neck=[.52, .165]),
}


def actor(img, x, ground, height, tilt=1.6, seed=0, **k):
    """Limited animation on a one-piece character: breathing, a slow head tilt, eye blinks."""
    r = RIG[img]; hb = crop_frac(img, r['head']); nk = crop_frac(img, r['neck'])
    L = dict(image=img, x=x, ground=ground, height=height, **k)
    L['faces'] = [dict(eyes=r['eyes'], blink=True, seed=seed)]
    L['warps'] = [{"type": "breathe", "box": [0, .15, 1, .8], "amp": .005, "speed": .28, "feather": .3},
                  {"type": "nod", "box": [max(0, hb[0] - .05), 0, min(1, hb[2] + .05), min(1, hb[3] + .06)], "x": nk[0], "y": nk[1],
                   "angle": tilt, "speed": .16, "feather": .25, "phase": seed}]
    return L


def procession(x0, x1, ground, height):
    """CROWD_SURVIVORS_A walking: sprite slides (animatic walk), legs swing, candles flicker."""
    return dict(image=SURV, x=x0, ground=ground, height=height, path=[[x0, ground], [x1, ground]], move_ease='linear', bob=.003, bob_speed=6,
                warps=[{"type": "legs", "box": [0, .62, 1, 1], "amp": .012, "speed": .9, "spacing": .075},
                       {"type": "flame", "points": [[.185, .265], [.43, .27], [.685, .265], [.945, .28]], "size": .018}])


def ship_icon(path, appear, until, h=.05):
    return dict(image=SHIP, height=h, path=[[x, y + .018] for x, y in path], appear=appear, disappear=until, move_ease='smooth', flip=True)


def day(text, x, col, appear):
    return dict(text=text, x=x, y=.48, size=.14, font='serif_i', color=col, stroke=PAPER, stroke_w=.0, appear=appear, fade=.5, rise=.03)


SKY = lambda y1, sp=.004: {"type": "drift", "box": [0, 0, 1, y1], "speed": sp, "feather": .35, "pin": "top"}
ROCK = lambda box, px, py, ang=.8: [{"type": "nod", "box": box, "x": px, "y": py, "angle": ang, "speed": .22, "feather": .2},
                                    {"type": "bob", "box": box, "amp": .002, "speed": .3, "feather": .2}]
BIRDS = {"type": "birds", "count": 3, "y": [.08, .22], "speed": .035, "size": .008, "color": "#3a3a3a"}
ROLL = lambda a=.45: dict(roll=[a, 6.5])
DOOR = {"type": "glow", "x": .67, "y": .72, "r": .1, "color": "#E0B860", "strength": .38}
tick = lambda k, at, dr=.22: dict(line=MARKS['ticks'][k], color=INK, outline=INK, width=.004, draw=dr, appear=at, arrow=False)
dB = T[6] - C2 - 1.8; dG = T[10] - T[9] - .8

SC = [  # id, start, end, background, camera (+ dissolve / fade / roll), layers, fx, purpose
    ('SC01', T[0], T[1], BG['sea'], dict(zoom_start=1.0, zoom=1.05, focus_y=.6, fade_in=.6), [sail(.56, .62, .645, .17, rock=1.6, ease='linear'), txt('6 de septiembre de 1522', y=.22, size=.07, appear=.4, rise=.02)],
     [SKY(.6, .012), WATER(.64)] + wake(.56, .62, .645, .17, T[1] - T[0], .7), 'Hook: date, lone ship'),
    ('SC02', T[1], T[2], BG['port'], dict(zoom_start=1.08, zoom=1.08, focus_x=.15, focus_x_end=.5),
     [sail(-.12, .40, .84, .58, ease='linear'), txt('Sanlúcar de Barrameda', appear=.6, rise=.02)],
     [SKY(.26, .01), BIRDS, SEAFRONT(.8)] + wake(-.12, .40, .84, .58, T[2] - T[1]), 'Hook: arrival, establishing'),
    ('SC03', T[2], T[3], BG['port'], dict(zoom_start=1.0, zoom=1.05, focus_x=.4, focus_y=.7),
     [sail(.30, .42, .985, 1.1, rock=1.0, ease='linear'), txt('la nao Victoria', appear=.25, rise=.02)], [SKY(.26, .01), SEAFRONT(.93)] + wake(.30, .42, .985, 1.1, T[3] - T[2]), 'Hook: insert on the ship'),
    ('SC04', T[3], C1, BG['deck'], dict(zoom_start=1.02, zoom=1.06, **ROLL()),
     [puppet('CHAR_SAILOR_A', WALK_S, .2, .48, .99, .8), dict(counter=[0, 18], fmt='{} hombres', count=[.3, 1.4], x=.5, y=.13, size=.065, font='sans', color=PAPER, stroke=INK, stroke_w=.04, box=INK + 'd9', fade=.3)],
     [SAIL, {"type": "water", "box": [0, .36, 1, .47], "amp": .002, "wavelength": .05, "speed": .8}], 'Hook: who survived'),
    ('SC05', C1, T[4], BG['deck_cu'], dict(zoom_start=1.02, zoom=1.08, **ROLL(.3)), [actor(SAILOR, .5, 1.85, 1.95, tilt=1.2, seed=2)], [], 'Reaction close-up: exhaustion'),
    ('SC06', T[4], T[5], BG['sea_fb'], dict(zoom_start=1.06, zoom=1.0, dissolve=.7),
     [sail(.18 + .13 * k, .24 + .13 * k, .645 + .006 * (k % 2), .09 + .012 * (k % 3), rock=1.8, ease='linear', phase=k * .9, disappear=3.4, fade_out=.8) for k in (0, 1, 3, 4)] +
     [sail(.44, .50, .652, .13, rock=1.8, ease='linear', phase=2.0),
      txt('1519', x=.27, y=.2, size=.08, appear=.4, rise=.02), txt('5 naves · unos 240 hombres', x=.27, y=.33, size=.05, appear=1.1, rise=.02),
      txt('1522', x=.73, y=.2, size=.08, appear=3.0, box=NIGHT + 'ee', rise=.02), txt('1 nave · 18 hombres', x=.73, y=.33, size=.05, appear=3.6, box=NIGHT + 'ee', rise=.02)],
     [SKY(.6, .012), WATER(.64)] + sum([wake(.18 + .13 * k, .24 + .13 * k, .645 + .006 * (k % 2), .09 + .012 * (k % 3), T[5] - T[4], .5, until=3.0) for k in (0, 1, 3, 4)], []) + wake(.44, .50, .652, .13, T[5] - T[4], .6), 'Context: what was lost (flashback)'),
    ('SC07', T[5], C2, BG['deck'], dict(zoom_start=1.02, zoom=1.07, focus_x=.45, dissolve=.6, **ROLL()),
     [puppet('CHAR_MAIN_01', WALK_E, .14, .40, .99, .86, disappear=2.1), puppet('CHAR_MAIN_01', POINT_E, .40, .40, .99, .86, appear=2.1),
      txt('Juan Sebastián Elcano', x=.25, y=.12, size=.05, appear=.8, rise=.02), txt('retrato imaginado', x=.25, y=.2, size=.03, appear=1.2, rise=.015)],
     [SAIL, {"type": "water", "box": [0, .36, 1, .47], "amp": .002, "wavelength": .05, "speed": .8}], 'Introduce CHAR_MAIN_01'),
    ('SC08', C2, T[6], BG['world'], dict(zoom_start=1.0, zoom=1.04),
     [dict(line=ROUTE_A, color=INDIGO, outline=INK, width=.006, draw=1.8, arrow=False), dict(line=ROUTE_B, color=INDIGO, outline=INK, width=.006, draw=dB, appear=1.8, arrow=False),
      ship_icon(ROUTE_A, 0, 1.8), ship_icon(ROUTE_B, 1.8, 1.8 + dB + .01), txt('la primera vuelta al mundo', y=.1, appear=.3, rise=.02)], [], 'Map: the whole route'),
    ('SC09', T[6], T[7], BG['deck_cu'], dict(zoom_start=1.02, zoom=1.09, focus_y=.3, **ROLL(.3)), [actor(ELCANO_CU, .5, 1.12, 1.25, tilt=1.0, seed=4)], [], 'Close-up: something strange'),
    ('SC10', T[7], C3, BG['world'], at(CV[0], CV[1], 3.2, 2.0), [txt('islas de Cabo Verde · julio de 1522', appear=.4, rise=.02)],
     [{"type": "ping", "x": CV[0], "y": CV[1], "period": 1.4, "r": .035, "color": INDIGO, "appear": .9}], 'Map insert: where'),
    ('SC11', C3, T[8], BG['log'], dict(zoom_start=1.0, zoom=1.06, focus_x=.3), [tick(k, 1.0 + .45 * k) for k in range(4)], [], 'Insert: the logbook, Wednesday written'),
    ('SC12', T[8], 39.90, BG['log'], at(.22, .6, 1.6, 1.45), [tick(k, 0, .01) for k in range(4)] + [dict(line=CIRCLE, color=INDIGO, outline=INK, width=.005, draw=.9, arrow=False, appear=.2)], [], 'Insert: Wednesday'),
    ('SC13', 39.90, T[9], BG['days'], dict(zoom_start=1.0, zoom=1.04), [day('miércoles', .25, INDIGO, .05), day('jueves', .75, SEPIA, .75)], [], 'Graphic: Wednesday vs Thursday'),
    ('SC14', T[9], T[10], BG['globe'], dict(zoom_start=1.0, zoom=1.03),
     [dict(line=GLOBE['ring'], color=INDIGO, outline=INK, width=.008, draw=dG, appear=.8), ship_icon(GLOBE['ring'], .8, .8 + dG + .01, .06),
      txt('siempre hacia el oeste', y=.1, appear=.3, disappear=4.6, rise=.02), txt('un amanecer menos = un día menos', y=.1, appear=4.8, rise=.02)], [], 'Explain: chasing the sun'),
    ('SC15', T[10], 53.80, BG['sevilla'], dict(zoom_start=1.05, zoom=1.1, focus_x=.6, dissolve=.7),
     [procession(.06, .3, .97, .36), txt('Sevilla · 8 de septiembre de 1522', appear=.6, rise=.02)], [DOOR, BIRDS], 'Resolution: the procession'),
    ('SC16', 53.80, END, BG['sevilla'], dict(**at(.66, .62, 1.45, 1.2), fade_out=1.2), [procession(.16, .44, 1.0, .5)], [DOOR], 'Closing: into the church'),
]

scenes = []
for sid, a, b, bg, cam, layers, fx, purpose in SC:
    s = dict(id=sid, start=round(a, 4), end=round(b, 4), background=bg, layers=layers, **cam)
    if fx: s['fx'] = fx
    scenes.append(s)
for x, y in zip(scenes, scenes[1:]): assert abs(x['end'] - y['start']) < 1e-6, (x['id'], y['id'])

# subtitles: one cue per narration line, split long lines at a comma/colon near the middle
def srt_time(t):
    ms = round(t * 1000); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
cues = []
for (a, d), text in zip(LINES, SCRIPT):
    if len(text) > 70:
        cut = min((i for i, c in enumerate(text) if c in ',:' and i > 20), key=lambda i: abs(i - len(text) / 2))
        p1, p2 = text[:cut + 1], text[cut + 1:].strip(); m = a + d * len(p1) / len(text)
        cues += [(a, m, p1), (m, a + d, p2)]
    else:
        cues.append((a, a + d, text))
(P / '03_SRT' / 'subtitles.srt').write_text(''.join(f'{i + 1}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n\n' for i, (a, b, t) in enumerate(cues)), encoding='utf-8')

# audio: synthesized sea ambience (0 - Sevilla) + a few action SFX, then the engine mix
voice = P / '02_VOICEOVER' / 'voice.mp3'; amb = HERE / 'amb_sea.wav'; sfx_dir = '../../EP001_pilot_constantinopla_1min/audio/sfx/'
sea_end = T[10]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'anoisesrc=color=brown:amplitude=0.6:duration={END:.3f}:sample_rate=48000',
                '-af', f'lowpass=f=650,tremolo=f=0.13:d=0.7,volume=0.9,afade=t=in:d=1.2,afade=t=out:st={sea_end - 1.5:.3f}:d=1.5', str(amb)], check=True)
sfx = [dict(t=T[3] + .2, file=sfx_dir + 'creak.wav', db=-14), dict(t=T[5] + .3, file=sfx_dir + 'creak.wav', db=-16),
       dict(t=C2 + .05, file=sfx_dir + 'whoosh.wav', db=-18), dict(t=T[8] + .2, file=sfx_dir + 'tick.wav', db=-16),
       dict(t=T[10] + .3, file=sfx_dir + 'ding.wav', db=-17), dict(t=T[10] + 2.6, file=sfx_dir + 'ding.wav', db=-19)]
(HERE / 'sfx.json').write_text(json.dumps(sfx, indent=1))
subprocess.run([str(STUDIO / '.venv/Scripts/python.exe'), '-m', 'engine.mix', str(voice), '-o', str(HERE / 'mix.wav'), '--music', f'{amb}@0',
                '--music-db', '-26', '--sfx', str(HERE / 'sfx.json')], cwd=STUDIO, check=True)

proj = dict(width=1920, height=1080, fps=24, language='es', audio='mix.wav', lip='rms', subtitles='../03_SRT/subtitles.srt', caption_color=PAPER,
            grade={"type": "ink", "sat": .45, "contrast": 1.08, "lines": .25, "grain": .025, "vignette": .16}, scenes=scenes)
(HERE / 'project.json').write_text(json.dumps(proj, ensure_ascii=False, indent=1), encoding='utf-8')

# scene map document (kit 06 / templates/SCENE_MAP_TEMPLATE.md)
rows = ['# SCENE MAP — PV01_victoria_1522', '', '| Scene ID | Start | End | Narration | Purpose | Background | Camera |', '|---|---|---|---|---|---|---|']
for (sid, a, b, bg, cam, layers, fx, purpose) in SC:
    nar = ' / '.join(t for (la, ld), t in zip(LINES, SCRIPT) if la < b - .05 and la + ld > a + .05)
    rows.append(f"| {sid} | {a:.2f} | {b:.2f} | {nar} | {purpose} | {Path(bg).stem} | zoom {cam.get('zoom_start', 1)}→{cam.get('zoom', 1)} |")
(P / '07_SCENE_MAP' / 'scene_map.md').write_text('\n'.join(rows) + '\n', encoding='utf-8')
print(f'{len(scenes)} scenes, {END:.2f}s; hook shots in first 10 s: ' + ', '.join(s['id'] for s in scenes if s['start'] < 10))
