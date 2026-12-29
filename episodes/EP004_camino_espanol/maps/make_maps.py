"""EP004 maps: base maps + overlays (Natural Earth via engine.geomap)."""
import json, sys
from pathlib import Path
sys.path.insert(0, r'D:/claude/unfolded-history-studio-v2')
from engine.geomap import overlay, render, project
HERE = Path(__file__).resolve().parent
RIV = ['Rhône', 'Rhine', 'Rhein', 'Saône', 'Po', 'Moselle', 'Meuse', 'Maas', 'Danube', 'Loire', 'Seine', 'Ebro', 'Tajo', 'Tejo', 'Duero', 'Inn', 'Adda', 'Scheldt', 'Escaut']
EUR = {"bbox": [-10.5, 35.5, 19.5, 55.5], "relief": .8, "rivers": RIV,
       "labels": [dict(text='FRANCIA', lon=2.3, lat=46.6, size=40, style='region'), dict(text='ESPAÑA', lon=-4.6, lat=38.9, size=40, style='region'),
                  dict(text='INGLATERRA', lon=-1.6, lat=52.6, size=26, style='region'), dict(text='SACRO IMPERIO', lon=11.0, lat=50.6, size=30, style='region'),
                  dict(text='ITALIA', lon=11.6, lat=44.0, size=26, style='region', angle=-35), dict(text='Mar Mediterráneo', lon=5.5, lat=39.0, size=30, style='sea'),
                  dict(text='Océano Atlántico', lon=-8.0, lat=47.0, size=30, style='sea'), dict(text='Mar del Norte', lon=3.5, lat=54.4, size=26, style='sea')],
       "places": [dict(name='Madrid', lon=-3.70, lat=40.42, dx=1, dy=1), dict(name='Milán', lon=9.19, lat=45.46, dx=1, dy=1), dict(name='Bruselas', lon=4.35, lat=50.85, dx=1, dy=-1),
                  dict(name='París', lon=2.35, lat=48.86, dx=1, dy=0), dict(name='Londres', lon=-0.12, lat=51.5, dx=-1, dy=0)],
       "title": ["Europa", "1566"], "note": "Costa y ríos actuales · fronteras aproximadas"}
CAM = {"bbox": [2.8, 44.2, 10.4, 51.75], "relief": .9, "rivers": RIV,
       "labels": [dict(text='FRANCIA', lon=3.6, lat=47.6, size=38, style='region'), dict(text='SACRO IMPERIO', lon=9.2, lat=49.6, size=30, style='region'),
                  dict(text='SUIZA', lon=8.2, lat=46.9, size=26, style='region'), dict(text='ALPES', lon=7.6, lat=45.9, size=30, style='range', angle=-20)],
       "places": [], "title": ["El Camino Español", "1567"], "note": "Costa y ríos actuales · fronteras aproximadas"}
R = lambda poly, color='#a8322b', alpha=.45, **k: dict(poly=poly, color=color, alpha=alpha, smooth=k.pop('smooth', 2), **k)
P = lambda name, lon, lat, kind='city', dx=1, dy=0, sub=None, size=26: dict(name=name, lon=lon, lat=lat, kind=kind, dx=dx, dy=dy, size=size, **({'sub': sub} if sub else {}))
L = lambda text, lon, lat, size=30, style='region', angle=0: dict(text=text, lon=lon, lat=lat, size=size, style=style, angle=angle)
ESP = [[-10, 44.6], [-1.8, 43.9], [-1.8, 43.4], [-0.5, 42.8], [1.4, 42.6], [3.2, 42.45], [4.7, 42.0], [4.7, 36.4], [-2, 36.4], [-5.3, 35.98], [-6.3, 36.3], [-7.45, 37.1],
       [-7.0, 38.0], [-7.3, 38.2], [-7.0, 38.8], [-7.3, 39.4], [-7.0, 39.6], [-6.9, 40.25], [-6.9, 41.0], [-6.2, 41.6], [-6.6, 41.95], [-8.1, 42.0], [-8.87, 41.87], [-10, 42.5]]
