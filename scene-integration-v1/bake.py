"""Optional material build. Run with the local materials-v2 package on PYTHONPATH."""

import sys
from pathlib import Path

from materials import bake

if __name__ == "__main__":
    dst = Path(sys.argv[1])
    for name in ["oak", "linen"]:
        bake(name, dst / "tiles" / name, resolution=512, age=0.34, seed=35)
