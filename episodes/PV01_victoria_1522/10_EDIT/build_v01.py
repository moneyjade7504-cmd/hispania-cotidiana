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
BG = dict(sea=SB + 'ENV_SEA_01/master_background/ENV_SEA_01_MASTER_WIDE_v01.jpg', sea_fb=SB + 'ENV_SEA_01/camera_variants/ENV_SEA_01_FLASHBACK_v01.jpg',
          port=SB + 'ENV_PORT_01/master_background/ENV_PORT_01_MASTER_WIDE_v01.jpg', deck=SB + 'ENV_DECK_01/master_background/ENV_DECK_01_MASTER_WIDE_v01.jpg',
          deck_cu=SB + 'ENV_DECK_01/camera_variants/ENV_DECK_01_CU_SOFT_v01.jpg', sevilla=SB + 'ENV_SEVILLA_01/master_background/ENV_SEVILLA_01_MASTER_WIDE_v02.jpg',
          world=SB + 'ENV_MAP_01/ENV_MAP_01_WORLD_v01.png', log=PR + 'PROP_LOGBOOK_01_v01.jpg', days=PR + 'GFX_DAYS_01_v01.jpg', globe=PR + 'GFX_GLOBE_01_v01.jpg')
ELCANO, ELCANO_CU = CH + 'CHAR_MAIN_01/CHAR_MAIN_01_FULL_v01.png', CH + 'CHAR_MAIN_01/CHAR_MAIN_01_CU_v01.png'
SAILOR, SURV = CH + 'supporting/CHAR_SAILOR_A_FULL_v01.png', CH + 'crowd/CROWD_SURVIVORS_A_v01.png'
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


WATER = lambda y0: {"type": "water", "box": [0, y0, 1, 1], "amp": .003, "wavelength": .06, "speed": .8}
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
SC = [  # id, start, end, background, camera, layers, fx, purpose
    ('SC01', T[0], T[1], BG['sea'], dict(zoom_start=1.0, zoom=1.04, focus_y=.6), [txt('6 de septiembre de 1522', y=.22, size=.07, appear=.3)], [WATER(.62)], 'Hook: date, lone ship'),
    ('SC02', T[1], T[2], BG['port'], dict(zoom_start=1.06, zoom=1.06, focus_x=.7, focus_x_end=.3), [txt('Sanlúcar de Barrameda', appear=.6)], [WATER(.62), SAIL], 'Hook: arrival, establishing'),
    ('SC03', T[2], T[3], BG['port'], at(.33, .45, 2.0, 1.8), [txt('la nao Victoria', appear=.25)], [WATER(.62)], 'Hook: insert on the ship'),
    ('SC04', T[3], C1, BG['deck'], dict(zoom_start=1.0, zoom=1.03),
     [spr(SAILOR, .5, .99, .8), dict(counter=[0, 18], fmt='{} hombres', count=[.3, 1.4], x=.5, y=.13, size=.065, font='sans', color=PAPER, stroke=INK, stroke_w=.04, box=INK + 'd9')],
     [SAIL], 'Hook: who survived'),
    ('SC05', C1, T[4], BG['deck_cu'], dict(zoom_start=1.0, zoom=1.05), [spr(SAILOR, .5, 1.85, 1.95)], [], 'Reaction close-up: exhaustion'),
    ('SC06', T[4], T[5], BG['sea_fb'], dict(zoom_start=1.04, zoom=1.0),
     [txt('1519', y=.2, size=.08, appear=.2), txt('5 naves · unos 240 hombres', y=.33, size=.055, appear=1.0),
      txt('1522', y=.55, size=.08, appear=3.0, box=NIGHT + 'ee'), txt('1 nave · 18 hombres', y=.68, size=.055, appear=3.6, box=NIGHT + 'ee')], [], 'Context: what was lost'),
    ('SC07', T[5], C2, BG['deck'], dict(zoom_start=1.0, zoom=1.04, focus_x=.45),
     [spr(ELCANO, .42, .99, .86), txt('Juan Sebastián Elcano', x=.72, y=.4, size=.05, appear=.6), txt('retrato imaginado', x=.72, y=.48, size=.03, appear=1.0)], [SAIL], 'Introduce CHAR_MAIN_01'),
    ('SC08', C2, T[6], BG['world'], dict(zoom_start=1.0, zoom=1.03),
     [dict(line=ROUTE_A, color=INDIGO, outline=INK, width=.006, draw=1.8, arrow=False), dict(line=ROUTE_B, color=INDIGO, outline=INK, width=.006, draw=1.8, appear=1.8),
      txt('la primera vuelta al mundo', y=.1, appear=.3)], [], 'Map: the whole route'),
    ('SC09', T[6], T[7], BG['deck_cu'], dict(zoom_start=1.0, zoom=1.07, focus_y=.3), [spr(ELCANO_CU, .5, 1.12, 1.25)], [], 'Close-up: something strange'),
    ('SC10', T[7], C3, BG['world'], at(CV[0], CV[1], 3.2, 2.0), [txt('islas de Cabo Verde · julio de 1522', appear=.4)], [], 'Map insert: where'),
    ('SC11', C3, T[8], BG['log'], dict(zoom_start=1.0, zoom=1.05, focus_x=.3), [], [], 'Insert: the logbook'),
    ('SC12', T[8], 39.90, BG['log'], at(.22, .6, 1.6, 1.45), [dict(line=CIRCLE, color=INDIGO, outline=INK, width=.005, draw=.9, arrow=False, appear=.2)], [], 'Insert: Wednesday'),
    ('SC13', 39.90, T[9], BG['days'], dict(zoom_start=1.0, zoom=1.04), [], [], 'Graphic: Wednesday vs Thursday'),
    ('SC14', T[9], T[10], BG['globe'], dict(zoom_start=1.0, zoom=1.03),
     [dict(line=GLOBE['ring'], color=INDIGO, outline=INK, width=.008, draw=4.0, appear=.8), txt('siempre hacia el oeste', y=.1, appear=.3, disappear=4.6),
      txt('un amanecer menos = un día menos', y=.1, appear=4.8)], [], 'Explain: chasing the sun'),
    ('SC15', T[10], 53.80, BG['sevilla'], dict(zoom_start=1.05, zoom=1.1, focus_x=.6),
     [dict(image=SURV, x=.2, ground=.97, height=.42, path=[[.08, .97], [.3, .97]], move_ease='linear', bob=.004, bob_speed=5),
      txt('Sevilla · 8 de septiembre de 1522', appear=.4)], [{"type": "glow", "x": .67, "y": .72, "r": .1, "color": "#E0B860", "strength": .35}], 'Resolution: the procession'),
    ('SC16', 53.80, END, BG['sevilla'], at(.66, .62, 1.45, 1.2),
     [dict(image=SURV, x=.3, ground=1.0, height=.62, path=[[.18, 1.0], [.42, 1.0]], move_ease='linear', bob=.004, bob_speed=5),
      dict(image=BLACK, full=True, appear=3.9, fade=1.0)], [{"type": "glow", "x": .67, "y": .72, "r": .1, "color": "#E0B860", "strength": .4}], 'Closing: into the church'),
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
