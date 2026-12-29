"""Map overlays for EP003 parts P2-P9 (Natural Earth projection via engine.geomap)."""
import json, sys
from pathlib import Path
sys.path.insert(0, r'D:/claude/unfolded-history-studio-v2')
from engine.geomap import overlay, render, project
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
BASE = json.loads((HERE / 'iberia_clean.json').read_text(encoding='utf-8'))
MED = json.loads((HERE / 'mediterraneo.json').read_text(encoding='utf-8'))


def ov(name, regions=(), places=(), labels=(), base=BASE, partition=None):
    spec = dict(bbox=base['bbox'], size=base.get('size', [1920, 1080]), regions=list(regions), places=list(places), labels=list(labels), compass=False)
    if partition:
        spec['partition'] = partition
    overlay(spec).save(HERE / f'{name}.png'); print(name)


R = lambda poly, color='#a8322b', alpha=.42, **k: dict(poly=poly, color=color, alpha=alpha, smooth=k.pop('smooth', 2), **k)
P = lambda name, lon, lat, kind='city', dx=1, dy=0, sub=None, size=26: dict(name=name, lon=lon, lat=lat, kind=kind, dx=dx, dy=dy, size=size, **({'sub': sub} if sub else {}))
L = lambda text, lon, lat, size=30, style='region', angle=0: dict(text=text, lon=lon, lat=lat, size=size, style=style, angle=angle)

CARTAGO = [[0.9, 40.8], [0.2, 40.9], [-0.8, 40.0], [-2.0, 39.2], [-3.8, 38.7], [-5.6, 38.3], [-7.3, 37.6], [-7.4, 37.0], [-6.3, 36.7], [-5.6, 35.9], [-2.2, 36.5], [-0.6, 37.4], [0.5, 38.7], [0.2, 39.6], [0.8, 40.4]]
CITERIOR = [[3.3, 42.45], [2.0, 42.3], [0.6, 41.9], [-0.6, 41.2], [-1.2, 40.2], [-1.9, 38.9], [-2.4, 37.4], [-1.6, 37.3], [-0.6, 37.4], [0.5, 38.7], [0.2, 39.6], [1.0, 40.6], [2.4, 41.3], [3.6, 41.9]]
ULTERIOR = [[-2.4, 37.4], [-1.9, 38.2], [-3.8, 38.4], [-5.6, 38.2], [-6.9, 37.7], [-7.0, 36.9], [-5.6, 35.9], [-2.2, 36.5]]

