"""QC stills: one frame from the middle of each scene -> qc/<id>.png + qc/sheet.jpg.
Run from the engine folder's venv:  python -I stills.py project_ink_p0.json"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image

ENGINE = Path('D:/claude/unfolded-history-studio-v2')
proj = Path(sys.argv[1]).resolve(); out = proj.parent / 'qc'; out.mkdir(exist_ok=True)
sc = json.loads(proj.read_text(encoding='utf-8'))['scenes']
tiles = []
for s in sc:
    t = s['start'] + (s['end'] - s['start']) * .6; mp4 = out / f"{s['id']}.mp4"; png = out / f"{s['id']}.png"
    subprocess.run([sys.executable, '-m', 'engine.render', str(proj), '-o', str(mp4), '--t0', f'{t:.3f}', '--t1', f'{t + .05:.3f}', '--video-only'], cwd=ENGINE, check=True, capture_output=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(mp4), '-frames:v', '1', str(png)], check=True)
    mp4.unlink(); mp4.with_suffix('.mouth.json').unlink(missing_ok=True); tiles.append(png)
W, H = 640, 360; cols = 3; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (W * cols, H * rows), '#111')
for i, p in enumerate(tiles): sheet.paste(Image.open(p).convert('RGB').resize((W, H)), ((i % cols) * W, (i // cols) * H))
sheet.save(out / 'sheet.jpg', quality=88); print(out / 'sheet.jpg')
