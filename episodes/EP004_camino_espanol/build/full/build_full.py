"""Build the EP004 project «El Camino Español» from the shot list below + SFX cues.

One shot per narration line (short lines merged). Times come from build/timings.json, so the
picture always follows the real voice.
    python build_full.py   ->  project_full.json + sfx_full.json
"""
import json, math
from pathlib import Path

HERE = Path(__file__).resolve().parent; EP = HERE.parent.parent
TIM = json.loads((EP / 'build' / 'timings.json').read_text(encoding='utf-8'))
LINES = {l['line']: l for l in TIM['lines']}
PTS = json.loads((EP / 'maps' / 'points.json').read_text(encoding='utf-8')); PE, PC = PTS['eur'], PTS['cam']
M, G, PA = '../../maps/', '../../gfx/', '../../paint/'
RED, BOX, DARKBOX, BLUE = '#a8322b', '#2b201add', '#1a1512ee', '#2b4a8a'
EUR, CAMI = M + 'europa.png', M + 'camino.png'
B = {n: PA + n + '.png' for n in ('alpes', 'alpes_paso', 'saboya', 'condado', 'lorena', 'milan', 'bruselas', 'flandes', 'parada', 'noche', 'palacio', 'oficina',
                                 'iglesia', 'mar_tormenta', 'mar', 'valle', 'guerra', 'sendero')}
BL = {n: G + f'bg_{n}_blur.png' for n in ('alpes', 'palacio', 'condado', 'noche', 'lorena')}
SFX = '../../../EP001_pilot_constantinopla_1min/audio/sfx/'


# ---------- helpers ----------------------------------------------------------------------
def T(text, y=.12, size=.07, **k):
    return dict(text=text, x=k.pop('x', .5), y=y, size=size, box=k.pop('box', BOX), color=k.pop('color', '#f5ecd2'), **k)


def STAMP(text, y=.5, rot=-6, **k):
    return T(text, y=y, size=k.pop('size', .11), pop=True, box=k.pop('box', '#a8322bee'), rotate=rot, **k)


def CNT(a, b, fmt, y=.5, size=.13, t0=.2, t1=2.0, **k):
    return dict(counter=[a, b], fmt=fmt, sep='.', count=[t0, t1], x=k.pop('x', .5), y=y, size=size, box=k.pop('box', DARKBOX), color='#f5ecd2', **k)


def full(img, **k):
    return dict(image=img, full=True, **k)


def ov(name, **k):
    return full(M + name + '.png', **({'fade': .5} | k))


def line(pts, **k):
    return dict(line=pts, color=k.pop('color', RED), outline='#2b201a', width=k.pop('width', .007), draw=k.pop('draw', 1.6), **k)


def img(name, x=.5, g=.9, h=.6, **k):
    return dict(image=G + name, x=x, ground=g, height=h, pop=k.pop('pop', True), **k)


CAM = {'push': dict(zoom_start=1.0, zoom=1.07), 'pull': dict(zoom_start=1.08, zoom=1.0), 'panlr': dict(zoom_start=1.08, zoom=1.08, focus_x=0, focus_x_end=1),
       'panrl': dict(zoom_start=1.08, zoom=1.08, focus_x=1, focus_x_end=0), 'still': dict(zoom_start=1.0, zoom=1.02)}


def at(p, k=1.6, z0=None):
    """Camera pushing in on a map point (fraction coords) so it stays in view."""
    x, y = p
    z0 = z0 or k * .9
    return dict(zoom_start=z0, zoom=k, focus_x=min(1, max(0, (x - .5 / k) / (1 - 1 / k))), focus_y=min(1, max(0, (y - .5 / k) / (1 - 1 / k))))


DARK = full(G + 'dark.png')
SHOTS = []


def S(a, b, bg, cam='push', layers=(), fx=None, split=None, part=None):
    SHOTS.append(dict(a=a, b=b, bg=bg, cam=CAM[cam] if isinstance(cam, str) else cam, layers=list(layers), fx=fx, split=split, part=part))


# ---------- people -----------------------------------------------------------------------
def V(**pal):
    return {"vector": "defender", "palette": pal}


SOLD = dict(trousers='#d9b77a', boot='#5a3e28', belt='#5b3b25')
PIKE = [V(headgear='morion', prop='pike', armor=True, tunic=c, quilt=q, beard=i % 2 == 0, **SOLD) for i, (c, q) in
        enumerate((('#b8452f', '#9a3a28'), ('#c9a23a', '#a8842a'), ('#6b7a4a', '#55623a'), ('#8a3a5a', '#6e2e48')))]
ARQ = [V(headgear=h, prop='musket', tunic=c, quilt=q, felt='#3a3330', **SOLD) for h, c, q in (('felt', '#d8b45a', '#b8943a'), ('morion', '#a85a3a', '#8a462c'), ('felt', '#5a6a8a', '#46546e'))]
FLAG = V(headgear='morion', prop='flag', armor=True, tunic='#c0392b', quilt='#9a3a28', **SOLD)
ALBA_P = dict(headgear='felt', ruff=True, armor=True, beard=True, tunic='#222222', quilt='#333333', trousers='#222222', felt='#151515', plume='#e8e0d0', hair='#d8d0c0')
ALBA = V(prop='none', **ALBA_P)
FELIPE = V(outfit='robe', headgear='cap', prop='none', ruff=True, beard=True, tunic='#1d1d1f', quilt='#2a2a2e', felt='#111111', hair='#c9a46a')
GRANVELA = V(outfit='robe', headgear='cap', prop='scroll', ruff=False, beard=True, tunic='#a8262b', quilt='#8a1e22', felt='#a8262b', hair='#5a4636')
OFFI = [V(outfit='robe', headgear='cap', prop=p, ruff=True, beard=b, tunic=c, quilt=q, felt='#1a1a1a') for p, b, c, q in
        (('scroll', True, '#2a2a30', '#35353c'), ('book', False, '#3a2a22', '#4a362c'), ('scroll', False, '#24324a', '#2e3e5a'))]
SURVEY = V(headgear='felt', prop='scroll', tunic='#4e6b3e', quilt='#3e5832', trousers='#7a5a3a', felt='#5a4030', plume='#c8a24a')
PAINTER = V(headgear='cap', prop='book', tunic='#7a4a6a', quilt='#643c56', trousers='#4a3a3a', felt='#2a2030')
SAPPER = [V(headgear='cap', prop=p, tunic=c, quilt=q, trousers='#6b5a3a', felt='#4a3a2a') for p, c, q in (('pick', '#8a6a4a', '#74583c'), ('shovel', '#9a8a6a', '#807256'), ('hammer', '#7a5a3a', '#644a30'))]
WOMEN = [V(outfit='robe', headgear='kerchief', prop=p, apron=True, tunic=c, quilt=q, skin='#efc29a') for p, c, q in
         (('basket', '#6b7a9a', '#5b6a8a'), ('jug', '#9a5a4a', '#844a3c'), ('none', '#6a8a5a', '#5a784c'), ('bread', '#8a7a5a', '#766848'))]
