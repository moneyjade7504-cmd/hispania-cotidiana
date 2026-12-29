# -*- coding: utf-8 -*-
"""EP007 Castilla 1200 — environments & props (V6.2 look: hand-drawn semi-realistic plates,
warm brown ink, flat muted colour + light texture). All drawn in code with ink.Pen."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from ink import Pen, SS, W, H, lerp, clamp, mix, ease_io, ease_out, prog, smooth
from civil import OUT, shade

# palettes per time of day (STYLE_DNA): day / dusk / night / interior
PAL = {
    "day":   dict(sky0=(168, 200, 206), sky1=(232, 226, 200), far=(170, 170, 150), mid=(196, 176, 124), ground=(214, 190, 146),
                  wall=(214, 186, 146), wall2=(196, 160, 118), stone=(198, 182, 150), roof=(170, 96, 64), thatch=(186, 156, 96), shadow=(120, 96, 84)),
    "dawn":  dict(sky0=(96, 110, 150), sky1=(240, 180, 140), far=(120, 112, 130), mid=(150, 128, 110), ground=(170, 140, 116),
                  wall=(196, 160, 132), wall2=(170, 136, 110), stone=(176, 156, 138), roof=(150, 84, 64), thatch=(160, 128, 90), shadow=(90, 76, 96)),
    "dusk":  dict(sky0=(120, 96, 120), sky1=(236, 164, 110), far=(130, 104, 110), mid=(150, 116, 96), ground=(176, 136, 104),
                  wall=(200, 150, 112), wall2=(170, 126, 96), stone=(184, 150, 122), roof=(150, 76, 56), thatch=(168, 124, 80), shadow=(96, 70, 80)),
    "night": dict(sky0=(14, 20, 42), sky1=(40, 52, 86), far=(30, 36, 58), mid=(38, 42, 60), ground=(46, 50, 66),
                  wall=(64, 66, 92), wall2=(48, 50, 74), stone=(70, 72, 94), roof=(64, 44, 54), thatch=(70, 62, 64), shadow=(20, 22, 36)),
}
WARM = (255, 178, 90)


def vgrad(w, h, c0, c1, k=1.0):
    a = np.linspace(0, 1, h)[:, None] ** k
    arr = (np.array(c0)[None, None, :] * (1 - a[..., None]) + np.array(c1)[None, None, :] * a[..., None])
    arr = np.repeat(arr, w, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB")

def texture(img, seed=1, s=0.05):
    """light paper/watercolour grain, the same on every plate"""
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (img.height // 4 + 1, img.width // 4 + 1)).astype(np.float32)
    n = np.array(Image.fromarray(((n * 30) + 128).clip(0, 255).astype(np.uint8)).resize(img.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(2)), np.float32)
    a = np.asarray(img, np.float32) * (1 + (n[..., None] - 128) / 128 * s)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def comp(img, pen):
    """supersampled layer over the picture: 2x2 average of premultiplied colour, only where something was drawn (v16)"""
    if pen.img.width != img.width * 2 or pen.img.height != img.height * 2: out = img.convert("RGBA"); out.alpha_composite(pen.result()); return out.convert("RGB")
    bb = pen.img.getchannel("A").reduce(8).getbbox()
    if bb is None: return img.convert("RGB")
    import cv2
    x0, y0, x1, y1 = max(0, bb[0] * 8 - 8), max(0, bb[1] * 8 - 8), min(pen.img.width, bb[2] * 8 + 8), min(pen.img.height, bb[3] * 8 + 8); q = np.asarray(pen.img.crop((x0, y0, x1, y1))); a = q[..., 3]; A3 = cv2.merge([a, a, a]); P = cv2.multiply(q[..., :3], A3, scale=1 / 255.0); sz = ((x1 - x0) // 2, (y1 - y0) // 2); P = cv2.resize(P, sz, interpolation=cv2.INTER_AREA); I = 255 - cv2.resize(A3, sz, interpolation=cv2.INTER_AREA)
    o = np.array(img.convert("RGB")); r = o[y0 // 2:y0 // 2 + sz[1], x0 // 2:x0 // 2 + sz[0]]; r[:] = cv2.add(cv2.multiply(r, I, scale=1 / 255.0), P); return Image.fromarray(o)


# ------------------------------------------------------------------ sky & land
def stars(pen, t, n=160, seed=4, area=(0, 0, W, 520), alpha=230):
    r = random.Random(seed)
    for i in range(n):
        x = r.uniform(area[0], area[2]); y = r.uniform(area[1], area[3]) ** 1.0
        tw = 0.55 + 0.45 * math.sin(t * r.uniform(1.5, 4) + i)
        s = r.choice([1.0, 1.2, 1.5, 2.2]) * (0.6 + 0.4 * tw)
        pen.ellipse(x, y, s, s, fill=(250, 244, 220, int(alpha * tw * (1 - y / (area[3] + 200)))), outline=None, w=0)

def moon(pen, x, y, r, col=(246, 236, 206)):
    for k, a in ((3.2, 14), (2.2, 22), (1.5, 34)):
        pen.ellipse(x, y, r * k, r * k, fill=col + (a,), outline=None, w=0)
    pen.ellipse(x, y, r, r, fill=col, outline=None, w=0)
    pen.ellipse(x + r * 0.3, y - r * 0.2, r * 0.22, r * 0.18, fill=shade(col, 0.9), outline=None, w=0)
    pen.ellipse(x - r * 0.25, y + r * 0.3, r * 0.15, r * 0.12, fill=shade(col, 0.9), outline=None, w=0)

def sun(pen, x, y, r, col=(255, 236, 180)):
    for k, a in ((4.0, 10), (2.6, 20), (1.6, 40)):
        pen.ellipse(x, y, r * k, r * k, fill=col + (a,), outline=None, w=0)
    pen.ellipse(x, y, r, r, fill=col, outline=None, w=0)

def ridge(pen, y, amp, col, seed=1, x0=-50, x1=W + 50, step=40, bottom=H + 50, outline=None, w=0):
    r = random.Random(seed); pts = []
    ph = [r.uniform(0, 6) for _ in range(3)]
    for x in range(int(x0), int(x1) + step, step):
        yy = y - amp * (0.5 * math.sin(x * 0.0021 + ph[0]) + 0.3 * math.sin(x * 0.0057 + ph[1]) + 0.2 * math.sin(x * 0.013 + ph[2]))
        pts.append((x, yy))
    pen.poly(pts + [(x1, bottom), (x0, bottom)], fill=col, outline=outline, w=w)
    return pts

def field_rows(pen, y0, y1, x0, x1, col, n=10, seed=2):
    for i in range(n):
        y = lerp(y0, y1, (i / n) ** 1.6)
        pen.line([(x0, y), (x1, y + 4)], col, 1.2 + i * 0.35)

def cloud(pen, x, y, s, col=(250, 244, 230, 220)):
    for dx, dy, r in ((0, 0, 1.0), (0.9, 0.15, 0.75), (-0.9, 0.2, 0.7), (0.4, -0.35, 0.7), (-0.4, -0.3, 0.6)):
        pen.ellipse(x + dx * s, y + dy * s, r * s, r * s * 0.7, fill=col, outline=None, w=0)


# ------------------------------------------------------------------ architecture
def house(pen, x, base, w, h, pal, roof="teja", door=0.5, win=None, glow=0.0, side=0.25, seed=0, lw=3.0, smoke_hole=False):
    """low Castilian house: adobe/tapial walls on a stone footing, tile or thatch roof, plank door"""
    r = random.Random(seed)
    sw = w * side                     # visible side wall (simple oblique projection)
    wall = pal["wall"]; wall2 = pal["wall2"]
    # side wall
    pen.poly([(x + w, base), (x + w + sw, base - sw * 0.35), (x + w + sw, base - h - sw * 0.35), (x + w, base - h)], fill=wall2, outline=OUT, w=lw)
    # front
    pen.poly([(x, base), (x + w, base), (x + w, base - h), (x, base - h)], fill=wall, outline=OUT, w=lw)
    # tapial courses + stone footing
    for k in range(1, 4):
        yy = base - h * k / 4
        pen.line([(x + 4, yy), (x + w - 4, yy + r.uniform(-2, 2))], shade(wall, 0.86), lw * 0.6)
    for k in range(int(w / 34)):
        sx = x + 6 + k * 34 + r.uniform(-4, 4)
        pen.poly([(sx, base), (sx + 30, base), (sx + 28, base - 18), (sx + 2, base - 20)], fill=pal["stone"], outline=OUT, w=lw * 0.5)
    # roof
    oh = w * 0.06
    rc = pal["roof"] if roof == "teja" else pal["thatch"]
    peak = base - h - h * 0.36
    pen.poly([(x - oh, base - h + 4), (x + w + oh, base - h + 4), (x + w + sw + oh, base - h - sw * 0.35 + 2),
              (x + w + sw * 0.6, peak - sw * 0.2), (x + w * 0.5, peak)], fill=rc, outline=OUT, w=lw)
    if roof == "teja":
        for k in range(int(w / 16) + 2):
            xx = x - oh + k * 16
            pen.line([(xx, base - h + 4), (lerp(xx, x + w * 0.5, 0.82), lerp(base - h + 4, peak, 0.82))], shade(rc, 0.78), lw * 0.6)
    else:
        for k in range(int(w / 10) + 2):
            xx = x - oh + k * 10 + r.uniform(-3, 3)
            pen.line([(xx, base - h + 6), (lerp(xx, x + w * 0.5, 0.9), lerp(base - h + 6, peak, 0.9))], shade(rc, 0.8), lw * 0.5)
        pen.line([(x - oh, base - h + 5), (x + w + oh, base - h + 5)], shade(rc, 0.7), lw * 1.2)
    if smoke_hole:
        pen.poly([(x + w * 0.45, peak + 10), (x + w * 0.55, peak + 10), (x + w * 0.55, peak - 6), (x + w * 0.45, peak - 6)], fill=(40, 30, 26), outline=OUT, w=lw * 0.6)
    # door
    if door is not None:
        dw, dh = w * 0.2, h * 0.74; dx = x + w * door - dw / 2
        pen.poly([(dx, base), (dx + dw, base), (dx + dw, base - dh), (dx, base - dh)], fill=(100, 70, 46) if glow <= 0 else mix((100, 70, 46), WARM, glow * 0.3), outline=OUT, w=lw)
        for k in range(1, 3):
            pen.line([(dx + dw * k / 3, base - 3), (dx + dw * k / 3, base - dh + 3)], (70, 48, 32), lw * 0.6)
        pen.poly([(dx - 4, base - dh - 4), (dx + dw + 4, base - dh - 4), (dx + dw + 4, base - dh - 14), (dx - 4, base - dh - 14)], fill=(120, 86, 56), outline=OUT, w=lw * 0.7)
    if win is not None:
        wx = x + w * win; wy = base - h * 0.62; ww_ = w * 0.07
        c = mix((40, 32, 30), WARM, glow) if glow > 0 else (52, 40, 34)
        pen.poly([(wx, wy), (wx + ww_, wy), (wx + ww_, wy - ww_ * 1.2), (wx, wy - ww_ * 1.2)], fill=c, outline=OUT, w=lw * 0.8)
        if glow > 0:
            pen.ellipse(wx + ww_ / 2, wy - ww_ * 0.6, ww_ * 3, ww_ * 3, fill=WARM + (int(40 * glow),), outline=None, w=0)
    return dict(peak=(x + w * 0.5, peak), door=(x + w * (door or 0.5), base))

def church(pen, x, base, s, pal, bell=0.0, lw=3.5, window_glow=0.0):
    """small Castilian Romanesque church, side elevation: nave, semicircular apse (right),
    bell gable (espadaña, left) with two arched openings, round-arched portal with archivolts."""
    st = pal["stone"]; st2 = shade(st, 0.86); rf = pal["roof"]
    nave_w, nave_h = 520 * s, 210 * s
    nx = x
    # apse (right)
    ax = nx + nave_w; ah = nave_h * 0.82
    pen.poly([(ax, base), (ax + 120 * s, base), (ax + 150 * s, base - ah * 0.5), (ax + 120 * s, base - ah), (ax, base - ah)], fill=st2, outline=OUT, w=lw)
    for k in range(3):
        px = ax + (30 + k * 42) * s
        pen.line([(px, base), (px + (8 if k == 2 else 0) * s, base - ah)], shade(st2, 0.8), lw * 0.7)
    pen.poly([(ax - 6 * s, base - ah), (ax + 130 * s, base - ah), (ax + 158 * s, base - ah * 0.98 + 14 * s), (ax + 120 * s, base - ah - 40 * s), (ax - 6 * s, base - ah - 40 * s)], fill=rf, outline=OUT, w=lw)
    # nave
    pen.poly([(nx, base), (nx + nave_w, base), (nx + nave_w, base - nave_h), (nx, base - nave_h)], fill=st, outline=OUT, w=lw)
    r = random.Random(7)
    for row in range(int(nave_h / (26 * s))):
        yy = base - row * 26 * s
        pen.line([(nx + 3, yy), (nx + nave_w - 3, yy)], shade(st, 0.88), lw * 0.45)
        off = (row % 2) * 30 * s
        for k in range(int(nave_w / (60 * s))):
            xx = nx + off + k * 60 * s
            pen.line([(xx, yy), (xx, yy - 26 * s)], shade(st, 0.9), lw * 0.4)
    # buttresses + windows
    for k in (0.33, 0.66):
        bx = nx + nave_w * k
        pen.poly([(bx - 14 * s, base), (bx + 14 * s, base), (bx + 10 * s, base - nave_h + 10 * s), (bx - 10 * s, base - nave_h + 10 * s)], fill=st2, outline=OUT, w=lw * 0.8)
        wx = bx + 60 * s
        c = mix((44, 34, 30), WARM, window_glow)
        pen.poly([(wx - 9 * s, base - nave_h * 0.45), (wx + 9 * s, base - nave_h * 0.45), (wx + 9 * s, base - nave_h * 0.72), (wx, base - nave_h * 0.78), (wx - 9 * s, base - nave_h * 0.72)], fill=c, outline=OUT, w=lw * 0.8)
    # corbels + roof
    for k in range(14):
        cx = nx + 18 * s + k * (nave_w - 36 * s) / 13
        pen.poly([(cx - 6 * s, base - nave_h), (cx + 6 * s, base - nave_h), (cx + 4 * s, base - nave_h + 10 * s), (cx - 4 * s, base - nave_h + 10 * s)], fill=st2, outline=OUT, w=lw * 0.5)
    pen.poly([(nx - 14 * s, base - nave_h), (nx + nave_w + 14 * s, base - nave_h), (nx + nave_w - 10 * s, base - nave_h - 70 * s), (nx + 10 * s, base - nave_h - 70 * s)], fill=rf, outline=OUT, w=lw)
    for k in range(int(nave_w / (18 * s))):
        xx = nx + k * 18 * s
        pen.line([(xx, base - nave_h - 2), (xx + 8 * s, base - nave_h - 68 * s)], shade(rf, 0.78), lw * 0.5)
    # portal (round arch, archivolts) in the middle of the nave
    px = nx + nave_w * 0.5; pw = 70 * s; ph_ = 120 * s
    pen.poly([(px - pw - 18 * s, base), (px + pw + 18 * s, base), (px + pw + 18 * s, base - ph_ - 20 * s), (px - pw - 18 * s, base - ph_ - 20 * s)], fill=st2, outline=OUT, w=lw * 0.8)
    for k, (rr, c) in enumerate(((pw + 12 * s, st), (pw, st2), (pw - 12 * s, (54, 40, 32)))):
        pts = [(px - rr, base)] + [(px - rr * math.cos(a), base - ph_ * 0.55 - rr * 0.9 * math.sin(a)) for a in np.linspace(0, math.pi, 16)] + [(px + rr, base)]
        pen.poly(pts, fill=c, outline=OUT, w=lw * 0.8)
    pen.line([(px, base - 4), (px, base - ph_ * 0.55)], (40, 30, 24), lw * 0.7)
    # espadaña (bell gable) at the west end
    ex = nx - 10 * s; ew = 170 * s; eh = nave_h + 230 * s
    pts = [(ex, base), (ex + ew, base), (ex + ew, base - eh + 60 * s), (ex + ew * 0.5, base - eh), (ex, base - eh + 60 * s)]
    pen.poly(pts, fill=st, outline=OUT, w=lw)
    for row in range(int(eh / (26 * s))):
        yy = base - row * 26 * s
        if yy < base - eh + 70 * s: break
        pen.line([(ex + 3, yy), (ex + ew - 3, yy)], shade(st, 0.88), lw * 0.45)
    bells = []
    for k, bxk in enumerate((0.27, 0.73)):
        bx = ex + ew * bxk; by = base - eh + 150 * s; bw = 30 * s
        arch = [(bx - bw, by + 40 * s)] + [(bx - bw * math.cos(a), by - bw * math.sin(a)) for a in np.linspace(0, math.pi, 12)] + [(bx + bw, by + 40 * s)]
        pen.poly(arch, fill=pal["sky1"] if pal is not PAL["night"] else (40, 50, 80), outline=OUT, w=lw * 0.8)
        sw_ = bell * (1 if k == 0 else -0.7)
        bells.append((bx, by - 18 * s, sw_))
        cx, cy = bx, by - 22 * s
        ang = math.radians(sw_ * 28)
        def R(px_, py_): return (cx + px_ * math.cos(ang) - py_ * math.sin(ang), cy + px_ * math.sin(ang) + py_ * math.cos(ang))
        pen.poly([R(-8 * s, 4 * s), R(8 * s, 4 * s), R(14 * s, 34 * s), R(18 * s, 40 * s), R(-18 * s, 40 * s), R(-14 * s, 34 * s)], fill=(150, 112, 60), outline=OUT, w=lw * 0.7)
    # small cross on top
    tx, ty = ex + ew * 0.5, base - eh
    pen.line([(tx, ty), (tx, ty - 40 * s)], OUT, lw * 1.3); pen.line([(tx - 14 * s, ty - 28 * s), (tx + 14 * s, ty - 28 * s)], OUT, lw * 1.3)
    return dict(portal=(px, base), bell=(ex + ew * 0.5, base - eh + 140 * s), right=ax + 150 * s, left=ex)

def smoke(pen, x, y, t, seed=0, col=(200, 196, 190), alpha=70, n=7, rise=38, spread=40, size=26):
    r = random.Random(seed)
    for i in range(n):
        u = ((t * rise / 160) + i / n + r.random() * 0.1) % 1.0
        xx = x + math.sin(u * 5 + i) * spread * u + u * 40
        yy = y - u * 160
        s = size * (0.5 + u * 1.6)
        pen.ellipse(xx, yy, s, s * 0.8, fill=col + (int(alpha * (1 - u) * min(1, u * 6)),), outline=None, w=0)

def tree(pen, x, base, s, col=(98, 112, 70), trunk=(96, 70, 48), kind="oak", lw=2.5, seed=0):
    r = random.Random(seed)
    pen.poly([(x - 8 * s, base), (x + 8 * s, base), (x + 5 * s, base - 70 * s), (x - 5 * s, base - 70 * s)], fill=trunk, outline=OUT, w=lw)
    if kind == "poplar":
        pen.poly([(x, base - 240 * s), (x + 32 * s, base - 120 * s), (x + 24 * s, base - 60 * s), (x - 24 * s, base - 60 * s), (x - 32 * s, base - 120 * s)], fill=col, outline=OUT, w=lw)
        return
    for k in range(6):
        a = k / 6 * math.pi * 2
        pen.ellipse(x + math.cos(a) * 44 * s, base - 110 * s + math.sin(a) * 28 * s, 46 * s, 38 * s, fill=col, outline=OUT, w=lw)
    pen.ellipse(x, base - 112 * s, 52 * s, 40 * s, fill=col, outline=None, w=0)
    for k in range(5):
        pen.ellipse(x + r.uniform(-50, 50) * s, base - 110 * s + r.uniform(-30, 20) * s, 14 * s, 9 * s, fill=shade(col, 0.82), outline=None, w=0)

def fence(pen, x0, x1, base, h, col=(120, 88, 58), lw=2.5):
    n = int((x1 - x0) / 46) + 1
    for k in range(n):
        xx = x0 + k * 46
        pen.poly([(xx - 5, base), (xx + 5, base), (xx + 5, base - h), (xx, base - h - 8), (xx - 5, base - h)], fill=col, outline=OUT, w=lw)
    for yy in (base - h * 0.35, base - h * 0.75):
        pen.poly([(x0 - 6, yy - 5), (x1 + 6, yy - 7), (x1 + 6, yy + 3), (x0 - 6, yy + 5)], fill=shade(col, 1.1), outline=OUT, w=lw)


# ------------------------------------------------------------------ fire & props
def embers(pen, x, y, r, t, heat=1.0, seed=0):
    """hearth: ring of stones, ash, glowing embers that pulse; heat 0..1"""
    rr = random.Random(seed)
    for k in range(11):
        a = math.pi * (k / 10)
        pen.ellipse(x - math.cos(a) * r * 1.15, y + math.sin(a) * r * 0.28, r * 0.17, r * 0.12, fill=(110, 100, 92), outline=OUT, w=2)
    pen.ellipse(x, y, r, r * 0.26, fill=(70, 60, 56), outline=OUT, w=2)
    for k in range(18):
        ex = x + rr.uniform(-0.8, 0.8) * r; ey = y + rr.uniform(-0.12, 0.12) * r
        fl = 0.55 + 0.45 * math.sin(t * rr.uniform(3, 7) + k)
        c = mix((90, 30, 20), (255, 150, 60), clamp(heat * fl))
        pen.ellipse(ex, ey, r * 0.09, r * 0.05, fill=c, outline=None, w=0)
    # sticks
    for k, (a, b) in enumerate((((-0.7, 0.05), (0.3, -0.08)), ((-0.2, -0.1), (0.75, 0.06)), ((-0.5, 0.1), (0.5, 0.12)))):
        pen.line([(x + a[0] * r, y + a[1] * r), (x + b[0] * r, y + b[1] * r)], (60, 42, 30), r * 0.07)
        pen.line([(x + lerp(a[0], b[0], 0.4) * r, y + lerp(a[1], b[1], 0.4) * r), (x + lerp(a[0], b[0], 0.7) * r, y + lerp(a[1], b[1], 0.7) * r)],
                 mix((80, 30, 20), (255, 140, 60), heat * (0.6 + 0.4 * math.sin(t * 5 + k))), r * 0.05)

def flame(pen, x, y, s, t, k=1.0, seed=0):
    """flickering flame tongues (k = size 0..1)"""
    if k <= 0.02: return
    r = random.Random(seed)
    for layer, (col, sc) in enumerate((((236, 110, 40), 1.0), ((250, 176, 70), 0.7), ((255, 236, 170), 0.4))):
        for j in range(3):
            ph = t * (7 + j * 1.3) + j * 2 + layer
            hh = s * k * sc * (0.8 + 0.25 * math.sin(ph)) * (1.0 - 0.25 * abs(j - 1))
            ww = s * 0.28 * sc * k
            cx = x + (j - 1) * s * 0.22 * sc * k + math.sin(ph * 1.3) * s * 0.04
            pts = [(cx - ww, y), (cx - ww * 0.5, y - hh * 0.5), (cx + math.sin(ph) * ww * 0.4, y - hh), (cx + ww * 0.6, y - hh * 0.45), (cx + ww, y)]
            pen.poly(pts, fill=col + (230,), outline=None)

def sparks(pen, x, y, t, n=14, seed=0, spread=60, rise=180, col=(255, 190, 90)):
    r = random.Random(seed)
    for i in range(n):
        u = (t * r.uniform(0.5, 0.9) + r.random()) % 1.0
        xx = x + r.uniform(-1, 1) * spread * u + math.sin(t * 3 + i) * 8
        yy = y - u * rise
        s = r.uniform(1.5, 3.5) * (1 - u)
        pen.ellipse(xx, yy, s, s, fill=col + (int(255 * (1 - u)),), outline=None, w=0)

def glow(img, x, y, r, col=WARM, a=0.55):
    """additive light pool"""
    yy, xx = np.ogrid[0:H, 0:W]
    m = np.clip(1 - np.sqrt((xx - x) ** 2 + ((yy - y) * 1.25) ** 2) / r, 0, 1) ** 2 * a
    arr = np.asarray(img, np.float32)
    arr = arr + m[..., None] * np.array(col, np.float32)[None, None, :] * 0.9
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))

def darken(img, k, col=(10, 12, 26)):
    return Image.blend(img, Image.new("RGB", img.size, col), k)

def clay_pot(pen, x, y, s, col=(176, 104, 66), lw=2.5, embers_=0.0, t=0.0):
    pen.poly([(x - 20 * s, y - 34 * s), (x + 20 * s, y - 34 * s), (x + 30 * s, y - 14 * s), (x + 22 * s, y), (x - 22 * s, y), (x - 30 * s, y - 14 * s)], fill=col, outline=OUT, w=lw)
    pen.ellipse(x, y - 34 * s, 20 * s, 5 * s, fill=(60, 40, 30), outline=OUT, w=lw * 0.8)
    if embers_ > 0:
        for k in range(5):
            pen.ellipse(x + (k - 2) * 6 * s, y - 35 * s + (k % 2) * 2 * s, 4 * s, 2.5 * s, fill=mix((120, 40, 20), (255, 160, 60), embers_ * (0.6 + 0.4 * math.sin(t * 6 + k))), outline=None, w=0)
    pen.line([(x - 14 * s, y - 22 * s), (x + 14 * s, y - 22 * s)], shade(col, 0.8), lw * 0.7)

def olla(pen, x, y, s, lw=3, steam=0.0, t=0.0):
    pen.poly([(x - 40 * s, y - 60 * s), (x + 40 * s, y - 60 * s), (x + 58 * s, y - 30 * s), (x + 44 * s, y), (x - 44 * s, y), (x - 58 * s, y - 30 * s)], fill=(150, 86, 56), outline=OUT, w=lw)
    pen.ellipse(x, y - 60 * s, 40 * s, 9 * s, fill=(90, 60, 40), outline=OUT, w=lw)
    for k in (-1, 1):
        pen.line([(x + k * 44 * s, y - 52 * s), (x + k * 60 * s, y - 50 * s), (x + k * 52 * s, y - 40 * s)], OUT, lw * 1.2)
    if steam > 0:
        smoke(pen, x - 10 * s, y - 70 * s, t, seed=3, col=(240, 236, 230), alpha=int(70 * steam), n=5, rise=30, spread=16, size=10 * s)

def bread(pen, x, y, s, col=(150, 104, 62), lw=2.5):
    pen.ellipse(x, y, 46 * s, 26 * s, fill=col, outline=OUT, w=lw)
    for k in (-1, 0, 1):
        pen.line([(x + k * 18 * s - 8 * s, y - 16 * s), (x + k * 18 * s + 8 * s, y - 4 * s)], shade(col, 0.72), lw)

def onion(pen, x, y, s, lw=2):
    pen.poly([(x, y - 30 * s), (x + 18 * s, y - 12 * s), (x + 14 * s, y + 6 * s), (x - 14 * s, y + 6 * s), (x - 18 * s, y - 12 * s)], fill=(196, 134, 96), outline=OUT, w=lw)
    pen.line([(x, y - 30 * s), (x + 4 * s, y - 42 * s)], (110, 120, 70), lw * 1.3)

def basket(pen, x, y, s, fill_=None, lw=2.5):
    if fill_ == "greens":
        for k in range(6):
            pen.ellipse(x + (k - 2.5) * 12 * s, y - 28 * s - (k % 2) * 8 * s, 14 * s, 12 * s, fill=(110, 140, 70), outline=OUT, w=lw * 0.7)
    if fill_ == "bread":
        for k in range(3):
            pen.ellipse(x + (k - 1) * 22 * s, y - 26 * s, 18 * s, 13 * s, fill=(196, 140, 70), outline=OUT, w=lw * 0.7)
    pen.poly([(x - 38 * s, y - 26 * s), (x + 38 * s, y - 26 * s), (x + 30 * s, y), (x - 30 * s, y)], fill=(190, 150, 90), outline=OUT, w=lw)
    for k in range(1, 3):
        pen.line([(x - 36 * s + k * 2, y - 26 * s + k * 8 * s), (x + 36 * s - k * 2, y - 26 * s + k * 8 * s)], (150, 110, 60), lw * 0.6)

def sack(pen, x, y, s, lw=2.5):
    pen.poly([(x - 30 * s, y), (x + 30 * s, y), (x + 36 * s, y - 40 * s), (x + 14 * s, y - 66 * s), (x - 14 * s, y - 66 * s), (x - 36 * s, y - 40 * s)], fill=(176, 150, 106), outline=OUT, w=lw)
    pen.line([(x - 14 * s, y - 56 * s), (x + 14 * s, y - 56 * s)], (110, 80, 50), lw * 1.3)

def jar(pen, x, y, s, col=(196, 112, 60), lw=2.5):
    pen.poly([(x - 10 * s, y - 50 * s), (x + 10 * s, y - 50 * s), (x + 12 * s, y - 40 * s), (x + 24 * s, y - 22 * s), (x + 16 * s, y), (x - 16 * s, y), (x - 24 * s, y - 22 * s), (x - 12 * s, y - 40 * s)], fill=col, outline=OUT, w=lw)
    pen.line([(x + 12 * s, y - 44 * s), (x + 24 * s, y - 36 * s), (x + 18 * s, y - 26 * s)], OUT, lw)

def hoe(pen, a, b, s=1.0, lw=2.5):
    pen.line([a, b], (130, 96, 60), 7 * s); pen.line([a, b], OUT, 2)
    v = ((b[0] - a[0]), (b[1] - a[1])); l = math.hypot(*v) or 1; v = (v[0] / l, v[1] / l); n = (-v[1], v[0])
    pen.poly([b, (b[0] + n[0] * 30 * s, b[1] + n[1] * 30 * s), (b[0] + n[0] * 30 * s + v[0] * 18 * s, b[1] + n[1] * 30 * s + v[1] * 18 * s), (b[0] + v[0] * 10 * s, b[1] + v[1] * 10 * s)], fill=(120, 118, 116), outline=OUT, w=lw)

def cane(pen, top, ground_pt, lw=2.0):
    pen.line([top, ground_pt], (120, 86, 52), 7); pen.line([(top[0] - 8, top[1] - 4), (top[0] + 6, top[1] + 2)], (120, 86, 52), 7)

def distaff(pen, hand, s=1.0, t=0.0):
    """rueca held up in the far hand with a wool bundle"""
    x, y = hand
    pen.line([(x, y + 20 * s), (x + 12 * s, y - 90 * s)], (140, 100, 60), 5 * s)
    pen.ellipse(x + 10 * s, y - 92 * s, 16 * s, 26 * s, fill=(236, 228, 210), outline=OUT, w=2)

def spindle(pen, hand, t, s=1.0):
    x, y = hand
    yy = y + 50 * s + math.sin(t * 2) * 6 * s
    pen.line([(x, y), (x, yy - 20 * s)], (230, 224, 210), 1.5)
    pen.line([(x, yy - 24 * s), (x, yy + 24 * s)], (140, 100, 60), 3 * s)
    a = t * 12
    pen.ellipse(x, yy + 10 * s, 9 * s * abs(math.cos(a)) + 3 * s, 4 * s, fill=(160, 120, 80), outline=OUT, w=1.5)

def rooster(pen, x, y, s, t, crow=0.0, d=1, lw=2.5):
    X = lambda v: x + v * s * d
    Y = lambda v: y + v * s
    # tail
    for k, c in enumerate(((40, 70, 60), (30, 50, 50), (60, 90, 70))):
        pen.poly([(X(-30), Y(-40)), (X(-80 - k * 8), Y(-110 + k * 22)), (X(-60 - k * 10), Y(-60 + k * 14)), (X(-34), Y(-20))], fill=c, outline=OUT, w=lw)
    # body
    pen.ellipse(X(0), Y(-40), 46 * s, 34 * s, fill=(170, 86, 46), outline=OUT, w=lw)
    pen.poly([(X(-20), Y(-50)), (X(20), Y(-60)), (X(10), Y(-30)), (X(-26), Y(-30))], fill=(120, 60, 40), outline=OUT, w=lw * 0.7)
    # legs
    for k in (-8, 10):
        pen.line([(X(k), Y(-8)), (X(k), Y(24))], (220, 170, 60), 4 * s)
        pen.line([(X(k - 8), Y(24)), (X(k + 10), Y(24))], (220, 170, 60), 3 * s)
    # neck/head lifts when crowing
    hx, hy = X(34 + crow * 8), Y(-80 - crow * 22)
    pen.poly([(X(20), Y(-60)), (X(36), Y(-66)), (hx + 10 * s * d, hy), (hx - 12 * s * d, hy + 4 * s)], fill=(214, 150, 60), outline=OUT, w=lw)
    pen.ellipse(hx, hy, 16 * s, 14 * s, fill=(214, 150, 60), outline=OUT, w=lw)
    for k in range(3):
        pen.ellipse(hx + (-8 + k * 8) * s * d, hy - 16 * s, 6 * s, 8 * s, fill=(200, 50, 40), outline=OUT, w=lw * 0.7)
    pen.ellipse(hx + 6 * s * d, hy + 14 * s, 5 * s, 8 * s, fill=(200, 50, 40), outline=OUT, w=lw * 0.6)
    op = crow * 0.6
    pen.poly([(hx + 14 * s * d, hy - 4 * s), (hx + 34 * s * d, hy - 2 * s - op * 10 * s), (hx + 14 * s * d, hy + 2 * s)], fill=(230, 190, 70), outline=OUT, w=lw * 0.7)
    pen.poly([(hx + 14 * s * d, hy + 2 * s), (hx + 30 * s * d, hy + 6 * s + op * 14 * s), (hx + 14 * s * d, hy + 6 * s)], fill=(230, 190, 70), outline=OUT, w=lw * 0.7)
    pen.ellipse(hx + 4 * s * d, hy - 3 * s, 2.5 * s, 2.5 * s, fill=(20, 16, 14), outline=None, w=0)
    return (hx + 34 * s * d, hy)

def wolf_eyes(pen, x, y, s, t, seed=0, on=1.0):
    bl = ((t + seed) % 2.6) < 0.12
    if bl or on <= 0: return
    for k in (-1, 1):
        pen.ellipse(x + k * 12 * s, y, 6 * s, 3.4 * s, fill=(250, 220, 120, int(255 * on)), outline=None, w=0)
        pen.ellipse(x + k * 12 * s, y, 16 * s, 10 * s, fill=(250, 220, 120, int(40 * on)), outline=None, w=0)
