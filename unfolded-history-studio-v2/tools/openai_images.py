"""Batch image generation with the OpenAI Images API, driven by a JSON manifest.

    python tools/openai_images.py MANIFEST.json --dry-run          # check the plan, no API calls
    python tools/openai_images.py MANIFEST.json [--only ID,ID] [--force] [--model M] [--quality Q]

The API key is read ONLY from the environment variable OPENAI_API_KEY (never from files or
arguments, never printed). Outputs that already exist are skipped, so a run can be resumed.

Manifest:
  {"root": "..", "model": "gpt-image-2.5-sunburst", "quality": "high",
   "suffix": {"char": "...", "group": "...", "prop": "...", "bg": "..."},   # style lock per kind
   "items": [{"id": "CHAR_MAIN_01_FULL", "kind": "char", "out": "04_CHARACTER_BIBLE/.../X_v01.png",
              "size": "1024x1536", "background": "transparent", "refs": ["OTHER_ID" | "path"],
              "prompt": "..."}]}
Paths are relative to the manifest folder joined with "root". refs naming an earlier item use its
output (so order matters: an identity reference must come before the images that use it).
Transparent images are checked (a fully blank result is retried once) and an alpha-cleaned
copy "<name>_v02.png" is written next to "<name>_v01.png" (stray faint alpha breaks autocrop).
A log line per image goes to <root>/12_QC/openai_images_log.jsonl.
"""
import argparse, base64, json, os, sys, time
from pathlib import Path

import numpy as np
from PIL import Image


def clean_alpha(src, dst):
    import cv2
    im = Image.open(src).convert('RGBA'); a = np.array(im); al = a[..., 3]
    m = (al > 40).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n <= 1:
        return False
    big = st[1:, 4].max(); keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] > big * .003:
            keep[lab == i] = 1
    a[..., 3] = np.where(cv2.dilate(keep, np.ones((5, 5), np.uint8)) > 0, np.where(al < 16, 0, al), 0)
    Image.fromarray(a).save(dst); return True


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('manifest'); ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--only'); ap.add_argument('--force', action='store_true'); ap.add_argument('--model'); ap.add_argument('--quality')
    a = ap.parse_args()
    mpath = Path(a.manifest).resolve(); man = json.loads(mpath.read_text(encoding='utf-8'))
    root = (mpath.parent / man.get('root', '.')).resolve()
    model = a.model or man.get('model', 'gpt-image-2.5-sunburst'); quality = a.quality or man.get('quality', 'high')
    items = man['items']; by_id = {it['id']: it for it in items}
    want = set(a.only.split(',')) if a.only else None
    # ---- plan / validation ------------------------------------------------------------
    seen, todo, problems = set(), [], []
    for it in items:
        for r in it.get('refs', []):
            if r in by_id and r not in seen:
                problems.append(f"{it['id']}: reference {r} comes later in the manifest")
            if r not in by_id and not (root / r).is_file():
                problems.append(f"{it['id']}: reference file missing: {r}")
        seen.add(it['id'])
        out = root / it['out']
        if want and it['id'] not in want:
            continue
        if out.exists() and not a.force:
            print(f"skip  {it['id']:<28} exists"); continue
        todo.append(it)
    for p in problems: print('PROBLEM', p)
    print(f"{len(todo)} image(s) to make with {model}, quality {quality}")
    for it in todo:
        print(f"  {it['id']:<28} {it.get('size', 'auto'):>10} {it.get('background', 'opaque'):<11} refs={len(it.get('refs', []))}  -> {it['out']}")
    if a.dry_run or not todo:
        return
    if problems:
        sys.exit('fix the manifest problems first')
    key = os.environ.get('OPENAI_API_KEY')
    if not key:
        sys.exit('OPENAI_API_KEY is not set in this environment (set it yourself, then restart the session)')
    from openai import OpenAI
    client = OpenAI()  # reads OPENAI_API_KEY itself
    log = root / '12_QC' / 'openai_images_log.jsonl'; log.parent.mkdir(parents=True, exist_ok=True)
    for it in todo:
        out = root / it['out']; out.parent.mkdir(parents=True, exist_ok=True)
        prompt = it['prompt'].strip() + '\n\n' + man.get('suffix', {}).get(it.get('kind', ''), '')
        refs = [(root / by_id[r]['out']) if r in by_id else (root / r) for r in it.get('refs', [])]
        bg = it.get('background', 'opaque')
        kw = dict(model=model, prompt=prompt, size=it.get('size', 'auto'), quality=it.get('quality', quality), background=bg,
                  output_format='png' if bg == 'transparent' or out.suffix == '.png' else 'jpeg', n=1)
        for attempt in range(3):
            t0 = time.time()
            try:
                if refs:
                    files = [open(p, 'rb') for p in refs]
                    try:
                        r = client.images.edit(image=files if len(files) > 1 else files[0], **kw)
                    finally:
                        for f in files: f.close()
                else:
                    r = client.images.generate(**kw)
            except Exception as e:  # rate limit / transient / policy: report and retry, then move on
                msg = str(e)[:300]; print(f"error {it['id']}: {msg}")
                if 'content_policy' in msg or 'moderation' in msg or attempt == 2:
                    _log(log, it, model, kw, None, msg); break
                time.sleep(8 * (attempt + 1)); continue
            data = base64.b64decode(r.data[0].b64_json); out.write_bytes(data)
            if bg == 'transparent':
                v2 = out.with_name(out.name.replace('_v01', '_v02')) if '_v01' in out.name else out.with_name(out.stem + '_clean.png')
                if not clean_alpha(out, v2):
                    print(f"blank {it['id']} (fully transparent) — retrying"); out.unlink(); continue
            usage = getattr(r, 'usage', None)
            _log(log, it, model, kw, usage.model_dump() if hasattr(usage, 'model_dump') else None, None, time.time() - t0)
            print(f"ok    {it['id']:<28} {time.time() - t0:5.1f}s -> {it['out']}")
            break


def _log(path, it, model, kw, usage, err, secs=None):
    with open(path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(dict(time=time.strftime('%Y-%m-%d %H:%M:%S'), id=it['id'], out=it['out'], model=model, size=kw['size'],
                                quality=kw['quality'], background=kw['background'], usage=usage, error=err, seconds=secs), ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
