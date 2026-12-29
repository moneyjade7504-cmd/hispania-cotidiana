import sys; sys.path.insert(0,'../12_QC')
from ed import ed,FW
s=open('stage.py',encoding='utf-8').read(); s=s.replace('sorted(actors, key=lambda a: a.g)','sorted(actors, key=lambda a: getattr(a, "zs", a.g))'); open('stage.py','w',encoding='utf-8',newline='').write(s)
d=open('dsl17.py',encoding='utf-8').read(); i=d.index('DIO = ("Casio'); d=d[:i]+'''def sobre(f, te): f.zs = te.g + 1; return f      # stands on the roof: painted after the shields
def encima(te, who, f, l0, l1, psi, act="idle", k=.98, **kw):
    """a man who stands or walks on the roof: placed from the testudo itself"""
    a = te.at(f, l0); b = te.at(f, l1); mv = dict(look="cam", route=[(a[0], a[1]), (b[0], b[1])], hz=-9000) if l1 != l0 else dict(look="cam"); return sobre(fig(who, a[0], a[1], a[2] * k, psi, act, **dict(mv, **kw)), te)
def rocas(L):
    """boulders let go from the wall: [(time, x0, y0, x1, y1, radius)]"""
    def f(pen, t, D):
        for i, (at, x0, y0, x1, y1, R) in enumerate(L):
            q = t - lo(at); fl = .55
            if q < 0: continue
            u = min(1, q / fl); b = max(0, q - fl); x = lerp(x0, x1, u) + 60 * b * (1 if i % 2 else -1); y = lerp(y0, y1, u * u) + min(26, 60 * b); r = random.Random(i); a0_ = q * 3 if b == 0 else fl * 3; P_ = [(x + math.cos(a0_ + k * .785) * R * (.84 + .3 * r.random()), y + math.sin(a0_ + k * .785) * R * (.74 + .24 * r.random())) for k in range(8)]; pen.poly(P_, fill=(158, 150, 140), outline=OUT, w=5); pen.poly([P_[k] for k in (5, 6, 7)] + [(x, y)], fill=(188, 180, 168), outline=None, w=0); (star(pen, x1, y1, R * 1.9, None, 6) if 0 < b < .13 else None)
    return f
def cae17(t0, x0, y0, x1, y1, h, planks=9):
    """the engine tips over the edge and takes the parapet with it"""
    p = Prop3(x0, y0, h, lambda rig, t: ballista17(rig, t, 60, p.roll)); p.roll = 0; p.shadow = False; r = random.Random(4); PL_ = [(r.uniform(-170, 170), r.uniform(-1.2, 1.2), r.uniform(.8, 1.2), r.uniform(2, 6)) for _ in range(planks)]
    def f(pen, t, D):
        q = t - lo(t0); push = clamp17(q / .7); u = clamp17((q - .7) / .75); p.x = lerp(x0, x1, push * .25 + u * .75); p.g = y0 + (y1 - y0) * u * u; p.roll = -26 * push - 120 * u
        for dx, va, m, om in PL_:
            v = max(0, q - .75); yy = min(y1 + 10, y0 + 40 + 1050 * v * v * m); a = 1.5 + (om * v if yy < y1 else om * .55); x = x0 + dx + va * 190 * min(v, .75); c, s_ = math.cos(a), math.sin(a); (pen.poly([(x + c * 62 + s_ * 11, yy + s_ * 62 - c * 11), (x + c * 62 - s_ * 11, yy + s_ * 62 + c * 11), (x - c * 62 - s_ * 11, yy - s_ * 62 + c * 11), (x - c * 62 + s_ * 11, yy - s_ * 62 - c * 11)], fill=(140, 94, 56), outline=OUT, w=4) if v > 0 else None)
        p.draw(pen, t, D, "day"); (star(pen, x1, y1 - 30, 190, None, 6) if 1.45 < q < 1.62 else None)
    return f
def clamp17(v): return max(0.0, min(1.0, v))
def sube(te, who, l, f0, f1, t0, **kw):
    """runs up over the shields toward the wall"""
    a, b = te.at(f0, l), te.at(f1, l * .9); return sobre(fig(who, a[0], a[1], a[2] * .98, 270, "idle", look=None, route=[(a[0], a[1]), (b[0], b[1])], hz=-9000, run=True, t0=t0, end_act="climb", **kw), te)
'''+d[i:]
open('dsl17.py','w',encoding='utf-8',newline='').write(d)
import re
s=open('shots17a_src.py',encoding='utf-8').read()
s=re.sub(r'def encima\(.*?\n(?=\S)','',s,flags=re.S); s=re.sub(r'def sube\(.*?\n(?=\S)','',s,flags=re.S).replace(' + i * .5), None, wp=',' + i * .5), wp=')
s=s.replace('Rider3(K12("cv36", 0), 300','sobre(Rider3(K12("cv36", 0), 300').replace('coat="chestnut")','coat="chestnut"), _t)').replace('Rider3(K12("cv36", 1), -60','sobre(Rider3(K12("cv36", 1), -60').replace('coat="white")]','coat="white"), _t)]')
open('shots17a_src.py','w',encoding='utf-8',newline='').write(s)
ed('shots17a_src.py',{"i_sin_armadura":[('380, 330','470, 330'),('1540, 330','1440, 330')],"q_legionarios":[('400, 420','540, 330')],"q_sesenta":[('counter(330, 250','counter(440, 250'),('lab(330, 370','lab(400, 400')]})
s=open('shots17b_src.py',encoding='utf-8').read()
for a,b in (('Esc("s150", 400,','Esc("s150", 330,'),('lab(400, 160','lab(330, 160'),('lab(400, 990','lab(330, 990'),('Esc("s69f", 960, 520, 560','Esc("s69f", 800, 520, 560'),('lab(960, 160, "rect','lab(800, 160, "rect'),('lab(960, 990, "com','lab(800, 990, "com'),('Esc("biz", 1420','Esc("biz", 1260'),('"franco", 1730','"franco", 1640'),('lab(1560, 160','lab(1430, 160'),('lab(1560, 990','lab(1430, 990')): assert a in s,a; s=s.replace(a,b)
open('shots17b_src.py','w',encoding='utf-8',newline='').write(s)
ed('shots17b_src.py',{"e_segunda":[('590, 640','620, 600')],"e_bordes":[('1440, 200','1400, 330')],"e_medidas":[('86), fc','86), fc'),('604, 960, 1036, 960','604, 930, 1036, 930')],"e_capas_pol":[('call(560, 760, 330, 560','call(655, 745, 330, 560')],"e_tiras_mm":[('1500, 540, "1','1300, 880, "1')],"e_30_fondo":[('1500, 430, 1500, 730','1680, 430, 1680, 730')],
"r_sin_huecos":[('960, 1230, 700, 6, 4','960, 1130, 480, 7, 5')],"r_en_cuero":[('lab(960, 120','lab(430, 300')],"r_no_facil":[('"cent69", 300','"cent69", 400'),('700 + i * 260','760 + i * 240')],"r_sostener":[('(330, 1005), (750, 1030), (1170, 1030), (1590, 1005)','(470, 1005), (800, 1030), (1130, 1030), (1460, 1005)')],
"m_rodilla":[('over=[lab(1380, 380,','top=[lab(960, 120,')],"m_caballos":[('cam=C("full"','cam=C("wide"')],"m_27_dias":[('counter(620, 250','lambda pen, t, D: None, counter(960, 250')] if 0 else [],"m_invade":[('40.2, 40.7','38.4, 41.3')]})
s=open('shots17b_src.py',encoding='utf-8').read()
a=s.index(', counter(620, 250'); b=s.index('box=True)], cam=C("full", "push", None, (.52, .30))'); c=s[a+2:b]+'box=True)'; s=s[:a]+'], top=['+c.replace('counter(620, 250','counter(400, 760').replace('counter(620, 440','counter(400, 930')+s[b+len('box=True)'):]
open('shots17b_src.py','w',encoding='utf-8',newline='').write(s)
