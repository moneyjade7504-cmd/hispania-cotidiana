# -*- coding: utf-8 -*-
"""EP015 mix = audio14 + wood on wood (the post), morning birds, coins, a river"""
import numpy as np
import audio8, audio12, audio14
from audio8 import SR
_movavg = audio14._movavg
audio8.SCORE.update({"P0": (92, "dorian", 0.8, 0.7, 0.8, 73.4), "P1": (86, "dorian", 0.5, 0.8, 0.6, 69.3), "P2": (80, "aeolian", 0.5, 0.6, 0.9, 65.4), "P3": (104, "dorian", 0.9, 0.6, 0.7, 73.4), "P4": (100, "phrygian", 0.9, 0.5, 0.8, 69.3),
                     "P5": (96, "phrygian", 0.8, 0.5, 0.9, 73.4), "P6": (94, "dorian", 0.7, 0.8, 0.6, 82.4), "P7": (70, "phrygian", 0.6, 0.4, 1.0, 65.4), "P8": (88, "dorian", 0.6, 0.8, 0.7, 73.4)})
_old = audio12.extra
def extra(kind, v):
    r = np.random.default_rng(int(v * 10) + 9); N = lambda d: (int(d * SR), np.arange(int(d * SR)) / SR)
    if kind == "poste":
        n, t = N(float(v)); y = np.zeros(n)
        for k in range(max(1, int(v / .48))): i = int((k * .48 + r.uniform(0, .08)) * SR); m = min(int(.2 * SR), n - i); tt = np.arange(max(m, 0)) / SR; f = r.uniform(210, 290); y[i:i + m] += (np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 2.7 * tt)) * np.exp(-tt * 34) * r.uniform(.6, 1) + .5 * r.normal(0, 1, len(tt)) * np.exp(-tt * 120)
        return y
    if kind == "pajaros":
        n, t = N(float(v)); y = np.zeros(n)
        for _ in range(int(v * 2.4)): i = int(r.uniform(0, .9) * n); d = r.uniform(.06, .16); m = min(int(d * SR), n - i); tt = np.arange(m) / SR; f0 = r.uniform(2400, 4200); y[i:i + m] += np.sin(2 * np.pi * (f0 * tt + r.uniform(-4000, 6000) * tt ** 2)) * np.sin(np.pi * tt / d) * r.uniform(.2, .5)
        return y * np.minimum(1, t * 2) * np.minimum(1, (float(v) - t) * 2)
    if kind == "monedas":
        n, t = N(.9); y = np.zeros(n)
        for k in range(int(v)): o = k * .14; tt = np.maximum(0, t - o); f = r.uniform(3200, 4600); y += (t >= o) * np.exp(-tt * 16) * (np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 1.52 * tt)) * .5
        return y
    if kind == "rio": n, t = N(float(v)); x = r.normal(0, 1, n); return (_movavg(x, 8) - _movavg(x, 60)) * 1.6 * (.7 + .3 * np.sin(2 * np.pi * .9 * t)) * np.minimum(1, t * 2) * np.minimum(1, (float(v) - t) * 2)
    return _old(kind, v)
audio12.extra = extra; audio12._NEW = audio12._NEW + ("poste", "pajaros", "monedas", "rio")
build = audio12.build
