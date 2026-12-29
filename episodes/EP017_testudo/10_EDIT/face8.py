# -*- coding: utf-8 -*-
"""v6 frontal face (view='front', facing the camera): eye contact, a real nose, softer jaw, lips, neck shading.
Used by civil8.head_turn whenever the head is square to the camera (|sin(yaw)| < 0.3).

Pose keys honoured here (all optional):
  gaze_x, gaze_y  iris offset (-1..1); 0, 0 = looking straight into the lens (default for the front view)
  eyes            open | wide | half | closed | happy | angry | sleepy | wink   (+ automatic blinks from acts)
  brow            neutral | sad | angry | raised | focused | worried | skeptic (one brow up)
  mouth           as civil8._mouth (+ 'talk' with mouth_open 0..1 for lip-sync)
"""
import math
from civil import OUT, shade


def _sm(pts, n=2):
    for _ in range(n):
        q = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            q += [(a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75)]
        pts = q
    return pts


def shape(sp, child, fem):
    """face outline in head units (x right, y down), rounded; men squarer at the jaw"""
    if child:
        pts = [(-0.44, -0.50), (0.44, -0.50), (0.50, -0.12), (0.46, 0.20), (0.28, 0.42), (0.0, 0.48), (-0.28, 0.42), (-0.46, 0.20), (-0.50, -0.12)]
    elif fem:
        pts = [(-0.42, -0.52), (0.42, -0.52), (0.48, -0.12), (0.44, 0.16), (0.26, 0.42), (0.0, 0.52), (-0.26, 0.42), (-0.44, 0.16), (-0.48, -0.12)]
    else:
        jw = 0.36 * sp.get("build", 1.0) ** 0.5
        pts = [(-0.43, -0.52), (0.43, -0.52), (0.49, -0.12), (0.47, 0.14), (jw, 0.38), (0.16, 0.52), (-0.16, 0.52), (-jw, 0.38), (-0.47, 0.14), (-0.49, -0.12)]
    return _sm(pts, 2)


def ears(pen, Q, u, skin, lw):
    for sg in (-1, 1):
        pen.ellipse(*Q(sg * 0.50, 0.04), 0.075 * u, 0.12 * u, fill=skin, outline=OUT, w=lw * 0.9)
        pen.line([Q(sg * 0.50, -0.02), Q(sg * 0.47, 0.08)], shade(skin, 0.72), lw * 0.7)


def nose(pen, Q, u, skin, lw, child=False):
    """centred nose: shadow along the bridge (light from the upper left), tip, nostril wings"""
    k = 0.85 if child else 1.0
    pen.line([Q(0.055, 0.04), Q(0.07 * k, 0.12 * k)], shade(skin, 0.86), lw * 0.7)   # bridge shadow (short, soft)
    pen.ellipse(*Q(0.0, 0.16 * k), 0.045 * u * k, 0.032 * u * k, fill=shade(skin, 1.04), outline=None, w=0)   # tip highlight
    for sg in (-1, 1):
        pen.line([Q(sg * 0.075 * k, 0.13 * k), Q(sg * 0.085 * k, 0.17 * k), Q(sg * 0.04 * k, 0.195 * k)], OUT, lw * 0.85)   # wing
        pen.ellipse(*Q(sg * 0.035 * k, 0.185 * k), 0.016 * u, 0.010 * u, fill=shade(skin, 0.45), outline=None, w=0)   # nostril


