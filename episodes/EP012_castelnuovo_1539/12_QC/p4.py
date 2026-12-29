p='things3.py'; s=open(p,encoding='utf-8').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
sub(".33 * K, .29 * K, pole)",".292 * K, .262 * K, pole)")
i=s.index("    for i in range(9): u = i / 8; p = Nn("); j=s.index("    # tail\n")
s=s[:i]+'''    fl = .06 if gait == "gallop" else .0; tp_, lo_ = [], []
    for i in range(11): u = i / 10; p = Nn(lerp(-.13, .23, u), 0, lerp(.10, .575, u)); tp_.append(p + NF.l * sd * .012 * K); z = (.020 if i % 2 else .0) + .010 * math.sin(t * 6 + i); lo_.append(p - NF.f * (.02 + fl) * K + NF.l * sd * .098 * K - NF.u * (.115 + z * 1.6) * K)
    rig.op_poly(tp_ + lo_[::-1], rig.tone(mane, unit(NF.l * sd + NF.u * .6)), OUT, rig.lw); [rig.op_line([a, a + (b - a) * .85], mixc(mane, BLACK if sum(mane) > 300 else (120, 100, 90), .35), rig.lw * .7) for a, b in zip(tp_[1:-1], lo_[1:-1])]; p = Nn(.25, 0, .58); rig.op_poly([p, p + NF.f * .10 * K - NF.u * .07 * K + NF.l * .02 * K, p + NF.f * .05 * K - NF.u * .09 * K - NF.l * .02 * K], rig.tone(mane, NF.f), OUT, rig.lw * .7)
'''+s[j:]
sub("pen.ellipse(a[0], a[1], self.h * .17, self.h * .14, fill=(255, 214, 120), outline=None, w=0); pen.ellipse(a[0], a[1], self.h * .09, self.h * .08, fill=(255, 248, 220), outline=None, w=0)","star(pen, a[0], a[1], self.h * .24, b)")
sub("(pen.ellipse(m[0], m[1], L * .05, L * .035, fill=(255, 210, 120), outline=None, w=0) if s < .14 else None)","(star(pen, m[0], m[1], L * .07, m2) if s < .14 else None)")
sub("class Cannon:","""def star(pen, x, y, r, toward=None, seed=3):
    \"\"\"muzzle flash: a ragged star pulled toward the line of fire\"\"\"
    rd = random.Random(seed + int(x)); dx, dy = (0, 0) if toward is None else (toward[0] - x, toward[1] - y); L = max(1, math.hypot(dx, dy)); dx, dy = dx / L * r * .6, dy / L * r * .6
    for k, c in ((1.0, (240, 130, 50)), (.72, (255, 206, 110)), (.40, (255, 250, 224))): pen.poly([(x + dx * k + math.cos(a) * r * k * q, y + dy * k + math.sin(a) * r * k * q * .85) for a, q in ((i * math.pi / 9, rd.uniform(.85, 1.25) if i % 2 == 0 else .48) for i in range(18))], fill=c, outline=None, w=0)


class Cannon:""")
open(p,'w',encoding='utf-8',newline='').write(s)
p='fig3.py'; s=open(p,encoding='utf-8').read()
sub("/ 2 - .05) * q; rr.append","/ 2 - .05) * q * (.55 if hip0[1] > .7 else 1); rr.append")
open(p,'w',encoding='utf-8',newline='').write(s)
