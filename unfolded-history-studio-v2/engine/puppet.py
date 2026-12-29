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
        W_, H_ = self.canvas; l_ = r_ = t_ = 0.0
        for p_ in self.parts.values():  # parts drawn outside the rest canvas (long pikes, flags) widen the frame
            ox_, oy_ = p_.get('off', (0, 0)); iw_, ih_ = p_['img'].size
            l_, r_, t_ = max(l_, -ox_), max(r_, ox_ + iw_ - W_), max(t_, -oy_)
        self.margin = (max(l_, r_) / W_, t_ / H_)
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
            if spec.get('despeckle'):  # trim thin strands caught by the cut (fringe threads, rope ends of neighbours)
                import cv2
                k_ = max(2, round(min(W, H) * spec['despeckle']))
                al_ = np.asarray(parts[d['name']]['img'].getchannel('A')); op_ = (al_ > 0).astype(np.uint8)
                ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k_ + 1, 2 * k_ + 1))
                core_ = cv2.dilate(cv2.morphologyEx(op_, cv2.MORPH_OPEN, ker), ker) > 0
                img_ = parts[d['name']]['img'].copy(); img_.putalpha(Image.fromarray(np.where(core_, al_, 0).astype(np.uint8)))
                parts[d['name']]['img'] = img_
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
                if spec.get('despeckle'):  # thin outline strips / crumbs left beside the cuts would stay frozen while limbs move
                    import cv2
                    t_ = max(2, round(min(W, H) * spec['despeckle']))
                    ko = (keep & opaque).astype(np.uint8)
                    near_cut = cv2.dilate(u.astype(np.uint8), np.ones((4 * t_ + 1, 4 * t_ + 1), np.uint8)) > 0
                    opened = cv2.morphologyEx(ko, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * t_ + 1, 2 * t_ + 1))) > 0
                    clean = (ko > 0) & ~((ko > 0) & ~opened & near_cut)
                    n_, lab_, st_, _ = cv2.connectedComponentsWithStats(clean.astype(np.uint8), 8)
                    if n_ > 1:
                        big_ = st_[1:, 4].max()
                        for i_ in range(1, n_):
                            if st_[i_, 4] < big_ * .01: clean[lab_ == i_] = False
                    keep = clean
                m = Image.fromarray((keep * 255).astype(np.uint8))
                for x0, y0, x1, y1 in d.get('exclude', []):
                    a, b = P(x0, y0); e, f = P(x1, y1); ImageDraw.Draw(m).rectangle((a, b, e, f), fill=0)
                part_ = self._part(d, im, m, P)
                if spec.get('underfill'):  # paint plausible cloth/skin behind each joint, so a moving limb uncovers body, not a hole
                    import cv2
                    r_ = max(3, round(W * spec['underfill']))
                    body_ = np.asarray(m) > 0
                    zone = u & opaque & (cv2.dilate(body_.astype(np.uint8), np.ones((2 * r_ + 1, 2 * r_ + 1), np.uint8)) > 0)
                    for x0, y0, x1, y1 in spec.get('underfill_skip', []):  # e.g. keep the gap between the legs open
                        a, b = P(x0, y0); e, f = P(x1, y1); zone[round(b):round(f), round(a):round(e)] = False
                    q_ = 4  # inpaint at 1/4 size from body pixels only (parts and empty background masked out); the fill is soft anyway
                    rgb = np.asarray(im.convert('RGB'))[..., ::-1].copy(); src_ok = (opaque & ~u).astype(np.uint8)
                    small = cv2.resize(rgb, (W // q_, H // q_), interpolation=cv2.INTER_AREA)
                    ok_s = cv2.resize(src_ok, (W // q_, H // q_), interpolation=cv2.INTER_NEAREST)
                    fs = cv2.inpaint(small, ((1 - ok_s) * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA)
                    filled = cv2.resize(fs, (W, H), interpolation=cv2.INTER_CUBIC)[..., ::-1]
                    arr_ = np.zeros((H, W, 4), np.uint8)
                    arr_[zone, :3] = filled[zone]; arr_[zone, 3] = 255
                    # its own static layer under everything: hidden at rest, seen only where a limb swings away
                    parts[d['name'] + '_under'] = dict(part_, img=Image.fromarray(arr_, 'RGBA'), z=-10)
                parts[d['name']] = part_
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
            if a.get('stop') is not None:  # steps die out before 'stop' (s) so the feet settle side by side
                e = min(1.0, max(0.0, (a['stop'] - t) / a.get('settle', .5))); e = e * e * (3 - 2 * e)
                ang = {k_: v_ * e for k_, v_ in ang.items()}; off = (0.0, off[1] * e)
        elif kind in ('idle', 'talk'):
            ph = 2 * math.pi * t * a.get('speed', .5 if kind == 'idle' else 1.1)
            ang.update(body=a.get('sway', 1.2) * math.sin(ph), head=a.get('nod', 2) * math.sin(ph * 1.3),
                       arm_f=a.get('arm', 4) * math.sin(ph * .9), arm_b=-a.get('arm', 4) * math.sin(ph * .9))
            off = (0.0, a.get('bob', .004) * H * (1 + math.sin(ph * 2)) / 2)
        elif kind in ('dig', 'hoe', 'hammer'):
            # tool swing: slow lift, fast strike. Angles: + = visual CCW = forward/up for a right-facing body
            sp = a.get('speed', {'dig': .7, 'hoe': .55, 'hammer': 1.1}[kind])
            u = (t * sp) % 1.0
            e = (u / .65) ** 1.5 if u < .65 else 1 - ((u - .65) / .35) ** .6  # 0 = strike, 1 = lifted
            hi, lo = {'dig': (165, 35), 'hoe': (125, 20), 'hammer': (115, 25)}[kind]
            hi, lo = a.get('hi', hi), a.get('lo', lo)
            arm = lo + (hi - lo) * e
            lean = a.get('lean', {'dig': 16, 'hoe': 14, 'hammer': 8}[kind])
            ang.update(arm_f=arm, arm_b=arm - 12, forearm_f=-25 * (1 - e) + 10 * e, forearm_b=-25 * (1 - e),
                       body=-lean * (1 - e) - 4, head=lean * .5 * (1 - e),
                       thigh_f=14, shin_f=-18 - 8 * (1 - e), thigh_b=-8, shin_b=-10 - 8 * (1 - e))
            off = (0.0, .012 * H * (1 - e))
        elif kind in ('gesture', 'argue', 'point'):
            sp = a.get('speed', 1.0 if kind != 'point' else .5)
            ph = 2 * math.pi * t * sp; k = a.get('amp', 1.0)
            if kind == 'point':
                arm = 92 + 4 * math.sin(ph); fore = 4 * math.sin(ph * 1.3)
            else:  # emphatic beats: arm jabs between chest and above the head
                beat = .5 + .5 * math.sin(ph) * abs(math.sin(ph * .5 + .7))
                arm = 40 + 85 * k * beat; fore = 35 - 45 * beat
            ang.update(arm_f=arm, forearm_f=fore, arm_b=6 * math.sin(ph * .7), forearm_b=10,
                       body=-3 * k * math.sin(ph) - 2, head=-6 * k * math.sin(ph * 1.1 + .4))
            off = (0.0, .004 * H * (1 + math.sin(ph * 2)) / 2)
            if a.get('ramp'):  # raise the arm smoothly from rest instead of snapping into the gesture
                e = min(1.0, t / a['ramp']); e = e * e * (3 - 2 * e)
                for k_ in ('arm_f', 'forearm_f', 'arm_b', 'forearm_b', 'body', 'head'):
                    ang[k_] = ang[k_] * e
        elif kind == 'throw':
            sp = a.get('speed', .45); u = (t * sp + a.get('offset', 0)) % 1.0
            if u < .55:   # wind up (arm back over the shoulder)
                e = u / .55; arm = 60 + 140 * e; lean = 8 * e
            elif u < .7:  # release
                e = (u - .55) / .15; arm = 200 - 170 * e; lean = 8 - 26 * e
            else:         # recover
                e = (u - .7) / .3; arm = 30 + 30 * e; lean = -18 + 18 * e
            ang.update(arm_f=arm, forearm_f=-10, arm_b=-arm * .25, body=lean, head=-lean * .5,
                       thigh_f=16, shin_f=-14, thigh_b=-16, shin_b=-6)
        elif kind == 'cheer':
            ph = 2 * math.pi * t * a.get('speed', 1.6)
            ang.update(arm_f=150 + 20 * math.sin(ph), arm_b=140 - 20 * math.sin(ph), forearm_f=-20, forearm_b=-20,
                       head=8 * math.sin(ph * .5))
            off = (0.0, -.03 * H * max(0, math.sin(ph)))
        elif kind in ('row', 'sit'):
            ph = 2 * math.pi * t * a.get('speed', .6); s = math.sin(ph) if kind == 'row' else 0
            ang.update(thigh_f=85, thigh_b=80, shin_f=-85, shin_b=-80, arm_f=60 + 35 * s, arm_b=55 + 35 * s,
                       forearm_f=20 - 20 * s, forearm_b=20 - 20 * s, body=14 * s, head=-6 * s)
            off = (0.0, .17 * H)
        elif kind in ('gallop', 'trot', 'ride'):
            sp = a.get('speed', {'gallop': 1.6, 'trot': 1.1, 'ride': 1.1}[kind]); ph = 2 * math.pi * t * sp
            g = a.get('amp', 1.0 if kind == 'gallop' else .6)
            for name, o in (('leg_fn', 0), ('leg_ff', .35), ('leg_bn', 2.9), ('leg_bf', 3.3)):
                s = math.sin(ph + o)
                ang[name] = 34 * g * s; ang[name + '2'] = -50 * g * max(0, math.cos(ph + o))
            ang.update(neck=5 * g * math.sin(ph + 1), tail=10 * math.sin(ph * .5), torso=-4 * g * math.sin(ph),
                       thigh_f=58, shin_f=-78, thigh_b=58, shin_b=-78, arm_f=45, forearm_f=40, arm_b=40, forearm_b=40,
                       body=2 * g * math.sin(ph), head=3 * math.sin(ph))
            off = (0.0, .02 * g * H * abs(math.sin(ph)))
        if kind not in ('walk', 'march', 'idle', 'talk') and 'body' in ang:  # legs stay planted when the torso leans
            for k_ in ('thigh_f', 'thigh_b'):
                ang[k_] = ang.get(k_, 0.0) - ang['body']
        ang['flag'] = a.get('flutter', 5) * math.sin(2 * math.pi * t * .7) + 2 * math.sin(2 * math.pi * t * 1.9)
        if kind in ('gallop', 'trot', 'ride') or 'wheel' in a:
            ang['wheel'] = -360 * t * a.get('wheel', .45)
        if kind == 'row' or 'oar' in a or kind == 'sail':
            ph = 2 * math.pi * t * a.get('speed', .6)
            ang['oar'] = a.get('oar', 22) * math.sin(ph); ang['oar2'] = -a.get('oar', 22) * .35 * math.cos(ph)
            ang['hull'] = a.get('rock', 1.2) * math.sin(ph * .37)
            off = (0.0, .006 * H * math.sin(ph * .5)) if kind != 'row' or self.spec.get('vector') == 'ship' else off
        return ang, off

    def frame(self, t, height_px, local=None, cue='X'):
        """Composite the puppet at time t, scaled so the rest canvas is height_px tall."""
        W, H = self.canvas; s = height_px / H
        pad = max(.35, self.margin[0] + .12); top = max(.1, self.margin[1] + .06)
        cw, ch = round(W * s * (1 + 2 * pad)), round(height_px * (1 + top))
        base = _mat(s, 0, W * s * pad, 0, s, height_px * top)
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
            if p.get('off'):
                m = m @ _mat(1, 0, p['off'][0], 0, 1, p['off'][1])
            inv = np.linalg.inv(m); img = p['img']
            if p.get('faces'):
                img = img.copy()
                for f in p['faces']:
                    f.draw(img, t if local is None else local, cue)
            layer = img.transform((cw, ch), Image.Transform.AFFINE, tuple(inv[:2].reshape(-1)),
                                       resample=Image.Resampling.BICUBIC)
            out.alpha_composite(layer)
        # report where the feet are so layers stand on their ground line
        self.foot_offset = 0
        return out


# ---- vector characters ------------------------------------------------------------
INK = (43, 33, 28, 255)


def _poly(d, pts, fill, w=5):
    d.polygon(pts, fill=fill); d.line(pts + [pts[0]], fill=INK, width=w, joint='curve')


def _hex(c):
    c = c.lstrip('#'); c = ''.join(ch * 2 for ch in c) if len(c) == 3 else c; return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def vector_defender(pal):
    """Original flat-vector wall guard, side view facing right. Canvas 300x600 (drawn 2x, downsampled)."""
    P = {'skin': '#e8b48a', 'skin_sh': '#c98f6a', 'tunic': '#cfae80', 'quilt': '#a3825a', 'trousers': '#6f5d3c',
         'boot': '#6a4a2f', 'helmet': '#8b8780', 'helmet_hi': '#b3afa8', 'hair': '#3b2a20', 'spear': '#6d4c2f',
         'blade': '#c3c6ca', 'belt': '#5b3b25', 'hat': '#f1ece0', 'hat_fold': '#d9d2c2', 'hat_band': '#b0402f',
         'bronze': '#b8893c', 'bronze_hi': '#e0bd6e', 'plume': '#7a1f1a', 'plume2': '#2b2321', 'shield': '#9c2a22',
         'steel': '#9aa1a8', 'steel_hi': '#d4d9de', 'felt': '#2e2a2a', 'cloth': '#e9e0cc', 'ruff_col': '#f6f2e8', 'apron_col': '#efe6d0',
         'stock': '#7a4f2c', 'barrel': '#4a4a4e', 'flag': '#f3eee2', 'flag_cross': '#b3262b', 'sack': '#cdb58a', 'bread': '#c98a45',
         'basket': '#a07840', 'jug': '#b5653c', 'book': '#6b2b24'}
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
    if P.get('footwear') == 'caligae':  # bare shin + open sandal straps
        poly(d, [(132, 560), (168, 560), (172, 574), (204, 578), (206, 590), (128, 590)], C['skin'])
        for yy_ in (566, 576, 586):
            d.line([(130 * S, yy_ * S), (200 * S, yy_ * S)], fill=C['boot'], width=S * 4)
        poly(d, [(126, 586), (210, 586), (210, 594), (126, 594)], C['boot'])
    else:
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
    if P.get('armor'):  # steel breastplate + tassets
        poly(d, [(98, 300), (202, 300), (208, 350), (94, 350)], C['steel'])
        d.line([(96 * S, 324 * S), (206 * S, 324 * S)], fill=INK, width=S * 2)
        poly(d, [(106, 186), (194, 186), (206, 246), (198, 300), (102, 300), (96, 246)], C['steel'])
        d.line([(168 * S, 196 * S), (188 * S, 250 * S), (180 * S, 292 * S)], fill=C['steel_hi'], width=S * 5)
    if P.get('apron'):
        poly(d, [(112, 296), (196, 296), (204, 462), (120, 462)], C['apron_col'])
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
    if hat == 'none':  # bare head: thick hair
        d.chord((112 * S, 58 * S, 192 * S, 132 * S), 170, 360, fill=INK)
        d.chord((115 * S, 61 * S, 189 * S, 129 * S), 170, 360, fill=C['hair'])
    elif hat == 'montefortino':  # Roman republican bronze helmet with knob, neck guard, cheek piece, plume
        d.chord((106 * S, 40 * S, 196 * S, 132 * S), 180, 360, fill=INK)
        d.chord((110 * S, 44 * S, 192 * S, 128 * S), 180, 360, fill=C['bronze'])
        d.chord((124 * S, 54 * S, 158 * S, 104 * S), 200, 300, fill=C['bronze_hi'])
        poly(d, [(98, 84), (112, 84), (112, 96), (92, 100)], C['bronze'])          # neck guard (back = left)
        poly(d, [(150, 86), (172, 86), (170, 128), (154, 132)], C['bronze'])       # cheek piece
        poly(d, [(146, 26), (156, 26), (156, 44), (146, 44)], C['bronze'])         # knob
        for k_, col in ((0, C['plume']), (1, C['plume2']), (2, C['plume'])):
            poly(d, [(148 + k_ * 3, 30), (112 + k_ * 10, -2 + k_ * 3), (108 + k_ * 12, 10 + k_ * 3), (146 + k_ * 3, 40)], col)
    elif hat == 'bork':  # Janissary felt cap: tall, leaning back, flap falling behind, metal spoon-holder in front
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
    elif hat == 'morion':  # 16th-century Spanish morion: high comb, brim swept up to points front and back
        poly(d, [(84, 70), (104, 94), (150, 100), (198, 94), (218, 68), (200, 80), (150, 88), (102, 82)], C['steel'])
        d.chord((112 * S, 46 * S, 190 * S, 118 * S), 180, 360, fill=INK)
        d.chord((116 * S, 50 * S, 186 * S, 114 * S), 180, 360, fill=C['steel'])
        poly(d, [(122, 64), (132, 26), (151, 14), (170, 26), (180, 64)], C['steel'])
        d.line([(138 * S, 30 * S), (128 * S, 62 * S)], fill=C['steel_hi'], width=S * 4)
        d.chord((126 * S, 56 * S, 156 * S, 96 * S), 200, 290, fill=C['steel_hi'])
    elif hat == 'felt':  # wide-brimmed felt hat with a plume
        poly(d, [(124, 70), (92, 40), (74, 58), (84, 72), (118, 80)], C['plume'])
        poly(d, [(120, 92), (124, 52), (150, 42), (178, 50), (184, 92)], C['felt'])
        poly(d, [(122, 80), (184, 80), (184, 90), (122, 90)], C['hat_band'])
        d.ellipse((86 * S, 84 * S, 216 * S, 104 * S), fill=INK); d.ellipse((90 * S, 87 * S, 212 * S, 101 * S), fill=C['felt'])
    elif hat == 'cap':  # soft beret
        d.ellipse((104 * S, 52 * S, 196 * S, 100 * S), fill=INK); d.ellipse((108 * S, 56 * S, 192 * S, 96 * S), fill=C['felt'])
        poly(d, [(112, 84), (190, 84), (190, 96), (112, 96)], C['felt'])
    elif hat == 'kerchief':  # woman's head cloth tied at the nape
        poly(d, [(110, 140), (106, 84), (126, 58), (166, 54), (190, 78), (190, 100), (160, 92), (132, 98), (128, 144)], C['cloth'])
        poly(d, [(110, 126), (86, 160), (100, 166), (120, 132)], C['cloth'])
        d.line([(126 * S, 98 * S), (160 * S, 92 * S)], fill=INK, width=S * 3)
    else:
        d.chord((106 * S, 40 * S, 196 * S, 128 * S), 180, 360, fill=INK)
        d.chord((110 * S, 44 * S, 192 * S, 124 * S), 180, 360, fill=C['helmet'])
        d.chord((126 * S, 52 * S, 160 * S, 100 * S), 200, 300, fill=C['helmet_hi'])
        poly(d, [(100, 82), (204, 82), (206, 94), (98, 94)], C['helmet'])
    if P.get('beard'):
        poly(d, [(134, 150), (176, 146), (184, 160), (176, 186), (156, 198), (138, 184)], C['hair'])
    if P.get('ruff'):  # starched white collar
        d.ellipse((118 * S, 160 * S, 190 * S, 192 * S), fill=INK); d.ellipse((121 * S, 163 * S, 187 * S, 189 * S), fill=C['ruff_col'])
        for k_ in range(7):
            d.arc(((124 + k_ * 9) * S, 164 * S, (136 + k_ * 9) * S, 188 * S), 0, 360, fill=(170, 160, 140, 255), width=S * 2)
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
    if P.get('prop') == 'caetra':  # small round Iberian shield + spear
        im, d = canvas()
        d.ellipse((128 * S, 262 * S, 204 * S, 338 * S), fill=INK); d.ellipse((132 * S, 266 * S, 200 * S, 334 * S), fill=C['shield'])
        d.ellipse((152 * S, 286 * S, 180 * S, 314 * S), fill=INK); d.ellipse((155 * S, 289 * S, 177 * S, 311 * S), fill=C['bronze'])
        parts['shield'] = dict(img=done(im), pivot=(165, 322), parent='forearm_f', z=7, role='prop')
    if P.get('prop') == 'scutum':
        im, d = canvas()  # tall curved shield on the near (left) arm, pilum in the far hand
        sh_ = [(126, 196), (214, 196), (222, 300), (214, 418), (126, 418), (118, 300)]
        poly(d, sh_, C['shield'])
        inner = [(136, 208), (204, 208), (210, 300), (204, 406), (136, 406), (130, 300)]
        d.line([(x * S, y * S) for x, y in inner + [inner[0]]], fill=C['bronze'], width=S * 4)
        for (a_, b_) in (((170, 214), (170, 280)), ((170, 324), (170, 400))):
            d.line([(a_[0] * S, a_[1] * S), (b_[0] * S, b_[1] * S)], fill=C['bronze'], width=S * 5)
        d.ellipse((150 * S, 280 * S, 190 * S, 320 * S), fill=INK); d.ellipse((153 * S, 283 * S, 187 * S, 317 * S), fill=C['bronze'])
        for k_ in (-1, 1):  # wings decoration
            d.line([((170 + 12 * k_) * S, 300 * S), ((170 + 34 * k_) * S, 270 * S), ((170 + 36 * k_) * S, 240 * S)], fill=C['bronze_hi'], width=S * 3)
        shield = done(im)
        im, d = canvas()
        poly(d, [(163, 150), (168, 150), (168, 590), (163, 590)], C['spear'])
        poly(d, [(164, 60), (167, 60), (167, 152), (164, 152)], C['blade'])
        poly(d, [(165, 36), (171, 62), (160, 62)], C['blade'])
        pilum = done(im)
        parts['shield'] = dict(img=shield, pivot=(165, 322), parent='forearm_f', z=7, role='prop')
        parts['pilum'] = dict(img=pilum, pivot=(165, 322), parent='forearm_b', z=0.7, role='prop')
    if P.get('prop', 'spear') == 'spear':
        parts['spear'] = dict(img=spear, pivot=(165, 322), parent='forearm_f', z=5.2, role='prop')
    tool = P.get('prop')
    if tool in ('pick', 'hoe', 'hammer', 'shovel', 'sword', 'scroll', 'torch'):
        im, d = canvas(); wood, metal = C['spear'], C['blade']
        if tool in ('pick', 'hoe', 'shovel'):  # long shaft held at its end, running down past the hand
            poly(d, [(158, 300), (166, 300), (172, 486), (164, 486)], wood)
        if tool == 'pick':   # dolabra: axe blade forward, pick point back
            poly(d, [(168, 478), (214, 470), (222, 500), (170, 494)], metal)
            poly(d, [(166, 478), (122, 486), (166, 494)], metal)
        elif tool == 'hoe':  # blade pointing back toward the worker so a swing bites the ground
            poly(d, [(170, 474), (176, 498), (124, 512), (120, 492)], metal)
        elif tool == 'shovel':
            poly(d, [(152, 482), (186, 482), (184, 530), (168, 544), (154, 530)], metal)
        elif tool == 'hammer':
            poly(d, [(158, 300), (166, 300), (168, 410), (160, 410)], wood)
            poly(d, [(138, 404), (190, 404), (190, 434), (138, 434)], metal)
        elif tool == 'sword':  # gladius
            poly(d, [(150, 316), (180, 316), (180, 326), (150, 326)], C['bronze'])
            poly(d, [(159, 326), (171, 326), (172, 430), (165, 446), (158, 430)], metal)
        elif tool == 'scroll':
            poly(d, [(146, 306), (186, 306), (186, 336), (146, 336)], (236, 222, 186, 255))
            d.line([(146 * S, 321 * S), (186 * S, 321 * S)], fill=INK, width=S * 2)
        elif tool == 'torch':
            poly(d, [(158, 300), (166, 300), (166, 200), (158, 200)], wood)
            poly(d, [(150, 206), (174, 206), (170, 170), (162, 150), (154, 170)], (255, 140, 40, 255))
        parts['tool'] = dict(img=done(im), pivot=(162, 318), parent='forearm_f', z=5.8, role='prop')
    def big(x0, y0, x1, y1):  # canvas reaching outside the 300x600 rest box (offset part)
        im = Image.new('RGBA', ((x1 - x0) * S, (y1 - y0) * S)); dd = ImageDraw.Draw(im)
        def pl(pts, fill, w=OW):
            q = [((x - x0) * S, (y - y0) * S) for x, y in pts]; dd.polygon(q, fill=fill); dd.line(q + [q[0]], fill=INK, width=w, joint='curve')
        def ln(a, b, col, wd):
            dd.line([((a[0] - x0) * S, (a[1] - y0) * S), ((b[0] - x0) * S, (b[1] - y0) * S)], fill=col, width=round(wd * S))
        return im, pl, ln, (x0, y0)

    def shrink(im):
        return im.resize((im.width // S, im.height // S), Image.Resampling.LANCZOS)
    if tool == 'pike':  # 5 m pike, shouldered and sloping back
        hx, hy = 165, 322; ux, uy = -math.sin(math.radians(22)), -math.cos(math.radians(22)); L_ = P.get('pike_len', 1250)
        tip = (hx + ux * L_, hy + uy * L_); butt = (hx - ux * 130, hy - uy * 130)
        im, pl, ln, o = big(int(tip[0]) - 40, int(tip[1]) - 50, 260, 480)
        ln(butt, tip, INK, 11); ln(butt, tip, C['spear'], 6)
        nx, ny = -uy, ux
        pl([(tip[0] + ux * 40, tip[1] + uy * 40), (tip[0] + nx * 9, tip[1] + ny * 9), (tip[0] - ux * 14, tip[1] - uy * 14), (tip[0] - nx * 9, tip[1] - ny * 9)], C['blade'], 4)
        parts['tool'] = dict(img=shrink(im), pivot=(hx, hy), parent='forearm_f', z=5.8, role='prop', off=o)
    elif tool == 'musket':  # arquebus / musket on the shoulder, muzzle up and back
        hx, hy = 165, 322; ux, uy = -.22, -.975; L_ = 440
        muz = (hx + ux * L_, hy + uy * L_)
        im, pl, ln, o = big(int(muz[0]) - 30, int(muz[1]) - 30, 240, 400)
        pl([(hx + 22, hy + 40), (hx - 10, hy + 44), (hx - 14, hy - 10), (hx + ux * 150 - 6, hy + uy * 150), (hx + ux * 150 + 6, hy + uy * 150), (hx + 12, hy - 10)], C['stock'])
        ln((hx + ux * 40, hy + uy * 40), muz, INK, 10); ln((hx + ux * 40, hy + uy * 40), muz, C['barrel'], 6)
        parts['tool'] = dict(img=shrink(im), pivot=(hx, hy), parent='forearm_f', z=5.8, role='prop', off=o)
    elif tool == 'flag':  # Cross of Burgundy standard: pole + fluttering cloth
        im, pl, ln, o = big(130, -330, 200, 470)
        ln((165, 450), (165, -320), INK, 10); ln((165, 450), (165, -320), C['spear'], 6)
        dd = ImageDraw.Draw(im); dd.ellipse(((157 - 130) * S, (-334 + 330) * S, (173 - 130) * S, (-318 + 330) * S), fill=C['bronze'])
        parts['tool'] = dict(img=shrink(im), pivot=(165, 322), parent='forearm_f', z=5.8, role='prop', off=o)
        im, pl, ln, o = big(-170, -320, 170, -60)
        pl([(162, -312), (-150, -300), (-160, -190), (-150, -78), (162, -90)], C['flag'])
        for (a_, b_) in (((150, -302), (-140, -92)), ((150, -100), (-140, -290))):  # ragged saltire
            ln(a_, b_, C['flag_cross'], 26)
            for k_ in range(1, 6):
                cx_, cy_ = a_[0] + (b_[0] - a_[0]) * k_ / 6, a_[1] + (b_[1] - a_[1]) * k_ / 6
                dd = ImageDraw.Draw(im); r_ = 17
                dd.ellipse(((cx_ - r_ + 170) * S, (cy_ - r_ + 320) * S, (cx_ + r_ + 170) * S, (cy_ + r_ + 320) * S), fill=C['flag_cross'])
        parts['flag'] = dict(img=shrink(im), pivot=(165, -300), parent='tool', z=5.7, role='flag', off=o)
    elif tool == 'sack':  # sack carried on the shoulder
        im, d = canvas(); d.ellipse((150 * S, 150 * S, 250 * S, 250 * S), fill=INK); d.ellipse((154 * S, 154 * S, 246 * S, 246 * S), fill=C['sack'])
        d.line([(170 * S, 160 * S), (190 * S, 240 * S)], fill=(150, 120, 80, 255), width=S * 3)
        parts['tool'] = dict(img=done(im), pivot=(162, 318), parent='forearm_f', z=5.8, role='prop')
    elif tool in ('bread', 'basket', 'jug', 'book'):
        im, d = canvas()
        if tool == 'bread':
            d.ellipse((140 * S, 300 * S, 206 * S, 340 * S), fill=INK); d.ellipse((143 * S, 303 * S, 203 * S, 337 * S), fill=C['bread'])
            for k_ in range(3):
                d.line([((156 + k_ * 14) * S, 310 * S), ((164 + k_ * 14) * S, 330 * S)], fill=(150, 90, 40, 255), width=S * 3)
        elif tool == 'basket':
            d.arc((140 * S, 300 * S, 196 * S, 370 * S), 180, 360, fill=INK, width=S * 5)
            poly(d, [(132, 336), (204, 336), (196, 384), (140, 384)], C['basket'])
            for k_ in range(3):
                d.ellipse(((140 + k_ * 20) * S, 322 * S, (162 + k_ * 20) * S, 342 * S), fill=C['bread'])
        elif tool == 'jug':
            poly(d, [(150, 318), (180, 318), (192, 350), (182, 384), (148, 384), (138, 350)], C['jug'])
        else:
            poly(d, [(140, 296), (206, 296), (206, 344), (140, 344)], C['book'])
            poly(d, [(146, 300), (200, 300), (200, 306), (146, 306)], (240, 230, 200, 255))
        parts['tool'] = dict(img=done(im), pivot=(162, 318), parent='forearm_f', z=5.8, role='prop')
    if robe:  # long robe hides the thighs; the hem sways with the walk
        for k in ('thigh_f', 'thigh_b'):
            parts[k]['z'] = parts[k]['z'] - 2.5
    return (W, H), parts


def _canvas_parts(parts, size, scale, off):
    """Re-seat a puppet's parts onto a bigger canvas (scale + offset) so they can ride on another rig."""
    out = {}
    for n, p in parts.items():
        im = p['img']; w, h = im.size
        c = Image.new('RGBA', size); c.alpha_composite(im.resize((round(w * scale), round(h * scale)), Image.Resampling.LANCZOS), (round(off[0]), round(off[1])))
        px, py = p['pivot']
        out[n] = dict(p, img=c, pivot=(px * scale + off[0], py * scale + off[1]))
    return out


def vector_horse(pal):
    """Side-view horse facing right (canvas 700x600) with an optional rider ("rider": defender palette or null)."""
    P = {'coat': '#8a5a36', 'coat_sh': '#6c4428', 'mane': '#2e2018', 'hoof': '#3a2c22', 'saddle': '#7a2a20', 'blanket': '#c8a24a'}
    P.update({k: v for k, v in pal.items() if k != 'rider'}); Cc = {k: _hex(v) for k, v in P.items() if isinstance(v, str) and v.startswith('#')}
    S = 2; W, H = 700, 600

    def canvas():
        im = Image.new('RGBA', (W * S, H * S)); return im, ImageDraw.Draw(im)

    def done(im):
        return im.resize((W, H), Image.Resampling.LANCZOS)

    def poly(d, pts, fill):
        q = [(x * S, y * S) for x, y in pts]; d.polygon(q, fill=fill); d.line(q + [q[0]], fill=INK, width=4 * S, joint='curve')

    def capsule(d, a, b, r, fill):
        a = (a[0] * S, a[1] * S); b = (b[0] * S, b[1] * S); r *= S
        for col, rr in ((INK, r + 2 * S), (fill, r - 2 * S)):
            d.line([a, b], fill=col, width=round(rr * 2))
            for x, y in (a, b):
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)

    def shade(img, k):
        a = np.asarray(img).astype(np.float32); a[..., :3] *= k; return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
    parts = {}
    im, d = canvas()  # barrel + chest + rump
    d.ellipse((176 * S, 226 * S, 492 * S, 372 * S), fill=INK); d.ellipse((180 * S, 230 * S, 488 * S, 368 * S), fill=Cc['coat'])
    d.ellipse((190 * S, 300 * S, 470 * S, 366 * S), fill=Cc['coat_sh'])
    poly(d, [(268, 226), (372, 226), (380, 300), (262, 300)], Cc['blanket'])
    if pal.get('pack'):  # pack mule: two bundles and a barrel instead of a saddle
        d.ellipse((240 * S, 170 * S, 330 * S, 250 * S), fill=INK); d.ellipse((244 * S, 174 * S, 326 * S, 246 * S), fill=_hex('#cdb58a'))
        d.ellipse((310 * S, 160 * S, 400 * S, 248 * S), fill=INK); d.ellipse((314 * S, 164 * S, 396 * S, 244 * S), fill=_hex('#b89a6a'))
        d.line([(250 * S, 210 * S), (390 * S, 206 * S)], fill=INK, width=S * 4)
    else:
        poly(d, [(282, 220), (360, 220), (366, 244), (276, 244)], Cc['saddle'])
    parts['barrel'] = dict(img=done(im), pivot=(330, 300), parent=None, z=3, role='horse')
    im, d = canvas()  # neck + head
    poly(d, [(420, 300), (470, 232), (520, 160), (556, 132), (590, 150), (636, 206), (626, 226), (586, 212), (556, 214), (500, 310)], Cc['coat'])
    poly(d, [(458, 244), (500, 180), (540, 140), (530, 128), (486, 160), (448, 226)], Cc['mane'])
    d.ellipse((574 * S, 160 * S, 586 * S, 172 * S), fill=INK)
    poly(d, [(548, 128), (556, 104), (566, 130)], Cc['coat'])
    d.line([(600 * S, 196 * S), (380 * S, 236 * S)], fill=INK, width=S * 3)  # rein
    parts['neck'] = dict(img=done(im), pivot=(470, 290), parent='barrel', z=3.5, role='neck')
    im, d = canvas()
    poly(d, [(190, 250), (150, 300), (138, 380), (160, 386), (176, 320), (200, 268)], Cc['mane'])
    parts['tail'] = dict(img=done(im), pivot=(192, 256), parent='barrel', z=2.8, role='tail')
    for side, k, z in (('f', .72, 1), ('n', 1.0, 4)):  # far legs darker, behind the barrel
        for end, (hx, hy) in (('f', (440, 330)), ('b', (226, 330))):
            im, d = canvas(); capsule(d, (hx, hy), (hx + (6 if end == 'f' else -6), hy + 110), 22 if end == 'b' else 18, Cc['coat']); up = done(im)
            im, d = canvas(); kx, ky = hx + (6 if end == 'f' else -6), hy + 110
            capsule(d, (kx, ky), (kx, ky + 104), 11, Cc['coat']); poly(d, [(kx - 14, ky + 100), (kx + 16, ky + 100), (kx + 18, ky + 122), (kx - 14, ky + 122)], Cc['hoof'])
            lo = done(im)
            nm = f'leg_{end}{side}'
            parts[nm] = dict(img=shade(up, k), pivot=(hx, hy), parent='barrel', z=z + (0 if side == 'f' else .1), role=nm)
            parts[nm + '2'] = dict(img=shade(lo, k), pivot=(kx, ky), parent=nm, z=z + .05, role=nm + '2')
    if pal.get('rider', {}) is not None:
        (_, _), rp = vector_defender(dict(pal.get('rider', {}), prop=pal.get('rider', {}).get('prop', 'none')))
        sc = .62; off = (318 - 150 * sc, 246 - 352 * sc)
        rp = _canvas_parts(rp, (W, H), sc, off)
        for n, p in rp.items():
            p['z'] = 3.2 + p['z'] / 10 if n not in ('thigh_b', 'shin_b', 'arm_b', 'forearm_b') else 2.5 + p['z'] / 10
            if p['parent'] is None:
                p['parent'] = 'barrel'; p['role'] = 'torso'
        rp['body']['role'] = 'torso'
        parts.update({('r_' + n if n in parts else n): p for n, p in rp.items()})
    return (W, H), parts


def vector_ship(pal):
    """Side-view oared galley facing right (canvas 1000x520): hull, mast + sail, a row of oars and rower heads."""
    P = {'hull': '#6b4a30', 'hull_hi': '#8a6440', 'sail': '#e9dcc0', 'sail_band': '#a8322b', 'oar': '#7a5a3a', 'skin': '#e0aa80', 'helmet': '#b8893c',
         'eye': '#e9dcc0'}
    P.update(pal); Cc = {k: _hex(v) for k, v in P.items() if isinstance(v, str) and v.startswith('#')}
    S = 2; W, H = 1000, 520; n_oars = int(pal.get('oars', 9))

    def canvas():
        im = Image.new('RGBA', (W * S, H * S)); return im, ImageDraw.Draw(im)

    def done(im):
        return im.resize((W, H), Image.Resampling.LANCZOS)

    def poly(d, pts, fill):
        q = [(x * S, y * S) for x, y in pts]; d.polygon(q, fill=fill); d.line(q + [q[0]], fill=INK, width=4 * S, joint='curve')
    parts = {}
    im, d = canvas()
    d.line([(500 * S, 380 * S), (500 * S, 40 * S)], fill=INK, width=14 * S); d.line([(500 * S, 380 * S), (500 * S, 40 * S)], fill=Cc['oar'], width=8 * S)
    poly(d, [(360, 70), (640, 70), (660, 300), (340, 300)], Cc['sail'])
    for yy in (130, 200):
        poly(d, [(352, yy), (650, yy), (652, yy + 26), (350, yy + 26)], Cc['sail_band'])
    parts['sail'] = dict(img=done(im), pivot=(500, 380), parent='hull', z=1, role='sail')
    im, d = canvas()
    for i in range(int(pal.get('crew', 7))):  # helmeted soldiers on deck
        x = 300 + i * 62; poly(d, [(x - 14, 360), (x + 14, 360), (x + 12, 330), (x - 12, 330)], Cc['skin'])
        d.chord(((x - 18) * S, 308 * S, (x + 18) * S, 344 * S), 180, 360, fill=INK); d.chord(((x - 15) * S, 311 * S, (x + 15) * S, 341 * S), 180, 360, fill=Cc['helmet'])
        poly(d, [(x - 22, 352), (x + 22, 352), (x + 22, 392), (x - 22, 392)], (156, 42, 34, 255))
    parts['crew'] = dict(img=done(im), pivot=(500, 400), parent='hull', z=2, role='crew')
    im, d = canvas()
    hull = [(90, 360), (900, 360), (960, 330), (940, 380), (990, 410), (900, 440), (160, 440), (80, 380), (40, 300), (70, 300)]
    poly(d, hull, Cc['hull'])
    poly(d, [(120, 368), (900, 368), (905, 384), (115, 384)], Cc['hull_hi'])
    d.ellipse((880 * S, 384 * S, 904 * S, 404 * S), fill=INK); d.ellipse((884 * S, 387 * S, 900 * S, 401 * S), fill=Cc['eye'])
    for i in range(n_oars):
        x = 200 + i * (640 / max(1, n_oars - 1)); d.ellipse(((x - 7) * S, 404 * S, (x + 7) * S, 418 * S), fill=INK)
    parts['hull'] = dict(img=done(im), pivot=(500, 420), parent=None, z=3, role='hull')
    for i in range(n_oars):
        x = 200 + i * (640 / max(1, n_oars - 1))
        im, d = canvas()
        d.line([(x * S, 411 * S), ((x - 60) * S, 515 * S)], fill=INK, width=9 * S); d.line([(x * S, 411 * S), ((x - 60) * S, 515 * S)], fill=Cc['oar'], width=5 * S)
        poly(d, [(x - 52, 492), (x - 44, 498), (x - 66, 519), (x - 74, 512)], Cc['oar'])
        parts[f'oar{i}'] = dict(img=done(im), pivot=(x, 411), parent='hull', z=4, role='oar')
    return (W, H), parts


def vector_cart(pal):
    """Two-wheeled supply cart pulled by a mule, facing right (canvas 1250x600). Wheels turn with trot/gallop."""
    W, H, S = 1250, 600, 2
    _, mp = vector_horse({'coat': pal.get('coat', '#7a6656'), 'coat_sh': pal.get('coat_sh', '#5e4e40'), 'mane': '#2e2620', 'rider': None})
    sc = .8; mp = _canvas_parts(mp, (W, H), sc, (560, H - 590 * sc))
    Cc = {k: _hex(v) for k, v in dict({'wood': '#8a6440', 'wood_dk': '#5e4228', 'load': '#cdb58a', 'load2': '#b89a6a', 'cover': '#e6dcc4'}, **{k: v for k, v in pal.items() if isinstance(v, str) and v.startswith('#')}).items()}

    def canvas():
        im = Image.new('RGBA', (W * S, H * S)); return im, ImageDraw.Draw(im)

    def done(im):
        return im.resize((W, H), Image.Resampling.LANCZOS)

    def poly(d, pts, fill):
        q = [(x * S, y * S) for x, y in pts]; d.polygon(q, fill=fill); d.line(q + [q[0]], fill=INK, width=4 * S, joint='curve')
    im, d = canvas()
    if pal.get('covered'):
        d.chord((70 * S, 170 * S, 560 * S, 470 * S), 180, 360, fill=INK); d.chord((76 * S, 176 * S, 554 * S, 464 * S), 180, 360, fill=Cc['cover'])
        for x in (180, 320, 450):
            d.line([(x * S, 180 * S), (x * S, 320 * S)], fill=(190, 178, 150, 255), width=S * 4)
    else:
        for i, (x, y, r) in enumerate(((150, 300, 60), (250, 290, 66), (360, 296, 62), (460, 304, 54), (210, 240, 50), (330, 236, 52))):
            d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=INK)
            d.ellipse(((x - r + 4) * S, (y - r + 4) * S, (x + r - 4) * S, (y + r - 4) * S), fill=Cc['load'] if i % 2 else Cc['load2'])
    poly(d, [(60, 320), (560, 320), (570, 410), (70, 410)], Cc['wood'])
    for x in range(90, 560, 70):
        d.line([(x * S, 324 * S), (x * S, 406 * S)], fill=Cc['wood_dk'], width=S * 3)
    poly(d, [(540, 360), (900, 352), (900, 366), (540, 378)], Cc['wood_dk'])  # shafts to the mule
    parts = {'cart': dict(img=done(im), pivot=(330, 470), parent=None, z=2.0, role='cart')}
    im, d = canvas(); cx, cy, r = 320, 480, 112
    d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill=INK)
    d.ellipse(((cx - r + 12) * S, (cy - r + 12) * S, (cx + r - 12) * S, (cy + r - 12) * S), fill=(0, 0, 0, 0))
    d.ellipse(((cx - r + 5) * S, (cy - r + 5) * S, (cx + r - 5) * S, (cy + r - 5) * S), outline=Cc['wood'], width=10 * S)
    for k in range(8):
        a = math.pi * k / 4; d.line([(cx * S, cy * S), ((cx + math.cos(a) * (r - 10)) * S, (cy + math.sin(a) * (r - 10)) * S)], fill=Cc['wood_dk'], width=S * 7)
    d.ellipse(((cx - 18) * S, (cy - 18) * S, (cx + 18) * S, (cy + 18) * S), fill=INK)
    parts['wheel'] = dict(img=done(im), pivot=(cx, cy), parent='cart', z=4.5, role='wheel')
    for n, p in mp.items():
        parts['m_' + n] = dict(p, parent=('m_' + p['parent']) if p['parent'] else None)
    return (W, H), parts


VECTORS = {'defender': vector_defender, 'horse': vector_horse, 'ship': vector_ship, 'cart': vector_cart}
