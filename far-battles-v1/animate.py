"""Write one 96-frame RGB24 clip to a pipe. Never start an encoder from this code."""

import sys
from tableau import make, COUNTS
from ground import Set
from procession import muster
from frame import batch, combine, shot


def clip(key, width=960):
    if key not in ("march", "flight", "ranks", "runners", "siege"):
        raise ValueError(key)
    background = make(key, count=0)
    base = batch(background)
    for i in range(96):
        t = i / 24
        geom = base
        if key in COUNTS:
            bodies = muster(Set(key), key, t, COUNTS[key])
            geom = combine(base, batch(bodies))
        image, _ = shot(background, clock=t, geo=geom, width=width, aa=1, rays=3)
        sys.stdout.buffer.write(image.tobytes())


if __name__ == "__main__":
    clip(sys.argv[1])