MILAN = [[8.5, 45.0], [8.6, 46.0], [9.3, 46.1], [9.9, 45.8], [10.2, 45.2], [9.6, 44.9], [8.9, 44.8]]
NAPOLES = [[13.1, 41.2], [13.6, 42.3], [13.9, 42.9], [15.0, 42.6], [19.0, 40.5], [18.8, 39.6], [16.3, 37.8], [15.5, 37.85], [15.5, 40.0], [14.0, 40.6]]
SICILIA = [[12.2, 38.45], [15.8, 38.45], [15.8, 36.5], [12.2, 36.5]]
CERDENA = [[7.9, 41.3], [10.0, 41.3], [10.0, 38.7], [7.9, 38.7]]
CONDADO = [[5.4, 47.9], [6.3, 47.95], [6.9, 47.5], [7.0, 47.3], [6.1, 46.5], [5.9, 46.3], [5.3, 46.4], [5.2, 46.9], [5.5, 47.3]]
PB = [[2.5, 51.1], [3.4, 51.6], [4.4, 52.1], [4.6, 53.4], [7.2, 53.45], [7.1, 52.2], [6.8, 51.9], [6.1, 51.2], [6.3, 50.3], [6.5, 49.5], [6.0, 49.45], [5.0, 49.8], [4.2, 49.95], [3.0, 50.7], [2.5, 50.9]]
SABOYA = [[5.6, 45.4], [5.75, 46.3], [6.8, 46.45], [7.1, 45.9], [7.15, 45.3], [6.6, 45.1], [6.0, 45.2]]
PIAMONTE = [[6.6, 45.1], [7.15, 45.3], [7.1, 45.9], [8.3, 45.95], [8.55, 45.2], [8.3, 44.6], [7.6, 44.2], [6.9, 44.4]]
LORENA = [[5.4, 49.0], [6.4, 49.45], [7.1, 49.1], [7.2, 48.5], [6.9, 48.1], [6.0, 48.2], [5.5, 48.6]]
SUIZA = [[6.0, 46.2], [6.9, 47.4], [8.6, 47.75], [9.6, 47.5], [9.5, 46.6], [8.9, 46.0], [8.0, 46.2], [7.0, 46.0]]
BRESSE = [[4.85, 46.62], [5.45, 46.62], [5.6, 46.25], [5.87, 46.15], [5.83, 45.62], [5.55, 45.65], [5.3, 45.95], [4.9, 46.0], [4.75, 46.3]]
FRAN = [[-4.8, 48.5], [-1.8, 43.4], [3.2, 42.45], [7.5, 43.8], [6.6, 45.1], [5.6, 45.4], [5.3, 46.4], [5.4, 47.9], [5.4, 49.0], [4.2, 49.95], [2.5, 51.1], [1.5, 51.1], [-1.5, 49.8]]
ROUTE = [('Milán', 9.19, 45.46), ('Turín', 7.68, 45.07), ('Susa', 7.05, 45.14), ('Mont Cenis', 6.90, 45.25), ('Lanslebourg', 6.88, 45.29), ('Saint-Jean', 6.35, 45.28),
         ('Chambéry', 5.92, 45.57), ('Yenne', 5.76, 45.70), ('Seyssel', 5.83, 45.96), ('Pontarlier', 6.35, 46.9), ('Besanzón', 6.02, 47.24), ('Gray', 5.59, 47.45),
         ('Nancy', 6.18, 48.69), ('Thionville', 6.17, 49.36), ('Luxemburgo', 6.13, 49.61), ('Namur', 4.87, 50.47), ('Bruselas', 4.35, 50.85)]
SEA = [(-3.42, 43.45), (-5.5, 44.8), (-6.1, 48.5), (-3.5, 49.7), (0.5, 50.3), (1.6, 50.9), (2.38, 51.06)]
MEDR = [(-0.98, 37.55), (1.5, 38.6), (4.5, 41.0), (7.0, 43.2), (8.93, 44.38)]
GOT = [(9.19, 45.46), (9.08, 45.8), (9.02, 46.19), (8.57, 46.56), (8.31, 47.05), (7.59, 47.56), (7.58, 48.03), (7.75, 48.58), (6.6, 49.3), (6.13, 49.61)]
VAL = [(9.19, 45.46), (9.37, 46.13), (9.87, 46.17), (10.37, 46.47), (10.57, 47.14), (9.9, 47.5), (8.7, 47.7), (7.58, 48.03), (7.75, 48.58), (6.6, 49.3), (6.13, 49.61)]


def ov(name, base, regions=(), places=(), labels=()):
    spec = dict(bbox=base['bbox'], size=[1920, 1080], regions=list(regions), places=list(places), labels=list(labels), compass=False)
    overlay(spec).save(HERE / f'{name}.png'); print(name)


