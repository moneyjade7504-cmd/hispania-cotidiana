# -*- coding: utf-8 -*-
"""EP007 — declarative actors: humans with action cycles and animals, all with planted feet.
Hum(who, x, g, h, d, act, **kw).draw(pen, t, D)   Ani(kind, x, g, s, d, ...).draw(pen, t, D)
Walking actors face the way they move and move at stride/(0.6*period) (no sliding)."""
import math
from ink import lerp, clamp, ease_io, ease_out, prog
from civil import civ, pose, walk_pose, walk_speed, blink, breathe, CAST
from castilla import *
from world import *

def _cyc(t, per, off=0.0): return ((t + off) % per) / per

TURN34 = {"idle", "talk", "listen", "laugh", "wave", "worried", "pray", "cough", "sleep"}


class Hum:
    def __init__(self, who, x, g, h, d=1, act="idle", key="day", **kw):
        self.who, self.x, self.g, self.h, self.d, self.act, self.key, self.kw = who, x, g, h, d, act, key, kw
    def draw(self, pen, t, D, key=None):
        ti = self.kw.get("t_in")
        if ti is not None:   # v9: steps into the shot on the word that names him
            if t < ti: return dict(handN=(self.x, self.g), handF=(self.x, self.g), head=(self.x, self.g))
            kw = self.kw; self.kw = {a_: b_ for a_, b_ in kw.items() if a_ != "t_in"}
            try:
                if t >= ti + 0.3: return self.draw(pen, t, D, key)
                from ink import Pen
                p2 = Pen(); u = (t - ti) / 0.3; o = self.draw(p2, t, D, key); im = p2.img; im.putalpha(im.getchannel("A").point(lambda v: int(v * u))); pen.img.alpha_composite(im); return o
            finally: self.kw = kw
        import actions2, actions3
        if self.act in actions3.ACTS:   # v5: gunpowder-age acts (arquebus cycle, pikes, sappers, letters)
            return actions3.draw(self, pen, t, D, key)
        if self.act in actions2.ACTS:   # v4: story actions (combat, command, emotion, work)
            return actions2.draw(self, pen, t, D, key)
        if self.act in ("go", "turn"):   # v3: 8-direction locomotion / turning (motion8)
            import motion8
            return (motion8.draw_go if self.act == "go" else motion8.draw_turn)(self, pen, t, D, key)
        k = self.kw; h = self.h; d = self.d; x = self.x; g = self.g; sd = k.get("seed", __import__("zlib").crc32(str(self.who).encode()) % 7 * 0.37)
        a = self.act; post = None
        expr = dict(eyes=blink(t, sd), mouth=k.get("mouth", "line"), brow=k.get("brow", "neutral"))
        if k.get("eyes"): expr["eyes"] = k["eyes"]
        for fx_ in ("sweat", "anger", "tears", "blush", "sparkle", "gaze"):
            if fx_ in k: expr[fx_] = k[fx_]
        P = pose(bob=breathe(t, h, sd), tilt=math.sin(t * 0.8 + sd) * 1.5, **expr)
        t0 = k.get("t0", 0.0)
        if a in ("walk", "carry", "walk_head", "sow", "spin_walk", "run"):
            per = k.get("per", 1.05 if a != "run" else 0.6); stride = k.get("stride", 0.30 if a != "run" else 0.42)
            v = walk_speed(h, per, stride)
            tt = max(0.0, t - t0)
            dist = v * tt
            stop = k.get("stop")
            if stop is not None and dist >= abs(stop - x):
                x = stop; P = pose(**expr); P.update(armN=(8, 12))
                if a == "carry": P.update(armN=(46, 78))
                if a == "walk_head": P.update(handN=None, armN=(-160, 10))
                if k.get("stop_act") == "wave": P.update(armN=(150, 20 + 20 * math.sin(t * 9)), mouth="smile")
            else:
                x = x + dist * d * {"side": 1.0, "front34": 0.71, "back34": 0.71}.get(k.get("view", "side"), 0.0)
                P = walk_pose(tt, h, per, stride=stride, phase=k.get("phase", 0.0), **expr)
                if a == "carry": P.update(armN=(46, 78))
                if a == "walk_head": P.update(armN=(-160, 12))
                if a == "spin_walk": P.update(armN=(40, 50), armF=(10, 120))
                if a == "sow":   # broadcast sowing: arm sweeps out once per step pair
                    u = _cyc(tt, per); P.update(armN=(lerp(-30, 110, math.sin(math.pi * u) ** 2), 10), armF=(40, 70))
            if a == "walk_head":
                post = lambda pen, o: jar(pen, o["head"][0], o["head"][1] - h * 0.07, h * 0.0042)
            if a == "carry":
                it = k.get("item", "basket")
                post = lambda pen, o: _carry_item(pen, it, o, h, t)
            if a == "spin_walk":
                post = lambda pen, o: spindle(pen, o["handN"], t, h * 0.0024)
            if a == "sow":
                post = lambda pen, o: _seeds(pen, o["handN"], t, h)
        elif a == "talk":
            P.update(mouth="talk" if (t * 6 + sd * 3) % 2 < 1.1 else "line", mouth_open=0.5, armN=(20 + 25 * max(0, math.sin(t * 2.4 + sd)), 40))
        elif a == "listen":
            P.update(tilt=6 + math.sin(t + sd) * 2, mouth=k.get("mouth", "line"))
        elif a == "laugh":
            P.update(mouth="open", mouth_open=0.7, eyes="happy", lean=-4 + math.sin(t * 10) * 2)
        elif a == "point":
            P.update(armN=(110, -10), mouth="talk" if (t * 5) % 2 < 1 else "line")
        elif a == "wave":
            P.update(armN=(150, 20 + 22 * math.sin(t * 9)), mouth="smile")
        elif a == "hoe":           # dig with an azada
            u = _cyc(t, k.get("per", 1.2), sd); up = math.sin(math.pi * clamp(u / 0.55)) if u < 0.55 else 0
            hit = u >= 0.55
            P.update(lean=lerp(28, 8, up), armN=(lerp(60, 170, up), lerp(30, 10, up)), armF=(lerp(55, 160, up), lerp(30, 20, up)))
            post = lambda pen, o: hoe(pen, o["handN"], (o["handN"][0] + d * lerp(110, -20, up), o["handN"][1] + lerp(80, -110, up)), h * 0.0028)
        elif a == "sickle":        # siega: bent over, near hand sweeps the sickle, far hand grabs stalks
            u = _cyc(t, k.get("per", 1.0), sd); sw = math.sin(2 * math.pi * u)
            P.update(lean=50, tilt=12, hip=(0, 0.08), legs=((0.10, 0), (-0.12, 0)), armN=(lerp(-25, 35, (sw + 1) / 2), 25), armF=(10, 30), mouth="line", brow="focused")
            post = lambda pen, o: sickle(pen, o["handN"], 90 * d + 60 * sw, h * 0.003)
        elif a == "weed":          # escarda: crouch, pull weeds by hand
            u = _cyc(t, k.get("per", 1.1), sd); pull = max(0, math.sin(2 * math.pi * u))
            P.update(lean=40, tilt=14, hip=(0, 0.35), legs=((0.06, 0), (-0.18, 0)), armN=(lerp(40, 70, pull), lerp(0, 50, pull)), armF=(30, 30))
            post = lambda pen, o: pen.line([o["handN"], (o["handN"][0], o["handN"][1] - 30 * pull - 4)], (100, 140, 70), 4) if pull > 0.2 else None
        elif a == "knead":
            u = _cyc(t, k.get("per", 0.9), sd); push = math.sin(2 * math.pi * u)
            P.update(lean=24 + push * 6, armN=(70 + push * 14, 20), armF=(66 + push * 14, 24), brow="focused")
        elif a == "hammer":
            u = _cyc(t, k.get("per", 0.7), sd); up = math.sin(math.pi * clamp(u / 0.7)) if u < 0.7 else 0
            P.update(lean=12, armN=(lerp(60, 160, up), lerp(70, 10, up)), armF=(60, 50), brow="focused")
            post = lambda pen, o: hammer(pen, o["handN"], (o["handN"][0] + d * lerp(30, -10, up), o["handN"][1] - lerp(10, 50, up)), h * 0.003)
        elif a == "chop":
            u = _cyc(t, k.get("per", 1.1), sd); up = math.sin(math.pi * clamp(u / 0.6)) if u < 0.6 else 0
            P.update(lean=lerp(22, 0, up), armN=(lerp(70, 175, up), 15), armF=(lerp(68, 172, up), 20))
            post = lambda pen, o: axe(pen, o["handN"], (o["handN"][0] + d * lerp(80, -30, up), o["handN"][1] + lerp(30, -90, up)), h * 0.003)
        elif a == "winnow":        # aventar with a bieldo (fork): toss up
            u = _cyc(t, k.get("per", 1.4), sd); up = math.sin(math.pi * clamp(u / 0.4)) if u < 0.4 else 0
            P.update(lean=lerp(26, -6, up), armN=(lerp(60, 150, up), 30), armF=(lerp(50, 130, up), 40))
            post = lambda pen, o: pitchfork(pen, (o["handF"][0] - d * 40, o["handF"][1] + 40), (o["handN"][0] + d * 60, o["handN"][1] - lerp(-20, 60, up)), h * 0.003)
        elif a == "pray":
            P.update(eyes="closed", tilt=14, handN=None, armN=(60, 100), armF=(56, 104), mouth="line")
        elif a == "kneel_pray":
            P.update(eyes="closed", tilt=12, hip=(0, 0.5), legs=((0.06, 0), (-0.25, 0)), armN=(60, 100), armF=(56, 104))
        elif a == "kneel":
            P.update(hip=(0, 0.5), legs=((0.06, 0), (-0.25, 0)), lean=10, armN=k.get("armN", (30, 30)))
        elif a == "sit":           # sitting on the ground / a low bench, legs forward
            P.update(hip=(0, k.get("hip", 0.75)), legs=((0.34, 0), (0.30, 0)), lean=-4, armN=k.get("armN", (40, 40)), armF=(30, 40))
        elif a == "eat":
            u = _cyc(t, k.get("per", 1.6), sd); up = math.sin(math.pi * clamp(u / 0.5)) if u < 0.5 else 0
            P.update(hip=(0, k.get("hip", 0.75)), legs=((0.34, 0), (0.30, 0)), armN=(lerp(40, 150, up), lerp(40, 140, up)), armF=(40, 60), mouth="o" if up > 0.8 else "line")
            it = k.get("item", "bread")
            post = lambda pen, o: _food(pen, it, o["handN"], h)
        elif a == "stir":
            u = t * 2.2 + sd
            P.update(lean=16, handN=(k["pot"][0] + math.cos(u) * 18, k["pot"][1] - 40 + math.sin(u) * 6), armF=(30, 40), brow="focused")
            post = lambda pen, o: pen.line([o["handN"], (o["handN"][0] + 6, o["handN"][1] + 70)], (140, 100, 60), 5)
        elif a == "wash":
            u = _cyc(t, k.get("per", 1.3), sd); up = math.sin(math.pi * u)
            P.update(lean=lerp(40, 22, up), tilt=lerp(30, 6, up), armN=(lerp(60, 140, up), lerp(20, 120, up)), armF=(lerp(60, 140, up), lerp(20, 120, up)), eyes="closed" if up > 0.6 else expr["eyes"])
        elif a == "milk":
            u = t * 4 + sd
            P.update(hip=(0, 0.62), legs=((0.22, 0), (0.18, 0)), lean=26, armN=(50 + 8 * math.sin(u), 50), armF=(52 + 8 * math.sin(u + math.pi), 50))
        elif a == "dance":
            u = t * 3.0 + sd
            P.update(bob=-abs(math.sin(u)) * 0.03 * h, armN=(150 + 15 * math.sin(u), 30), armF=(140 - 15 * math.sin(u), 30), mouth="smile", eyes="happy" if (t % 2) < 1 else expr["eyes"],
                     legs=((0.05 + 0.04 * math.sin(u), 0.03 * max(0, math.sin(u))), (-0.04 - 0.04 * math.sin(u), 0.03 * max(0, -math.sin(u)))))
        elif a == "play_flute":
            P.update(handN=None, armN=(100, 110), armF=(96, 118), eyes="closed" if (t % 3) < 1.5 else expr["eyes"])
            post = lambda pen, o: pen.line([o["mouth"], (o["mouth"][0] + d * h * 0.12, o["mouth"][1] + h * 0.06)], (160, 120, 70), h * 0.012)
        elif a == "drum":
            u = t * 4 + sd
            P.update(armN=(70 + 25 * max(0, math.sin(u)), 50), armF=(60, 60))
            post = lambda pen, o: _drum(pen, o, h, d)
        elif a == "read":
            P.update(armN=(70, 70), armF=(66, 74), tilt=16, mouth="talk" if (t * 4) % 2 < 1 else "line", mouth_open=0.4)
            post = lambda pen, o: book(pen, o["handN"][0] + d * 10, o["handN"][1] + 6, h * 0.004)
        elif a == "scare":         # child running in place waving arms at birds
            u = t * 6 + sd
            P = walk_pose(t, h, 0.5, stride=0.0001, **expr); P.update(armN=(150 + 20 * math.sin(u), 20), armF=(140 - 20 * math.sin(u), 20), mouth="open")
        elif a == "sleep":
            P.update(eyes="closed")
        elif a == "carry_still":
            P.update(armN=(46, 78)); it = k.get("item", "basket")
            post = lambda pen, o: _carry_item(pen, it, o, h, t)
        elif a == "give":           # hold an item out to someone
            u = ease_out(prog(t, k.get("at", 0.5), k.get("at", 0.5) + 0.5))
            P.update(armN=(lerp(30, 80, u), lerp(60, 10, u)), mouth="smile"); it = k.get("item", "bread")
            if not k.get("given") or u < 1:
                post = lambda pen, o: _food(pen, it, o["handN"], h)
        elif a == "warm_hands":
            P.update(handN=(x + d * h * 0.28, g - h * 0.42), handF=(x + d * h * 0.26, g - h * 0.40), lean=10, mouth="smile")
        elif a == "worried":
            P.update(brow="sad", mouth="frown", armN=(60, 110), tilt=10)
        elif a == "cough":
            u = _cyc(t, 1.6, sd); c_ = u < 0.25
            P.update(eyes="closed" if c_ else "half", brow="sad", lean=10 + (14 if c_ else 0), mouth="open" if c_ else "frown", armN=(70, 110) if c_ else (20, 30))
        if k.get("pose"): P.update(k["pose"])
        import os as _os
        view = k.get("view")
        if view is None:   # v02: standing conversation beats turn three-quarter to camera; work and walking stay in profile
            import os as _os
            posed = bool(k.get("pose")) and any(q in k["pose"] for q in ("armN", "armF", "handN", "handF", "legs", "lean"))
            view = "front34" if (_os.environ.get("EP7_V", "2") != "1" and a in TURN34 and not P.get("handN") and not posed) else "side"
        who = self.who
        if _os.environ.get("EP7_V", "2") != "1" and not k.get("keep_who"):
            from cast2 import diversify
            who = diversify(who, self.x, self.g, self.h)
        o = civ(pen, who, P, x, g, h, d, key=key or self.key, shadow=k.get("shadow", True), view=view)
        if post: post(pen, o)
        if k.get("post"): k["post"](pen, o, t)
        return o

