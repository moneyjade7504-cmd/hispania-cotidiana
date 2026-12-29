# -*- coding: utf-8 -*-
"""Action library v1 — story actions for history scripts (acts.Hum delegates every act in ACTS here).

Combat (restrained, no gore):  strike, block, thrust, throw, sling, charge, guard
Command / emotion:              shout, cheer, salute, argue, bow, mourn, surrender, collapse, look_far, weak
Work / daily:                   drink, write, carry_stone, lift_stone, climb
All take the usual Hum(who, x, g, h, d, act, **kw); common kw: per (cycle s), t0 (start), weapon/shield
(arms.kit names: gladius, falcata, pilum, spear, sling / scutum, caetra), plus pose= overrides.
Cycles are looped from t0; one-shot acts (collapse, surrender, bow, throw with once=True) hold their end pose.
"""
import math
from ink import lerp, clamp, ease_io, ease_out, prog
from civil import civ, pose, blink, breathe, OUT
import arms

ACTS = {"strike", "block", "thrust", "throw", "sling", "charge", "guard", "shout", "cheer", "salute", "argue", "bow", "mourn",
        "surrender", "collapse", "look_far", "weak", "drink", "write", "carry_stone", "lift_stone", "climb"}


def _cyc(t, per, off=0.0): return ((t + off) % per) / per


def _hold(t, t0, dur): return ease_io(clamp((t - t0) / max(dur, 1e-3)))


