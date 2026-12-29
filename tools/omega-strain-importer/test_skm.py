"""Run with python -m unittest test_skm (no Blender required)."""
import importlib.util
from pathlib import Path
import struct
import unittest

spec = importlib.util.spec_from_file_location("skm", Path(__file__).parent / "omega_strain_importer/skm.py")
skm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(skm)


def packet(vertices, indices, *, base=0, weighted=False):
    header = struct.pack("<10H", base, len(vertices), 231, 0, len(vertices), 2, 1, 0, 1, 1280)
    payload = b"".join(struct.pack("<8H", *(32768 + x for x in (*p, 0, 64, 128, 0, 0))) for p in vertices)
    weights = b"\x2e\xc0\x01\x6c" + b"\0" * 16 if weighted else b""
    return (header + bytes((4, 192, len(vertices) * 2, 109)) + payload + b"\0\0\0\x05" + weights
            + bytes((len(indices), 128, 11, 110)) + bytes(indices))


class SkinMeshTests(unittest.TestCase):
    def test_vif_count_and_weighted_packet(self):
        data = packet([(0, 0, 0), (256, 0, 0), (0, 256, 0)], [128, 129, 2], weighted=True)
        [(points, uv, color)] = skm.triangles(data)
        self.assertEqual(points, ((0, 0, 0), (1, 0, 0), (0, 1, 0)))
        self.assertEqual(uv, ((.25, .5),) * 3)
        self.assertEqual(color, ((128, 128, 128),) * 3)

    def test_retained_slots_and_strip_parity(self):
        first = packet([(0, 0, 0), (256, 0, 0), (0, 256, 0)], [128, 129, 2, 128])
        second = packet([(256, 256, 0)], [128, 129, 130, 3], base=3)
        _, (points, _, _) = list(skm.triangles(first + second))
        self.assertEqual(points, ((0, 1, 0), (1, 0, 0), (1, 1, 0)))

    def test_truncated_packet(self):
        data = packet([(0, 0, 0)], [128, 129, 2])[:-2]
        self.assertEqual(list(skm.triangles(data)), [])
