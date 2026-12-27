"""Shared shapes for carved wood, lamps, earthenware and furniture. Metres, Z up."""

from mesh import *
from math import atan2, sqrt, tau
import csv
from contextlib import contextmanager

GOLD = [0.956, 0.56, 0.119]
SILVER = [0.88, 0.912, 0.964]
IRONWOOD = [0.401, 0.241, 0.133]
RED = [0.699, 0.119, 0.049]
BLUE = [0.041, 0.283, 0.331]
GREEN = [0.157, 0.398, 0.246]
CREAM = [0.957, 0.81, 0.592]
DARK = [0.095, 0.076, 0.056]
TURQ = [0.074, 0.573, 0.614]
OCHRE = [0.88, 0.494, 0.093]
PAPYRUS = [0.978, 0.827, 0.591]
EARTH = [0.87, 0.661, 0.479]
LAMPS = []


def reset(key=144):
    parts.clear()
    pivots.clear()
    markers.clear()
    LAMPS.clear()
    rng.bit_generator.state = np.random.default_rng(key).bit_generator.state


def box(n, p, d, m="Timber", c=1.0, b=0.009, a=0, wear=0.16):
    block(n, m, p, d, c, a, b, wear)


def ell(n, p, d, m="Stucco", c=1.0, a=0, k=12):
    x, y, z = d
    lathe(
        n,
        m,
        p,
        [(max(0.0001, cos(t)), z * sin(t)) for t in np.linspace(-pi / 2, pi / 2, 10)],
        c,
        k,
        a,
        stretch=(x, y),
    )


def disk(n, p, r, h, m="Timber", c=1, k=24, rot=0):
    lathe(
        n,
        m,
        p,
        [
            (r * 0.001, 0),
            (r * 0.953, 0),
            (r, h * 0.133),
            (r, h * 0.886),
            (r * 0.958, h),
            (r * 0.001, h),
        ],
        c,
        k,
        rot,
    )


def loop(n, p, r, w, m="Reed", c=1, axis=0, ratio=1, k=39):
    a = np.linspace(0, tau, k)
    g = np.stack([r * np.cos(a), r * ratio * np.sin(a), a * 0], 1)
    if not np.isscalar(axis):
        g = g @ frame(axis).T
    tube(n, m, g + V(p), w, c, 7)


def hull(n, m, p, c=1.0, uv=None):
    a = np.asarray(p)
    if uv is None:
        x0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a[0], axis=0), axis=1))]
        y0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a[:, 0], axis=0), axis=1))]
        uv = np.stack(np.meshgrid(x0, y0), 2)
    normal = unit(np.cross(np.gradient(a, axis=1), np.gradient(a, axis=0)))
    add(n, m, p, grid(*a.shape[:2]), uv, c, normal.reshape(-1, 3))


def vase(n, p, h, c=(0.853, 0.368, 0.172), handles=True, slim=1.0):
    curve = [
        (0.0001, 0),
        (0.168, 0),
        (0.185, 0.032),
        (0.149, 0.058),
        (0.23, 0.158),
        (0.259, 0.411),
        (0.276, 0.623),
        (0.238, 0.751),
        (0.124, 0.876),
        (0.104, 0.916),
        (0.133, 0.951),
        (0.137, 0.986),
        (0.109, 1.0),
        (0.092, 0.981),
        (0.086, 0.908),
        (0.13, 0.83),
        (0.198, 0.743),
        (0.243, 0.604),
        (0.186, 0.148),
        (0.001, 0.141),
    ]
    lathe(
        n,
        "Terracotta",
        p,
        [(a * h * slim, z * h) for a, z in curve],
        c,
        30,
        rough=0.006,
    )
    for z, w in [(0.73, 0.246), (0.691, 0.26), (0.175, 0.237)]:
        loop(
            n,
            V(p) + [0, 0, h * z],
            h * w * slim,
            h * 0.011,
            "Stucco",
            CREAM if z > 0.7 else DARK,
        )
    if handles:
        for i in (-1, 1):
            tube(
                n,
                "Terracotta",
                p
                + h
                * V(
                    [
                        [i * a * slim, 0, z]
                        for a, z in [
                            (0.101, 0.924),
                            (0.21, 0.904),
                            (0.286, 0.847),
                            (0.305, 0.779),
                            (0.284, 0.723),
                            (0.238, 0.701),
                        ]
                    ]
                ),
                0.024 * h,
                c,
                8,
            )


