"""Run with Python, without Blender or game assets."""
from pathlib import Path
import runpy
import unittest

additive_factor = runpy.run_path(str(Path(__file__).with_name('omega_strain_importer') / 'disc.py'))['additive_factor']


class BlendTests(unittest.TestCase):
    def test_fixed_additive_weights(self):
        for weight in (0, 32, 58, 64, 108, 128, 255):
            with self.subTest(weight=weight):
                self.assertEqual(additive_factor((weight << 32) | 0x68), weight / 128)

    def test_other_modes_are_not_fixed_additive(self):
        for state in (None, 0x44, 0x48, 0x4000000062, 0x3e00000064):
            with self.subTest(state=state):
                self.assertIsNone(additive_factor(state))


if __name__ == '__main__':
    unittest.main()
