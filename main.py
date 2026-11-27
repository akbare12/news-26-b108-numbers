#!/usr/bin/env python3
"""news-image-20261126 entrypoint (stdlib only).

Copies the pre-rendered entry.png (built at build time by gen.py with
PIL) into the grader output directory. No third-party imports: the
grader runs with the standard library only, so PIL/numpy must never
appear here. The image itself is a fixed asset; this program only
moves its exact bytes.

Layout V104, account b108: Thursday 26 November 2026, 50 stories,
10 regions. Heroes: Macy's 100th parade postponed; Hormuz tanker
mine claim; Trump tariff rebound. Rendered by gen.py; verified by
the layout asserts inside gen.py (all text bboxes inside their
boxes, map dots on land, labels clear of dots/header).

Run:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

The copy is deterministic: same input bytes give the same output
bytes on every run, so the grader's two runs match exactly.
"""
import hashlib
import os
import shutil
import sys

SRC_NAME = "entry.png"
MAX_BYTES = 1048576
MAX_SIDE = 1024


def png_size(path):
    """Read PNG width/height from the IHDR chunk, stdlib only."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("source is not a PNG file")
    if head[12:16] != b"IHDR":
        raise SystemExit("PNG has no IHDR chunk")
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    return width, height


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, SRC_NAME)
    if not os.path.isfile(src):
        raise SystemExit("missing %s next to main.py" % SRC_NAME)

    size = os.path.getsize(src)
    if size > MAX_BYTES:
        raise SystemExit("entry.png over 1 MiB: %d bytes" % size)
    width, height = png_size(src)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit("entry.png over 1024px: %dx%d" % (width, height))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, SRC_NAME)
    before = sha256_file(src)
    shutil.copyfile(src, dst)
    after = sha256_file(dst)
    if before != after:
        raise SystemExit("copy sha mismatch: %s != %s" % (before, after))
    if os.path.getsize(dst) != size:
        raise SystemExit("copy size mismatch")
    print("entry.png %dx%d %d bytes sha256=%s" % (width, height, size, after))
    print("wrote %s" % dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
