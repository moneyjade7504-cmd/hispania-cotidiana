import subprocess,numpy as np
def load(p,ss,d): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(d),'-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
V='11_EXPORT/EP016_miedo_a_los_tercios_v01.mp4'; A='02_VOICEOVER/voice.wav'
for t in (20,200,420,620,800,1000):
    a=load(A,t,12); b=load(V,t,12); n=min(len(a),len(b)); a=a[:n]-a[:n].mean(); b=b[:n]-b[:n].mean(); c=np.fft.irfft(np.fft.rfft(b,2*n)*np.conj(np.fft.rfft(a,2*n))); k=int(np.argmax(c)); k=k-2*n if k>n else k
    print(t,'offset ms',round(k/16,1),'corr',round(float(c[k]/(np.linalg.norm(a)*np.linalg.norm(b))),2))
