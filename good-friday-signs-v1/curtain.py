"""Released hanging pleats. Neutral material coordinates stay on the moving faces."""

from functools import lru_cache

import numpy as np

from mesh import V, Y, Z, faces, smooth, unit
from scene import Set, group, xyz

WIDTH = 4.65
DROP = 18.0
TOP = 18.26
LEVEL = (0.705, 1.0, 1.227)
NY, NX = 197, 90


def displacement(t, d, level):
    lag = 0.48 + 2.42 * (d / DROP) ** 0.88
    a = np.maximum(0, t - lag)
    decay = np.exp(-1.695 * a) * (1 - smooth(2.38, 3.32, a))
    pull = 1 - decay * (np.cos(2.72 * a) + 1.695 / 2.72 * np.sin(2.72 * a))
    return pull * LEVEL[level - 1], a


@lru_cache(8)
def profile(side, seed):
    rng = np.random.default_rng(seed)
    d, q = np.meshgrid(np.linspace(0, DROP, NY), np.linspace(0, 1, NX), indexing="ij")
    seam = (
        0.052 * np.sin(0.97 * d)
        + 0.03 * np.sin(4.2 * d + 0.7)
        + 0.016 * np.cos(14.3 * d)
        + rng.uniform(-0.019, 0.019, (NY, 1))
    )
    wav = rng.uniform(0.0, 6.0)
    x0 = side * q * WIDTH + seam * (1 - q)
    phase = (
        6.32 * np.pi * q
        + 0.64 * np.sin(7 * q + 0.24 * d + 0.72 * side + wav)
        + 0.127 * np.sin(19.4 * q - 0.9 * d + wav)
        + side * 0.3
    )
    f = (
        0.245
        + 0.036 * np.sin(q * 8.7 + 0.52 * d + side)
        + 0.029 * np.sin(d * 0.7 - q * 15)
    )
    fold = (
        f * np.sin(phase)
        + 0.065 * np.sin(phase * 2 + 0.027 * d)
        + 0.037 * np.sin(phase * 3.133 + 0.4 * d)
    )
    y0 = (
        fold * np.minimum(smooth(0, 0.118, q), smooth(1, 0.865, q))
        + 0.081 * np.sin(7 * q + d * 0.73) * q * (1 - q) * 4
        + 0.079 * np.sin(0.71 * d + wav) * (1 - q)
    )
    z0 = (
        TOP
        - d
        + smooth(15, DROP, d)
        * (0.043 * np.sin(q * 18.0 + side) * q + 0.024 * np.cos(12 * q))
    )
    return d, q, x0, y0, z0, phase


def cloth(t, level=2, seed=87, side=1):
    d, q, x0, y0, z0, phase = profile(side, seed)
    open_, _age = displacement(t, d, level)
    # Horizontal gathering takes up the free width as extra fold depth.
    tension = open_ * (1 - q) ** 1.69
    drop = 1 + 0.155 * np.cos(d * 0.339) - 0.12 * np.sin(d * 0.194 + 0.33)
    swing = 0.073 * open_ * np.sin(0.86 * side - 0.33 * d)
    x = (
        x0
        + side * tension * drop * (1.421 + side * 0.092 + 0.023 * np.sin(d * 3.27))
        + 0.26 * swing * (1 - q)
    )
    sag = 0.18 - 0.18 * smooth(0, 1, q)
    z = (
        z0
        - open_ * sag * (0.53 + 0.47 * np.cos(d * 0.181))
        + open_ * 0.087 * (1 - q) * smooth(6, 18, d)
    )
    y = (
        y0 * (1 + 0.377 * tension)
        + tension
        * (
            0.152 * np.sin(phase + 0.53 * d)
            + 0.157 * side
            + 0.165 * np.cos(0.57 * d + side)
        )
        + 1.012 * swing * (1 - q)
    )
    return xyz(x, y, z)


@lru_cache(8)
def bundles(seed, side):
    rng = np.random.default_rng(seed + 777 + side)
    ix = np.arange(0, NY - 1)
    ix = np.repeat(ix, 3)
    u = rng.random(len(ix))
    length = rng.uniform(0.046, 0.238, len(ix))
    length[::8] *= 1.56
    order = rng.uniform(-1.0, 1.0, (5, len(ix)))
    return ix, u, length, order


