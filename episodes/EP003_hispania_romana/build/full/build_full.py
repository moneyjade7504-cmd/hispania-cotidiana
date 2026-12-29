"""Build the full EP003 project (P0 from build/p0 + P1-P9 shot list below) plus SFX cues.

One shot per narration line (short lines merged). Times come from build/timings.json, so the
picture always follows the real voice.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent; EP = HERE.parent.parent
LINES = {l['line']: l for l in json.loads((EP / 'build' / 'timings.json').read_text(encoding='utf-8'))['lines']}
PT = json.loads((EP / 'maps' / 'points.json').read_text(encoding='utf-8'))
M, G, A, C, PA = '../../maps/', '../../gfx/', '../../ai/raw/', '../../ai/cut/', 'paint:../../paint/'
RED, BOX, DARKBOX = '#a8322b', '#2b201add', '#1a1512ee'
CLEAN, BASE, MED = M + 'iberia_clean.png', M + 'iberia_base.png', M + 'mediterraneo.png'

# ---------- helpers ----------------------------------------------------------------------
def T(text, y=.12, size=.075, **k):
    return dict(text=text, x=k.pop('x', .5), y=y, size=size, box=k.pop('box', BOX), color=k.pop('color', '#f5ecd2'), **k)

def STAMP(text, y=.5, rot=-6, **k):
    return T(text, y=y, size=k.pop('size', .12), pop=True, box=k.pop('box', '#a8322bee'), rotate=rot, **k)

def full(img, **k):
    return dict(image=img, full=True, **k)

def ov(name, **k):
    return full(M + name + '.png', **({'fade': .5} | k))

def line(pts, **k):
    return dict(line=pts, color=k.pop('color', RED), outline='#2b201a', width=k.pop('width', .008), draw=k.pop('draw', 1.4), **k)

BREATHE = [{"type": "breathe", "box": [0, 0, 1, .62], "amp": .011, "speed": .35}, {"type": "nod", "box": [.2, 0, .8, .24], "x": .5, "y": .2, "angle": 2.8, "speed": .45, "feather": .35}]

def char(name, x=.7, h=.9, ground=1.0, **k):
    return dict(image=C + f'CHR_{name}.png', x=x, ground=ground, height=h, pop=k.pop('pop', True), warps=BREATHE, scale_end=k.pop('scale_end', 1.04), **k)

LEG = {"vector": "defender", "palette": {"headgear": "montefortino", "prop": "scutum", "footwear": "caligae", "tunic": "#9a9890", "quilt": "#6f6d66",
                                         "trousers": "#dca27c", "belt": "#7a2a20", "boot": "#6b4a2f"}}
IBER = {"vector": "defender", "palette": {"headgear": "none", "prop": "caetra", "tunic": "#d8c7a2", "quilt": "#b49f74", "trousers": "#7a5a3a",
                                          "belt": "#5b3b25", "boot": "#5a3e28", "shield": "#7a4a2a", "hair": "#2e2219"}}
TOGA = {"vector": "defender", "palette": {"outfit": "robe", "headgear": "none", "prop": "none", "tunic": "#efe8d8", "quilt": "#dcd2bd", "belt": "#7a2a6a",
                                          "hair": "#3b2a20"}}

def walker(p, x0, x1, ground, h, phase=0, steps=2.0, **k):
    return {"puppet": p, "anim": {"type": "walk", "steps": steps, "hip": 22, "knee": 34, "arm": 16, "arm_f": .25}, "height": h,
            "path": [[x0, ground], [x1, ground]], "move_ease": "linear", "phase": phase, **k}

def stander(p, x, ground, h, **k):
    return {"puppet": p, "anim": {"type": "idle", "speed": .45}, "height": h, "path": [[x, ground], [x, ground]], **k}

def column(p, n, x0, ground, h, dx=.55, gap=.1):
    return [walker(p, x0 - i * gap, x0 - i * gap + dx, ground, h, i % 3) for i in range(n)]

def seal(n, x=.5, g=.72, h=.42, a=0, **k):
    return dict(image=G + f'seal_{n}.png', x=x, ground=g, height=h, appear=a, pop=True, **k)

CAM = {'push': dict(zoom_start=1.0, zoom=1.07), 'pull': dict(zoom_start=1.08, zoom=1.0), 'panlr': dict(zoom_start=1.08, zoom=1.08, focus_x=0, focus_x_end=1),
       'panrl': dict(zoom_start=1.08, zoom=1.08, focus_x=1, focus_x_end=0), 'still': dict(zoom_start=1.0, zoom=1.02)}

def at(name, k=1.25, z0=1.0):
    """Camera pushing in on a map point (fraction coords) so it stays in view."""
    x, y = PT[name] if isinstance(name, str) else name
    return dict(zoom_start=z0, zoom=k, focus_x=min(1, max(0, (x - .5 / k) / (1 - 1 / k))), focus_y=min(1, max(0, (y - .5 / k) / (1 - 1 / k))))

DARK = full(G + 'dark.png')
SHOTS = []

def S(a, b, bg, cam='push', layers=(), fx=None, split=None, **k):
    SHOTS.append(dict(a=a, b=b, bg=bg, cam=CAM[cam] if isinstance(cam, str) else cam, layers=list(layers), fx=fx, split=split, extra=k))

def card(n, title, bg=CLEAN):
    return dict(bg=bg, cam='still', layers=[DARK, seal(n, .5, .7, .44), T(title, y=.14, size=.085, pop=True, box='#a8322bee')])

# ---------- P1 ---------------------------------------------------------------------------
S(17, 18, BASE, 'pull', [T('HISPANIA COTIDIANA', y=.45, size=.11, pop=True, box=DARKBOX), T('hace más de 2.000 años', y=.6, size=.055, appear=2.4, fade=.4)])
# ---------- P2 ---------------------------------------------------------------------------
S(19, 19, A + 'SCN_EMPORION_218.jpg', 'push', [T('Otoño, 218 antes de Cristo', pop=True)])
S(20, 20, CLEAN, at('emporion', 1.35), [line([[.99, .30], [.88, .27], PT['emporion']], dash=[.02, .01], draw=2.0), T('Emporion (Ampurias)', appear=1.0, pop=True)])
S(21, 21, A + 'SCN_EMPORION_218.jpg', 'pull', [char('CNEO_ESCIPION', .74, .95), T('Cneo Cornelio Escipión', x=.3, appear=.3, pop=True)])
S(22, 22, MED, 'still', [T('¿Conquistar Hispania?', y=.45, size=.09, pop=True), STAMP('NO', y=.62, appear=2.6, size=.1)])
m = PT['med']
S(23, 24, MED, 'push', [line([m['cartago_nova'], [0.18, .52], m['emporion'], [.33, .3], m['alpes'], m['roma']], draw=3.2, dash=[.02, .01]),
                        T('ANÍBAL', y=.5, size=.13, appear=2.6, pop=True, box='#3a3f7aee')])
S(25, 25, CLEAN, 'push', [ov('ov_cartago', wipe='left', wipe_time=1.6), T('Cartago en Hispania', appear=.6, pop=True)])
S(26, 26, CLEAN, at('cartago_nova', 1.3), [ov('ov_cartago', fade=0), T('plata · puertos · Cartago Nova', appear=.8, pop=True)])
S(27, 27, A + 'SCN_ANIBAL_ELEFANTES.jpg', 'push', [T('Aníbal rumbo a Italia', appear=.4, pop=True)])
S(28, 28, A + 'SCN_ANIBAL_ELEFANTES.jpg', 'panrl', [T('base', x=.25, y=.12, pop=True), T('dinero', x=.5, y=.12, appear=1.1, pop=True), T('soldados', x=.75, y=.12, appear=2.2, pop=True)])
S(29, 29, MED, 'pull', [ov('med_cartago', fade=.3), T('Hispania: un frente de la guerra', appear=.4, pop=True)])
S(30, 30, G + 'bg_iberia_blur.png', 'push', [char('ESCIPION_AFRICANO', .68, .95), T('Publio Cornelio Escipión, «el Africano»', x=.4, appear=.5, pop=True, size=.06)])
S(31, 31, CLEAN, at('cartago_nova', 1.4), [ov('ov_aniba', fade=.3), T('209 antes de Cristo · ataque por sorpresa', appear=.3, pop=True), STAMP('ROMA', y=.55, appear=2.4, size=.08)])
S(32, 32, CLEAN, at('ilipa', 1.3), [ov('ov_ilipa'), T('206 antes de Cristo · Ilipa', pop=True), line([PT['ilipa'], [.33, .86], [.3, .96]], color='#3a3f7a', draw=2.0, appear=3.2)])
S(33, 33, CLEAN, at('italica', 1.5), [ov('ov_italica', fade=.8)])
S(34, 35, CLEAN, at('italica', 1.6, 1.5), [ov('ov_italica', fade=0), T('ITÁLICA', y=.45, size=.13, pop=True), T('¡Recuérdalo!', y=.62, appear=1.9, pop=True, box='#a8322bee')])
S(36, 37, MED, 'still', [T('Cartago se fue…', y=.4, pop=True, box='#3a3f7aee'), T('…Roma no', y=.58, appear=2.1, pop=True, box='#a8322bee'), ov('med_hispania', appear=2.1)])
S(38, 38, CLEAN, 'push', [ov('ov_provincias', wipe='left', wipe_time=2.5), T('197 antes de Cristo · dos provincias', pop=True)])
S(39, 39, G + 'bg_senado_blur.png', 'still', [stander(TOGA, .38, .95, .62), stander(TOGA, .62, .95, .62, flip=True), T('cada año, 2 gobernadores', pop=True)])
S(40, 40, PA + 'meseta_march.json', 'panlr', column(LEG, 8, .5, .86, .26) + [T('impuestos · soldados', pop=True)])
S(41, 41, CLEAN, 'still', [DARK, STAMP('EL PROBLEMA', rot=0)])
S(42, 42, CLEAN, 'push', [ov('ov_provincias', fade=.4), T('Roma: la costa y algunos valles', pop=True)])
S(43, 44, CLEAN, 'pull', [ov('ov_libre', fade=.8), T('más de la mitad: libre', appear=.6, pop=True)])
# ---------- P3 ---------------------------------------------------------------------------
c = card('I', 'RAZÓN 1 · la tierra', BASE); S(45, 45, **c)
S(46, 46, BASE, 'pull', [T('una de las tierras más montañosas de Europa', size=.06, pop=True)])
S(47, 47, BASE, at('meseta', 1.25), [ov('ov_meseta', fade=.8), T('fría en invierno · abrasadora en verano', size=.06, appear=1.5, pop=True)])
S(48, 48, BASE, 'panlr', [T('Pirineos', x=.28, y=.12, size=.06, pop=True, fixed=True), T('Sistema Ibérico', x=.72, y=.12, size=.06, appear=1.6, pop=True, fixed=True),
                          T('Montes Cantábricos', x=.28, y=.23, size=.06, appear=3.4, pop=True, fixed=True), T('Sierra Morena', x=.72, y=.23, size=.06, appear=5.0, pop=True, fixed=True)])
S(49, 49, PA + 'plano.json', 'push', [stander(LEG, .2 + .085 * i, .72 + .1 * (j % 2), .22 + .03 * (j % 2)) for j in range(2) for i in range(8)] + [T('terreno llano: máquina perfecta', pop=True)])
S(50, 50, PA + 'valle.json', 'push', [walker(LEG, .40 - i * .04, .54 - i * .04, .98 - i * .05, .22 - i * .02, i % 3, steps=1.6) for i in range(6)] + [T('valle estrecho: columna lenta', pop=True)])
S(51, 51, PA + 'valle.json', 'still', [walker(LEG, .45, .52, .92, .2, 0, steps=1.6)] + [stander(IBER, x, y, .16, appear=.3 + .3 * i, pop=True)
                                       for i, (x, y) in enumerate([(.12, .34), (.2, .42), (.83, .38), (.9, .31), (.3, .58), (.7, .6)])] +
  [T('quien conoce el monte decide', appear=1.2, pop=True)])
# ---------- P4 ---------------------------------------------------------------------------
c = card('II', 'RAZÓN 2 · sin un rey'); S(52, 52, **c)
S(53, 53, CLEAN, 'still', [DARK, STAMP('SIN REY', rot=0)])
S(54, 54, MED, 'push', [ov('med_macedonia', wipe='down', wipe_time=1.2), T('Macedonia, 168 antes de Cristo: cae el rey, cae el reino', size=.06, pop=True)])
S(55, 55, MED, 'push', [ov('med_cartago', fade=.4), T('146 antes de Cristo: cae Cartago', pop=True)])
S(56, 56, CLEAN, 'still', [DARK, T('En Hispania, no', y=.5, size=.1, pop=True)])
S(57, 57, CLEAN, 'still', [ov('pueblos', wipe='right', wipe_time=5.0)])
S(58, 58, CLEAN, 'push', [ov('pueblos', fade=0), ov('ov_ciudades', fade=1.5), T('decenas de pueblos · cientos de ciudades', size=.06, pop=True)])
S(59, 59, CLEAN, 'pull', [ov('ov_ciudades', fade=0), T('un tratado ≠ la ciudad vecina', pop=True)])
S(60, 60, CLEAN, 'push', [ov('ov_ebro_tajo', fade=.4), T('victoria en el Ebro…', x=.5, pop=True), T('…nada en el Tajo', y=.22, appear=2.0, pop=True)])
S(61, 62, CLEAN, 'still', [DARK, T('1 guerra', y=.4, size=.1, pop=True, disappear=2.4),
                           dict(counter=[1, 100], fmt='{} guerras', count=[0, 1.4], x=.5, y=.5, size=.13, box='#a8322bee', color='#f5ecd2', appear=2.4)])
S(63, 64, G + 'bg_iberia_blur.png', 'push', [char('CATON', .7, .95, appear=1.0), T('el cónsul Catón', x=.33, appear=2.6, pop=True), T('195 antes de Cristo', x=.33, y=.22, size=.055, appear=2.8, pop=True), T('según Tito Livio', x=.33, y=.31, size=.05, appear=4.0)])
S(65, 65, PA + 'segeda.json', 'still', [T('todas el mismo día', pop=True)], fx=[{"type": "shake", "box": [.18, .55, .7, .76], "amp": .006, "feather": .1}])
S(66, 66, CLEAN, 'still', [T('Otros lo entendieron mejor', y=.5, size=.08, pop=True)])
S(67, 67, G + 'bg_iberia_blur.png', 'push', [char('GRACO', .7, .95), T('Tiberio Sempronio Graco', x=.36, size=.065, pop=True), T('179 antes de Cristo', x=.36, y=.21, size=.05, appear=.3, pop=True),
                                             T('tierras · reglas · palabra', x=.36, y=.31, appear=3.0, pop=True)])
S(68, 69, CLEAN, 'push', [ov('ov_celtiberos_b', fade=.4), dict(counter=[0, 25], fmt='{} años de paz', count=[.5, 3.0], x=.5, y=.12, size=.075, box='#3f8f5cee', color='#f5ecd2')])
S(70, 70, G + 'bg_iberia_blur.png', 'still', [T('PALABRA DADA = UNA LEGIÓN', y=.45, size=.08, pop=True, box='#3f8f5cee')])
S(71, 71, CLEAN, 'still', [DARK, T('…iba a olvidarlo', y=.5, size=.09, pop=True)])
# ---------- P5 ---------------------------------------------------------------------------
c = card('III', 'RAZÓN 3 · la ambición'); S(72, 72, **c)
S(73, 73, G + 'bg_senado_blur.png', 'still', [stander(TOGA, .5, .95, .66), T('mandato: 1 año', pop=True)])
S(74, 74, A + 'SCN_SENADO.jpg', 'push', [T('gloria', x=.25, pop=True), T('botín', x=.5, appear=1.4, pop=True), T('triunfo', x=.75, appear=2.8, pop=True)])
S(75, 75, CLEAN, 'still', [DARK, T('guerra > paz', y=.5, size=.12, pop=True, box='#a8322bee')])
S(76, 76, G + 'bg_iberia_blur.png', 'push', [char('LUCULO', .7, .95), T('el gobernador Lúculo', x=.33, pop=True), T('151 antes de Cristo', x=.33, y=.21, size=.05, appear=.3, pop=True), T('sin orden del Senado', x=.33, y=.31, appear=3.2, pop=True)])
S(77, 77, CLEAN, at('cauca', 1.4), [ov('ov_vacceos', fade=.3), ov('ov_cauca', appear=.8)])
S(78, 78, PA + 'segeda.json', 'still', [T('se rindió · pagó · abrió sus puertas', size=.06, pop=True)])
S(79, 79, PA + 'segeda.json', 'still', [full(G + 'dark.png', fade=1.0), T('según Apiano', y=.12, size=.06, appear=.4, box=DARKBOX)],
  fx=[{"type": "smoke", "points": [[.35, .58, 1.2], [.5, .56, 1.4], [.62, .58, 1.1]], "rate": 6, "life": 5, "size": .03, "rise": .05, "drift": .015, "alpha": .7,
       "color": "#4a4644", "color_top": "#9a948e", "front": True}])
S(80, 80, CLEAN, at('lusitania', 1.3), [ov('ov_lusitanos', fade=.4), T('150 antes de Cristo · Galba en Lusitania', pop=True)])
S(81, 81, PA + 'plano.json', 'still', [stander(IBER, .14 + .045 * i, .82, .16) for i in range(5)] + [stander(IBER, .42 + .045 * i, .86, .17) for i in range(5)] +
  [stander(IBER, .7 + .045 * i, .82, .16) for i in range(5)] + [full(G + 'dark.png', appear=3.4, fade=1.2), T('tres grupos, sin armas', pop=True)])
S(82, 82, CLEAN, 'still', [DARK, T('Miles murieron', y=.5, size=.1, box=DARKBOX, fade=.6)])
S(83, 83, G + 'bg_senado_blur.png', 'still', [STAMP('ABSUELTO', appear=.9)])
# ---------- P6 ---------------------------------------------------------------------------
S(84, 84, PA + 'cantabria.json', 'push', [char('VIRIATO_PASTOR', .66, .95), T('un pastor de las montañas', x=.33, appear=.6, pop=True)])
S(85, 85, PA + 'cantabria.json', 'push', [char('VIRIATO_PASTOR', .66, .95, pop=False), STAMP('VIRIATO', x=.3, rot=-4, size=.1)])
c = card('IV', 'RAZÓN 4 · la guerrilla'); S(86, 86, **c)
S(87, 88, PA + 'valle.json', 'still', [walker(LEG, .38 - i * .04, .5 - i * .04, .96 - i * .05, .2 - i * .02, i % 3, steps=1.6) for i in range(5)] +
  [stander(IBER, x, y, .11, appear=1.6, disappear=3.6, pop=True) for x, y in ((.15, .4), (.85, .36), (.25, .55), (.75, .58))] +
  [T('sin grandes batallas', pop=True, disappear=2.3), T('atacaba y desaparecía', appear=2.3, pop=True)])
S(89, 89, PA + 'valle.json', 'push', [walker(IBER, .3, .55, .8, .16, 0, steps=2.6), walker(IBER, .25, .5, .84, .17, 1, steps=2.6)] +
  [walker(LEG, .05 - i * .08, .4 - i * .08, .92, .2, i % 3, steps=2.2) for i in range(4)] + [T('fingía huir… hasta un desfiladero', size=.06, pop=True)])
S(90, 90, PA + 'plano.json', 'panlr', column(LEG, 6, .6, .84, .22) + [stander(IBER, .85, .7, .14, appear=1.0, pop=True), T('golpeaba sus caravanas', pop=True)])
S(91, 91, CLEAN, at('lusitania', 1.25), [ov('ov_lusitanos', fade=.3), T('cada camino · cada río', pop=True)])
S(92, 92, PA + 'cantabria.json', 'push', [char('VIRIATO_LEADER', .68, .95),
  dict(counter=[147, 139], fmt='{} antes de Cristo', count=[.5, 6.5], x=.3, y=.12, size=.075, box=BOX, color='#f5ecd2'), T('un gobernador tras otro', x=.3, y=.24, size=.055, appear=3.0, pop=True)])
S(93, 93, CLEAN, at('lusitania', 1.3), [ov('ov_lusitanos', fade=0), T('140 antes de Cristo · ejército romano rodeado', size=.06, pop=True)])
S(94, 95, PA + 'cantabria.json', 'pull', [char('VIRIATO_LEADER', .7, .95, pop=False), T('en lugar de destruirlo: paz', x=.33, pop=True, disappear=3.0),
                                           STAMP('AMICUS POPULI ROMANI', x=.36, y=.4, rot=-5, size=.06, appear=3.0, box='#3f8f5cee')])
S(96, 96, CLEAN, 'still', [DARK, T('La paz duró poco', y=.5, size=.09, pop=True)])
S(97, 97, G + 'bg_iberia_blur.png', 'push', [char('CEPION', .7, .95), T('Servilio Cepión', x=.33, pop=True)])
S(98, 98, G + 'bg_iberia_blur.png', 'still', [char('CEPION', .7, .95, pop=False), T('Audax', x=.22, y=.35, appear=3.8, pop=True, box=DARKBOX),
                                              T('Ditalcón', x=.22, y=.5, appear=4.6, pop=True, box=DARKBOX), T('Minuro', x=.22, y=.65, appear=5.4, pop=True, box=DARKBOX)])
S(99, 99, A + 'SCN_VIRIATO_TIENDA.jpg', dict(zoom_start=1.0, zoom=1.08, focus_x=.3), [T('139 antes de Cristo', box=DARKBOX, fade=.8)])
S(100, 101, CLEAN, 'still', [DARK, T('«Roma no paga a traidores»', y=.45, size=.08, pop=True, box=DARKBOX), STAMP('LEYENDA', y=.64, rot=6, size=.07, appear=7.0)])
S(102, 103, CLEAN, 'push', [ov('pueblos', fade=1.0), T('cada promesa rota, un enemigo nuevo', size=.06, pop=True)])
# ---------- P7 ---------------------------------------------------------------------------
S(104, 104, CLEAN, 'push', [ov('ov_celtiberos_b', fade=.5), T('en el interior: otra guerra', pop=True)],
  fx=[{"type": "glow", "x": .56, "y": .36, "r": .2, "color": "#ff7a2a", "strength": .35, "front": True}])
S(105, 105, PA + 'segeda.json', 'push', [T('154 antes de Cristo · Segeda amplía sus murallas', size=.06, pop=True)])
S(106, 106, CLEAN, at('segeda', 1.4), [ov('ov_segeda', fade=.3), T('rompe los tratados de Graco', pop=True)])
S(107, 107, CLEAN, 'still', [DARK, STAMP('¡GUERRA!', rot=0)])
CAL = dict(image=G + 'calendar.png', x=.5, ground=.93, height=.76)
CLOTH = lambda **k: dict(image=G + 'cloth.png', x=.5, ground=.955, height=.87, **k)
S(108, 108, G + 'bg_blur.png', 'push', [CAL, CLOTH(), T('la historia prometida', pop=True)])
S(109, 109, G + 'bg_blur.png', 'still', [CAL, CLOTH(), T('antes: los cónsules empezaban en primavera', size=.055, pop=True)])
S(110, 110, PA + 'meseta_march.json', 'panlr', column(LEG, 9, .55, .86, .26, gap=.09) + [T('¡prisa por llegar a Hispania!', pop=True)])
S(111, 111, G + 'bg_blur.png', 'push', [CAL, CLOTH(path=[[.5, .955], [.5, -.05]], appear=.6, disappear=3.0), T('desde 153 antes de Cristo', pop=True), STAMP('1 ENERO', x=.82, y=.5, rot=-8, size=.08, appear=3.6)])
S(112, 112, G + 'bg_blur.png', 'still', [CAL, T('comienza el año político de Roma', size=.06, pop=True)])
S(113, 113, G + 'bg_blur.png', 'still', [CAL, T('¿por eso el Año Nuevo?', pop=True)], fx=[{"type": "motes", "box": [.2, .1, .8, .9], "count": 30, "size": .005, "color": "#ffe39a", "alpha": .8, "front": True}])
S(114, 114, G + 'bg_blur.png', 'still', [CAL, T('los historiadores lo matizan:', size=.06, pop=True), T('enero ya era el primer mes', y=.22, size=.06, appear=2.0, pop=True)])
S(115, 115, CLEAN, at('segeda', 1.2), [ov('ov_celtiberos_b', fade=.3), T('una guerra en Hispania movió el calendario de Roma', size=.05, pop=True)])
S(116, 116, CLEAN, at('numancia', 1.45), [ov('ov_numancia', fade=.4)])
S(117, 117, A + 'SCN_NUMANCIA_ASEDIO.jpg', dict(zoom_start=1.0, zoom=1.15, focus_x=.35, focus_y=.25), [T('unos pocos miles de defensores', pop=True)])
S(118, 118, PA + 'meseta_march.json', 'panrl', column(LEG, 10, .6, .86, .26, gap=.08) + column(LEG, 10, .55, .8, .19, gap=.07) + [T('ejército tras ejército', pop=True)])
FIRES = [(.55, .32), (.38, .48), (.62, .5), (.28, .3), (.5, .66)]
S(119, 119, CLEAN, 'push', [T('«la guerra de fuego» · Polibio', pop=True)] + [dict(text='🔥' if False else '●', x=x, y=y, size=.08, color='#ff7a2a', box=None, stroke='#7a1a0a', appear=.6 + 1.3 * i, pop=True, world=True) for i, (x, y) in enumerate(FIRES)],
  fx=[{"type": "glow", "x": x, "y": y, "r": .1, "color": "#ff6a1a", "strength": .8, "front": True, "seed": i} for i, (x, y) in enumerate(FIRES)] +
     [{"type": "smoke", "points": [[x, y - .01, .7] for x, y in FIRES], "rate": 7, "life": 4, "size": .025, "rise": .05, "drift": .012, "alpha": .85, "color": "#3a3634", "color_top": "#9a948e", "front": True}])
S(120, 120, G + 'bg_senado_blur.png', 'still', [walker(TOGA, .5 + i * .08, .9 + i * .08, .95, .5, i % 3, steps=1.6, flip=True) for i in range(3)] + [T('151 antes de Cristo · nadie quiere ir a Hispania', size=.06, pop=True)])
S(121, 122, G + 'bg_senado_blur.png', 'still', [stander(TOGA, .5, .95, .6), T('hasta los oficiales buscaban excusas', size=.06, pop=True, disappear=2.5),
                                                 STAMP('HISPANIA = CASTIGO', size=.08, appear=2.5)])
S(123, 123, CLEAN, 'still', [DARK, T('137 antes de Cristo', y=.5, size=.12, pop=True)])
S(124, 124, A + 'SCN_NUMANCIA_ASEDIO.jpg', 'push', [T('el cónsul Mancino se rinde', pop=True),
                                                     dict(counter=[0, 20000], fmt='{:,} hombres', es_num=True, count=[0, 3.0], x=.5, y=.24, size=.07, box='#a8322bee', color='#f5ecd2', appear=2.0)])
S(125, 125, A + 'SCN_SENADO.jpg', 'pull', [STAMP('PACTO RECHAZADO', size=.08), T('Mancino, entregado atado', y=.75, size=.055, appear=2.6, pop=True)])
S(126, 126, A + 'SCN_NUMANCIA_ASEDIO.jpg', 'still', [T('no lo aceptaron', y=.5, size=.09, pop=True)])
S(127, 127, G + 'bg_iberia_blur.png', 'push', [char('ESCIPION_EMILIANO', .7, .95), T('Escipión Emiliano', x=.33, pop=True), T('nieto adoptivo del Africano', x=.33, y=.22, size=.05, appear=3.0)])
S(128, 129, PA + 'plano.json', 'push', [stander(LEG, .2 + .085 * i, .72 + .1 * (j % 2), .22 + .03 * (j % 2)) for j in range(2) for i in range(8)] + [T('primero: disciplina', pop=True)])
S(130, 130, G + 'numancia_base.png', 'still', [full(G + 'numancia_wall.png', wipe='right', wipe_time=3.0), full(G + 'numancia_camps.png', appear=3.4, fade=.6)])
S(131, 132, G + 'numancia_base.png', 'push', [full(G + 'numancia_wall.png'), full(G + 'numancia_camps.png'), full(G + 'numancia_river.png', fade=.6), T('y esperó…', y=.5, size=.09, appear=1.8, pop=True)])
S(133, 133, A + 'SCN_NUMANCIA_ASEDIO.jpg', 'pull', [full(G + 'dark.png', fade=4.0), T('verano de 133 antes de Cristo', pop=True), T('casi un año de asedio y hambre', y=.24, size=.055, appear=2.2)])
S(134, 135, A + 'SCN_NUMANCIA_CAIDA.jpg', dict(zoom_start=1.0, zoom=1.06), [T('la ciudad fue arrasada', box=DARKBOX, appear=3.0, fade=.8)])
S(136, 136, A + 'SCN_NUMANCIA_ASEDIO.jpg', 'still', [DARK, T('PRÓXIMAMENTE', y=.4, size=.06, pop=True), T('NUMANCIA', y=.52, size=.14, pop=True, appear=.4, box='#a8322bee')])
S(137, 137, CLEAN, at('numancia', 1.3), [ov('ov_numancia', fade=0), dict(counter=[154, 133], fmt='{} antes de Cristo', count=[2.0, 5.5], x=.5, y=.12, size=.075, box=BOX, color='#f5ecd2'),
                                         STAMP('20 AÑOS', y=.6, size=.09, appear=5.6)])
# ---------- P8 ---------------------------------------------------------------------------
c = card('V', 'RAZÓN 5 · Roma contra Roma'); S(138, 138, **c)
S(139, 139, CLEAN, 'push', [DARK, dict(seal('V', .5, .8, .55), warps=[{"type": "shake", "box": [0, 0, 1, 1], "amp": .008, "feather": .05}]),
                            T('el mayor enemigo de Roma: Roma', size=.065, appear=2.0, pop=True)])
S(140, 141, MED, 'push', [T('siglo I antes de Cristo: guerras civiles', pop=True), ov('med_hispania', appear=4.2)],
  fx=[{"type": "glow", "x": x, "y": y, "r": .08, "color": "#ff6a1a", "strength": .45, "front": True, "seed": i} for i, (x, y) in enumerate([(.49, .34), (.14, .43)])])
S(142, 142, G + 'bg_iberia_blur.png', 'push', [char('SERTORIO', .7, .95), T('Quinto Sertorio', x=.33, pop=True),
                                               dict(counter=[82, 72], fmt='{} antes de Cristo', count=[0, 5.0], x=.33, y=.24, size=.065, box=BOX, color='#f5ecd2', appear=3.0)])
S(143, 143, CLEAN, at('osca', 1.35), [ov('pueblos', fade=.4), ov('ov_civiles', appear=4.0), T('lusitanos y celtíberos con Sertorio', size=.055, pop=True),
                                      T('escuela en Osca', y=.24, size=.06, appear=5.5, pop=True)])
S(144, 144, G + 'bg_iberia_blur.png', 'still', [char('SERTORIO', .7, .95, pop=False), full(G + 'dark.png', fade=2.0, appear=1.0), T('asesinado por uno de los suyos', x=.33, size=.055, appear=1.5, box=DARKBOX)])
S(145, 145, G + 'bg_iberia_blur.png', 'still', [char('CESAR', .28, .92), char('POMPEYO', .72, .92, flip=True, appear=.4), STAMP('VS', y=.4, rot=0, size=.12, appear=1.0)], split=.5)
S(145, 145, CLEAN, 'push', [ov('ov_civiles', fade=.4), T('Ilerda 49 antes de Cristo · Munda 45 antes de Cristo', pop=True)], part=1)
S(146, 146, CLEAN, 'still', [ov('ov_norte', fade=.5), T('el norte, sin conquistar', pop=True)])
S(147, 147, MED, 'pull', [ov('med_italia', fade=0), ov('med_cartago', fade=0), ov('med_grecia', fade=0), ov('med_egipto', fade=0), ov('med_hispania', fade=0), T('29 antes de Cristo: Roma, casi dueña del Mediterráneo', size=.055, pop=True)])
S(148, 148, PA + 'cantabria.json', 'panlr', [stander(IBER, x, y, .22, appear=.3 * i, pop=True) for i, (x, y) in enumerate([(.2, .66), (.35, .62), (.55, .64), (.72, .61), (.86, .66)])] +
  [T('cántabros y astures: libres', pop=True)])
S(149, 149, PA + 'cantabria.json', 'push', [char('AUGUSTO', .7, .95), T('el emperador Augusto', x=.33, pop=True), T('26 antes de Cristo', x=.33, y=.21, size=.05, appear=.3, pop=True)])
S(150, 150, CLEAN, 'push', [ov('ov_tarraco', fade=.3), line([PT['cantabria'], [.62, .4], PT['tarraco']], draw=2.0, dash=[.02, .01]), T('enfermo, se retira a Tarraco', pop=True)])
S(151, 151, CLEAN, at('cantabria', 1.3), [ov('ov_norte', fade=.3), line([PT['segisama'], PT['cantabria']], draw=1.5), line([[.66, .02], [.5, .03], PT['cantabria']], color='#3a3f7a', draw=2.0, appear=1.4),
                                          T('por tierra y por mar', pop=True), T('10 años de lucha', y=.24, appear=3.4, pop=True)])
S(152, 152, PA + 'cantabria.json', 'panrl', column(LEG, 9, .6, .92, .24, gap=.09) + [T('19 antes de Cristo · Agripa termina la guerra', size=.06, pop=True)])
S(153, 154, CLEAN, 'push', [ov('ov_norte', fade=0), T('Roma no se fió', pop=True), T('legiones durante siglos', y=.24, appear=1.8, pop=True)])
S(155, 155, CLEAN, at('leon', 1.45), [ov('ov_leon', fade=.4), T('LEGIO → LEÓN', y=.5, size=.1, appear=4.5, pop=True), T('legio VII Gemina · hacia el 74 después de Cristo', y=.12, size=.05, appear=1.0)])
# ---------- P9 ---------------------------------------------------------------------------
S(156, 156, CLEAN, 'still', [DARK, T('¿Por qué 200 años?', y=.45, size=.11, pop=True)])
XS = [.14, .32, .5, .68, .86]; NS = ['I', 'II', 'III', 'IV', 'V']
LB = ['una tierra difícil', 'un mosaico de pueblos', 'gobernadores con prisa', 'la guerrilla', 'Roma contra Roma']
for i in range(5):
    S(157 + i, 157 + i, CLEAN, 'still', [DARK] + [dict(seal(NS[j], XS[j], .62, .26 if j == i else .2, a=0), pop=(j == i)) for j in range(i + 1)] +
      [T(LB[i], y=.2, size=.08, pop=True, box='#a8322bee')])
S(162, 163, CLEAN, 'push', [ov('ov_celtiberos_b', fade=.4, appear=3.0), T('no fue guerra sin parar', pop=True, disappear=3.1), T('hubo décadas de paz', appear=3.1, pop=True, box='#3f8f5cee')])
S(164, 164, CLEAN, 'pull', [ov('pueblos', fade=.6), T('pero nunca toda la península en paz a la vez', size=.055, pop=True)])
S(165, 165, CLEAN, 'still', [DARK, T('Y lo más curioso…', y=.5, size=.09, pop=True)])
S(166, 166, A + 'SCN_EMERITA.jpg', 'push', [T('Emerita Augusta (Mérida)', pop=True)])
S(167, 167, CLEAN, 'push', [ov('hisp_st4', fade=1.0), T('de las más romanas del imperio', pop=True)])
S(168, 168, G + 'bg_iberia_blur.png', 'still', [T('LATÍN', y=.45, size=.13, pop=True, disappear=1.9, box=DARKBOX), T('CASTELLANO', y=.45, size=.13, appear=1.9, pop=True, box='#a8322bee')])
S(169, 169, CLEAN, at('italica', 1.5), [ov('ov_italica', fade=.4), T('¿te acuerdas? Itálica, 206 antes de Cristo', pop=True)])
S(170, 172, G + 'bg_iberia_blur.png', 'push', [char('TRAJANO', .7, .95), T('Trajano', x=.33, size=.1, pop=True), T('1.er emperador nacido fuera de Italia', x=.33, y=.26, size=.05, appear=4.8, pop=True),
                                               STAMP('UN HISPANO', x=.33, y=.55, size=.08, appear=8.1)])
S(173, 174, G + 'bg_iberia_blur.png', 'still', [T('PRÓXIMAMENTE', y=.25, size=.06, pop=True), T('Trajano y Adriano', y=.4, size=.09, pop=True, appear=.4), T('Numancia', y=.58, size=.09, pop=True, appear=4.2, box='#a8322bee')])
S(175, 175, CLEAN, 'still', [DARK, STAMP('SUSCRÍBETE', rot=0)])
S(176, 176, CLEAN, 'push', [ov('pueblos', fade=.6), T('¿qué pueblo vivía en tu tierra?', size=.07, pop=True), T('cuéntalo en los comentarios', y=.24, size=.05, appear=2.0)])
S(177, 177, BASE, 'pull', [T('HISPANIA COTIDIANA', y=.45, size=.1, pop=True, box=DARKBOX), T('nos vemos en el próximo viaje', y=.6, size=.055, appear=.6)])

# ---------- v2: fewer maps, more people at work ------------------------------------------
# Code-drawn action scenes replace most map shots; only the maps that orient the viewer stay.
def V(base, **pal):
    return {"vector": "defender", "palette": dict(base['palette'], **pal)}

DIGGER, HAMMERER, SHOVELER = V(LEG, prop='pick'), V(LEG, prop='hammer'), V(LEG, prop='shovel')
SWORD = V(LEG, prop='sword')
FARMER, MINER = V(IBER, prop='hoe', headgear='none'), V(IBER, prop='pick')
SPEAR = V(IBER, prop='spear')
SEN = V(TOGA, prop='scroll'); SEN2 = V(TOGA, prop='none', belt='#a8322b', hair='#5a4636')
PUNIC = V(LEG, headgear='helmet', prop='spear', tunic='#3a3f7a', quilt='#2c3060', trousers='#c79a74')
HORSE_R = {"vector": "horse", "palette": {"rider": {"headgear": "montefortino", "tunic": "#a8322b", "quilt": "#7a2a20", "trousers": "#dca27c", "footwear": "caligae"}}}
HORSE_I = {"vector": "horse", "palette": {"coat": "#5a4030", "rider": {"headgear": "none", "tunic": "#d8c7a2", "hair": "#2e2219"}}}
SHIP_R = {"vector": "ship", "palette": {}}
SHIP_P = {"vector": "ship", "palette": {"sail_band": "#3a3f7a", "helmet": "#8b8780", "hull": "#5a4030"}}
PA2 = PA  # painted backgrounds
CAMP, FIELD, SEA, ROAD = PA + 'campamento.json', PA + 'campo.json', PA + 'mar.json', PA + 'camino.json'
SENATE = G + 'bg_senado_blur.png'


def act(p, x, g, h, kind, t=0.0, flip=False, **k):
    an = dict(type=kind, **k.pop('anim', {}))
    return {"puppet": p, "anim": an, "height": h, "path": [[x, g], [x, g]], "t_off": t, **({'flip': True} if flip else {}), **k}


def run(p, x0, x1, g, h, t=0.0, steps=2.0, **k):
    return {"puppet": p, "anim": {"type": "walk", "steps": steps, "hip": 24, "knee": 36, "arm": 18, "arm_f": .3}, "height": h,
            "path": [[x0, g], [x1, g]], "move_ease": "linear", "t_off": t, **({'flip': True} if x1 < x0 else {}), **k}


def horse(p, x0, x1, g, h, kind='gallop', **k):
    return {"puppet": p, "anim": {"type": kind}, "height": h, "path": [[x0, g], [x1, g]], "move_ease": "linear", **({'flip': True} if x1 < x0 else {}), **k}


def ship(p, x0, x1, g, h, t=0.0, **k):
    return {"puppet": p, "anim": {"type": "row", "speed": .55}, "height": h, "path": [[x0, g], [x1, g]], "move_ease": "linear", "t_off": t,
            **({'flip': True} if x1 < x0 else {}), **k}


DUST = {"type": "motes", "box": [0, .55, 1, 1], "count": 26, "size": .004, "color": "#cdb486", "alpha": .55, "front": True}


def dig_site(n=6, extra=()):
    """Legionaries digging the siege ditch, hammering the stockade, carrying earth."""
    L = [act(HAMMERER, .1 + .17 * i, .63, .17, 'hammer', t=.37 * i) for i in range(6)]
    L += [act(DIGGER if i % 2 == 0 else SHOVELER, .07 + .86 * i / max(1, n - 1), .83, .3, 'dig' if i % 2 == 0 else 'hoe', t=.53 * i, flip=i % 3 == 2) for i in range(n)]
    L += [run(SHOVELER, -.1, .55, .99, .42, t=.2, steps=1.6)]
    return L + list(extra)


def farm(extra=()):
    return [act(FARMER, .62, .64, .17, 'hoe', t=.3), act(FARMER, .78, .66, .19, 'hoe', t=.9, flip=True),
            act(FARMER, .3, .75, .27, 'hoe', t=0), act(FARMER, .52, .78, .29, 'hoe', t=1.1),
            act(FARMER, .86, .95, .42, 'hoe', t=.6, flip=True)] + list(extra)


def senate(n=4, kinds=('argue', 'point', 'gesture', 'argue')):
    xs = [.16, .36, .64, .84][:n]
    return [act(SEN if i % 2 else SEN2, x, .97, .58 + .04 * (i % 2), kinds[i % len(kinds)], t=.4 * i, flip=x > .5, anim={'speed': .8 + .15 * i}) for i, x in enumerate(xs)]


def fleet(p=SHIP_R, leaving=False, n=3):
    if leaving:
        return [ship(p, .8 - .25 * i, -.25 - .25 * i, .66 + .1 * i, .16 + .08 * i, t=.3 * i) for i in range(n)]
    return [ship(p, -.15 - .25 * i, .55 - .2 * i, .66 + .1 * i, .16 + .08 * i, t=.3 * i) for i in range(n)]


def hillmen(pts, kind='throw', h=.16, a0=0.0, near=False):
    if near:  # cantabria: put them on the near slope, bigger
        pts = [(x, .8 + (y - .6) * .6) for x, y in pts]; h = max(h, .26)
    return [act(SPEAR, x, y, h, kind, t=.37 * i, flip=x > .5, appear=a0 + .25 * i, pop=True, anim={'offset': .17 * i}) for i, (x, y) in enumerate(pts)]


def R(a, b, bg, cam='push', layers=(), fx=None, split=None, part=None):
    """Replace the shot for line a (or its second half when part=1); insert it when missing."""
    new = dict(a=a, b=b, bg=bg, cam=CAM[cam] if isinstance(cam, str) else cam, layers=list(layers), fx=fx, split=split, extra={'part': 1} if part else {})
    for i, sh in enumerate(SHOTS):
        if sh['a'] == a and bool(sh['extra'].get('part')) == bool(part):
            SHOTS[i] = new; return
    j = max(i for i, sh in enumerate(SHOTS) if sh['a'] == a)
    SHOTS.insert(j + 1, new)


CARD_BG = {}  # dark text cards: an action scene shows through the veil instead of a map

# P2
R(20, 20, CLEAN, at('emporion', 1.35), [line([[.99, .30], [.88, .27], PT['emporion']], dash=[.02, .01], draw=1.6), T('Emporion (Ampurias)', appear=.6, pop=True)], split=.42)
R(20, 20, SEA, 'push', fleet() + [T('dos legiones desembarcan', pop=True)], part=1)
R(22, 22, PA + 'plano.json', 'push', [act(LEG, .2 + .085 * i, .74 + .1 * (j % 2), .22 + .03 * (j % 2), 'idle', t=.3 * i + j) for j in range(2) for i in range(8)] +
  [T('¿Conquistar Hispania?', pop=True), STAMP('NO', y=.5, appear=2.6, size=.1)])
R(26, 26, PA + 'cantabria.json', 'push', [act(MINER, .2 + .14 * i, .84 + .04 * (i % 2), .3, 'dig', t=.45 * i, flip=i % 2 == 1) for i in range(5)] +
  [act(PUNIC, .88, .95, .4, 'point'), T('plata · puertos · Cartago Nova', pop=True)])
R(29, 29, ROAD, 'panlr', column(LEG, 8, .45, .9, .28) + [horse(HORSE_R, -.3, 1.2, .78, .3)] + [T('Hispania: un frente de la guerra', pop=True)], fx=[DUST])
R(31, 31, PA + 'segeda.json', 'push', [run(LEG, -.1 - .09 * i, .7 - .09 * i, .9 + .03 * (i % 2), .3, t=.2 * i, steps=3.2) for i in range(7)] +
  [T('209 antes de Cristo · ataque por sorpresa', pop=True), STAMP('ROMA', y=.45, appear=2.6, size=.09)], fx=[DUST])
R(33, 33, ROAD, 'push', [run(LEG, -.05 - .12 * i, .5 - .12 * i, .9, .3, t=.4 * i, steps=1.1) for i in range(4)] +
  [act(V(LEG, prop='none'), .72, .93, .3, 'sit'), act(V(LEG, prop='none'), .84, .95, .32, 'sit', t=.7, flip=True), T('heridos junto al Guadalquivir', pop=True)])
R(36, 37, SEA, 'still', fleet(SHIP_P, leaving=True) + [T('Cartago se fue…', y=.12, pop=True, box='#3a3f7aee'), T('…Roma no', y=.24, appear=2.1, pop=True, box='#a8322bee')])
# P2 end / P3
CARD_BG[41] = (PA + 'cantabria.json', hillmen([(.15, .62), (.3, .58), (.5, .6), (.7, .57), (.86, .62)], 'idle', .2, near=True))
R(42, 42, FIELD, 'panlr', farm([run(LEG, -.1 - .1 * i, .5 - .1 * i, .58, .13, t=.3 * i) for i in range(5)]) + [T('Roma: la costa y algunos valles', pop=True)])
R(46, 46, PA + 'cantabria.json', 'panlr', column(LEG, 7, .4, .9, .22) + [T('una de las tierras más montañosas de Europa', size=.06, pop=True)])
R(47, 47, PA + 'meseta_march.json', 'push', [run(LEG, .1 - .1 * i, .55 - .1 * i, .86, .26, t=.3 * i, steps=1.3) for i in range(6)] +
  [T('la meseta: fría en invierno · abrasadora en verano', size=.055, pop=True)], fx=[DUST])
# P4
CARD_BG[53] = (SENATE, senate(2, ('idle', 'idle')))
R(55, 55, PA + 'segeda.json', 'still', [run(LEG, -.1 - .1 * i, .45 - .1 * i, .93, .3, t=.3 * i) for i in range(5)] + [T('146 antes de Cristo: cae Cartago', pop=True)],
  fx=[{"type": "smoke", "points": [[.35, .58, 1.2], [.5, .56, 1.4], [.62, .58, 1.1]], "rate": 6, "life": 5, "size": .03, "rise": .05, "drift": .015, "alpha": .7,
       "color": "#4a4644", "color_top": "#9a948e", "front": True}])
CARD_BG[56] = (PA + 'cantabria.json', hillmen([(.2, .64), (.4, .6), (.6, .62), (.8, .6)], 'idle', .2, near=True))
R(58, 58, PA + 'cantabria.json', 'pull', hillmen([(.1, .66), (.24, .62), (.38, .65), (.52, .6), (.66, .64), (.8, .61), (.92, .66)], 'cheer', .2, near=True) +
  [T('decenas de pueblos · cientos de ciudades', size=.06, pop=True)])
R(59, 59, PA + 'plano.json', 'still', [act(SEN, .3, .9, .4, 'gesture'), act(SPEAR, .48, .9, .38, 'idle', flip=True), act(SPEAR, .56, .92, .4, 'idle', flip=True, t=.5),
  act(SPEAR, .82, .9, .36, 'idle', flip=True, t=.9, appear=1.6, pop=True), T('un tratado ≠ la ciudad vecina', pop=True)])
R(60, 60, PA + 'valle.json', 'push', [act(LEG, .3 + .08 * i, .9 + .02 * (i % 2), .22, 'cheer', t=.3 * i) for i in range(5)] +
  [T('victoria en el Ebro…', pop=True), T('…nada en el Tajo', y=.22, appear=2.0, pop=True)])
CARD_BG[61] = (PA + 'valle.json', [run(LEG, .3 - .05 * i, .5 - .05 * i, .92, .2, t=.3 * i, steps=1.6) for i in range(5)])
R(66, 66, SENATE, 'still', [act(SEN, .5, .97, .62, 'point'), T('Otros lo entendieron mejor', y=.12, size=.075, pop=True)])
R(68, 69, FIELD, 'push', farm() + [dict(counter=[0, 25], fmt='{} años de paz', count=[.5, 3.0], x=.5, y=.12, size=.075, box='#3f8f5cee', color='#f5ecd2')])
CARD_BG[71] = (FIELD, farm())
# P5
R(73, 73, SENATE, 'still', [act(SEN, .5, .97, .66, 'gesture'), T('mandato: 1 año', pop=True)])
CARD_BG[75] = (SENATE, senate(4))
R(80, 80, ROAD, 'push', [act(SEN2, .25, .95, .45, 'point'), act(LEG, .12, .93, .4, 'idle')] +
  [act(SPEAR, .5 + .1 * i, .9 + .02 * (i % 2), .3, 'idle', flip=True, t=.4 * i) for i in range(5)] + [T('150 antes de Cristo · Galba promete tierras', pop=True)])
CARD_BG[82] = (PA + 'plano.json', [act(V(IBER, prop='none'), .2 + .15 * i, .85, .2, 'sit', t=.3 * i) for i in range(5)])
R(83, 83, SENATE, 'still', senate(2, ('cheer', 'cheer')) + [STAMP('ABSUELTO', appear=.9)])
# P6
R(87, 88, PA + 'valle.json', 'still', [walker(LEG, .38 - i * .04, .5 - i * .04, .96 - i * .05, .2 - i * .02, i % 3, steps=1.6) for i in range(5)] +
  hillmen([(.15, .4), (.85, .36), (.25, .55), (.75, .58)], 'throw', .12, 1.4) +
  [T('sin grandes batallas', pop=True, disappear=2.3), T('atacaba y desaparecía', appear=2.3, pop=True)])
R(90, 90, PA + 'plano.json', 'panlr', column(LEG, 6, .6, .84, .22) + hillmen([(.82, .7), (.9, .72)], 'throw', .15, .6) + [T('golpeaba sus caravanas', pop=True)])
R(91, 91, PA + 'cantabria.json', 'panrl', [run(SPEAR, -.05 - .07 * i, .85 - .07 * i, .66 + .015 * (i % 2), .17, t=.3 * i, steps=2.8) for i in range(6)] +
  [T('cada camino · cada río', pop=True)])
R(93, 93, PA + 'valle.json', 'still', [act(LEG, .4 + .05 * i, .9 + .03 * (i % 2), .2, 'idle', t=.4 * i) for i in range(5)] +
  hillmen([(.1, .34), (.2, .45), (.3, .58), (.72, .6), (.82, .45), (.9, .33)], 'idle', .14, .3) + [T('140 antes de Cristo · ejército romano rodeado', size=.06, pop=True)])
CARD_BG[96] = (PA + 'cantabria.json', hillmen([(.3, .62), (.7, .6)], 'idle', .2, near=True))
CARD_BG[100] = (SENATE, senate(2, ('argue', 'point')))
R(102, 103, PA + 'cantabria.json', 'pull', hillmen([(.12, .66), (.26, .62), (.4, .65), (.55, .6), (.7, .64), (.85, .61)], 'cheer', .2, .3, near=True) +
  [T('cada promesa rota, un enemigo nuevo', size=.06, pop=True)])
# P7
R(104, 104, PA + 'segeda.json', 'push', hillmen([(.2, .9), (.38, .92), (.75, .9)], 'throw', .3) + [T('en el interior: otra guerra', pop=True)],
  fx=[{"type": "smoke", "points": [[.4, .58, 1.0], [.6, .57, 1.2]], "rate": 5, "life": 5, "size": .03, "rise": .05, "drift": .015, "alpha": .6,
       "color": "#4a4644", "color_top": "#9a948e", "front": True}])
R(105, 105, PA + 'segeda.json', 'push', [act(SHOVELER if i % 2 else MINER, .14 + .15 * i, .88 + .03 * (i % 2), .3, 'hoe' if i % 2 else 'dig', t=.5 * i, flip=i == 4) for i in range(5)] +
  [act(V(IBER, prop='hammer'), .9, .95, .36, 'hammer', flip=True), T('154 antes de Cristo · Segeda amplía sus murallas', size=.06, pop=True)], fx=[DUST])
CARD_BG[107] = (SENATE, senate(4, ('argue', 'argue')))
R(110, 110, PA + 'meseta_march.json', 'panlr', column(LEG, 9, .55, .86, .26, gap=.09) + [horse(HORSE_R, -.4, 1.3, .8, .24)] + [T('¡prisa por llegar a Hispania!', pop=True)])
R(115, 115, SENATE, 'push', senate(3, ('point', 'gesture', 'argue')) + [T('una guerra en Hispania movió el calendario de Roma', size=.05, pop=True)])
R(120, 120, SENATE, 'still', [run(TOGA, .5 + i * .08, .9 + i * .08, .95, .5, t=.3 * i, steps=1.6) for i in range(3)] +
  [act(SEN, .25, .97, .6, 'argue')] + [T('151 antes de Cristo · nadie quiere ir a Hispania', size=.06, pop=True)])
R(121, 122, SENATE, 'still', senate(2, ('argue', 'point')) + [T('hasta los oficiales buscaban excusas', size=.06, pop=True, disappear=2.5),
                                                              STAMP('HISPANIA = CASTIGO', size=.08, appear=2.5)])
CARD_BG[123] = (CAMP, dig_site(4))
R(128, 129, PA + 'plano.json', 'push', [act(SWORD, .2 + .085 * i, .74 + .1 * (j % 2), .22 + .03 * (j % 2), 'throw' if j else 'gesture', t=.15 * i, anim={'speed': .9}) for j in range(2) for i in range(8)] +
  [act(SEN2, .1, .97, .4, 'point')] + [T('primero: disciplina', pop=True)])
R(130, 130, CAMP, 'push', dig_site(6) + [T('muralla de 9 km · 7 campamentos', size=.06, pop=True)], fx=[DUST], split=.5)
R(130, 130, G + 'numancia_base.png', 'still', [full(G + 'numancia_wall.png', wipe='right', wipe_time=2.0), full(G + 'numancia_camps.png', appear=2.2, fade=.6)], part=1)
R(137, 137, CAMP, 'pull', [act(LEG, .12 + .11 * i, .96, .34, 'idle', t=.4 * i) for i in range(8)] +
  [dict(counter=[154, 133], fmt='{} antes de Cristo', count=[1.0, 4.5], x=.5, y=.12, size=.075, box=BOX, color='#f5ecd2'), STAMP('20 AÑOS', y=.45, size=.09, appear=4.6)])
# P8
R(140, 141, PA + 'plano.json', 'push', [run(LEG, -.1 - .08 * i, .38 - .08 * i, .88, .26, t=.3 * i, steps=2.2) for i in range(5)] +
  [run(V(LEG, shield='#2c4a7a', plume='#2c4a7a'), 1.1 + .08 * i, .62 + .08 * i, .88, .26, t=.3 * i, steps=2.2) for i in range(5)] +
  [T('siglo I antes de Cristo: guerras civiles', pop=True), STAMP('ROMA vs ROMA', y=.45, size=.08, appear=3.6)], fx=[DUST])
R(147, 147, SEA, 'push', fleet(n=4) + [T('29 antes de Cristo: Roma, casi dueña del Mediterráneo', size=.055, pop=True)])
R(150, 150, ROAD, 'still', [horse(HORSE_R, .9, .3, .9, .36, 'trot')] + [run(LEG, 1.1 + .12 * i, .5 + .12 * i, .92, .3, t=.3 * i, steps=1.4) for i in range(3)] +
  [T('Augusto enferma · se retira a Tarraco', size=.06, pop=True)])
R(151, 151, SEA, 'push', fleet(n=3) + [T('por tierra y por mar', pop=True)], split=.5)
R(151, 151, PA + 'cantabria.json', 'panlr', column(LEG, 8, .5, .92, .24) + [T('10 años de lucha', pop=True)], part=1)
R(153, 154, CAMP, 'push', [act(LEG, .1 + .1 * i, .96, .34, 'idle', t=.37 * i) for i in range(9)] +
  [T('Roma no se fió', pop=True), T('legiones durante siglos', y=.24, appear=1.8, pop=True)])
CARD_BG[156] = (CAMP, dig_site(4))
# P9
R(162, 163, FIELD, 'push', farm() + [T('no fue guerra sin parar', pop=True, disappear=3.1), T('hubo décadas de paz', appear=3.1, pop=True, box='#3f8f5cee')])
CARD_BG[165] = (FIELD, farm())
R(167, 167, PA + 'segeda.json', 'push', [run(SEN if i % 2 else SEN2, -.1 - .15 * i, .6 - .15 * i, .93, .36, t=.4 * i, steps=1.4) for i in range(3)] +
  [act(FARMER, .82, .95, .38, 'hoe', flip=True), T('de las más romanas del imperio', pop=True)])
CARD_BG[175] = (ROAD, column(LEG, 8, .45, .9, .28))
REASON_BG = {'I': (PA + 'cantabria.json', column(LEG, 7, .4, .9, .22)), 'II': (PA + 'cantabria.json', hillmen([(.15, .64), (.35, .6), (.55, .63), (.75, .6), (.9, .64)], 'idle', .2, near=True)),
             'III': (SENATE, senate(4)), 'IV': (PA + 'valle.json', [walker(LEG, .38 - i * .04, .5 - i * .04, .96 - i * .05, .2 - i * .02, i % 3, steps=1.6) for i in range(5)] +
                                                 hillmen([(.15, .4), (.85, .36), (.25, .55), (.75, .58)], 'throw', .12)),
             'V': (PA + 'plano.json', [act(LEG, .15 + .08 * i, .88, .26, 'throw', t=.3 * i) for i in range(4)] + [act(V(LEG, shield='#2c4a7a', plume='#2c4a7a'), .6 + .08 * i, .88, .26, 'throw', t=.3 * i + .2, flip=True) for i in range(4)])}
for a_, n_ in ((45, 'I'), (52, 'II'), (72, 'III'), (86, 'IV'), (138, 'V'), (139, 'V'), (157, 'I'), (158, 'II'), (159, 'III'), (160, 'IV'), (161, 'V')):
    CARD_BG.setdefault(a_, REASON_BG[n_])
for sh in SHOTS:  # dark cards: put the matching action scene behind the veil
    if sh['a'] in CARD_BG and sh['bg'] in (CLEAN, BASE) and any(L is DARK for L in sh['layers']):
        bg, people = CARD_BG[sh['a']]; sh['bg'] = bg
        sh['layers'] = [L for L in sh['layers'] if L is not DARK]
        sh['layers'] = people + [DARK] + sh['layers']

# P0 (built in build/p0): replace its map shots with action, keep its text and timing
P0_OVR = {
    'S002': (ROAD, dict(zoom_start=1.0, zoom=1.05), column(LEG, 9, .5, .9, .28) + [horse(HORSE_R, -.25, .75, .8, .32, 'trot'), T('58 antes de Cristo · César entra en la Galia', y=.14, size=.065, pop=True)], [DUST]),
    'S005': (SEA, dict(zoom_start=1.0, zoom=1.06), fleet() + [T('218 antes de Cristo', pop=True)], None),
    'S007': (PA + 'cantabria.json', dict(zoom_start=1.0, zoom=1.05), column(LEG, 8, .45, .92, .24) + [DARK, T('≈ 200 AÑOS', y=.5, size=.15, pop=True, box='#a8322bee')], None),
    'S013': (PA + 'valle.json', dict(zoom_start=1.0, zoom=1.06), [walker(LEG, .38 - i * .04, .5 - i * .04, .96 - i * .05, .2 - i * .02, i % 3, steps=1.6) for i in range(5)] +
             hillmen([(.15, .4), (.85, .36), (.25, .55), (.75, .58)], 'throw', .12, .3) + [T('¿POR QUÉ?', y=.5, size=.16, pop=True, box='#a8322bee')], None),
    'S014': (PA + 'plano.json', None, [act(LEG, .2 + .085 * i, .78, .24, 'idle', t=.3 * i) for i in range(8)] + ['keep'], None),
    'S015': (PA + 'plano.json', None, [act(LEG, .2 + .085 * i, .78, .24, 'idle', t=.3 * i) for i in range(8)] + ['keep'], None),
    'S016': (SENATE, None, senate(4) + ['keep'], None),
}


def apply_p0(scenes):
    for sc in scenes:
        o = P0_OVR.get(sc['id'])
        if not o:
            continue
        bg, cam, layers, fx = o; sc['background'] = bg
        if cam:
            sc.update(cam); sc.pop('focus_x', None); sc.pop('focus_y', None)
        if layers == 'keep_dark':
            continue
        if layers and layers[-1] == 'keep':  # people behind the existing dark veil + seals
            sc['layers'] = layers[:-1] + sc['layers']
        else:
            sc['layers'] = layers
        if fx:
            sc['fx'] = fx


# ---------- assemble -------------------------------------------------------------------
def build():
    p0 = json.loads((EP / 'build' / 'p0' / 'project_p0.json').read_text(encoding='utf-8'))
    scenes = p0['scenes']; apply_p0(scenes)
    for i, sh in enumerate(SHOTS):
        t0, t1 = LINES[sh['a']]['start'], LINES[sh['b']]['end']
        if sh['split'] is not None:
            t1 = t0 + (t1 - t0) * sh['split']
        if sh['extra'].get('part') == 1:  # second half of a split line
            t0 = scenes[-1]['end']
        sc = dict(id=f"L{sh['a']:03d}" + (f"-{sh['b']:03d}" if sh['b'] != sh['a'] else '') + ('b' if sh['extra'].get('part') == 1 else ''),
                  start=round(t0, 3), end=round(t1, 3), background=sh['bg'], layers=sh['layers'], **sh['cam'])
        if sh['fx']:
            sc['fx'] = sh['fx']
        for L in sc['layers']:  # left-align character-side captions so long names never leave the frame
            if ('text' in L or 'counter' in L) and L.get('x', .5) < .45 and not L.get('world') and not L.get('fixed'):
                L['anchor'] = 'lm'; L['x'] = .04
                if any('CHR_' in str(M_.get('image', '')) for M_ in sc['layers']):
                    L['max_w'] = .5  # keep clear of the character on the right
        scenes.append(sc)
    for sc in scenes:
        sc['background'] = sc['background'].replace('bg_iberia_blur.png', 'bg_paisaje_blur.png').replace(G + 'bg_blur.png', G + 'bg_senado_blur.png')
    scenes[0]['start'] = 0.0; scenes[-1]['end'] = 752.205
    for a, b in zip(scenes, scenes[1:]):  # close any rounding gaps
        b['start'] = a['end']
    proj = dict(width=1920, height=1080, fps=25, language='es', audio='mix_full.wav', lip='rms', subtitles='../subtitles.srt', scenes=scenes)
    (HERE / 'project_full.json').write_text(json.dumps(proj, ensure_ascii=False, indent=1), encoding='utf-8')
    # SFX: P0 cues + a pop on every stamp/pop text that starts a shot, whoosh on map/scene changes between parts
    cues = json.loads((EP / 'build' / 'p0' / 'sfx_p0.json').read_text())
    for sc in scenes[len(p0['scenes']):]:
        for L in sc['layers']:
            if L.get('pop') and ('text' in L) and L.get('box', '').startswith('#a8322b'):
                cues.append({"t": round(sc['start'] + L.get('appear', 0), 2), "file": "../../../EP001_pilot_constantinopla_1min/audio/sfx/pop.wav", "db": -9})
    for pid_start in (55.31, 61.55, 171.59, 204.36, 286.98, 337.71, 416.10, 567.55, 671.95):
        cues.append({"t": pid_start, "file": "../../../EP001_pilot_constantinopla_1min/audio/sfx/whoosh.wav", "db": -10})
    (HERE / 'sfx_full.json').write_text(json.dumps(sorted(cues, key=lambda c: c['t']), indent=1))
    d = [s['end'] - s['start'] for s in scenes]
    print(f'{len(scenes)} scenes, {scenes[-1]["end"]:.1f} s, shot {min(d):.1f}-{max(d):.1f} s, {len(cues)} sfx')


if __name__ == '__main__':
    build()
