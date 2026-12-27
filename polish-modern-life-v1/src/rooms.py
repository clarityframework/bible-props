"""Shared walls and furniture. Common coordinates in metres, Z up."""

import time
from mesh import *

ivory = (0.87, 0.806, 0.694)
blue = (0.157, 0.278, 0.303)
umber = (0.29, 0.159, 0.103)
olive = (0.319, 0.368, 0.235)
grey = (0.438, 0.437, 0.421)
ink = (0.043, 0.046, 0.043)
iron = (0.51, 0.528, 0.509)
brass = (0.65, 0.391, 0.14)
anchors = []


def mark(room, name, x, y, angle, z=0, kind="stand"):
    anchors.append(
        dict(
            room=room,
            part=name,
            kind=kind,
            point_m=[x, y, z],
            forward=[round(sin(angle), 6), round(-cos(angle), 6), 0],
        )
    )


def box(name, p, size, col, mat="Enamel", b=0.004, rot=0, w=0.24, d=1):
    block(name, mat, p, size, col, rot, b, w, d)


def ring(name, mat, center, r, tint, thick=0.004, rot=0):
    matx = spin(rot) if np.isscalar(rot) else rot
    tube(
        name,
        mat,
        [
            matx @ [cos(a) * r, sin(a) * r, 0] + V(center)
            for a in np.linspace(0, 2 * pi, 49)
        ],
        thick,
        tint,
        8,
    )


def axis(a):
    return V([[1.0, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]])


def roll(a):
    return V([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]])


def fabric(id, p, mat, tint, density=1, edge=0, stripe=None):
    m, n = p.shape[:2]
    u = np.zeros((m, n, 2))
    u[:, 1:, 0] = np.cumsum(np.linalg.norm(np.diff(p, axis=1), axis=2), axis=1)
    u[1:, :, 1] = np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=2), axis=0)
    c = np.ones((m, n, 3)) * tint
    if stripe:
        k, col = stripe
        c[k] = col
    add(id, mat, p, grid(m, n), u * density, c.reshape(-1, 3))
    if edge:
        for line in (p[0], p[-1], p[:, 0], p[:, -1]):
            tube(id, mat, line, edge, V(tint).reshape(-1, 3).mean(axis=0) * 0.795, 6)


def rounded(name, mat, p, dims, tint, rot=0, ex=0.36, dimple=0):
    # Seamed cushion with slight asymmetric compression.
    t, a = np.meshgrid(
        np.linspace(-pi, pi, 61),
        np.linspace(-pi / 2 + 0.0000001, pi / 2 - 0.0000001, 33),
    )

    def sp(y):
        return np.sign(y) * np.abs(y) ** ex

    x, y, z = (
        sp(np.cos(a)) * sp(np.cos(t)),
        sp(np.cos(a)) * sp(np.sin(t)),
        sp(np.sin(a)),
    )
    z -= dimple * np.exp(-((x + 0.08) ** 2 + (y - 0.17) ** 2) * 3.6) * (z > 0)
    z += 0.051 * np.sin(x * 21 + y * 6) * np.sin(x * 9 - y * 3) + 0.023 * np.sin(
        y * 31 - x * 8
    )
    pts = np.stack([x, y, z], 2) * V(dims) / 2
    m = spin(rot) if np.isscalar(rot) else rot
    pts = pts @ m.T + p
    fabric(name, pts, mat, tint)
    tube(name, mat, pts[16], 0.0029, V(tint) * 0.79, 6)
    # Close both polar rings of the soft box. A small angular gap can still
    # leave a wide hole when a fractional exponent produces a nearly flat top.
    state = rng.bit_generator.state
    for row, side in [(0, -1), (-1, 1)]:
        rim = pts[row, :-1]
        center = np.mean(rim, axis=0)
        cap = np.vstack((rim, center))
        count = len(rim)
        tri = V([[count, i, (i + 1) % count] for i in range(count)])[:, ::side]
        add(name, mat, cap, tri, ((cap - center) @ m)[:, :2], tint, n=side * m[:, 2])
    rng.bit_generator.state = state


def planked(name, a, b, l, h, tile=False):
    box(name, ((a + b) / 2, (l + h) / 2, -0.065), (b - a, h - l, 0.12), 0.18, "Earth")
    w = 0.428 if tile else 0.161
    for i, x in enumerate(np.arange(a, b - 0.0001, w)):
        dx = min(w, b - x)
        cuts = (
            np.arange(l, h + 0.49, 0.426)
            if tile
            else np.r_[l, np.arange(l + R(0.51, 1.6), h - 0.13, 1.62), h]
        )
        for j, y in enumerate(cuts[:-1]):
            d = min(cuts[j + 1], h) - y
            if d < 0.01:
                continue
            c = (
                V([0.738, 0.781, 0.749]) * R(0.83, 1.05)
                if tile
                else V([0.71, 0.684, 0.662]) * R(0.65, 1.05)
            )
            box(
                name,
                (x + dx / 2, y + d / 2, -0.018),
                (d - 0.002, dx - 0.002, 0.036),
                c,
                "Earth" if tile else "Oak",
                0.0026,
                pi / 2,
                0.72,
                2,
            )


