"""QC stills: one frame per shot (at 60 % of its length), rendered in parallel, laid out 5x4 per page.
    <studio .venv>/python qc_stills.py project.json [--jobs 6] [--only ID,ID]  ->  ../12_QC/stills/<id>.png + page_NN.jpg"""
import argparse, concurrent.futures as cf, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ENGINE = Path('D:/claude/unfolded-history-studio-v2')
ap = argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--jobs', type=int, default=6); ap.add_argument('--only'); a = ap.parse_args()
proj = Path(a.project).resolve(); out = proj.parent.parent / '12_QC' / 'stills'; out.mkdir(parents=True, exist_ok=True)
sc = json.loads(proj.read_text(encoding='utf-8'))['scenes']
if a.only: sc = [s for s in sc if s['id'] in a.only.split(',')]


def one(s):
    t = s['start'] + (s['end'] - s['start']) * .6; mp4 = out / f"{s['id']}.mp4"; png = out / f"{s['id']}.png"
    r = subprocess.run([sys.executable, '-m', 'engine.render', str(proj), '-o', str(mp4), '--t0', f'{t:.3f}', '--t1', f'{t + .05:.3f}', '--video-only'],
                       cwd=ENGINE, capture_output=True, text=True)
    if r.returncode: return s['id'], r.stderr[-400:]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(mp4), '-frames:v', '1', str(png)], check=True)
    mp4.unlink(); mp4.with_suffix('.mouth.json').unlink(missing_ok=True); return s['id'], None


with cf.ThreadPoolExecutor(a.jobs) as ex:
    for sid, err in ex.map(one, sc):
        if err: print('FAIL', sid, err)
if not a.only:
    W, H, C, R = 384, 216, 5, 4; f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 16)
    for pg in range(0, len(sc), C * R):
        page = Image.new('RGB', (W * C, H * R), '#111'); d = ImageDraw.Draw(page)
        for k, s in enumerate(sc[pg:pg + C * R]):
            p = out / f"{s['id']}.png"
            if not p.exists(): continue
            x, y = (k % C) * W, (k // C) * H; page.paste(Image.open(p).convert('RGB').resize((W, H)), (x, y))
            d.rectangle((x, y, x + 120, y + 22), fill='#000'); d.text((x + 4, y + 3), f"{s['id']} {s['start']:.0f}s", font=f, fill='#ff0')
        page.save(out / f'page_{pg // (C * R):02d}.jpg', quality=82)
    print('pages:', (len(sc) + C * R - 1) // (C * R))