SERV = [V(headgear='cap', prop=p, tunic=c, quilt=q, trousers='#6b5a3a', felt='#5a4a3a') for p, c, q in (('sack', '#a89a7a', '#928466'), ('sack', '#8a7a6a', '#766858'), ('none', '#b0a080', '#9a8c6c'))]
VILL = [V(headgear='cap', prop=p, tunic=c, quilt=q, trousers='#5a4a3a', felt='#3a3a3a', apron=a) for p, c, q, a in
        (('bread', '#c9b48a', '#b09a72', True), ('jug', '#8a9a6a', '#748458', False), ('basket', '#a87a5a', '#906648', True))]
NOBLE = [V(headgear='felt', prop='none', ruff=True, beard=True, tunic=c, quilt=q, trousers='#2a2a2a', felt='#1a1a1a', plume=pl) for c, q, pl in
         (('#4a2a5a', '#3a2048', '#e8e0d0'), ('#2a4a3a', '#203a2e', '#c8a24a'), ('#5a3a2a', '#462e20', '#a8322b'))]
CROWD = [V(headgear='cap', prop=p, tunic=c, quilt=q, trousers='#4a4a3a', felt='#2a2a2a') for p, c, q in (('hammer', '#7a6a5a', '#665848'), ('none', '#5a6a7a', '#4a5866'), ('hammer', '#8a5a4a', '#74483a'))]
SWISS = V(headgear='felt', prop='none', tunic='#d84a3a', quilt='#e8e0d0', trousers='#e0c040', felt='#2a2a2a', plume='#f0f0f0')
HIKER = [V(headgear='none', prop='none', tunic=c, quilt=c, trousers='#4a4a3a', boot='#3a3a3a', hair=hcol) for c, hcol in (('#3a6ea5', '#3b2a20'), ('#c0503a', '#8a6a40'))]
SICK = V(headgear='none', prop='none', tunic='#8a8a7a', quilt='#767666', trousers='#6a6a5a')
HORSE_ALBA = {"vector": "horse", "palette": {"coat": "#e8e0d0", "coat_sh": "#c8c0b0", "mane": "#b0a898", "rider": dict(ALBA_P)}}
HORSE_JIN = [{"vector": "horse", "palette": {"coat": c, "rider": dict(headgear='morion', armor=True, tunic=t, quilt=t, trousers='#d9b77a', beard=True)}} for c, t in
             (('#8a5a36', '#b8452f'), ('#5a4030', '#c9a23a'), ('#3a2c22', '#6b7a4a'))]
HORSE_MSG = {"vector": "horse", "palette": {"coat": "#6a4a30", "rider": dict(headgear='felt', tunic='#2a4a7a', quilt='#203a62', felt='#2a2a2a', plume='#e8e0d0')}}
MULE = {"vector": "horse", "palette": {"coat": "#7a6656", "coat_sh": "#5e4e40", "mane": "#2e2620", "pack": True, "rider": None}}
CART = {"vector": "cart", "palette": {"covered": True}}
CART2 = {"vector": "cart", "palette": {}}
SHIP = {"vector": "ship", "palette": {"sail_band": "#b3262b", "crew": 7, "helmet": "#9aa1a8"}}
SHIP_NL = {"vector": "ship", "palette": {"sail_band": "#e07a20", "hull": "#4a3a2a", "helmet": "#5a5a5a"}}


def walk(p, x0, x1, g, h, t=0.0, steps=1.8, **k):
    return {"puppet": p, "anim": {"type": "walk", "steps": steps, "hip": 22, "knee": 34, "arm": 16, "arm_f": .25}, "height": h,
            "path": [[x0, g], [x1, g]] if not isinstance(g, list) else [[x0, g[0]], [x1, g[1]]], "move_ease": "linear", "t_off": t,
            **({'flip': True} if x1 < x0 else {}), **k}


def act(p, x, g, h, kind, t=0.0, flip=False, **k):
    if kind not in ('idle', 'walk') and p.get('palette', {}).get('prop') == 'pike':
        p = V(**dict(p['palette'], prop='none'))  # sitting / gesturing soldiers lay the pike down
    an = dict(type=kind, **k.pop('anim', {}))
    return {"puppet": p, "anim": an, "height": h, "path": [[x, g], [x, g]], "t_off": t, **({'flip': True} if flip else {}), **k}


def ride(p, x0, x1, g, h, kind='trot', **k):
    an = {"type": kind, **k.pop('anim', {})}
    return {"puppet": p, "anim": an, "height": h, "path": [[x0, g], [x1, g]], "move_ease": "linear", **({'flip': True} if x1 < x0 else {}), **k}


def ship(p, x0, x1, g, h, t=0.0, **k):
    return {"puppet": p, "anim": {"type": "row", "speed": .55}, "height": h, "path": [[x0, g], [x1, g]], "move_ease": "linear", "t_off": t,
            **({'flip': True} if x1 < x0 else {}), **k}


def on(pts, s):
    """Point at fraction s along a polyline."""
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; L = sum(seg) * min(max(s, 0), 1)
    for (a, b), d in zip(zip(pts, pts[1:]), seg):
        if L <= d:
            u = L / d; return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]
        L -= d
    return list(pts[-1])


def tercio(n, g, h, x0=.1, dx=.5, gap=.075, mix='PPAPFPAP', t=0.0):
    """Marching column (pikes, arquebuses, the standard) moving right; front at x0+dx."""
    L = []
    for i in range(n):
        c = mix[i % len(mix)]; p = {'P': PIKE[i % 4], 'A': ARQ[i % 3], 'F': FLAG, 'W': WOMEN[i % 4], 'S': SERV[i % 3]}[c]
        gy = g + (.012 if i % 2 else 0); hh = h * (1 + (.04 if i % 2 else 0))
        f0 = x0 + gap * (n - 1) * .65  # front starts inside the frame so the column is visible at once
        L.append(walk(p, f0 - i * gap, f0 - i * gap + dx, gy, hh, t=.31 * i + t))
    return L


def climb(n, pts, h, s0=.1, ds=.35, gap=.06, mix='PPAPFP'):
    """Column climbing a slanted path (polyline pts)."""
    L = []
    for i in range(n):
        c = mix[i % len(mix)]; p = {'P': PIKE[i % 4], 'A': ARQ[i % 3], 'F': FLAG}[c]
        a, b = on(pts, s0 - i * gap), on(pts, s0 - i * gap + ds)
        L.append({"puppet": p, "anim": {"type": "walk", "steps": 1.3, "hip": 24, "knee": 36, "arm": 14, "arm_f": .25}, "height": h,
                  "path": [a, b], "move_ease": "linear", "t_off": .4 * i})
    return L


def train(g, h, x0=-.3, dx=.5, n=6):
    """The 'other half': women, servants, a pack mule and a cart."""
    L = [ride(CART, x0 - .05, x0 - .05 + dx, g + .02, h * 1.05, 'trot', anim={'amp': .35, 'speed': .8, 'wheel': .35}),
         ride(MULE, x0 + .27, x0 + .27 + dx, g + .01, h * .95, 'trot', anim={'amp': .35, 'speed': .8})]
    for i in range(n):
        p = (WOMEN + SERV)[i % 7]
        L.append(walk(p, x0 + .4 + i * .07, x0 + .4 + i * .07 + dx, g + (.015 if i % 2 else 0), h * (.95 if i % 3 else 1), t=.37 * i))
    return L


