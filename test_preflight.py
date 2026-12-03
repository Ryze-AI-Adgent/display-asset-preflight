from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import sys
import unittest
import zlib

from preflight import PNG_SIGNATURE, png_dimensions


def chunk(kind, data=b""):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def image(*chunks, color=3, depth=1):
    header = chunk(b"IHDR", struct.pack(">IIBBBBB", 1200, 628, depth, color, 0, 0, 0))
    return PNG_SIGNATURE + header + b"".join(chunks) + chunk(b"IEND")


PALETTE = chunk(b"PLTE", bytes(6))
PIXELS = zlib.compress(bytes(151 * 628))
DATA = chunk(b"IDAT", PIXELS)


class PreflightTest(unittest.TestCase):
    def run_cli(self, *paths):
        result = subprocess.run(
            [sys.executable, "-B", "preflight.py", *paths],
            cwd=Path(__file__).parent, capture_output=True, text=True,
        )
        self.assertIn(result.returncode, {0, 1}, result.stderr)
        return result.returncode, json.loads(result.stdout)

    def test_asset_batch(self):
        names = ("landscape", "square", "oversize", "broken")
        code, report = self.run_cli(*(f"examples/{name}.png" for name in names))
        self.assertEqual(code, 1)
        self.assertEqual(report["profile"]["reviewed"], "2026-12-02")
        assets = report["assets"]
        self.assertEqual([a["asset_id"] for a in assets], [f"examples/{n}.png" for n in names])
        self.assertEqual([a["status"] for a in assets], ["PASS", "ASPECT", "BYTES", "UNKNOWN"])
        self.assertEqual((assets[0]["format"], assets[0]["width"], assets[0]["height"]), ("PNG", 1200, 628))
        self.assertGreater(assets[2]["bytes"], 5_242_880)
        self.assertTrue(assets[3]["detail"])

    def test_single_asset(self):
        code, report = self.run_cli("examples/landscape.png")
        self.assertEqual(code, 0)
        self.assertEqual(report["assets"][0]["status"], "PASS")

    def test_valid_indexed_image_with_consecutive_idat_chunks(self):
        blob = image(PALETTE, chunk(b"IDAT"), chunk(b"IDAT", PIXELS[:4]), chunk(b"IDAT", PIXELS[4:]))
        self.assertEqual(png_dimensions(BytesIO(blob), len(blob)), (1200, 628))

    def test_malformed_chunk_structure(self):
        cases = {
            "missing PLTE": (image(DATA), "PLTE"),
            "malformed PLTE": (image(chunk(b"PLTE", bytes(2)), DATA), "PLTE"),
            "oversized palette": (image(chunk(b"PLTE", bytes(9)), DATA), "PLTE"),
            "duplicate PLTE": (image(PALETTE, PALETTE, DATA), "PLTE"),
            "grayscale PLTE": (image(PALETTE, DATA, color=0), "PLTE"),
            "late PLTE": (image(chunk(b"IDAT"), PALETTE, DATA, color=2, depth=8), "before the first IDAT"),
            "interrupted IDAT": (
                image(PALETTE, chunk(b"IDAT"), chunk(b"tEXt", b"Comment\0Synthetic"), DATA),
                "IDAT",
            ),
            "damaged CRC": (image(PALETTE, DATA[:-1] + bytes([DATA[-1] ^ 1])), "checksum"),
        }
        for reason, (blob, detail) in cases.items():
            with self.subTest(reason=reason):
                with self.assertRaisesRegex(ValueError, detail):
                    png_dimensions(BytesIO(blob), len(blob))
