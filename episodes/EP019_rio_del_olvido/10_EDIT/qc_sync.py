import numpy as np, wave
r=lambda p: np.frombuffer(wave.open(p).readframes(10**9),dtype=np.int16).astype(float)
a,b=r('qc/a.wav'),r('qc/b.wav'); print(len(a)/8000,len(b)/8000)
for t in (5,100,200,300,400,500,600,670):
    n=8000*12; y=b[t*8000:t*8000+n]; s=max(0,t*8000-16000); x=a[s:s+n+32000]
    c=np.fft.irfft(np.fft.rfft(x,2**18)*np.conj(np.fft.rfft(y,2**18)))[:len(x)-len(y)]
    k=int(np.argmax(c)); seg=x[k:k+len(y)]; print(t,'offset ms',round((s+k-t*8000)/8),'corr',round(float(np.corrcoef(seg,y)[0,1]),3))
