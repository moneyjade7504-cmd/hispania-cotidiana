from pathlib import Path
import subprocess,wave,tempfile
root=Path(__file__).parent
lines=['Al amanecer, el mercado comienza a llenarse de vendedores.', 'En la panadería, el panadero prepara la masa y enciende el horno.', 'En el taller, el alfarero moldea la cerámica con paciencia.', 'Una familia vuelve a casa y prepara la comida en la cocina.', 'En el puerto, los trabajadores cargan los sacos junto al barco.', 'Al caer la noche, la gente camina por la calle hacia sus hogares.']
def stamp(ms):
 h,r=divmod(ms,3600000);m,r=divmod(r,60000);s,ms=divmod(r,1000);return f'{h:02}:{m:02}:{s:02},{ms:03}'
with tempfile.TemporaryDirectory() as tmp:
 frames=[]; cues=[]; pos=0; params=None
 for i,line in enumerate(lines,1):
  p=Path(tmp)/f'{i}.wav'; subprocess.run(['espeak','-v','es','-s','150','-w',str(p),line],check=True)
  with wave.open(str(p),'rb') as w:
   if params is None: params=w.getparams()
   data=w.readframes(w.getnframes()); rate=w.getframerate(); count=w.getnframes()
  end=pos+count; cues.append(f'{i}\n{stamp(round(pos/rate*1000))} --> {stamp(round(end/rate*1000))}\n{line}\n');frames.append(data); pos=end
 with wave.open(str(root/'voice.wav'),'wb') as w: w.setparams(params);w.writeframes(b''.join(frames))
(root/'script_es.txt').write_text('\n'.join(lines),encoding='utf-8');(root/'voice.srt').write_text('\n'.join(cues),encoding='utf-8')
