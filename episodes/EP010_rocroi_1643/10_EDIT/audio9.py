# -*- coding: utf-8 -*-
"""EP009 mix: voice (untouched) + Renaissance-flavoured score per part (drone + fife over a field drum, march in the
battle parts, slow modal lament for the captivity) ducked under the voice + scene SFX: arquebus volleys, cannon,
hoofbeats, night crickets, wind. v5 upgrade: gunfire is synthesised (crack + thump + tail), not a sample."""
import math, os, json, wave
import numpy as np
import audio8
from b01 import SR, read_audio, sfx_file, synth, _movavg

EP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
audio8.SCORE.update({"P0": (92, "phrygian", 0.9, 0.5, 0.9, 73.4), "P1": (84, "dorian", 0.4, 0.7, 0.6, 73.4), "P2": (88, "aeolian", 0.5, 0.5, 0.7, 69.3),
                     "P3": (100, "dorian", 0.8, 0.8, 0.6, 73.4), "P4": (70, "phrygian", 0.3, 0.3, 0.9, 65.4), "P5": (112, "phrygian", 1.0, 0.7, 0.8, 73.4),
                     "P6": (80, "aeolian", 0.5, 0.4, 0.9, 65.4), "P7": (60, "aeolian", 0.0, 0.5, 1.0, 65.4), "P8": (96, "dorian", 0.6, 0.8, 0.6, 73.4)})

GUN_SHOTS = {"h_mosquetes": 3, "h_cuadro": 4, "h_carga1": 3, "h_otra": 3, "todo_se_torcia": 2, "sitio": 3, "deshecha": 4, "esquinas": 6, "gran_cuadro": 5, "lo_que_vino": 4, "aguanto": 5, "una_y_otra": 4, "varios_lados": 5, "rechazados": 3, "mantenian": 4, "disparos": 3, "contra_duque": 3, "sin_cuartel": 4, "destroza": 3, "isenburg_hundido": 4, "carga_enghien": 2, "dunas": 2, "siguieron": 2}


def gunshot(seed=0):
    rng = np.random.default_rng(seed); n = int(0.9 * SR); t = np.arange(n) / SR
    crack = rng.normal(0, 1, n) * np.exp(-t * 60)
    thump = np.sin(2 * np.pi * (90 * np.exp(-t * 10) + 40) * t) * np.exp(-t * 12) * 0.8
    tail = _movavg(rng.normal(0, 1, n), 60) * np.exp(-t * 4) * 2.5
    return crack + thump + tail


def build(out_wav, SC, total):
    n = int(total * SR)
    vo = read_audio(os.path.join(EP, "02_VOICEOVER", "voice.wav"), 0, total)[:n]; v = np.zeros(n, np.float32); v[:len(vo)] = vo
    fx = np.zeros(n, np.float32)
    def add(at, a, g):
        a = a / max(1e-6, np.abs(a).max()) * g; i = int(max(0, at) * SR); m = min(len(a), n - i)
        if m > 0: fx[i:i + m] += a[:m]
    def snd(name, dur_hint=2.0):
        k = name.split(":")
        if k[0] == "file": return sfx_file(k[1])
        return synth(k[1], float(k[2]) if len(k) > 2 else dur_hint)
    import meme8
    rng = np.random.default_rng(9)
    for s in SC:
        for at, name, g in meme8.sfx_of(s.get("gags", ())):
            if 0 <= at < total: add(at, snd(name), g)
        if s["look"][0] == "night": add(s["start"], sfx_file("crickets"), 0.10)
        k = GUN_SHOTS.get(s["name"])
        if k:
            for j in range(k):
                add(s["start"] + 0.4 + j * s["D"] / max(1, k) + rng.uniform(0, 0.3), gunshot(j + int(s["start"])), 0.32)
    mu = np.zeros(n, np.float32)
    parts = json.load(open(os.path.join(EP, "02_VOICEOVER", "parts.json"), encoding="utf-8"))
    for i, p in enumerate(parts):
        a = max(0.0, p["start"] - 1.0); b = min(total, p["end"] + 1.0) if i < len(parts) - 1 else total
        y = audio8.section(b - a, p["id"], 200 + i); m = len(y); tt = np.arange(m) / SR
        y *= np.minimum(1, tt / 1.0) * np.minimum(1, (m / SR - tt) / 1.0)
        j = int(a * SR); mu[j:j + m] += y[:n - j]
    mu /= max(1e-6, np.abs(mu).max())
    gain = np.full(n, 0.16, np.float32)
    for p in parts:
        if p["id"] in ("P7",): gain[int(p["start"] * SR):int(p["end"] * SR)] = 0.11
        if p["id"] in ("P5",): gain[int(p["start"] * SR):int(p["end"] * SR)] = 0.19
    gain = _movavg(gain, int(1.5 * SR))
    env = _movavg(np.abs(v), int(0.35 * SR)); duck = 1 - 0.55 * np.clip(env / (env.max() * 0.15), 0, 1)
    tt = np.arange(n) / SR; fade = np.clip(tt / 1.5, 0, 1) * np.clip((total - tt) / 2.0, 0, 1)
    mix_ = v + fx * 0.55 + mu * gain * duck * fade
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix_, -1, 1) * 32767).astype(np.int16).tobytes())