def draw(hum, pen, t, D, key):
    k = hum.kw; h = hum.h; d = hum.d; x = hum.x; g = hum.g; a = hum.act; sd = k.get("seed", hash(hum.who) % 7 * 0.37)
    tt = max(0.0, t - k.get("t0", 0.0)); view = k.get("view", "side"); post = None
    expr = dict(eyes=blink(t, sd), mouth=k.get("mouth", "line"), brow=k.get("brow", "neutral"))
    P = pose(bob=breathe(t, h, sd), **expr)
    wp, sh = k.get("weapon"), k.get("shield")

    if a == "strike":   # sword: wind-up over the shoulder, fast diagonal cut, recover
        u = _cyc(tt, k.get("per", 0.95), sd); up = math.sin(math.pi * clamp(u / 0.55)) if u < 0.55 else 0.0
        hit = 0.55 <= u < 0.7
        P.update(lean=lerp(-4, 16, 1 - up) if u >= 0.55 else lerp(4, -6, up), armN=(lerp(70, 165, up), lerp(10, 70, up)), armF=(40, 50),
                 legs=((0.10, 0), (-0.10, 0)), brow="angry", mouth="scream" if hit else "line")
        ang = lerp(130, -30, up) * d
        post = lambda pen, o: arms.sword(pen, o["handN"], ang, h, wp or "gladius")
    elif a == "block":   # brace behind the shield, small recoil when hit (k hit_every)
        u = _cyc(tt, k.get("per", 1.4), sd); rec = math.exp(-((u - 0.1) % 1.0) * 9) * 0.6
        P.update(lean=10 - rec * 14, armF=(95, 50), armN=(30, 40), legs=((0.12, 0), (-0.12, 0)), brow="focused", mouth="line")
        post = lambda pen, o: _shield(pen, o, sh or "scutum", h, d, raise_=1.0)
    elif a == "thrust":   # spear / pilum thrust: lunge forward, arm extends, recoil
        u = _cyc(tt, k.get("per", 1.0), sd); ext = math.sin(math.pi * clamp(u / 0.4)) if u < 0.4 else 0.0
        P.update(lean=lerp(2, 18, ext), armN=(lerp(80, 96, ext), lerp(80, 0, ext)), armF=(lerp(70, 92, ext), lerp(60, 10, ext)),
                 legs=((lerp(0.08, 0.16, ext), 0), (-0.12, 0)), brow="angry", mouth="scream" if ext > 0.8 else "line")
        post = lambda pen, o: arms.pole_weapon(pen, o["handN"], 84 * d, h, wp or "spear")
    elif a == "throw":   # javelin: wind back, release, the javelin flies on (once=True: a single throw)
        per = k.get("per", 1.6); u = clamp(tt / per) if k.get("once") else _cyc(tt, per, sd)
        back = clamp(u / 0.45); rel = clamp((u - 0.45) / 0.15)
        P.update(lean=lerp(-8, 14, rel), armN=(lerp(110, 175, back) if rel <= 0 else lerp(175, 70, rel), lerp(20, 60, back) * (1 - rel)), armF=(lerp(60, 100, back), 30),
                 legs=((0.12, 0), (-0.10, 0)), brow="angry", mouth="scream" if 0 < rel < 1 else "line")
        def post(pen, o, u=u, rel=rel):
            if rel <= 0: arms.pole_weapon(pen, o["handN"], -60 * d, h, wp or "pilum")
            else:   # projectile arc from the hand
                f = clamp((u - 0.45) / 0.55); sx, sy = o["handN"]
                px = sx + d * f * h * 2.6; py = sy - h * 0.5 * math.sin(math.pi * f) + f * h * 0.2
                ang = math.degrees(math.atan2(h * 0.2 - h * 0.5 * math.pi * math.cos(math.pi * f), d * h * 2.6))
                L = h * 0.5; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                pen.line([(px - ca * L * d * 0.5, py - sa * L * 0.5), (px + ca * L * d * 0.5, py + sa * L * 0.5)], (120, 90, 60), max(2, h * 0.008))
    elif a == "sling":   # whirl overhead 2 turns, release forward
        u = _cyc(tt, k.get("per", 1.5), sd); rel = u > 0.75
        P.update(armN=(165, 20) if not rel else (lerp(165, 80, clamp((u - 0.75) / 0.1)), 10), armF=(60, 40), lean=8 if rel else -2, brow="focused", legs=((0.10, 0), (-0.08, 0)))
        def post(pen, o, u=u):
            hx, hy = o["handN"]
            if u <= 0.75:
                a_ = u / 0.75 * 4 * math.pi; R = h * 0.2
                px, py = hx + math.cos(a_) * R, hy - h * 0.02 + math.sin(a_) * R * 0.35
                pen.line([(hx, hy), (px, py)], (196, 170, 120), max(2, h * 0.006)); pen.ellipse(px, py, h * 0.02, h * 0.014, fill=(110, 80, 54), outline=OUT, w=2)
            else:   # released: the empty sling swings down from the hand, the stone flies on
                f = (u - 0.75) / 0.25; sw_ = math.sin(f * 9) * 0.5 * (1 - f); L_ = h * 0.2
                px, py = hx + math.sin(sw_) * L_ * d, hy + math.cos(sw_) * L_
                pen.line([(hx, hy), (px, py)], (196, 170, 120), max(2, h * 0.006)); pen.ellipse(px, py, h * 0.018, h * 0.012, fill=(110, 80, 54), outline=OUT, w=2)
                pen.ellipse(hx + d * f * h * 3, hy - h * 0.1 * math.sin(math.pi * f), h * 0.012, h * 0.012, fill=(180, 174, 160), outline=OUT, w=1.5)
    elif a == "guard":   # standing watch with a spear, slow look left/right
        P.update(armN=(18, 70), tilt=8 * math.sin(tt * 0.6 + sd), gaze=math.sin(tt * 0.6 + sd), brow="focused")
        post = lambda pen, o: (arms.pole_weapon(pen, o["handN"], 4 * d, h, wp or "spear"), _shield(pen, o, sh, h, d) if sh else None)
    elif a == "shout":   # rallying cry: fist up, open mouth, bounce on the beat
        u = _cyc(tt, k.get("per", 0.8), sd); b = abs(math.sin(math.pi * u))
        P.update(armN=(155 + 10 * b, 30), armF=(30, 40), mouth="scream", brow="angry", lean=-4, bob=-b * 0.01 * h)
        if wp: post = lambda pen, o: arms.sword(pen, o["handN"], -150 * d, h, wp)
    elif a == "cheer":
        u = _cyc(tt, k.get("per", 0.7), sd); b = abs(math.sin(math.pi * u))
        P.update(armN=(150 + 18 * b, 20), armF=(145 + 18 * b, 20), mouth="laugh", eyes="happy", bob=-b * 0.025 * h)
    elif a == "salute":   # arm raised forward, palm down; holds while the beat lasts
        e = _hold(tt, 0.0, 0.4); P.update(armN=(lerp(10, 125, e), lerp(14, 0, e)), brow="focused", lean=-2)
    elif a == "argue":
        u = tt * 2.6 + sd; P.update(armN=(50 + 45 * max(0, math.sin(u)), 40), armF=(40 + 40 * max(0, math.sin(u + 2)), 50), mouth="talk" if (t * 6) % 2 < 1.1 else "open",
                                    brow="angry", lean=6 + 4 * math.sin(u))
    elif a == "bow":    # reverence: one-shot bow, held
        e = _hold(tt, 0.0, 0.8); P.update(lean=lerp(0, 38, e), tilt=lerp(0, 18, e), armN=(lerp(10, 40, e), 60), armF=(lerp(10, 36, e), 60), eyes="closed" if e > 0.8 else expr["eyes"])
    elif a == "mourn":  # kneeling, hands to face
        P.update(hip=(0, 0.5), legs=((0.06, 0), (-0.25, 0)), lean=26, tilt=20, armN=(150, 150), armF=(146, 150), eyes="closed", brow="sad", tears=True, mouth="cry" if (t % 2) < 1 else "sad")
    elif a == "surrender":   # drop to the knees, hands open and raised (one-shot)
        e = _hold(tt, 0.0, 0.9); P.update(hip=(0, lerp(0, 0.5, e)), legs=((0.06, 0), (lerp(0, -0.25, e), 0)), armN=(lerp(10, 140, e), 30), armF=(lerp(10, 136, e), 30),
                                          brow="sad", mouth="frown", tilt=lerp(0, 12, e))
    elif a == "collapse":    # exhausted / struck down (non-graphic): stagger, knees give way, slump
        e1 = _hold(tt, 0.0, 0.5); e2 = _hold(tt, 0.5, 0.8)
        P.update(lean=lerp(0, -14, e1) + lerp(0, 40, e2), hip=(0, lerp(0, 0.55, e2)), legs=((lerp(0, 0.08, e2), 0), (lerp(0, -0.24, e2), 0)),
                 armN=(lerp(10, 30, e2), 40), armF=(lerp(10, 26, e2), 40), eyes="closed" if e2 > 0.6 else "half", brow="sad", mouth="o" if e1 < 1 else "line", tilt=lerp(0, 24, e2))
    elif a == "look_far":    # shading the eyes, scanning the horizon
        P.update(armN=(150, 128), tilt=-6, gaze=0.8, brow="focused", lean=-2 + math.sin(tt * 0.7) * 2)
    elif a == "weak":        # hunger / siege: slumped, slow sway, half-closed eyes
        P.update(lean=14 + 3 * math.sin(tt * 0.9 + sd), tilt=14, armN=(4, 10), armF=(2, 8), eyes="half", brow="sad", mouth="frown", bob=0.012 * h)
    elif a == "drink":       # cup to the mouth every few seconds
        u = _cyc(tt, k.get("per", 3.0), sd); up = math.sin(math.pi * clamp(u / 0.4)) if u < 0.4 else 0.0
        P.update(armN=(lerp(30, 140, up), lerp(80, 150, up)), tilt=lerp(0, -16, up), eyes="closed" if up > 0.7 else expr["eyes"])
        post = lambda pen, o: _cup(pen, o["handN"], h)
    elif a == "write":       # scribe with a wax tablet, stylus moving
        u = tt * 5 + sd; P.update(armF=(62, 96), armN=(56 + 3 * math.sin(u), 92 + 6 * math.cos(u * 1.3)), tilt=18, brow="focused")
        post = lambda pen, o: _tablet(pen, o, h, d)
    elif a in ("carry_stone", "lift_stone"):
        if a == "lift_stone":   # lift a stone from the ground onto a wall course, loop
            u = _cyc(tt, k.get("per", 2.2), sd); up = ease_io(clamp((u - 0.1) / 0.5)); P.update(lean=lerp(40, -4, up), hip=(0, lerp(0.25, 0, up)), armN=(lerp(40, 150, up), lerp(40, 60, up)),
                                                                                         armF=(lerp(36, 146, up), lerp(40, 60, up)), brow="focused", mouth="line" if up < 0.9 else "o")
        else:
            P.update(armN=(42, 80), armF=(40, 84), lean=8, brow="focused")
        post = lambda pen, o: _stone(pen, o, h)
    elif a == "climb":       # up a ladder placed at x: actor rises over `dur`
        dur = k.get("dur", 3.0); rise = k.get("rise", 0.5 * h); f = clamp(tt / dur); g = g - rise * f
        u = tt * 1.6; P.update(legs=((0.04, 0.06 * max(0, math.sin(u * math.pi))), (0.04, 0.06 * max(0, -math.sin(u * math.pi)))),
                               armN=(150 + 12 * math.sin(u * math.pi), 40), armF=(150 - 12 * math.sin(u * math.pi), 40), lean=6)
        _ladder(pen, x + d * h * 0.1, hum.g, rise + h * 0.9, h)
        view = "back" if k.get("from_back", True) else view
    elif a == "charge":      # run with the weapon levelled (uses motion8 for planted feet + facing)
        import motion8
        if "_charge" not in k:   # set up once (never re-merge per frame)
            k["_charge"] = True; k.setdefault("run", True)
            k["pose"] = {**dict(armN=(88, 10), brow="angry", mouth="scream"), **(k.get("pose") or {})}
            w_ = wp or "spear"; user_post = k.get("post")
            def _p(pen, o, t, w_=w_, user_post=user_post):
                arms.pole_weapon(pen, o["handN"], 82 * (1 if o["handN"][0] >= o["hip"][0] else -1), h, w_)
                if user_post: user_post(pen, o, t)
            k["post"] = _p
        return motion8.draw_go(hum, pen, t, D, key)
    if k.get("pose"): P.update(k["pose"])
    o = civ(pen, hum.who, P, x, g, h, d, key=key or hum.key, shadow=k.get("shadow", True), view=view)
    if post: post(pen, o)
    if wp and a in ("block",): arms.sword(pen, o["handN"], 30 * d, h, wp)
    if k.get("post"): k["post"](pen, o, t)
    return o


