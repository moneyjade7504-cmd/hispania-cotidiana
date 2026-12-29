"""Build 02_VOICEOVER/sfx_full.json from the scene table: ambience per environment, sounds tied to actions
(seals = stamp, pins/labels = tick, map washes = ink swell, galleys = surf, fire = crackle-ish noise). P0 cues reused."""
import json
import full
from anim import ROOT

E1 = '../../../EP001_pilot_constantinopla_1min/audio/sfx/'
AMB = {'ridge': ('sfx/wind.wav', -18), 'north': ('sfx/wind.wav', -16), 'valley': ('sfx/wind.wav', -17), 'meseta': ('sfx/wind.wav', -19),
       'plain': ('sfx/wind.wav', -21), 'ridge_day': ('sfx/wind.wav', -21), 'senate': ('sfx/room.wav', -15), 'dark': ('sfx/room.wav', -15),
       'night': ('sfx/room.wav', -14), 'camp': ('sfx/tramp.wav', -18), 'river': ('sfx/surf.wav', -20), 'city': ('sfx/room.wav', -20),
       'hilltown': ('sfx/wind.wav', -19), 'numancia': ('sfx/wind.wav', -18), 'field': ('sfx/wind.wav', -22)}
cues = json.loads((ROOT / '02_VOICEOVER' / 'sfx_p0.json').read_text())
cues = [c for c in cues if c['t'] < 55.4]
add = lambda t, f, db: cues.append({'t': round(t, 2), 'file': f, 'db': db})
for sid, a, b, s in full.TL:
    if a < 55.3: continue
    tpl = s.get('tpl'); d = b - a
    if tpl == 'p0':
        add(a + .2, 'sfx/wind.wav', -18); add(a + .4, 'sfx/swell.wav', -16); continue
    if tpl == 'env':
        amb = AMB.get(s.get('env'))
        if amb: add(a, amb[0], amb[1])
        for pr in s.get('props', []) + s.get('front', []):
            if pr[0] in ('sea', 'galley'): add(a, 'sfx/surf.wav', -16)
            if pr[0] == 'fire': add(a, 'sfx/tramp.wav', -24)
            if pr[0] == 'elephant': add(a + .3, E1 + 'boom.wav', -22)
        if any(f.get('vx') for f in s.get('figs', [])): add(a + .1, 'sfx/tramp.wav', -17)
        if any(f.get('a') in ('hammer', 'dig', 'hoe') for f in s.get('figs', [])):
            for k in range(int(d / .9)): add(a + .4 + k * .9, 'sfx/clack.wav', -22)
    if tpl == 'map':
        add(a, 'sfx/cloth.wav', -22)
        for w in s.get('wash', []):
            if (w[2] if len(w) > 2 else 0) > 0: add(a + w[2], 'sfx/swell.wav', -22)
        for p in s.get('pins', []):
            add(a + p[1], E1 + ('thud.wav' if len(p) > 2 and p[2] == 'battle' else 'tick.wav'), -16)
        for lb in s.get('labels', []): add(a + lb[3], E1 + 'tick.wav', -20)
        for ar in s.get('arrows', []): add(a + ar[1], 'sfx/cloth.wav', -18)
    if tpl in ('portrait', 'duo'):
        add(a, AMB.get(s.get('env', 'paper'), ('sfx/room.wav', -20))[0], -20)
    if tpl == 'reason': add(a + .15, E1 + 'thud.wav', -8)
    if tpl == 'siege':
        for k in range(7): add(a + .3 + k * .35, 'sfx/clack.wav', -18)
    if tpl == 'text': add(a + .15, 'sfx/cloth.wav', -22)
    for se in s.get('seals', []): add(a + se[0], E1 + 'thud.wav', -9)
    for st in s.get('stamp', []): add(a + st[0], E1 + 'thud.wav', -9)
    if s.get('date'): add(a + .1, 'sfx/clack.wav', -18)
cues.sort(key=lambda c: c['t'])
(ROOT / '02_VOICEOVER' / 'sfx_full.json').write_text(json.dumps(cues, indent=0))
print(len(cues), 'cues')
