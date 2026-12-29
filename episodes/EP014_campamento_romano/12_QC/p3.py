def patch(p, subs):
    s=open(p,encoding='utf-8').read()
    for a,b,*n in subs:
        n=n[0] if n else 1; assert s.count(a)==n,(p,a[:90],s.count(a)); s=s.replace(a,b)
    open(p,'w',encoding='utf-8',newline='').write(s)
patch('roma3.py',[('if t1 >= 0 and r < .6: return P, []','if t1 >= 0 and (a is not None or r < .6): return P, []'),
 ('hip=.476), [("pole", (.03, 0, 1), dict(behind=.58, ln=1.4))]','hip=.476), [("pole", (.03, 0, 1), dict(behind=.58, ln=1.4))] if wp else []')])
patch('act3.py',[('        if fall is not None and t >= fall: shd = None\n','        drop = shd if fall is not None and t >= fall else None\n        if drop: shd = None\n'),
 ('        if isinstance(k.get("sh"), tuple) and not any','        if drop: u_ = ez(seg(t - fall, .05, .55)); sd_ = 1 if math.cos(math.radians(psi)) < 0 else -1; R3.scutum(rig, V(sd_ * (.12 + .26 * u_), .46 - .43 * u_, .16 + .12 * u_), unit(V(sd_ * .25 * (1 - u_), .12 + 1.0 * u_, 1.0 - .62 * u_)), V(u_, 1 - u_, -.3 * u_), drop)\n        if isinstance(k.get("sh"), tuple) and not any')])
patch('shots14a_src.py',[('over=[fogbank(5, 4, 50, 470, 800)], cam=C("wide", "push"), name="g_amanecer"','over=[fogbank(5, 4, 50, 470, 800)], cam=C("wide", "push"), name="g_amanecer"'),
 ('route=[(x, 815), (x2, 1050)], hz=631, t0=i * .25)','route=[(x, 815), (x2, 1250)], hz=631, t0=i * .2, pace=1.5)')])
patch('shots14b_src.py',[
 ('fig("dormido_s", 960, 985, 480, 90, "idle", fall_at=w(84, "palos", dt=-.2), fall_back=False)','fig("dormido_s", 960, 985, 480, 90, "mourn", fall_at=w(84, "caían", dt=.3), fall_back=False, eyes="wide", brow="fear")'),
 ('nightdial(w(64, "noche", dt=-.2))','nightdial(a0(64, -.1))'),
 ('Rider3(K12("eq", 1), 480, 1000, 420, 50, "stand", coat="black", cloth=(120, 44, 40), wp=None, ract="torch", look=40, brow="angry")','Rider3(K12("eq", 1), 400, 940, 390, 50, "walk", route=[(180, 900), (470, 1000)], hz=569, coat="black", cloth=(120, 44, 40), wp=None, ract="torch", look=40, brow="angry")'),
 ('fill=(236, 216, 166), outline=OUT, w=5))(1 - ease_io(prog(t, .1, 1.1)))], key="paper", cam=C("wide", "push")','fill=(236, 216, 166), outline=OUT, w=5))(1 - ease_io(prog(t, .1, 1.1)))], key="paper", cam=C("wide", None)'),
 ('inditch([-4.2, -1.4, 1.4, 4.2], "ner", ["climb", "guard", "climb", "guard"], 14)','inditch([-5, -3, 3, 5], "ner", ["thrust", "throw", "thrust", "throw"], 14, off=OS) + inditch([-2, .2, 2.2], "ner", "climb", 19, y=1.2, z=-.05, wp=None, sh=None)'),
 ('["dump", "climb", "dump", "dump", "climb"], 6, wp=None, sh=None, item={"each": ["bundle", "sod"]})','["dump", "pull", "dump", "dump", "pull"], 6, wp=None, sh=None, item={"each": ["bundle", "sod"]}) + inditch([-3.2, 1.1], "ger", "climb", 14, y=1.1, z=-.05, wp=None, sh=None)'),
 ('["dump", "pull", "dump", "climb", "pull", "dump"], 17, wp=None, sh=None)','["dump", "pull", "dump", "dump", "pull", "dump"], 17, wp=None, sh=None) + inditch([-1.9, 1.9], "ner", "climb", 24, y=1.2, z=-.05, wp=None, sh=None)'),
])