def _shield(pen, o, kind, h, d, raise_=0.0):
    hf = o["handF"]
    if kind == "scutum": arms.scutum(pen, (hf[0] + d * h * 0.07, hf[1] - h * (0.06 + 0.04 * raise_)), h, d)
    elif kind == "caetra": arms.caetra(pen, (hf[0] + d * h * 0.05, hf[1] - h * 0.03), h)


def _cup(pen, hand, h):
    x, y = hand; s = h * 0.03
    pen.poly([(x - s * 0.6, y - s), (x + s * 0.6, y - s), (x + s * 0.45, y + s * 0.3), (x - s * 0.45, y + s * 0.3)], fill=(176, 120, 76), outline=OUT, w=max(1.5, h * 0.004))


def _tablet(pen, o, h, d):
    x, y = o["handF"]; w_ = h * 0.09
    pen.poly([(x, y - w_ * 0.5), (x + d * w_, y - w_ * 0.6), (x + d * w_, y + w_ * 0.2), (x, y + w_ * 0.3)], fill=(150, 110, 70), outline=OUT, w=max(1.5, h * 0.004))
    pen.poly([(x + d * w_ * 0.1, y - w_ * 0.38), (x + d * w_ * 0.9, y - w_ * 0.46), (x + d * w_ * 0.9, y + w_ * 0.1), (x + d * w_ * 0.1, y + w_ * 0.18)], fill=(90, 70, 50), outline=None)
    nx, ny = o["handN"]; pen.line([(nx, ny), (nx + d * h * 0.03, ny + h * 0.02)], (200, 190, 160), max(1.5, h * 0.004))


def _stone(pen, o, h):
    (ax, ay), (bx, by) = o["handN"], o["handF"]; cx, cy = (ax + bx) / 2, (ay + by) / 2 - h * 0.02; s = h * 0.06
    pen.poly([(cx - s, cy), (cx - s * 0.6, cy - s * 0.8), (cx + s * 0.7, cy - s * 0.7), (cx + s, cy + s * 0.2), (cx + s * 0.4, cy + s * 0.6), (cx - s * 0.7, cy + s * 0.5)], fill=(170, 160, 140), outline=OUT, w=max(1.5, h * 0.005))


def _ladder(pen, x, g, length, h):
    w_ = h * 0.12; top = g - length
    for sx in (-w_ / 2, w_ / 2): pen.line([(x + sx, g), (x + sx * 0.85, top)], (120, 88, 58), max(3, h * 0.012))
    n = int(length / (h * 0.09))
    for i in range(1, n): pen.line([(x - w_ / 2, g - i * h * 0.09), (x + w_ / 2, g - i * h * 0.09)], (130, 96, 64), max(2, h * 0.008))
