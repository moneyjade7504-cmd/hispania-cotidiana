p='world12.py'; s=open(p,encoding='utf-8').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
sub("Scene((0, 3.4, -18), 0, 5.5, 58, haze=700)","Scene((0, 5.2, -25), 0, 1.0, 58, haze=800)")
sub("Scene((0, 2.9, -13), 0, 2.5, 60, haze=900)","Scene((0, 4.2, -17), 0, 0.0, 60, haze=900)")
sub("Scene((0, 2.8, -11), 0, 5, 62, haze=600)","Scene((0, 3.8, -15), 0, 2.0, 62, haze=700)")
sub("Scene((1.5, 2.9, -12), -3, 5, 60, haze=900)","Scene((2.2, 3.9, -13), -2, 1, 60, haze=900)")
sub("Scene((0, 16, -120), 0, 3, 50, haze=800)","Scene((0, 16, -120), 0, -3.06, 50, haze=800)")
sub("Scene((1, 3.0, -12), 5, 3.5, 60, haze=800)","Scene((1, 4.0, -13), 4, .5, 60, haze=800)")
sub("n1 = (a0 - 2.0 * (lv + 1) - rn.uniform(0, 3), f0 * 1.25), (a1 - 2.0 * (lv + 1) - rm.uniform(0, 3), f1 * 1.25);","n1 = (a0 - 2.0 * (lv + 1) - rn.uniform(0, 3), f0 * 1.25), (a1 - 2.0 * (lv + 1) - rm.uniform(0, 3), f1 * 1.25); rm.uniform(0, 1);")
i=s.index("            pen.poly([(-40, 470), (120, 300)"); j=s.index("            sea(pen, 566, 780, c0=mix(SEA0, SEA1, .35), seed=18, n=120)\n        if tower")
s=s[:i]+'''            S = Scene((300, 30, -470), -42, -3.0, 46, haze=1300); castelnuovo(S, 0, back=420); S.paint(pen)
'''+s[j:]
sub("            sea(pen, 566, 780, c0=mix(SEA0, SEA1, .35), seed=18, n=120)\n        if tower","            P = [S.P((x, 0, 1)) for x in np.linspace(-700, 420, 24)]; P = [q for q in P if -500 < q[0] < 2400]; pen.poly(P + [(max(P[-1][0], 2000), 700), (-60, 700)], fill=mix(SEA0, SEA1, .25), outline=None); sea(pen, max(q[1] for q in P) + 2, 780, c0=mix(SEA0, SEA1, .25), seed=18, n=150)\n        if tower")
# softer ruin profiles
sub("tops = [h * (1 - dmg * r.uniform(0, 1) ** 1.3) for _ in range(n * 2 + 1)]","raw = [r.uniform(0, 1) for _ in range(n * 2 + 3)]; tops = [h * (1 - dmg * (.25 * raw[i] + .5 * raw[i + 1] + .25 * raw[i + 2]) * 1.15) for i in range(n * 2 + 1)]")
sub("tp = [h * (1 - dmg * rd.random() ** 1.2) for _ in range(n)]","raw = [rd.random() for _ in range(n)]; ph = rd.random() * 6; tp = [h * (1 - dmg * clamp01(.22 + .55 * (.5 + .5 * math.sin(i * 6.283 / n + ph)) + .30 * (raw[i] - .5))) for i in range(n)]")
sub("def sh(c, k):","def clamp01(v): return max(0.0, min(1.0, v))\ndef sh(c, k):")
open(p,'w',encoding='utf-8',newline='').write(s)
