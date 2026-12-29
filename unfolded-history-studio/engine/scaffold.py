"""Build an engine project.json from aligned narration + a simple scene plan.

    python -m engine.scaffold timings.json plan.csv -o project.json --audio mix.wav --voice vo.wav --srt subtitles.srt

plan.csv columns (UTF-8, header row required; only scene_id, line, background are mandatory):
  scene_id    S001, S002, ...
  line        narration line number from timings.json ("5"), or a range ("5-6"). Several rows
              with the same line split that line's time into equal parts, cut between words.
  background  image path (relative to the project file), or paint:recipe.json to draw it in code (engine.paint)
  camera      push | pull | pan_lr | pan_rl | push_left | push_right | static | map_zoom
              (blank = rotate through push, pan_lr, pull, pan_rl so shots never repeat)
  fx          presets separated by spaces, optional parameters after "@":
                sea  harbor  trees  birds  motes  dust  lamp@x:y  fire@x:y
                smoke@x:y;x:y;...  citysmoke@x:y;...   (x, y = fractions of the frame)
  label       Spanish on-screen label (date, name, place)
  extra       JSON merged into the scene (layers, faces, fx...), e.g. {"layers":[...]}
Everything is plain JSON afterwards: refine characters, faces and puppets by hand.
"""
import argparse, csv, json, sys
from pathlib import Path

CAMERA = {
    'push': {'zoom_start': 1.0, 'zoom': 1.07},
    'pull': {'zoom_start': 1.08, 'zoom': 1.0},
    'pan_lr': {'zoom_start': 1.08, 'zoom': 1.08, 'focus_x': 0.0, 'focus_x_end': 1.0},
    'pan_rl': {'zoom_start': 1.08, 'zoom': 1.08, 'focus_x': 1.0, 'focus_x_end': 0.0},
    'push_left': {'zoom_start': 1.0, 'zoom': 1.1, 'focus_x': 0.25},
    'push_right': {'zoom_start': 1.0, 'zoom': 1.1, 'focus_x': 0.75},
    'static': {'zoom_start': 1.0, 'zoom': 1.0},
    'map_zoom': {'zoom_start': 1.0, 'zoom': 1.2},
}
ROTATE = ['push', 'pan_lr', 'pull', 'pan_rl']


def pts(arg):
    out = []
    for p in (arg or '').split(';'):
        if ':' in p:
            x, y = p.split(':')[:2]; out.append([float(x), float(y)])
    return out


def fx_presets(spec, seed):
    fx = []
    for tok in (spec or '').split():
        name, _, arg = tok.partition('@'); P = pts(arg)
        if name == 'sea':
            fx.append({'type': 'water', 'box': [0, .45, 1, 1], 'mask': 'blue', 'amp': .0022, 'wavelength': .018, 'speed': 1.5})
        elif name == 'harbor':
            fx.append({'type': 'water', 'box': [0, 0, 1, 1], 'mask': 'blue', 'amp': .002, 'wavelength': .016, 'speed': 1.4})
        elif name == 'trees':
            fx.append({'type': 'sway', 'box': [0, 0, 1, .8], 'mask': 'green', 'amp': .0035, 'speed': 1.7, 'seed': seed})
        elif name == 'birds':
            fx.append({'type': 'birds', 'count': 3, 'y': [.05, .22], 'speed': .05, 'size': .011, 'color': '#2e2a28', 'seed': seed})
        elif name == 'motes':
            fx.append({'type': 'motes', 'box': [.05, .1, .95, .9], 'count': 16, 'size': .003, 'color': '#ffe39a', 'alpha': .55, 'front': True, 'seed': seed})
        elif name == 'dust':
            fx.append({'type': 'motes', 'box': [0, .4, 1, 1], 'count': 24, 'size': .0035, 'color': '#d9c7a4', 'alpha': .45, 'front': True, 'seed': seed})
        elif name in ('lamp', 'fire'):
            for x, y in P or [[.5, .5]]:
                fx.append({'type': 'glow', 'x': x, 'y': y, 'r': .3 if name == 'lamp' else .4, 'color': '#ffa040' if name == 'lamp' else '#ff7a2a',
                           'strength': .35 if name == 'lamp' else .45, 'front': True, 'seed': seed})
        elif name == 'smoke':
            fx.append({'type': 'smoke', 'points': [[x, y, 1] for x, y in P], 'rate': 9, 'life': 5, 'size': .03, 'rise': .06, 'drift': .02, 'alpha': .85,
                       'color': '#5e5853', 'color_top': '#cfc9c1'})
        elif name == 'citysmoke':
            fx.append({'type': 'smoke', 'points': [[x, y, 1.2] for x, y in P], 'rate': 5, 'life': 5, 'size': .02, 'rise': .045, 'drift': .014, 'alpha': .65,
                       'color': '#5a5552', 'color_top': '#a9a39c'})
        elif name:
            raise ValueError(f'unknown fx preset "{name}"')
    return fx


