"""Align a script to its recorded narration: one line of text -> one timed segment.

    python -m engine.align SCRIPT.txt VOICE.wav -o OUT_DIR [--min-pause 0.12]

SCRIPT.txt: one narration line per row (blank rows ignored; leading "12." numbering and
"S012 |" prefixes are stripped). The voice should be the clean narration (no music).

How it works: speech/silence is measured every 10 ms; every pause is a candidate cut.
Dynamic programming picks one cut between consecutive lines so each line's duration
matches its length in characters (speaking rate estimated from the whole file) while
preferring long pauses. If the narrator ran two lines together, weaker energy dips inside
speech are used as a fallback. Output:
    timings.json   [{"line", "text", "voStart", "voEnd", "start", "end"}] (+ "total")
    subtitles.srt  captions split to <= 2 rows of <= 42 characters, timed by characters
    align_report.md  lines whose duration looks suspicious (check them by ear)
"""
import argparse, json, re, subprocess, tempfile, wave
from pathlib import Path
import numpy as np


def read_script(path):
    lines = []
    for raw in Path(path).read_text(encoding='utf-8-sig').splitlines():
        t = re.sub(r'^\s*(S\d+[a-z]?\s*[|:]\s*|\d+[.)]\s+)', '', raw).strip()
        if t:
            lines.append(t)
    return lines


def load_wav(path, sr=16000):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / 'v.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(path), '-ac', '1', '-ar', str(sr), '-c:a', 'pcm_s16le', str(out)], check=True)
        with wave.open(str(out)) as f:
            return np.frombuffer(f.readframes(f.getnframes()), '<i2').astype(np.float32) / 32768, sr


def spoken_digits(m):
    """Approximate letters a Spanish narrator says for a number (1453 -> ~30)."""
    d = m.group(0)
    if len(d) == 4:
        return 'x' * 30
    return 'x' * (7 * len(d))


def weight(text):
    """Spoken length proxy: letters (numbers and roman numerals expanded) + punctuation pauses."""
    t = re.sub(r'\d+', spoken_digits, text)
    t = re.sub(r'(?=[IVXLC]{1,5})[IVXLC]+', 'xxxxxx', t)
    letters = len(re.sub(r'[^\wáéíóúüñÁÉÍÓÚÜÑ]', '', t))
    return letters + 6 * len(re.findall(r'[,;:]', text)) + 9 * len(re.findall(r'[.…!?]', text)) + 4


def align(lines, x, sr, min_pause=.12):
    hop = int(sr * .01); n = len(x) // hop
    e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    db = 20 * np.log10(e + 1e-9); ref = np.percentile(db, 95)
    sil = db < max(ref - 32, -55)
    sm = np.convolve(sil.astype(float), np.ones(5) / 5, 'same') > .5   # ignore 1-2 frame clicks
    T = n * .01
    # speech bounds
    sp = np.where(~sm)[0]
    if not len(sp):
        raise ValueError('No speech found in the voice file')
    v0, v1 = sp[0] * .01, (sp[-1] + 1) * .01
    # pauses -> candidates (start, end, strength)
    cands = []; i = 0
    while i < n:
        if sm[i]:
            j = i
            while j < n and sm[j]:
                j += 1
            a, b = i * .01, j * .01
            if b - a >= min_pause and a > v0 and b < v1:
                cands.append((a, b, b - a))
            i = j
        else:
            i += 1
    N = len(lines)
    if len(cands) < 3 * (N - 1):  # fallback: energy dips inside speech
        env = np.convolve(db, np.ones(7) / 7, 'same')
        for k in range(5, n - 5):
            if not sm[k] and env[k] == env[k - 5:k + 6].min() and env[k] < ref - 14 and v0 < k * .01 < v1:
                cands.append((k * .01 - .02, k * .01 + .02, -.25))  # weak: penalised
        cands.sort()
    M = len(cands)
    if M < N - 1:
        raise ValueError(f'Only {M} possible cut points for {N} lines; check the script matches the voice')
    wts = np.array([weight(t) for t in lines], float)
    speech_total = (v1 - v0) - sum(c[2] for c in cands if c[2] >= min_pause) * .5
    rate = speech_total / wts.sum()
    exp = wts * rate
    mids = np.array([(c[0] + c[1]) / 2 for c in cands]); ends = np.array([c[1] for c in cands]); starts = np.array([c[0] for c in cands])
    strength = np.array([c[2] for c in cands])
    bonus = np.clip(strength, 0, .8) * 3.0
    INF = 1e18
    # cost[i][k]: best cost with line i ending at candidate k (lines 0..i placed)
    prev_cost = np.full(M, INF); back = np.zeros((N - 1, M), int)
    d = starts - v0
    prev_cost = ((d - exp[0]) / (exp[0] * .35 + .25)) ** 2 - bonus
    back[0] = -1
    for i in range(1, N - 1):
        dur = starts[None, :] - ends[:, None]          # prev k -> this k
        c = prev_cost[:, None] + ((dur - exp[i]) / (exp[i] * .35 + .25)) ** 2 - bonus[None, :]
        c[dur <= .15] = INF
        back[i] = np.argmin(c, axis=0); prev_cost = c[back[i], np.arange(M)]
    last = (v1 - ends - exp[N - 1]) / (exp[N - 1] * .35 + .25)
    final = prev_cost + last ** 2
    k = int(np.argmin(final)); path = [k]
    for i in range(N - 2, 0, -1):
        k = int(back[i][k]); path.append(k)
    path = path[::-1]
    out = []; s_prev = v0
    for i, t in enumerate(lines):
        if i < N - 1:
            c = cands[path[i]]; vo_end = c[0]
        else:
            vo_end = v1
        out.append({'line': i + 1, 'text': t, 'voStart': round(s_prev, 3), 'voEnd': round(vo_end, 3), 'expected': round(float(exp[i]), 2)})
        if i < N - 1:
            s_prev = c[1]
    # scene cuts: just before each new line starts (inside the pause), first at 0, last at T
    for i, r in enumerate(out):
        r['start'] = 0.0 if i == 0 else out[i - 1]['end']
        if i == N - 1:
            r['end'] = round(T, 3)
        else:
            gap = out[i + 1]['voStart'] - r['voEnd']
            r['end'] = round(out[i + 1]['voStart'] - min(.12, gap * .4), 3)
    return out, round(T, 3)


