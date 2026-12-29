# maps, plate registration, test-sheet scripts of EP015 (run once inside 10_EDIT)
import json, subprocess, sys, re
ROOT = 'D:/claude/episodes/EP015_legionario_cuatro_meses/10_EDIT/'
L = lambda t, a, b, s, st="region", sp=2: dict(text=t, lon=a, lat=b, size=s, style=st, spacing=sp)
P = lambda n, a, b, k: dict(name=n, lon=a, lat=b, kind=k)
maps = {
    "hispania15": dict(bbox=[-10.2, 35.6, 4.6, 44.3], relief=.8, rivers=["Ebro", "Duero", "Tajo", "Guadiana", "Guadalquivir", "Miño"], labels=[L("HISPANIA", -3.6, 39.6, 44, sp=5)], places=[P("Legio (León)", -5.57, 42.60, "camp"), P("Tarraco", 1.25, 41.12, "city"), P("Emerita", -6.34, 38.92, "city")], title=["Hispania", "año 120 d. C."], compass=True),
    "roma15": dict(bbox=[-11.0, 29.0, 43.0, 57.0], relief=.8, rivers=["Rhine", "Danube", "Nile"], labels=[L("BRITANIA", -2.0, 53.2, 24), L("HISPANIA", -4.0, 39.8, 26), L("GALIA", 2.6, 47.0, 24), L("ITALIA", 13.6, 42.6, 20, sp=1), L("SIRIA", 38.0, 34.8, 26), L("MAR MEDITERRÁNEO", 17.5, 34.6, 24, "sea", 3)], places=[P("Roma", 12.49, 41.89, "city"), P("Legio", -5.57, 42.60, "camp")], title=["El Imperio romano", "año 120 d. C."], compass=True)}
pr = []
for k, v in maps.items(): json.dump(v, open(f'maps/{k}.json', 'w', encoding='utf-8'), ensure_ascii=False); pr.append(subprocess.Popen([sys.executable, '-m', 'engine.geomap', ROOT + f'maps/{k}.json', '-o', ROOT + f'maps/{k}.png'], cwd='D:/claude/unfolded-history-studio-v2'))
[p.wait() for p in pr]
s = open('stage.py', encoding='utf-8').read()
if 'world15' not in s:
    a = '_w14.register(BG, plate, over_sky)'; i = s.index(a); j = s.index('\n', i) + 1; s = s[:j] + 'import world15 as _w15\n_w15.register(BG, plate, over_sky)   # v15: EP015\n' + s[j:]; open('stage.py', 'w', encoding='utf-8', newline='').write(s)
open('qc_world15.py', 'w', encoding='utf-8').write(open('qc_world14.py', encoding='utf-8').read().replace('world14', 'world15').replace('estudio14', 'estudio15'))
s = open('qc_cast14.py', encoding='utf-8').read().replace('cast14', 'cast15').replace('acts14', 'acts15'); i = s.index('    for w,act,t,kw in ('); j = s.index('        for ps in (85,40,270)')
T = [("marco", "arar", .5, {}), ("marco", "manos", 1, {}), ("marco_r", "jura", 1, {}), ("recp_00", "palo", .4, {}), ("recp_01", "palo", 1.35, {}), ("recp_02", "palo", 2.3, {}), ("recp_03", "palo", 3.25, {}), ("marco_r", "arco", 1.4, {}), ("marco_l", "tajo", .8, dict(wp="gladius", sh=None)), ("marco_l", "punta", .7, dict(wp="gladius", off=0)), ("marco", "frio", 1, {}), ("marco_r", "sudor", 1.2, {}), ("instructor", "shout", 1, {}), ("pescador", "idle", 1, dict(wp="cana")), ("pajarero", "muestra", 1, dict(item="jaula")), ("pastelero", "lleva", 1, {}), ("tejedor", "lleva", 1, dict(item="tela")), ("carnicero", "chop", .8, dict(wp="cuchilla")), ("marco_v", "muestra", 1, dict(item="copa", sh=None)), ("marco_r", "throw", .5, dict(at=1.0, wp="pesada", sh=None)), ("marco_r", "lleva", 1, dict(item="cebada")), ("marco_v", "muestra", 1, dict(item="arreo", sh=None)), ("murmillo", "thrust", .5, dict(wp="gladius", off=0)), ("marco_s", "swim", 1, dict(dip=.45, bite=False))]
s = s[:i] + '    import gym15\n    PK=dict(post=gym15.pack(),L=(.15,.13,.50),fistL=True)\n    for w,act,t,kw in ' + repr(T) + '+[("marco_g","idle",1,PK),("marco_l","idle",.4,dict(PK,route=[(120,300),(130,316)],hz=100,sh=None))]:\n' + s[j:]
open('qc_cast15.py', 'w', encoding='utf-8').write(s); print('ok')
