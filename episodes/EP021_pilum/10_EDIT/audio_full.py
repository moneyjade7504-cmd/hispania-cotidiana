# -*- coding: utf-8 -*-
"""EP007 full mix: original voice (untouched timing) + original modal music (ducked under the voice,
softer in night/fear passages) + light SFX per scene."""
import wave, math
import numpy as np
import b01
from b01 import SR, read_audio, music, synth, bell, sfx_file, _movavg

# per-scene ambience / spot effects keyed by the shot function name: (offset s, sound, gain)
SPOT = {
    "bell_shot": [(0.7, "bell", 0.35), (1.2, "file:ding", 0.3)],
    "bells_low": [(0.1, "bell", 0.4), (1.6, "bell", 0.3)],
    "sunrise_church": [(0.9, "synth:rooster:1.2", 0.35)],
    "alarcos_shot": [(0.8, "file:clank", 0.25)],
    "fuero_shot": [(0.1, "synth:unroll:1.2", 0.4)],
    "much_to_do": [(0.0, "synth:steps:2.0", 0.3)],
    "to_fields": [(0.0, "synth:steps:4.0", 0.2)],
    "oxen_plow": [(0.0, "synth:steps:3.0", 0.2)],
    "oxen_plow_back": [(0.0, "synth:steps:3.0", 0.2)],
    "trillo": [(0.0, "synth:steps:3.0", 0.2)],
    "winnow": [(0.2, "file:whoosh", 0.2), (1.6, "file:whoosh", 0.2)],
    "chaff_wind": [(0.0, "synth:wind:3.0", 0.4)],
    "firewood": [(0.5, "file:thud", 0.3), (1.6, "file:thud", 0.3)],
    "illegal_cut": [(0.4, "file:thud", 0.3)],
    "forge": [(k * 0.7 + 0.45, "file:clank", 0.25) for k in range(7)],
    "forge_close": [(k * 0.7 + 0.45, "file:clank", 0.25) for k in range(4)],
    "mass_latin": [(0.0, "choir", 0.25)],
    "latin_puzzled": [(0.0, "choir", 0.2)],
    "sunday": [(0.2, "bell", 0.35)],
    "dance": [(0.0, "file:sting", 0.15)],
    "bonfire_night": [(0.0, "synth:fire:4.0", 0.3)],
    "fire_fear": [(0.0, "synth:fire:6.0", 0.45)],
    "help_fire": [(0.0, "synth:fire:3.0", 0.35)],
    "wolves": [(0.3, "synth:howl:1.8", 0.3)],
    "fears": [(0.6, "synth:howl:1.6", 0.2)],
    "early_bed": [(0.9, "synth:blow:0.6", 0.3)],
    "callback_blow": [(0.0, "synth:blow:2.0", 0.3)],
    "comments": [(0.2, "file:pop", 0.3), (0.6, "file:pop", 0.3), (1.0, "file:pop", 0.3)],
    "subscribe_end": [(0.2, "file:ding", 0.3)],
    "next_episode": [(0.1, "synth:page:0.6", 0.4)],
    "christmas_end": [(0.0, "bell", 0.25)],
    "words_today": [(0.2, "file:pop", 0.25)],
    "nightfall": [(0.0, "file:crickets", 0.2)],
    "winter_warmth": [(0.0, "synth:wind:4.0", 0.25)],
    "winter_cloak": [(0.0, "synth:wind:3.0", 0.3)],
}
AMB = {"night": ("file:crickets", 0.12), "candle": ("synth:fire", 0.10)}
MUSIC_GAIN = {"night": 0.07, "candle": 0.08, "paper": 0.12, "day": 0.13, "warm": 0.12, "sepia": 0.1}

def choir(dur):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for f in (146.8, 220.0, 293.7):
        for v in range(4):
            df = f * (1 + 0.004 * (v - 1.5)); y += np.sin(2 * np.pi * df * t) + 0.4 * np.sin(4 * np.pi * df * t)
    env = np.minimum(1, t / 1.0) * np.minimum(1, (dur - t) / 1.0)
    return (y * env / np.abs(y).max()).astype(np.float32)

def _sound(name, dur_hint):
    k = name.split(":")
    if k[0] == "file": return sfx_file(k[1])
    if k[0] == "bell": return bell(4.0)
    if k[0] == "choir": return choir(max(2.0, dur_hint))
    return synth(k[1], float(k[2]) if len(k) > 2 else dur_hint)

def build(out_wav, SC, total):
    import full
    n = int(total * SR)
    vo = read_audio(b01.VOICE, 0, total)[:n]; v = np.zeros(n, np.float32); v[:len(vo)] = vo
    fx = np.zeros(n, np.float32)
    def add(at, a, g):
        a = a / max(1e-6, np.abs(a).max()) * g
        i = int(max(0, at) * SR); m = min(len(a), n - i)
        if m > 0: fx[i:i + m] += a[:m]
    # batch 1 keeps its approved sound design
    for at, name, g in b01.sfx_list():
        if at < SC[19]["start"] + SC[19]["D"]:
            kind = name.split(":")
            add(at, sfx_file(kind[1]) if kind[0] == "file" else synth(kind[1], float(kind[2])), g)
    mg = np.full(n, 0.13, np.float32)
    looks = {}
    for i, (end, fn, look) in enumerate(full.PARTS):
        s = SC[20 + i]; looks[s["id"]] = look
        name = getattr(fn, "__name__", "")
        for off, snd, g in SPOT.get(name, []):
            if off < s["D"]: add(s["start"] + off, _sound(snd, s["D"]), g)
        mood = look[0]
        if mood in AMB:
            snd, g = AMB[mood]
            add(s["start"], _sound(snd, s["D"]) if snd.startswith("file") else synth(snd.split(":")[1], s["D"]), g)
        a, b = int(s["start"] * SR), int((s["start"] + s["D"]) * SR)
        mg[a:b] = MUSIC_GAIN.get(mood, 0.12)
    mg = _movavg(mg, int(1.5 * SR))
    mu = music(total)[:n]; tt = np.arange(n) / SR
    env = _movavg(np.abs(v), int(0.35 * SR)); duck = 1 - 0.5 * np.clip(env / (env.max() * 0.15), 0, 1)
    fade = np.clip(tt / 2.0, 0, 1) * np.clip((total - tt) / 2.0, 0, 1)
    mix_ = v + fx * 0.5 + mu * mg * duck * fade
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix_, -1, 1) * 32767).astype(np.int16).tobytes())
