# -*- coding: utf-8 -*-
"""Motion v3 — 8-direction locomotion and turning for the civil/civil8 rig (main characters and extras).

Headings (degrees, screen space): 0 = moving screen-right, 90 = toward the camera, 180 = left, 270 = away.
  view_of(heading)            -> (view, d) among the 8 turnaround views
  turn_view(t, t0, dur, a, b) -> (view, d) while turning from heading a to b (steps through the views)
  walk8(t, h, view, ...)      -> pose for walking/running in ANY view (front/back get knee lift, hip sway,
                                 shoulder counter-swing and bob, so walking toward/away from camera reads)
Hum actions added (acts.Hum delegates here):
  act="go",   route=[(x, g), (x, g), ...]  walk (or run=True) along a polyline in screen space; the actor faces
              where it goes (auto 8-view), turns smoothly at corners, grows/shrinks with depth (horizon=…),
              planted feet (speed = stride / stance time), optional stop_act="wave"|"idle"|"talk" at the end.
  act="turn", turn=[(t, heading), ...]       stand and turn through the views (e.g. a full spin, look back)
"""
import math
from ink import lerp, clamp, ease_io
from civil import pose, walk_pose, walk_speed, blink, breathe

VIEW8 = [(0, ("side", 1)), (45, ("front34", 1)), (90, ("front", 1)), (135, ("front34", -1)),
         (180, ("side", -1)), (225, ("back34", -1)), (270, ("back", 1)), (315, ("back34", 1))]
SPEED_K = {"side": 1.0, "front34": 1.0, "back34": 1.0, "front": 1.0, "back": 1.0}


def view_of(heading):
    a = heading % 360
    best = min(VIEW8, key=lambda v: min(abs(a - v[0]), 360 - abs(a - v[0])))
    return best[1]


def _ang_lerp(a, b, u):
    d = ((b - a + 540) % 360) - 180
    return a + d * u


def turn_view(t, t0, dur, a, b):
    u = ease_io(clamp((t - t0) / max(dur, 1e-3)))
    return view_of(_ang_lerp(a, b, u))


def walk8(t, h, view, per=1.05, stride=0.30, run=False, phase=0.0, **expr):
    if run:
        per, stride = min(per, 0.62), max(stride, 0.42)
    P = walk_pose(t, h, per, phase=phase, stride=stride, lift=0.09 if run else 0.045, **expr)
    q = t / per + phase
    if run:
        sw = math.sin(2 * math.pi * (q + 0.3))
        P.update(lean=11, armN=(-sw * 42 + 6, 88), armF=(sw * 42 + 6, 88), bob=-abs(math.cos(2 * math.pi * q)) * 0.03 * h + 0.012 * h)
    if view in ("front", "back"):   # walking toward / away from the camera
        sN = max(0.0, math.sin(2 * math.pi * q)); sF = max(0.0, math.sin(2 * math.pi * (q + 0.5)))
        lift = 0.10 if run else 0.055
        P["legs"] = ((0.0, sN * lift), (0.0, sF * lift))   # knee lift alternates
        sway = math.sin(2 * math.pi * q)
        P["hip"] = (sway * 0.010, 0.0)                      # weight shifts over the stance foot
        P["tilt"] = P.get("tilt", 0.0) + sway * 3.0         # head/shoulders counter-sway
        a = 34 if not run else 50
        P["armN"] = (sway * a + 4, 18 + max(0, sway) * 26); P["armF"] = (-sway * a + 4, 18 + max(0, -sway) * 26)
        P["lean"] = 0.0 if view == "front" else 2.0
    return P


def _route_state(route, dist):
    """position + heading after walking `dist` px along the polyline; heading uses depth (screen y) x2.2"""
    acc = 0.0
    for (x0, g0), (x1, g1) in zip(route, route[1:]):
        seg = math.hypot(x1 - x0, (g1 - g0) * 2.2)
        if acc + seg >= dist:
            u = (dist - acc) / max(seg, 1e-6)
            return (lerp(x0, x1, u), lerp(g0, g1, u)), math.degrees(math.atan2((g1 - g0) * 2.2, x1 - x0)), False
        acc += seg
    (x0, g0), (x1, g1) = route[-2], route[-1]
    return (x1, g1), math.degrees(math.atan2((g1 - g0) * 2.2, x1 - x0)), True


