"""v16 figure painter: cv2 rasteriser (about 4x faster), painted volume, better faces, natural stances"""
import re
def patch(p, subs):
    s=open(p,encoding='utf-8').read()
    for a,b in subs: assert s.count(a)==1,(p,a[:90],s.count(a)); s=s.replace(a,b)
    open(p,'w',encoding='utf-8',newline='').write(s)
s=open('rig3.py',encoding='utf-8').read()
i=s.index("        im = Image.new(\"RGBA\", (x1 - x0, y1 - y0), (0, 0, 0, 0)); d = ImageDraw.Draw(im)"); j=s.index("        if floor is not None: cast(pen, im"); 
new='''        im = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); T = lambda P_: np.rint((np.asarray(P_, np.float64)[:, :2] * SS - (x0, y0)) * 8).astype(np.int32)[None]; C4 = lambda c: tuple(int(v) for v in c[:3]) + ((int(c[3]) if len(c) > 3 else 255),)
        for o in ops:
            if o[0] == "p":
                q = T(o[1]); cv2.fillPoly(im, q, C4(o[2]), cv2.LINE_8, 3) if o[2] is not None else None
                if o[3] is not None and o[4] > 0: cv2.polylines(im, q, True, C4(o[3]), max(1, round(o[4] * SS)), cv2.LINE_8, 3)
            elif o[0] == "l": cv2.polylines(im, T(o[1]), False, C4(o[2]), max(1, round(o[3] * SS)), cv2.LINE_8, 3)
            else:
                c = T([o[1]])[0, 0]; rx, ry = o[2] * SS, o[3] * SS
                if o[5] is not None and o[6] > 0: e = o[6] * SS / 2; cv2.ellipse(im, (int(c[0]), int(c[1])), (max(1, int((rx + e) * 8)), max(1, int((ry + e) * 8))), 0, 0, 360, C4(o[5]), -1, cv2.LINE_8, 3); rx, ry = rx - e, ry - e
                if rx > 0.3 and ry > 0.3 and o[4] is not None: cv2.ellipse(im, (int(c[0]), int(c[1])), (max(1, int(rx * 8)), max(1, int(ry * 8))), 0, 0, 360, C4(o[4]), -1, cv2.LINE_8, 3)
        if PAINT[0] and self.h > 70: self.volume(im, x0, y0)
        if contour and self.h > 90:
            kk = min(15, 2 * max(1, int(round(self.h * 0.0032 * SS))) + 1); A = im[..., 3]; e = cv2.dilate(A, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk))); m = (A == 0) & (e > 0); im[m] = OUT + (255,)
        if alpha < 1: im[..., 3] = (im[..., 3] * alpha).astype(np.uint8)
        im = Image.fromarray(im, "RGBA")
'''
s=s[:i]+new+s[j:]
s=s.replace('''        if floor is not None: cast(pen, im, x0, y0, floor[0], floor[1], self.h, alpha)
''','''        if floor is not None: cast(pen, im, x0, y0, floor[0], floor[1], self.h, alpha)
        if MIRROR[0] and floor is not None: mirror(pen, im, x0, y0, floor[0], MIRROR[0])
''')
s=s.rstrip('\n')+'''

    def volume(self, im, x0, y0):
        """v16: the flat ink tones get body: light rolls over the sunny side, the far side sinks, cloth has a brushed grain"""
        hh, ww = im.shape[:2]; z = 4 if self.h > 160 else 2; a = cv2.resize(im[..., 3], (max(2, ww // z), max(2, hh // z)), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; h = self.h * SS / z; lx, ly = float(self.light[0]), -float(self.light[1]); n = max(1e-6, math.hypot(lx, ly)); lx, ly = lx / n, ly / n
        B = cv2.GaussianBlur(a, (0, 0), max(.8, h * .020)); d = h * .022; M_ = lambda k: cv2.warpAffine(B, np.float32([[1, 0, k * lx * d], [0, 1, k * ly * d]]), (B.shape[1], B.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT)
        q = M_(-1) - M_(1); B2 = cv2.GaussianBlur(a, (0, 0), max(1.2, h * .055)); q2 = cv2.warpAffine(B2, np.float32([[1, 0, -lx * d * 2.4], [0, 1, -ly * d * 2.4]]), (B.shape[1], B.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP) - cv2.warpAffine(B2, np.float32([[1, 0, lx * d * 2.4], [0, 1, ly * d * 2.4]]), (B.shape[1], B.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        F = np.clip(1 + .13 * np.clip(q, 0, 1) - .30 * np.clip(-q, 0, 1) + .12 * np.clip(q2, 0, 1) - .22 * np.clip(-q2, 0, 1), .5, 1.4); F = cv2.resize(F, (ww, hh), interpolation=cv2.INTER_LINEAR); G = grain(); ox, oy = int(x0 - self.x * SS) % G.shape[1], int(y0 - self.g * SS) % G.shape[0]; hs, ws = min(hh, G.shape[0]), min(ww, G.shape[1])
        if hh <= G.shape[0] and ww <= G.shape[1]: G = np.roll(np.roll(G, -oy, 0), -ox, 1)[:hh, :ww] if False else np.take(np.take(G, (np.arange(hh) + oy) % G.shape[0], 0), (np.arange(ww) + ox) % G.shape[1], 1); F = F * G
        F8 = np.clip(F * 128, 0, 255).astype(np.uint8); im[..., :3] = cv2.multiply(im[..., :3], cv2.merge([F8, F8, F8]), scale=1 / 128.0)


PAINT = [True]; MIRROR = [None]; _G = []
def grain():
    """brushed cloth grain, 2400 px, fixed"""
    if not _G:
        r = np.random.default_rng(16); n = 2400; a = cv2.GaussianBlur(r.normal(0, 1, (n, n)).astype(np.float32), (0, 0), sigmaX=9, sigmaY=1.6); b = cv2.GaussianBlur(r.normal(0, 1, (n, n)).astype(np.float32), (0, 0), 26); c = cv2.GaussianBlur(r.normal(0, 1, (n, n)).astype(np.float32), (0, 0), 1.3); _G.append((1 + .022 * a / a.std() + .030 * b / b.std() + .012 * c / c.std()).astype(np.float32))
    return _G[0]


def mirror(pen, im, x0, y0, g, k):
    """the figure in the ice or on wet ground: turned over at its feet, dimmed, fading. k = (strength, tint)"""
    a, tint = k; foot = int(g * SS - y0)
    if foot < 8: return
    h = min(foot, int(im.height), 900); c = im.crop((0, max(0, foot - h), im.width, foot)).transpose(Image.FLIP_TOP_BOTTOM); c = c.resize((c.width, max(2, int(c.height * .62))), Image.BILINEAR); q = np.asarray(c).astype(np.float32); f = np.linspace(1, .0, q.shape[0], dtype=np.float32)[:, None] ** 1.3; q[..., :3] = q[..., :3] * .55 + np.array(tint, np.float32) * .45; q[..., 3] *= f * a; q = cv2.GaussianBlur(q, (0, 0), sigmaX=3.2, sigmaY=1.2); r = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8), "RGBA"); by = y0 + foot
    if by < pen.img.height and x0 < pen.img.width: r = r.crop((0, 0, min(r.width, pen.img.width - x0), min(r.height, pen.img.height - by))); pen.img.alpha_composite(r, (x0, by))
'''
s=s.replace('import numpy as np\nfrom PIL','import cv2\nimport numpy as np\nfrom PIL',1).replace('OUT = (52, 36, 30)\n','OUT = (52, 36, 30); cv2.setNumThreads(1)\n',1)
open('rig3.py','w',encoding='utf-8',newline='').write(s)
# crowds: keep the resized stamp
patch('act3.py',[('        if abs(k - 1) > .02: im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR); ax *= k; ay *= k',
'''        if abs(k - 1) > .02:
            q_ = (id(im), round(k, 2)); k = round(k, 2)
            if q_ not in _RS:
                if len(_RS) > 1500: _RS.clear()
                _RS[q_] = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR)
            im = _RS[q_]; ax *= k; ay *= k'''),('_SPR = {}\n','_SPR = {}; _RS = {}\n')])
print('ok')