def wall(
    id, a, b, u, side=False, z0=-0.01, z1=2.64, tint=ivory, base=True, thick=0.154
):
    def pos(q, z):
        return (u, q, z) if side else (q, u, z)

    angle = pi / 2 if side else 0
    c = (a + b) / 2
    box(
        id,
        pos(c, (z0 + z1) / 2),
        (b - a, thick, z1 - z0),
        tint,
        "Wall",
        0.003,
        angle,
        0.13,
    )
    if z0 < 0.04 and base:
        box(
            id,
            pos(c, 0.053),
            (b - a - 0.012, thick + 0.044, 0.096),
            V(tint) * 0.715,
            "White",
            0.003,
            angle,
            0.48,
        )
        box(id, pos(c, 0.015), (b - a - .022, thick + 0.058, 0.023), 0.37, "Oak", 0.002, angle)


def partition(id, x, y0, y1):
    for l, r in [(-2.68, y0), (y1, 2.39)]:
        wall(id, l, r, x, True)
    wall(id, y0, y1, x, True, 2.065)
    for y in [y0, y1]:
        box(id, (x, y, 1.042), (0.234, 0.075, 2.084), ivory, "White", 0.006)
    box(
        id, (x, (y0 + y1) * 0.5, 2.076), (0.232, y1 - y0 + 0.098, 0.078), ivory, "White"
    )
    box(
        id,
        (x, (y0 + y1) * 0.5, 0.01),
        (0.15, y1 - y0, 0.021),
        0.66,
        "Oak",
        0.006,
        pi / 2,
    )


def window(id, x, a, b, side, lo, hi, frost=False):
    angle = pi / 2 if side else 0

    def loc(y, z, v=0):
        return (x - v, y, z) if side else (y, x + v, z)

    mid = (a + b) / 2
    tone = (0.712, 0.705, 0.641)
    for k in [a, b, mid]:
        box(
            id,
            loc(k, (hi + lo) / 2),
            (0.069, 0.171, hi - lo + 0.044),
            tone,
            "White",
            0.004,
            angle,
        )
        for s in [-1, 1]:
            box(
                id,
                loc(k + s * 0.033, (hi + lo) / 2),
                (0.012, 0.058, hi - lo),
                grey,
                "Enamel",
                0.001,
                angle,
            )
    for z in [lo, hi]:
        box(id, loc(mid, z), (b - a + 0.144, 0.214, 0.061), tone, "White", 0.005, angle)
    box(
        id,
        loc(mid, lo - 0.053, -0.038),
        (b - a + 0.27, 0.29, 0.058),
        0.94,
        "Oak",
        0.006,
        angle,
        0.86,
    )
    if frost:
        for j, k in [(a, mid), (mid, b)]:
            # A continuous surface with denser, blue-grey frost at the edges.
            u, v = np.meshgrid(np.linspace(j, k, 65), np.linspace(lo, hi, 87))
            distance = np.minimum.reduce([u - j, k - u, v - lo, hi - v])
            flecks = (
                0.012 * np.sin(v * 54 + u * 71)
                + 0.018 * np.sin(v * 11 + u * 15)
                + 0.049 * np.sin(u * 8.1)
            )
            feature = np.clip(1.02 - 4.67 * (distance + flecks), 0, 1)
            c = V([0.875, 0.936, 0.97]) * (0.72 + 0.28 * feature[:, :, None])
            p = np.stack([u, np.zeros_like(u) + x, v], 2)
            fabric(id, p, "Pane", c, 1.08)