SNOW = {"type": "motes", "box": [0, 0, 1, 1], "count": 90, "size": .004, "color": "#ffffff", "alpha": .85, "front": True, "seed": 3}
DUST = {"type": "motes", "box": [0, .55, 1, 1], "count": 26, "size": .004, "color": "#cdb486", "alpha": .55, "front": True}
FIRE = lambda x, y: [{"type": "glow", "x": x, "y": y, "r": .12, "color": "#ff9a3a", "strength": .6},
                     {"type": "smoke", "points": [[x, y - .02]], "rate": 5, "size": .02, "rise": .25, "drift": .03, "color": "#5a5a5a", "alpha": .35, "life": 3},
                     {"type": "motes", "box": [x - .04, y - .12, x + .04, y], "count": 14, "size": .003, "color": "#ffb04a", "alpha": .9, "front": True}]
BIRDS = [{"type": "birds", "count": 5, "y": [.1, .24], "speed": .05, "size": .012, "color": "#2b201a"}]
PATH_PASO = [[-.05, 1.0], [.25, .88], [.5, .74], [.75, .6], [1.05, .45]]


def route_line(key, n=None, **k):
    pts = PE[key] if n is None else PE[key][:n]
    return line(pts, **k)


R_CAM = PC['route']

# =========================================================================================
# P0  0:00-1:01  gancho
S(1, 1, B['flandes'], 'pull', tercio(7, .92, .27, .0, .6) + [T('poner una pica en Flandes', y=.13, size=.07, pop=True)], fx=BIRDS)
S(2, 2, BL['condado'], 'still', [act(PIKE[0], .5, .95, .62, 'idle'), STAMP('?', y=.32, size=.16, rot=8, x=.72)])
S(3, 3, B['milan'], 'panlr', [walk(PIKE[1], .38, .62, .93, .42, steps=1.6), T('Italia → Flandes', y=.13, pop=True), T('hace más de 450 años', y=.24, size=.05, appear=2.5, fade=.4)])
S(4, 4, B['alpes_paso'], 'push', climb(8, PATH_PASO, .2, s0=.55, ds=.3), fx=[SNOW])
S(5, 5, B['lorena'], 'pull', [T('sin carreteras', y=.2, appear=.2, pop=True), T('sin mapas modernos', y=.34, appear=1.6, pop=True), T('sin cuarteles', y=.48, appear=3.0, pop=True),
                              walk(PIKE[2], .1, .45, .93, .3)])
S(6, 7, B['saboya'], 'push', tercio(9, .93, .25, .0, .55), fx=BIRDS)
S(8, 8, EUR, at(PE['condado'], 2.4, 2.1), [route_line('route', draw=4.0, width=.006), CNT(0, 1000, '{} km', y=.84, size=.08, t0=.5, t1=4.5), T('1567-1620', y=.12, pop=True)])
S(9, 9, B['flandes'], 'push', [DARK, T('EL CAMINO ESPAÑOL', y=.45, size=.11, pop=True, box='#a8322bee')] + tercio(6, .97, .2, .05, .4))
S(10, 10, CAMI, 'pull', [line(R_CAM, draw=3.0), T('¿por qué? · ¿cómo? · ¿cuánto? · ¿por qué se cerró?', y=.9, size=.045, appear=1.5, fade=.4)])
S(11, 11, BL['alpes'], 'pull', [T('HISPANIA COTIDIANA', y=.45, size=.11, pop=True, box=DARKBOX), T('el Camino Español · 1567-1620', y=.6, size=.05, appear=1.0, fade=.4)])

# P1  1:01-1:58  Europa 1566
S(12, 12, EUR, 'pull', [T('Europa, 1566', pop=True)])
S(13, 13, B['palacio'], 'push', [act(FELIPE, .5, .97, .72, 'idle'), T('Felipe II', y=.12, pop=True, x=.25)])
S(14, 14, EUR, at([.42, .5], 1.25, 1.0), [ov('ov_felipe', fade=1.0), line([PE['madrid'], [.0, .78]], color=RED, draw=1.2, appear=4.5, dash=[.02, .01]),
                                          T('→ las Américas', x=.12, y=.86, size=.045, appear=5.0, pop=True)])
S(15, 15, B['mar'], 'push', [ship(SHIP_NL, .05, .35, .7, .3), ship(SHIP_NL, .55, .8, .82, .38, t=.4), T('Países Bajos: ciudades ricas, puertos llenos', y=.12, size=.055, pop=True)], fx=BIRDS)
S(16, 16, EUR, at(PE['pb'], 2.4), [ov('ov_pb', fade=.6), STAMP('1566', y=.3, x=.68)])
S(17, 17, B['iglesia'], 'push', [act(CROWD[i % 3], .25 + .12 * i, .96, .32, 'hammer' if i % 2 == 0 else 'argue', t=.3 * i, flip=i > 2) for i in range(6)] +
  [T('verano de 1566', y=.12, pop=True)])
S(18, 18, B['flandes'], 'push', [act(NOBLE[i], .25 + .25 * i, .97, .55, 'argue', t=.5 * i, flip=i == 2, anim={'speed': .9 + .1 * i}) for i in range(3)] +
  [T('impuestos · gobierno desde Madrid', y=.12, size=.055, pop=True)])
S(19, 19, B['palacio'], 'push', [act(FELIPE, .5, .97, .72, 'point')])
S(20, 20, B['palacio'], 'still', [act(ALBA, .65, .97, .72, 'idle'), act(FELIPE, .3, .97, .72, 'gesture'), T('el duque de Alba', y=.12, x=.73, pop=True)], split=.45)
S(20, 20, B['milan'], 'pull', tercio(9, .93, .27, .05, .5) + [T('los tercios de Italia', y=.12, pop=True)], part=1)
S(21, 22, B['alpes'], 'still', tercio(9, 0.91, .25, .0, .6) + [DARK, T('¿Cómo llevarlos hasta allí?', y=.45, size=.09, pop=True, box='#a8322bee')])