def _carry_item(pen, it, o, h, t):
    hx, hy = o["handN"]; s = h * 0.0028
    if it == "basket": basket(pen, hx + 6, hy + 10, s * 0.95, "greens")
    elif it == "bread_basket": basket(pen, hx + 6, hy + 10, s, "bread")
    elif it == "sack": sack(pen, hx, hy + 30, s)
    elif it == "jar": jar(pen, hx + 4, hy + 26, s)
    elif it == "pot": clay_pot(pen, hx + 6, hy + 22, s * 1.1)
    elif it == "wood":
        for k in range(4): pen.line([(hx - 50 * s, hy - 6 * k * s), (hx + 50 * s, hy - 4 - 6 * k * s)], (120, 86, 54), 9 * s)
    elif it == "hen": hen(pen, hx, hy + 20, s * 1.3, t)
    elif it == "bread": bread(pen, hx, hy + 6, s * 0.8)
    elif it == "cheese":
        pen.poly([(hx - 30 * s, hy + 10), (hx + 30 * s, hy + 10), (hx + 22 * s, hy - 16 * s), (hx - 24 * s, hy - 12 * s)], fill=(236, 214, 150), outline=OUT, w=2)
    elif it == "eggs": basket(pen, hx + 6, hy + 10, s, None)
    elif it == "wool":
        pen.ellipse(hx, hy + 10, 40 * s, 28 * s, fill=(236, 230, 214), outline=OUT, w=2)
    elif it == "flour": sack(pen, hx, hy + 30, s * 0.8)

