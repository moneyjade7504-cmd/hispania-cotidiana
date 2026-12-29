// One request per run. Saves the native audio Gemini returns (PCM is wrapped as WAV).
// Usage: node tts-gemini.mjs <textFile> <outBase> <model> <voice>
import fs from 'node:fs';
const [textFile, outBase, model, voice] = process.argv.slice(2);
const key = process.env.GEMINI_API_KEY;
if (!key) throw new Error('GEMINI_API_KEY missing');
const text = fs.readFileSync(textFile, 'utf8');
const body = {
  contents: [{ role: 'user', parts: [{ text }] }],
  generationConfig: { responseModalities: ['AUDIO'], speechConfig: { voiceConfig: { prebuiltVoiceConfig: { voiceName: voice } } } },
};
const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, {
  method: 'POST', headers: { 'Content-Type': 'application/json', 'x-goog-api-key': key }, body: JSON.stringify(body), signal: AbortSignal.timeout(180000),
});
if (!r.ok) { let m = ''; try { const e = (await r.json()).error; m = `${e.status} ${e.message}`; } catch {} console.log('HTTP', r.status, m.replaceAll(key, '***')); process.exit(1); }
const data = await r.json();
const part = (data.candidates?.[0]?.content?.parts || []).map(p => p.inlineData || p.inline_data).find(p => p?.mimeType?.startsWith('audio/'));
if (!part) { console.log('NO_AUDIO', JSON.stringify(data.candidates?.[0]?.finishReason)); process.exit(1); }
const mime = part.mimeType; let bytes = Buffer.from(part.data, 'base64'); let ext;
if (/L16|pcm/i.test(mime)) {
  const rate = Number(mime.match(/rate=(\d+)/)?.[1] || 24000);
  const h = Buffer.alloc(44); h.write('RIFF'); h.writeUInt32LE(36 + bytes.length, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(1, 22); h.writeUInt32LE(rate, 24); h.writeUInt32LE(rate * 2, 28); h.writeUInt16LE(2, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(bytes.length, 40);
  bytes = Buffer.concat([h, bytes]); ext = 'wav';
} else if (/wav/i.test(mime)) ext = 'wav';
else if (/mpeg|mp3/i.test(mime)) ext = 'mp3';
else if (/ogg|opus/i.test(mime)) ext = 'ogg';
else ext = 'bin';
const out = `${outBase}.${ext}`;
fs.writeFileSync(out, bytes, { flag: 'wx' });
console.log(JSON.stringify({ out, mime, usage: data.usageMetadata }));
