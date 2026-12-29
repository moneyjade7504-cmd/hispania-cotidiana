# -*- coding: utf-8 -*-
"""EP013 mix = audio12 + field drums, detuned drums («a cajas destempladas»), fife and water"""
import numpy as np
import audio8, audio12
from b01 import SR, _movavg
audio8.SCORE.update({"P0": (92, "phrygian", 0.8, 0.5, 0.9, 73.4), "P1": (88, "dorian", 0.6, 0.8, 0.6, 73.4), "P2": (100, "dorian", 0.8, 0.9, 0.5, 82.4), "P3": (92, "dorian", 0.8, 0.6, 0.6, 73.4), "P4": (76, "dorian", 0.2, 0.9, 0.6, 69.3),
                     "P5": (96, "dorian", 0.7, 0.6, 0.7, 73.4), "P6": (112, "phrygian", 1.0, 0.5, 0.9, 69.3), "P7": (70, "aeolian", 0.3, 0.6, 0.9, 65.4), "P8": (90, "dorian", 0.6, 0.8, 0.6, 73.4)})
_old = audio12.extra
def _hit(f, d, seed, snare=.5):
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); return np.sin(2 * np.pi * (f * (1 + .5 * np.exp(-t * 30))) * t) * np.exp(-t * 13) + (lambda x: x - _movavg(x, 6))(r.normal(0, 1, n)) * np.exp(-t * 24) * snare
def extra(kind, v):
    r = np.random.default_rng(int(v * 10) + 3)
    if kind in ("drums", "baddrums"):
        n = int(v * SR); y = np.zeros(n + SR); bad = kind == "baddrums"; b = .30; k = 0
        while k * b < v:
            for o, g in (((0, 1), ) if k % 4 in (0, 2) else ((0, .6), (.15, .5)) if k % 4 == 1 else ((0, .7), (.10, .4), (.20, .5))):
                i = int((k * b + o + (r.uniform(-.07, .07) if bad else 0)) * SR); h = _hit(r.uniform(70, 170) if bad else 112, .35, k, .25 if bad else .5) * g * (r.uniform(.5, 1.1) if bad else 1)
                if 0 <= i < n: y[i:i + len(h)] += h[:len(y) - i]
            k += 1
        return y[:n] * np.minimum(1, (v - np.arange(n) / SR) * 3)
    if kind == "fife":
        n = int(v * SR); t = np.arange(n) / SR; y = np.zeros(n)
        for k, s in enumerate([0, 2, 4, 5, 4, 2, 4, 7, 5, 4, 2, 0][:int(v / .17)]): i = int(k * .17 * SR); m = min(int(.2 * SR), n - i); tt = np.arange(m) / SR; f = 1174.7 * 2 ** (s / 12); y[i:i + m] += (np.sin(2 * np.pi * f * tt + .4 * np.sin(2 * np.pi * 6 * tt)) + .25 * np.sin(4 * np.pi * f * tt) + .05 * r.normal(0, 1, m)) * np.minimum(1, tt * 60) * np.exp(-tt * 5)
        return y
    if kind == "splash": n = int(1.5 * SR); t = np.arange(n) / SR; x = r.normal(0, 1, n); return (x - _movavg(x, 14)) * (np.exp(-t * 5) + .5 * np.exp(-((t - .5) / .16) ** 2)) * np.minimum(1, t * 30) + _movavg(x, 40) * np.exp(-t * 3) * 3
    return _old(kind, v)
audio12.extra = extra; audio12._NEW = audio12._NEW + ("drums", "baddrums", "fife", "splash")
build = audio12.build
