"""Regenerate and render one revision, optionally naming only certain scenes."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from assemble import *

if __name__ == "__main__":
    level = int(sys.argv[1])
    for k in sys.argv[2:] or BUILD:
        compose(k, level)
        still(k, 1280, 4 if level < 3 else 8, 5 if level < 3 else 9, folder=f"work/v{level}")