# P2  1:58-3:37  mar o tierra
S(23, 24, EUR, at([.38, .45], 1.4, 1.2), [line(PE['sea'], color=BLUE, draw=4.5, dash=[.02, .01]), T('la ruta del mar', y=.12, pop=True)])
S(25, 26, B['mar_tormenta'], 'push', [ship(SHIP, .15, .55, .8, .42)], fx=[{"type": "water", "box": [0, .5, 1, 1], "amp": .006, "wavelength": .05, "speed": 1.6}])
S(27, 27, EUR, at(PE['canal'], 2.2), [ov('ov_francia', fade=.6), T('Francia · Inglaterra', y=.12, pop=True)])
S(28, 28, B['mar'], 'push', [ship(SHIP_NL, .95, .6, .74, .3), ship(SHIP_NL, 1.15, .8, .86, .4, t=.4), T('los rebeldes tenían barcos', y=.12, pop=True)])
S(29, 29, B['mar_tormenta'], 'pull', [ship(SHIP, .25, .5, .84, .42), STAMP('PELIGRO', y=.3, x=.7)], fx=[{"type": "water", "box": [0, .5, 1, 1], "amp": .008, "wavelength": .05, "speed": 2}])
S(30, 30, B['palacio'], 'push', [act(OFFI[0], .3, .97, .72, 'point'), act(OFFI[2], .7, .97, .72, 'gesture', flip=True), T('otra manera de mirar el mapa', y=.12, size=.055, pop=True)])
S(31, 31, EUR, at([.47, .7], 1.6), [line(PE['med'], color=BLUE, draw=3.5), T('Mediterráneo: mar seguro', y=.12, pop=True)])
S(32, 32, EUR, at(PE['condado'], 2.0, 1.6), [ov('ov_francia', fade=.5), line(PE['route'], draw=5.0), T('por tierra, sin pisar Francia', y=.12, pop=True, appear=1.0)])
S(33, 33, B['alpes'], 'push', [walk(SURVEY, .2, .55, .92, .35), T('¿se podía recorrer?', y=.13, pop=True)])
S(34, 34, B['palacio'], 'push', [act(GRANVELA, .32, .97, .72, 'gesture'), act(FELIPE, .72, .97, .72, 'idle', flip=True), T('el cardenal Granvela', y=.12, x=.27, pop=True),
                                  T('más de 1/3 más corta', y=.24, x=.27, size=.05, appear=6.0, pop=True)], split=.55)
S(34, 34, CAMI, at(PC['Mont Cenis'], 1.6, 1.4), [ov('ov_piamonte', fade=.4), ov('ov_saboya', fade=.4, appear=1.5), ov('ov_mont', fade=.4, appear=3.0), line(R_CAM[:8], draw=4)], part=1)
S(35, 35, B['milan'], 'push', [T('otoño de 1566', y=.12, pop=True)] + tercio(4, .93, .3, .2, .1))
S(36, 36, B['alpes'], 'pull', [STAMP('CERRADO', y=.45)], fx=[SNOW])
S(37, 38, B['milan'], 'push', tercio(8, .93, .28, .3, .9) + [T('los veteranos, al norte', y=.12, pop=True)])
S(39, 39, B['mar'], 'push', [ship(SHIP, .15, .6, .82, .42), T('reclutas nuevos desde España', y=.12, pop=True)])
S(40, 40, B['palacio'], 'still', [act(FELIPE, .32, .97, .72, 'gesture'), act(ALBA, .68, .97, .72, 'idle', flip=True), T('Aranjuez · abril de 1567', y=.12, pop=True)])
S(41, 41, EUR, at([.47, .7], 1.6), [ov('ov_aranjuez', fade=.4), line(PE['med'], color=BLUE, draw=3.5), CNT(0, 8000, '{} reclutas', y=.86, size=.07, t0=.6, t1=4.0)])
S(42, 42, B['milan'], 'push', [act(PIKE[i % 4], .15 + .12 * i, .93, .3, 'idle', t=.3 * i) for i in range(3)] +
  [act(SOLD_T, .65, .95, .4, 'point', flip=True) for SOLD_T in [PIKE[0]]] + [T('Italia: la escuela', y=.12, pop=True)] +
  tercio(4, .99, .22, -.3, .5))

# P3  3:37-4:38  preparativos y salida
S(43, 43, B['oficina'], 'push', [act(OFFI[0], .2, .97, .72, 'gesture'), T('primero, los especialistas', y=.12, pop=True)])
S(44, 44, B['alpes'], 'push', [act(SURVEY, .3, .93, .4, 'point'), act(PAINTER, .62, .94, .4, 'idle', flip=True), T('agrimensores y un pintor', y=.12, pop=True)])
S(45, 45, B['valle'], 'push', [act(OFFI[2], .55, .95, .45, 'point'), T('un ingeniero militar', y=.12, pop=True)])
S(46, 46, B['alpes_paso'], 'push', [act(SAPPER[i % 3], on(PATH_PASO, .15 + .12 * i)[0], on(PATH_PASO, .15 + .12 * i)[1], .2, 'dig' if i % 3 != 2 else 'hammer', t=.4 * i, flip=i % 2 == 1)
                                    for i in range(7)] + [CNT(0, 300, '{} zapadores', y=.12, size=.065, t0=.3, t1=3.5)])
S(47, 47, B['oficina'], 'push', [act(OFFI[1], .78, .97, .72, 'idle', flip=True), T('un mapa solo para esta marcha', y=.12, size=.055, pop=True)])
S(48, 48, B['milan'], 'push', [ride(HORSE_ALBA, .0, .45, .9, .42), T('Milán · junio de 1567', y=.12, pop=True)] + tercio(5, .97, .25, -.1, .45))
S(49, 49, B['milan'], 'panlr', tercio(12, .94, .27, .05, .9, gap=.07) + [CNT(0, 8600, '{} infantes', y=.12, size=.065, t0=.5, t1=4), T('Lombardía · Nápoles · Sicilia · Cerdeña', y=.24, size=.045, appear=4.2, fade=.4)],
  split=.7)
S(49, 49, B['lorena'], 'push', [ride(HORSE_JIN[i % 3], -.2 - .2 * i, .5 - .2 * i, .9 + .02 * (i % 2), .3, 'gallop') for i in range(4)] + [CNT(0, 1200, '{} jinetes', y=.12, size=.065, t0=.2, t1=2)], part=1)
S(50, 50, B['valle'], 'push', [act(ALBA, .3, .96, .56, 'point'), act(ARQ[1], .66, .96, .52, 'idle', flip=True), T('una novedad', y=.12, pop=True)])
S(51, 51, B['valle'], 'push', [act(ARQ[i % 3], .2 + .2 * i, .95, .45, 'idle', t=.3 * i) for i in range(4)] + [T('15 mosquetes por compañía', y=.12, pop=True)])
S(52, 52, B['lorena'], 'push', tercio(10, .93, .27, .1, .5, mix='PPPPPPPPPA') + [CNT(0, 10, 'más del {} %', y=.12, size=.065, t0=.5, t1=3), T('1571', y=.24, size=.05, appear=.5)])