def thread_path(p, t, level, seed, side):
    i, u, length, (v, w, s, h, c) = bundles(seed, side)
    root = p[i, 0] * (1 - u[:, None]) + p[i + 1, 0] * u[:, None]
    a = (i + u) / (NY - 1)
    release, _age = displacement(t, a * 18, level)
    start = release / LEVEL[level - 1]
    q = np.linspace(0, 1, 8)[None, :]
    curve = q * start[:, None]
    curl = np.sin(q * 9.1 + c[:, None] * 4.0) * q
    pull = length[:, None] * curve
    dx = -side * pull * (0.874 + 0.165 * w[:, None] - 0.37 * q + 0.173 * curl)
    dy = pull * (v[:, None] * 0.424 - 0.297 + 0.119 * curl)
    dz = pull * (s[:, None] * 0.31 - 0.82 * q + 0.112 * curl - 0.21)
    path = root[:, None, :] + xyz(dx, dy, dz)
    return path, (0.0047 + 0.0023 * h + 0.0028 * (i % 6 == 0)) * start


def fabric(t, level, seed, fine=False):
    s = Set(seed)
    for side in [-1, 1]:
        p = cloth(t, level, seed, side)
        _d, _q, x0, _y0, z0, _phase = profile(side, seed)
        uv = xyz(x0, 0.0, z0)
        for sh in [-1, 1]:
            s.grid(p + Y * sh * 0.026, "velvet", uv)
        for edge in [p[:, 0], p[:, -1], p[0], p[-1]]:
            s.grid(np.stack([edge - 0.026 * Y, edge + 0.026 * Y], 1), "wine")
        path, r = thread_path(p, t, level, seed, side)
        # Triangular bundles, buried inside the textile until their release.
        for j, color in enumerate(["thread", "wine", "cloth"]):
            fiber = path[j::3]
            rad = r[j::3, None, None, None]
            if fine:
                from scipy.interpolate import CubicSpline

                fiber = CubicSpline(np.linspace(0, 1, 8), fiber, axis=1)(
                    np.linspace(0, 1, 22)
                )
            segments = 8 if fine else 4
            a = np.linspace(0, np.pi * 2, segments)
            dirs = xyz(0.3 * np.cos(a), np.cos(a), np.sin(a))
            taper = 1 - 0.781 * np.linspace(0.0, 1.0, fiber.shape[1]) ** 2
            v = fiber[:, :, None, :] + rad * dirs * taper[None, :, None, None]
            f = (
                faces(fiber.shape[1], segments)[None]
                + np.arange(len(v))[:, None, None] * segments * fiber.shape[1]
            )
            s.add(v, f, color, np.broadcast_to(unit(dirs), v.shape))
        for i in range(2, NX, 10):
            a = p[0, i]
            b = V([a[0], -0.395, 18.67])
            s.rod(a, b, 0.041, "wine", 8)
            s.ring(b, Y, 0.082, 0.022, "bronze", 12, 6)
    return s.pack()