if __name__ == '__main__':
    for n, sp in (('europa', EUR), ('camino', CAM)):
        (HERE / f'{n}.json').write_text(json.dumps(sp, ensure_ascii=False, indent=1), encoding='utf-8')
        if 'base' in sys.argv or len(sys.argv) == 1:
            render(sp).save(HERE / f'{n}.png'); print(n)
    red = '#a8322b'
    ov('ov_felipe', EUR, [R(x, red, .5) for x in (ESP, MILAN, NAPOLES, SICILIA, CERDENA, CONDADO, PB)],
       labels=[L('PAÍSES BAJOS', 5.2, 52.3, 22, 'people'), L('FRANCO CONDADO', 6.1, 47.0, 16, 'people'), L('NÁPOLES', 16.0, 40.6, 20, 'people'),
               L('SICILIA', 14.0, 37.2, 18, 'people'), L('CERDEÑA', 9.0, 40.0, 16, 'people', 80)])
    ov('ov_pb', EUR, [R(PB, red, .6)], labels=[L('PAÍSES BAJOS', 5.2, 52.3, 24, 'people')])
    ov('ov_francia', EUR, [R(FRAN, '#3a4f8a', .35)])
    ov('ov_aliados', CAM, [R(SABOYA, '#d07a2e', .45), R(PIAMONTE, '#d07a2e', .45), R(LORENA, '#c8a23a', .45), R(CONDADO, red, .5), R(MILAN, red, .5), R(PB, red, .5)],
       labels=[L('SABOYA', 6.4, 45.75, 22, 'people'), L('PIAMONTE', 7.7, 44.75, 20, 'people'), L('LORENA', 6.3, 48.55, 22, 'people'), L('FRANCO CONDADO', 6.1, 47.05, 18, 'people'),
               L('MILÁN', 9.3, 45.25, 18, 'people'), L('PAÍSES BAJOS', 4.7, 50.95, 22, 'people')])
    for key, poly, lab, col in (('piamonte', PIAMONTE, ('PIAMONTE', 7.7, 44.75), '#d07a2e'), ('saboya', SABOYA, ('SABOYA', 6.4, 45.75), '#d07a2e'),
                                ('condado', CONDADO, ('FRANCO CONDADO', 6.1, 47.05), red), ('lorena', LORENA, ('LORENA', 6.3, 48.55), '#c8a23a'),
                                ('pbc', PB, ('PAÍSES BAJOS', 4.7, 50.95), red), ('suiza', SUIZA, ('SUIZA', 8.2, 46.9), '#5a7a3a')):
        ov('ov_' + key, CAM, [R(poly, col, .55)], labels=[L(lab[0], lab[1], lab[2], 24, 'people')])
    ov('ov_bresse', CAM, [R(BRESSE, '#3a4f8a', .6)], [P('Lyon', 4.84, 45.76, dx=-1, dy=0)], [L('BRESSE y BUGEY', 5.0, 46.3, 18, 'people'), L('1601', 5.0, 46.05, 18, 'people')])
    ov('ov_paradas', CAM, [], [P(n, lo, la, size=22, dx=(-1 if n in ('Gray', 'Yenne') else 1)) for n, lo, la in ROUTE if n not in ('Thionville', 'Susa', 'Yenne', 'Seyssel', 'Saint-Jean', 'Mont Cenis')])
    ov('ov_mont', CAM, [], [P('Mont Cenis', 6.90, 45.25, 'battle', dx=-1, dy=1, sub='más de 2.000 m', size=26)])
    ov('ov_cierre', CAM, [], [P('Breisach', 7.58, 48.03, 'battle', dx=1, dy=0, sub='1638'), P('Rocroi', 4.52, 49.93, 'battle', dx=-1, dy=0, sub='1643')])
    ov('ov_dunas', EUR, [], [P('Las Dunas', 1.45, 51.2, 'battle', dx=1, dy=-1, sub='1639', size=26)])
    ov('ov_rocroi', EUR, [], [P('Rocroi', 4.52, 49.93, 'battle', dx=1, dy=1, sub='1643', size=26)])
    ov('ov_monzon', EUR, [], [P('Monzón', 0.19, 41.91, 'city', dx=1, dy=0, sub='1626', size=24), P('Valtelina', 9.87, 46.17, 'battle', dx=1, dy=-1, size=24)])
    ov('ov_aranjuez', EUR, [], [P('Aranjuez', -3.6, 40.03, 'city', dx=1, dy=1, size=24), P('Cartagena', -0.98, 37.6, 'port', dx=1, dy=1, size=24), P('Génova', 8.93, 44.41, 'port', dx=-1, dy=1, size=24)])
    pts = {'eur': {}, 'cam': {}}
    for key, sp in (('eur', EUR), ('cam', CAM)):
        for n, lo, la in ROUTE:
            pts[key][n] = [round(v, 4) for v in project(sp, lo, la)]
        for nm, seq in (('route', [(lo, la) for _, lo, la in ROUTE]), ('sea', SEA), ('med', MEDR), ('got', GOT), ('val', VAL)):
            pts[key][nm] = [[round(v, 4) for v in project(sp, lo, la)] for lo, la in seq]
        for n, lo, la in (('madrid', -3.7, 40.42), ('bruselas', 4.35, 50.85), ('milan', 9.19, 45.46), ('aranjuez', -3.6, 40.03), ('cartagena', -0.98, 37.6), ('genova', 8.93, 44.41),
                          ('dunas', 1.45, 51.2), ('rocroi', 4.52, 49.93), ('breisach', 7.58, 48.03), ('valtelina', 9.87, 46.17), ('bresse', 5.3, 46.2), ('lyon', 4.84, 45.76),
                          ('monzon', 0.19, 41.91), ('canal', -1.5, 49.9), ('vizcaya', -4.5, 45.5), ('americas', -10.5, 40.0), ('mont', 6.9, 45.25), ('condado', 6.1, 47.05),
                          ('gotardo', 8.57, 46.56), ('pb', 5.0, 51.3), ('saboya', 6.4, 45.75), ('lorena', 6.3, 48.55), ('suiza', 8.2, 46.9)):
            pts[key][n] = [round(v, 4) for v in project(sp, lo, la)]
    (HERE / 'points.json').write_text(json.dumps(pts, ensure_ascii=False, indent=1), encoding='utf-8'); print('points')