# P4  4:38-6:18  la marcha de 1567
S(53, 53, B['condado'], 'push', tercio(5, .93, .26, .45, .3) + train(.95, .26, -.5, .45, 4) + [T('una ciudad entera', y=.12, pop=True)])
S(54, 54, B['lorena'], 'panlr', train(.93, .3, -.2, .8, 7))
S(55, 55, B['parada'], 'push', [act(OFFI[1], .3, .95, .5, 'gesture'), CNT(0, 16000, '{} bocas', y=.4, size=.08, t0=.5, t1=3.5, x=.68), CNT(0, 3000, '{} caballos', y=.55, size=.07, t0=3.5, t1=5.5, x=.68)])
S(56, 57, B['parada'], 'still', [act(VILL[i % 3], .2 + .2 * i, .93, .32, 'gesture', t=.3 * i, flip=i > 1) for i in range(4)] + [T('cada día', y=.15, pop=True), T('durante semanas', y=.28, pop=True, appear=1.0)])
S(58, 58, B['alpes_paso'], 'push', climb(9, PATH_PASO, .2, s0=.45, ds=.25) + [T('Mont Cenis · más de 2.000 m', y=.12, pop=True)], fx=[SNOW])
S(59, 59, B['alpes_paso'], 'pull', climb(7, PATH_PASO, .26, s0=.65, ds=.25, gap=.08) + [T('«cuatro leguas y media de muy mal camino»', y=.12, size=.05, pop=True)], fx=[SNOW])
S(60, 60, B['alpes'], 'still', [act(PIKE[0], .5, .95, .5, 'idle')], fx=[dict(SNOW, count=220, size=.006)])
S(61, 61, B['alpes'], 'push', [ride(HORSE_ALBA, .15, .55, .92, .5, 'trot', anim={'amp': .4, 'speed': .8}), T('casi 60 años · gota', y=.12, pop=True)], fx=[SNOW])
S(62, 62, CAMI, at(PC['Lanslebourg'], 1.5, 1.35), [line(R_CAM[3:6], draw=2), ov('ov_saboya', fade=.4), T('Lanslebourg · Saboya', y=.12, pop=True)])
S(63, 63, B['saboya'], 'push', [act(PIKE[i % 4], .15 + .1 * i, .93 + .02 * (i % 2), .26, 'sit' if i % 2 else 'idle', t=.4 * i) for i in range(7)] + [T('Chambéry · 3 días de descanso', y=.12, pop=True)])
S(64, 64, B['condado'], 'panlr', tercio(9, .93, .25, .0, .7))
S(65, 65, CAMI, at(PC['Besanzón'], 1.45, 1.3), [line(R_CAM[:11], draw=3), ov('ov_condado', fade=.4)])
S(66, 66, B['lorena'], 'push', tercio(14, .93, .24, .15, .7, gap=.06) + [T('una sola columna', y=.12, pop=True)])
S(67, 67, B['noche'], 'push', [act(PIKE[i % 4], .2 + .14 * i, .9 + .02 * (i % 2), .22, 'sit', t=.4 * i) for i in range(5)] + [T('al raso', y=.12, pop=True)], fx=FIRE(.5, .86))
S(68, 69, CAMI, at(PC['Nancy'], 1.6, 1.4), [line(R_CAM, draw=4.5), ov('ov_lorena', fade=.4), T('julio: Lorena · agosto: Países Bajos', y=.12, size=.055, pop=True)])
S(70, 70, B['bruselas'], 'push', [ride(HORSE_ALBA, -.1, .4, .9, .45, 'trot', anim={'amp': .45, 'speed': .9})] + tercio(4, .97, .26, -.25, .45) +
  [T('Bruselas · 22 de agosto de 1567', y=.12, pop=True)], fx=BIRDS)
S(71, 72, CAMI, 'pull', [line(R_CAM, draw=1.0), CNT(0, 8, '{} semanas', y=.4, size=.09, t0=.2, t1=1.8), CNT(0, 1000, '{} km a pie', y=.56, size=.08, t0=2.0, t1=3.6)])
S(73, 74, B['bruselas'], 'push', [act(PIKE[i % 4], .1 + .11 * i, .95, .28, 'idle', t=.3 * i) for i in range(8)] + [CNT(0, 10000, '{} soldados', y=.12, size=.065, t0=2.4, t1=5.5)])
S(75, 75, B['flandes'], 'panlr', tercio(16, .94, .2, .1, .9, gap=.055) + [CNT(0, 70000, '{} hombres', y=.12, size=.065, t0=1, t1=5), T('1568 · contra Orange', y=.24, size=.05, appear=2.0)])
S(76, 76, CAMI, 'push', [line(R_CAM, draw=2.5, width=.009), STAMP('NACE EL CAMINO', y=.5, appear=1.5, size=.08)])

# P5  6:18-7:33  tramo a tramo
S(77, 78, CAMI, 'pull', [line(R_CAM, draw=3), ov('ov_paradas', fade=.6, appear=1.5)])
S(79, 79, B['milan'], 'push', climb(6, [[-.05, .98], [.6, .86], [1.05, .8]], .26, s0=.35, ds=.3) + [T('1 · Piamonte', y=.12, pop=True)])
S(80, 80, B['alpes_paso'], 'push', climb(8, PATH_PASO, .22, s0=.55, ds=.2) + [T('2 · Mont Cenis', y=.12, pop=True)], fx=[dict(SNOW, count=140)])
S(81, 81, B['saboya'], 'push', tercio(7, .93, .25, .1, .5) + [T('3 · Saboya', y=.12, pop=True), T('aliado del rey', y=.24, size=.05, appear=1.5)])
S(82, 82, CAMI, at(PC['Besanzón'], 1.4, 1.25), [ov('ov_condado', fade=.4), T('4 · Franco Condado', y=.12, pop=True)])
S(83, 83, B['condado'], 'push', [act(VILL[0], .65, .93, .32, 'gesture', flip=True), act(PIKE[1], .4, .93, .32, 'idle'), act(PIKE[2], .28, .94, .32, 'cheer')] +
  [T('casi en casa', y=.12, pop=True)])
S(84, 84, B['lorena'], 'push', tercio(8, .93, .25, .1, .5) + [T('5 · Lorena', y=.12, pop=True), T('independiente, pero amiga', y=.24, size=.05, appear=1.5)])
S(85, 85, B['flandes'], 'push', tercio(8, .93, .25, .1, .5) + [T('6 · Luxemburgo y Flandes', y=.12, pop=True)])
S(86, 87, CAMI, at(PC['Besanzón'], 1.35, 1.2), [ov('ov_condado', fade=.4), STAMP('¿ESPAÑOL?', y=.3, x=.7), T('por herencia', y=.86, pop=True, appear=3.8)])
S(88, 88, B['palacio'], 'push', [act(FELIPE, .6, .97, .72, 'idle'), T('Borgoña → Carlos V → Felipe II', y=.12, size=.055, pop=True)])
S(89, 89, CAMI, at(PC['Besanzón'], 1.4, 1.2), [line(R_CAM, draw=2.5), ov('ov_condado', fade=.4), T('refugio a mitad de camino', y=.12, pop=True)])
S(90, 90, CAMI, 'pull', [ov('ov_aliados', fade=.6), T('su señor · sus leyes · su moneda', y=.12, size=.055, pop=True)])
S(91, 91, B['condado'], 'push', [act(OFFI[0], .35, .95, .5, 'gesture'), act(NOBLE[1], .65, .95, .5, 'idle', flip=True), T('cartas · permisos · paciencia', y=.12, size=.055, pop=True)])
S(92, 93, B['condado'], 'still', tercio(9, 0.93, .25, .0, .6) + [DARK, T('no era una carretera', y=.38, pop=True, box=DARKBOX), T('era una cadena de acuerdos', y=.54, size=.08, pop=True, appear=3.0, box='#a8322bee')])

