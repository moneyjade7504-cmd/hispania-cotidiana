// Audio for the comic test segment: VO slice + music (ducked, cut on gags) + SFX cues. Then mux with frames.
const { execFileSync } = require('child_process'); const path = require('path'); const fs = require('fs');
const EP = 'D:/claude/episodes/EP001_pilot_constantinopla_1min'; const SFX = EP + '/audio/sfx/';
const T0 = 24.28, D = 19.8;
const cues = [ // [time, sfx, gain dB]
  [0.0, 'whoosh', -6], [1.15, 'pop', -10], [2.15, 'whoosh_hi', -10], [2.22, 'ding', -6], [2.35, 'ting', -12],
  [3.35, 'whoosh', -8], [4.30, 'clank', -4], [4.36, 'boing', -8], [4.75, 'pop', -10],
  [5.30, 'whoosh', -6], [5.92, 'sting', -5], [5.95, 'boom', -6],
  [7.0, 'pop', -12], [7.25, 'thud', -6], [7.75, 'thud', -6], [8.25, 'thud', -6],
  [8.95, 'whoosh_hi', -10], [9.05, 'squelch', -8], [9.15, 'ting', -12], [9.55, 'ting', -14],
  [11.32, 'creak', -10], [11.7, 'thud', -14], [12.3, 'pop', -10], [12.5, 'thud', -14], [12.9, 'creak', -12], [13.3, 'thud', -14],
  [13.6, 'whoosh', -8], [13.65, 'creak', -9], [13.75, 'pop', -10],
  [15.02, 'whoosh_hi', -10], [15.15, 'pop', -12],
  [18.3, 'pop', -6], [18.78, 'scratch', -6], [18.8, 'whoosh', -8], [18.84, 'boom', -5]];
for (let i = 0; i < 20; i++) cues.push([16.5 + 1.8 * i / 19, 'tick', -14]);
const inputs = ['-ss', String(T0), '-t', String(D), '-i', EP + '/audio/vo_paced.wav', '-ss', String(T0), '-t', String(D), '-i', EP + '/audio/music_vidiq.mp3'];
const fc = ['[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vo][sc]',
  // music: -9 dB, silent during the sting (5.28–6.96) and after the record scratch (18.78–)
  `[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-9dB,volume='if(between(t,5.28,6.96)+gte(t,18.78),0,1)':eval=frame[m0]`,
  '[m0][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[m]'];
const labels = ['[vo]', '[m]'];
cues.forEach(([t, n, db], k) => { inputs.push('-i', SFX + n + '.wav'); const j = k + 2; fc.push(`[${j}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=${db}dB,adelay=${Math.round(t * 1000)}:all=1[s${k}]`); labels.push(`[s${k}]`); });
fc.push(`${labels.join('')}amix=inputs=${labels.length}:normalize=0,apad,atrim=0:${D},afade=t=out:st=${D - 0.3}:d=0.3,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]`);
const out = path.join(__dirname, 'mix_test.wav');
execFileSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', ...inputs, '-filter_complex', fc.join(';'), '-map', '[a]', '-c:a', 'pcm_s16le', out], { stdio: 'inherit' });
const final = EP + '/EP001_test_v2_comic_S008-S012.mp4';
execFileSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', '-framerate', '25', '-i', path.join(__dirname, 'frames', '%05d.jpg'), '-i', out,
  '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', final], { stdio: 'inherit' });
console.log('ok', final);
