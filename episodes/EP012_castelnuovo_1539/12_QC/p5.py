import re
p='world12.py'; s=open(p,encoding='utf-8').read()
s=s.replace('def p_mar(dmg=0.0, name="cn_mar"):','def p_mar_city(dmg=0.0, name="cn_mar"):')
i=s.index("OUTDOOR = {"); j=s.index("def table():"); s=s[:i]+s[j:]
s+='''

def register(BG, plate, over_sky):
    """plates are drawn once and kept on disk; the cameras are kept beside them"""
    import json
    cj = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates", "cam12.json")
    if os.path.exists(cj): CAM12.update({k: tuple(v) for k, v in json.load(open(cj)).items()})
    def keep(fn):
        def f(): r = fn(); d = json.load(open(cj)) if os.path.exists(cj) else {}; d.update(CAM12); json.dump(d, open(cj, "w")); return r
        return f
    for n, f in table().items(): BG[n] = over_sky("day", n + "_A", keep(f))
    for n, f in IND.items(): BG[n] = (lambda n, f: (lambda t: plate(n, f)))(n, keep(f))
'''
open(p,'w',encoding='utf-8',newline='').write(s)
p='stage.py'; s=open(p,encoding='utf-8').read(); a="import tod as _tod\n"; assert s.count(a)==1
s=s.replace(a,"import world12 as _w12\n_w12.register(BG, plate, over_sky)   # v12: 3D-built places of EP012 Castelnuovo\n"+a); open(p,'w',encoding='utf-8',newline='').write(s)
