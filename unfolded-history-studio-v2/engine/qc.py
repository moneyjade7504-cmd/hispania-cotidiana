"""Automatic QC for a rendered episode.

    python -m engine.qc PROJECT.json VIDEO.mp4 [-o QC_DIR]

Writes QC_DIR/qc_auto.md and one contact sheet per 12 scenes (start / middle / end frame of
each scene, labelled with the scene id). Checks: missing files, scene timeline, video/audio
duration, loudness (target -16..-14 LUFS, true peak <= -1 dBTP), black frames, silences,
and *frozen picture* longer than 2 s (a scene with no motion at all).
"""
import argparse, json, re, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def _ff(args):
    return subprocess.run(['ffmpeg', '-hide_banner', '-nostats'] + args, capture_output=True, text=True, encoding='utf-8', errors='replace').stderr


def _font(n):
    for f in ('arialbd.ttf', 'DejaVuSans-Bold.ttf', 'arial.ttf'):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            pass
    return ImageFont.load_default()


def files_used(cfg):
    out = [cfg['audio']] + ([cfg['subtitles']] if cfg.get('subtitles') else []) + ([cfg['lip_audio']] if cfg.get('lip_audio') else [])
    for s in cfg['scenes']:
        out.append(s['background'][6:] if s['background'].startswith('paint:') else s['background'])
        for L in s.get('layers', []):
            if L.get('image'):
                out.append(L['image'])
            if isinstance(L.get('puppet'), str):
                out.append(L['puppet'])
        for a in s.get('actors', []):
            out.append(a['rig'])
    return out


def run(project, video, outdir):
    project = Path(project).resolve(); root = project.parent; cfg = json.loads(project.read_text(encoding='utf-8'))
    video = Path(video).resolve(); outdir = Path(outdir or video.with_name(video.stem + '_qc')); outdir.mkdir(parents=True, exist_ok=True)
    issues, notes = [], []
    for f in files_used(cfg):
        if not (root / f).exists():
            issues.append(f'Thiếu file: `{f}`')
    sc = cfg['scenes']
    for i, s in enumerate(sc):
        d = s['end'] - s['start']
        if i and abs(s['start'] - sc[i - 1]['end']) > 1e-5:
            issues.append(f"{s.get('id', i)}: hở/chồng thời gian với cảnh trước")
        if d < 1.0:
            notes.append(f"{s.get('id', i)}: cảnh rất ngắn ({d:.2f} s)")
        if not (s.get('layers') or s.get('actors') or s.get('faces') or s.get('fx')) and s.get('zoom', 1.04) == 1 and 'focus_x_end' not in s:
            notes.append(f"{s.get('id', i)}: không có lớp/hiệu ứng/chuyển máy nào")
    probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(video)], capture_output=True, text=True).stdout.strip()
    vdur = float(probe or 0)
    if abs(vdur - sc[-1]['end']) > .15:
        issues.append(f'Thời lượng video {vdur:.2f} s ≠ timeline {sc[-1]["end"]:.2f} s')
    log = _ff(['-i', str(video), '-af', 'ebur128=peak=true,silencedetect=n=-45dB:d=1.2', '-vf', 'blackdetect=d=0.4,freezedetect=n=0.0008:d=2', '-f', 'null', '-'])
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', log); P = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', log)
    lufs = float(I[-1]) if I else None; peak = float(P[-1]) if P else None
    if lufs is None or not (-16.5 <= lufs <= -13.5):
        issues.append(f'Độ to {lufs} LUFS (mục tiêu −16…−14)')
    if peak is None or peak > -1.0:
        issues.append(f'True peak {peak} dBTP (mục tiêu ≤ −1)')
    for m in re.finditer(r'black_start:([\d.]+) black_end:([\d.]+)', log):
        issues.append(f'Khung đen {float(m[1]):.2f}–{float(m[2]):.2f} s')
    for m in re.finditer(r'silence_start: ([\d.]+)', log):
        notes.append(f'Câm >1,2 s từ {float(m[1]):.2f} s')
    def scene_at(t):
        return next((s.get('id', '?') for s in sc if s['start'] <= t < s['end']), '?')
    for m in re.finditer(r'freeze_start: ([\d.]+)', log):
        t = float(m[1]); issues.append(f'Hình đứng yên >2 s từ {t:.2f} s (cảnh {scene_at(t + .1)})')
    # contact sheets
    W, H = 384, 216; f = _font(18); sheets = []
    with tempfile.TemporaryDirectory() as tmp:
        for k in range(0, len(sc), 12):
            chunk = sc[k:k + 12]; sheet = Image.new('RGB', (W * 3, (H + 4) * len(chunk)), (20, 20, 20)); d = ImageDraw.Draw(sheet)
            for r, s in enumerate(chunk):
                for c, t in enumerate((s['start'] + .15, (s['start'] + s['end']) / 2, s['end'] - .15)):
                    png = Path(tmp) / 'f.png'
                    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, t):.3f}', '-i', str(video), '-frames:v', '1', '-vf', f'scale={W}:{H}', str(png)])
                    if png.exists():
                        sheet.paste(Image.open(png).convert('RGB'), (c * W, r * (H + 4)))
                d.rectangle((0, r * (H + 4), 120, r * (H + 4) + 26), fill=(0, 0, 0)); d.text((6, r * (H + 4) + 3), str(s.get('id', k + r)), font=f, fill=(255, 220, 90))
            name = f'contact_{k // 12 + 1:02d}.jpg'; sheet.save(outdir / name, quality=88); sheets.append(name)
    rep = [f'# QC tự động — {video.name}', '', f'- Thời lượng: {vdur:.2f} s; {len(sc)} cảnh', f'- Độ to: {lufs} LUFS; true peak: {peak} dBTP', '',
           '## Lỗi cần sửa' if issues else '## Lỗi cần sửa: không có', *[f'- {x}' for x in issues], '',
           '## Ghi chú', *([f'- {x}' for x in notes] or ['- không có']), '', '## Ảnh kiểm tra (đầu / giữa / cuối mỗi cảnh)', *[f'- `{n}`' for n in sheets]]
    (outdir / 'qc_auto.md').write_text('\n'.join(rep) + '\n', encoding='utf-8')
    print('\n'.join(rep))
    return issues


if __name__ == '__main__':
    import sys; sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('project'); ap.add_argument('video'); ap.add_argument('-o', '--out')
    a = ap.parse_args(); run(a.project, a.video, a.out)
