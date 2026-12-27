"""Compose all eight aligned GLBs and expose ground and line-of-sight queries."""

import sys, time, ctypes as C
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
import view
from shots import *
from view import L, lib, ptr


def rays(o, d):
    p = np.ascontiguousarray(o, "f").reshape(-1, 3)
    d = np.ascontiguousarray(np.broadcast_to(unit(V(d)), p.shape), "f")
    result = np.zeros(len(p), "f")
    lib.distances(len(p), ptr(p), ptr(d), ptr(result))
    return result.astype(float)


def levels(x, y):
    t, u = address(x, y)
    if -2 < t < 601 and abs(u) < width(t) / 2:
        return stepz(t)
    for k, (o, w, d) in PADS.items():
        if abs(x - o[0]) <= w and abs(y - o[1]) <= d:
            return o[2] + ((y - o[1]) * 0.104 if k == "lane" else 0.0)
    if -160 < x < 160 and -297 < y < -255:
        return -20.75
    return float(hill(x, y))


def ground(x, y):
    # Walkable layer only, avoiding the roofs overhead.
    top = levels(x, y) + 0.6
    d = rays([x, y, top], -Z)[0]
    if d > 2.2:
        raise ValueError("No floor nearby")
    return top - d


MARKERS = {
    "city": [[-52, -284, 90], [-39, -289, 90], [10, -281, 90]],
    "ascent": [[*tick(t)[:2], 90 + np.degrees(twist)] for t in (118.2, 123.0, 129.0, 157.33)],
    "lane": [[LANE[0], LANE[1] + y, 90.0] for y in (-7.0, -3.0, 1.0, 7.0, 12.0)],
    "court": [[COURT[0] + x, COURT[1] + y, 90.0] for x, y in [(-3, -4), (2.7, 1), (-2, 3.13)]],
    "camp": [[CAMP[0] + x, CAMP[1] + y, 90.0] for x, y in [(-2.0, -5.0), (-1.0, -4.0), (0.5, -3.0)]],
    "gate": [[GATE[0], GATE[1] + y, 90.0] for y in (-12.0, -4.0, 0.53, 9.0)],
}


def make(place="city"):
    if place not in KEYS:
        raise ValueError(place)
    start = time.perf_counter()
    view.setshot(FILES)
    return dict(
        files=[ROOT / "models" / (k + ".glb") for k in FILES],
        ground=ground,
        size_m=view.extents["hills" if place == "city" else place],
        stand=MARKERS[place],
        views={k: v for k, v in SHOTS.items() if v[0] == place},
        seconds=time.perf_counter() - start,
    )


if __name__ == "__main__":
    one = make()
    print("load", round(one["seconds"], 3))
    for k, (_, _, eye, target, *_) in SHOTS.items():
        vec = V(target) - eye
        length = np.linalg.norm(vec)
        d = rays(eye, vec)[0]
        print(f"{k:10s} range {d:7.2f} aim {length:7.2f} ratio {d / length:5.2f}", flush=True)
