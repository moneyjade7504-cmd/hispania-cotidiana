# -*- coding: utf-8 -*-
"""Historical Ink Cartoon V1 — drawing library for the EP002 1-minute test.
Everything here is drawn in code: parchment, map, cut-out character rigs, props, graphics.
Drawing happens on a 2x supersampled RGBA layer (Pen) and is downscaled for anti-aliasing.
"""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
SS = 2  # supersampling
FONTS = "C:/Windows/Fonts/"

# palette (Visual DNA 01)
PAPER = (232, 220, 192); PAPER_SH = (203, 185, 149); INK = (48, 39, 34); INK_SOFT = (110, 81, 64)
BURG = (133, 58, 59); GOLD = (180, 154, 86); OLIVE = (115, 118, 83); SLATE = (102, 119, 131)
ACCENT = (189, 78, 64); SKIN = (223, 185, 139)


def font(name, size):
    return ImageFont.truetype(FONTS + name, max(1, int(size * SS)))


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

def prog(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)

def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x ** 3
def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def back_out(x, s=1.7):
    x = clamp(x) - 1
    return 1 + x * x * ((s + 1) * x + s)
def lerp(a, b, u): return a + (b - a) * u
def mix(c1, c2, u): return tuple(int(lerp(a, b, u)) for a, b in zip(c1, c2))
def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)

def rot(p, c, deg):
    """clockwise (screen) rotation of point p about c"""
    a = math.radians(deg); dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * math.cos(a) - dy * math.sin(a), c[1] + dx * math.sin(a) + dy * math.cos(a))


