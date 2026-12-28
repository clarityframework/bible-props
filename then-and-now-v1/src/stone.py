"""Geometry in metres, Z up. All random variations are seeded per site."""

import numpy as np
from pathlib import Path
from math import sin, cos, pi, sqrt, hypot, atan2
from functools import lru_cache

ROOT = Path(__file__).resolve().parents[1]
V = np.asarray
Z = np.array([0, 0, 1.0])


def unit(v):
    a = V(v)
    return a / np.maximum(1.0e-9, np.linalg.norm(a, axis=-1, keepdims=True))


def spin(a):
    return V([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1.0]])


@lru_cache(None)
def rgb(k):
    return (V(list(bytes.fromhex(k))) / 255.0) ** 2.2


STONE, EARTH, GRASS, WOOD, METAL, LAKE, HILL, PLASTER, BRICK, BARK, LEAF, MARBLE = (
    range(12)
)
KEEP, DROP, CHIPS, SILT, BUILD, GROW, LATER, RETIRE = range(8)
limestone = "d7b894"
rough = "ac937b"
dust = "b08e67"
dark = "574938"
iron = "474948"
beige = "e6d6b9"
rng = np.random.default_rng(73)
R = rng.uniform


def pick(a):
    return a[int(R(0, len(a)))]


data = []


def reset(i):
    data.clear()
    rng.bit_generator.state = np.random.default_rng(28172 + 173 * i).bit_generator.state


def put(v, f, c, act=KEEP, known=False, mat=STONE, base=None, tag=""):
    p = np.asarray(v, dtype="f")
    f = V(f, dtype="i")
    centre = (p.max(0) + p.min(0)) * 0.5
    if base is None:
        base = p[:, 2].min()
    color = rgb(c) if isinstance(c, str) else V(c)
    # The same saved parameters drive every frame and each exported mesh.
    data.append(
        (p, f, V(color, "f"), act, int(known), mat, float(base), centre, R(), tag)
    )


corners = (
    V(
        [
            [-1, -1, -1],
            [1, -1, -1],
            [1, 1, -1],
            [-1, 1, -1],
            [-1, -1, 1],
            [1, -1, 1],
            [1, 1, 1],
            [-1, 1, 1],
        ],
        float,
    )
    * 0.5
)
sides = V(
    [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
)


def split(q):
    return V(q)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)


cube = split(sides)


def box(
    at, size, c=limestone, act=KEEP, known=False, mat=STONE, yaw=0.0, base=None, tag=""
):
    p = corners * size
    if yaw:
        p = p @ spin(yaw).T
    put(p + at, cube, c, act, known, mat, base, tag)


def grid(m, n):
    a = np.arange(m * n).reshape(m, n)[:-1, :-1].ravel()
    return split(np.stack([a, a + 1, a + n + 1, a + n], 1))


@lru_cache(None)
def rings(n, l):
    a = np.arange(n * (l - 1))
    b = a + (a % n != n - 1) * 1 - (a % n == n - 1) * (n - 1)
    f = split(np.stack((a, b, b + n, a + n), 1))
    i = np.arange(1, n - 1)
    cap = np.stack([i * 0, i, i + 1], 1)
    return np.vstack((f, cap[:, ::-1], cap + n * (l - 1)))


@lru_cache(None)
def circle(n):
    t = np.arange(n) * 2 * pi / n
    return np.c_[np.cos(t), np.sin(t)]


def rod(a, b, r, c, act=KEEP, known=False, mat=WOOD, top=None, n=8, base=None, tag=""):
    d = unit(V(b) - a)
    u = unit(np.cross([0.0, 1, 0] if abs(d[1]) < 0.85 else [1.0, 0, 0], d))
    e = circle(n) @ V([u, np.cross(d, u)])
    put(
        np.vstack([a + r * e, b + (r if top is None else top) * e]),
        rings(n, 2),
        c,
        act,
        known,
        mat,
        base,
        tag,
    )