def _route_len(route):
    return sum(math.hypot(x1 - x0, (g1 - g0) * 2.2) for (x0, g0), (x1, g1) in zip(route, route[1:]))


def draw_go(hum, pen, t, D, key):
    """acts.Hum(..., act="go", route=[...], run=False, horizon=560, stop_act=None, t0=0)"""
    from civil import civ
    k = hum.kw; h0 = hum.h; route = k["route"]; run = k.get("run", False)
    per = k.get("per", 0.62 if run else 1.05); stride = k.get("stride", 0.42 if run else 0.30)
    hz = k.get("horizon", 560); sd = k.get("seed", __import__("zlib").crc32(str(hum.who).encode()) % 7 * 0.37)
    g_ref = route[0][1]
    tt = max(0.0, t - k.get("t0", 0.0))
    # integrate distance with the depth-scaled speed (smaller when far away)
    dist, step, s_ = 0.0, 1 / 48.0, 0.0
    while s_ < tt:
        (x_, g_), _, done = _route_state(route, dist)
        if done: break
        sc = max(0.2, (g_ - hz) / max(1.0, g_ref - hz))
        dist += walk_speed(h0 * sc, per, stride) * min(step, tt - s_); s_ += step
    (x, g), head, done = _route_state(route, dist)
    # smooth turn at corners: blend toward the next segment's heading over the last 40 px
    nxt_pos, nxt_head, _ = _route_state(route, dist + 40)
    head = _ang_lerp(head, nxt_head, 0.5) if not done else head
    sc = max(0.2, (g - hz) / max(1.0, g_ref - hz)); h = h0 * sc
    expr = dict(eyes=blink(t, sd), mouth=k.get("mouth", "line"), brow=k.get("brow", "neutral"))
    if done:
        view, d = view_of(k.get("end_heading", 90 if k.get("stop_act") else head))
        P = pose(bob=breathe(t, h, sd), **expr)
        sa = k.get("stop_act")
        if sa == "wave": P.update(armN=(150, 20 + 22 * math.sin(t * 9)), mouth="smile")
        elif sa == "talk": P.update(mouth="talk" if (t * 6) % 2 < 1.1 else "line", armN=(30 + 20 * max(0, math.sin(t * 2.4)), 40))
        elif sa == "point": P.update(armN=(110, -10))
    else:
        view, d = view_of(head)
        if k.get("view"): view, d = k["view"], (1 if math.cos(math.radians(head)) >= 0 else -1)   # v10: walk diagonally
        P = walk8(tt, h, view, per, stride, run=run, phase=k.get("phase", 0.0), **expr)
    if k.get("pose"): P.update(k["pose"])
    o = civ(pen, hum.who, P, x, g, h, d, key=key or hum.key, shadow=k.get("shadow", True), view=view)
    if k.get("post"): k["post"](pen, o, t)
    return o


def draw_turn(hum, pen, t, D, key):
    """acts.Hum(..., act="turn", turn=[(t0, heading0), (t1, heading1), ...])"""
    from civil import civ
    k = hum.kw; h = hum.h; sd = k.get("seed", 0.3); keys = k["turn"]
    head = keys[0][1]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t >= ta: head = lerp(a, b, ease_io(clamp((t - ta) / max(tb - ta, 1e-3))))   # unwrapped: 0 -> 360 is a full spin
    view, d = view_of(head)
    P = pose(bob=breathe(t, h, sd), eyes=blink(t, sd), mouth=k.get("mouth", "line"), brow=k.get("brow", "neutral"))
    if k.get("pose"): P.update(k["pose"])
    return civ(pen, hum.who, P, hum.x, hum.g, h, d, key=key or hum.key, shadow=True, view=view)
