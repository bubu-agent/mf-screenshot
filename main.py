#!/usr/bin/env python3
"""Copy the committed phone-screenshot image to the grader output.

Standard library only. The grader has no Pillow and no network, so the
finished PNG is committed in this repository and copied byte-for-byte.
Both runs write identical bytes.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

os.makedirs(OUT, exist_ok=True)
shutil.copyfile(os.path.join(HERE, "entry.png"),
                os.path.join(OUT, "entry.png"))