def grains(n, p, scale, w, count, palette, m="Seed", peak=0.074):
    # Independent low-poly resin nodules or grains of emmer wheat.
    ang = R(0, tau, count)
    t = 0.987 * np.sqrt(R(0, 1, count))
    x = V(p) + np.stack(
        [
            w * t * np.cos(ang),
            w * t * np.sin(ang),
            peak * (1 - t * t) + R(-0.001, 0.002, count),
        ],
        1,
    )
    local = V(
        [
            [-1, 0, 0],
            [1, 0, 0],
            [-0.33, -0.71, 0.096],
            [0.136, 0.672, 0.134],
            [0.12, 0.045, 0.511],
            [0, 0, -0.427],
        ]
    )
    f = V(
        [
            (0, 2, 4),
            (2, 1, 4),
            (1, 3, 4),
            (3, 0, 4),
            (2, 0, 5),
            (1, 2, 5),
            (3, 1, 5),
            (0, 3, 5),
        ]
    )
    u = (np.arange(count) * 6)[:, None, None]
    size = R(scale * 0.63, scale * 1.331, (count, 1, 1))
    q = (local + R(-0.127, 0.127, (count, 6, 3))) * size
    yaw = R(0, tau, (count, 1))
    a, b = q[:, :, 0].copy(), q[:, :, 1].copy()
    q[:, :, 0] = a * np.cos(yaw) - b * np.sin(yaw)
    q[:, :, 1] = a * np.sin(yaw) + b * np.cos(yaw)
    q += x[:, None, :]
    col = V(palette)[rng.integers(0, len(palette), size=count)]
    add(n, m, q, f + u, q[:, :, :2], np.repeat(col, 6, axis=0))


def pad(n, x, y, z, w, d, c, mat="Wool"):
    box(n, (x, y, z + 0.009), (w, d, 0.018), mat, c, 0.002)
    for sign in (-1, 1):
        for i, col in enumerate((CREAM, RED, DARK, CREAM)):
            box(
                n,
                (x + sign * (w * 0.5 - 0.038 - i * 0.038), y, z + 0.019),
                (0.024, d, 0.003),
                mat,
                col,
                0.0007,
            )
        for i in np.arange(-0.49 * w, 0.49 * w, 0.036):
            pole(
                n,
                "Reed",
                (x + i, y + sign * d * 0.49, z + 0.012),
                (
                    x + i + R(-0.012, 0.012),
                    y + sign * (d * 0.5 + R(0.043, 0.083)),
                    z + 0.003,
                ),
                0.0045,
                0.822,
                4,
            )


def trestle(n, x, y, z, w, d, h):
    for i in [-1, 1]:
        for j in [-1, 1]:
            box(
                n,
                (x + i * (w * 0.5 - 0.073), y + j * (d * 0.5 - 0.069), z + h * 0.472),
                (0.078, 0.079, h * 0.944),
                c=0.745,
            )
        box(
            n,
            (x, y + i * (0.5 * d - 0.072), z + h - 0.085),
            (w - 0.095, 0.061, 0.092),
            c=0.762,
        )
    for j in range(4):
        box(
            n,
            (x, y + d * ((j + 0.5) / 4 - 0.5), z + h - 0.023),
            (w, d / 4 - 0.003, 0.046),
        )


def wick(n, p):
    lathe(
        n,
        "Terracotta",
        p,
        [
            (0.0001, 0),
            (0.062, 0),
            (0.093, 0.052),
            (0.084, 0.061),
            (0.054, 0.026),
            (0.001, 0.024),
        ],
        RED,
    )
    ell(n, V(p) + [0.068, 0, 0.079], (0.009, 0.011, 0.026), "WickLight", CREAM)
    LAMPS.append(dict(part=n, xyz=(V(p) + [0.073, 0, 0.108]).tolist(), power=0.64))