def eyes(pen, sp, P, Q, u, skin, hair, head, tn, lw, fem, child):
    e = P.get("eyes", "open"); b = P.get("brow", "neutral")
    gx = P.get("gaze_x", P.get("gaze", 0.0)); gy = P.get("gaze_y", 0.0)
    if e == "look_l": gx, e = -1.0, "open"
    if e == "look_r": gx, e = 1.0, "open"
    iris = tn(sp.get("iris", (74, 52, 36)))
    sc = 1.12 if child else 1.0; ey = -0.02
    for side, exx in ((-1, -0.20), (1, 0.20)):
        ee = "closed" if (e == "wink" and side == 1) else ("open" if e == "wink" else e)
        w_ = 0.105 * sc; hgt = 0.072 * sc * (1.2 if ee == "wide" else 1.0)
        X0, X1 = exx - w_, exx + w_
        if ee in ("open", "wide", "angry", "sleepy"):
            lid = {"open": 1.0, "wide": 1.0, "angry": 0.62, "sleepy": 0.45}[ee]
            top = [Q(X0, ey), Q(exx - w_ * 0.45, ey - hgt * lid), Q(exx + w_ * 0.45, ey - hgt * lid), Q(X1, ey)]
            bot = [Q(X1, ey), Q(exx + w_ * 0.4, ey + hgt * 0.75), Q(exx - w_ * 0.4, ey + hgt * 0.75)]
            pen.poly(top + bot, fill=(250, 247, 238), outline=None)
            # iris centred on the lens, a darker rim, pupil, two catch-lights (the "looking at you" read)
            ix = exx + gx * 0.04 * sc; iy = ey + 0.004 + gy * 0.025
            r = 0.058 * sc * (0.88 if ee == "wide" else 1.0)
            pen.ellipse(*Q(ix, iy), r * u, r * 1.06 * u, fill=iris, outline=shade(iris, 0.55), w=lw * 0.6)
            pen.ellipse(*Q(ix, iy + 0.004), r * 0.5 * u, r * 0.54 * u, fill=(20, 14, 12), outline=None, w=0)
            pen.ellipse(*Q(ix - 0.018, iy - 0.018), r * 0.32 * u, r * 0.32 * u, fill=(255, 255, 252), outline=None, w=0)
            pen.ellipse(*Q(ix + 0.02, iy + 0.016), r * 0.14 * u, r * 0.14 * u, fill=(255, 255, 252, 200), outline=None, w=0)
            if lid < 1.0:
                pen.poly([Q(X0, ey), Q(exx - w_ * 0.45, ey - hgt * 1.15), Q(exx + w_ * 0.45, ey - hgt * 1.15), Q(X1, ey), Q(exx + w_ * 0.45, ey - hgt * lid), Q(exx - w_ * 0.45, ey - hgt * lid)],
                         fill=shade(skin, 0.92), outline=None)
            pen.line(top, OUT, lw * 1.45)                                             # upper lid line
            pen.line([bot[1], bot[2]], shade(skin, 0.72), lw * 0.5)                   # lower lid (short, soft)
            pen.line([Q(exx - w_ * 0.35, ey - hgt * lid - 0.028), Q(exx + w_ * 0.4, ey - hgt * lid - 0.024)], shade(skin, 0.9), lw * 0.5)   # lid crease
            if fem and not child:   # one lash flick at the outer corner
                oc = X1 if side > 0 else X0
                pen.line([Q(oc, ey), Q(oc + side * 0.035, ey - 0.035)], OUT, lw * 0.9)
        elif ee == "half":
            pen.poly([Q(X0, ey), Q(X1, ey), Q(exx + w_ * 0.5, ey + 0.045), Q(exx - w_ * 0.5, ey + 0.045)], fill=(250, 247, 238), outline=None)
            pen.ellipse(*Q(exx, ey + 0.02), 0.04 * u, 0.026 * u, fill=iris, outline=None, w=0)
            pen.poly([Q(X0, ey - 0.01), Q(X1, ey - 0.01), Q(X1, ey + 0.012), Q(X0, ey + 0.012)], fill=shade(skin, 0.9), outline=None)
            pen.line([Q(X0, ey + 0.01), Q(X1, ey + 0.01)], OUT, lw * 1.3)
        elif ee == "closed":
            pen.line([Q(X0, ey + 0.01), Q(exx, ey + 0.045), Q(X1, ey + 0.01)], OUT, lw * 1.3)
        elif ee == "happy":
            pen.line([Q(X0, ey + 0.035), Q(exx, ey - 0.02), Q(X1, ey + 0.035)], OUT, lw * 1.4)
        # brows
        bcol = shade(hair, 0.68) if head not in ("toca", "coif", "bald") else (96, 70, 50)
        inner = X1 if side < 0 else X0; outer = X0 if side < 0 else X1
        by = ey - 0.15
        di, do = {"neutral": (0.0, 0.0), "sad": (-0.05, 0.03), "angry": (0.06, -0.02), "raised": (-0.06, -0.05), "focused": (0.025, 0.0),
                  "worried": (-0.06, 0.02), "skeptic": ((-0.07, -0.05) if side > 0 else (0.03, 0.0))}.get(b, (0.0, 0.0))
        if isinstance(di, tuple): di, do = di
        pts = [Q(inner, by + di), Q((inner + outer) / 2, by - 0.025 + (di + do) / 2), Q(outer, by + do + 0.01)]
        pen.line(pts, OUT, lw * 2.4); pen.line(pts, bcol, lw * 1.5)


def details(pen, sp, P, Q, u, skin, lw, fem, child, old):
    """philtrum, lower-lip shade, chin dimple, cheekbone shading, age lines"""
    m = P.get("mouth", "line")
    if m not in ("laugh", "scream", "smile_open", "grin"):
        pen.line([Q(0.0, 0.215), Q(0.0, 0.255)], shade(skin, 0.88), lw * 0.5)
        if not sp.get("beard"):
            pen.line([Q(-0.05, 0.36), Q(0.05, 0.36)], shade(skin, 0.88), lw * 0.6)       # under the lower lip
            if not fem and not child: pen.line([Q(-0.02, 0.45), Q(0.02, 0.45)], shade(skin, 0.86), lw * 0.6)
    if old:
        for sg in (-1, 1):
            pen.line([Q(sg * 0.10, 0.20), Q(sg * 0.16, 0.32)], shade(skin, 0.7), lw * 0.7)    # nasolabial
            pen.line([Q(sg * 0.31, -0.03), Q(sg * 0.36, 0.0)], shade(skin, 0.7), lw * 0.6)    # crow's feet
        pen.line([Q(-0.14, -0.30), Q(0.14, -0.30)], shade(skin, 0.8), lw * 0.6)               # forehead line


def neck_shadow(pen, Q, u, skin):
    """soft shadow the jaw casts on the neck"""
    pen.poly([Q(-0.17, 0.46), Q(0.17, 0.46), Q(0.13, 0.58), Q(-0.13, 0.58)], fill=shade(skin, 0.8) + (120,), outline=None)
