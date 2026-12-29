"""Motion QC: short clips of chosen moments, tiled side by side as a GIF-like strip of frames.
    python motion_check.py project.json SC01:1.5 SC08:2.0 ...  ->  qc_motion/<id>.png (4 frames 0.4 s apart)"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image
ENGINE = Path('D:/claude/unfolded-history-studio-v2'); proj = Path(sys.argv[1]).resolve(); out = proj.parent / 'qc_motion'; out.mkdir(exist_ok=True)
sc = {s['id']: s for s in json.loads(proj.read_text(encoding='utf-8'))['scenes']}
for arg in sys.argv[2:]:
    sid, at = arg.split(':'); s = sc[sid]; t0 = s['start'] + float(at); mp4 = out / f'{sid}.mp4'
    subprocess.run([sys.executable, '-m', 'engine.render', str(proj), '-o', str(mp4), '--t0', f'{t0:.3f}', '--t1', f'{t0 + 1.3:.3f}', '--video-only'], cwd=ENGINE, check=True, capture_output=True)
    fr = []
    for k in range(4):
        png = out / f'{sid}_{k}.png'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{k * .4:.2f}', '-i', str(mp4), '-frames:v', '1', str(png)], check=True); fr.append(Image.open(png).convert('RGB').resize((640, 360)))
    strip = Image.new('RGB', (1280, 720)); [strip.paste(f, ((k % 2) * 640, (k // 2) * 360)) for k, f in enumerate(fr)]; strip.save(out / f'{sid}.jpg', quality=85); print(out / f'{sid}.jpg')
