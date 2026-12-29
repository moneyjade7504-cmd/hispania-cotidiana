// Tieng dong khop hanh dong: mau CC0 trong thu vien cua skill + gio/tieng co que/lua bung tu tong hop.
import { execFileSync } from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os';
import { fireH } from './phim.mjs';
const SR = 48000, N = SR * 30, out = new Float32Array(N), L = os.homedir() + '/.claude/skills/directing-stickman-videos/assets/b-audio-library/audio/';
const load = f => { const b = execFileSync('ffmpeg', ['-v', 'error', '-i', L + f, '-f', 'f32le', '-ac', '1', '-ar', SR, '-'], { maxBuffer: 1 << 28 }); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
const cache = {}; const put = (f, t, g, rate = 1) => { const s = cache[f] ??= load(f); let pk = 0; for (const v of s) pk = Math.max(pk, Math.abs(v)); const o = Math.round(t * SR); for (let i = 0; i < s.length / rate && o + i < N; i++) out[o + i] += s[Math.floor(i * rate)] / pk * g; };
let sd = 7; const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 2147483648 - 1; };
// gio
let a = 0, b = 0; for (let i = 0; i < N; i++) { const t = i / SR, c = 0.018 + 0.009 * Math.sin(t * 0.8) + 0.004 * Math.sin(t * 2.1); a += c * (rnd() - a); b += c * (a - b); out[i] += b * (t < 8 ? 0.95 : t < 23 ? 0.42 : 0.6) * (0.7 + 0.3 * Math.sin(t * 0.63)); }
// co que
const rub = (t0, t1, g) => { let h = 0, l = 0; for (let i = t0 * SR | 0; i < t1 * SR; i++) { const t = i / SR, x = rnd(); l += 0.32 * (x - l); h += 0.07 * (l - h); const m = Math.abs(Math.sin(t * 34)) ** 2; out[i] += (l - h) * m * g * Math.min(1, (t - t0) * 6, (t1 - t) * 12); } };
rub(0.25, 5.9, 0.2); rub(27.3, 28.85, 0.2);
// lua bung
const whoosh = (t0, d, g) => { let l = 0, l2 = 0; for (let i = 0; i < d * SR && t0 * SR + i < N; i++) { const k = i / SR / d, c = 0.02 + 0.10 * Math.sin(Math.PI * Math.min(1, k * 1.6)); l += c * (rnd() - l); l2 += c * (l - l2); out[(t0 * SR | 0) + i] += l2 * g * Math.min(1, k * 14) * (1 - k) ** 1.6; } };
whoosh(5.92, 0.35, 1); whoosh(8.0, 0.8, 0.9); whoosh(16.62, 1.1, 2); whoosh(18.36, 1.4, 2.7); whoosh(19.78, 0.9, 1.2); whoosh(20.8, 1.2, 1.4);
// lua chay: am luong theo chieu cao ngon lua
const fr = load('antum-fire/fire-1.wav'); let rms = 0; for (const v of fr) rms += v * v; rms = Math.sqrt(rms / fr.length); const X = SR * 0.4 | 0, len = fr.length - X;
for (let i = 5.95 * SR | 0; i < N; i++) { const t = i / SR, j = i % len, v = j < X ? fr[j] * (j / X) + fr[len + j] * (1 - j / X) : fr[j]; const g = t < 23 ? Math.min(1, fireH(t) / 520) * 0.034 : 0.036; out[i] += Math.tanh(v / rms * g * 4) / 4; }
const K = 'kenney-impact/', S = 'artisticdude-swishes/swish-';
for (let t = 0.35, i = 0; t < 3.2; t += 0.085, i++) if (i % 14 < 9) put(K + 'impactWood_light_00' + i % 5 + '.ogg', t, 0.028, 2.3);
put('kenney-interface/drop_002.ogg', 5.92, 0.3);
put(S + '9.wav', 8.0, 0.22); put(S + '7.wav', 8.75, 0.16); put(K + 'impactWood_medium_001.ogg', 9.5, 0.22); put(K + 'impactWood_medium_003.ogg', 9.62, 0.18);
for (let k = 16; k * Math.PI / 6.2 < 11.6; k++) put(K + 'footstep_snow_00' + k % 5 + '.ogg', k * Math.PI / 6.2, 0.13);
put('kenney-rpg/dropLeather.ogg', 15.8, 0.2); put(S + '9.wav', 16.17, 0.26); put('kenney-rpg/dropLeather.ogg', 16.6, 0.3);
put(S + '7.wav', 17.76, 0.14); put(S + '9.wav', 17.98, 0.28); put(K + 'impactWood_heavy_002.ogg', 18.36, 0.45);
[25.45, 25.62, 25.86].forEach((t, i) => put(K + 'footstep_snow_00' + i + '.ogg', t, 0.2)); put(K + 'impactWood_light_002.ogg', 26.66, 0.16);
put(S + '9.wav', 28.76, 0.3); put(K + 'impactWood_light_004.ogg', 28.93, 0.24);
for (let i = 0; i < 0.9 * SR && 29.1 * SR + i < N; i++) { const t = i / SR; out[(29.1 * SR | 0) + i] += Math.sin(2 * Math.PI * (62 * t + 5 * (1 - Math.exp(-t * 18)))) * Math.exp(-t * 6) * 0.34; }
const h = Buffer.alloc(44); h.write('RIFF'); h.writeUInt32LE(36 + N * 4, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(16, 16); h.writeUInt16LE(3, 20); h.writeUInt16LE(1, 22); h.writeUInt32LE(SR, 24); h.writeUInt32LE(SR * 4, 28); h.writeUInt16LE(4, 32); h.writeUInt16LE(32, 34); h.write('data', 36); h.writeUInt32LE(N * 4, 40);
fs.writeFileSync('../audio/tieng-dong-ban-code.wav', Buffer.concat([h, Buffer.from(out.buffer)]));
