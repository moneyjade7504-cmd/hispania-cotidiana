p='world12.py'; s=open(p,encoding='utf-8').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
sub("self.q = []; self.haze = haze;","self.q = []; self.foot = 4.0; self.haze = haze;")
sub("pts = [p + o - u * 4, q + o - u * 4,","pts = [p + o - u * self.foot, q + o - u * self.foot,")
sub("self.poly([e + nr * th / 2 - u * 2, e - nr * th / 2 - u * 2,","self.poly([e + nr * th / 2 - u * self.foot / 2, e - nr * th / 2 - u * self.foot / 2,")
sub("self.poly([P(i, -5, 1.05), P(i + 1, -5, 1.05),","self.poly([P(i, -self.foot, 1.05), P(i + 1, -self.foot, 1.05),")
sub("self.poly([p - u * 3, q - u * 3] + top","self.poly([p - u * self.foot * .75, q - u * self.foot * .75] + top")
sub("def flatcam(S, name, floor=0.0): ","def flatcam(S, name, floor=0.0):\n    if name not in (\"cn_mar\", \"cn_mar_rota\", \"adarve\", \"adarve_roto\"): S.foot = 0.0\n    ")
open(p,'w',encoding='utf-8',newline='').write(s)
