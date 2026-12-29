// Render scene.html frame-by-frame through headless Edge (CDP), write JPEGs.
// usage: node cdp_render.js <outDir> <fps> <duration>  |  node cdp_render.js <outDir> stills t1,t2,...
const fs = require('fs'); const path = require('path'); const { spawn } = require('child_process');
const [outDir, a2, a3] = process.argv.slice(2); fs.mkdirSync(outDir, { recursive: true });
const html = 'file:///' + path.join(__dirname, process.env.SCENE || 'scene.html').replace(/\\/g, '/');
const EDGE = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const prof = path.join(__dirname, '_edge_profile');
const ed = spawn(EDGE, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--remote-debugging-port=9333', `--user-data-dir=${prof}`, '--allow-file-access-from-files', '--window-size=1920,1080', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  let list; for (let i = 0; i < 50; i++) { try { list = await (await fetch('http://127.0.0.1:9333/json/list')).json(); if (list.find(x => x.type === 'page')) break; } catch { } await sleep(200); }
  const ws = new WebSocket(list.find(x => x.type === 'page').webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const pend = {}; ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) { pend[m.id](m); delete pend[m.id]; } };
  const send = (method, params = {}) => new Promise(r => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async expr => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600)); return r.result.result.value; };
  await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await send('Page.enable'); await send('Page.navigate', { url: html });
  for (let i = 0; i < 100; i++) { await sleep(150); try { if (await ev('window.isReady && window.isReady()')) break; } catch { } }
  const shot = async (t, file) => { await ev(`render(${t})`); const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 95, clip: { x: 0, y: 0, width: 1920, height: 1080, scale: 1 } }); fs.writeFileSync(file, Buffer.from(r.result.data, 'base64')); };
  if (a2 === 'stills') { for (const t of a3.split(',').map(Number)) await shot(t, path.join(outDir, `t${t.toFixed(2)}.jpg`)); }
  else { const fps = +a2, n = Math.round(+a3 * fps); for (let f = 0; f < n; f++) { await shot(f / fps, path.join(outDir, String(f).padStart(5, '0') + '.jpg')); if (f % 100 === 0) console.log('frame', f, '/', n); } }
  ws.close(); ed.kill(); console.log('done'); process.exit(0);
})().catch(e => { console.error(e); ed.kill(); process.exit(1); });
