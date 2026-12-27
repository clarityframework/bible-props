"""Directional sea. A set of intersecting wave trains and two steeper crests."""

import numpy as np
from .geometry import unit

from pathlib import Path
import ctypes as ct

field = ct.CDLL(str(Path(__file__).with_name("sea.so")))
field.waterline.argtypes = [ct.c_int, ct.c_float, ct.c_float, ct.c_int, ct.c_void_p, ct.c_void_p]
field.waterline.restype = None


def tide(x, y, rev):
    theta = np.deg2rad(34)
    a = (x - 14) * np.cos(theta) + (y + 71) * np.sin(theta)
    b = (y + 71) * np.cos(theta) - (x - 14) * np.sin(theta)
    uv = np.stack([a, b], -1).astype("f", order="C")
    h = np.empty(uv.shape[:-1], dtype="f")
    field.waterline(2, 18.6, 2.0, h.size, uv.ctypes.data, h.ctypes.data)
    z = h.astype(float) * 2.62
    for i, (b, s) in enumerate([(-16.0, 3.4), (-43.0, 4.8), (-71.0, 2.7), (-102.0, 4.4)]):
        t = y - b + 0.26 * np.sin(0.91 * x) + np.sin(0.24 * x - i) * 2 + x * (0.165 if i % 2 else -0.21)
        z += (
            s
            * np.exp(-((t / (3.1 + 0.7 * np.tanh(t))) ** 2))
            * (0.76 + 0.21 * np.cos(i + 0.21 * x) + 0.05 * np.cos(0.8 * x))
        )
    return z * np.clip((1 - y) * 0.126, 0, 1)


def wave(rev):
    u = np.linspace(-1, 1, 320)
    a = np.linspace(0, 1, 356)
    x, y = np.meshgrid(92 * u, 1.65 - 143 * a)
    if rev >= 2:
        u = np.linspace(-1, 1, 428)
        a = np.linspace(0, 1, 461)
        x, y = np.meshgrid(18 * u + 74 * u**3, 1.65 - 39 * a - 104 * a**2)
    z = tide(x, y, rev)
    dx = tide(x + 0.03, y, rev) - tide(x - 0.03, y, rev)
    dy = tide(x, y + 0.03, rev) - tide(x, y - 0.03, rev)
    if rev >= 2:
        dy, dx = [d * 0.06 for d in np.gradient(z, y[:, 0], x[0])]
    p = np.stack([x, y, z], -1)
    n = unit(np.stack([-dx, -dy, dx * 0 + 0.06], -1))
    v = np.concatenate([p, n, np.tile([0.013, 0.092, 0.12], (*x.shape, 1))], 2)
    j = np.arange(x.size).reshape(x.shape)[:-1, :-1].ravel()
    k = len(u)
    f = np.vstack([j[:, None] + [0, k, k + 1], j[:, None] + [0, k + 1, 1]])
    return v.reshape(-1, 9), f