# P6  7:33-8:42  ritmo y récords
S(94, 94, B['lorena'], 'push', tercio(9, .93, .25, .1, .5) + [CNT(0, 23, '{} km al día', y=.12, size=.07, t0=.3, t1=3)])
S(95, 95, B['condado'], 'panlr', tercio(8, .93, .25, .0, .7) + train(.95, .25, -.4, .5, 4), fx=[DUST])
S(96, 96, B['lorena'], 'push', [T('40 – 60 días', y=.4, size=.11, pop=True, box=DARKBOX)] + tercio(6, .95, .2, .2, .4))
S(97, 98, B['alpes'], 'push', [CNT(60, 32, '{} días', y=.12, size=.08, t0=1.2, t1=5), T('1578 · Figueroa · 5.000 hombres', y=.24, size=.05, appear=1.5)] + tercio(10, .91, .24, .2, .8, t=1), fx=[SNOW])
S(99, 99, B['alpes'], 'push', [T('febrero – marzo', y=.12, pop=True)] + tercio(6, .91, .26, .2, .5), fx=[dict(SNOW, count=200)])
S(100, 100, B['lorena'], 'still', [act(PIKE[3], .5, .95, .5, 'idle'), T('otras: 2 meses', y=.12, pop=True)])
S(101, 101, B['oficina'], 'push', [act(OFFI[1], .2, .97, .72, 'gesture'), T('registros muy precisos', y=.12, pop=True)])
S(102, 104, B['alpes'], 'still', tercio(9, 0.91, .25, .0, .6) + [DARK, T('1573 · Acuña · 42 días', y=.25, pop=True, box=DARKBOX), T('1578 · Figueroa · 32 días', y=.36, pop=True, appear=1.0, box=DARKBOX),
                                   T('1582 · 40 y 34 días', y=.47, pop=True, appear=5.4, box=DARKBOX), T('1587 y 1593 · otoño-invierno · 60 días', y=.58, size=.055, pop=True, appear=11.8, box='#2b4a8aee')])
S(105, 105, B['alpes'], 'push', [T('el calendario importaba', y=.12, pop=True)] + tercio(5, .91, .26, .1, .3), fx=[SNOW])

# P7  8:42-10:36  comer, dormir, pagar
S(106, 107, B['noche'], 'still', tercio(9, 0.92, .25, .0, .6) + [DARK, T('¿Cómo se daba de comer', y=.4, size=.08, pop=True, box='#a8322bee'), T('a una ciudad en movimiento?', y=.53, size=.08, pop=True, box='#a8322bee')])
S(108, 108, B['lorena'], 'push', [T('ni cuarteles ni almacenes', y=.12, pop=True), STAMP('X', y=.45, size=.15, x=.5)])
S(109, 110, B['condado'], 'push', [T('1 o 2 veces al año', y=.12, pop=True)] + tercio(7, .93, .25, .1, .6))
S(111, 111, B['parada'], 'push', [ride(HORSE_MSG, -.1, .5, .9, .4), act(OFFI[0], .75, .92, .32, 'point', flip=True), T('los puntos de parada', y=.12, pop=True)])
S(112, 112, B['parada'], 'push', [act(VILL[i % 3], .15 + .14 * i, .9 + .02 * (i % 2), .3, 'idle', t=.3 * i) for i in range(4)] +
  [ride(CART2, .55, .62, .93, .3, 'trot', anim={'amp': .2, 'speed': .5, 'wheel': .1}), T('pan · vino · carne · forraje', y=.12, pop=True)])
S(113, 113, B['saboya'], 'push', [act(VILL[0], .3, .94, .4, 'gesture'), walk(PIKE[0], .9, .55, .95, .4), T('Saboya: estaciones permanentes', y=.12, size=.055, pop=True)])
S(114, 114, B['oficina'], 'push', [act(OFFI[0], .2, .97, .72, 'gesture'), act(NOBLE[2], .8, .97, .72, 'idle', flip=True), T('proveedores privados', y=.12, pop=True)])
S(115, 115, B['parada'], 'push', [act(OFFI[2], .35, .93, .4, 'gesture'), act(VILL[1], .62, .93, .4, 'cheer', flip=True), STAMP('PAGADO', y=.3, x=.72)])
S(116, 116, B['parada'], 'push', [act(OFFI[0], .3, .93, .42, 'point'), act(VILL[2], .7, .93, .4, 'idle', flip=True), T('1567 · en dinero o en impuestos', y=.12, size=.055, pop=True)])
S(117, 117, B['oficina'], 'push', [img('folios.png', .5, .95, .55), CNT(0, 411, '{} folios', y=.12, size=.08, t0=.5, t1=3.5)])
S(118, 119, B['condado'], 'push', [act(NOBLE[0], .6, .94, .42, 'idle'), T('¿y dónde dormían?', y=.12, pop=True), T('oficiales: posadas', y=.24, size=.05, appear=1.6, pop=True)])
S(120, 120, B['noche'], 'push', [act(PIKE[i % 4], .15 + .14 * i, .92 + .02 * (i % 2), .23, 'sit' if i != 2 else 'hammer', t=.4 * i) for i in range(6)] + [T('la tropa: al raso', y=.12, pop=True)],
  fx=FIRE(.55, .88))
S(121, 121, B['parada'], 'push', [act(VILL[0], .65, .93, .42, 'idle', flip=True, anim={'speed': 1.5, 'sway': 2.5}), act(VILL[2], .8, .94, .4, 'idle', flip=True)] +
  tercio(4, .93, .3, -.1, .3) + [STAMP('miedo', y=.3, x=.7, size=.08)])
S(122, 122, B['parada'], 'push', [act(PIKE[0], .35, .93, .42, 'gesture'), act(VILL[0], .65, .93, .4, 'idle', flip=True), T('pagar · no entrar en casas · no salirse de la ruta', y=.12, size=.045, pop=True)])
S(123, 124, B['valle'], 'push', [walk(V(headgear='morion', prop='none', tunic='#b8452f', quilt='#9a3a28', **SOLD), -.1 - .08 * i, .6 - .08 * i, .93, .26, t=.3 * i)
                                for i in range(6)] + [act(SWISS, .85, .95, .4, 'point', flip=True), T('Suiza: desarmados', y=.12, pop=True, appear=4.0), T('grupos de 200 como máximo', y=.24, size=.05, appear=6.0)])
S(125, 126, B['lorena'], 'panlr', train(.93, .3, -.1, .8, 7) + [T('la otra mitad de la columna', y=.12, pop=True)])
S(127, 127, B['noche'], 'push', [act(WOMEN[0], .25, .92, .3, 'hoe', anim={'speed': .8}), act(WOMEN[1], .45, .93, .3, 'gesture', t=.5), act(SICK, .62, .93, .3, 'sit'),
                                  act(WOMEN[3], .8, .92, .3, 'gesture', flip=True)] + [T('cocinar · lavar · curar · vender', y=.12, size=.055, pop=True)], fx=FIRE(.38, .86))
