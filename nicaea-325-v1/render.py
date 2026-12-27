"""Render all shots directly from GLB, with independent morning, day and evening light."""

from shoot import render, ROOT
from lake import SETS
import sys

if __name__ == "__main__":
    folder = ROOT / "work" / "stills"
    folder.mkdir(exist_ok=True, parents=True)
    for name in sys.argv[1:] or SETS:
        render(name, width=1920, aa=5, ao=11, out=folder)
