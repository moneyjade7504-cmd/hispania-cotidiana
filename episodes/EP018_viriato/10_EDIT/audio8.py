# -*- coding: utf-8 -*-
"""EP008 mix: voice (untouched) + original score per part (Dorian/Phrygian modes; frame drum, low drone,
flute; tension and grief cues) ducked under the voice + meme SFX + scene SFX/ambience."""
import math, wave
import numpy as np
from b01 import SR, read_audio, sfx_file, synth, _movavg

# part -> (bpm, mode, drum strength, flute density, drone level, base Hz)
SCORE = {"P0": (96, "phrygian", 1.0, 0.6, 0.9, 73.4), "P1": (84, "dorian", 0.35, 0.5, 0.6, 73.4), "P2": (100, "dorian", 0.55, 0.9, 0.5, 82.4),
         "P3": (104, "phrygian", 0.8, 0.6, 0.7, 73.4), "P4": (100, "phrygian", 0.9, 0.5, 0.7, 69.3), "P5": (92, "dorian", 0.7, 0.5, 0.6, 73.4),
         "P6": (72, "phrygian", 0.45, 0.35, 0.9, 65.4), "P7": (58, "aeolian", 0.0, 0.4, 1.0, 65.4), "P8": (80, "dorian", 0.25, 0.7, 0.6, 73.4)}
MODES = {"dorian": [0, 2, 3, 5, 7, 9, 10], "phrygian": [0, 1, 3, 5, 7, 8, 10], "aeolian": [0, 2, 3, 5, 7, 8, 10]}


def _env(n, a=0.01, r=0.3):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))


def drum(strength):
    n = int(0.5 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (70 * np.exp(-t * 8) + 50) * t) * np.exp(-t * 9)
    skin = np.random.default_rng(1).normal(0, 1, n) * np.exp(-t * 40) * 0.3
    return (body + skin) * strength


def flute(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.3)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    y = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    y += np.random.default_rng(int(f)).normal(0, 1, n) * 0.04
    return y * np.minimum(1, t / 0.06) * np.minimum(1, (dur - t) / 0.12)


def section(dur, part, seed):
    bpm, mode, dk, fd, dr, base = SCORE[part]; n = int(dur * SR); y = np.zeros(n, np.float32); t = np.arange(n) / SR
    rng = np.random.default_rng(seed); beat = 60 / bpm
    # drone: root + fifth, slow swell
    for mul, g in ((1, 0.5), (1.5, 0.3), (2, 0.15)):
        y += (np.sin(2 * np.pi * base * mul * t) + 0.3 * np.sin(4 * np.pi * base * mul * t)) * g * dr * 0.35 * (0.8 + 0.2 * np.sin(2 * np.pi * t / 7))
    # drum: tum . tum-tum pattern
    if dk > 0:
        d = drum(dk)
        for k in range(int(dur / beat)):
            if k % 4 in (0, 2, 3) or rng.random() < 0.15:
                i = int(k * beat * SR); m = min(len(d), n - i)
                if m > 0: y[i:i + m] += d[:m] * (1.0 if k % 4 == 0 else 0.6) * 0.55
    # flute phrases in the mode, two octaves above the drone
    scale = MODES[mode]; k = 0; tt = rng.uniform(0.5, 2.0)
    while tt < dur - 1:
        if rng.random() < fd:
            for j in range(rng.integers(3, 7)):
                deg = scale[(k + j * rng.choice([1, 1, 2, -1])) % 7]; f = base * 4 * 2 ** (deg / 12)
                ln = beat * rng.choice([0.5, 1, 1, 2]); i = int(tt * SR); a = flute(f, ln)
                m = min(len(a), n - i)
                if m > 0: y[i:i + m] += a[:m] * 0.22
                tt += ln
                if tt > dur - 1: break
            k += rng.integers(1, 4)
        tt += beat * rng.choice([2, 3, 4])
    return y


def build(out_wav, SC, total):
    import meme8
    n = int(total * SR)
    vo = read_audio(r"D:\claude\episodes\EP008_numancia\02_VOICEOVER\voice.wav", 0, total)[:n]; v = np.zeros(n, np.float32); v[:len(vo)] = vo
    fx = np.zeros(n, np.float32)
    def add(at, a, g):
        a = a / max(1e-6, np.abs(a).max()) * g; i = int(max(0, at) * SR); m = min(len(a), n - i)
        if m > 0: fx[i:i + m] += a[:m]
    def snd(name, dur_hint=2.0):
        k = name.split(":")
        if k[0] == "file": return sfx_file(k[1])
        if k[1] == "horn":   # clay war-trumpet: low rough tone
            d = float(k[2]); m = int(d * SR); tt = np.arange(m) / SR; f = 180 * (1 + 0.03 * np.sin(2 * np.pi * 3 * tt))
            ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sign(np.sin(ph)) * 0.4 + np.sin(ph)) * np.minimum(1, tt / 0.1) * np.minimum(1, (d - tt) / 0.3)
        return synth(k[1], float(k[2]) if len(k) > 2 else dur_hint)
    # meme + scene sfx
    for s in SC:
        for at, name, g in meme8.sfx_of(s.get("gags", ())):
            if 0 <= at < total: add(at, snd(name), g)
        mood = s["look"][0]
        if mood == "night": add(s["start"], sfx_file("crickets"), 0.10)
    # music: one section per part, cross-faded, quieter in P7 (grief) and under the voice
    mu = np.zeros(n, np.float32)
    import json, os
    parts = json.load(open(os.path.join(r"D:\claude\episodes\EP008_numancia\02_VOICEOVER", "parts.json"), encoding="utf-8"))
    for i, p in enumerate(parts):
        a = max(0.0, p["start"] - 1.0); b = min(total, p["end"] + 1.0) if i < len(parts) - 1 else total
        y = section(b - a, p["id"], 100 + i); m = len(y); tt = np.arange(m) / SR
        y *= np.minimum(1, tt / 1.0) * np.minimum(1, (m / SR - tt) / 1.0)
        j = int(a * SR); mu[j:j + m] += y[:n - j]
    mu /= max(1e-6, np.abs(mu).max())
    gain = np.full(n, 0.16, np.float32)
    for p in parts:
        if p["id"] == "P7": gain[int(p["start"] * SR):int(p["end"] * SR)] = 0.10
    gain = _movavg(gain, int(1.5 * SR))
    env = _movavg(np.abs(v), int(0.35 * SR)); duck = 1 - 0.55 * np.clip(env / (env.max() * 0.15), 0, 1)
    tt = np.arange(n) / SR; fade = np.clip(tt / 1.5, 0, 1) * np.clip((total - tt) / 2.0, 0, 1)
    mix_ = v + fx * 0.55 + mu * gain * duck * fade
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix_, -1, 1) * 32767).astype(np.int16).tobytes())
