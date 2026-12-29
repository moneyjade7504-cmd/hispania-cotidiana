def sub(p, L):
    s = open(p, encoding='utf-8').read()
    for a, b in L: assert s.count(a) == 1, (p, a[:100], s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='').write(s)
sub('castilla.py',[('''def comp(img, pen):
    out = img.convert("RGBA"); out.alpha_composite(pen.result()); return out.convert("RGB")
''','''def comp(img, pen):
    """supersampled layer over the picture: 2x2 average of premultiplied colour, only where something was drawn (v16)"""
    if pen.img.width != img.width * 2 or pen.img.height != img.height * 2: out = img.convert("RGBA"); out.alpha_composite(pen.result()); return out.convert("RGB")
    bb = pen.img.getchannel("A").reduce(8).getbbox()
    if bb is None: return img.convert("RGB")
    import cv2
    x0, y0, x1, y1 = max(0, bb[0] * 8 - 8), max(0, bb[1] * 8 - 8), min(pen.img.width, bb[2] * 8 + 8), min(pen.img.height, bb[3] * 8 + 8); q = np.asarray(pen.img.crop((x0, y0, x1, y1))); a = q[..., 3]; A3 = cv2.merge([a, a, a]); P = cv2.multiply(q[..., :3], A3, scale=1 / 255.0); sz = ((x1 - x0) // 2, (y1 - y0) // 2); P = cv2.resize(P, sz, interpolation=cv2.INTER_AREA); I = 255 - cv2.resize(A3, sz, interpolation=cv2.INTER_AREA)
    o = np.array(img.convert("RGB")); r = o[y0 // 2:y0 // 2 + sz[1], x0 // 2:x0 // 2 + sz[0]]; r[:] = cv2.add(cv2.multiply(r, I, scale=1 / 255.0), P); return Image.fromarray(o)
''')])
sub('act3.py',[('''    for i, (who, x, g, h, psi, act, kw) in enumerate(sorted(men, key=lambda m: m[2])):
''','''    if _depth[0] == 0 and len(men) > 12 and all(m[5] == "idle" and not m[6].get("march") for m in men):      # nobody moves: the whole block is one picture
        kq = (key, tuple((m[0], round(m[1], 1), round(m[2], 1), round(m[3], 1), round(m[4], 1)) for m in men), tuple(sorted((a, str(b)) for a, b in men[0][6].items())))
        if kq not in _BLK:
            if len(_BLK) > 5: _BLK.clear()
            p2 = Pen(); _depth[0] = 1; crowd(p2, t, men, key, h0, n_ph, rate); _depth[0] = 0; bb = p2.img.getbbox(); _BLK[kq] = (p2.img.crop(bb), bb[:2]) if bb else None
        if _BLK[kq]: pen.img.alpha_composite(*_BLK[kq])
        return
    for i, (who, x, g, h, psi, act, kw) in enumerate(sorted(men, key=lambda m: m[2])):
'''),('_SPR = {}; _RS = {}\n','_SPR = {}; _RS = {}; _BLK = {}; _depth = [0]\n')])
sub('dsl16.py',[('''    if isinstance(bg, tuple): ov = k.get("over")''','''    if isinstance(bg, tuple): k["top"] = _maptop(k.get("top")); ov = k.get("over")'''),
('def panta(','''def _maptop(tp):
    """cards of a map stand still on the screen instead of growing with the map"""
    return tp
def panta(''')])
