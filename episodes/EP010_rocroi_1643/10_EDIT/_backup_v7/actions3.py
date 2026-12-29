# -*- coding: utf-8 -*-
"""v5 action library (EP009 Pavía 1525) — gunpowder-age acts. acts.Hum delegates every act in ACTS here.

arcabuz    arquebusier cycle from the script: aim -> FIRE (flash + smoke) -> step back -> reload with the ramrod -> aim again
           kw: per (cycle s, default 5.2), fire_at (absolute s for a single shot instead of the cycle), off (phase)
aim        hold aim (kw fire_at: one shot)          reload   ramrod loop, gun upright
pike       pike levelled at chest height, short push (kw push=0..1 amplitude)       pike_up  pike upright (march / stand)
dig        sapper swinging a pick at a wall (kw tool='pick'|'ram')
quill      seated at a table writing a letter (the table is part of the plate)      read_letter  standing, reading a sheet
lift_king  two-hand grab / lift (soldiers seizing the fallen king)                  point    arm pointing forward (orders)
kneel_up   rising from the ground in heavy armour (struggling)                       gout_sit  sitting in a chair giving orders (Leyva)
"""
import math
from ink import lerp, clamp, ease_io, ease_out
from civil import civ, pose, blink, breathe, OUT
import ren

ACTS = {"address", "present", "nod", "wave_cam", "point_cam", "portrait", "arcabuz", "aim", "reload", "pike", "pike_up", "dig", "quill", "read_letter", "lift_king", "point", "kneel_up", "gout_sit", "kneel_surrender"}


def _gun_from_hands(pen, o, h, d, t, lit=True):
    hn, hf = o["handN"], o["handF"]
    ang = math.degrees(math.atan2(-(hf[1] - hn[1]), (hf[0] - hn[0]) * d))
    return ren.arquebus(pen, hn, ang, h, d, lit=lit, t=t)


def _ramrod(pen, top, h, u):
    lw = max(1.5, h * 0.0065)
    y = top[1] - h * 0.12 * (0.5 + 0.5 * math.sin(u * math.pi * 2))
    pen.line([(top[0], y), (top[0], y + h * 0.2)], OUT, lw * 2.0); pen.line([(top[0], y), (top[0], y + h * 0.2)], (210, 190, 150), lw * 1.0)


def _pick(pen, hand, ang, h):
    lw = max(1.5, h * 0.0065); a = math.radians(ang); up = (math.sin(a), -math.cos(a)); n = (-up[1], up[0])
    p0 = (hand[0] - up[0] * h * 0.06, hand[1] - up[1] * h * 0.06); p1 = (hand[0] + up[0] * h * 0.30, hand[1] + up[1] * h * 0.30)
    pen.line([p0, p1], OUT, lw * 2.6); pen.line([p0, p1], ren.WOOD, lw * 1.4)
    pen.poly([(p1[0] - n[0] * h * 0.10 + up[0] * h * 0.02, p1[1] - n[1] * h * 0.10 + up[1] * h * 0.02), (p1[0], p1[1] - h * 0.0), (p1[0] + n[0] * h * 0.10 + up[0] * h * 0.03, p1[1] + n[1] * h * 0.10 + up[1] * h * 0.03),
              (p1[0] + up[0] * h * 0.03, p1[1] + up[1] * h * 0.03)], fill=ren.STEEL_D, outline=OUT, w=lw * 0.8)


