"""Cut-out puppets: parts with pivots, a parent hierarchy and procedural motion.

Two ways to build the parts:
  * "source": cut polygons out of an existing illustration (keeps the painted style);
  * "vector": a built-in drawn character whose parts are made by code (any pose possible).

Puppet spec (JSON, inline in a layer as "puppet": {...} or a file path):
  {"source": "img.jpg", "key": "auto", "crop": [x0,y0,x1,y1],          # source puppets
   "vector": "defender", "palette": {...},                               # or vector puppets
   "parts": [{"name": "body", "role": "body", "poly": [[x,y],...] | "rest": true,
              "exclude": [[x0,y0,x1,y1], ...], "pivot": [x,y], "parent": null, "z": 2,
              "copy_of": "thigh_f", "shade": 0.8}],
   "anim": {"type": "walk", "steps": 1.8, "hip": 22, "knee": 35, "arm": 24, "bob": 0.012, "sway": 1.5}}
Coordinates of source puppets are fractions of the *uncropped* source image.
Roles drive the motion: body, head, thigh_f, shin_f, thigh_b, shin_b, arm_f, arm_b, forearm_f, forearm_b, prop.
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw


def _mat(a=1, b=0, c=0, d=0, e=1, f=0):
    return np.array([[a, b, c], [d, e, f], [0, 0, 1]], dtype=np.float64)


def _rot_about(px, py, deg):
    """Visual counter-clockwise rotation (screen y down) about (px, py)."""
    t = math.radians(deg); co, si = math.cos(t), math.sin(t)
    return _mat(1, 0, px, 0, 1, py) @ _mat(co, si, 0, -si, co, 0) @ _mat(1, 0, -px, 0, 1, -py)


class Puppet:
    def __init__(self, spec, root, anim=None):
        if isinstance(spec, str):
            p = (root / spec); spec = json.loads(p.read_text(encoding='utf-8')); root = p.parent
        self.spec = spec; self.anim = spec.get('anim', {'type': 'walk'}); self.cache = {}
        if spec.get('vector'):
            self.canvas, self.parts = VECTORS[spec['vector']](spec.get('palette', {}))
        else:
            self.canvas, self.parts = self._cut(spec, root)
        self.order = sorted(self.parts, key=lambda n: self.parts[n]['z'])
        if anim:
            self.anim = dict(self.anim, **anim)

    def _cut(self, spec, root):
        from .render import open_rgba, key_background
        im = open_rgba(root / spec['source']); SW, SH = im.size
        c = spec.get('crop', [0, 0, 1, 1]); ox, oy = round(c[0] * SW), round(c[1] * SH)
        im = im.crop((ox, oy, round(c[2] * SW), round(c[3] * SH)))
        if spec.get('key'):
            im = key_background(im, spec.get('key_tol', 28))
        W, H = im.size
        P = lambda x, y: (x * SW - ox, y * SH - oy)
        parts, used = {}, Image.new('L', (W, H))
        for d in spec['parts']:
            if d.get('copy_of') or d.get('rest'):
                continue
            m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([P(*q) for q in d['poly']], fill=255)
            g = round(min(W, H) * d.get('grow', spec.get('grow', .008)))
            if g > 0:  # take the whole painted outline with the part
                from PIL import ImageFilter
                m = m.filter(ImageFilter.MaxFilter(g * 2 + 1))
            parts[d['name']] = self._part(d, im, m, P)
            used.paste(255, (0, 0), m)
        for d in spec['parts']:
            if d.get('rest'):
                # keep a thin band under every cut edge so moving parts never open a see-through seam
                from PIL import ImageFilter
                band = max(3, round(min(W, H) * spec.get('seam', .006))) * 2 + 1
                core = np.asarray(used.filter(ImageFilter.MinFilter(band))) > 0     # part interiors
                u = np.asarray(used) > 0
                opaque = np.asarray(im.getchannel('A')) > 0
                near_body = np.asarray(Image.fromarray(((opaque & ~u) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(band))) > 0
                keep = (~u) | (u & ~core & near_body)  # seam band only where a part meets the body
                m = Image.fromarray((keep * 255).astype(np.uint8))
                for x0, y0, x1, y1 in d.get('exclude', []):
                    a, b = P(x0, y0); e, f = P(x1, y1); ImageDraw.Draw(m).rectangle((a, b, e, f), fill=0)
                parts[d['name']] = self._part(d, im, m, P)
        for d in spec['parts']:
            if d.get('copy_of'):
                src = parts[d['copy_of']]; img = src['img']
                if d.get('shade', 1) != 1:
                    a = np.asarray(img).astype(np.float32); a[..., :3] *= d['shade']; img = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
                parts[d['name']] = dict(src, img=img, role=d.get('role', d['name']), z=d.get('z', 0),
                                        parent=d.get('parent', src['parent']))
        # faces (lip-sync + blink) live on a part; coordinates are source fractions like everything else
        from .face import Face
        for fs in spec.get('faces', []):
            part = parts[fs.get('part', 'body')]; f = dict(fs)
            if 'mouth' in fs:
                x, y, mw = fs['mouth']; f['mouth'] = [(x * SW - ox) / W, (y * SH - oy) / H, mw * SW / W]
            f['eyes'] = [[(x * SW - ox) / W, (y * SH - oy) / H, ew * SW / W, eh * SH / H] for x, y, ew, eh in fs.get('eyes', [])]
            part.setdefault('faces', []).append(Face(f, (W, H), part['img']))
        return (W, H), parts

    @staticmethod
    def _part(d, im, mask, P):
        img = im.copy(); a = np.minimum(np.asarray(img.getchannel('A')), np.asarray(mask))
        img.putalpha(Image.fromarray(a))
        return {'img': img, 'pivot': P(*d['pivot']) if d.get('pivot') else (0, 0), 'parent': d.get('parent'),
                'z': d.get('z', 0), 'role': d.get('role', d['name'])}

    # ---- motion -----------------------------------------------------------------
    def pose(self, t):
        a = self.anim; kind = a.get('type', 'walk')
        ang = {}; off = (0.0, 0.0); H = self.canvas[1]
        if kind in ('walk', 'march'):
            ph = 2 * math.pi * a.get('steps', 1.8) / 2 * t  # one cycle = two steps
            s, c = math.sin(ph), math.cos(ph)
            hip, knee, arm = a.get('hip', 22), a.get('knee', 35), a.get('arm', 24)
            ang.update(thigh_f=hip * s, thigh_b=-hip * s,  # front arm may hold a prop: arm_f scales it
                       shin_f=-knee * max(0, c), shin_b=-knee * max(0, -c),
                       arm_f=-arm * a.get('arm_f', 1) * s, arm_b=arm * s, forearm_f=-arm * .4 * max(0, -s), forearm_b=-arm * .4 * max(0, s),
                       body=a.get('sway', 1.5) * math.sin(2 * ph), head=-a.get('sway', 1.5) * .6 * math.sin(2 * ph))
            off = (0.0, a.get('bob', .012) * H * abs(s))
        elif kind in ('idle', 'talk'):
            ph = 2 * math.pi * t * a.get('speed', .5 if kind == 'idle' else 1.1)
            ang.update(body=a.get('sway', 1.2) * math.sin(ph), head=a.get('nod', 2) * math.sin(ph * 1.3),
                       arm_f=a.get('arm', 4) * math.sin(ph * .9), arm_b=-a.get('arm', 4) * math.sin(ph * .9))
            off = (0.0, a.get('bob', .004) * H * (1 + math.sin(ph * 2)) / 2)
        return ang, off

    def frame(self, t, height_px, local=None, cue='X'):
        """Composite the puppet at time t, scaled so the rest canvas is height_px tall."""
        W, H = self.canvas; s = height_px / H
        pad = 0.35
        cw, ch = round(W * s * (1 + 2 * pad)), round(height_px * 1.1)
        base = _mat(s, 0, W * s * pad, 0, s, height_px * .1)
        ang, (dx, dy) = self.pose(t)
        world = {}
        def M(name):
            if name in world:
                return world[name]
            p = self.parts[name]; par = p['parent']
            pm = M(par) if par else (_mat(1, 0, dx, 0, 1, dy))
            world[name] = pm @ _rot_about(*p['pivot'], ang.get(p['role'], 0.0))
            return world[name]
        out = Image.new('RGBA', (cw, ch))
        for name in self.order:
            p = self.parts[name]; m = base @ M(name)
            inv = np.linalg.inv(m); img = p['img']
            if p.get('faces'):
                img = img.copy()
                for f in p['faces']:
                    f.draw(img, t if local is None else local, cue)
            layer = img.transform((cw, ch), Image.Transform.AFFINE, tuple(inv[:2].reshape(-1)),
                                       resample=Image.Resampling.BICUBIC)
            out.alpha_composite(layer)
        # report where the feet are so layers stand on their ground line
        self.foot_offset = ch - (height_px * 1.1)
        return out


# ---- vector characters ------------------------------------------------------------
INK = (43, 33, 28, 255)


def _poly(d, pts, fill, w=5):
    d.polygon(pts, fill=fill); d.line(pts + [pts[0]], fill=INK, width=w, joint='curve')


def _hex(c):
    c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def vector_defender(pal):
    """Original flat-vector wall guard, side view facing right. Canvas 300x600 (drawn 2x, downsampled)."""
    P = {'skin': '#e8b48a', 'skin_sh': '#c98f6a', 'tunic': '#cfae80', 'quilt': '#a3825a', 'trousers': '#6f5d3c',
         'boot': '#6a4a2f', 'helmet': '#8b8780', 'helmet_hi': '#b3afa8', 'hair': '#3b2a20', 'spear': '#6d4c2f',
         'blade': '#c3c6ca', 'belt': '#5b3b25', 'hat': '#f1ece0', 'hat_fold': '#d9d2c2', 'hat_band': '#b0402f'}
    P.update(pal); C = {k: _hex(v) for k, v in P.items() if isinstance(v, str) and v.startswith('#')}
    S = 2; W, H = 300, 600; OW = 4 * S

    def canvas():
        im = Image.new('RGBA', (W * S, H * S)); return im, ImageDraw.Draw(im)

    def done(im):
        return im.resize((W, H), Image.Resampling.LANCZOS)

    def capsule(d, a, b, r, fill):
        a = (a[0] * S, a[1] * S); b = (b[0] * S, b[1] * S); r *= S
        for col, rr in ((INK, r + OW / 2), (fill, r - OW / 2)):
            d.line([a, b], fill=col, width=round(rr * 2))
            for x, y in (a, b):
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)

    def poly(d, pts, fill):
        pts = [(x * S, y * S) for x, y in pts]
        d.polygon(pts, fill=fill); d.line(pts + [pts[0]], fill=INK, width=OW, joint='curve')

    hip = (150, 352); knee = (150, 462); sh = (150, 196); el = (154, 262)
    # thigh
    im, d = canvas(); capsule(d, (150, 340), knee, 21, C['trousers']); thigh = done(im)
    # shin + boot (toe forward = right)
    im, d = canvas(); capsule(d, knee, (150, 548), 18, C['trousers'])
    poly(d, [(130, 520), (168, 520), (170, 560), (204, 570), (208, 590), (128, 590)], C['boot'])
    d.line([(129 * S, 532 * S), (169 * S, 532 * S)], fill=INK, width=S * 2)
    shin = done(im)
    # torso: quilted tunic clipped to its silhouette, belt, collar
    im, d = canvas()
    robe = P.get('outfit') == 'robe'
    tun = [(116, 180), (184, 180), (198, 250), (212, 470), (88, 470), (102, 250)] if robe else [(116, 180), (184, 180), (198, 250), (202, 372), (98, 372), (102, 250)]
    mask = Image.new('L', im.size); ImageDraw.Draw(mask).polygon([(x * S, y * S) for x, y in tun], fill=255)
    fill = Image.new('RGBA', im.size, C['tunic']); q = ImageDraw.Draw(fill)
    for k in range(-12, 14):
        q.line([((90 + k * 20) * S, 170 * S), ((150 + k * 20) * S, 380 * S)], fill=C['quilt'], width=S * 2)
        q.line([((210 - k * 20) * S, 170 * S), ((150 - k * 20) * S, 380 * S)], fill=C['quilt'], width=S * 2)
    im.paste(fill, (0, 0), mask)
    d.line([(x * S, y * S) for x, y in tun + [tun[0]]], fill=INK, width=OW, joint='curve')
    poly(d, [(101, 284), (200, 284), (201, 300), (100, 300)], C['belt'])
    poly(d, [(128, 172), (172, 172), (176, 190), (124, 190)], C['tunic'])
    body = done(im)
    # head: neck, profile face, ear, eye, mustache, hair, domed helmet
    im, d = canvas()
    poly(d, [(138, 148), (164, 148), (166, 178), (136, 178)], C['skin_sh'])
    poly(d, [(122, 96), (172, 90), (184, 104), (186, 116), (198, 128), (190, 134), (188, 148), (172, 160), (134, 160), (120, 132)], C['skin'])
    poly(d, [(130, 112), (142, 110), (144, 128), (132, 130)], C['skin_sh'])
    d.ellipse((168 * S, 108 * S, 176 * S, 118 * S), fill=INK)
    d.line([(164 * S, 102 * S), (180 * S, 100 * S)], fill=INK, width=S * 3)
    poly(d, [(170, 138), (196, 136), (200, 146), (186, 143), (174, 150)], C['hair'])
    poly(d, [(114, 128), (120, 96), (132, 92), (128, 132)], C['hair'])
    hat = P.get('headgear', 'helmet')
    if hat == 'bork':  # Janissary felt cap: tall, leaning back, flap falling behind, metal spoon-holder in front
        poly(d, [(70, 168), (60, 120), (84, 40), (108, 28), (118, 60), (96, 140)], C['hat_fold'])
        poly(d, [(112, 96), (106, 44), (120, 10), (150, 6), (174, 18), (186, 96)], C['hat'])
        poly(d, [(110, 96), (110, 26), (150, 12), (150, 96)], C['hat'])
        poly(d, [(156, 56), (176, 52), (182, 94), (160, 96)], C['blade'])
        poly(d, [(104, 84), (194, 84), (196, 100), (102, 100)], C['hat_band'])
    elif hat == 'turban':
        d.ellipse((98 * S, 36 * S, 202 * S, 112 * S), fill=INK); d.ellipse((102 * S, 40 * S, 198 * S, 108 * S), fill=C['hat'])
        for k in range(3):
            d.arc(((104 + k * 6) * S, (44 + k * 14) * S, (196 - k * 4) * S, (100 + k * 6) * S), 190, 350, fill=C['hat_fold'], width=S * 3)
        d.ellipse((132 * S, 22 * S, 168 * S, 58 * S), fill=INK); d.ellipse((135 * S, 25 * S, 165 * S, 55 * S), fill=C['hat_band'])
    else:
        d.chord((106 * S, 40 * S, 196 * S, 128 * S), 180, 360, fill=INK)
        d.chord((110 * S, 44 * S, 192 * S, 124 * S), 180, 360, fill=C['helmet'])
        d.chord((126 * S, 52 * S, 160 * S, 100 * S), 200, 300, fill=C['helmet_hi'])
        poly(d, [(100, 82), (204, 82), (206, 94), (98, 94)], C['helmet'])
    if P.get('beard'):
        poly(d, [(134, 150), (176, 146), (184, 160), (176, 186), (156, 198), (138, 184)], C['hair'])
    head = done(im)
    # arms
    im, d = canvas(); capsule(d, sh, el, 15, C['tunic']); upper = done(im)
    im, d = canvas(); capsule(d, el, (160, 318), 13, C['tunic'])
    d.ellipse((148 * S, 306 * S, 178 * S, 336 * S), fill=INK); d.ellipse((151 * S, 309 * S, 175 * S, 333 * S), fill=C['skin'])
    fore = done(im)
    im, d = canvas()
    poly(d, [(161, 40), (169, 40), (169, 592), (161, 592)], C['spear'])
    poly(d, [(165, 2), (178, 34), (165, 46), (152, 34)], C['blade'])
    spear = done(im)

    def shade(img, k):
        a = np.asarray(img).astype(np.float32); a[..., :3] *= k; return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
    parts = {
        'arm_b': dict(img=shade(upper, .8), pivot=sh, parent='body', z=0, role='arm_b'),
        'forearm_b': dict(img=shade(fore, .8), pivot=el, parent='arm_b', z=0.5, role='forearm_b'),
        'thigh_b': dict(img=shade(thigh, .8), pivot=hip, parent='body', z=1, role='thigh_b'),
        'shin_b': dict(img=shade(shin, .8), pivot=knee, parent='thigh_b', z=1.5, role='shin_b'),
        'thigh_f': dict(img=thigh, pivot=hip, parent='body', z=2, role='thigh_f'),
        'shin_f': dict(img=shin, pivot=knee, parent='thigh_f', z=2.5, role='shin_f'),
        'body': dict(img=body, pivot=hip, parent=None, z=3, role='body'),
        'head': dict(img=head, pivot=(150, 168), parent='body', z=4, role='head'),
        'arm_f': dict(img=upper, pivot=sh, parent='body', z=5, role='arm_f'),
        'forearm_f': dict(img=fore, pivot=el, parent='arm_f', z=5.5, role='forearm_f'),
    }
    if P.get('prop', 'spear') == 'spear':
        parts['spear'] = dict(img=spear, pivot=(165, 322), parent='forearm_f', z=5.2, role='prop')
    if robe:  # long robe hides the thighs; the hem sways with the walk
        for k in ('thigh_f', 'thigh_b'):
            parts[k]['z'] = parts[k]['z'] - 2.5
    return (W, H), parts


VECTORS = {'defender': vector_defender}
