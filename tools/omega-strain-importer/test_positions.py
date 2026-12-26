"""Run with Python, without Blender or game assets."""
from pathlib import Path
import runpy
import unittest

clipped_origin = runpy.run_path(str(Path(__file__).with_name('omega_strain_importer') / 'disc.py'))['clipped_origin']


class PositionTests(unittest.TestCase):
    def test_clipped_first_packet(self):
        ranges = [(0, 65535, -140, 140), (0, 256, -130, -127), (32768, 33024, 0, 1)]
        self.assertEqual(clipped_origin(ranges), -128)
        self.assertEqual(clipped_origin(ranges[::-1]), -128)

    def test_reject_inconsistent_bounds(self):
        with self.assertRaises(ValueError):
            clipped_origin([(0, 65535, -127, 140), (32768, 33024, 0, 1)])

    def test_reject_unanchored_origin(self):
        with self.assertRaises(ValueError):
            clipped_origin([(0, 65535, -140, 140)])


if __name__ == '__main__':
    unittest.main()
