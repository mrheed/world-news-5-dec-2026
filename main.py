"""make.fun news-image-20261205 entry: writes the Saturday 5 December 2026 world front page.

The page is drawn ahead of time by tools/render.py (Pillow, run locally) and kept as entry.png;
this program, standard library only, copies those exact bytes to /output/entry.png, so every
run writes the same file.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def check(path):
    """Warn on stderr if the picture is past the gate's limits (1 MiB, 1024 x 1024)."""
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        print("entry.png is not a PNG", file=sys.stderr)
        return
    w, h = struct.unpack(">II", head[16:24])
    if size > 1048576 or w > 1024 or h > 1024:
        print(f"entry.png past the gate's limits: {size} bytes, {w}x{h}", file=sys.stderr)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(SRC, os.path.join(OUT_DIR, "entry.png"))
    check(SRC)


if __name__ == "__main__":
    main()
