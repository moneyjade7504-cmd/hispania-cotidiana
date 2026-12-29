// node tools/stills.mjs <page.html> <outDir> [fractions e.g. 0.3,0.8] [shotId,shotId]   contact sheets (3x3) of every shot
import { open } from './chrome.mjs'; import { mkdirSync, writeFileSync } from 'node:fs'; import { join } from 'node:path';
const [page, out, fr = '0.35,0.85', only] = process.argv.slice(2); mkdirSync(out, { recursive: true }); const c = await open(page);
try {
  const S = (await c.ev('SHOTS')).filter(s => !only || only.split(',').includes(s.id)), J = S.flatMap(s => fr.split(',').map(f => [s.id, s.t0 + (s.t1 - s.t0) * +f])); await c.ev(`window.__s=document.createElement('canvas');__s.width=1920;__s.height=1080;1`);
  for (let i = 0; i < J.length; i += 9) { const n = J.slice(i, i + 9); const u = await c.ev(`(()=>{const x=__s.getContext('2d');x.fillStyle='#000';x.fillRect(0,0,1920,1080);${JSON.stringify(n)}.forEach(([id,t],k)=>{renderAt(t);const a=k%3*640,b=(k/3|0)*360;x.drawImage(document.querySelector('canvas'),a+2,b+2,636,356);x.fillStyle='#000';x.fillRect(a+2,b+338,190,20);x.fillStyle='#fff';x.font='15px sans-serif';x.fillText(id+'  '+t.toFixed(2),a+8,b+353)});return __s.toDataURL('image/png')})()`); const f = join(out, `sheet${i / 9 + 1}.png`); writeFileSync(f, Buffer.from(u.split(',')[1], 'base64')); console.log(f); }
  console.log(S.map(s => `${s.id} ${s.t0.toFixed(2)}`).join(' | '));
} finally { await c.close(); }
