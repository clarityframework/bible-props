"""Load one stone or an entire formation and query the path in the original coordinates."""

from functools import lru_cache
from pathlib import Path

import numpy as np

from land import KINDS, road
from view import NORMAL, stage

BASE = Path(__file__).resolve().parent / "assets"
PARTS = (*NORMAL, "hand")


def load(kind="chalk", name="site"):
    if kind not in KINDS or name not in (*PARTS, "site"):
        raise ValueError("No such formation")
    return tuple(stage(kind, BASE, NORMAL if name == "site" else [name]))


@lru_cache(4)
def deck(kind):
    return load(kind, "trail")[0][1][:, :3].reshape(143, 295, 3)


def height(p, x, y):
    if np.any(
        (x < p[0, 0, 0]) | (x > p[0, -1, 0]) | (y < p[0, 0, 1]) | (y > p[-1, 0, 1])
    ):
        raise ValueError("outside local ground")
    u = np.minimum(294 - 1e-6, np.interp(x, p[0, :, 0], np.arange(295)))
    v = np.minimum(142 - 1e-6, np.interp(y, p[:, 0, 1], np.arange(143)))
    i = u.astype(int)
    j = v.astype(int)
    x = u - i
    y = v - j
    z = p[:, :, 2]
    return np.where(
        x + y <= 1,
        z[j, i] * (1 - x - y) + z[j, i + 1] * x + z[j + 1, i] * y,
        z[j + 1, i + 1] * (x + y - 1) + z[j + 1, i] * (1 - x) + z[j, i + 1] * (1 - y),
    )


def ground(x, y, kind="chalk"):
    return height(deck(kind), np.asarray(x), np.asarray(y))


def path(x):
    if abs(x) > 9:
        raise ValueError("walk between -9 and 9 m")
    return [
        float(x),
        float(road(x)),
        float(np.degrees(np.arctan(0.1734 * np.cos(x * 0.51)))),
    ]


def path_samples():
    return [path(x) for x in np.arange(-9, 9.01, 0.5)]


BENCH = [-2.21, -0.04, 0.445, -90.0]
