"""Build only the requested GLBs, or all six in a repeatable order."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from sights import *

if __name__ == "__main__":
    l = int(sys.argv[1])
    assert l in [1, 2, 3, 4]
    (ROOT / "models").mkdir(exist_ok=True)
    for k in sys.argv[2:] or KEYS:
        build(k, l)
