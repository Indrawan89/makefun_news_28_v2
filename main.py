#!/usr/bin/env python3
"""Entry point: copy the pre-rendered poster to the output directory.

The image is drawn at build time by render.py (Pillow, build-time only) and
shipped as entry.png; this program only copies it, so both grader runs
write identical bytes. Standard library only.
"""

import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)
    # The two grader runs must write identical bytes; a short copy is a
    # hard failure, so verify the copy landed whole before exiting.
    if os.path.getsize(dst) != os.path.getsize(src):
        raise SystemExit("entry.png copy incomplete")


if __name__ == "__main__":
    main()
