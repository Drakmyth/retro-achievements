"""Run with Python, without Blender or game assets."""
from pathlib import Path
import runpy
import unittest

disc = runpy.run_path(str(Path(__file__).with_name('omega_strain_importer') / 'disc.py'))
additive_blend, fixed_opacity = disc['additive_blend'], disc['fixed_opacity']


class BlendTests(unittest.TestCase):
    def test_fixed_additive_weights(self):
        for weight in (0, 32, 58, 64, 108, 128, 255):
            with self.subTest(weight=weight):
                self.assertEqual(additive_blend((weight << 32) | 0x68), (weight / 128, False))

    def test_source_alpha_ignores_fixed_weight(self):
        self.assertEqual(additive_blend(0x48), (1, True))
        self.assertEqual(additive_blend(0x8000000048), (1, True))

    def test_fixed_source_over(self):
        for strength in (0, 51, 64, 128):
            self.assertEqual(fixed_opacity((strength << 32) | 0x64), strength / 128)
        for state in (None, 0x44, 0x4000000062, 0x4000000068, 0x8100000064):
            self.assertIsNone(fixed_opacity(state))

    def test_other_modes_are_not_additive(self):
        for state in (None, 0x44, 0x42, 0x4000000062, 0x3e00000064):
            with self.subTest(state=state):
                self.assertIsNone(additive_blend(state))


if __name__ == '__main__':
    unittest.main()
