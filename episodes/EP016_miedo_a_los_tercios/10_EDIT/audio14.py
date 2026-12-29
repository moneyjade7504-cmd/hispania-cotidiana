# -*- coding: utf-8 -*-
"""EP014 mix = audio13 + tuba and cornu, axes on wood, fire, horses at a gallop, arrows in flight, marching feet, night crickets"""
import numpy as np
import audio8, audio12, audio13
from audio8 import SR
_movavg = audio13._movavg
audio8.SCORE.update({"P0": (84, "phrygian", 0.8, 0.4, 1.0, 69.3), "P1": (88, "dorian", 0.5, 0.7, 0.7, 73.4), "P2": (92, "dorian", 0.6, 0.8, 0.6, 73.4), "P3": (84, "dorian", 0.5, 0.6, 0.8, 69.3), "P4": (76, "aeolian", 0.4, 0.5, 0.9, 65.4),
                     "P5": (70, "phrygian", 0.7, 0.3, 1.0, 65.4), "P6": (100, "phrygian", 0.9, 0.4, 1.0, 69.3), "P7": (104, "phrygian", 0.9, 0.5, 0.9, 73.4), "P8": (86, "dorian", 0.6, 0.8, 0.7, 73.4)})
_old = audio12.extra


def extra(kind, v):
    r = np.random.default_rng(int(v * 10) + 7); N = lambda d: (int(d * SR), np.arange(int(d * SR)) / SR); lp = lambda x, k: _movavg(x, k); ns = lambda n: r.normal(0, 1, n)
    if kind in ("tuba", "cornu"):      # brass: rising harmonics, a short call
        f0 = 233 if kind == "tuba" else 155; calls = [(0, .32, 1), (.34, .20, 1), (.56, .9, 1.5)] if kind == "tuba" else [(0, .7, 1), (.72, 1.1, 1.333)]; n, t = N(2.0); y = np.zeros(n)
        for o, d, m in calls: tt = t - o; on = (tt >= 0) & (tt < d); env = np.minimum(1, tt * 22) * np.minimum(1, (d - tt) * 12) * on; ph = 2 * np.pi * f0 * m * tt * (1 + .0016 * np.sin(2 * np.pi * 5.4 * tt)); y += env * sum(a * np.sin(ph * h) for h, a in ((1, .5), (2, .42), (3, .34), (4, .22), (5, .15), (6, .09)))
        return y * .8
    if kind == "chop":
        n, t = N(float(v)); y = np.zeros(n)
        for k in range(int(v / .42)): i = int((k * .42 + r.uniform(0, .10)) * SR); m = min(int(.16 * SR), n - i); tt = np.arange(m) / SR; f = r.uniform(380, 640); y[i:i + m] += (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 46) + .7 * ns(m) * np.exp(-tt * 90)) * r.uniform(.5, 1)
        return y
    if kind == "fire":
        n, t = N(float(v)); y = lp(ns(n), 60) * 4
        for _ in range(int(v * 16)): i = int(r.uniform(0, .98) * n); m = min(700, n - i); y[i:i + m] += (ns(m) * np.exp(-np.arange(m) / 90)) * r.uniform(.2, .9)
        return y * np.minimum(1, t * 3) * np.minimum(1, (float(v) - t) * 3)
    if kind == "gallop":
        n, t = N(float(v)); y = np.zeros(n); k = 0.0
        while k < v - .2:
            for o in (0, .11, .20): i = int((k + o) * SR); m = min(int(.12 * SR), n - i); tt = np.arange(max(0, m)) / SR; y[i:i + m] += np.sin(2 * np.pi * (96 * np.exp(-tt * 16) + 50) * tt) * np.exp(-tt * 34) * 1.2 + .25 * lp(ns(m), 12)[:m] * np.exp(-tt * 40) if m > 20 else 0
            k += .46
        return y * np.minimum(1, t * 2) * np.minimum(1, (float(v) - t) * 2)
    if kind == "arrows":
        n, t = N(1.4); y = np.zeros(n)
        for _ in range(9): o = r.uniform(0, .8); tt = np.maximum(0, t - o); x = ns(n); y += (t >= o) * (x - lp(x, 9)) * np.exp(-((tt - .14) / .07) ** 2) * .5; i = int((o + .3) * SR); m = min(900, n - i); y[i:i + m] += np.sin(2 * np.pi * 210 * np.arange(m) / SR) * np.exp(-np.arange(m) / 160) * .7
        return y
    if kind == "march":
        n, t = N(float(v)); y = np.zeros(n)
        for k in range(int(v / .5)):
            for _ in range(5): i = int((k * .5 + abs(r.normal(0, .018))) * SR); m = min(int(.14 * SR), n - i); tt = np.arange(m) / SR; y[i:i + m] += (lp(ns(m), 20) * 3 + .3 * ns(m)) * np.exp(-tt * 36) * .5
        return y * np.minimum(1, (float(v) - t) * 2)
    if kind == "night":
        n, t = N(float(v)); y = np.zeros(n)
        for f, p, g in ((4200, .62, .5), (4700, .81, .35)): y += g * np.sin(2 * np.pi * f * t) * (np.sin(2 * np.pi * 26 * t) > 0) * (((t / p) % 1) < .45)
        return y * .30 * np.minimum(1, t * 2) * np.minimum(1, (float(v) - t) * 2)
    if kind == "wind": n, t = N(float(v)); x = lp(ns(n), 90) * 7; return x * (.6 + .4 * np.sin(2 * np.pi * .23 * t + 1)) * np.minimum(1, t) * np.minimum(1, (float(v) - t))
    return _old(kind, v)


audio12.extra = extra; audio12._NEW = audio12._NEW + ("tuba", "cornu", "chop", "fire", "gallop", "arrows", "march", "night", "wind")
build = audio12.build
