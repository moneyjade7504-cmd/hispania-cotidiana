"""Second pass: forced alignment. Every script word gets a time measured in the voice, not guessed.
    venv/Scripts/python tools/align.py <narration> <timing.js> [words.json]
Run after voice.py. Reads timing.js, splits the voice at real pauses into runs of words, forces the recogniser to follow the
script inside each run, writes timing.js back. words.json = {"word": "PH ON ES"} for names the dictionary lacks.
Runs that fail keep the first-pass times and are listed."""
import json, re, sys, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from voice import load, pieces, tokens, SR

def run(a):
    k, t0, pcm, toks, extra = a
    from pocketsphinx import Decoder
    d = Decoder(samprate=SR, loglevel="FATAL", lm=None, beam=1e-80, wbeam=1e-60, pbeam=1e-80); miss = []
    for q in dict.fromkeys(toks):
        if q in extra: d.add_word(q, extra[q], True)
        elif d.lookup_word(q) is None: miss.append(q)
    if miss: return k, None, miss
    why = "no path"
    for pad in (0, .15, .3, .5):   # a little silence round the piece rescues runs cut tight on a consonant
        try:
            z = (np.random.default_rng(1).normal(0, 6, int(pad * SR))).astype(np.int16).tobytes()
            d.set_align_text(" ".join(toks)); d.start_utt(); d.process_raw(z + pcm + z, full_utt=True); d.end_utt()
            S = [(re.sub(r"\(\d+\)$", "", s.word), t0 - pad + s.start_frame / 100, t0 - pad + (s.end_frame + 1) / 100) for s in d.seg() or [] if s.word[0] not in "<[+("]
            if [s[0] for s in S] == toks: return k, S, []
            why = "got: " + " ".join(s[0] for s in S)
        except Exception as e: why = str(e)
    return k, None, [why]

def main():
    audio, tj = sys.argv[1:3]; extra = json.load(open(sys.argv[3], encoding="utf-8")) if len(sys.argv) > 3 else {}
    TM = json.loads(open(tj, encoding="utf-8").read().removeprefix("window.TIMING=").rstrip().rstrip(";")); W = TM["words"]; x = load(audio); P = pieces(x, .3)
    # cut points = pauses that fall between two sentences/clauses by the first pass
    runs = []; cur = [0]
    for i in range(1, len(W)):
        end = re.search(r"[.?!:]$", W[i - 1]["w"]); gap = [((b + a) / 2) for (_, b), (a, _) in zip(P, P[1:]) if b >= W[i - 1]["t0"] - .1 and a <= W[i]["t1"] + .1 and a - b > .3]
        if end and gap: runs.append((cur, gap[0] if len(gap) == 1 else min(gap, key=lambda g: abs(g - (W[i - 1]["t1"] + W[i]["t0"]) / 2)))); cur = []
        cur.append(i)
    runs.append((cur, TM["dur"])); jobs = []; a = 0; owner = {}
    for k, (idx, b) in enumerate(runs):
        tk = [(q, i) for i in idx for q in tokens(W[i]["w"])]; owner[k] = [i for _, i in tk]; jobs.append((k, a, x[int(a * SR):int(b * SR)].tobytes(), [q for q, _ in tk], extra)); a = b
    ok = 0; bad = []; moved = []
    with ProcessPoolExecutor(8) as ex:
        for k, S, miss in ex.map(run, jobs, chunksize=4):
            if not S: bad.append((jobs[k][1], " ".join(jobs[k][3])[:90], miss)); continue
            new = {}
            for i, (_, s, e) in zip(owner[k], S): new[i] = (min(new.get(i, (9e9,))[0], s), e)
            for i, (s, e) in new.items(): moved.append(abs(W[i]["t0"] - s)); W[i]["t0"], W[i]["t1"], W[i]["ok"] = round(s, 3), round(e, 3), 1
            ok += len(new)
    for li, L in enumerate(TM["lines"]):
        ws = [w for w in W if w["line"] == li]; L["t0"], L["t1"] = ws[0]["t0"], ws[-1]["t1"]
    for u, v in zip(W, W[1:]):
        if v["t0"] < u["t0"]: print("order!", u["w"], v["w"], u["t0"])
    open(tj, "w", encoding="utf-8").write("window.TIMING=" + json.dumps(TM, ensure_ascii=False) + ";\n")
    for t, s, m in bad: print(f"?? {t:7.2f} {m} {s}")
    print(f"{len(runs)} runs, {ok}/{len(W)} words measured, median correction {np.median(moved):.3f} s, 95% {np.percentile(moved,95):.2f} s, largest {max(moved):.2f} s")
if __name__ == "__main__": main()
