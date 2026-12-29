import unittest
from pathlib import Path
from engine.lipsync import Cues,rms_cues
from engine.render import Rig,captions
from PIL import ImageChops
ROOT=Path(__file__).resolve().parents[1]
class EngineTest(unittest.TestCase):
 def test_cue_intervals(self):
  c=Cues([dict(start=0,end=.1,value='A'),dict(start=.2,end=.3,value='D')]);self.assertEqual(c.at(.05),'A');self.assertEqual(c.at(.15),'X');self.assertEqual(c.at(.25),'D');self.assertEqual(c.at(.3),'X')
 def test_overlap(self):
  with self.assertRaises(ValueError): Cues([dict(start=0,end=1,value='A'),dict(start=.5,end=1,value='B')])
 def test_rms(self):
  c=rms_cues(ROOT/'examples/voice.wav');self.assertGreater(len(c.cues),10);self.assertIn('X',{x['value'] for x in c.cues});self.assertTrue({'B','C','D'} & {x['value'] for x in c.cues})
 def test_rig(self):
  r=Rig(ROOT/'assets/hero/rig.json');a=r.frame(.25,'X');b=r.frame(.25,'D');self.assertEqual(a.size,(480,650));self.assertIsNotNone(ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox());self.assertIsNotNone(ImageChops.difference(a.convert('RGB'),r.frame(1.1,'X').convert('RGB')).getbbox())
 def test_srt(self):self.assertEqual(len(captions(ROOT/'examples/demo.srt')),2)
