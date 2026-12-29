s=open('gym17.py',encoding='utf-8').read()
a=s.index('        self.__dict__.update(x=x, g=g'); b=s.index('\n',a)
s=s[:a]+'''        self.__dict__.update(x=x, g=g, h=h, cols=cols, rows=rows, psi=psi, sh=sh, pitch=pitch, persp=persp, seed=seed, front=front, feet=feet, tilt=tilt, gap=gap, tones=tones, slope=slope, adv=adv); self._c = {}
        self.kw = dict(low=low, arrows=arrows, holes=holes, broken=broken, route=route, xray=xray, t_in=t_in, hot=hot, sag=sag)      # word times inside kw become shot-local
    def __getattr__(self, n):
        kw = self.__dict__.get("kw") or {}
        if n in kw: return kw[n]
        raise AttributeError(n)'''+s[b:]
open('gym17.py','w',encoding='utf-8',newline='').write(s)
s=open('world17.py',encoding='utf-8').read()
s=s.replace('rocky(S, 0, 4.4, 14, 54, 4.6, 3, 5);','rocky(S, 0, 4.4, 14, 54, 4.6, 3, 5); rocky(S, 0, 7.6, 19, 66, 2.6, 3, 6); S.box(V(0, 4, 40), X_, Z_, 34, 6.4, 18, (172, 168, 120));')
open('world17.py','w',encoding='utf-8',newline='').write(s)
