# -*- coding: utf-8 -*-
"""EP012 mix = audio9 engine + new sounds: cannon, falling masonry, clashing steel, shouting crowd, rain, thunder"""
import numpy as np
import audio8, audio9
from b01 import SR, _movavg
audio8.SCORE.update({"P0": (96, "phrygian", 1.0, 0.5, 0.9, 73.4), "P1": (88, "dorian", 0.7, 0.7, 0.7, 69.3), "P2": (84, "dorian", 0.5, 0.7, 0.6, 73.4), "P3": (90, "aeolian", 0.6, 0.6, 0.7, 69.3), "P4": (104, "phrygian", 0.9, 0.5, 0.8, 73.4),
                     "P5": (112, "phrygian", 1.0, 0.5, 0.9, 65.4), "P6": (76, "aeolian", 0.5, 0.4, 1.0, 65.4), "P7": (62, "aeolian", 0.1, 0.5, 1.0, 65.4), "P8": (88, "dorian", 0.5, 0.8, 0.6, 73.4)})
_gun = audio9.gunshot


def extra(kind, v):
    rng = np.random.default_rng(int(v * 10) + 5); N = lambda d: (int(d * SR), np.arange(int(d * SR)) / SR)
    if kind == "cannon":
        n, t = N(2.4); return rng.normal(0, 1, n) * np.exp(-t * 34) * .8 + np.sin(2 * np.pi * (62 * np.exp(-t * 7) + 30) * t) * np.exp(-t * 4.2) * 1.5 + _movavg(rng.normal(0, 1, n), 160) * np.exp(-t * 2.0) * 7
    if kind == "rumble":
        n, t = N(2.6); y = _movavg(rng.normal(0, 1, n), 220) * np.minimum(1, t * 8) * np.exp(-t * 1.3) * 9
        for _ in range(26): i = int(rng.uniform(.05, 1.9) * SR); m = min(2600, n - i); y[i:i + m] += (_movavg(rng.normal(0, 1, 2600), 14) * np.exp(-np.arange(2600) / 420))[:m] * rng.uniform(.5, 1.6)
        return y
    if kind == "swords":
        n, t = N(.9); y = np.zeros(n)
        for k in range(2):
            o = k * rng.uniform(.18, .34); tt = np.maximum(0, t - o); f = rng.uniform(1900, 2900); y += (t >= o) * np.exp(-tt * 11) * sum(a * np.sin(2 * np.pi * f * r * tt) for r, a in ((1, .5), (1.47, .35), (2.09, .25), (2.83, .15))) + (t >= o) * rng.normal(0, 1, n) * np.exp(-tt * 70) * .5
        return y
    if kind == "crowd":     # many voices shouting far away: formant noise with slow swells
        n, t = N(2.6); x = rng.normal(0, 1, n); y = np.zeros(n)
        for f, g in ((520, 1), (900, .6), (1500, .3)): y += np.sin(2 * np.pi * f * t + 7 * _movavg(x, 400)) * _movavg(rng.normal(0, 1, n), 900) * 9 * g
        return (y + _movavg(x, 18) * .5) * np.sin(np.pi * t / 2.6) ** .7
    if kind == "rain":
        n, t = N(float(v)); x = rng.normal(0, 1, n); return (x - _movavg(x, 5)) * .5 * np.minimum(1, t) * np.minimum(1, (float(v) - t))
    if kind == "thunder":
        n, t = N(3.2); return _movavg(rng.normal(0, 1, n), 120) * (np.exp(-t * 1.4) + .5 * np.exp(-((t - 1.1) / .3) ** 2)) * np.minimum(1, t * 14) * 8
    return np.zeros(100)


_syn = audio9.synth; _NEW = ("cannon", "rumble", "swords", "crowd", "rain", "thunder")
def build(out_wav, SC, total):
    import meme8
    base = meme8.sfx_of
    def conv(g): return [(a, "x12:" + n if n.split(":")[0] in _NEW else n, v) for a, n, v in base(g)]
    def syn(kind, dur): return extra(kind, dur) if kind in _NEW else _syn(kind, dur)
    meme8.sfx_of, audio9.synth = conv, syn
    try: audio9.build(out_wav, SC, total)
    finally: meme8.sfx_of, audio9.synth = base, _syn