def rooms():
    l, r = -2.68, 2.39
    west = -4.78
    for a, b, room in [
        (-4.78, -1.0, "Bed"),
        (-1.0, 1.467, "Hall"),
        (1.467, 4.714, "Kitchen"),
    ]:
        planked(room + "Floor", a, b, l, r, room == "Kitchen")
        box(
            room + "Ceiling",
            ((a + b) / 2, (l + r) / 2, 2.71),
            (b - a + 0.002, r - l + 0.15, 0.146),
            0.935,
            "Wall",
        )
    partition("WestPartition", -1.0, -0.487, 0.61)
    partition("EastPartition", 1.467, 0.112, 1.214)
    wall("BedWall", -4.84, -1.0, r)
    wall("BedWall", -4.84, -1.0, l)
    wall("BedWall", l, -1.89, west, True)
    wall("BedWall", 2.045, r, west, True)
    wall("BedWall", -1.89, 2.045, west, True, z1=0.378)
    wall("BedWall", -1.89, 2.045, west, True, z0=2.281)
    window("WestWindow", west, -1.89, 2.045, True, 0.378, 2.281)
    wall("HallWall", -1.0, 1.467, r)
    wall("HallWall", -1.0, -0.447, l)
    wall("HallWall", 0.632, 1.467, l)
    wall("HallWall", -0.447, 0.632, l, z0=2.109)
    wall("KitchenWall", 1.467, 2.14, r)
    wall("KitchenWall", 4.046, 4.77, r)
    wall("KitchenWall", 2.14, 4.046, r, z1=1.084)
    wall("KitchenWall", 2.14, 4.046, r, z0=2.293)
    window("FrostWindow", r, 2.14, 4.046, False, 1.084, 2.293, True)
    wall("KitchenWall", l, r, 4.714, True)
    wall("KitchenWall", 1.467, 4.77, l)
    for name, x, y in [
        ("Bed", -1.615, -0.63),
        ("Bed", -3.218, -0.974),
        ("Hall", 0.093, -1.774),
        ("Hall", 0.113, 0.828),
        ("Kitchen", 2.82, 1.181),
        ("Kitchen", 3.544, -0.54),
    ]:
        rug = name == "Hall" and y < 0
        mark(
            name,
            "Rug" if rug else name + "Floor",
            x,
            y,
            pi if name != "Hall" else 0,
            0.014 if rug else 0,
        )


def glass(id, x, y, z, r=0.037, h=0.117):
    lathe(
        id,
        "Glass",
        (x, y, z),
        [
            (0.001, 0),
            (0.84 * r, 0),
            (0.88 * r, 0.009),
            (r, h),
            (0.912 * r, h),
            (0.77 * r, 0.013),
            (0.001, 0.013),
        ],
        (0.51, 0.628, 0.652),
        44,
    )
    ring(id, "Steel", (x, y, z + h), r * 0.97, (0.659, 0.729, 0.793), 0.00125)
    ring(id, "Steel", (x, y, z + 0.007), r * 0.86, 0.62, 0.0021)
    lathe(
        id,
        "Glass",
        (x, y, z + h * 0.44),
        [(r * 0.881, 0), (0.001, 0)],
        (0.314, 0.461, 0.511),
    )
    ring(id, "Glass", (x, y, z + h * 0.44), r * 0.86, iron, 0.0014)


def shoe(id, p, angle, col=ink):
    def loc(a, b, c):
        return spin(angle) @ [a, b, c] + p

    lathe(
        id,
        "Ink",
        p,
        [
            (0.001, 0),
            (0.052, 0.001),
            (0.054, 0.006),
            (0.056, 0.024),
            (0.056, 0.028),
            (0.001, 0.031),
        ],
        0.13,
        30,
        spin(angle),
        0.023,
        stretch=(1.0, 2.46),
    )
    lathe(
        id,
        "Knit",
        p,
        [
            (0.052, 0.026),
            (0.052, 0.047),
            (0.046, 0.067),
            (0.037, 0.078),
            (0.005, 0.087),
        ],
        col,
        30,
        spin(angle),
        0.031,
        stretch=(1.0, 2.52),
    )
    lathe(
        id,
        "Canvas",
        loc(0, 0.046, 0.036),
        [
            (0.049, 0),
            (0.049, 0.038),
            (0.046, 0.068),
            (0.041, 0.074),
            (0.034, 0.071),
            (0.031, 0.024),
            (0.001, 0.015),
        ],
        col,
        30,
        spin(angle),
        0.013,
        stretch=(1.0, 1.48),
    )
    for s in [-1, 1]:
        tube(
            id,
            "Cotton",
            [
                loc(s * 0.023 * (-1) ** i, -0.046 + i * 0.013, 0.079 + 0.003 * i)
                for i in range(5)
            ],
            0.002,
            grey,
            6,
        )


def aperture(id, x, y, z, r, col, ang=0):
    pole(id, "Steel", [x, y, z], [x, y - 0.037, z], r * 0.31, iron)
    pole(id, "Oak", [x, y - 0.031, z], [x, y - 0.054, z], r, col, 16)


def handwear(id, p, rot):
    # Low contrast rubbed-through spots around the places touched most.
    m = spin(rot)
    for i in range(9):
        x, z = R(-0.116, 0.116), R(-0.132, 0.139)
        u, v = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(-1, 1, 18))
        f = np.clip(1.32 - u * u * 1.3 - v * v + R(-0.15, 0.15, u.shape), 0, 1)
        pts = (
            np.stack(
                [
                    x + u * R(0.012, 0.034),
                    -0.0003 * (i + 1) + 0 * u,
                    z + v * R(0.043, 0.131),
                ],
                2,
            )
            @ m.T
            + p
        )
        c = (1 - f[:, :, None] * R(0.065, 0.212)) * ivory
        fabric(id, pts, "Wall", c)