def _food(pen, it, hand, h):
    s = h * 0.0025
    if it == "bread": bread(pen, hand[0], hand[1], s * 0.6, col=(120, 80, 50))
    elif it == "onion": onion(pen, hand[0], hand[1] + 6, s * 0.9)
    elif it == "cheese": pen.poly([(hand[0] - 14 * s, hand[1] + 6), (hand[0] + 14 * s, hand[1] + 6), (hand[0] + 10 * s, hand[1] - 10 * s), (hand[0] - 12 * s, hand[1] - 8 * s)], fill=(236, 214, 150), outline=OUT, w=1.5)
    elif it == "spoon": pen.line([hand, (hand[0] + 30 * s, hand[1] - 20 * s)], (150, 110, 70), 5 * s); pen.ellipse(hand[0] + 34 * s, hand[1] - 22 * s, 8 * s, 5 * s, fill=(150, 110, 70), outline=OUT, w=1.5)
    elif it == "cup": pen.poly([(hand[0] - 14 * s, hand[1] - 20 * s), (hand[0] + 14 * s, hand[1] - 20 * s), (hand[0] + 10 * s, hand[1] + 10 * s), (hand[0] - 10 * s, hand[1] + 10 * s)], fill=(170, 110, 70), outline=OUT, w=1.5)

