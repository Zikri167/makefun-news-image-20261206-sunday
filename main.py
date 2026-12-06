#!/usr/bin/env python3
"""Entry point: copy the pre-rendered front page to the output directory.

Stdlib only, no network. The output directory comes from the
MAKEFUN_OUTPUT_DIR environment variable (default /output). A missing
directory is created with mode 0755 (pinned explicitly so a strict umask
cannot tighten it); an existing directory keeps its mode. The copied
file is chmodded to 0644 so the result is identical under any umask.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir, mode=0o755, exist_ok=True)
        os.chmod(out_dir, 0o755)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