def split_words(text, n):
    """Character fractions where a line can be cut into n parts between words."""
    words = text.split(); tot = len(text) or 1; cuts = []; pos = 0; targets = [k / n for k in range(1, n)]
    for w in words[:-1]:
        pos += len(w) + 1
        if targets and pos / tot >= targets[0]:
            cuts.append(pos / tot); targets.pop(0)
    while len(cuts) < n - 1:
        cuts.append((len(cuts) + 1) / n)
    return cuts


def build(timings, plan, audio, voice, srt):
    T = json.loads(Path(timings).read_text(encoding='utf-8')); lines = {r['line']: r for r in T['lines']}
    rows = list(csv.DictReader(Path(plan).open(encoding='utf-8-sig')))
    groups = []
    for r in rows:
        a, _, b = r['line'].strip().partition('-'); a = int(a); b = int(b or a)
        if groups and groups[-1][0] == (a, b):
            groups[-1][1].append(r)
        else:
            groups.append(((a, b), [r]))
    expect = 1; scenes = []; k = 0
    for (a, b), rs in groups:
        if a != expect:
            raise ValueError(f'plan skips or repeats lines: expected line {expect}, got {a}')
        expect = b + 1
        s0, s1 = lines[a]['start'], lines[b]['end']
        if len(rs) == 1:
            bounds = [s0, s1]
        else:
            v0, v1 = lines[a]['voStart'], lines[b]['voEnd']
            text = ' '.join(lines[i]['text'] for i in range(a, b + 1))
            bounds = [s0] + [round(v0 + (v1 - v0) * c, 3) for c in split_words(text, len(rs))] + [s1]
        for i, r in enumerate(rs):
            cam = (r.get('camera') or '').strip() or ROTATE[k % len(ROTATE)]
            sc = {'id': r['scene_id'].strip(), 'start': bounds[i], 'end': bounds[i + 1], 'background': r['background'].strip()}
            sc.update(CAMERA[cam])
            fx = fx_presets(r.get('fx'), k + 1)
            if fx:
                sc['fx'] = fx
            if (r.get('label') or '').strip():
                sc['label'] = r['label'].strip()
            if (r.get('extra') or '').strip():
                extra = json.loads(r['extra'])
                if 'fx' in extra:
                    sc['fx'] = sc.get('fx', []) + extra.pop('fx')
                sc.update(extra)
            scenes.append(sc); k += 1
    if expect != len(lines) + 1:
        raise ValueError(f'plan ends at line {expect - 1}, narration has {len(lines)} lines')
    scenes[0]['start'] = 0.0; scenes[-1]['end'] = T['total']
    return {'width': 1920, 'height': 1080, 'fps': 25, 'language': 'es', 'audio': audio, 'lip_audio': voice, 'lip': 'rhubarb',
            'subtitles': srt, 'scenes': scenes}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('timings'); ap.add_argument('plan'); ap.add_argument('-o', '--out', required=True)
    ap.add_argument('--audio', required=True); ap.add_argument('--voice', required=True); ap.add_argument('--srt', required=True)
    a = ap.parse_args(); proj = build(a.timings, a.plan, a.audio, a.voice, a.srt)
    Path(a.out).write_text(json.dumps(proj, ensure_ascii=False, indent=1), encoding='utf-8')
    d = [s['end'] - s['start'] for s in proj['scenes']]
    print(f'{a.out}: {len(d)} scenes, {proj["scenes"][-1]["end"]:.1f} s, shot length {min(d):.1f}–{max(d):.1f} s (avg {sum(d) / len(d):.1f} s)')
