#!/usr/bin/env python3
"""news-image-20261204 entry: deliver the day's front page to /output/entry.png.

The picture itself (entry.png, beside this file) is the entry: a 1024x1024
newspaper front page summing up Friday 4 December 2026. This program copies
it, byte for byte, to the output directory and refuses loudly if the file
is past the gate's limits, so a bad asset fails here before it fails there.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_SIDE = 1024

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"


def png_size(data: bytes) -> tuple[int, int] | None:
    """Width and height from a PNG's IHDR chunk, or None if not a PNG."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def check_limits(path: Path) -> list[str]:
    """One line per gate limit the picture is past; empty when it is clean."""
    data = path.read_bytes()
    problems: list[str] = []
    if len(data) > MAX_BYTES:
        problems.append(f"{path.name} is {len(data):,} bytes (max {MAX_BYTES:,})")
    size = png_size(data)
    if size is None:
        problems.append(f"{path.name} is not a PNG whose size can be read")
    else:
        width, height = size
        if width > MAX_SIDE or height > MAX_SIDE:
            problems.append(
                f"{path.name} is {width}x{height} pixels (max {MAX_SIDE}x{MAX_SIDE})"
            )
        elif width < 1 or height < 1:
            problems.append(f"{path.name} is {width}x{height} pixels (min 1x1)")
    return problems


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(SOURCE, target)
    if target.read_bytes() != SOURCE.read_bytes():
        print("main.py: copy landed corrupted; bytes differ from entry.png", file=sys.stderr)
        return 1
    problems = check_limits(SOURCE)
    if problems:
        print("main.py: copied entry.png, but the gate refuses it:", file=sys.stderr)
        for line in problems:
            print(f"  {line}", file=sys.stderr)
        return 1
    size = png_size(SOURCE.read_bytes())
    print(f"main.py: entry.png -> {target} ({SOURCE.stat().st_size:,} bytes, {size[0]}x{size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
