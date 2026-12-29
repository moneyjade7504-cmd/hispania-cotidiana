import unittest
import numpy as np
from engine.paint import paint
from engine.puppet import Puppet
from pathlib import Path


class PaintTest(unittest.TestCase):
    def test_recipe_renders(self):
        rec = {'size': [320, 180], 'seed': 1, 'grain': False, 'items': [
            {'type': 'sky', 'top': '#7FB2D9', 'bottom': '#F3E2B8', 'clouds': 2},
            {'type': 'hills', 'y': .5, 'amp': .05, 'trees': 5},
            {'type': 'sea', 'y': .6},
            {'type': 'wall', 'x0': .1, 'x1': .9, 'y_top': [.4, .45], 'y_base': [.6, .62], 'towers': [.2]},
            {'type': 'reflect', 'y': .62, 'depth': .3},
            {'type': 'tents', 'x0': 0, 'x1': 1, 'y0': .8, 'y1': .95, 'n': 5},
            {'type': 'cypress', 'pts': [[.95, .9, .3]]}]}
        im = np.asarray(paint(rec))
        self.assertEqual(im.shape, (180, 320, 4))
        self.assertGreater(im[5, 160, 2], im[175, 160, 2] - 80)   # sky is painted (blueish top)
        self.assertTrue((im[..., 3] == 255).all())

    def test_vector_cast_variants(self):
        for pal in ({'outfit': 'robe', 'beard': 1, 'prop': 'none', 'headgear': 'turban'}, {'headgear': 'bork'}):
            P = Puppet({'vector': 'defender', 'palette': pal}, Path('.'), {'type': 'walk'})
            self.assertGreater(np.asarray(P.frame(.3, 200))[..., 3].sum(), 0)


if __name__ == '__main__':
    unittest.main()
