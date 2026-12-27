#!/usr/bin/env python3
"""Deliver the portrait of a cat who definitely didn't touch the sofa.

The evidence says otherwise: claw tears with stuffing bursting
out, a cat-shaped dent in the cushion, orange fur everywhere, a
toppled torn cushion on the floor, and a tuft of stuffing stuck
on the tabby's head while it stares up in total innocence. The
1024x1024 picture ships in this repository as entry.png; this
program walks its PNG chunks to prove the file is whole and
inside the 1 MiB gate, then copies the bytes untouched to the
output folder so every run yields a byte-identical entry.png.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_IMAGE = HERE / "entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
SIZE_GATE_BYTES = 1_048_576
REQUIRED_WIDTH = 1024
REQUIRED_HEIGHT = 1024


def inspect_png(data: bytes) -> tuple[int, int]:
    """Walk the chunk list; return (width, height) of a whole PNG."""
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with a PNG signature")
    width = height = None
    saw_end = False
    offset = len(PNG_SIGNATURE)
    while offset + 8 <= len(data):
        (chunk_length,) = struct.unpack(">I", data[offset:offset + 4])
        chunk_type = data[offset + 4:offset + 8]
        body_start = offset + 8
        body_end = body_start + chunk_length
        if body_end + 4 > len(data):
            raise ValueError(f"chunk {chunk_type!r} runs past end of file")
        if chunk_type == b"IHDR":
            width, height = struct.unpack(
                ">II", data[body_start:body_start + 8]
            )
        if chunk_type == b"IEND":
            saw_end = True
            break
        offset = body_end + 4  # skip body plus its CRC
    if width is None or height is None:
        raise ValueError("entry.png has no IHDR chunk")
    if not saw_end:
        raise ValueError("entry.png is truncated: no IEND chunk")
    return width, height


def validate_image(data: bytes) -> None:
    """Enforce the size gate and the exact square dimensions."""
    if len(data) > SIZE_GATE_BYTES:
        raise ValueError(
            f"entry.png is {len(data)} bytes, over the 1 MiB gate"
        )
    width, height = inspect_png(data)
    if (width, height) != (REQUIRED_WIDTH, REQUIRED_HEIGHT):
        raise ValueError(
            f"entry.png is {width}x{height}, "
            f"expected {REQUIRED_WIDTH}x{REQUIRED_HEIGHT}"
        )


def deliver() -> Path:
    """Validate the shipped picture and copy it to the output."""
    data = SOURCE_IMAGE.read_bytes()
    validate_image(data)
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / "entry.png"
    shutil.copyfile(SOURCE_IMAGE, destination)
    destination.chmod(0o644)
    return destination


def main() -> int:
    destination = deliver()
    size = destination.stat().st_size
    print(f"definitely-innocent tabby delivered to {destination} ({size} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