def _seeds(pen, hand, t, h):
    for k in range(10):
        u = ((t * 1.3 + k / 10) % 1.0)
        pen.ellipse(hand[0] + (k - 5) * 10 * u + u * 120, hand[1] + u * u * 260, 2.5, 2.5, fill=(230, 200, 120), outline=None, w=0)

def _drum(pen, o, h, d):
    x, y = o["belt"]; s = h * 0.003
    pen.ellipse(x + d * 20 * s, y, 34 * s, 34 * s, fill=(210, 190, 150), outline=OUT, w=2)
    pen.ellipse(x + d * 20 * s, y, 26 * s, 26 * s, fill=None, outline=(150, 110, 70), w=2)

class Ani:
    def __init__(self, kind, x, g, s, d=1, walking=False, per=1.0, t0=0.0, stop=None, head_down=0.0, phase=0.0, tint=None):
        self.kind, self.x, self.g, self.s, self.d, self.walking, self.per, self.t0, self.stop, self.hd, self.phase, self.tint = kind, x, g, s, d, walking, per, t0, stop, head_down, phase, tint
    def pos(self, t):
        if not self.walking: return self.x, False
        dist = quad_speed(self.kind, self.s, self.per) * max(0, t - self.t0)
        if self.stop is not None and dist >= abs(self.stop - self.x): return self.stop, False
        return self.x + dist * self.d, t >= self.t0
    def draw(self, pen, t, D, key=None):
        x, moving = self.pos(t)
        return quad(pen, self.kind, x, self.g, self.s, t - self.t0, self.d, walking=moving, per=self.per, phase=self.phase,
                    head_down=self.hd if not moving else 0.0, tint=self.tint)
