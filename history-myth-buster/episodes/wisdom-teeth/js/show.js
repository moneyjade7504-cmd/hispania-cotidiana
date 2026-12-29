(function (G) {
  const n = new URLSearchParams(G.location?.search || '').get('to');
  G.Film({ dur: G.PREVIEW, voice: 'assets/audio/narration.mp3', shots: G.CH.flatMap(c => c.shots), sfx: G.CH.flatMap(c => c.sfx), moods: G.CH.flatMap(c => c.moods) });
})(globalThis);
