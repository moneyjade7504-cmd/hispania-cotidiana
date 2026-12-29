"""Meme-comedy pass over the EP003 project (Thanh-Pahm-like comic cut-out rhythm).

Reads project_full.json (from build_full.py) and writes project_meme.json + sfx_meme.json:
  * camera punch-ins every ~1.6 s, screen shake on stamps, sunbursts on big moments;
  * speech bubbles and comic symbols (! ? sweat zzz dizzy) on the puppets;
  * squash-and-stretch bounce on standing characters; dense SFX.
Serious passages (Cauca, Galba, death of Viriato, fall of Numancia, Sertorio murdered) get no gags.
"""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent; EP = HERE.parent.parent
OUT = EP / 'gfx' / 'meme'; OUT.mkdir(exist_ok=True)
G = '../../gfx/meme/'; SFX = '../../../EP001_pilot_constantinopla_1min/audio/sfx/'
FB = 'C:/Windows/Fonts/BOOKOSB.TTF'; INK = (43, 33, 28, 255)
SERIOUS = {f'L{n:03d}' for n in range(76, 84)} | {'L097', 'L098', 'L099', 'L100-101', 'L133', 'L134-135', 'L144'}


# ---------- assets -----------------------------------------------------------------------
def bubble(text, tail='left'):
    name = 'b_' + ''.join(c for c in text.lower() if c.isalnum())[:28] + '_' + tail[0] + '.png'
    if (OUT / name).exists():
        return name
    S = 3; f = ImageFont.truetype(FB, 40 * S); d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    words = text.split(); lines = [text]
    if d0.textlength(text, font=f) > 520 * S and len(words) > 2:
        k = len(words) // 2; lines = [' '.join(words[:k]), ' '.join(words[k:])]
    tw = max(d0.textlength(l, font=f) for l in lines); lh = 50 * S
    W, H = int(tw + 90 * S), int(lh * len(lines) + 70 * S + 60 * S)
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); bh = H - 60 * S
    tx = 60 * S if tail == 'left' else W - 60 * S
    d.polygon([(tx - 26 * S, bh - 30 * S), (tx + 26 * S, bh - 30 * S), (tx - (30 if tail == 'left' else -30) * S, H - 4 * S)], fill=INK)
    d.rounded_rectangle((0, 0, W - 1, bh), radius=40 * S, fill=INK)
    d.rounded_rectangle((6 * S, 6 * S, W - 7 * S, bh - 6 * S), radius=34 * S, fill=(255, 252, 240, 255))
    d.polygon([(tx - 18 * S, bh - 36 * S), (tx + 18 * S, bh - 36 * S), (tx - (24 if tail == 'left' else -24) * S, H - 16 * S)], fill=(255, 252, 240, 255))
    for i, l in enumerate(lines):
        d.text((W / 2, 35 * S + lh * (i + .5)), l, font=f, fill=INK, anchor='mm')
    im.resize((W // S, H // S), Image.Resampling.LANCZOS).save(OUT / name)
    return name


def symbols():
    S = 3; z = 200 * S

    def new():
        im = Image.new('RGBA', (z, z)); return im, ImageDraw.Draw(im)

    def save(im, n):
        im.resize((200, 200), Image.Resampling.LANCZOS).save(OUT / n)
    for n, ch, col in (('excl.png', '!', (230, 60, 40, 255)), ('quest.png', '?', (240, 180, 40, 255))):
        im, d = new(); f = ImageFont.truetype(FB, 170 * S)
        for dx in range(-7, 8, 7):
            for dy in range(-7, 8, 7):
                d.text((z / 2 + dx * S, z / 2 + dy * S), ch, font=f, fill=INK, anchor='mm')
        d.text((z / 2, z / 2), ch, font=f, fill=col, anchor='mm'); save(im, n)
    im, d = new()  # sweat drops
    for (x, y, r) in ((70, 120, 28), (130, 70, 22), (150, 140, 18)):
        x, y, r = x * S, y * S, r * S
        d.polygon([(x, y - 2.2 * r), (x - r, y), (x + r, y)], fill=INK); d.ellipse((x - r - 4 * S, y - r - 4 * S, x + r + 4 * S, y + r + 4 * S), fill=INK)
        d.polygon([(x, y - 2.2 * r + 8 * S), (x - r + 4 * S, y), (x + r - 4 * S, y)], fill=(120, 190, 240, 255)); d.ellipse((x - r, y - r, x + r, y + r), fill=(120, 190, 240, 255))
    save(im, 'sweat.png')
    im, d = new(); f1, f2, f3 = (ImageFont.truetype(FB, s * S) for s in (90, 66, 46))
    for (x, y, ff) in ((70, 130, f1), (125, 80, f2), (165, 40, f3)):
        d.text((x * S, y * S), 'Z', font=ff, fill=INK, anchor='mm', stroke_width=5 * S, stroke_fill=INK); d.text((x * S, y * S), 'Z', font=ff, fill=(200, 220, 255, 255), anchor='mm')
    save(im, 'zzz.png')
    im, d = new()  # dizzy stars on an orbit
    d.ellipse((20 * S, 80 * S, 180 * S, 150 * S), outline=INK, width=6 * S)
    for k in range(3):
        a = k * 2.1; cx, cy, r = (100 + 80 * math.cos(a)) * S, (115 + 35 * math.sin(a)) * S, 26 * S
        pts = [(cx + (r if i % 2 == 0 else r * .45) * math.cos(-math.pi / 2 + i * math.pi / 5), cy + (r if i % 2 == 0 else r * .45) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
        d.polygon(pts, fill=(250, 210, 60, 255), outline=INK, width=4 * S)
    save(im, 'stars.png')
    im, d = new()  # anger vein
    for a in range(4):
        ang = a * math.pi / 2 + math.pi / 4; cx, cy = 100 * S + 38 * S * math.cos(ang), 100 * S + 38 * S * math.sin(ang)
        d.arc((cx - 40 * S, cy - 40 * S, cx + 40 * S, cy + 40 * S), math.degrees(ang) + 120, math.degrees(ang) + 240, fill=(220, 40, 40, 255), width=16 * S)
    save(im, 'anger.png')
    im, d = new()  # thumbs up
    d.rounded_rectangle((40 * S, 90 * S, 90 * S, 180 * S), 10 * S, fill=(60, 110, 200, 255), outline=INK, width=6 * S)
    d.rounded_rectangle((85 * S, 85 * S, 170 * S, 180 * S), 22 * S, fill=(250, 205, 150, 255), outline=INK, width=6 * S)
    d.rounded_rectangle((95 * S, 20 * S, 135 * S, 110 * S), 18 * S, fill=(250, 205, 150, 255), outline=INK, width=6 * S)
    for y in (110, 135, 158):
        d.line(((150 * S, y * S), (170 * S, y * S)), fill=INK, width=5 * S)
    save(im, 'thumb.png')


# ---------- gags ---------------------------------------------------------------------------
# id -> list of gags: ('b', who, t, text) bubble over puppet #who; ('s', who, t, symbol);
# ('sun', t[, x, y]) sunburst; ('slam', t, text, y) red slam text; ('scratch', t) record-scratch beat;
# ('img', t, file, x, ground, h)
GAGS = {
    'S002': [('b', 0, 1.0, '¡A la Galia!')],
    'S007': [('s', 0, .6, 'sweat')],
    'S008': [('b', 4, 1.4, '¿Todavía no?')],
    'S011': [('sun', 0.0, .5, .45)],
    'S013': [('s', 0, 1.0, 'quest')],
    'S015': [('sun', 0.0, .5, .5)],
    'S016': [('b', 1, 1.4, '¿Nosotros?')],
    'L017-018': [('sun', 0.0, .5, .45)],
    'L022': [('b', 2, 2.6, '¿Entonces a qué venimos?')],
    'L023-024': [('sun', 2.4, .5, .45)],
    'L026': [('s', 2, 2.0, 'sweat'), ('s', 4, 3.4, 'sweat')],
    'L029': [('b', 0, 1.5, '¿Solo un frente?')],
    'L031': [('b', 0, 2.6, '¡Sorpresa!')],
    'L033': [('b', 4, 1.5, 'Yo me quedo aquí…')],
    'L034-035': [('sun', 0.0, .5, .45)],
    'L039': [('b', 0, .4, 'Me toca a mí.'), ('b', 1, 1.2, '¡No, a mí!')],
    'L040': [('s', 0, 1.0, 'sweat')],
    'L041': [('s', 2, .5, 'excl')],
    'L042': [('s', 0, 1.2, 'quest')],
    'L045': [('s', 0, 1.0, 'sweat')],
    'L046': [('b', 0, 1.5, '¿Otra montaña?')],
    'L047': [('b', 1, 1.6, '¡Qué frío!'), ('s', 1, 4.0, 'sweat')],
    'L049': [('b', 2, 1.0, '¡Somos perfectos!'), ('img', 2.2, 'thumb.png', .78, .62, .2)],
    'L050': [('b', 4, 2.0, '¿Falta mucho?'), ('s', 0, 3.6, 'sweat')],
    'L051': [('s', 0, 1.5, 'excl')],
    'L053': [('b', 0, .4, '¿El rey?'), ('b', 1, 1.3, '¿Qué rey?')],
    'L056': [('s', 1, .6, 'quest')],
    'L058': [('b', 2, 2.0, '¡Cada uno a lo suyo!')],
    'L059': [('b', 0, .6, '¡Trato hecho!'), ('b', 3, 1.8, '¿Qué trato?')],
    'L060': [('b', 2, 1.6, '¡Ni nos enteramos!')],
    'L061-062': [('slam', 2.4, '¡CIEN!', .62)],
    'L066': [('b', 0, .3, 'Escuchad…')],
    'L068-069': [('sun', .6, .5, .45), ('img', .8, 'thumb.png', .5, .55, .22)],
    'L071': [('scratch', .3), ('s', 2, 1.0, 'quest')],
    'L072': [('s', 1, .8, 'sweat')],
    'L073': [('b', 0, .5, '¡Solo un año!')],
    'L075': [('b', 1, .8, '¡Guerra, guerra!'), ('s', 2, 2.0, 'anger')],
    'L085': [('sun', 0.0, .5, .45)],
    'L086': [('b', 0, 2.0, '¿Dónde está?')],
    'L087-088': [('s', 0, 2.6, 'quest')],
    'L089': [('b', 0, 1.6, '¡Por aquí!'), ('s', 3, 2.6, 'excl')],
    'L090': [('b', 0, .8, '¡Mi comida!')],
    'L091': [('s', 0, 1.5, 'sweat')],
    'L093': [('s', 2, 1.0, 'sweat'), ('s', 0, 2.2, 'sweat')],
    'L094-095': [('sun', 4.5, .5, .4)],
    'L096': [('scratch', .05), ('b', 0, .25, '…oh, no.')],
    'L102-103': [('b', 2, 3.0, '¡Aquí seguimos!')],
    'L104': [('s', 1, 2.0, 'excl')],
    'L105': [('b', 2, 3.0, 'Solo un poquito más alta…')],
    'L107': [('s', 1, .4, 'anger')],
    'L108': [('sun', 0.0, .5, .45)],
    'L110': [('b', 0, .8, '¡Rápido, rápido!')],
    'L115': [('b', 0, 1.2, '¡Eso sí, seguro!')],
    'L118': [('s', 0, 1.5, 'sweat')],
    'L120': [('b', 3, 1.0, '¿Hispania? ¡Ni loco!')],
    'L121-122': [('b', 0, .5, 'Me duele la espalda…'), ('b', 1, 2.6, '¡A Hispania!'), ('s', 0, 4.0, 'sweat')],
    'L123': [('s', 2, .8, 'excl')],
    'L126': [('scratch', .2)],
    'L127': [('sun', .5, .5, .45)],
    'L128-129': [('b', 0, 2.4, '¡Firmes!'), ('s', 3, 3.4, 'sweat')],
    'L130': [('s', 1, 1.0, 'sweat')],
    'L136': [('img', 1.0, 'thumb.png', .82, .6, .22)],
    'L137': [('s', 2, 2.0, 'excl')],
    'L138': [('s', 4, 1.0, 'quest')],
    'L139': [('b', 0, 2.5, '¡Eh, que somos romanos!')],
    'L140-141': [('s', 0, 2.0, 'excl')],
    'L147': [('sun', 0.0, .5, .45)],
    'L148': [('b', 2, 1.2, '¡Aquí mandamos nosotros!')],
    'L149': [('sun', 0.3, .5, .45)],
    'L150': [('s', 0, 1.2, 'sweat')],
    'L151b': [('s', 0, 1.0, 'sweat')],
    'L152': [('sun', 3.0, .5, .4)],
    'L153-154': [('b', 0, .4, 'Por si acaso…')],
    'L156': [('s', 2, 1.0, 'quest')],
    'L158': [('s', 2, 1.0, 'quest')],
    'L159': [('b', 1, .8, '¡Gloria!')],
    'L161': [('b', 0, 2.0, '¡Eh, que soy romano!')],
    'L162-163': [('img', 3.5, 'thumb.png', .5, .55, .22)],
    'L165': [('s', 0, .8, 'excl')],
    'L166': [('sun', .5, .5, .45)],
    'L167': [('b', 3, 2.0, '¡Ahora somos romanos!')],
    'L168': [('sun', .3, .5, .45)],
    'L170-172': [('sun', 7.0, .5, .4)],
    'L175': [('img', .6, 'thumb.png', .8, .6, .24)],
    'L177': [('sun', 0.0, .5, .45)],
}


def pos_at(L, t, te, dur):
    """Puppet position (x, ground) at local time t, and its path for the rest of the shot."""
    pa = L.get('path') or [[L.get('x', .5), L.get('ground', .95)]] * 2
    if len(pa) < 2:
        pa = pa * 2
    seg = [math.dist(a, b) for a, b in zip(pa, pa[1:])]; tot = sum(seg) or 1

    def at(u):
        d = tot * min(max(u, 0), 1)
        for (a, b), s in zip(zip(pa, pa[1:]), seg):
            if d <= s or s == 0:
                k = d / s if s else 0; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]
            d -= s
        return list(pa[-1])
    return at(t / dur), at(te / dur)


def head_off(L):
    v = L['puppet'].get('vector'); h = L['height']
    return h * (.86 if v == 'horse' else .97)


def gag_layers(sc, g):
    dur = sc['end'] - sc['start']; pups = [L for L in sc['layers'] if 'puppet' in L]
    k = g[0]; out, fx, cues, punch, shake = [], [], [], [], []
    if k in ('b', 's'):
        _, who, t, what = g
        if who >= len(pups) or t >= dur - .2:
            return out, fx, cues, punch, shake
        L = pups[who]; te = min(dur, t + (2.6 if k == 'b' else 2.2)); (x, y), (x1, y1) = pos_at(L, t, te, dur); top = y - head_off(L); flip = L.get('flip', False)
        if k == 'b':
            side = 'right' if x > .62 else 'left'; dx = -.05 if side == 'right' else .05
            name = bubble(what, side); im = Image.open(OUT / name); hh = .23 if im.height / im.width > .42 else .17
            half = (im.width / im.height * hh * 1080 / 1920) / 2 * (1 if side == 'left' else -1)
            g0, g1 = top + .005, y1 - head_off(L) + .005
            low = .2 + hh  # keep the bubble below the caption band at the top of the frame
            if g0 < low:  # tall figure: bubble sits beside the head instead of above it
                g0, g1, half = g0 + (low - g0), g1 + (low - g0), half + .03 * (1 if side == 'left' else -1)
            lay = dict(image=G + name, height=hh, appear=t, pop=True, disappear=te, path=[[x + dx + half, g0], [x1 + dx + half, g1]], move_ease='linear')
            cues.append((t, 'pop.wav', -9))
        else:
            sz = {'zzz': .11, 'stars': .1}.get(what, .09)
            dx = (-.03 if flip else .03) if what in ('sweat', 'excl', 'quest', 'anger') else 0
            lay = dict(image=G + what + '.png', height=sz, appear=t, pop=True, disappear=te, path=[[x + dx, top + (.035 if what == 'stars' else .0)], [x1 + dx, y1 - head_off(L)]],
                       move_ease='linear', bob=.006, bob_speed=9)
            cues.append((t, {'excl': 'ding.wav', 'quest': 'boing.wav', 'sweat': 'squelch.wav', 'zzz': 'tick.wav', 'stars': 'boing.wav'}.get(what, 'pop.wav'), -12))
            punch.append([t, .03])
        lay['span_fix'] = True
        out.append(lay)
    elif k == 'sun':
        t = g[1]; x, y = (g[2], g[3]) if len(g) > 3 else (.5, .5)
        fx.append({"type": "sunburst", "x": x, "y": y, "appear": t, "n": 20, "speed": 14, "alpha": .5})
        cues.append((t, 'sting.wav', -11)); punch.append([t, .06])
    elif k == 'slam':
        _, t, text, y = g
        out.append(dict(text=text, x=.5, y=y, size=.1, box='#a8322bee', color='#f5ecd2', pop=True, rotate=-5, appear=t))
        cues.append((t, 'thud.wav', -6)); punch.append([t, .1]); shake.append([t, .35, .012])
    elif k == 'scratch':
        t = g[1]; cues.append((t, 'scratch.wav', -7)); punch.append([t, .14]); shake.append([t, .4, .015])
    elif k == 'img':
        _, t, f, x, gr, h = g
        out.append(dict(image=G + f, x=x, ground=gr, height=h, appear=t, pop=True, wobble=6, bob_speed=5))
        cues.append((t, 'ding.wav', -9)); punch.append([t, .05])
    return out, fx, cues, punch, shake


def main():
    symbols()
    proj = json.loads((HERE / 'project_full.json').read_text(encoding='utf-8'))
    cues = json.loads((HERE / 'sfx_full.json').read_text())
    add = lambda t, f, db: cues.append({"t": round(t, 2), "file": SFX + f, "db": db})
    for sc in proj['scenes']:
        sid = sc['id']; dur = sc['end'] - sc['start']; serious = sid.rstrip('b') in SERIOUS or sid in SERIOUS
        punch, shake = sc.setdefault('punch', []), sc.setdefault('shake', [])
        if not serious:
            # rhythm: a punch at the cut and every ~1.6 s, alternating strength
            n = max(1, int(dur / 1.6))
            for i in range(n):
                punch.append([round(i * dur / n, 2), .04 if i % 2 == 0 else .025])
            add(sc['start'], 'whoosh_hi.wav' if len(cues) % 2 else 'whoosh.wav', -17)
        for L in sc['layers']:
            if 'text' in L or 'counter' in L:
                t = L.get('appear', 0)
                if str(L.get('box', '')).startswith('#a8322b') and L.get('rotate'):   # stamps slam with a shake
                    punch.append([t, .09 if not serious else .04]); shake.append([t, .3, .012 if not serious else .006]); add(sc['start'] + t, 'thud.wav', -7)
                elif L.get('pop') and not serious:
                    punch.append([t, .035])
                if 'counter' in L and not serious:
                    add(sc['start'] + L['count'][1], 'ding.wav', -13)
            if 'puppet' in L and not serious and L.get('anim', {}).get('type') in ('idle', 'gesture', 'point', 'argue', 'cheer', 'hammer', 'dig'):
                L.setdefault('squash', .02); L.setdefault('bob_speed', 6.5)
        # camera life: every scene drifts; scenes without puppets also pan sideways and push in harder
        has_pup = any('puppet' in L for L in sc['layers']); k = len(proj['scenes'][:proj['scenes'].index(sc)]) % 2
        z0, z1 = sc.get('zoom_start', 1.0), sc.get('zoom', 1.0)
        if abs(z1 - z0) < (.05 if serious else .1):
            sc['zoom'] = round(z0 + (.06 if serious else .12) * (1 if z1 >= z0 else -1), 3)
        if not has_pup and 'focus_x_end' not in sc and not serious:
            fx0 = sc.get('focus_x', .5); sc['focus_x'] = round(fx0 - (.22 if k else -.22), 3); sc['focus_x_end'] = round(fx0 + (.22 if k else -.22), 3)
        for L in sc['layers']:  # AI character cut-outs bounce with the comic rhythm
            if not serious and 'image' in L and '/ai/' in str(L['image']) and not L.get('full'):
                L.setdefault('bob', .008); L['bob_speed'] = max(L.get('bob_speed', 0), 5.5); L.setdefault('squash', .015)
        if serious:
            continue
        for g in GAGS.get(sid, []):
            lay, fx, cs, pu, sh = gag_layers(sc, g)
            sc['layers'] += lay; punch += pu; shake += sh
            if fx:
                sc['fx'] = fx + sc.get('fx', [])  # sunburst behind everything
            for t, f, db in cs:
                add(sc['start'] + t, f, db)
    for sc in proj['scenes']:
        for L in sc['layers']:
            L.pop('span_fix', None)
        if not sc['punch']:
            sc.pop('punch')
        if not sc['shake']:
            sc.pop('shake')
    proj['audio'] = 'mix_meme.wav'
    (HERE / 'project_meme.json').write_text(json.dumps(proj, ensure_ascii=False, indent=1), encoding='utf-8')
    (HERE / 'sfx_meme.json').write_text(json.dumps(sorted(cues, key=lambda c: c['t']), indent=1))
    n_g = sum(len(GAGS.get(s['id'], [])) for s in proj['scenes'])
    print(f"{len(proj['scenes'])} scenes, {n_g} gags, {sum(len(s.get('punch', [])) for s in proj['scenes'])} punches, {len(cues)} sfx")


if __name__ == '__main__':
    main()