if __name__ == '__main__':
    ov('ov_cartago', [R(CARTAGO, '#3a3f7a', .45)], [P('Cartago Nova', -0.98, 37.6, dy=1, dx=1)], [L('CARTAGO', -3.6, 37.6, 40)])
    ov('ov_aniba', [], [P('Cartago Nova', -0.98, 37.6, dy=1, dx=1)])
    ov('ov_ilipa', [], [P('Ilipa', -5.98, 37.52, 'battle', dx=1, dy=-1), P('Itálica', -6.04, 37.44, dx=-1, dy=1)])
    ov('ov_italica', [], [P('Itálica', -6.04, 37.44, dx=1, dy=-1, sub='Santiponce', size=34)])
    ov('ov_provincias', [R(CITERIOR, '#a8322b', .45), R(ULTERIOR, '#d07a2e', .5)], [],
       [L('HISPANIA CITERIOR', 0.0, 40.3, 26, angle=-52), L('HISPANIA ULTERIOR', -4.6, 37.25, 24)])
    ov('ov_libre', [R(CITERIOR, '#a8322b', .45), R(ULTERIOR, '#a8322b', .45)], [], [L('L I B R E', -5.0, 40.6, 70, 'people')])
    ov('ov_meseta', [R([[-6.3, 42.2], [-3.0, 42.0], [-1.6, 41.3], [-2.0, 39.6], [-3.0, 38.6], [-5.2, 38.6], [-6.6, 39.6], [-6.8, 41.4]], '#c89a3a', .35)], [], [L('MESETA', -3.8, 40.2, 50, 'people')])
    ov('ov_ebro_tajo', [], [P('valle del Ebro', -0.6, 41.7, 'battle', dx=1, dy=-1), P('pueblos del Tajo', -5.0, 39.75, 'city', dx=-1, dy=1)])
    ov('ov_cauca', [], [P('Cauca', -4.52, 41.22, 'battle', dx=1, dy=-1, sub='Coca, Segovia', size=30)])
    ov('ov_lusitania', [], [], [L('LUSITANIA', -7.6, 39.9, 40)], partition=None)
    ov('ov_segeda', [], [P('Segeda', -1.55, 41.32, 'city', dx=1, dy=1, sub='cerca de Calatayud', size=30)])
    ov('ov_numancia', [], [P('Numancia', -2.44, 41.81, 'city', dx=1, dy=-1, sub='Soria', size=34)])
    ov('ov_civiles', [], [P('Osca', -0.41, 42.14, 'city', dx=1, dy=-1, sub='Huesca'), P('Ilerda', 0.62, 41.62, 'battle', dx=1, dy=1, sub='49 antes de Cristo'),
                          P('Munda', -4.9, 37.4, 'battle', dx=1, dy=1, sub='45 antes de Cristo')])
    ov('ov_tarraco', [], [P('Tarraco', 1.25, 41.12, 'city', dx=1, dy=1, sub='Tarragona', size=32)])
    ov('ov_leon', [], [P('LEGIO VII', -5.57, 42.6, 'camp', dx=1, dy=-1, sub='León', size=32)])
    ov('ov_final', [], [P('Emerita Augusta', -6.34, 38.92, 'city', dx=1, dy=-1, sub='Mérida', size=30), P('Itálica', -6.04, 37.44, dx=1, dy=1, size=28),
                        P('León', -5.57, 42.6, 'camp', dx=1, dy=-1, size=28)])
    # peoples subsets, reusing the atlas partition
    pu = json.loads((HERE / 'pueblos.json').read_text(encoding='utf-8'))
    for name, groups in (('ov_lusitanos', ['Lusitanos']), ('ov_vacceos', ['Vacceos']), ('ov_norte', ['Cántabros', 'Astures']),
                         ('ov_celtiberos_b', ['Celtíberos'])):
        part = json.loads(json.dumps(pu['partition']))
        for s in part['seeds']:
            s['alpha'] = .5 if s['group'] in groups else 0.0
        labs = [l for l in pu['labels'] if l['text'] in groups]
        ov(name, labels=labs, partition=part)
    # hundreds of towns: dots sampled inside the peninsula
    mask = np.asarray(Image.open(HERE / 'pueblos.png').getchannel('A')) > 0
    rng = np.random.default_rng(7); img = Image.new('RGBA', (1920, 1080)); d = ImageDraw.Draw(img)
    mask[990:, :] = False; mask[:, :150] = False
    ys, xs = np.nonzero(mask); pick = rng.choice(len(xs), 260, replace=False)
    for i in pick:
        x, y = xs[i], ys[i]; r = rng.uniform(3, 5.5)
        d.ellipse((x - r - 1.5, y - r - 1.5, x + r + 1.5, y + r + 1.5), fill=(52, 40, 32, 255)); d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 226, 190, 255))
    img.save(HERE / 'ov_ciudades.png'); print('ov_ciudades')
    # Mediterranean: Macedonia
    ov('med_macedonia', [R([[19.3, 42.2], [23.5, 41.8], [24.6, 40.6], [22.6, 39.4], [20.2, 39.6]], alpha=.5)], [], [L('MACEDONIA', 22.0, 42.9, 26), L('168 antes de Cristo', 22.0, 38.6, 22)], base=MED)
    # projected helper coordinates for the shot builder
    pts = {n: [round(v, 4) for v in project(BASE, lo, la)] for n, lo, la in (
        ('emporion', 3.12, 42.13), ('cartago_nova', -0.98, 37.6), ('ilipa', -5.98, 37.52), ('italica', -6.04, 37.44), ('cauca', -4.52, 41.22),
        ('segeda', -1.55, 41.32), ('numancia', -2.44, 41.81), ('osca', -0.41, 42.14), ('ilerda', 0.62, 41.62), ('munda', -4.9, 37.4),
        ('tarraco', 1.25, 41.12), ('leon', -5.57, 42.6), ('emerita', -6.34, 38.92), ('segisama', -4.1, 42.35), ('cantabria', -4.2, 43.1),
        ('burdigala', -0.6, 44.84), ('lusitania', -7.6, 39.9), ('meseta', -3.8, 40.2), ('roma_med', 12.48, 41.9))}
    pts['med'] = {n: [round(v, 4) for v in project(MED, lo, la)] for n, lo, la in (('cartago', 10.32, 36.85), ('roma', 12.48, 41.9), ('cartago_nova', -0.98, 37.6),
                                                                                  ('alpes', 7.0, 45.3), ('emporion', 3.12, 42.13), ('hispania', -4, 40))}
    (HERE / 'points.json').write_text(json.dumps(pts, indent=1), encoding='utf-8')
    print('points ok')