def slab(
    at,
    size,
    c=limestone,
    act=KEEP,
    known=False,
    mat=STONE,
    yaw=0.0,
    bevel=0.035,
    worn=0.006,
    base=None,
    tag="",
):
    w, d, h = size
    e = min(0.24 * min(size), bevel)
    # Split corners, vertical arris and a honed top face.
    x = w / 2
    y = d / 2
    xy = V(
        [
            [-x + e, -y],
            [x - e, -y],
            [x, -y + e],
            [x, y - e],
            [x - e, y],
            [-x + e, y],
            [-x, y - e],
            [-x, -y + e],
        ]
    )
    n = 8
    scale = np.maximum(0.6, 1.0 - e / V([x, y]))
    a = np.column_stack([xy, np.full(n, -h / 2)])
    b = np.column_stack([xy, np.full(n, h / 2 - e)])
    t = np.column_stack([xy * scale, np.full(n, h / 2)])
    p = np.vstack([a, b, t])
    if worn:
        p += R(-1, 1, p.shape) * min(worn, e * 0.27)
    if yaw:
        p = p @ spin(yaw).T
    put(p + at, rings(n, 3), c, act, known, mat, base, tag)


def rock(p, r, c=rough, act=KEEP, known=False, mat=STONE, n=7, base=None, tag=""):
    a = np.tile(circle(n), (3, 1)) * np.repeat([0.71, 1.0, 0.54], n)[:, None]
    v = np.c_[a, np.repeat([-0.88, 0.1, 0.89], n)] + R(-0.17, 0.17, (n * 3, 3))
    put(v * r + p, rings(n, 3), c, act, known, mat, base, tag)


def tinted(c, s=0.12):
    return rgb(c) * R(1 - s, 1 + s) * R(0.961, 1.039, 3)


def paving(x0, x1, y0, y1, z, c=beige, w=1.6, d=1.0, act=KEEP, known=False):
    for j, y in enumerate(np.arange(y0, y1 - 0.001, d)):
        dy = min(y1 - y, d)
        x = x0
        while x < x1 - 0.01:
            dx = min(w * R(0.75, 1.4), x1 - x)
            if x1 - x - dx < 0.27 * w:
                dx = x1 - x
            box(
                [x + dx / 2, y + dy / 2, z - 0.1],
                [dx - 0.008, dy - 0.008, 0.2],
                tinted(c),
                act,
                known,
            )
            x += dx


def wall(
    x0,
    x1,
    y,
    z,
    h,
    thick,
    c=limestone,
    act=KEEP,
    known=False,
    w=1.87,
    course=0.73,
    mat=STONE,
    boss=False,
):
    m = max(1, round(h / course))
    for j in range(m):
        z0 = z + h * (j + 0.5) / m
        x = x0
        while x < x1 - 0.018:
            a = min(R(0.61, 1.43) * w, x1 - x)
            if x1 - x - a < 0.39 * w:
                a = x1 - x
            k = tinted(c, 0.183)
            box(
                [x + 0.5 * a, y + R(-0.013, 0.013), z0],
                [a - 0.014, thick, h / m - 0.014],
                k,
                act,
                known,
                mat,
            )
            if boss:
                slab(
                    [x + 0.5 * a, y - thick / 2 - 0.01, z0],
                    [a - 0.143, 0.085, h / m - 0.119],
                    k * 1.056,
                    act,
                    known,
                    mat,
                    bevel=0.025,
                )
            x += a


def fence(
    a,
    b,
    z,
    h=0.98,
    act=BUILD,
    spacing=1.86,
    c=iron,
    thick=0.032,
    poles=0,
    known=True,
    base=None,
):
    a = np.r_[a, z]
    b = np.r_[b, z]
    base = z if base is None else base
    n = max(1, round(np.linalg.norm(b - a) / spacing))
    for v in (1, 0.53, 0.12):
        rod(
            a + Z * h * v,
            b + Z * h * v,
            thick * (0.95 if v == 1 else 0.48),
            c,
            act,
            known,
            METAL,
            n=7,
            base=base,
        )
    for i, v in enumerate(np.linspace(a, b, n * (poles + 1) + 1)):
        r = thick if i % (poles + 1) == 0 else 0.009
        rod(v, v + Z * h, r, c, act, known, METAL, n=6, base=base)
