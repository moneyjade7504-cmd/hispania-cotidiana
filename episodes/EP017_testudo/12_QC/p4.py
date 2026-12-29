d=open('dsl17.py',encoding='utf-8').read(); i=d.index('_WL.update({"heraclea"'); d=d[:i]+'''WALL17 = {"heraclea": (4.6, 5.6, 4.6 + .75, 5.0), "cremona": (3.6, 4.5, 3.6 + 1.0, 3.7), "cremona_r": (3.6, 4.5, 3.6 + 1.0, 3.7), "aquilonia": (5.3, 8.2, 6.0, 7.2), "aquilonia_ab": (5.3, 8.2, 6.0, 7.2), "barna801": (8.6, 5.8, 8.6 + .8, 5.2)}
_wall14 = wall
def wall(bg, xs, kind, psi=90, act="idle", start=0, big=1.0, **kw):
    """defenders on the walls of EP017: (height of the walk, its z, top edge of the parapet, z of the edge)"""
    n = bg.split("@")[0]
    if n not in WALL17: return _wall14(bg, xs, kind, psi, act, start, big, **kw)
    y, z, yc, zc = WALL17[n]; out = []
    for i, x in enumerate(xs): sx, sy, h = at3(n, x, y, z); cy = at3(n, x, yc, zc)[1]; kk = {a: _deal(v, i) for a, v in kw.items()}; kk.setdefault("seed", (i * .37) % 1); kk.setdefault("look", "cam"); out.append(Clip(K12(kind, start + i) if kind in cast12.KERA else kind, sx, sy, h * big, psi[i % len(psi)] if isinstance(psi, list) else psi, act, cy, **kk))
    return out
'''
open('dsl17.py','w',encoding='utf-8',newline='').write(d)
s=open('shots17a_src.py',encoding='utf-8').read(); s=s.replace('BB = {"or17"','S.clear(); YEARS.clear()\nBB = {"or17"',1); open('shots17a_src.py','w',encoding='utf-8',newline='').write(s)
