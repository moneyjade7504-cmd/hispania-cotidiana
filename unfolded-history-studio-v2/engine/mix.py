"""Final audio mix: narration + music bed (ducked under the voice) + timed sound effects,
normalised to YouTube loudness (-14 LUFS integrated, true peak <= -2 dBTP by default, leaving room for AAC encoding).

    python -m engine.mix VOICE.wav -o MIX.wav [--music bed.mp3 ...] [--sfx sfx.json] [--music-db -20]

--music can be given several times (as file or file@start, e.g. tension.mp3@0 march.mp3@95.5):
each bed starts at its time, loops if needed, cross-fades into the next one and fades out at
the end. sfx.json: [{"t": 12.4, "file": "sfx/clank.wav", "db": -6}, ...] (paths relative to
the json file). The music is side-chain ducked by the voice so narration always stays on top.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path


def duration(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)], capture_output=True, text=True)
    return float(r.stdout.strip())


def mix(voice, out, music=(), sfx=None, music_db=-20.0, sfx_db=-4.0, lufs=-14.0, tp=-2.0, fade=2.5):
    voice = Path(voice).resolve(); out = Path(out).resolve(); T = duration(voice)
    ins = ['-i', str(voice)]; nin = [1]; f = ['[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vo][key]']
    beds = []
    for k, m in enumerate(music):
        path, _, at = str(m).partition('@'); at = float(at or 0)
        beds.append((Path(path).resolve(), at))
    beds.sort(key=lambda b: b[1]); labels = []
    for k, (path, at) in enumerate(beds):
        end = beds[k + 1][1] + fade if k + 1 < len(beds) else T
        length = max(.5, end - at); idx = nin[0]; nin[0] += 1
        ins += ['-stream_loop', '-1', '-i', str(path)]
        fo = max(0, length - fade)
        f.append(f'[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{length:.3f},asetpts=N/SR/TB,'
                 f'afade=t=in:d={min(fade, 1.5):.2f},afade=t=out:st={fo:.3f}:d={fade:.2f},volume={music_db}dB,adelay={int(at * 1000)}|{int(at * 1000)}[m{k}]')
        labels.append(f'[m{k}]')
    mixin = ['[vo]']
    if not labels:  # no music: the side-chain key is not needed
        f[0] = f[0].replace(',asplit=2[vo][key]', '[vo]')
    if labels:
        f.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=longest,apad,atrim=0:{T:.3f}[bed]')
        f.append('[bed][key]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450:makeup=1[duck]')
        mixin.append('[duck]')
    if sfx:
        sfx = Path(sfx).resolve(); cues = json.loads(sfx.read_text(encoding='utf-8'))
        files = {}  # each sound file is read once and split, so hundreds of cues stay within OS command limits
        for c in cues:
            files.setdefault(str((sfx.parent / c['file']).resolve()), []).append(c)
        k = 0
        for fi, (path, cs) in enumerate(files.items()):
            idx = nin[0]; nin[0] += 1; ins += ['-i', path]
            f.append(f'[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit={len(cs)}' + ''.join(f'[f{fi}_{j}]' for j in range(len(cs))) if len(cs) > 1
                     else f'[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo[f{fi}_0]')
            for j, c in enumerate(cs):
                ms = int(c['t'] * 1000)
                f.append(f'[f{fi}_{j}]volume={c.get("db", sfx_db)}dB,adelay={ms}|{ms}[s{k}]'); mixin.append(f'[s{k}]'); k += 1
    f.append(''.join(mixin) + f'amix=inputs={len(mixin)}:normalize=0:duration=first[pre]')
    graph = ';'.join(f)
    import tempfile, os
    def fc(g):  # long graphs go through a script file
        t = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8'); t.write(g); t.close(); return ['-/filter_complex', t.name]
    # pass 1: measure loudness
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats'] + ins + fc(graph + f';[pre]loudnorm=I={lufs}:TP={tp}:LRA=11:print_format=json[o]') + ['-map', '[o]', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr)
    if not m:
        raise RuntimeError('loudness measurement failed:\n' + r.stderr[-1500:])
    j = json.loads(m.group(0))
    ln = (f'loudnorm=I={lufs}:TP={tp}:LRA=11:measured_I={j["input_i"]}:measured_TP={j["input_tp"]}:measured_LRA={j["input_lra"]}'
          f':measured_thresh={j["input_thresh"]}:offset={j["target_offset"]}:linear=true,aresample=48000')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + fc(graph + f';[pre]{ln}[o]') + ['-map', '[o]', '-t', f'{T:.3f}', '-c:a', 'pcm_s16le', str(out)], check=True)
    chk = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(out), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', chk); P = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', chk)
    print(f'Mixed {out.name}: {T:.2f} s | {I[-1] if I else "?"} LUFS | true peak {P[-1] if P else "?"} dBTP | {len(beds)} music bed(s) | {len(mixin) - 1 - (1 if labels else 0)} sfx')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('voice'); ap.add_argument('-o', '--out', required=True)
    ap.add_argument('--music', action='append', default=[]); ap.add_argument('--sfx'); ap.add_argument('--music-db', type=float, default=-20.0)
    ap.add_argument('--lufs', type=float, default=-14.0); ap.add_argument('--tp', type=float, default=-2.0)
    a = ap.parse_args(); mix(a.voice, a.out, a.music, a.sfx, a.music_db, lufs=a.lufs, tp=a.tp)