def wrap(text, width=42):
    words = text.split(); rows = ['']
    for w_ in words:
        if len(rows[-1]) + len(w_) + 1 > width and rows[-1]:
            rows.append(w_)
        else:
            rows[-1] = (rows[-1] + ' ' + w_).strip()
    return rows


def caption_chunks(text, width=42):
    """Split one line into captions of at most 2 rows, cutting at punctuation when possible."""
    if len(wrap(text, width)) <= 2:
        return [text]
    parts = re.split(r'(?<=[,;:.…!?])\s+', text); chunks = ['']
    for p in parts:
        cand = (chunks[-1] + ' ' + p).strip()
        if len(wrap(cand, width)) <= 2:
            chunks[-1] = cand
        else:
            if chunks[-1]:
                chunks.append(p)
            else:
                chunks[-1] = p
    final = []
    for c in chunks:  # still too long: cut by words
        rows = wrap(c, width)
        while len(rows) > 2:
            final.append(' '.join(rows[:2])); rows = rows[2:]
        final.append(' '.join(rows))
    return [c for c in final if c]


def srt(rows):
    def ts(t):
        ms = int(round(t * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    out = []; n = 1
    for r in rows:
        chunks = caption_chunks(r['text']); a, b = r['voStart'], r['voEnd']
        tot = sum(len(c) for c in chunks) or 1; t = a
        for c in chunks:
            d = (b - a) * len(c) / tot
            out.append(f'{n}\n{ts(t)} --> {ts(t + d)}\n' + '\n'.join(wrap(c)) + '\n'); n += 1; t += d
    return '\n'.join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('script'); ap.add_argument('voice'); ap.add_argument('-o', '--out', required=True)
    ap.add_argument('--min-pause', type=float, default=.12); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    lines = read_script(a.script); x, sr = load_wav(a.voice)
    rows, T = align(lines, x, sr, a.min_pause)
    (out / 'timings.json').write_text(json.dumps({'total': T, 'lines': rows}, ensure_ascii=False, indent=1), encoding='utf-8')
    (out / 'subtitles.srt').write_text(srt(rows), encoding='utf-8')
    warn = []
    for r in rows:
        d = r['voEnd'] - r['voStart']
        if d < .45 * r['expected'] or d > 1.9 * r['expected'] + .4:
            warn.append(f"- Dòng {r['line']}: {d:.2f} s (dự kiến ~{r['expected']:.2f} s) — nghe lại: “{r['text'][:60]}”")
    rep = [f'# Căn kịch bản với giọng đọc', f'- {len(rows)} dòng, giọng dài {T:.2f} s', '', '## Dòng cần nghe lại' if warn else '## Dòng cần nghe lại: không có', *warn]
    (out / 'align_report.md').write_text('\n'.join(rep) + '\n', encoding='utf-8')
    print('\n'.join(rep))


if __name__ == '__main__':
    import sys; sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    main()
