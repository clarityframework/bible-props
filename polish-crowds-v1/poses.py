"""Write stand-alone inspection poses. The lamps vary in intensity only."""

import sys
from pathlib import Path

from geometry import export
from measure import inspect
from render import at, load


def sample(out):
    out.mkdir(exist_ok=True, parents=True)
    for name in ("apart", "lamps"):
        s = load(name)
        for k in (0, 23, 57, 84, 119):
            m = at(s, k)
            assert inspect(dict(s, meshes=m))
            export(out / (name + f"-{k:03}.glb"), m)


if __name__ == "__main__":
    sample(Path(sys.argv[1]))
