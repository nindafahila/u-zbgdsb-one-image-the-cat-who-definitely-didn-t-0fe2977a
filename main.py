#!/usr/bin/env python3
"""Deliver the entry image: an orange tabby sitting beside a teal
sofa it definitely never touched, wearing total innocence while
claw tears, a cat-shaped dent, fur and a toppled cushion give it
away, with a tuft of stuffing stuck on its head.

The picture ships in this repository as entry.png (1024x1024 PNG,
under the 1 MiB gate). This program validates the PNG header and
dimensions, then copies the bytes untouched to the output folder so
every run produces a byte-identical /output/entry.png.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def png_dimensions(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    os.umask(0o022)
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    dims = png_dimensions(data)
    if b"IEND" not in data[-16:]:
        raise ValueError("entry.png is truncated (no IEND chunk)")
    if dims != EXPECTED:
        raise ValueError(f"entry.png is {dims[0]}x{dims[1]}, expected 1024x1024")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    os.chmod(dest, 0o644)
    print(f"wrote {dest} ({len(data)} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# Post-open revision: verified entry gate and output before submit.
