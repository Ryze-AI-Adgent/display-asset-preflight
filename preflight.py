import argparse
import json
import os
from pathlib import Path
import struct
import zlib

VERSION = "0.1.1"
PROFILE = {
    "id": "google-responsive-display-landscape-png",
    "reviewed": "2026-12-02",
    "format": "PNG",
    "min_width": 600,
    "min_height": 314,
    "aspect_ratio": 1.91,
    "relative_tolerance": 0.01,
    "max_bytes": 5120 * 1024,
}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_DEPTHS = {0: {1, 2, 4, 8, 16}, 2: {8, 16}, 3: {1, 2, 4, 8}, 4: {8, 16}, 6: {8, 16}}


def read_exact(file, count):
    data = file.read(count)
    if len(data) != count:
        raise ValueError("Truncated PNG")
    return data


def png_dimensions(file, size):
    if read_exact(file, 8) != PNG_SIGNATURE:
        raise ValueError("Unrecognized PNG signature")
    if read_exact(file, 8) != struct.pack(">I4s", 13, b"IHDR"):
        raise ValueError("Expected 13-byte PNG IHDR")
    header = read_exact(file, 13)
    if zlib.crc32(b"IHDR" + header) != int.from_bytes(read_exact(file, 4), "big"):
        raise ValueError("Invalid PNG IHDR checksum")
    width, height, depth, color, compression, filtering, interlace = struct.unpack(">IIBBBBB", header)
    if not (0 < width < 2**31 and 0 < height < 2**31):
        raise ValueError("Invalid PNG dimensions")
    if depth not in PNG_DEPTHS.get(color, ()) or compression or filtering or interlace not in (0, 1):
        raise ValueError("Unsupported PNG IHDR values")

    previous_kind = b"IHDR"
    saw_palette = False
    saw_idat = False
    idat_bytes = 0
    while file.tell() < size:
        length, kind = struct.unpack(">I4s", read_exact(file, 8))
        if length > min(2**31 - 1, size - file.tell() - 4):
            raise ValueError("Invalid PNG chunk length")
        if kind == b"IHDR":
            raise ValueError("Duplicate PNG IHDR")
        crc = zlib.crc32(kind)
        left = length
        while left:
            data = read_exact(file, min(left, 65536))
            crc = zlib.crc32(data, crc)
            left -= len(data)
        if crc != int.from_bytes(read_exact(file, 4), "big"):
            raise ValueError(f"Invalid PNG checksum at byte {file.tell() - 4}")
        if kind == b"PLTE":
            if saw_palette or saw_idat:
                raise ValueError("PNG PLTE must appear once at most, before the first IDAT")
            if color in (0, 4):
                raise ValueError("PNG PLTE is forbidden for grayscale images")
            max_entries = (1 << depth) if color == 3 else 256
            if length % 3 or not 1 <= length // 3 <= max_entries:
                raise ValueError("Invalid PNG PLTE length for the color type and bit depth")
            saw_palette = True
        elif kind == b"IDAT":
            if saw_idat and previous_kind != b"IDAT":
                raise ValueError("PNG IDAT chunks must be consecutive")
            if color == 3 and not saw_palette:
                raise ValueError("Indexed PNG requires PLTE before the first IDAT")
            saw_idat = True
            idat_bytes += length
        elif kind == b"IEND":
            if length or not idat_bytes or file.tell() != size:
                raise ValueError("Invalid PNG ending or missing image data")
            return width, height
        previous_kind = kind
    raise ValueError("Missing PNG IEND")


def inspect(asset_id):
    row = {
        "asset_id": asset_id, "status": "UNKNOWN", "format": None, "width": None,
        "height": None, "aspect_ratio": None, "bytes": None, "detail": None,
    }
    try:
        path = Path(asset_id)
        if not path.is_file():
            raise ValueError("Expected an existing regular file")
        with path.open("rb") as file:
            row["bytes"] = os.fstat(file.fileno()).st_size
            width, height = png_dimensions(file, row["bytes"])
    except (OSError, ValueError) as error:
        row["detail"] = str(error)
        return row

    row.update(format="PNG", width=width, height=height, aspect_ratio=width / height)
    if width < PROFILE["min_width"] or height < PROFILE["min_height"]:
        row.update(status="DIMENSIONS", detail="Below 600 × 314 pixels")
    elif abs(10_000 * width - 19_100 * height) > 191 * height:
        row.update(status="ASPECT", detail="Outside 1.91:1 ±1%")
    elif row["bytes"] > PROFILE["max_bytes"]:
        row.update(status="BYTES", detail=f"Above {PROFILE['max_bytes']} bytes")
    else:
        row.update(status="PASS", detail="Matches the measured profile checks")
    return row


def main():
    parser = argparse.ArgumentParser(description="Check PNG files against Google responsive-display landscape bounds.")
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("paths", nargs="+", help="Asset paths. Each path is also its report ID.")
    args = parser.parse_args()
    assets = [inspect(path) for path in args.paths]
    print(json.dumps({"profile": PROFILE, "assets": assets}, indent=2))
    return int(any(row["status"] != "PASS" for row in assets))


if __name__ == "__main__":
    raise SystemExit(main())
