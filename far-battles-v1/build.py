"""Export the eight independent, static assembly states in glTF metres."""

import sys
from pathlib import Path
from tableau import make, PARTS
from export import GLB

if __name__ == "__main__":
    out = Path("assets")
    out.mkdir(exist_ok=True)
    for key in sys.argv[1:] or PARTS:
        scene = make(key)
        GLB(scene).write(out / (key + ".glb"))
