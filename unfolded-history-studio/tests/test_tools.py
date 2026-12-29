import json, tempfile, unittest
from pathlib import Path
import numpy as np
from engine import align, scaffold


class ToolsTest(unittest.TestCase):
    def test_weight_expands_numbers(self):
        self.assertGreater(align.weight('Abril de 1453.'), align.weight('Abril de mayo.') + 15)

    def test_caption_chunks_two_rows(self):
        text = 'Constantinopla, la capital del Imperio bizantino, llevaba más de dos semanas sitiada y sin ayuda exterior.'
        for c in align.caption_chunks(text):
            self.assertLessEqual(len(align.wrap(c)), 2)

    def test_align_synthetic(self):
        sr = 16000; x = []
        rng = np.random.default_rng(0)
        for dur in (1.0, 2.0, 1.5):  # three "lines" of noise separated by silence
            x.append(rng.normal(0, .2, int(sr * dur))); x.append(np.zeros(int(sr * .4)))
        x = np.concatenate(x).astype(np.float32)
        rows, T = align.align(['corta uno', 'una línea bastante más larga dos', 'mediana tres tres'], x, sr)
        self.assertAlmostEqual(rows[1]['voStart'], 1.4, delta=.06)
        self.assertAlmostEqual(rows[2]['voStart'], 3.8, delta=.06)
        self.assertEqual(rows[0]['start'], 0.0); self.assertAlmostEqual(rows[-1]['end'], T)

    def test_scaffold_split_and_coverage(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / 't.json').write_text(json.dumps({'total': 6.0, 'lines': [
                {'line': 1, 'text': 'uno dos tres cuatro', 'voStart': .1, 'voEnd': 2.8, 'start': 0, 'end': 3.0},
                {'line': 2, 'text': 'cinco seis', 'voStart': 3.1, 'voEnd': 5.8, 'start': 3.0, 'end': 6.0}]}), encoding='utf-8')
            (d / 'p.csv').write_text('scene_id,line,background,fx\nA,1,a.jpg,sea\nB,1,b.jpg,\nC,2,c.jpg,smoke@0.5:0.5\n', encoding='utf-8')
            p = scaffold.build(d / 't.json', d / 'p.csv', 'mix.wav', 'vo.wav', 's.srt')
            s = p['scenes']
            self.assertEqual([x['id'] for x in s], ['A', 'B', 'C'])
            self.assertEqual(s[0]['start'], 0.0); self.assertEqual(s[-1]['end'], 6.0)
            for a, b in zip(s, s[1:]):
                self.assertEqual(a['end'], b['start'])
            self.assertEqual(s[2]['fx'][0]['type'], 'smoke')
            (d / 'bad.csv').write_text('scene_id,line,background\nA,2,a.jpg\n', encoding='utf-8')
            with self.assertRaises(ValueError):
                scaffold.build(d / 't.json', d / 'bad.csv', 'm', 'v', 's')


if __name__ == '__main__':
    unittest.main()
