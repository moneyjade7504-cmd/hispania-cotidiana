def sub(p, L):
    s = open(p, encoding='utf-8').read()
    for a, b in L: assert s.count(a) == 1, (p, a[:100], s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='').write(s)
sub('shots16a_src.py',[
 ('swimmers(("hol",), 7, "ems", 260, 1660, 640, 900, 3, 4, .95, bite=False)','[Swim(K12("hol", 4 + i), x, g, H12("ems", g, 1.1), 80 + i * 4, "ems", g + dg, False, seed=i * .23, look="cam", brow="fear", eyes="wide", mouth="shout" if i % 2 else "o") for i, (x, g, dg) in enumerate(((520, 540, 30), (1130, 560, 40), (820, 630, 50), (1500, 660, 60), (360, 730, 70), (1200, 800, 80), (700, 870, 90)))]'),
 ('260 + i * 200, 880, 330, 90 + (i - 3.5) * 3, "mourn"','330 + i * 180, 880, 330, 90 + (i - 3.5) * 3, "mourn"'),
 ('a0(8, .1), 46, box=True)], key="paper", cam=C("wide", "push")','a0(8, .1), 46, box=True)], key="paper", cam=C("wide", None)')])
sub('shots16b_src.py',[
 ('call(985, 640, 1430, 420,','call(985, 640, 1310, 430,'),('call(1010, 830, 1470, 720,','call(1010, 830, 1330, 740,'),('call(960, 590, 1440, 430, "gola"','call(960, 590, 1310, 430, "gola"'),('call(990, 690, 1470, 640,','call(990, 690, 1300, 650,'),
 ('call(830, 600, 1010, 350,','call(770, 600, 930, 380,'),('call(1390, 560, 1580, 330,','call(1390, 560, 1480, 380,')])
sub('shots16c_src.py',[
 ('"amberes", 20, k=2.9)','"amberes", 20, k=2.3)'),
 ('fig(K12("mot", 41), 1340, 1015, 490, 120, "lleva", item="rollo", wp=None, look=100)]','fig(K12("mot", 41), 1340, 1015, 490, 120, "lleva", item="rollo", wp=None, look=100), fig(K12("mot", 43), 960, 860, 190, 90, "idle", route=[(930, 860), (980, 1060)], hz=756, carry="sack", wp=None, run=True, look="cam")]')])
sub('shots16d_src.py',[('lineas(a0(169, 6.0), w(169, "delgadas", dt=-.5))','lineas(w(169, "empezó", dt=.1), w(169, "delgadas", dt=-.5))'),('lab(470, 860, "cuadro", a0(169, 6.2)','lab(470, 860, "cuadro", w(169, "empezó", dt=.3)'),
 ('w(154, q_, dt=-.05), 48, box=True) for k_, s_, x, q_ in NAT]','w(154, q_, dt=-.05), 40, box=True) for k_, s_, x, q_ in NAT]'),
 ('Prop3(1420, 1020, 470, lambda','Prop3(1420, 960, 470, lambda'),('Prop3(500, 1020, 470, lambda','Prop3(500, 960, 470, lambda')])
sub('dsl16.py',[('P = [(min(1560, max(330, a_)), min(812, max(250, b_))) for a_, b_ in P]; pen.poly(P, fill=wtr + (150,), outline=None, w=0)','BL.append(P)'),
 ('        if u > 0:\n            for x, y, a in ((690, 224, 0)','        if u > 0:\n            BL = []\n            for x, y, a in ((690, 224, 0)'),
 ('        m = ease_out(prog(t, lo(at2) + 1.0','''        if u > 0:
            from PIL import ImageChops, ImageDraw
            z = 4; sz = (pen.img.width // z, pen.img.height // z); q_ = SS_ / z; m1, m2 = Image.new("L", sz, 0), Image.new("L", sz, 0); ImageDraw.Draw(m1).polygon([(a * q_, b * q_) for a, b in A_], fill=255); [ImageDraw.Draw(m2).polygon([(a * q_, b * q_) for a, b in P], fill=225) for P in BL]; la = Image.new("RGBA", pen.img.size, wtr + (0,)); la.putalpha(ImageChops.multiply(m1, m2.filter(ImageFilter.GaussianBlur(5))).resize(pen.img.size, Image.BILINEAR)); pen.img.alpha_composite(la); [pen.line([(x, y), (x + 70, y - 4)], (176, 200, 206), 4) for x, y in [(random.Random(i).uniform(430, 1420), random.Random(i + 90).uniform(340, 730)) for i in range(int(34 * u))]]
        m = ease_out(prog(t, lo(at2) + 1.0''')])
print('ok')
