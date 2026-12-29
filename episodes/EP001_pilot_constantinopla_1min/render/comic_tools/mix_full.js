// Full 64 s comic mix: paced VO + music (ducked, cut on gags) + SFX cues per scene; then mux with rendered frames.
const { execFileSync } = require('child_process'); const path = require('path'); const fs = require('fs');
const EP = 'D:/claude/episodes/EP001_pilot_constantinopla_1min'; const SFX = EP + '/audio/sfx/';
const TM = JSON.parse(fs.readFileSync(EP + '/audio/timings.json', 'utf8')); const S = id => TM.scenes.find(s => s.scene === id).start; const D = TM.total;
const C = []; const at = (sc, lt, n, db) => C.push([S(sc) + lt, n, db]);
at('S001', 0.25, 'whoosh', -6); at('S001', 0.32, 'boom', -9);
at('S002', 0, 'whoosh', -8); at('S002', 0.3, 'pop', -12);
[0.15, 0.35, 0.55, 0.75, 0.95].forEach(t => at('S003', t, 'pop', -12)); at('S003', 1.25, 'whoosh_hi', -10); at('S003', 1.4, 'boing', -7); at('S003', 1.4, 'pop', -8);
at('S004', 0, 'whoosh', -9); at('S004', 0.25, 'pop', -8); for (let i = 0; i < 6; i++) at('S004', 0.1 + i * 0.12, 'tick', -16);
at('S005', 0, 'whoosh_hi', -10); at('S005', 0.7, 'pop', -12); [2.2, 2.9, 3.5, 4.1, 4.7].forEach(t => at('S005', t, 'boom', -17)); at('S005', 2.2, 'pop', -10); for (let i = 0; i < 14; i++) at('S005', 2.4 + i * 2 / 14, 'tick', -17);
at('S006', 0, 'whoosh', -6); at('S006', 0.75, 'clank', -4); at('S006', 0.75, 'boom', -10); at('S006', 2.0, 'whoosh_hi', -10); [2.4, 2.8, 3.2].forEach(t => at('S006', t, 'clank', -15)); at('S006', 2.5, 'pop', -12); at('S006', 3.4, 'pop', -12);
at('S007', 0, 'whoosh', -7); at('S007', 0.35, 'pop', -12); at('S007', 1.3, 'thud', -6); [1.4, 1.8, 2.2].forEach(t => at('S007', t, 'steam', -11)); at('S007', 1.5, 'pop', -8);
at('S008', 0.75, 'pop', -10); at('S008', 1.87, 'whoosh_hi', -10); at('S008', 1.94, 'ding', -6); at('S008', 2.07, 'ting', -12);
at('S009', 0, 'whoosh', -8); at('S009', 1.0, 'clank', -4); at('S009', 1.06, 'boing', -8); at('S009', 1.4, 'pop', -10); at('S009', 1.9, 'whoosh', -6); at('S009', 2.18, 'sting', -5); at('S009', 2.2, 'boom', -6);
at('S010', 0.1, 'pop', -12); [0.3, 0.8, 1.3].forEach(t => at('S010', t, 'thud', -6)); for (let n = 0; n < 9; n++) { at('S010', 0.3 + 0.5 * n, 'thud', -19); at('S010', 0.05 + 0.5 * n, 'thud', -21); }
at('S010', 2.05, 'whoosh_hi', -10); at('S010', 2.15, 'squelch', -8); at('S010', 2.2, 'ting', -12); at('S010', 2.6, 'ting', -14);
at('S011', 0, 'creak', -10); at('S011', 1.3, 'creak', -11); for (let n = 0; n < 4; n++) at('S011', 0.3 + 0.62 * n, 'thud', -18); at('S011', 0.95, 'pop', -8); at('S011', 2.45, 'whoosh', -8); at('S011', 2.5, 'creak', -8); at('S011', 2.6, 'pop', -10);
at('S012', 0, 'whoosh_hi', -10); at('S012', 0.1, 'pop', -12); for (let i = 0; i < 20; i++) at('S012', 1.5 + 1.7 * i / 19, 'tick', -15); at('S012', 3.2, 'pop', -6); at('S012', 3.58, 'scratch', -6); at('S012', 3.6, 'boom', -6); at('S012', 3.6, 'whoosh', -8);
at('S013', 0.3, 'pop', -12); at('S013', 1.2, 'pop', -14); at('S013', 3.55, 'boom', -4); at('S013', 3.6, 'boing', -8); at('S013', 3.7, 'ting', -14); at('S013', 3.95, 'ting', -16);
at('S014', 1.6, 'pop', -12); at('S014', 2.4, 'whoosh', -9); at('S014', 2.5, 'pop', -12); at('S014', 2.5, 'crickets', -10); at('S014', 3.0, 'pop', -8);
at('S016', 0, 'whoosh', -8); at('S016', 0.15, 'whoosh', -10); at('S016', 0.5, 'pop', -8); at('S016', 1.6, 'whoosh_hi', -14); at('S016', 2.6, 'click', -6); at('S016', 2.75, 'ding', -6); at('S016', 2.8, 'ting', -12);
const mutes = [[S('S009') + 1.88, S('S010')], [S('S012') + 3.56, S('S013')]].map(([a, b]) => `between(t,${a.toFixed(2)},${b.toFixed(2)})`).join('+');
const inputs = ['-i', EP + '/audio/vo_paced.wav', '-i', EP + '/audio/music_vidiq.mp3']; const fc = ['[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vo][sc]',
  `[1:a]aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=0:${D},volume=-9dB,volume='if(${mutes},0,1)':eval=frame,afade=t=in:d=0.6,afade=t=out:st=${D - 2}:d=2[m0]`, '[m0][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[m]'];
const L = ['[vo]', '[m]']; const uniq = [...new Set(C.map(c => c[1]))];
uniq.forEach((n, u) => { inputs.push('-i', SFX + n + '.wav'); const idx = C.map((c, k) => [c, k]).filter(([c]) => c[1] === n); const outs = idx.map(([, k]) => '[r' + k + ']').join('');
  fc.push('[' + (u + 2) + ':a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=' + idx.length + outs);
  idx.forEach(([[t, , db], k]) => { fc.push('[r' + k + ']volume=' + db + 'dB,adelay=' + Math.round(t * 1000) + ':all=1[s' + k + ']'); L.push('[s' + k + ']'); }); });
fc.push(`${L.join('')}amix=inputs=${L.length}:normalize=0,apad,atrim=0:${D},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]`);
fs.writeFileSync(path.join(__dirname, 'fc_full.txt'), fc.join(';\n'));
const wav = path.join(__dirname, 'mix_full.wav'); execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...inputs, '-/filter_complex', path.join(__dirname, 'fc_full.txt'), '-map', '[a]', '-c:a', 'pcm_s16le', wav], { stdio: 'inherit' });
const out = EP + '/EP001_v2_comic_Los_barcos_que_cruzaron_una_montana_1080p.mp4';
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '25', '-i', path.join(__dirname, 'ffull', '%05d.jpg'), '-i', wav, '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', out], { stdio: 'inherit' });
console.log('ok', C.length, 'sfx cues ->', out);
