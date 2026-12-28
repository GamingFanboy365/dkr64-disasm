"""Run with: .venv/bin/python -m unittest discover tests. Uses made-up data only, no ROM needed."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import assets
import dinosaur_planet as dino


def texture(fmt, width, height, pixels, palette=b""):
    head = bytearray(0x20)
    head[0:3] = width & 255, height & 255, fmt
    head[0x1B] = width >> 8 << 4 | height >> 8
    return bytes(head) + pixels + palette


class Files(unittest.TestCase):
    def test_table(self):
        parts = [bytes([i]) * i for i in range(74)]
        offsets = [sum(map(len, parts[:i])) for i in range(75)]
        rom = bytes(dino.TABLE) + struct.pack(">76I", 74, *offsets)
        rom = rom.ljust(dino.DATA, b"\0") + b"".join(parts)
        self.assertEqual(dino.files(rom), parts)


class Textures(unittest.TestCase):
    def test_frames(self):
        one, two = b"first", b"second"
        packed = [assets.deflate(x) for x in (one, two)]
        head = struct.pack(">6I", 24, 5, 24 + len(packed[0]), 6, 24 + sum(map(len, packed)), 0)
        entry = head + b"".join(packed)
        single = assets.deflate(b"alone")
        table = struct.pack(">4I", 2 << 24, 1 << 24 | len(entry), len(entry) + len(single), assets.END)
        self.assertEqual(list(dino.frames(table, entry + single)), [(0, 0, one), (0, 1, two), (1, 0, b"alone")])

    def test_palette_and_swapped_lines(self):
        palette = struct.pack(">16H", 0xF801, 0x07C1, *[1] * 14)
        rows = b"\x00\x00\x00\x00\x11\x11\x11\x11" + b"\x11\x11\x11\x11\x00\x00\x00\x00"    # the second line is swapped
        width, height, rgba = dino.picture(texture(7, 16, 2, rows, palette))
        self.assertEqual((width, height), (16, 2))
        self.assertEqual(rgba[:64], rgba[64:])
        self.assertEqual((rgba[:4], rgba[32:36]), (b"\xff\0\0\xff", b"\0\xff\0\xff"))

    def test_wide(self):
        self.assertEqual(dino.picture(texture(2, 320, 1, bytes(320)))[:2], (320, 1))

    def test_near(self):
        base = bytes(range(256)) * 4
        close = bytes(min(255, b + 2) for b in base)
        far = bytes(255 - b for b in base)
        known = [(n, p, dino.sums(p)) for n, p in (("far", far), ("close", close))]
        difference, name, _ = dino.near(base, known)
        self.assertEqual(name, "close")
        self.assertLess(difference, 2.01)
        self.assertIsNone(dino.near(base, known[:1]))


class Models(unittest.TestCase):
    def test_points_and_textures(self):
        corners = [(0, 0, 0), (10, 0, 0), (0, 10, 0), (0, 0, 0)]
        model = bytearray(0x80)
        struct.pack_into(">2I", model, 0, 0x80 + 64, 0x80)
        struct.pack_into(">2h", model, 0x62, 4, 2)
        model[0x73] = 1
        model += b"".join(struct.pack(">3h10x", *c) for c in corners) + struct.pack(">I4x", 77)
        entry = bytes(8) + assets.deflate(bytes(model))
        table = struct.pack(">3I", 0, len(entry), assets.END)
        self.assertEqual(list(dino.dino_models(table, entry)), [(0, {77}, set(corners), 2)])


if __name__ == "__main__":
    unittest.main()
