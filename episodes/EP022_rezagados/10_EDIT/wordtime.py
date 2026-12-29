# -*- coding: utf-8 -*-
"""v9 word-level timing without ASR: spoken weights (years and numbers count as they are READ) + the real pauses of the
voice pinned to the punctuation of the line. Writes 02_VOICEOVER/words.json: {line: [[char_index, word, t0, t1], ...]}.
    python wordtime.py          build + report
    t_of(line, "palabra", occ)  start time of a word / phrase inside a line
"""
import json, os, re, subprocess, sys
import numpy as np
EP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VO = os.path.join(EP, "02_VOICEOVER"); SR = 16000
U = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve".split()
D = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta", 7: "setenta", 8: "ochenta", 9: "noventa"}
C = {1: "ciento", 2: "doscientos", 3: "trescientos", 4: "cuatrocientos", 5: "quinientos", 6: "seiscientos", 7: "setecientos", 8: "ochocientos", 9: "novecientos"}


def num(n):
    if n < 30: return U[n]
    if n < 100: return D[n // 10] + (" y " + U[n % 10] if n % 10 else "")
    if n == 100: return "cien"
    if n < 1000: return C[n // 100] + (" " + num(n % 100) if n % 100 else "")
    return ("mil" if n // 1000 == 1 else num(n // 1000) + " mil") + (" " + num(n % 1000) if n % 1000 else "")


def weight(w):
    """rough syllable count of the word as spoken (+ a little per consonant cluster)"""
    w = re.sub(r"\d+", lambda m: num(int(m.group(0))), w.lower()); v = len(re.findall(r"[aeiouáéíóúü]+", w)); c = len(re.findall(r"[bcdfghjklmnñpqrstvwxyz]", w))
    return max(0.6, v + 0.12 * c)


def pauses(mn=0.10):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(VO, "voice.mp3"), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float) / 32768; hop = SR // 100; n = len(x) // hop
    e = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)); db = 20 * np.log10(np.convolve(e, np.ones(3) / 3, "same") + 1e-6)
    sil = db < np.percentile(db, 90) - 28; P = []; i = 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]: j += 1
            if j - i >= mn * 100: P.append((i / 100, j / 100))
            i = j
        else: i += 1
    return P


def align_line(text, t0, t1, P):
    W = [(m.start(), m.group(0)) for m in re.finditer(r"\S+", text)]; w = np.array([weight(a[1]) for a in W]); n = len(W)
    inner = [(p, q) for p, q in P if p > t0 + 0.12 and q < t1 - 0.12]
    brk = [i for i in range(n - 1) if re.search(r"[,.;:!?»…]$", W[i][1])]
    S = t1 - t0 - sum(q - p for p, q in inner); rate = S / w.sum()
    cum = np.concatenate([[0], np.cumsum(w)]) * rate
    sp = []; off = 0.0                      # speech clock at each pause
    for p, q in inner: sp.append(p - t0 - off); off += q - p
    # monotone matching pause <-> punctuation; cost = clock distance, unmatched long pauses / marks are penalised
    m, k = len(inner), len(brk); INF = 1e9; dp = np.full((m + 1, k + 1), INF); bt = {}
    dp[0, :] = 0
    for i in range(m + 1):
        for j in range(k + 1):
            if i == j == 0: continue
            best = INF; b = None
            if i and dp[i - 1, j] + 1.2 * (inner[i - 1][1] - inner[i - 1][0]) + 0.05 < best: best = dp[i - 1, j] + 1.2 * (inner[i - 1][1] - inner[i - 1][0]) + 0.05; b = (i - 1, j, 0)
            if j:
                pen = 0.12 if W[brk[j - 1]][1][-1] in ".:;?!" else 0.03
                if dp[i, j - 1] + pen < best: best = dp[i, j - 1] + pen; b = (i, j - 1, 0)
            if i and j:
                c = abs(sp[i - 1] - cum[brk[j - 1] + 1])
                if c < 1.1 and dp[i - 1, j - 1] + 0.5 * c < best: best = dp[i - 1, j - 1] + 0.5 * c; b = (i - 1, j - 1, 1)
            dp[i, j] = best; bt[i, j] = b
    i, j = m, k; anch = {}
    while (i, j) != (0, 0):
        a, b_, hit = bt[i, j]
        if hit: anch[brk[j - 1]] = inner[i - 1]
        i, j = a, b_
    out = []; s = 0; ts = t0
    for e_ in sorted(anch) + [n - 1]:       # between anchors: distribute by weight, leaving unmatched pauses as silence
        te = anch[e_][0] if e_ in anch else t1
        free = [(p, q) for p, q in inner if (p, q) not in anch.values() and ts < p and q < te]; sil = sum(q - p for p, q in free)
        ww = w[s:e_ + 1]; r = (te - ts - sil) / ww.sum(); c = ts
        for x in range(s, e_ + 1):
            a0 = c; c += w[x] * r
            for p, q in free:
                if a0 - 0.02 <= p < c - 0.02: 
                    if p - a0 < w[x] * r * 0.5: a0 += q - p
                    c += q - p
            out.append([W[x][0], W[x][1], round(a0, 3), round(c, 3)])
        s = e_ + 1; ts = anch[e_][1] if e_ in anch else t1
    return out, len(anch), len(brk)


_W = None
def t_of(line, phrase, occ=1):
    global _W
    if _W is None: _W = json.load(open(os.path.join(VO, "words.json"), encoding="utf-8"))
    d = _W[str(line)]; txt = d["text"]; i = -1
    for _ in range(occ): i = txt.find(phrase, i + 1)
    if i < 0: raise KeyError((line, phrase))
    best = [w for w in d["words"] if w[0] <= i][-1]; return best[2]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    T = json.load(open(os.path.join(VO, "timings.json"), encoding="utf-8"))["lines"]; P = pauses(); R = {}; A = B = 0; mx = []
    for a in T:
        w, h, b = align_line(a["text"], a["voStart"], a["voEnd"], P); R[a["line"]] = dict(text=a["text"], words=w); A += h; B += b
        L = len(a["text"])
        for c, x, t0, t1 in w: mx.append((abs(t0 - (a["voStart"] + (a["voEnd"] - a["voStart"]) * c / L)), a["line"], x))
    json.dump(R, open(os.path.join(VO, "words.json"), "w", encoding="utf-8"), ensure_ascii=False)
    mx.sort(reverse=True); print("punctuation pinned to a real pause:", A, "/", B, "| words", len(mx)); print("correction vs old method: median %.2f s, max" % np.median([m[0] for m in mx]), mx[:6])
    bad = [(k, w) for k, d in R.items() for w, v in zip(d["words"], d["words"][1:]) if v[2] < w[2]]; print("non-monotone words:", len(bad))