def draw(hum, pen, t, D, key):
    k = hum.kw; h = hum.h; d = hum.d; x = hum.x; g = hum.g; a = hum.act; sd = k.get("seed", __import__("zlib").crc32(str(hum.who).encode()) % 7 * 0.37)
    tt = max(0.0, t - k.get("t0", 0.0)); view = k.get("view", "side"); post = None
    expr = dict(eyes=blink(t, sd), mouth=k.get("mouth", "line"), brow=k.get("brow", "neutral"))
    P = pose(bob=breathe(t, h, sd), **expr)

    # ---- v6: facing the camera (view defaults to 'front'; eyes meet the lens) ----
    if a in ("address", "present", "nod", "wave_cam", "point_cam", "portrait"):
        view = k.get("view", "front")
        talk = k.get("talk", a in ("address", "present"))
        if talk:   # lip flap with syllable rhythm, pauses every few seconds
            ph = tt * k.get("rate", 8.5) + sd * 3
            pause = (tt + sd) % 3.4 > 2.7
            P.update(mouth="talk" if not pause else "line", mouth_open=0.25 + 0.55 * abs(math.sin(ph)) * abs(math.sin(ph * 0.37 + 1.1)))
        P.update(roll=2.5 * math.sin(tt * 0.9 + sd), nod=0.25 * max(0.0, math.sin(tt * 2.3 + sd)) if talk or a == "nod" else 0.0)
        if a == "nod": P.update(nod=0.9 * max(0.0, math.sin(tt * 4.0)), mouth=k.get("mouth", "smile"))
        if a == "address":   # conversational hand beats on stressed syllables
            gb = abs(math.sin(tt * 1.7 + sd)) ** 3
            P.update(armN=(lerp(12, 64, gb), lerp(20, 96, gb)), armF=(lerp(8, 30, gb * 0.6), lerp(14, 60, gb * 0.6)),
                     brow="raised" if (tt + sd) % 4.0 < 0.6 else k.get("brow", "neutral"))
        elif a == "present":   # open palm out to one side, as if showing the viewer something
            e = ease_io(clamp(tt / 0.6)); P.update(armN=(lerp(10, 82, e), lerp(14, 8, e)), brow=k.get("brow", "raised"))
        elif a == "wave_cam":
            P.update(armN=(150, 20 + 25 * math.sin(tt * 9)), mouth=k.get("mouth", "smile_open"), eyes=k.get("eyes", "happy" if (tt % 2.0) < 0.6 else expr["eyes"]))
        elif a == "point_cam":   # points straight at the viewer (arm toward the lens reads foreshortened)
            e = ease_io(clamp(tt / 0.4)); P.update(armN=(lerp(10, 92, e), lerp(14, 0, e)), brow=k.get("brow", "focused"), mouth=k.get("mouth", "talk"), mouth_open=0.5)
        elif a == "portrait":   # still, dignified: breath, slow blink, tiny head drift
            P.update(roll=1.2 * math.sin(tt * 0.5 + sd), mouth=k.get("mouth", "line"), brow=k.get("brow", "neutral"))
        if k.get("weapon"):
            w_ = k["weapon"]; post = lambda pen, o, w_=w_: ren.draw_weapon(pen, w_, o, h, d, t)
    elif a in ("arcabuz", "aim"):
        per = k.get("per", 5.2)
        if a == "aim" or k.get("fire_at") is not None:
            fa = k.get("fire_at"); u = 0.2 if fa is None else (0.2 if t < fa else 0.23 + min(0.15, (t - fa) / per))
        else:
            u = _cyc(tt, per, k.get("off", sd))
        # phases: 0-0.22 aim, 0.22 shot, 0.22-0.38 recoil + step back, 0.38-0.82 reload, 0.82-1 raise
        aim_w = 1.0 if u < 0.38 else (0.0 if u < 0.82 else ease_io((u - 0.82) / 0.18))
        rec = math.exp(-max(0.0, u - 0.22) * 40) if u >= 0.22 else 0.0
        back = clamp((u - 0.24) / 0.1) * (1 - clamp((u - 0.85) / 0.15)) * h * 0.10
        x = x - back * d
        if aim_w > 0.02:
            sh_ = (x + d * h * 0.02, g - h * 0.79 + h * 0.01 * rec)   # shoulder (side rig)
            P.update(lean=lerp(0, 6, aim_w) - rec * 10, tilt=10 * aim_w, legs=((0.10, 0), (-0.10, 0)), brow="focused", eyes="half" if aim_w > 0.9 else expr["eyes"],
                     handN=(lerp(x + d * h * 0.02, sh_[0] + d * h * 0.04, aim_w), lerp(g - h * 0.50, sh_[1] + h * 0.07, aim_w)),
                     handF=(lerp(x + d * h * 0.10, sh_[0] + d * h * 0.27, aim_w), lerp(g - h * 0.55, sh_[1] + h * 0.05, aim_w)))
            shot = (u - 0.22) / 0.16 if u >= 0.22 else -1
            def post(pen, o, shot=shot):
                g_ = _gun_from_hands(pen, o, h, d, t)
                if 0 <= shot <= 1: ren.muzzle_blast(pen, g_["muzzle"], g_["f"], h, shot)
            if 0.22 <= u < 0.6:   # the smoke cloud lingers where the shot was fired
                pass
        else:
            ur = (u - 0.38) / 0.44
            P.update(armF=(42, 60), armN=(120 + 20 * math.sin(ur * 12), 60), lean=4, tilt=8, brow="focused")
            def post(pen, o, ur=ur):
                hf = o["handF"]; ren.arquebus(pen, (hf[0], hf[1] + h * 0.10), 88, h, d, lit=True, t=t)
                _ramrod(pen, (hf[0] + d * h * 0.012, hf[1] - h * 0.30), h, ur * 3)
        if u >= 0.22 and u < 0.7 and k.get("smoke", True):   # drifting cloud left behind
            sk = (u - 0.22) / 0.48
            sm = (hum.x + d * h * (0.55 + 0.3 * sk), g - h * (0.72 + 0.12 * sk))
            for i in range(5):
                pen.ellipse(sm[0] + (i - 2) * h * 0.06, sm[1] - (i % 2) * h * 0.04, h * (0.08 + 0.05 * sk), h * (0.06 + 0.04 * sk), fill=(228, 224, 216, int(120 * (1 - sk))), outline=None, w=0)
    elif a == "reload":
        ur = _cyc(tt, k.get("per", 2.0), sd)
        P.update(armF=(42, 60), armN=(120 + 20 * math.sin(ur * 12), 60), lean=4, tilt=8, brow="focused")
        def post(pen, o):
            hf = o["handF"]; ren.arquebus(pen, (hf[0], hf[1] + h * 0.10), 88, h, d, lit=True, t=t)
            _ramrod(pen, (hf[0] + d * h * 0.012, hf[1] - h * 0.30), h, ur)
    elif a == "pike":
        u = _cyc(tt, k.get("per", 1.6), sd); push = k.get("push", 0.6) * max(0.0, math.sin(2 * math.pi * u))
        P.update(lean=lerp(6, 18, push), armN=(lerp(62, 80, push), lerp(70, 30, push)), armF=(lerp(84, 96, push), lerp(30, 6, push)),
                 legs=((lerp(0.10, 0.16, push), 0), (-0.14, 0)), brow="angry" if push > 0.3 else "focused", mouth="scream" if push > 0.8 and k.get("shout") else "line")
        post = lambda pen, o: ren.pike(pen, o["handN"], 84 * d, h)
    elif a == "pike_up":
        P.update(armN=(24, 70), armF=(10, 20))
        post = lambda pen, o: ren.pike(pen, o["handN"], 3 * d, h)
    elif a == "dig":
        u = _cyc(tt, k.get("per", 1.2), sd); up = math.sin(math.pi * clamp(u / 0.6)) if u < 0.6 else 0.0
        P.update(lean=lerp(22, -6, up), armN=(lerp(60, 170, up), lerp(20, 40, up)), armF=(lerp(56, 160, up), lerp(26, 40, up)), legs=((0.12, 0), (-0.12, 0)), brow="focused")
        post = lambda pen, o: _pick(pen, o["handN"], lerp(120, -40, up) * d, h)
    elif a == "quill":
        u = tt * 4 + sd
        P.update(hip=(0, 0.42), legs=((0.22, 0), (0.18, 0)), lean=14, tilt=18, armN=(58 + 3 * math.sin(u), 80 + 5 * math.cos(u * 1.3)), armF=(52, 84), brow=k.get("brow", "sad"))
        def post(pen, o):
            hn = o["handN"]; lw = max(1.5, h * 0.004)
            pen.poly([(hn[0] - d * h * 0.02, hn[1] - h * 0.12), (hn[0] + d * h * 0.012, hn[1] - h * 0.14), (hn[0] + d * h * 0.004, hn[1]), (hn[0] - d * h * 0.004, hn[1])], fill=(246, 244, 236), outline=OUT, w=lw)
    elif a == "read_letter":
        P.update(armN=(70, 70), armF=(66, 74), tilt=16, brow=k.get("brow", "sad"))
        def post(pen, o):
            a_, b_ = o["handN"], o["handF"]; cx, cy = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2 - h * 0.04; s = h * 0.07
            pen.poly([(cx - s, cy - s * 1.1), (cx + s, cy - s * 1.2), (cx + s, cy + s), (cx - s, cy + s * 1.1)], fill=(240, 232, 210), outline=OUT, w=max(1.5, h * 0.004))
            for i in range(4): pen.line([(cx - s * 0.7, cy - s * 0.6 + i * s * 0.4), (cx + s * 0.7, cy - s * 0.65 + i * s * 0.4)], (110, 90, 70), max(1, h * 0.003))
    elif a == "lift_king":
        u = _cyc(tt, k.get("per", 1.8), sd); pull = math.sin(math.pi * u) ** 2
        P.update(lean=lerp(36, 22, pull), hip=(0, lerp(0.22, 0.12, pull)), armN=(lerp(70, 50, pull), 30), armF=(lerp(66, 46, pull), 34), legs=((0.12, 0), (-0.14, 0)), brow="angry", mouth="open" if pull > 0.6 else "line")
    elif a == "point":
        P.update(armN=(96, 4), brow="focused", lean=-2, mouth="talk" if (t * 4) % 2 < 1 else "line", mouth_open=0.5)
    elif a == "kneel_up":   # an armoured knight trying to rise from the mud: push up, sink back
        u = _cyc(tt, k.get("per", 2.4), sd); e = math.sin(math.pi * u)
        P.update(hip=(0, lerp(0.62, 0.42, e)), legs=((0.12, 0), (-0.22, 0)), lean=lerp(40, 24, e), armN=(30, 20), armF=(20, 30), brow="sad", mouth="o", sweat=True)
    elif a == "kneel_surrender":   # on one knee, offering the sword hilt-first / gauntlet
        e = ease_io(clamp(tt / 0.8)); P.update(hip=(0, 0.5), legs=((0.06, 0), (-0.25, 0)), lean=lerp(0, 12, e), tilt=14, armN=(lerp(20, 88, e), 10), brow="sad", eyes="half")
        if k.get("weapon"): post = lambda pen, o: ren.estoque(pen, o["handN"], 120 * d, h)
    elif a == "gout_sit":   # seated in a chair, orders with the near hand, a stick in the far
        u = _cyc(tt, k.get("per", 2.6), sd); e = math.sin(math.pi * u) ** 2
        P.update(hip=(0, 0.42), legs=((0.22, 0), (0.18, 0)), lean=-4, armN=(lerp(40, 110, e), lerp(40, 10, e)), armF=(20, 30), mouth="talk" if e > 0.4 else "line", mouth_open=0.6, brow="focused")
        def post(pen, o):
            hf = o["handF"]; pen.line([hf, (hf[0] + d * h * 0.04, g)], OUT, max(2, h * 0.01)); pen.line([hf, (hf[0] + d * h * 0.04, g)], (130, 92, 56), max(1.5, h * 0.006))

    if k.get("pose"): P.update(k["pose"])
    o = civ(pen, hum.who, P, x, g, h, d, key=key or hum.key, shadow=k.get("shadow", True), view=view)
    if post: post(pen, o)
    if k.get("post"): k["post"](pen, o, t)
    return o


