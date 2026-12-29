"""Narration -> word times.
    venv/Scripts/python tools/voice.py <script.txt> <narration.mp3|wav> <out timing.js>
1. cut the voice at real pauses   2. pocketsphinx on every piece, in parallel   3. map the script on the transcript
Words the recogniser missed are placed between their neighbours by syllable weight, inside speech only.
The report lists script lines with a poor match: listen to those (the narrator may have changed or skipped them)."""
import difflib, json, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
SR = 16000
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()

def two(n): return ONES[n] if n < 20 else (TENS[n // 10] + (" " + ONES[n % 10] if n % 10 else ""))
def spoken(n, year=True):
    if n < 100: return two(n)
    if year and 1100 <= n < 2000: return two(n // 100) + (" hundred" if n % 100 == 0 else (" oh " if n % 100 < 10 else " ") + two(n % 100))
    if n < 1000: return ONES[n // 100] + " hundred" + (" " + two(n % 100) if n % 100 else "")
    if n < 1000000: return spoken(n // 1000, False) + " thousand" + (" " + spoken(n % 1000, False) if n % 1000 else "")
    return spoken(n // 1000000, False) + " million" + (" " + spoken(n % 1000000, False) if n % 1000000 else "")

def tokens(w):
    """spoken tokens of one written word"""
    w = w.lower().replace("’", "'").replace(",", "")
    w = re.sub(r"\d+", lambda m: " " + spoken(int(m.group(0))) + " ", w)
    return re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)*", w)

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16)

def pieces(x, mn=0.22):
    hop = SR // 100; n = len(x) // hop
    e = np.sqrt((x[:n * hop].reshape(n, hop).astype(float) ** 2).mean(1)); db = 20 * np.log10(np.convolve(e, np.ones(3) / 3, "same") + 1)
    loud = db > np.percentile(db, 90) - 30; P = []; i = 0
    while i < n:
        if loud[i]:
            j = last = i
            while j < n and j - last < mn * 100:
                if loud[j]: last = j
                j += 1
            if last - i > 5: P.append((i / 100, (last + 1) / 100))
            i = j
        else: i += 1
    return P

def recognise(a):
    t0, pcm = a
    from pocketsphinx import Decoder
    d = Decoder(samprate=SR, loglevel="FATAL"); pad = np.zeros(SR // 5, np.int16).tobytes()
    d.start_utt(); d.process_raw(pad + pcm + pad, full_utt=True); d.end_utt(); out = []
    for s in d.seg() or []:
        w = re.sub(r"\(\d+\)$", "", s.word)
        if w[0] not in "<[+": out.append([w.lower(), t0 + s.start_frame / 100 - .2, t0 + (s.end_frame + 1) / 100 - .2])
    return out

def weight(w): return max(1, len(re.findall(r"[aeiouy]+", w))) + .1 * len(w)

def main():
    script, audio, out = sys.argv[1:4]
    x = load(audio); P = pieces(x)
    with ProcessPoolExecutor(min(6, os.cpu_count() or 2)) as ex:
        hyp = [w for r in ex.map(recognise, [(a, x[max(0, int(a * SR)):int(b * SR)].tobytes()) for a, b in P]) for w in r]
    lines = [l.strip() for l in open(script, encoding="utf-8") if l.strip() and not re.match(r"^\s*\[.*\]\s*$", l)]
    W = []; tk = []
    for li, l in enumerate(lines):
        for w in l.split():
            t = tokens(w)
            if t: W.append(dict(w=w, line=li)); tk += [(q, len(W) - 1) for q in t]
    A = [q for q, _ in tk]; B = [h[0] for h in hyp]; T = [None] * len(A)
    for i, j, n in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for k in range(n): T[i + k] = [hyp[j + k][1], hyp[j + k][2]]
    hit = [t is not None for t in T]
    # speech clock: time with the pauses removed, so missed words never land in a pause
    edge = [0]
    for a, b in P: edge.append(edge[-1] + b - a)
    def clock(t):
        for k, (a, b) in enumerate(P):
            if t < a: return edge[k]
            if t <= b: return edge[k] + t - a
        return edge[-1]
    def wall(c, end=False):
        for k, (a, b) in enumerate(P):
            if c < edge[k + 1] - 1e-6 or (end and c <= edge[k + 1] + 1e-6): return a + max(0, c - edge[k])
        return P[-1][1]
    i = 0
    while i < len(T):
        if T[i]: i += 1; continue
        j = i
        while j < len(T) and not T[j]: j += 1
        c0 = clock(T[i - 1][1]) if i else 0; c1 = clock(T[j][0]) if j < len(T) else edge[-1]
        ws = np.cumsum([0] + [weight(q) for q in A[i:j]]); ws = c0 + (max(c1, c0) - c0) * ws / ws[-1]
        for k in range(i, j): T[k] = [wall(ws[k - i]), wall(ws[k - i + 1], True)]
        i = j
    for (q, wi), t in zip(tk, T):
        w = W[wi]; w["t0"] = round(min(w.get("t0", 1e9), t[0]), 3); w["t1"] = round(max(w.get("t1", 0), t[1]), 3)
    L = []
    for li, l in enumerate(lines):
        ws = [w for w in W if w["line"] == li]; h = [hit[k] for k, (_, wi) in enumerate(tk) if W[wi]["line"] == li]
        if not ws: continue
        r = sum(h) / len(h); L.append(dict(text=l, t0=ws[0]["t0"], t1=ws[-1]["t1"], match=round(r, 2)))
        print(f"{'  ' if r >= .5 else '??'} {ws[0]['t0']:7.2f} {r:4.0%}  {l[:90]}")
    dur = round(len(x) / SR, 3)
    json.dump(dict(dur=dur, lines=L, words=W), f := open(out, "w", encoding="utf-8")) if out.endswith(".json") else open(out, "w", encoding="utf-8").write("window.TIMING=" + json.dumps(dict(dur=dur, lines=L, words=W), ensure_ascii=False) + ";\n")
    print("heard:", " ".join(B)); print(f"{len(W)} words, {sum(hit)/len(hit):.0%} matched directly, {dur} s")

if __name__ == "__main__": main()
