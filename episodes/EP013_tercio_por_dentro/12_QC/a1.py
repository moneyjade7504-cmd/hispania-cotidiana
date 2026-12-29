def patch(p, subs):
    s=open(p,encoding='utf-8').read()
    for a,b,*n in subs:
        n=n[0] if n else 1; assert s.count(a)==n,(p,a[:90],s.count(a)); s=s.replace(a,b)
    open(p,'w',encoding='utf-8',newline='').write(s)
patch('act3.py',[
 ('ACT = {n[2:]: f for n, f in','''# ---- v13: garrison, recruiting, river, gunnery with the fork
def A_swim(k, t, s, wp):      # breast of the water, sword between the teeth
    q = 2 * math.pi * (t / 1.5 + s); a, b = math.sin(q), math.cos(q); return dict(hip=.40, lean=34, R=(.24 + .13 * a, -.10 - .08 * max(0, -b), .86 + .07 * b), L=(.24 - .13 * a, .10 + .08 * max(0, b), .86 - .07 * b), rd=(1, 0, -.2), ld=(1, 0, -.2), hp=-30, hy=7 * a, eyes="wide", brow="focused", mouth="grit"), [("bite", None, {})] if k.get("bite", True) else []
def A_drum(k, t, s, wp): q = t * k.get("bpm", 2.2) * math.pi + s; a, b = abs(math.sin(q)), abs(math.cos(q)); return dict(R=(.175, -.085, .545 + .10 * a), L=(.175, .075, .545 + .10 * b), fist=True, rd=(.8, .3, -.4 + .7 * a), ld=(.8, -.3, -.4 + .7 * b), hip=.476, hp=3 * math.sin(q), mouth=k.get("mouth", "line"), brow="focused"), [("drum", None, {})]
def A_fife(k, t, s, wp): u = math.sin(t * 7 + s * 5); return dict(R=(.125, -.175, .862), L=(.140, -.060 + .006 * u, .862), rd=(.2, .7, .1), ld=(.2, -.9, .1), elbow=.9, hip=.477 + .004 * u, hr=-5, hy=-8, mouth="o", mouth_open=.35, brow="raised"), [("fife", None, {})]
def A_musket(k, t, s, wp):    # the heavy musket lies on its fork; kw fires as in aim
    P, W_ = A_aim(dict(k, reload=False), t, s, "arquebus"); ds = W_[0][2].get("smoke"); rec = math.exp(-ds * 5) if ds is not None else 0; P.update(lean=3 - 13 * rec, hip=.474); return P, [("musket", W_[0][1], dict(smoke=ds))]
def A_drink(k, t, s, wp): u = (t / 3.4 + s) % 1; e = ez(seg(u, .10, .28)) * (1 - ez(seg(u, .55, .75))); return dict(R=L3((.21, -.10, .60), (.145, -.03, .835), e), fistR=True, rd=(.5, .5, .3), hp=-16 * e, hip=k.get("seat", .478), L=(.14, .15, .50), mouth="o" if e > .6 else "laugh" if u > .75 else "smile", eyes="happy" if u > .75 else "open", brow="raised", **(dict(fR=(.22, -.08, 0), fL=(.21, .09, 0)) if k.get("seat") else {})), [("mug", None, dict(tip=e))]
def A_toast(k, t, s, wp): u = math.sin(t * 3 + s * 5); return dict(R=(.22, -.13, .93 + .02 * u), fistR=True, rd=(.2, 0, 1), L=(.12, .16, .58), hip=.478, mouth="laugh", eyes="happy", brow="raised", hp=-6, roll=2 * u), [("mug", None, dict(tip=0))]
def A_tale(k, t, s, wp): P, W_ = A_talk(dict(k, beat=1.5), t, s, wp); P.update(brow="raised", lean=6, eyes="wide" if math.sin(t * 1.3 + s) > .3 else "open"); return P, W_
def A_eat(k, t, s, wp): u = (t / 2.4 + s) % 1; e = ez(seg(u, .1, .3)) * (1 - ez(seg(u, .5, .7))); return dict(R=L3((.20, -.07, .58), (.14, -.02, .825), e), L=(.20, .07, .57), fistR=True, hip=k.get("seat", .478), hp=6 * (1 - e), mouth="open" if e > .7 else "smile", **(dict(fR=(.22, -.08, 0), fL=(.21, .09, 0)) if k.get("seat") else {})), [("bread", None, {})]
def A_hammer(k, t, s, wp): u = (t / .9 + s) % 1; e = ez(seg(u, 0, .45)) * (1 - ez(seg(u, .5, .62))); return dict(R=L3((.26, -.06, .62), (.08, -.20, .96), e), fistR=True, rd=(.5, 0, .7), L=(.27, .06, .58), hip=.46, lean=8 - 4 * e, hp=8, brow="focused", mouth="grit"), [("hammer", L3((.9, .1, .1), (-.2, -.1, 1), e), {})]
def A_comrade(k, t, s, wp): sd = k.get("sd", 1); u = math.sin(t * 2 + s * 4); P = dict(hip=.478, roll=2 * u, mouth="laugh" if u > 0 else "smile", eyes="happy" if u > .3 else "open", brow="raised", hp=-3); P.update({"L" if sd > 0 else "R": (-.02, .40 * sd, .83), "R" if sd > 0 else "L": (.15, -.13 * sd, .62 + .02 * u), "ld" if sd > 0 else "rd": (.5, -.2 * sd, -.6)}); return P, []
def A_salute(k, t, s, wp): e = ez(seg(t, k.get("at", .1), k.get("at", .1) + .35)); return dict(R=L3((.04, -.150, .492), (.105, -.115, .945), e), rd=(.25, .9, .25) if e > .5 else (0, 0, -1), L=(.0, .150, .492), hip=.482, lean=-1, brow="focused", mouth="line", elbowR=.9), []
def A_baton(k, t, s, wp): P, _ = A_point(k, t, s, wp); P.update(fistR=True); return P, [("baton", (1, k.get("side", 0), (k.get("el", .78) - .74) * 2 + .05), {})]
def A_staff(k, t, s, wp): P, _ = A_proud(k, t, s, wp); P.update(R=(.15, -.15, .60), fistR=True, rd=(.8, .1, .2)); return P, [("baton", (.15, .05, 1), {})]
def A_flagfall(k, t, s, wp):  # the colours go down with the man
    e = ez(seg(t, k.get("at", 1), k.get("at", 1) + 1.0)); return dict(hip=.478 - .20 * e, knee=.1, fR=(-.04 - .18 * e, -.06, .02 * e, 0, 50 * e), fL=(.05 + .08 * e, .07, 0), R=L3((.12, -.14, .70), (.22, -.10, .50), e), L=L3((.14, .02, .58), (.04, .05, .56), e), fistR=True, lean=4 + 16 * e, hp=14 * e, brow="sad" if e > .3 else "focused", mouth="open" if e > .3 else "grim"), [("pole", (.05 + .75 * e, -.02 - .5 * e, 1 - .62 * e), dict(behind=.55, ln=2.0))]
def A_carrybox(k, t, s, wp): return dict(R=(.20, -.10, .60), L=(.20, .10, .60), fist=True, lean=-4, hip=.470, brow="focused"), [("sack", None, {})]
def A_sew(k, t, s, wp): u = math.sin(t * 4 + s); return dict(hip=k.get("seat", .275), fR=(.22, -.08, 0), fL=(.21, .09, 0), R=(.17, -.06 + .03 * u, .60 + .03 * u), L=(.17, .07, .57), fist=True, hp=22, eyes="half", mouth="smile"), []
def A_nurse(k, t, s, wp): u = math.sin(t * 1.6 + s); return dict(lean=22 + 3 * u, R=(.26, -.06, .58 + .02 * u), L=(.25, .08, .56), hp=16, brow="worried", mouth="line", hip=.470), [("cloth", None, {})]
ACT = {n[2:]: f for n, f in'''),
 ('            elif nm == "shovel":','''            elif nm == "bite": h_ = o["head"]; f_ = C.f; sword(rig, h_ + f_ * .085 - V(0, .045, 0) - C.l * .10, C.l, .46, "estoque")
            elif nm == "drum":
                c = o["C"](.155, .015, -.035); ax = unit(o["C"].vec(.35, .1, 1)); a_ = unit(np.cross(ax, o["C"].l)); b_ = np.cross(ax, a_); col = k.get("drumcol", (176, 44, 40)); dz = max(rig.depth(c), rig.depth(o["hip"]) + .05) + .03; q_ = rig.loft([(c + ax * u, a_ * .098, b_ * .098) for u in (-.075, 0, .075)], col, n=20, k=1, depth=dz); [q_.patch(0, 360, a1, a2, GOLD, out=1.04, n=20) for a1, a2 in ((0, .14), (.86, 1))]; [q_.line([(a, .12), (a + 18, .88), (a + 36, .12)], (240, 230, 206), rig.lw * 1.2) for a in range(0, 360, 36)]
                rig.begin(dz + .01); (rig.op_poly([c + ax * .076 + (a_ * math.cos(x) + b_ * math.sin(x)) * .094 for x in np.linspace(0, 6.28, 20)], rig.tone((244, 236, 214), ax), OUT, rig.lw) if float(np.dot(ax, rig.view)) > 0 else None); [rig.rod(h__ , h__ + unit(o["C"].vec(.9, s_ * -.25, -.35 + .5 * abs(math.sin(t * 7 + s_)))) * .14, .0045, WOOD, bias=.05) for h__, s_ in ((o["hR"], -1), (o["hL"], 1))]; T0 = o["C"](.03, .10, .30); rig.begin(dz - .02); rig.op_line([T0, o["C"](.09, .09, .12), c + b_ * .0 + ax * .07], (90, 62, 44), rig.h * .013)
            elif nm == "fife": rig.rod(o["hL"] + C.vec(.0, .05, .004), o["hR"] - C.vec(0, .07, .0), .0075, (120, 80, 48), bias=.05)
            elif nm == "musket":
                q.pop("rod", None); gun(rig, at, d, t=t, s=1.30, **q); d = unit(d); p_ = at + d * .60; e_ = V(p_[0], 0.0, p_[2]); rig.rod(e_, p_ - V(0, .03, 0), .008, WOOD, parts=3, bias=-.01); sd = unit(np.cross(d, V(0, 1, 0))) * .03; [rig.rod(p_ - V(0, .035, 0), p_ + s_ * sd + V(0, .03, 0), .006, STEEL_D, bias=.01) for s_ in (1, -1)]
            elif nm == "mug": a_ = C.vec(.25, -.1, 1) if q.get("tip", 0) < .5 else C.vec(-.6, .1, .8); a_ = unit(a_); c = at + a_ * .012; rig.tube([c - a_ * .045, c + a_ * .045], (.034, .038), (160, 112, 66), k=1, bias=.05, round_=(False, False)); rig.begin(rig.depth(c) + .06); rig.op_ell(c + a_ * .047, rig.h * .030, rig.h * .013, (250, 240, 214), OUT, rig.lw * .7)
            elif nm == "bread": rig.tube([at - C.l * .035, at, at + C.l * .035], (.018, .028, .018), (206, 150, 84), bias=.04)
            elif nm == "hammer": d = unit(d); rig.rod(at - d * .03, at + d * .20, .008, WOOD, bias=.02); sd = unit(np.cross(d, V(.2, .3, .9))); rig.rod(at + d * .20 - sd * .045, at + d * .20 + sd * .045, .020, STEEL_D, bias=.022)
            elif nm == "baton": d = unit(d); rig.rod(at - d * .08, at + d * .46, .0085, k.get("shaft", (90, 60, 40)), parts=2, bias=.02); rig.rod(at + d * .44, at + d * .48, .011, GOLD, bias=.021)
            elif nm == "sack": c = (o["hR"] + o["hL"]) / 2 + C.vec(.04, 0, .03); rig.tube([c - C.l * .10, c, c + C.l * .10], (.05, .075, .05), k.get("sackcol", (176, 146, 98)), bias=.05)
            elif nm == "cloth": rig.plate([o["hR"] + C.vec(.02, .02, .0), o["hL"] + C.vec(.02, -.02, 0), o["hL"] + C.vec(.05, -.02, -.07), o["hR"] + C.vec(.05, .02, -.07)], (244, 240, 230), bias=.04)
            elif nm == "shovel":'''),
 ('b = pike(rig, at, d, col=k.get("shaft", WOOD), head=1.0 if not fl else .8, **q)','''hb = wp == "halberd"; q.update(dict(ln=1.32) if hb else {}); b = pike(rig, at, d, col=k.get("shaft", WOOD), head=1.0 if not fl else .8, **q)
                if hb:     # axe blade and back spike of the sergeant's halberd
                    u_ = unit(d); fw = C.f - u_ * float(np.dot(C.f, u_)); fw = unit(fw) if np.linalg.norm(fw) > .2 else unit(np.cross(u_, V(0, 0, 1))); e_ = b - u_ * .10; rig.plate([e_ + fw * .012 + u_ * .035, e_ + fw * .115 + u_ * .075, e_ + fw * .135, e_ + fw * .115 - u_ * .075, e_ + fw * .012 - u_ * .035], STEEL, bias=.01); rig.plate([e_ - fw * .01 + u_ * .018, e_ - fw * .10 - u_ * .02, e_ - fw * .01 - u_ * .018], STEEL, bias=.01)'''),
 # wading and swimming: everything under the water line is cut away
 ('        rig.flush(pen, alpha=al); self.last = dict(o, rig=rig, P=rig.P, x=x, g=g, h=h, psi=psi); fs =','''        if k.get("dip") is not None:
            p2 = Pen(); rig.flush(p2); wl = int((g - keyed(k["dip"], t) * h) * SS); im = p2.img; from PIL import Image as _I; im.paste((0, 0, 0, 0), (0, max(0, wl), im.width, im.height)); pen.img.alpha_composite(im); yl = wl / SS
            for i in range(3): r_ = h * (.13 + .07 * ((t * .7 + i / 3 + s) % 1)); pen.ellipse(x, yl + h * .012, r_ * 1.5, r_ * .24, fill=None, outline=(232, 242, 240, int(170 * (1 - ((t * .7 + i / 3 + s) % 1)))), w=max(1.5, h * .006))
            pen.ellipse(x, yl + h * .006, h * .15, h * .022, fill=(226, 238, 236, 150), outline=None, w=0)
        else: rig.flush(pen, alpha=al)
        self.last = dict(o, rig=rig, P=rig.P, x=x, g=g, h=h, psi=psi); fs ='''),
 ("pen_shadow(pen, x, g, h, psi, 1.0 if fall is None","k.get(\"dip\") is None and pen_shadow(pen, x, g, h, psi, 1.0 if fall is None"),
 ('for q in W_ if q[0] == "gun"), None)','for q in W_ if q[0] in ("gun", "musket")), None)'),
 ('G0 = ground(psi, (0, .010 + .030 * dn, 0))','G0 = ground(psi, (0, .010 + .030 * dn + k.get("rise", 0), 0))'),
 ('            elif c == "hurt": q, W_ = A_hurt(k, t, s, wp)','''            elif c == "sad": P.update(hp=24, eyes="half", brow="sad", mouth="frown"); P["lean"] = 9
            elif c in ("drum", "fife", "sack"): q, W_ = ACT[{"sack": "carrybox"}.get(c, c)](k, t, s, wp); P.update({a: q[a] for a in ("R", "L", "fist", "rd", "ld", "mouth", "brow", "hy", "hr", "mouth_open", "elbow") if a in q}); P["twist"] *= .3
            elif c == "wade": P.update(R=(.16, -.20, .86 + .03 * math.sin(tt * 5)), L=(.16, .20, .84 - .03 * math.sin(tt * 5)), fist=True, mouth="grit", brow="focused", lean=12)
            elif c == "hurt": q, W_ = A_hurt(k, t, s, wp)'''),
 ('elif wp in ("pike", "spear", "halberd") or isinstance(wp, tuple):\n                bob','elif wp in ("pike", "spear", "halberd") or isinstance(wp, tuple):\n                bob'),
 ('if wp in ("pike", "spear", "halberd", "lance") or (isinstance(wp, tuple) and wp[0] == "flag"):','if wp == "musket": P, W_ = A_idle(k, t, s, "arquebus"); return P, [("gun", W_[0][1], dict(s=1.25))]\n    if wp in ("pike", "spear", "halberd", "lance") or (isinstance(wp, tuple) and wp[0] == "flag"):'),
 ('            elif wp == "arquebus": P.update(R=(.12, -.10, .60), L=(.18, .03, .74), fist=True, rd=(.6, .3, .5), ld=(.3, -.5, .6)); W_ = [("gun", (.30, .45, 1), {})]','            elif wp in ("arquebus", "musket"): P.update(R=(.12, -.10, .60), L=(.18, .03, .74), fist=True, rd=(.6, .3, .5), ld=(.3, -.5, .6)); W_ = [("gun", (.30, .45, 1), dict(s=1.25) if wp == "musket" else {})]'),
])
patch('fig3.py',[
 ('    elif k == "sun":','''    elif k == "tricorn":
        rig.begin(dep + .004); L([ring(.70, .50, .44, 0), ring(.96, .45, .39, -.02), ring(1.06, .30, .26, -.02)], c); _brim(rig, lambda q: E(math.cos(q) * .50, math.sin(q) * .44, .72), lambda q: E(math.cos(q) * (.62 + .22 * math.cos(1.5 * q) ** 2), math.sin(q) * (.58 + .22 * math.cos(1.5 * q) ** 2), .80 + .16 * math.sin(1.5 * q) ** 2), c, dep)
        if c2: rig.begin(dep + .02); rig.op_line([E(math.cos(q) * (.62 + .22 * math.cos(1.5 * q) ** 2), math.sin(q) * (.58 + .22 * math.cos(1.5 * q) ** 2), .80 + .16 * math.sin(1.5 * q) ** 2) for q in np.linspace(-1.5, 1.5, 24)], c2, lw * 1.8) if facing > 0 else None
    elif k == "casco":     # today's army helmet with cover
        rig.begin(dep + .004); s_ = L([ring(.44, .54, .50, -.05, .12), ring(.64, .57, .50, -.02, .05), ring(.86, .54, .47, -.02), ring(1.04, .36, .32, -.03), ring(1.10, .10, .09, -.03)], c); [s_.patch(a, a + w_, v, v + .22, (86, 70, 50) if i % 2 else (58, 70, 46), out=1.01, n=3) for i, (a, w_, v) in enumerate(((10, 40, .3), (80, 50, .5), (150, 40, .25), (210, 50, .55), (290, 46, .3), (330, 30, .6)))]; h.line([(q, .12) for q in range(-80, 81, 10)], (70, 70, 56), lw * 2.4, 1.03)
    elif k == "boina": rig.begin(dep + .004); L([ring(.70, .50, .435, -.01, .04), ring(.80, .53, .48, -.02, .05, -.02), ring(.92, .56, .56, -.05, .02, -.10), ring(.99, .20, .22, -.06, 0, -.10)], c); (rig.op_ell(E(.50, .16, .80), rig.h * u * .07, rig.h * u * .07, GOLD, OUT, lw * .7) if facing > -.2 else None)
    elif k == "sun":'''),
 ('    if tor == "shirt": T_.line','''    if sp.get("camo"):
        cr = [(86, 70, 50), (60, 74, 48), (150, 140, 104)]; [T_.patch(a, a + 24 + (i * 7) % 16, v, v + .13, cr[i % 3], out=1.015, n=2) for i, (a, v) in enumerate(((-60, .25), (-20, .55), (25, .30), (50, .62), (-75, .70), (100, .40), (150, .6), (200, .3), (240, .65), (290, .45)))]
    if tor == "shirt": T_.line'''),
])