def _cyc(t, per, off=0.0): return ((t + off) % per) / per


# ------------------------------------------------------------------ cannon (artillery piece on a two-wheeled carriage)
def cannon(pen, x, g, s, t, d=1, fire_at=None, per=None, tint=None):
    """s = wheel radius in px. fire_at: absolute time of a shot (or per = repeat period). Recoil + flash + smoke."""
    lw = max(1.5, s * 0.06); k = -1.0
    if fire_at is not None and t >= fire_at: k = (t - fire_at) / 2.2
    if per: k = ((t % per) / 2.2) if (t % per) < 2.2 else -1
    rec = (math.exp(-k * 5) * s * 0.9 if 0 <= k <= 1 else 0)
    x = x - rec * d
    wood = (110, 78, 50); iron = (70, 72, 78); bronze = (176, 130, 64)
    # trail
    pen.poly([(x - d * s * 2.4, g - s * 0.1), (x + d * s * 0.2, g - s * 1.2), (x + d * s * 0.5, g - s * 0.9), (x - d * s * 2.2, g + s * 0.05)], fill=wood, outline=OUT, w=lw)
    # barrel (bronze culverin)
    b0 = (x - d * s * 0.9, g - s * 1.05); b1 = (x + d * s * 2.6, g - s * 1.45)
    pen.poly(limb_poly_([b0, b1], [s * 0.62, s * 0.42]), fill=bronze, outline=OUT, w=lw)
    for u in (0.15, 0.45, 0.8):
        p = (lerp(b0[0], b1[0], u), lerp(b0[1], b1[1], u)); pen.line([(p[0], p[1] - s * 0.3), (p[0] + d * s * 0.05, p[1] + s * 0.3)], (130, 90, 44), lw * 1.2)
    pen.ellipse(b0[0] - d * s * 0.2, b0[1], s * 0.16, s * 0.16, fill=bronze, outline=OUT, w=lw)
    # wheel
    wc = (x, g - s)
    pen.ellipse(wc[0], wc[1], s, s, fill=None, outline=OUT, w=lw * 3.2); pen.ellipse(wc[0], wc[1], s, s, fill=None, outline=wood, w=lw * 1.8)
    for i in range(8):
        a = i * math.pi / 4 + (rec / s) * 0.6 * d
        pen.line([wc, (wc[0] + math.cos(a) * s * 0.92, wc[1] + math.sin(a) * s * 0.92)], wood, lw * 1.2)
    pen.ellipse(wc[0], wc[1], s * 0.16, s * 0.16, fill=iron, outline=OUT, w=lw)
    if 0 <= k <= 1:
        f = (d * math.cos(math.radians(7)), -math.sin(math.radians(7)))
        ren.muzzle_blast(pen, (b1[0] + d * s * 0.1, b1[1]), f, s * 6.0, k)


def limb_poly_(pts, w):
    from civil import limb_poly
    return limb_poly(pts, w)


def cannonball_trail(pen, a, b, t0, t, dur=0.6, s=10):
    """a ball flying from a to b (screen pts) starting at t0"""
    u = (t - t0) / dur
    if 0 <= u <= 1:
        p = (lerp(a[0], b[0], u), lerp(a[1], b[1], u) - math.sin(math.pi * u) * 80)
        pen.ellipse(p[0], p[1], s, s, fill=(40, 40, 44), outline=OUT, w=2)
        for i in range(1, 5):
            q = (lerp(a[0], b[0], u - i * 0.03), lerp(a[1], b[1], u - i * 0.03) - math.sin(math.pi * (u - i * 0.03)) * 80)
            pen.ellipse(q[0], q[1], s * (1 - i * 0.15), s * (1 - i * 0.15), fill=(200, 196, 190, 120 - i * 25), outline=None, w=0)
