// node tools/at.mjs <page.html> <outDir> <t1> [t2 ...]   full-size PNG at exact times
import { open } from './chrome.mjs'; import { mkdirSync, writeFileSync } from 'node:fs'; import { join } from 'node:path';
const [page, out, ...ts] = process.argv.slice(2); mkdirSync(out, { recursive: true }); const c = await open(page);
try { for (const t of ts) { const f = join(out, `t${(+t).toFixed(2)}.png`); writeFileSync(f, await c.frame(+t, 'image/png')); console.log(f); } } finally { await c.close(); }
