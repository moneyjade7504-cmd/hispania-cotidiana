"""Audio-driven mouth cues. RMS is an approximation, not phoneme recognition."""
import bisect, json, shutil, subprocess, wave
from pathlib import Path
import numpy as np

class Cues:
    def __init__(self, cues):
        self.cues = sorted(cues, key=lambda c:c['start'])
        self.starts = [c['start'] for c in self.cues]
        for i,c in enumerate(self.cues):
            if c['value'] not in 'XABCDEFGH' or len(c['value']) != 1 or c['start'] < 0 or c['end'] <= c['start'] or (i and c['start'] < self.cues[i-1]['end']-1e-6):
                raise ValueError(f'Invalid or overlapping cue: {c}')
    @classmethod
    def load(cls, path):
        return cls(json.loads(Path(path).read_text(encoding='utf-8'))['mouthCues'])
    def at(self,t):
        i = bisect.bisect_right(self.starts,t)-1
        return self.cues[i]['value'] if i>=0 and t<self.cues[i]['end'] else 'X'
    def save(self,path):
        Path(path).write_text(json.dumps({'mouthCues':self.cues},indent=2),encoding='utf-8')

def rms_cues(wav_path, step=.08):
    with wave.open(str(wav_path),'rb') as f:
        if f.getsampwidth()!=2 or f.getnchannels()!=1: raise ValueError('Expected mono PCM16 WAV')
        sr=f.getframerate(); data=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float)/32768
    n=max(1,round(sr*step)); chunks=[data[i:i+n] for i in range(0,len(data),n)]
    rms=np.array([np.sqrt(np.mean(x*x)) for x in chunks]); peak=max(.015,float(np.percentile(rms,90))) if len(rms) else .015
    cues=[]
    for i,v in enumerate(rms):
        q=v/peak
        mouth='X' if v<.012 or q<.14 else 'B' if q<.35 else 'C' if q<.68 else 'D'
        a=i*n/sr; b=min((i+1)*n,len(data))/sr
        if cues and cues[-1]['value']==mouth: cues[-1]['end']=b
        else: cues.append({'start':a,'end':b,'value':mouth})
    return Cues(cues)

def rhubarb_cues(wav_path, out, executable='rhubarb', language='es'):
    bundled=Path(__file__).resolve().parent.parent/'tools'/'rhubarb'/'rhubarb.exe'
    exe=(shutil.which(executable) or (str(Path(executable).resolve()) if Path(executable).is_file() else None)
         or (str(bundled) if bundled.is_file() else None))
    if not exe: raise RuntimeError('Rhubarb not found; install it or select --lip rms / --lip cues.')
    subprocess.run([exe,'-q','-r','pocketSphinx' if language=='en' else 'phonetic','-f','json','-o',str(out),str(wav_path)],check=True)
    return Cues.load(out)


def spectral_cues(wav_path, step=.04, min_hold=.06):
    """Richer mouth cues from loudness + spectral shape (still not phoneme recognition).

    Loudness picks how open the mouth is; spectral centroid and zero-crossing rate pick
    the shape family: low/dark vowels -> round (E/F), bright vowels -> C/D/H,
    hissy consonants -> teeth (B/G), quiet voiced -> closed lips (A).
    """
    with wave.open(str(wav_path), 'rb') as f:
        if f.getsampwidth() != 2 or f.getnchannels() != 1: raise ValueError('Expected mono PCM16 WAV')
        sr = f.getframerate(); data = np.frombuffer(f.readframes(f.getnframes()), dtype='<i2').astype(float) / 32768
    n = max(16, round(sr * step)); win = np.hanning(2 * n)
    feats = []
    for i in range(0, len(data), n):
        seg = data[max(0, i - n // 2): i + n + n // 2]
        if len(seg) < 8:
            feats.append((0, 0, 0)); continue
        rms = float(np.sqrt(np.mean(seg ** 2)))
        zcr = float(np.mean(np.abs(np.diff(np.sign(seg))) > 0))
        spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
        freqs = np.fft.rfftfreq(len(seg), 1 / sr)
        cen = float((spec * freqs).sum() / max(spec.sum(), 1e-9))
        feats.append((rms, zcr, cen))
    rms = np.array([x[0] for x in feats]) if feats else np.zeros(0)
    peak = max(.015, float(np.percentile(rms, 92))) if len(rms) else .015
    raw = []
    for k, (r, z, c) in enumerate(feats):
        q = r / peak
        if r < .010 or q < .10: m = 'X'
        elif z > .28 and q < .7: m = 'G' if c < 3200 and k % 3 == 0 else 'B'
        elif q < .26: m = 'A' if c < 900 else 'B'
        elif c < 750: m = 'F' if q < .55 else 'E'
        elif c < 1300: m = 'C' if q < .62 else ('D' if k % 4 else 'H')
        else: m = 'C' if q < .5 else ('D' if q > .8 else 'H' if k % 5 == 0 else 'C')
        raw.append(m)
    cues = []
    for k, m in enumerate(raw):
        a = k * n / sr; b = min((k + 1) * n, len(data)) / sr
        if cues and (cues[-1]['value'] == m or (cues[-1]['end'] - cues[-1]['start'] < min_hold and m != 'X')):
            cues[-1]['end'] = b
        else:
            cues.append({'start': a, 'end': b, 'value': m})
    return Cues(cues)
