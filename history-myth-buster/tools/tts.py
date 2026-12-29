"""Test narration with Kokoro.  python tts.py script.txt out.wav [voice] [speed]"""
import sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
K = "D:/claude/bang-ve-tay/kokoro"
src, out = sys.argv[1:3]; voice = sys.argv[3] if len(sys.argv) > 3 else "bm_george"; speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
k = Kokoro(K + "/kokoro-v1.0.onnx", K + "/voices-v1.0.bin"); A = []; sr = 24000
for line in open(src, encoding="utf-8").read().strip().splitlines():
    a, sr = k.create(line, voice=voice, speed=speed, lang="en-gb" if voice[0] == "b" else "en-us")
    z = np.where(abs(a) > .008)[0]; A += [a[max(0, z[0] - 200):z[-1] + 1200], np.zeros(int(sr * .55), np.float32)]
x = np.concatenate([np.zeros(int(sr * .5), np.float32)] + A + [np.zeros(int(sr * 1.6), np.float32)])
sf.write(out, x, sr); print("seconds", round(len(x) / sr, 2))