# ---------------------------------------------------------------- pen (2x layer, frame coords)
class Pen:
    def __init__(self, size=(W, H)):
        self.img = Image.new("RGBA", (size[0] * SS, size[1] * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    @staticmethod
    def S(p): return (p[0] * SS, p[1] * SS)

    def _blend(self, pts2x, draw_fn, pad=4):
        """draw a translucent shape on a scratch layer and alpha-composite it (ImageDraw would overwrite)."""
        xs = [p[0] for p in pts2x]; ys = [p[1] for p in pts2x]
        x0 = int(max(0, min(xs) - pad)); y0 = int(max(0, min(ys) - pad)); x1 = int(min(self.img.width, max(xs) + pad + 1)); y1 = int(min(self.img.height, max(ys) + pad + 1))
        if x1 <= x0 or y1 <= y0: return
        tmp = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp)
        draw_fn(d, -x0, -y0)
        self.img.alpha_composite(tmp, (x0, y0))

    @staticmethod
    def _translucent(c):
        return c is not None and len(c) == 4 and c[3] < 255

    def poly(self, pts, fill=None, outline=INK, w=4.0):
        P = [self.S(p) for p in pts]
        if self._translucent(fill):
            self._blend(P, lambda d, ox, oy: d.polygon([(x + ox, y + oy) for x, y in P], fill=fill))
            if outline is not None and w > 0: self.line(pts + [pts[0]], outline, w)
            return
        if outline is not None and w > 0:
            self.d.polygon(P, fill=fill, outline=None)
            self.line(pts + [pts[0]], outline, w)
        else:
            self.d.polygon(P, fill=fill)

    def line(self, pts, color=INK, w=4.0, round_=True):
        P = [self.S(p) for p in pts]
        ww = max(1, int(round(w * SS)))
        if self._translucent(color):
            def fn(d, ox, oy):
                Q = [(x + ox, y + oy) for x, y in P]; d.line(Q, fill=color, width=ww, joint="curve")
                if round_ and ww > 2:
                    r = ww / 2.0
                    for q in (Q[0], Q[-1]): d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=color)
            self._blend(P, fn, pad=ww + 2); return
        self.d.line(P, fill=color, width=ww, joint="curve")
        if round_ and ww > 2:
            r = ww / 2.0
            for q in (P[0], P[-1]):
                self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=color)

    def ellipse(self, cx, cy, rx, ry, fill=None, outline=INK, w=4.0):
        rx, ry = abs(rx), abs(ry)
        if rx < 0.3 or ry < 0.3: return
        if outline is not None and w > 0 and fill is not None and min(rx, ry) * SS <= w * SS / 2 + 0.5:
            fill, w = outline, 0; outline = None
        b = [(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS]
        if self._translucent(fill) and (outline is None or w <= 0):
            self._blend([(b[0], b[1]), (b[2], b[3])], lambda d, ox, oy: d.ellipse([b[0] + ox, b[1] + oy, b[2] + ox, b[3] + oy], fill=fill)); return
        if outline is not None and w > 0 and fill is None:
            self.d.ellipse(b, outline=outline, width=max(1, int(w * SS))); return
        if outline is not None and w > 0:
            o = w * SS / 2
            self.d.ellipse([b[0] - o, b[1] - o, b[2] + o, b[3] + o], fill=outline)
            if fill is not None:
                self.d.ellipse([b[0] + o, b[1] + o, b[2] - o, b[3] - o], fill=fill)
        elif fill is not None:
            self.d.ellipse(b, fill=fill)

    def capsule(self, a, b, r, fill, outline=INK, w=3.5):
        if outline is not None:
            self.line([a, b], outline, 2 * r + 2 * w)
        self.line([a, b], fill, 2 * r)

    def text(self, xy, s, fnt, fill=INK, anchor="mm", stroke=0, stroke_fill=PAPER, alpha=255):
        if alpha <= 0: return
        col = fill + (int(alpha),) if len(fill) == 3 else fill
        sf = stroke_fill + (int(alpha),) if len(stroke_fill) == 3 else stroke_fill
        self.d.text(self.S(xy), s, font=fnt, fill=col, anchor=anchor, stroke_width=int(stroke * SS), stroke_fill=sf)

    def paste(self, sprite, xy_center):
        """paste a 2x RGBA sprite centred at frame coords"""
        x = int(xy_center[0] * SS - sprite.width / 2); y = int(xy_center[1] * SS - sprite.height / 2)
        self.img.alpha_composite(sprite, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))

    def result(self):
        return self.img.resize((self.img.width // SS, self.img.height // SS), Image.LANCZOS)


def sprite_pen(w, h):
    """a Pen for a local sprite of w x h frame-pixels"""
    return Pen((int(w), int(h)))


def composite(base_rgb, layer_rgba, alpha=1.0):
    if alpha < 1.0:
        a = layer_rgba.getchannel("A").point(lambda v: int(v * alpha)); layer_rgba = layer_rgba.copy(); layer_rgba.putalpha(a)
    out = base_rgb.convert("RGBA"); out.alpha_composite(layer_rgba); return out.convert("RGB")


# ---------------------------------------------------------------- parchment
def parchment(w=W, h=H, seed=3):
    rng = np.random.default_rng(seed)
    low = Image.fromarray((rng.random((h // 16, w // 16)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30))
    low = np.asarray(low, np.float32) / 255 - 0.5
    fine = Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    fine = np.asarray(fine, np.float32) / 255 - 0.5
    yy, xx = np.mgrid[0:h, 0:w]
    v = ((xx / w - 0.5) ** 2 * 1.2 + (yy / h - 0.5) ** 2 * 1.6)
    vig = np.clip((v - 0.12) * 1.9, 0, 1)[..., None]
    base = np.array(PAPER, np.float32)[None, None, :]
    edge = np.array(PAPER_SH, np.float32)[None, None, :]
    img = base * (1 - vig) + edge * vig
    img += low[..., None] * 22 + fine[..., None] * 9
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def paper_grain_overlay(img, seed=5, strength=0.06):
    """multiply subtle static grain on code-drawn scenes (no flicker: fixed seed)"""
    g = parchment(img.width, img.height, seed)
    a = np.asarray(img, np.float32); b = np.asarray(g, np.float32) / np.array(PAPER, np.float32)
    return Image.fromarray(np.clip(a * (1 - strength + strength * b), 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- map (schematic, equirectangular)
LON0, LON1, LAT0, LAT1 = 95.0, 285.0, 62.0, -45.0

def M(lon, lat):
    if lon < 0: lon += 360
    return ((lon - LON0) / (LON1 - LON0) * W, (LAT0 - lat) / (LAT0 - LAT1) * H)

def Wlon(w): return 360 - w

COAST = {
 "asia": [(95,62),(143,62),(143,59),(150,59.5),(155,59),(156,61),(163,61.5),(162,57),(160,54),(156.5,51),(155.5,55),(152,58.5),(143,59),(141,57),(140,54),(141,52),(140,49),(138,46.5),(135,43.5),(132,43),(130,42.5),(129.5,40),(129.4,37),(129.3,35.2),(127.5,34.6),(126.3,34.7),(126.5,37),(125,38),(125,39.5),(122,40),(121,39),(122,37.5),(119.5,37.2),(118.5,38.5),(117.6,38.8),(119.5,35),(121,32.3),(122,30),(121,28),(119.5,26),(117,23.5),(114,22.3),(111,21.5),(109.8,21.4),(108.5,21.6),(107,20.5),(106,19),(105.8,18),(107,16.5),(108.8,15.3),(109.3,12),(108,11),(106.5,10),(105,8.6),(104.8,10),(103,10.9),(102.5,12),(101,12.7),(100,13.4),(99.2,10.5),(99.5,8),(100.5,6.5),(101.2,6.8),(102.3,6),(103.4,4.5),(103.5,2.6),(104.2,1.4),(103.5,1.3),(101.3,2.8),(100.5,4.5),(100.3,5.8),(98.4,8),(98.3,10),(98.6,12.5),(97.7,15.5),(97.6,16.8),(95,16)],
 "honshu": [(130,31.2),(131.2,31.5),(132,33),(133.2,33.5),(134.6,33.8),(135.2,33.5),(136.9,34.3),(137.5,34.6),(139,34.7),(140,35.1),(140.8,36),(141,38.2),(142,39.5),(141.5,40.6),(141.3,41.4),(140.2,41.2),(140,40.2),(139.9,39.2),(139.3,38.2),(138.5,37.4),(137,37),(136.7,36.4),(135.5,35.6),(133.4,35.5),(132,35.1),(130.9,34.2),(129.8,33.3),(129.9,32)],
 "hokkaido": [(140,41.5),(141.2,42.4),(143.2,42),(145.5,43.3),(145.2,44.1),(143,44.3),(141.7,45.4),(141.3,44.2),(140.4,43.2)],
 "taiwan": [(120.1,22.4),(120.9,21.9),(121.9,24.5),(121.6,25.2),(120.6,24.5),(120.1,23.2)],
 "luzon": [(120,14.6),(120.6,13.8),(121.7,13.7),(122.6,14.2),(124,13),(124.2,12.6),(124,14),(122.3,14.4),(121.8,15.8),(122.2,17.2),(122.2,18.5),(120.7,18.6),(120.4,17.5),(120.3,16.1),(119.8,16.3),(120,15.3)],
 "samar_leyte": [(124.3,12.6),(125.6,11.2),(125.2,10.2),(124.9,9.9),(124.3,10.6),(124.6,11.4)],
 "cebu": [(123.4,11.25),(124.05,10.6),(124.1,10.1),(123.6,9.6),(123.3,10.4)],
 "panay_negros": [(121.9,11.9),(123.1,11.3),(123.2,10.6),(123.3,9.3),(122.6,9.4),(122.4,10.4),(121.9,10.6)],
 "mindanao": [(122,7),(122.9,8.1),(124.2,8.4),(125.4,9.8),(126.6,8.3),(126.4,6.5),(125.6,5.7),(125.2,6.2),(124.1,6.4),(123.6,7.6),(122.4,6.9)],
 "palawan": [(117.2,8.4),(118.2,9.3),(119.3,10.6),(119.7,11.3),(119.4,10.6),(118.6,9.6),(117.6,8.6)],
 "borneo": [(109,1.6),(109.6,-0.5),(110.2,-2.9),(111.8,-3.4),(114.4,-3.6),(116.1,-3.6),(116.5,-1.4),(117.6,0.8),(119,1),(118.3,4.5),(119.2,5.3),(117.2,6.9),(116.1,6.3),(115.4,5),(113.2,3.5),(111.4,2.5),(109.7,1.8)],
 "sumatra": [(95.3,5.5),(97.5,5.2),(100.2,2.2),(103.7,-0.9),(106,-3.2),(105.8,-5.8),(104.5,-5.9),(102.4,-4),(100.4,-1.1),(98.7,1.8),(96.1,3.4)],
 "java": [(105.2,-6.6),(106.6,-6),(108.4,-6.4),(110.8,-6.4),(112.6,-6.9),(114.5,-7.6),(114.3,-8.7),(111.6,-8.3),(108.5,-7.8),(106,-7.4)],
 "sulawesi": [(119.4,-5.6),(120.4,-5.5),(120.6,-2.8),(121.9,-4.7),(123.1,-4.4),(121.5,-2.6),(121.4,-1.7),(123.3,-0.9),(123.2,0.4),(125.1,1.6),(124.4,0.6),(120.4,0.7),(119.7,-0.4),(119.1,-2.6),(118.8,-3.4)],
 "halmahera": [(127.6,-0.6),(128.5,0.4),(128.1,1.3),(128.6,2.4),(127.9,2),(127.6,1.3),(127.3,0.4)],
 "new_guinea": [(131,-1.2),(132.8,-0.4),(134.2,-0.9),(135.9,-2.3),(138,-1.6),(141,-2.6),(144.4,-3.8),(146,-5.4),(147.6,-6.2),(148,-8),(150.2,-10.4),(147.4,-10.1),(146,-8.6),(144.2,-7.7),(142.6,-9.3),(141,-9.1),(139,-8.2),(138.2,-7.6),(138.7,-6.6),(137.7,-5.1),(135.3,-4.4),(133.4,-4),(132,-2.9)],
 "australia": [(113.6,-22),(113.5,-26),(115,-30),(115,-34),(117.6,-35),(123.5,-33.9),(126,-32.3),(129,-31.6),(131.5,-31.5),(134,-32.8),(135.6,-34.9),(137.5,-35.2),(138.5,-34.9),(140,-37.6),(143.6,-38.8),(146.3,-39),(147.9,-37.8),(150,-37.4),(151.3,-33.7),(153.1,-30.4),(153.1,-25.3),(150.8,-22.5),(149,-20.6),(146.2,-18.8),(145.4,-15),(143.6,-14.1),(142.5,-10.7),(141.6,-12.8),(141.5,-16.5),(140.6,-17.5),(139.3,-17.3),(136.2,-15.9),(136.8,-12.3),(132.6,-11.4),(131,-12.2),(129.5,-14.9),(127.7,-14.3),(126,-14.2),(123.6,-16.4),(122.2,-17.7),(121,-19.6),(118.8,-20.3),(116.7,-20.6),(114.6,-21.8)],
}
NA = [(285, 62)] + [(Wlon(w), la) for w, la in [
    (148.5,62),(149,60.9),(151.5,59.6),(153.5,59.2),(156.5,57.8),(158.6,56.3),(161.5,55.4),(163.8,54.8),(162.5,55.6),(159.5,56.7),(156.6,57.6),(154.2,58.8),(152.6,60.4),(150.7,61.2),(149.5,60.6),(147.5,60.8),(144,60),(141,59.9),(139.5,59.5),(137,58.4),(135.5,57),(134,55.8),(132.5,54.6),(130.5,54),(129.2,52.4),(128,50.8),(127,50),(125.2,48.5),(124.6,47.8),(124,46.2),(124,44),(124.5,42.5),(124.2,41),(124.4,40.3),(123.8,39.4),(123,38),(122.5,37.6),(121.9,36.6),(120.7,35.2),(120.6,34.6),(119.2,34.1),(118.4,33.8),(117.3,33),(116.7,31.8),(116,30.6),(115.2,29.6),(114.2,28.2),(114.1,27.5),(112.9,26.4),(112.1,24.8),(110.4,23.2),(109.4,23.1),(110.3,24.3),(111.2,25.7),(112.3,27.6),(113,29.1),(114.5,30.7),(114.8,31.8),(113.2,31.2),(112.2,29.3),(110.7,27.7),(109.4,26),(108.1,25),(106.9,23.8),(105.7,22.6),(105.4,21),(105.6,20.3),(105.1,19.6),(104.6,19.1),(103.6,18.4),(102.1,17.9),(100.6,17.2),(99.9,16.8),(98.6,16.3),(97,15.8),(95.4,15.9),(94.1,16.2),(93,15.6),(91.6,14.3),(90,13.8),(88.3,13.2),(87.4,12.9),(86.6,12),(85.8,11),(85.7,10.2),(84.8,9.8),(83.6,8.6),(82.8,8.2),(81.5,7.6),(80.3,7.5),(80,8.3),(79.4,8.9),(78.4,8.3),(78.1,7.6),(77.4,6.8),(77.3,5.8),(77.5,4),(78.6,2.4),(79.5,1.2),(80.1,0),(80.8,-1.2),(80.3,-3.4),(81.2,-4.5),(81.2,-6),(79.8,-7.4),(78.5,-9.6),(77.2,-11.8),(76.2,-13.7),(75,-15.5)]] + [(285, -45)]


def hatch_layer(pen, poly_pts, spacing=9, color=(120, 92, 66, 70), w=1.2):
    """diagonal hatching clipped to polygon"""
    mask = Image.new("L", pen.img.size, 0)
    ImageDraw.Draw(mask).polygon([Pen.S(p) for p in poly_pts], fill=255)
    lay = Image.new("RGBA", pen.img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    xs = [p[0] for p in poly_pts]; ys = [p[1] for p in poly_pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    k = x0 - (y1 - y0)
    while k < x1:
        d.line([((k) * SS, y1 * SS), ((k + (y1 - y0)) * SS, y0 * SS)], fill=color, width=max(1, int(w * SS)))
        k += spacing
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel("A")), np.asarray(mask))))
    pen.img.alpha_composite(lay)


def compass_rose(size=220, color=INK_SOFT):
    p = sprite_pen(size, size); c = size / 2
    for i in range(16):
        a = i * 22.5; L = c * (0.95 if i % 4 == 0 else 0.62 if i % 2 == 0 else 0.45); wd = c * (0.12 if i % 4 == 0 else 0.08)
        tip = rot((c, c - L), (c, c), a); l = rot((c - wd, c), (c, c), a); r = rot((c + wd, c), (c, c), a)
        p.poly([tip, l, (c, c)], fill=color, outline=None); p.poly([tip, r, (c, c)], fill=PAPER, outline=color, w=1.5)
    p.ellipse(c, c, c * 0.55, c * 0.55, fill=None, outline=color, w=2)
    p.ellipse(c, c, c * 0.08, c * 0.08, fill=color, outline=None)
    return p.img


def map_base():
    img = parchment(seed=11)
    sea = Image.new("RGBA", (W, H), SLATE + (38,)); img = composite(img, sea)
    pen = Pen()
    # graticule
    for lon in range(100, 290, 20):
        x, _ = M(lon, 0); pen.line([(x, 0), (x, H)], (110, 81, 64, 40), 1.2, round_=False)
    for lat in range(-40, 61, 20):
        _, y = M(150, lat); pen.line([(0, y), (W, y)], (110, 81, 64, 40), 1.2, round_=False)
    lands = list(COAST.values()) + [NA]
    for pts in lands:
        P = [M(*q) for q in pts]
        pen.poly(P, fill=(226, 208, 168), outline=None)
        hatch_layer(pen, P)
    for pts in lands:
        P = [M(*q) for q in pts]
        pen.line(P + [P[0]], INK, 3.2)
        # inner coast ripple
    img = composite(img, pen.result())
    rose = compass_rose(230).resize((230, 230), Image.LANCZOS)
    img.paste(rose, (1590, 760), rose)
    return img


# ---------------------------------------------------------------- characters (cut-out rig)
SPECS = {
 "narrator": dict(skin=(223, 185, 139), head="pear", hair=(74, 52, 38), silver=True, ears=8, nose=(11, 10), mustache="curl",
                  beard=None, cap=None, torso="waistcoat", shirt=(238, 230, 212), vest=(115, 118, 83), scarf=(133, 58, 59),
                  legs=(78, 60, 48), shoe=(110, 72, 45), shoulders=44, waist=40, belly=40, brow_w=4.8),
 "sailor_a": dict(skin=(205, 160, 120), head="long", hair=(40, 32, 28), silver=False, ears=11, nose=(9, 12), mustache=None,
                  beard="stubble", cap=(189, 78, 64), torso="vest", shirt=(232, 224, 205), vest=(110, 81, 64), scarf=None,
                  legs=(102, 119, 131), shoe=None, shoulders=34, waist=30, belly=30, brow_w=3.6),
 "sailor_b": dict(skin=(196, 150, 110), head="round", hair=(101, 72, 50), silver=False, ears=9, nose=(13, 11), mustache=None,
                  beard="bushy", cap=None, torso="tunic", shirt=(115, 118, 83), vest=(115, 118, 83), scarf=None,
                  legs=(110, 81, 64), shoe=(80, 58, 40), shoulders=44, waist=46, belly=54, brow_w=5.5),
}

def default_pose(**k):
    p = dict(lean=0.0, tilt=0.0, armL=(12, 8, "open"), armR=(12, 8, "open"), brows=0.0, brow_shape="neutral",
             eyes="open", gaze=(0, 0), mouth="X", smile=0.25, turn=0.0, bob=0.0, knees=0.0, cap=True, pale=0.0,
             shoulders_up=0.0, sweat=False, squash=0.0)
    p.update(k); return p


def _dir(side, a):
    r = math.radians(a); return (side * math.sin(r), math.cos(r))

def _angle(side, v):
    return math.degrees(math.atan2(side * v[0], v[1]))


def ik(S, T, L1, L2, side, bend=1):
    dx, dy = T[0] - S[0], T[1] - S[1]; d = max(1e-3, min(math.hypot(dx, dy), (L1 + L2) * 0.999))
    phi = _angle(side, (dx, dy))
    al = math.degrees(math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)))
    a1 = phi + bend * al
    E = (S[0] + _dir(side, a1)[0] * L1, S[1] + _dir(side, a1)[1] * L1)
    a2 = _angle(side, (T[0] - E[0], T[1] - E[1])) - a1
    return a1, a2


def draw_char(pen, name, pose, x, ground, height):
    sp = SPECS[name]; P = pose; k = height / 336.0; HS = 1.34
    skin = mix(sp["skin"], (170, 178, 150), P["pale"])
    sq = 1 - P["squash"] * 0.08
    def F(mx, my):  # model -> frame (before body transforms)
        return (x + mx * k, ground + (my - 300) * k * sq - P["bob"])
    hip = F(0, 212); neck = F(0, 108)
    def B(mx, my):  # upper body point with lean
        return rot(F(mx, my), hip, P["lean"])
    neckB = B(0, 108)
    def Hd(mx, my):  # head point (head scaled up for caricature proportions)
        q = rot(F(mx * HS, 104 + (my - 104) * HS), hip, P["lean"])
        return rot(q, neckB, P["tilt"])
    w_ = 3.6 * k / 1.4 + 1.2  # outline scaled
    w_ = max(2.0, 4.2 * k)

    # --- legs
    kn = P["knees"]
    for s in (-1, 1):
        hipj = F(s * 15, 214); knee = F(s * (16 + kn * 10), 254 + kn * 6); ankle = F(s * 17, 291)
        r = (12 if name != "sailor_b" else 14) * k
        pen.capsule(hipj, knee, r, sp["legs"], INK, w_ * 0.8)
        lowleg = sp["legs"] if name != "sailor_a" else skin
        pen.capsule(knee, ankle, r * 0.9, lowleg, INK, w_ * 0.8)
        if name == "sailor_a":
            pen.capsule(hipj, (lerp(hipj[0], knee[0], 1.12), lerp(hipj[1], knee[1], 1.12)), r * 1.12, sp["legs"], INK, w_ * 0.8)
        fx = ankle[0] + s * 6 * k
        pen.ellipse(fx, ankle[1] + 4 * k, 15 * k, 7.5 * k, fill=(sp["shoe"] or skin), outline=INK, w=w_ * 0.8)

    # --- back arm parts drawn after torso for front view (both arms in front)
    sw = sp["shoulders"]; wa = sp["waist"]; be = sp["belly"]
    su = P["shoulders_up"] * 6
    torso = [B(-sw, 116 - su), B(-sw - 2, 132), B(-be, 168), B(-wa, 204), B(wa, 204), B(be, 168), B(sw + 2, 132), B(sw, 116 - su),
             B(sw * 0.45, 106), B(-sw * 0.45, 106)]
    base_col = sp["shirt"]
    pen.poly(torso, fill=base_col, outline=INK, w=w_)
    pen.poly([B(sw - 10, 118 - su), B(sw, 116 - su), B(sw + 2, 132), B(be, 168), B(wa, 204), B(wa - 12, 204), B(be - 12, 168)], fill=shade(base_col, 0.86), outline=None)
    # pelvis
    pen.poly([B(-wa, 198), B(wa, 198), F(wa - 2, 220), F(-wa + 2, 220)], fill=sp["legs"], outline=INK, w=w_)
    if sp["torso"] == "waistcoat":
        for s in (-1, 1):
            pen.poly([B(s * 8, 120), B(s * (sw - 6), 118 - su), B(s * (be - 3), 168), B(s * (wa - 2), 203), B(s * 2, 206), B(s * 4, 150)],
                     fill=sp["vest"], outline=INK, w=w_ * 0.8)
        for i in range(4):
            q = B(-6, 150 + i * 13); pen.ellipse(q[0], q[1], 2.6 * k, 2.6 * k, fill=GOLD, outline=INK, w=1.2)
        # shadow cel on vest
        pen.poly([B(sw - 12, 122), B(sw - 6, 118 - su), B(be - 3, 168), B(wa - 2, 203), B(wa - 12, 203)], fill=shade(sp["vest"], 0.85), outline=None)
    elif sp["torso"] == "vest":
        for s in (-1, 1):
            pen.poly([B(s * 14, 112), B(s * (sw - 4), 116 - su), B(s * (be), 168), B(s * (wa - 1), 202), B(s * 16, 202)],
                     fill=sp["vest"], outline=INK, w=w_ * 0.8)
        pen.line([B(0, 108), B(0, 150)], INK_SOFT, 2.0)
    else:  # tunic + rope belt
        pen.poly([B(be - 14, 140), B(be, 168), B(wa, 204), B(wa - 14, 204)], fill=shade(sp["shirt"], 0.85), outline=None)
        pen.line([B(-wa - 1, 192), B(0, 196), B(wa + 1, 192)], (196, 170, 120), 5 * k)
        pen.line([B(-wa - 1, 192), B(0, 196), B(wa + 1, 192)], INK, 1.2)
    # neck
    nk0, nk1 = B(0, 112), B(0, 96)
    pen.capsule(nk0, nk1, 10 * k, skin, INK, w_ * 0.7)
    if sp["scarf"]:
        pen.poly([B(-16, 104), B(16, 104), B(10, 116), B(-10, 116)], fill=sp["scarf"], outline=INK, w=w_ * 0.8)
        pen.poly([B(-4, 112), B(4, 112), B(9, 134), B(-2, 138)], fill=shade(sp["scarf"], 0.9), outline=INK, w=w_ * 0.7)
        q = B(0, 112); pen.ellipse(q[0], q[1], 6 * k, 5 * k, fill=sp["scarf"], outline=INK, w=w_ * 0.7)

    # --- head
    draw_head(pen, sp, P, Hd, k, w_, skin)

    # --- arms (in front)
    for side, key in ((-1, "armL"), (1, "armR")):
        a = P[key]; S = B(side * (sw - 10), 124 - su)
        L1, L2 = 40 * k, 36 * k
        if isinstance(a, dict):
            a1, a2 = ik(S, a["target"], L1, L2, side, a.get("bend", 1)); hand = a.get("hand", "fist")
        else:
            a1, a2, hand = a
            a1 += P["lean"] * side * 0  # keep world angles
        d1 = _dir(side, a1 + (P["lean"] * side if not isinstance(a, dict) else 0))
        E = (S[0] + d1[0] * L1, S[1] + d1[1] * L1)
        if isinstance(a, dict):
            d2 = _dir(side, a1 + a2)
        else:
            d2 = _dir(side, a1 + a2 + P["lean"] * side)
        Hh = (E[0] + d2[0] * L2, E[1] + d2[1] * L2)
        sleeve = sp["shirt"] if sp["torso"] != "tunic" else sp["shirt"]
        pen.capsule(S, E, 9.5 * k, sleeve, INK, w_ * 0.75)
        fore = sleeve if name == "narrator" else (skin if name == "sailor_a" else sleeve)
        pen.capsule(E, Hh, 8 * k, fore, INK, w_ * 0.75)
        if name == "narrator":
            c = (lerp(E[0], Hh[0], 0.82), lerp(E[1], Hh[1], 0.82)); pen.capsule(c, Hh, 8.6 * k, shade(sleeve, 0.9), INK, w_ * 0.6)
        draw_hand(pen, Hh, d2, hand, k, skin, w_)
    return {"hip": hip, "head": Hd(0, 40), "neck": neckB}


def draw_head(pen, sp, P, Hd, k, w_, skin):
    global HS_
    HS_ = 1.0
    k = k * 1.34
    t = P["turn"]; f = t * 9
    shape = sp["head"]
    if shape == "pear":
        cran = (0, 50, 40, 42); jowl = (0, 72, 46, 32)
    elif shape == "long":
        cran = (0, 46, 33, 42); jowl = (0, 74, 33, 30)
    else:
        cran = (0, 52, 44, 40); jowl = (0, 70, 46, 32)
    def E(cx, cy, rx, ry, **kw):
        c = Hd(cx, cy); pen.ellipse(c[0], c[1], rx * k, ry * k, **kw)
    # ears
    er = sp["ears"]
    for s in (-1, 1):
        E(s * (cran[2] + 3) + f * 0.3, 66, er * 0.75, er, fill=shade(skin, 0.95), outline=INK, w=w_ * 0.8)
    # union outline then fills
    for (cx, cy, rx, ry) in (cran, jowl):
        E(cx, cy, rx, ry, fill=INK, outline=INK, w=w_)
    for (cx, cy, rx, ry) in (cran, jowl):
        E(cx, cy, rx - 0.1, ry - 0.1, fill=skin, outline=None, w=0)
    # cel shadow on far side
    for s in (-1, 1):
        q = Hd(s * 24 + f, 80); pen.ellipse(q[0], q[1], 7 * k * HS_, 4.5 * k * HS_, fill=(214, 120, 100, 70), outline=None, w=0)
    # hair / cap
    hc = sp["hair"]
    if shape == "pear":
        pts = [Hd(-41, 52), Hd(-40, 34), Hd(-30, 16), Hd(-10, 8), Hd(12, 8), Hd(30, 15), Hd(40, 30), Hd(42, 50), Hd(36, 40),
               Hd(26, 30), Hd(8, 26), Hd(-6, 24), Hd(-24, 30), Hd(-34, 40)]
        pen.poly(pts, fill=hc, outline=INK, w=w_ * 0.8)
        if sp["silver"]:
            pen.poly([Hd(34, 40), Hd(40, 30), Hd(42, 50)], fill=(196, 196, 188), outline=None)
        pen.line([Hd(-8, 10), Hd(-12, 24)], shade(hc, 1.6), 1.6 * k)
    elif shape == "round":
        for s in (-1, 1):
            pen.poly([Hd(s * 44, 62), Hd(s * 43, 44), Hd(s * 36, 36), Hd(s * 38, 50), Hd(s * 40, 66)], fill=hc, outline=INK, w=w_ * 0.6)
        q = Hd(-14, 22); pen.ellipse(q[0], q[1], 9 * k, 4 * k, fill=(255, 255, 255, 70), outline=None, w=0)
    else:
        pen.poly([Hd(-33, 50), Hd(-32, 30), Hd(32, 30), Hd(33, 50), Hd(26, 38), Hd(-26, 38)], fill=hc, outline=INK, w=w_ * 0.6)
    if sp["cap"] and P["cap"]:
        draw_cap(pen, Hd(0, 22), P["tilt"], k, sp["cap"], w_)
    # beard
    if sp["beard"] == "bushy":
        pts = [Hd(-44, 68), Hd(-40, 96), Hd(-26, 116), Hd(0, 122), Hd(26, 116), Hd(40, 96), Hd(44, 68), Hd(30, 84), Hd(14, 92),
               Hd(-14, 92), Hd(-30, 84)]
        pen.poly(pts, fill=sp["hair"], outline=INK, w=w_ * 0.8)
    elif sp["beard"] == "stubble":
        rnd = random.Random(7)
        for i in range(26):
            q = Hd(rnd.uniform(-26, 26), rnd.uniform(86, 100)); pen.ellipse(q[0], q[1], 0.9 * k, 0.9 * k, fill=(90, 70, 60), outline=None, w=0)
    # eyes
    ey = 58 if shape != "long" else 56
    wide = P["eyes"] == "wide"
    for s in (-1, 1):
        ex = s * 15 + f
        if P["eyes"] == "closed":
            c1, c2 = Hd(ex - 8, ey + 1), Hd(ex + 8, ey + 1)
            pen.line([c1, Hd(ex, ey + 4), c2], INK, 2.6 * k)
        else:
            ry = 13 if wide else 11
            E(ex, ey, 8.5, ry, fill=(250, 246, 236), outline=INK, w=w_ * 0.6)
            g = P["gaze"]
            E(ex + g[0] * 3.5 + t * 2, ey + 1 + g[1] * 3, 3.8 if not wide else 3.2, 4.4 if not wide else 3.6, fill=INK, outline=None, w=0)
            if P["eyes"] == "half":
                pts = [Hd(ex - 9, ey - 1), Hd(ex - 9, ey - 12), Hd(ex + 9, ey - 12), Hd(ex + 9, ey - 1)]
                pen.poly(pts, fill=skin, outline=None); pen.line([Hd(ex - 9, ey - 1), Hd(ex + 9, ey - 1)], INK, 2.2 * k)
    # brows
    br = P["brows"]; bs = P["brow_shape"]
    for s in (-1, 1):
        ex = s * 15 + f
        inner = 0; outer = 0
        if bs == "concerned": inner = 5
        elif bs == "angry": inner = -5
        elif bs == "skeptical" and s == 1: outer = 4; inner = 4
        lift = br * 6 + (3 if wide else 0)
        y0 = ey - 15 - lift
        a = Hd(ex - s * 9 * -1 - s * 0, y0)  # placeholder
        pi = Hd(ex - s * 9, y0 - inner); po = Hd(ex + s * 10, y0 - outer + 2); pm = Hd(ex + s * 1, y0 - 4 - (inner + outer) / 2)
        pen.line([pi, pm, po], sp["hair"] if sp["hair"] else INK, sp["brow_w"] * k)
    # nose
    nx, ny = sp["nose"]
    E(f * 1.3, 74, nx, ny, fill=shade(skin, 0.96), outline=INK, w=w_ * 0.7)
    q = Hd(f * 1.3 - 3, 70); pen.ellipse(q[0], q[1], 3 * k, 2.4 * k, fill=(255, 255, 255, 80), outline=None, w=0)
    # mouth
    draw_mouth(pen, Hd, f, P, k, sp)
    if sp["mustache"] == "curl":
        for s in (-1, 1):
            pts = smooth([Hd(f + s * 1, 84), Hd(f + s * 9, 83), Hd(f + s * 16, 81.5), Hd(f + s * 21, 77), Hd(f + s * 22, 73), Hd(f + s * 19, 72.5),
                          Hd(f + s * 19, 76), Hd(f + s * 15, 80), Hd(f + s * 8, 89), Hd(f + s * 1, 89.5)], 4)
            pen.poly(pts, fill=sp["hair"], outline=INK, w=1.4 * k)
    if P.get("sweat"):
        q = Hd(44, 30); pen.poly([(q[0], q[1] - 12 * k), (q[0] + 6 * k, q[1]), (q[0] - 6 * k, q[1])], fill=(170, 200, 215), outline=INK, w=1.4)
        pen.ellipse(q[0], q[1] + 2 * k, 6 * k, 6 * k, fill=(170, 200, 215), outline=INK, w=1.4)


def draw_mouth(pen, Hd, f, P, k, sp):
    m = P["mouth"]; cy = 95 if sp["mustache"] else 93; cx = f
    if sp["beard"] == "bushy": cy = 92
    dark = (70, 30, 30)
    def E(rx, ry, fill, oy=0, ox=0):
        c = Hd(cx + ox, cy + oy); pen.ellipse(c[0], c[1], rx * k, ry * k, fill=fill, outline=INK, w=1.8 * k)
    if m in ("X", "A"):
        s = P["smile"] if m == "X" else 0.0
        w = 10 if m == "X" else 8
        pen.line([Hd(cx - w, cy - s * 4), Hd(cx, cy + s * 3), Hd(cx + w, cy - s * 4)], INK, 2.6 * k)
    elif m == "B":
        E(9, 3.2, dark); pen.line([Hd(cx - 6, cy - 1.4), Hd(cx + 6, cy - 1.4)], (245, 240, 230), 1.6 * k)
    elif m == "C":
        E(11, 6, dark); pen.line([Hd(cx - 7, cy - 3.5), Hd(cx + 7, cy - 3.5)], (245, 240, 230), 2.0 * k)
    elif m == "D":
        E(12, 9.5, dark, oy=2); E(6, 3, (196, 100, 100), oy=7)
    elif m == "E":
        E(8, 8, dark, oy=1)
    elif m == "F":
        E(5, 5.5, dark, oy=1)
    elif m == "G":
        E(9, 4, dark); pen.line([Hd(cx - 6, cy - 2), Hd(cx + 6, cy - 2)], (245, 240, 230), 2.4 * k)
    elif m == "H":
        E(10, 7, dark, oy=1); E(4.5, 3, (196, 100, 100), oy=-1)
    elif m == "O":  # surprise
        E(7, 9, dark, oy=2)
    elif m == "sad":
        pen.line([Hd(cx - 9, cy + 3), Hd(cx, cy - 1), Hd(cx + 9, cy + 3)], INK, 2.6 * k)
    elif m == "grin":
        E(12, 6, (250, 246, 236)); pen.line([Hd(cx - 11, cy), Hd(cx + 11, cy)], INK, 1.2 * k)


def draw_hand(pen, Hh, d, hand, k, skin, w_):
    r = 12.5 * k
    if hand == "point":
        tip = (Hh[0] + d[0] * 20 * k, Hh[1] + d[1] * 20 * k)
        pen.capsule(Hh, tip, 3.6 * k, skin, INK, w_ * 0.6)
    pen.ellipse(Hh[0], Hh[1], r, r * 0.95, fill=skin, outline=INK, w=w_ * 0.7)
    if hand in ("open", "palm_up"):
        th = (Hh[0] - d[1] * 9 * k + d[0] * 4 * k, Hh[1] + d[0] * 9 * k + d[1] * 4 * k)
        pen.ellipse(th[0], th[1], 4 * k, 4 * k, fill=skin, outline=INK, w=w_ * 0.5)
    if hand == "fist":
        pen.line([(Hh[0] - 4 * k, Hh[1] - 2 * k), (Hh[0] + 4 * k, Hh[1] - 2 * k)], INK_SOFT, 1.2 * k)


def draw_cap(pen, c, tilt, k, col, w_, angle_extra=0.0):
    pts = [(-30, 6), (-28, -8), (-14, -20), (6, -22), (22, -14), (34, -2), (46, 6), (44, 12), (32, 6), (30, 10)]
    P = [rot((c[0] + px * k, c[1] + py * k), c, tilt + angle_extra) for px, py in pts]
    pen.poly(P, fill=col, outline=INK, w=w_ * 0.8)
    band = [rot((c[0] + px * k, c[1] + py * k), c, tilt + angle_extra) for px, py in [(-31, 4), (31, 8), (30, 14), (-31, 10)]]
    pen.poly(band, fill=shade(col, 0.8), outline=INK, w=w_ * 0.6)


# ---------------------------------------------------------------- props
def ship(pen, x, y, size, tilt=0.0, flip=False, patched=False, sails=1.0, sailor=None):
    """small side-view nao; (x,y) = waterline centre"""
    s = size / 120.0; fl = -1 if flip else 1
    def T(px, py): return rot((x + fl * px * s, y + py * s), (x, y), tilt)
    hull = [(-60, -16), (-52, -18), (-46, 0), (-34, 12), (36, 12), (52, -2), (62, -22), (66, -24), (54, -18), (-40, -14)]
    pen.poly([T(*p) for p in hull], fill=(120, 84, 52), outline=INK, w=3.2 * s)
    pen.line([T(-44, -4), T(52, -6)], (90, 62, 40), 2 * s)
    pen.poly([T(-60, -16), T(-52, -32), T(-38, -30), T(-40, -14)], fill=(140, 100, 64), outline=INK, w=2.6 * s)  # stern castle
    for mx, top in ((-26, -96), (6, -118), (36, -90)):
        pen.line([T(mx, -14), T(mx, top)], INK, 3 * s)
    pen.line([T(54, -18), T(80, -40)], INK, 2.4 * s)
    sc = (238, 228, 204)
    for mx, top, wd in ((-26, -96, 20), (6, -118, 26), (36, -90, 20)):
        hgt = (abs(top) - 30) * sails
        for j, (a, b) in enumerate(((top + 8, top + 8 + hgt * 0.45), (top + 12 + hgt * 0.45, top + 12 + hgt * 0.95))):
            bl = 5 * s * sails
            pts = [T(mx - wd, a), T(mx + wd, a), T(mx + wd + 4, b), T(mx, b + bl / s), T(mx - wd - 4, b)]
            pen.poly(pts, fill=sc, outline=INK, w=2.4 * s)
            if patched and j == 1:
                pen.poly([T(mx - 6, a + 4), T(mx + 4, a + 4), T(mx + 4, a + 12), T(mx - 6, a + 12)], fill=(200, 180, 140), outline=INK, w=1.2 * s)
    return T


def hourglass_sprite(level_top, level_bot, stream=False, size=300, t=0.0):
    p = sprite_pen(size * 0.62, size); w, h = size * 0.62, size; cx = w / 2
    wood = (140, 96, 58)
    # glass bulbs
    def bulb(y0, y1, inv):
        pts = []
        for i in range(21):
            u = i / 20; yy = lerp(y0, y1, u)
            prof = math.sin(u * math.pi * 0.5) if not inv else math.cos(u * math.pi * 0.5)
            pts.append((cx + (8 + prof * w * 0.30), yy))
        return pts + [(2 * cx - q[0], q[1]) for q in reversed(pts)]
    top_b = bulb(h * 0.12, h * 0.5, True); bot_b = bulb(h * 0.5, h * 0.88, False)
    glass = (226, 232, 226)
    p.poly(top_b, fill=glass, outline=INK, w=2.4); p.poly(bot_b, fill=glass, outline=INK, w=2.4)
    sand = (210, 172, 102)
    if level_top > 0.01:
        yt = lerp(h * 0.46, h * 0.16, level_top)
        pts = [q for q in top_b if q[1] >= yt]
        if len(pts) > 2: p.poly([(cx - 200, yt)] * 0 + pts, fill=sand, outline=None)
        p.line([(cx - w * 0.26 * level_top - 10, yt), (cx + w * 0.26 * level_top + 10, yt)], shade(sand, 0.8), 1.5)
    if level_bot > 0.01:
        hb = level_bot * h * 0.32
        p.poly([(cx - w * 0.30, h * 0.86), (cx, h * 0.86 - hb), (cx + w * 0.30, h * 0.86)], fill=sand, outline=None)
    if stream:
        p.line([(cx, h * 0.5), (cx, h * 0.86 - level_bot * h * 0.32)], sand, 3)
    # frame
    for yy in (h * 0.04, h * 0.88):
        p.poly([(6, yy), (w - 6, yy), (w - 6, yy + h * 0.08), (6, yy + h * 0.08)], fill=wood, outline=INK, w=3)
    for xx in (12, w - 12):
        p.line([(xx, h * 0.1), (xx, h * 0.9)], INK, 9); p.line([(xx, h * 0.1), (xx, h * 0.9)], wood, 5)
    p.line([(cx - w * 0.2, h * 0.2), (cx - w * 0.14, h * 0.4)], (255, 255, 255, 140), 3)
    return p.img


def logbook(pen, x, y, wd, closed):
    if not closed:
        L = [(x - wd / 2, y - wd * 0.28), (x, y - wd * 0.32), (x, y + wd * 0.18), (x - wd / 2, y + wd * 0.2)]
        R = [(x, y - wd * 0.32), (x + wd / 2, y - wd * 0.28), (x + wd / 2, y + wd * 0.2), (x, y + wd * 0.18)]
        pen.poly([(x - wd / 2 - 8, y - wd * 0.26), (x + wd / 2 + 8, y - wd * 0.26), (x + wd / 2 + 8, y + wd * 0.24), (x - wd / 2 - 8, y + wd * 0.24)], fill=(96, 58, 40), outline=INK, w=3)
        pen.poly(L, fill=(240, 228, 200), outline=INK, w=2.4); pen.poly(R, fill=(236, 224, 196), outline=INK, w=2.4)
        rnd = random.Random(3)
        for side, x0 in ((-1, x - wd / 2 + 16), (1, x + 14)):
            for i in range(7):
                yy = y - wd * 0.22 + i * wd * 0.055; ln = rnd.uniform(0.5, 0.85) * (wd / 2 - 30)
                pts = [(x0 + j * ln / 8, yy + math.sin(j * 1.7 + i) * 1.5) for j in range(9)]
                pen.line(pts, (110, 81, 64, 170), 1.6)
    else:
        pen.poly([(x - wd * 0.28, y - wd * 0.27), (x + wd * 0.28, y - wd * 0.29), (x + wd * 0.3, y + wd * 0.2), (x - wd * 0.27, y + wd * 0.22)], fill=(110, 66, 44), outline=INK, w=3)
        pen.line([(x - wd * 0.02, y - wd * 0.28), (x + wd * 0.0, y + wd * 0.21)], (70, 44, 30), 6)
        pen.poly([(x - wd * 0.25, y - wd * 0.24), (x + wd * 0.25, y - wd * 0.26), (x + wd * 0.26, y - wd * 0.2), (x - wd * 0.25, y - wd * 0.18)], fill=(130, 84, 56), outline=None)


def date_stamp(pen, cx, cy, text, scale=1.0, alpha=255, fsize=40):
    f = font("georgiab.ttf", fsize * scale)
    bb = pen.d.textbbox((0, 0), text, font=f); tw = (bb[2] - bb[0]) / SS
    w, h = tw + 60 * scale, 76 * scale
    col = INK + (alpha,)
    bb = [(cx - w / 2) * SS, (cy - h / 2) * SS, (cx + w / 2) * SS, (cy + h / 2) * SS]
    pen._blend([(bb[0], bb[1]), (bb[2], bb[3])], lambda d, ox, oy: d.rounded_rectangle([bb[0] + ox, bb[1] + oy, bb[2] + ox, bb[3] + oy], radius=int(12 * SS * scale),
                fill=(236, 224, 196, int(alpha * 0.92)), outline=col, width=int(4 * SS * scale)))
    pen.d.rounded_rectangle([(cx - w / 2 + 8 * scale) * SS, (cy - h / 2 + 8 * scale) * SS, (cx + w / 2 - 8 * scale) * SS, (cy + h / 2 - 8 * scale) * SS],
                            radius=int(8 * SS * scale), outline=(133, 58, 59, alpha), width=int(2 * SS * scale))
    pen.text((cx, cy + 2 * scale), text, f, fill=INK, alpha=alpha)


def label(pen, xy, s, size=40, alpha=255, fname="georgiab.ttf", color=INK, stroke=4):
    pen.text(xy, s, font(fname, size), fill=color, stroke=stroke, stroke_fill=(236, 226, 200), alpha=alpha)


def ink_stroke(pen, a, b, u, width=26, color=ACCENT):
    """tapered brush stroke from a to b, revealed to fraction u"""
    if u <= 0: return
    n = 18; pts_l, pts_r = [], []
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
    for i in range(n + 1):
        v = i / n * u; px, py = a[0] + dx * v, a[1] + dy * v
        wd = width * (0.35 + 0.65 * math.sin(math.pi * min(1, v / max(u, 1e-3)) * 0.5 + 0.2)) * (1 - 0.5 * v)
        pts_l.append((px + nx * wd / 2, py + ny * wd / 2)); pts_r.append((px - nx * wd / 2, py - ny * wd / 2))
    pen.poly(pts_l + pts_r[::-1], fill=color, outline=None)


def ink_cross(pen, cx, cy, size, u, color=ACCENT, width=26):
    ink_stroke(pen, (cx - size, cy - size), (cx + size, cy + size), clamp(u * 2), width, color)
    ink_stroke(pen, (cx + size, cy - size), (cx - size, cy + size), clamp(u * 2 - 1), width, color)


def path_len(pts):
    return [0.0] + list(np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]))


def path_point(pts, u):
    L = path_len(pts); tgt = u * L[-1]
    for i in range(1, len(pts)):
        if L[i] >= tgt:
            v = (tgt - L[i - 1]) / max(L[i] - L[i - 1], 1e-6)
            a, b = pts[i - 1], pts[i]
            return (lerp(a[0], b[0], v), lerp(a[1], b[1], v)), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    a, b = pts[-2], pts[-1]
    return pts[-1], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def smooth(pts, n=12):
    """Catmull-Rom smoothing"""
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            t = j / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    out.append(pts[-1]); return out


def draw_route(pen, pts, u, color=INK, w=5, dash=(18, 12), arrow=True, alpha=255):
    if u <= 0: return
    L = path_len(pts); tot = L[-1] * u
    col = color + (alpha,)
    pos = 0.0; on = True; seg = []
    # walk along path emitting dashes
    i = 1; cur = pts[0]; dist = 0.0
    step = 3.0
    acc = [pts[0]]
    samples = []
    s = 0.0
    while s <= tot:
        p, _ = path_point(pts, s / L[-1]); samples.append((s, p)); s += step
    if not dash:
        pen.line([p for _, p in samples], col, w)
    else:
        period = dash[0] + dash[1]
        cur = []
        for s, p in samples:
            if (s % period) < dash[0]: cur.append(p)
            else:
                if len(cur) > 1: pen.line(cur, col, w)
                cur = []
        if len(cur) > 1: pen.line(cur, col, w)
    if arrow and samples and len(samples) > 3:
        p, ang = path_point(pts, u)
        a = math.radians(ang); sz = w * 3.4
        tip = (p[0] + math.cos(a) * sz * 0.6, p[1] + math.sin(a) * sz * 0.6)
        l = (p[0] - math.cos(a - 0.5) * sz, p[1] - math.sin(a - 0.5) * sz)
        r = (p[0] - math.cos(a + 0.5) * sz, p[1] - math.sin(a + 0.5) * sz)
        pen.poly([tip, l, r], fill=col, outline=None)


def map_pin(pen, x, y, s=1.0, color=ACCENT):
    if s <= 0: return
    pen.poly([(x, y), (x - 13 * s, y - 26 * s), (x + 13 * s, y - 26 * s)], fill=color, outline=INK, w=2.5)
    pen.ellipse(x, y - 32 * s, 15 * s, 15 * s, fill=color, outline=INK, w=3)
    pen.ellipse(x, y - 32 * s, 5 * s, 5 * s, fill=(240, 228, 200), outline=None, w=0)


def question_mark(pen, x, y, s=1.0, color=INK):
    if s <= 0: return
    f = font("palab.ttf", 190 * s)
    pen.text((x + 5, y + 5), "?", f, fill=(0, 0, 0), alpha=40)
    pen.text((x, y), "?", f, fill=ACCENT, stroke=5 * s, stroke_fill=INK)


def wind_face(pen, x, y, r, puff=0.0, blow=0.0):
    col = (236, 226, 200)
    pen.ellipse(x, y, r, r, fill=col, outline=INK, w=3.5)
    for s in (-1, 1):  # cheeks
        pen.ellipse(x + s * r * 0.0 - r * 0.42, y + r * 0.18, r * (0.32 + 0.16 * puff), r * (0.3 + 0.14 * puff), fill=(226, 190, 160), outline=INK, w=2.2) if s == -1 else None
    pen.ellipse(x - r * 0.42, y + r * 0.18, r * (0.32 + 0.16 * puff), r * (0.30 + 0.14 * puff), fill=(226, 190, 160), outline=INK, w=2.2)
    for ex in (-0.25, 0.2):  # closed eyes
        pen.line([(x + ex * r - r * 0.12, y - r * 0.25), (x + ex * r, y - r * 0.2), (x + ex * r + r * 0.12, y - r * 0.25)], INK, 3)
    pen.ellipse(x - r * 0.75, y + r * 0.2, r * 0.12 * (1 - 0.3 * puff), r * 0.1 * (1 + 0.6 * puff), fill=(90, 40, 40), outline=INK, w=2.5)
    # hair/cloud curls
    for i in range(7):
        a = math.radians(-80 + i * 30); cx, cy = x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0
        pen.ellipse(cx, cy, r * 0.26, r * 0.22, fill=col, outline=INK, w=2.5)
    pen.ellipse(x, y, r * 0.94, r * 0.94, fill=None, outline=None, w=0)
    if blow > 0:
        for j, dy in enumerate((-0.4, 0.2, 0.8)):
            L = r * (1.2 + 1.8 * blow); x0 = x - r * 0.9
            pts = [(x0 - i * L / 10, y + dy * r * 0.6 + math.sin(i * 0.9 + j) * 6) for i in range(11)]
            pen.line(pts, (110, 81, 64, int(200 * blow)), 3)


def wind_arrow(pen, x, y, length, alpha=255, w=7, color=SLATE):
    pts = [(x + length - i * length / 12, y + math.sin(i / 12 * math.pi * 2) * 10) for i in range(13)]
    col = shade(color, 0.85) + (int(alpha),)
    pen.line(pts, col, w)
    tip = pts[-1]
    pen.poly([(tip[0] - 22, tip[1]), (tip[0] + 6, tip[1] - 14), (tip[0] + 6, tip[1] + 14)], fill=col, outline=None)


def title_ribbon(pen, cx, cy, wd, u, h=150):
    if u <= 0: return
    ww = wd * ease_out(u)
    body = (214, 196, 156); dark = shade(body, 0.75)
    for s in (-1, 1):  # tails
        ex = cx + s * ww / 2
        pen.poly([(ex - s * 20, cy - h * 0.28), (ex + s * 70, cy - h * 0.2), (ex + s * 40, cy + h * 0.2), (ex + s * 76, cy + h * 0.62), (ex - s * 20, cy + h * 0.5)], fill=dark, outline=INK, w=3.5)
    pen.poly([(cx - ww / 2, cy - h / 2), (cx + ww / 2, cy - h / 2), (cx + ww / 2, cy + h / 2), (cx - ww / 2, cy + h / 2)], fill=body, outline=INK, w=4.5)
    for s in (-1, 1):  # scroll rolls at ends
        ex = cx + s * ww / 2
        pen.ellipse(ex, cy, 18, h / 2 + 6, fill=shade(body, 0.9), outline=INK, w=3.5)
    pen.line([(cx - ww / 2 + 30, cy - h / 2 + 14), (cx + ww / 2 - 30, cy - h / 2 + 14)], (133, 58, 59), 2.5)
    pen.line([(cx - ww / 2 + 30, cy + h / 2 - 14), (cx + ww / 2 - 30, cy + h / 2 - 14)], (133, 58, 59), 2.5)


def hill(pen, a, b, color=(214, 196, 156)):
    pts = smooth([a, (lerp(a[0], b[0], 0.3), lerp(a[1], b[1], 0.22) + 30), (lerp(a[0], b[0], 0.7), lerp(a[1], b[1], 0.8) - 10), b], 16)
    poly = pts + [(b[0], H + 20), (a[0] - 400, H + 20), (a[0] - 400, a[1])]
    pen.poly(poly, fill=color, outline=None)
    hatch_layer(pen, poly, spacing=14, color=(120, 92, 66, 60), w=1.4)
    pen.line(pts, INK, 6)
    return pts


def card(pen, cx, cy, w, h, u, alpha=255):
    if u <= 0: return
    s = back_out(u, 1.4)
    hw, hh = w / 2 * s, h / 2 * s
    if hw < 30 or hh < 30: return
    pen.d.rounded_rectangle([(cx - hw + 8) * SS, (cy - hh + 10) * SS, (cx + hw + 8) * SS, (cy + hh + 10) * SS], radius=int(18 * SS), fill=(60, 40, 30, 50))
    pen.d.rounded_rectangle([(cx - hw) * SS, (cy - hh) * SS, (cx + hw) * SS, (cy + hh) * SS], radius=int(18 * SS), fill=(238, 228, 202, 255), outline=INK + (255,), width=int(4.5 * SS))
    pen.d.rounded_rectangle([(cx - hw + 12) * SS, (cy - hh + 12) * SS, (cx + hw - 12) * SS, (cy + hh - 12) * SS], radius=int(12 * SS), outline=(180, 154, 86, 255), width=int(2 * SS))


def silk_bolt(pen, x, y, s=1.0):
    pen.poly([(x - 70 * s, y - 30 * s), (x + 60 * s, y - 30 * s), (x + 60 * s, y + 30 * s), (x - 70 * s, y + 30 * s)], fill=(178, 66, 58), outline=INK, w=3)
    for i in range(4):
        pen.line([(x - 60 * s + i * 30 * s, y - 30 * s), (x - 50 * s + i * 30 * s, y + 30 * s)], GOLD, 3)
    pen.ellipse(x + 60 * s, y, 14 * s, 30 * s, fill=(150, 50, 46), outline=INK, w=3)
    pen.ellipse(x + 60 * s, y, 5 * s, 10 * s, fill=(110, 40, 36), outline=INK, w=1.5)
    pen.poly([(x - 70 * s, y + 10 * s), (x - 120 * s, y + 40 * s), (x - 100 * s, y + 46 * s), (x - 70 * s, y + 30 * s)], fill=(178, 66, 58), outline=INK, w=2.5)


def letter_icon(pen, x, y, s=1.0):
    pen.poly([(x - 70 * s, y - 46 * s), (x + 70 * s, y - 46 * s), (x + 70 * s, y + 46 * s), (x - 70 * s, y + 46 * s)], fill=(240, 230, 204), outline=INK, w=3)
    pen.line([(x - 70 * s, y - 46 * s), (x, y + 4 * s), (x + 70 * s, y - 46 * s)], INK, 3)
    pen.ellipse(x, y + 6 * s, 14 * s, 14 * s, fill=(160, 46, 40), outline=INK, w=2.5)


def check_mark(pen, x, y, u, s=1.0, color=OLIVE):
    if u <= 0: return
    pts = [(x - 30 * s, y), (x - 8 * s, y + 24 * s), (x + 38 * s, y - 34 * s)]
    L = path_len(pts); tot = L[-1] * clamp(u); out = [pts[0]]
    for i in range(1, 3):
        if L[i] <= tot: out.append(pts[i])
        else:
            v = (tot - L[i - 1]) / (L[i] - L[i - 1]); out.append((lerp(pts[i - 1][0], pts[i][0], v), lerp(pts[i - 1][1], pts[i][1], v))); break
    pen.line(out, shade(color, 0.8), 14 * s)


def puff(pen, x, y, u, s=1.0):
    if u <= 0 or u >= 1: return
    a = int(220 * (1 - u))
    for i in range(6):
        ang = i * 60 + 20; r = (20 + 50 * u) * s
        pen.ellipse(x + math.cos(math.radians(ang)) * r, y + math.sin(math.radians(ang)) * r, 18 * s * (1 - u * 0.5), 16 * s * (1 - u * 0.5),
                    fill=(220, 210, 190, a), outline=INK + (a,), w=2)


def motion_lines(pen, x, y, ang, n=4, L=90, alpha=200):
    a = math.radians(ang)
    for i in range(n):
        off = (i - n / 2) * 18
        px, py = x - math.sin(a) * off, y + math.cos(a) * off
        pen.line([(px, py), (px - math.cos(a) * L * (0.6 + 0.4 * (i % 2)), py - math.sin(a) * L * (0.6 + 0.4 * (i % 2)))], INK_SOFT + (alpha,), 3)


def torn_mask(w, h, edge_x, seed=1, amp=26, dark=False):
    """vertical torn/ink edge mask: 255 left of edge"""
    rng = random.Random(seed)
    pts = [(edge_x + rng.uniform(-amp, amp) + math.sin(y * 0.02) * amp * 0.6, y) for y in range(-20, h + 40, 30)]
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon([(-10, -20)] + pts + [(-10, h + 40)], fill=255)
    return m.filter(ImageFilter.GaussianBlur(1.2))