@lru_cache(6)
def porch(seed=87, clear=18.46, span=9.3, jamb=1.54):
    s = Set(seed)
    lights = []
    w = span / 2
    for side in [-1, 1]:
        x = side * (w + jamb * 0.50)
        for j in range(12):
            s.block(
                [x, 0, (j + 0.5) * clear / 12], [jamb, 1.76, clear / 12], "lime", 0.033
            )
        for i in range(18):
            s.block(
                [side * (w + jamb + 3.52), 0.24, i * 1.156 + 0.578],
                [7.04, 1, 1.156],
                "stone",
                0.033,
            )
        for a, b, m in [
            (0.14, 0.26, "bronze"),
            (0.34, 0.082, "pearl"),
            (clear - 0.3, 0.15, "gold"),
            (clear - 0.095, 0.18, "stone"),
        ]:
            s.block([x, -0.985, a], [jamb + 0.27, 0.42, b], m, 0.022)
        for u in (0.11, 0.46, 0.83):
            s.block(
                [side * (w + jamb * u), -0.891, clear * 0.5],
                [0.089, 0.119, clear - 0.94],
                "gold",
                0.014,
            )
        for k in range(12):
            z = 0.81 + 1.53 * k
            s.oval([x, -0.921, z], [0.195, 0.081, 0.247], "bronze", n=16)
            s.oval([x, -0.985, z], [0.105, 0.071, 0.125], "gold", n=12)
        col = V([side * (w + jamb + 1.46), -1.03, 0])
        s.spin(
            col,
            Z,
            [
                (0, 1.44),
                (0.46, 1.44),
                (0.54, 1.29),
                (0.76, 1.23),
                (0.86, 1.28),
                (0.94, 1.076),
                (1.14, 0.994),
                (1.29, 1.05),
                (1.35, 1.036),
                (clear - 1.7, 0.844),
                (clear - 1.52, 0.986),
                (clear - 1.39, 0.996),
                (clear - 0.53, 1.357),
                (clear - 0.417, 1.4),
            ],
            "pearl",
            42,
        )
        for a in [1.02, 1.26, clear - 1.4, clear - 0.63]:
            s.ring(
                col + Z * a,
                Z,
                1.071 if a < 2 else 1.338 if a > clear - 0.82 else 0.95,
                0.062,
                "gold",
                36,
            )
        for z in [1.13, 5.61, 12.3]:
            c = V([side * (w + 0.638), -1.615, z])
            s.rod(c + 0.768 * Y, c, 0.048, "bronze")
            s.spin(
                c,
                Z,
                [
                    (-0.27, 0.05),
                    (-0.08, 0.167),
                    (0, 0.301),
                    (0.091, 0.343),
                    (0.134, 0.338),
                    (0.113, 0.288),
                    (0.04, 0.043),
                ],
                "bronze",
                24,
            )
            s.oval(c + 0.231 * Z, [0.077, 0.076, 0.196], "lamp", n=12)
            lights.append(c + 0.441 * Z)
        for j in range(5):
            xx = w + jamb + 8.2 + 4.8 * j
            for k in range(14):
                s.block(
                    [side * xx, 1.605, k * 1.572 + 0.786],
                    [4.8, 2.2, 1.572],
                    "buff",
                    0.037,
                )
            for k in [1.14, 6.9, 17.8, 19.4]:
                s.block([side * xx, 0.322, k], [4.8, 0.53, 0.26], "stone", 0.035)
        for i in range(15):
            s.block(
                [side * (w + jamb + 6.13), -1.026, i * 1.522 + 0.761],
                [2.25, 3.5, 1.522],
                "stone",
                0.043,
            )
        for k in range(10):
            h = k * 2.1
            s.block(
                [side * (w + jamb + 7.58), 1.3, h + 1.05],
                [1.35, 3.5, 2.1],
                "stone",
                0.03,
            )
        for k in range(4):
            z = 0.1 + k * 0.2
            s.block(
                [side * (w + jamb + 1.46), -1.1, z],
                [3.48 - 0.2 * k, 3.57 - 0.181 * k, 0.2],
                "lime",
                0.02,
            )
    for j in range(8):
        for i in range(-10, 11):
            s.block(
                [2.48 * i + (j % 2) * 1.24, -1.1 - j * 0.86, -0.39 * j - 0.195],
                [2.48, 3.96 + j * 0.07, 0.39],
                "lime",
                0.031,
            )
    s.block([0, 0, clear + 0.36], [span + 1.16, 0.64, 0.72], "oak", 0.033)
    for i, (d, h, m) in enumerate(
        [
            (1.23, 0.31, "gold"),
            (1.57, 0.64, "stone"),
            (1.93, 0.13, "bronze"),
            (2.2, 0.56, "pearl"),
        ]
    ):
        s.block(
            [0, -0.27, clear + 0.64 + sum([0.31, 0.64, 0.13, 0.56][:i]) + h / 2],
            [25, d, h],
            m,
            0.031,
        )
    s.block([0, 8.5, 11], [34, 0.7, 34], "pitch")
    s.block([0, 4.4, -0.21], [22, 7, 0.42], "shade")
    return s.pack(), lights


def geometry(t, level=2, seed=87, fine=False):
    arch, lights = porch(seed)
    return group(arch, fabric(t, level, seed, fine)), lights


WIDE = ([2.53, -31.9, 6.28], [0, 0, 9.04], 29.0)
MID = ([-2.21, -12.9, 8.61], [0, 0, 9.85], 31.0)
DETAIL = ([0.74, -3.06, 11.308], [1.22, 0, 11.427], 46.0)