S(128, 128, B['condado'], 'push', train(.93, .28, .0, .3, 5) + tercio(4, .93, .28, .55, .3))

# P8  10:36-12:17  balance
S(129, 129, B['condado'], 'still', tercio(9, 0.93, .25, .0, .6) + [DARK, T('¿te gusta el viaje? dale a me gusta', y=.62, size=.06, pop=True, box='#a8322bee')])
S(130, 130, B['sendero'], 'push', [img('book.png', .5, .92, .62), T('Geoffrey Parker', y=.12, pop=True)])
S(131, 131, B['sendero'], 'push', [walk(HIKER[0], .2, .55, .95, .42, steps=1.6), T('cuántos hombres · cuánto tardaron', y=.12, size=.055, pop=True)])
S(132, 132, B['flandes'], 'push', [act(PIKE[i % 4], .15 + .12 * i, .95, .3, 'cheer', t=.2 * i) for i in range(6)] + [STAMP('ÉXITO', y=.3)])
S(133, 133, B['lorena'], 'panlr', tercio(18, .93, .2, .1, .9, gap=.05) + [CNT(0, 123, 'por tierra: {} mil', y=.12, size=.065, t0=.5, t1=5)])
S(134, 134, B['mar'], 'push', [ship(SHIP, .2, .55, .82, .42), CNT(0, 17600, 'por mar: {}', y=.12, size=.065, t0=.5, t1=3.5)])
S(135, 135, B['valle'], 'push', [walk(PIKE[i % 4], .05 + .085 * i, .25 + .085 * i, .95, .26, t=.3 * i) for i in range(7)] +
  [ship(SHIP, .82, .88, .62, .22), T('7  a  1', y=.12, size=.09, pop=True, box='#a8322bee')])
S(136, 136, B['oficina'], 'push', [act(OFFI[0], .3, .97, .72, 'gesture'), STAMP('CARÍSIMO', y=.3, x=.7)])
S(137, 137, B['oficina'], 'push', [act(OFFI[1], .2, .97, .72, 'idle'), img('folios.png', .55, .9, .4, pop=False), T('la Hacienda real', y=.12, pop=True),
                                   T('… y los contribuyentes', y=.24, size=.05, appear=6.5, pop=True)])
S(138, 139, B['flandes'], 'push', [act(PIKE[0], .5, .96, .6, 'idle'), T('poner una pica en Flandes', y=.14, size=.075, pop=True, appear=1.5, box='#a8322bee'),
                                   T('= algo casi imposible', y=.27, size=.055, appear=4.5, pop=True)])
S(140, 140, B['palacio'], 'push', [act(FELIPE, .5, .97, .72, 'gesture')])
S(141, 142, B['mar_tormenta'], 'pull', [ship(SHIP, .3, .7, .7, .24), ship(SHIP, .05, .45, .8, .32, t=.3), ship(SHIP, -.2, .2, .93, .42, t=.6), T('1588 · la Armada Invencible', y=.12, pop=True),
                                        T('otro vídeo', y=.24, size=.05, appear=6.5, pop=True)])
S(143, 143, EUR, at(PE['condado'], 1.8, 1.4), [line(PE['sea'], color=BLUE, draw=1, dash=[.02, .01]), STAMP('X', y=.3, x=.38, size=.1, appear=1), line(PE['route'], draw=3.5, appear=2.5)])
S(144, 144, CAMI, 'pull', [ov('ov_aliados', fade=.6), line(R_CAM, draw=3), T('cada duque · cada ciudad', y=.12, pop=True)])
S(145, 146, B['condado'], 'push', tercio(8, .93, .25, .1, .5) + [T('la arteria del imperio', y=.12, pop=True)], fx=BIRDS)

# P9  12:17-14:18  el cierre
S(147, 147, B['guerra'], 'push', [ride(HORSE_JIN[i], .9 - .15 * i, .5 - .15 * i, .9, .3, 'gallop') for i in range(3)] + [T('1601 · Saboya contra Francia', y=.12, pop=True)])
S(148, 149, CAMI, at(PC['bresse'], 1.6, 1.4), [line(R_CAM[:10], draw=2), ov('ov_bresse', fade=.6, appear=1.0), T('tratado de Lyon', y=.12, pop=True), STAMP('ESTRECHO', y=.86, x=.5, size=.07, appear=6.0, rot=0)])
S(150, 150, B['oficina'], 'push', [act(OFFI[2], .3, .97, .72, 'point'), T('otras rutas', y=.12, pop=True)])
S(151, 152, CAMI, 'push', [line(PC['got'], color='#2a7a2a', draw=4), ov('ov_suiza', fade=.4, appear=3.0), T('San Gotardo · Suiza', y=.12, pop=True),
                           CNT(0, 6, 'solo {} expediciones', y=.86, size=.06, t0=.2, t1=1.5, appear=8)])
S(153, 154, CAMI, at(PC['valtelina'], 1.5, 1.3), [line(PC['val'], color='#7a2a7a', draw=4), T('Valtelina → Tirol → Alsacia', y=.12, size=.055, pop=True), T('década de 1620', y=.86, size=.05, appear=6)])
S(155, 155, B['valle'], 'push', [ride(HORSE_JIN[0], -.1, .4, .9, .38), act(NOBLE[1], .75, .94, .42, 'point', flip=True), T('el duque de Feria ocupa la Valtelina', y=.12, size=.055, pop=True)])
S(156, 156, B['palacio'], 'push', [act(NOBLE[0], .3, .97, .72, 'gesture'), act(NOBLE[2], .7, .97, .72, 'gesture', flip=True), T('tratado de Monzón · 1626', y=.12, pop=True),
                                   T('vuelve el paso hacia el Tirol', y=.24, size=.05, appear=6.0)])
S(157, 158, B['valle'], 'push', tercio(5, .93, .25, .1, .4) + [STAMP('PESTE', y=.3, x=.7, appear=3.3, rot=-4)])
S(159, 160, B['valle'], 'pull', [act(SICK, .3, .94, .35, 'sit'), act(WOMEN[2], .45, .93, .4, 'idle', flip=True), act(SICK, .65, .94, .33, 'sit', t=.5)] + [T('epidemia', y=.12, pop=True)],
  fx=[{"type": "smoke", "points": [[.85, .7]], "rate": 4, "size": .04, "rise": .2, "drift": .02, "color": "#4a4a44", "alpha": .3, "life": 4}])
S(161, 162, B['guerra'], 'push', [ride(HORSE_JIN[i % 3], .9 - .12 * i, .4 - .12 * i, .9 + .02 * (i % 2), .3, 'gallop') for i in range(4)] + [T('1635 · Francia entra en guerra', y=.12, pop=True),
                                                                                                                                STAMP('CORTADO', y=.4, appear=4.2)])
