"""Supplementary high-detail views, scale overlays, and timed district."""

import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from build import table
from buildings import EXAMPLES, make
from mesh import V, X, Y, Z
from stone import Site
from town import town
from view import draw, pack, surround

CLOSE = {
    "village": ([0.811, -5.55, 1.43], [1.99, -3.83, 1.94], 56, 0),
    "courtyard": ([0.56, -3.47, 1.44], [2.75, -1.21, 1.61], 66, 1.14),
    "assembly": ([-1.86, 2.18, 1.41], [-3.361, 4.34, 0.63], 65, 1.93),
    "hall": ([-1.626, -2.34, 4.11], [-3.12, -0.17, 4.98], 52, 2.12),
    "basilica": ([0.62, -6.21, 3.09], [2.76, -3.55, 3.19], 67, 2.05),
    "gateway": ([0.286, -4.23, 2.88], [2.58, -2.12, 3.83], 65, 0),
}


def reference(at):
    v = Site("Scale", 5, 0, 0, 1)
    a = V(at)
    m = "figure"
    v.oval(a + 1.578 * Z, [0.086, 0.103, 0.122], m)
    v.rod(a + 1.331 * Z, a + 1.502 * Z, 0.061, m)
    v.oval(a + 1.184 * Z, [0.201, 0.122, 0.287], m, power=0.76)
    v.oval(a + 0.893 * Z, [0.168, 0.116, 0.144], m)
    for s in [-1, 1]:
        k = a + X * s * 0.096
        v.rod(k + 0.083 * Z, k + 0.48 * Z, 0.048, m, 12, 0.067)
        v.rod(k + 0.48 * Z, k + 0.906 * Z, 0.073, m, 12, 0.092)
        v.oval(k + 0.04 * Z + 0.059 * Y, [0.061, 0.143, 0.04], m)
        k = a + X * s * 0.203
        v.rod(k + 1.36 * Z, k + 0.25 * s * X * 0.154 + 0.851 * Z, 0.057, m, 12, 0.039)
        v.oval(k + 0.042 * X * s + 0.805 * Z, [0.041, 0.061, 0.082], m)
    bounds = np.concatenate([p.p for p in v.parts])[:, 2]
    assert abs(np.ptp(bounds) - 1.70) < 0.001
    return v


def preview(folder, width=1920, aa=2, rays=6):
    for k, shot in CLOSE.items():
        s = make(*EXAMPLES[k], lod="near")
        img, t = draw(pack(s, surround(s)), shot, width=width, aa=aa, rays=rays)
        img.save(folder / (k + "-detail.jpg"), quality=92, optimize=True)
        print(k, round(t, 2), flush=True)
    for k in ("village", "steps", "courtyard"):
        s = make("steps") if k == "steps" else make(*EXAMPLES[k])
        if k == "steps":
            pos = (0.617, -1.125, 8 * 0.166)
            shot = ([-4.23, -7.72, 4.86], [0.418, -1.21, 1.745], 59, 0)
        else:
            door = next(e for e in s.openings if e[4] == 0)
            pos = (door[1] - 0.074, door[2] - 0.34, 0)
            shot = ([0.874, pos[1] - 6.141, 1.57], [0.44, pos[1], 1.48], 61, 0)
        img, t = draw(
            pack(s, surround(s), reference(pos)), shot, width=width, aa=aa, rays=rays
        )
        img.save(folder / (k + "-scale.jpg"), quality=90, optimize=True)


def district(folder):
    start = perf_counter()
    s = town()
    geo = pack(s)
    geometry = perf_counter() - start
    rows = []
    for h, name in enumerate(("day", "sunset", "night")):
        tick = perf_counter()
        img, sec = draw(
            geo,
            (s.view, (0, -8, 1.0), 64, 0),
            h,
            width=1920,
            aa=2,
            rays=4,
            lights=s.lights,
        )
        img.save(folder / ("town-" + name + ".jpg"), quality=92, optimize=True)
        duration = perf_counter() - tick
        rows.append(
            (
                name,
                len(s.lots),
                len(geo[1]),
                1920,
                1080,
                geometry,
                sec,
                duration,
                geometry + duration,
            )
        )
        print(name, geometry, duration, flush=True)
        if geometry + duration > 10:
            raise RuntimeError("District over 10 seconds")
    table(
        folder / "timing.csv",
        "light houses faces width height build_s trace_s trace_and_save_s total_s",
        rows,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dest", type=Path)
    parser.add_argument("mode", choices=["close", "district"])
    o = parser.parse_args()
    o.dest.mkdir(parents=True, exist_ok=True)
    (district if o.mode == "district" else preview)(o.dest)
