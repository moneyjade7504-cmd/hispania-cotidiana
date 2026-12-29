p='world12.py'; s=open(p,encoding='utf-8').read(); i=s.index('    import json\n    cj = '); j=s.index('    for n, f in table().items(): BG[n]')
s=s[:i]+'''    import json, glob
    cd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plates")
    for q in glob.glob(os.path.join(cd, "cam_*.json")): CAM12[os.path.basename(q)[4:-5]] = tuple(json.load(open(q)))
    def keep(fn, n):
        def f(): r = fn(); json.dump(CAM12[n], open(os.path.join(cd, "cam_" + n + ".json"), "w")); return r
        return f
'''+s[j:].replace("keep(f))\n","keep(f, n))\n")
open(p,'w',encoding='utf-8',newline='').write(s)
