"""Raw video output to stdout. Encode with a separate program as in README."""

import sys
from pathlib import Path
from time import perf_counter

import numpy as np

import curtain
from scene import expose, render

FPS = 24
SECONDS = {"whole": 7, "threads": 7, "noon": 120, "split": 6, "fixed": 6, "moving": 6}


def setup(name, t, level=2, seed=87):
    if level not in (1, 2, 3) or not 0 <= t <= SECONDS[name]:
        raise ValueError("invalid time or strength")
    if name in ("whole", "threads"):
        geo, lights = curtain.geometry(t, level, seed)
        return geo, curtain.WIDE if name == "whole" else curtain.MID, 6, lights, []
    if name == "noon":
        import noon

        return noon.geometry(seed)
    if name == "split":
        import split

        return split.geometry(t, level, seed)
    import tremor

    return tremor.geometry(t, level, seed, name == "moving")


def evaluate(name, t=0.0, level=2, seed=87):
    """Scene payload for the card interface. Radiance gain applies to daylight alone."""
    from noon import light
    from scene import KEYS, MATERIALS, unit

    (v, f), view, h, lights, cloud = setup(name, t, level, seed)
    return {
        "vertices": v,
        "faces": f,
        "materials": MATERIALS.copy(),
        "camera": view,
        "mode": h,
        "sun": unit(KEYS[h]),
        "lamps": lights,
        "cloud": cloud,
        "irradiance": light(t, level) if name == "noon" else 1.0,
        "seconds": SECONDS[name],
    }


def frame(name, t, level=2, seed=87, width=768, aa=2, ns=2):
    if name == "noon":
        import noon

        return expose(noon.layers(width, aa, ns, seed), noon.light(t, level))
    return render(*setup(name, t, level, seed), width=width, aa=aa, ns=ns)


def play(name, level=2, seed=87, width=768):
    p = Path("out")
    p.mkdir(exist_ok=True)
    start = perf_counter()
    levels = []
    for i in range(SECONDS[name] * FPS):
        a = frame(name, i / FPS, level, seed, width)
        levels.append(a.mean(axis=(0, 1)))
        sys.stdout.buffer.write(a.tobytes())
        if i % 48 == 0:
            print(name, i, round(perf_counter() - start, 3), file=sys.stderr)
    print(name, "done", round(perf_counter() - start, 3), file=sys.stderr)
    np.savetxt(p / (name + "-rgb.csv"), levels, delimiter=",")


if __name__ == "__main__":
    play(sys.argv[1], *map(int, sys.argv[2:]))
