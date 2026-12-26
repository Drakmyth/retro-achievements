"""Run with Python, without Blender or game assets."""
from pathlib import Path
import runpy
import struct
import unittest

texture = runpy.run_path(str(Path(__file__).with_name('omega_strain_importer') / 'disc.py'))['texture']


class TextureTests(unittest.TestCase):
    def test_packed_rgb24(self):
        data = bytearray(0xf0)
        struct.pack_into('<6H', data, 0, 5, 0, 2, 2, 24, 1)
        struct.pack_into('<Q', data, 0x80, 1 << 56)
        struct.pack_into('<II', data, 0xa0, 2, 2)
        struct.pack_into('<I', data, 0xd0, 0x30000001)
        data[0xe0:0xec] = bytes(range(12))
        self.assertEqual(texture(data), (2, 2, bytes((0, 1, 2, 255, 3, 4, 5, 255,
                                                      6, 7, 8, 255, 9, 10, 11, 255))))

    def test_linear_psmt4(self):
        data = bytearray(0x580)
        struct.pack_into('<6H', data, 0, 5, 3, 8, 8, 4, 20)
        struct.pack_into('<I', data, 0x38, len(data) - 0x40)
        struct.pack_into('<Q', data, 0x100, 20 << 56)
        struct.pack_into('<II', data, 0x120, 8, 8)
        struct.pack_into('<I', data, 0x150, 0x30000002)
        data[0x164:0x16c] = bytes((7, 9, 11, 32, 13, 15, 17, 128))
        data[0x560:0x580] = b'\x21' * 32
        self.assertEqual(texture(data), (8, 8, bytes((7, 9, 11, 64, 13, 15, 17, 255)) * 32))
        struct.pack_into('<II', data, 0x120, 4, 16)
        with self.assertRaisesRegex(ValueError, 'linear indexed upload'):
            texture(data)

    def test_linear_psmt8(self):
        data = bytearray(0x5a0)
        struct.pack_into('<6H', data, 0, 5, 3, 8, 8, 8, 19)
        struct.pack_into('<I', data, 0x38, len(data) - 0x40)
        struct.pack_into('<Q', data, 0x100, 19 << 56)
        struct.pack_into('<II', data, 0x120, 8, 8)
        struct.pack_into('<I', data, 0x150, 0x30000004)
        data[0x1a0:0x1a4] = bytes((31, 53, 71, 128))  # Index 8 maps to CLUT slot 16.
        data[0x560:0x5a0] = b'\x08' * 64
        self.assertEqual(texture(data), (8, 8, bytes((31, 53, 71, 255)) * 64))


if __name__ == '__main__':
    unittest.main()