S(163, 163, CAMI, 'push', [line(PC['val'], color='#7a2a7a', draw=.1), line(PC['got'], color='#2a7a2a', draw=.1), STAMP('X', y=.48, x=.6, size=.1, appear=1), STAMP('X', y=.44, x=.53, size=.1, appear=2)])
S(164, 164, B['mar_tormenta'], 'push', [ship(SHIP, .1, .35, .8, .38), ship(SHIP_NL, .95, .65, .88, .42), T('1639 · batalla de las Dunas', y=.12, pop=True)],
  fx=[{"type": "smoke", "points": [[.4, .72], [.7, .74]], "rate": 5, "size": .04, "rise": .18, "drift": .04, "color": "#5a5a5a", "alpha": .4, "life": 4}])
S(165, 166, CAMI, at(PC['breisach'], 1.5, 1.3), [ov('ov_cierre', fade=.4), line(R_CAM, draw=.1), STAMP('CERRADO', y=.62, x=.5, size=.08, appear=5.5, rot=-4)])
S(167, 168, B['flandes'], 'still', [act(PIKE[i % 4], .25 + .1 * i, .95, .32, 'idle', t=.4 * i) for i in range(6)] + [T('Flandes, aislado', y=.12, pop=True)])
S(169, 170, CAMI, at(PC['rocroi'], 2.0, 1.6), [ov('ov_cierre', fade=.4), T('Rocroi · 1643', y=.12, pop=True), T('otro vídeo', y=.86, size=.05, appear=7.5, pop=True)])

# P10 14:18-15:37  final
S(171, 173, B['alpes'], 'still', tercio(9, 0.91, .25, .0, .6) + [DARK, T('¿qué fue de verdad?', y=.3, pop=True, box=DARKBOX), T('no una carretera', y=.45, pop=True, appear=3.4, box=DARKBOX),
                                   T('un sistema', y=.6, size=.09, pop=True, appear=5.0, box='#a8322bee')])
S(174, 174, B['alpes_paso'], 'push', climb(9, PATH_PASO, .2, s0=.6, ds=.3) + [T('mapas · puentes · acuerdos · pan · forraje', y=.12, size=.05, pop=True)], split=.5)
S(174, 174, B['parada'], 'push', [act(VILL[i % 3], .1 + .1 * i, .92, .3, 'gesture', t=.3 * i) for i in range(3)] + tercio(5, .94, .28, .45, .3), part=1)
S(175, 175, CAMI, 'pull', [line(R_CAM, draw=2.0, width=.009), T('más de medio siglo: funcionó', y=.12, pop=True)])
S(176, 176, B['sendero'], 'push', [img('book.png', .5, .92, .62), T('1972', y=.12, pop=True)])
S(177, 178, B['guerra'], 'push', [ride(HORSE_JIN[0], .1, .4, .9, .36)] + [T('batallas y generales…', y=.12, pop=True), T('… y caminos, sueldos, pan, forraje', y=.24, size=.05, appear=2.8, pop=True)], split=.4)
S(177, 178, B['parada'], 'push', train(.93, .28, -.1, .5, 5), part=1)
S(179, 179, B['oficina'], 'push', [act(OFFI[0], .2, .97, .72, 'gesture'), img('folios.png', .58, .9, .38, pop=False), T('guerras ganadas antes de la batalla', y=.12, size=.055, pop=True)])
S(180, 181, B['sendero'], 'push', [walk(HIKER[1], .15, .4, .96, .4, steps=1.6), T('Chemin des Espagnols', y=.12, pop=True, appear=2.2), T('el camino de los españoles', y=.24, size=.05, appear=3.5)])
S(182, 182, B['sendero'], 'push', [walk(HIKER[0], .1, .45, .95, .42, steps=1.6), walk(HIKER[1], -.02, .33, .96, .4, t=.4, steps=1.6)])
S(183, 183, B['flandes'], 'pull', tercio(7, .94, .27, .1, .5) + [T('poner una pica en Flandes', y=.13, size=.075, pop=True, appear=3.0, box='#a8322bee')])
S(184, 185, B['alpes_paso'], 'push', climb(8, PATH_PASO, .22, s0=.55, ds=.25) + [T('¿Habrías aguantado 50 días?', y=.12, pop=True, appear=1.3)], fx=[SNOW])
S(186, 186, B['condado'], 'still', tercio(9, 0.93, .25, .0, .6) + [DARK, T('cuéntamelo en los comentarios', y=.45, size=.07, pop=True, box='#a8322bee')])
S(187, 188, B['flandes'], 'pull', tercio(8, .94, .25, .05, .6) + [T('HISPANIA COTIDIANA', y=.36, size=.1, pop=True, box=DARKBOX), T('suscríbete · nos vemos en el camino', y=.5, size=.05, appear=1.5, fade=.4)],
  fx=BIRDS)


# ---------- assemble ----------------------------------------------------------------------
def build():
    scenes = []
    for sh in SHOTS:
        t0, t1 = LINES[sh['a']]['start'], LINES[sh['b']]['end']
        if sh['split'] is not None:
            t1 = t0 + (t1 - t0) * sh['split']
        if sh['part']:
            t0 = scenes[-1]['end']
        sc = dict(id=f"L{sh['a']:03d}" + (f"-{sh['b']:03d}" if sh['b'] != sh['a'] else '') + ('b' if sh['part'] else ''),
                  start=round(t0, 3), end=round(t1, 3), background=sh['bg'], layers=[dict(L) for L in sh['layers']], **sh['cam'])
        if sh['fx']:
            sc['fx'] = sh['fx']
        scenes.append(sc)
    scenes[0]['start'] = 0.0; scenes[-1]['end'] = round(TIM['total'], 3)
    for a, b in zip(scenes, scenes[1:]):
        b['start'] = a['end']
    ids = [s['id'] for s in scenes]; assert len(ids) == len(set(ids)), 'duplicate ids'
    proj = dict(width=1920, height=1080, fps=25, language='es', audio='mix_full.wav', lip='rms', subtitles='../subtitles.srt', scenes=scenes)
    (HERE / 'project_full.json').write_text(json.dumps(proj, ensure_ascii=False, indent=1), encoding='utf-8')
    cues = []
    for sc in scenes:
        for L in sc['layers']:
            if L.get('pop') and 'text' in L and str(L.get('box', '')).startswith('#a8322b'):
                cues.append({"t": round(sc['start'] + L.get('appear', 0), 2), "file": SFX + 'pop.wav', "db": -9})
            if 'counter' in L:
                cues.append({"t": round(sc['start'] + L['count'][0], 2), "file": SFX + 'tick.wav', "db": -14})
    parts = json.loads((EP / 'build' / 'parts.json').read_text(encoding='utf-8'))
    for p in parts[1:]:
        cues.append({"t": round(p['start'], 2), "file": SFX + 'whoosh.wav', "db": -10})
    (HERE / 'sfx_full.json').write_text(json.dumps(sorted(cues, key=lambda c: c['t']), indent=1))
    d = [s['end'] - s['start'] for s in scenes]
    maps = sum(e for s, e in zip(scenes, d) if s['background'].startswith(M))
    print(f'{len(scenes)} scenes, {scenes[-1]["end"]:.1f} s, shot {min(d):.1f}-{max(d):.1f} s, maps {maps / sum(d):.0%}, {len(cues)} sfx')


if __name__ == '__main__':
    build()
