"""Stone paving, column with a short Latin distance and broken road shoulders."""

from math import sin, cos, pi
import numpy as np
from scipy.spatial import Voronoi
from mesh import V, X, Y, Z, unit, rz, rx, ry
from stone import hull_faces


def clip(ring, k, parity, limit):
    out = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        u, v = parity * (a[k] - limit), parity * (b[k] - limit)
        if u <= 0:
            out.append(a)
        if (u < 0 and v > 0) or (u > 0 and v < 0):
            out.append(a + (b - a) * u / (u - v))
    return out


def paving(s):
    s.node = "pavement"
    marks = [
        V([i * 0.527 + s.r(-0.162, 0.162), j * 0.61 + s.r(-0.211, 0.211)])
        for i in range(-6, 7)
        for j in range(-16, 70)
    ]
    cells = Voronoi(marks)
    for idx in cells.point_region:
        r = cells.regions[idx]
        if not r or -1 in r:
            continue
        pts = list(cells.vertices[r])
        for k, sign, b in ((0, 1, 2.1), (0, -1, -2.1), (1, -1, -7), (1, 1, 38.0)):
            pts = clip(pts, k, sign, b)
        if len(pts) < 3:
            continue
        p = V(pts)
        c = p.mean(0)
        n = len(p)
        q = p - c
        a = abs(
            (q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)).sum()
            * 0.5
        )
        if a < 0.0003:
            continue
        level = 0.021 * max(0, c[1] - 24)
        if c[1] > 24:
            level += s.r(-0.004, 0.004)
        r = V([c + q * k for k in [0.99, 0.992, 0.953]])
        verts = np.dstack(
            [r, np.tile(V([-0.046, -0.005, 0])[:, None], (1, n)) + level]
        ).reshape(-1, 3)
        tris = []
        for i in range(n):
            j = (i + 1) % n
            for l in (0, n):
                tris.extend([[i + l, j + l, i + n + l], [j + l, j + n + l, i + n + l]])
        tris.extend([[2 * n, 2 * n + i, 2 * n + i + 1] for i in range(1, n - 1)])
        tris.extend([[0, i + 1, i] for i in range(1, n - 1)])
        if (q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)).sum() < 0:
            tris = V(tris)[:, ::-1]
        s.add(verts, tris, s.rng.choice(["basaltRoad", "basaltRoad", "tuff", "cobble"]))
    for j in range(57):
        u = -7 + (j + 0.5) * 0.793
        for a in [-1, 1]:
            x = a * 2.234
            s.B([x, u, s.ground(x, u) - 0.057], 0.258, 0.783, 0.201, "cobble", 0.013)
    s.node = "far-pavement"
    ys = np.arange(38, 164, 1.0)
    for offset in np.linspace(-1.86, 1.86, 7):
        p = V(
            [
                [
                    s.point(s.axis(y) + offset + a, y) + 0.013 * Z
                    for a in (-0.304, 0.304)
                ]
                for y in ys
            ]
        )
        s.panel(p, "basaltRoad")


GLYPHS = {
    "M": [
        [(0, 0), (0, 1), (0.42, 0.29), (0.85, 1), (0.85, 0)],
        [(-0.062, 0), (0.093, 0)],
        [(0.77, 0), (0.91, 0)],
    ],
    "P": [
        [
            (0.052, 0),
            (0.052, 1),
            (0.48, 1),
            (0.673, 0.911),
            (0.748, 0.73),
            (0.68, 0.569),
            (0.49, 0.481),
            (0.064, 0.481),
        ],
        [(-0.055, 0), (0.169, 0)],
    ],
    "L": [
        [(0.051, 1), (0.051, 0), (0.665, 0), (0.681, 0.118)],
        [(-0.037, 1), (0.151, 1)],
    ],
    "I": [[(0.14, 0), (0.14, 1)], [(0.024, 0), (0.258, 0)], [(0.028, 1), (0.257, 1)]],
}


def marker(s):
    s.node = "milestone"
    p = s.point(2.868, 3.67)
    s.spin(
        p,
        Z,
        [
            (-0.25, 0),
            (-0.25, 0.193),
            (0.01, 0.203),
            (0.367, 0.201),
            (1.393, 0.203),
            (1.61, 0.198),
            (1.626, 0.189),
            (1.626, 0),
        ],
        "chalk",
        51,
    )
    for line, z in [("M P", 1.255), ("LIII", 1.074)]:
        adv = [
            {"M": 1.09, "P": 0.831, "L": 0.827, "I": 0.461, " ": 0.236}[a] for a in line
        ]
        x = -0.5 * sum(adv)

        def wrap(u, v):
            alpha = (x + u) * 0.117 / 0.203 - 0.183
            return p + V([0.203 * sin(alpha), -0.203 * cos(alpha), z + v * 0.117])

        for letter, w in zip(line, adv):
            for stroke in GLYPHS.get(letter, []):
                q = []
                for a, b in zip(stroke, stroke[1:]):
                    q.extend(
                        wrap(u, v) for u, v in np.linspace(a, b, 5, endpoint=False)
                    )
                q.append(wrap(*stroke[-1]))
                s.line(q, 0.0057, "char", 6)
            x += w
        s.inscription.append(line)
    return p


def boulder(s, p, r, surface):
    # Fractured, layered stone with an asymmetric cap and bedding plane.
    m = s.rng.integers(5, 8)
    a = np.arange(m) * 2 * pi / m + s.r(-0.163, 0.163, m)
    rad = s.r(0.818, 1.214, m)
    base = np.stack([rad * np.cos(a), rad * np.sin(a), s.r(-0.763, -0.451, m)], 1)
    upper = base * s.r(0.517, 0.994) + V([0.114, 0.08, 1.02])
    upper[:, 2] += s.r(-0.24, 0.31, m)
    pts = V(p) + np.vstack([base, upper]) * V(r)
    s.add(pts, hull_faces(pts), surface)


def scatter(s):
    key = s.key
    s.node = "verge"
    if key in ("wild", "snow", "passage", "via", "ferry"):
        for side in [-1, 1]:
            for j in range(137):
                y = s.r(-6, 66)
                if key == "ferry" and 20 < y < 44:
                    continue
                d = s.r(0.28, 6.72)
                r = s.r(0.075, 0.63) * min(1, d)
                if key == "via":
                    r *= 0.36
                if key == "passage" and side == 1:
                    r *= 1.92
                x = s.axis(y) + side * (s.width / 2 + d + 0.8 * r)
                p = s.point(x, y)
                if key == "via" and side > 0 and abs(y - 3.67) < 0.96:
                    continue
                mat = s.rng.choice(
                    ["slate", "basalt", "tuff"]
                    if key in ("passage", "snow")
                    else ["chalk", "cobble", "ashlar"]
                )
                boulder(s, p, [r, r * 0.77, r * 0.88], mat)
                if key == "snow" and r > 0.16:
                    s.bulb(
                        p + r * 0.398 * Z,
                        [r * 0.926, r * 0.769, r * 0.314],
                        "snow",
                        q=0.65,
                        n=6,
                    )
    for side in [-1, 1]:
        for j in range(315):
            y = s.r(-5, 38)
            if key == "ferry" and y > 22:
                continue
            d = s.r(0.021, 1.556)
            r = s.r(0.013, 0.113)
            x = s.axis(y) + side * (s.width / 2 + d + (0.31 if key == "via" else 0))
            p = s.point(x, y)
            s.bulb(
                p,
                [r, r * 0.71, r * 0.48],
                (
                    s.rng.choice(["snow", "slate"])
                    if key == "snow"
                    else s.rng.choice(["cobble", "chalk", "silt"])
                ),
                n=5,
            )
    if key in ("passage", "wild"):
        s.node = "strata"
        for j in range(114):
            y = s.r(-2, 91)
            side = 1 if key == "passage" else s.rng.choice([-1, 1])
            x = s.axis(y) + side * s.r(5.36, 22.7)
            rad = s.r(0.762, 2.268)
            p = s.point(x, y)
            for k in range(s.rng.integers(1, 4)):
                boulder(
                    s,
                    p + Z * k * 0.501 * rad + X * s.r(-0.235, 0.19),
                    [rad, rad * 1.131, rad * 0.764],
                    s.rng.choice(
                        ["ashlar", "chalk", "sandstone"]
                        if key == "wild"
                        else ["basalt", "clay", "clay"]
                    ),
                )
    if key == "via":
        paving(s)
        marker(s)
        for sign in [-1, 1]:
            for k in range(9):
                s.plant(
                    "cypress",
                    sign * s.r(4.2, 6.38),
                    9 + k * 9 + s.r(-2, 2),
                    s.r(6.1, 11.59),
                )
    if key == "snow":
        for j in range(15):
            y = s.r(2, 96)
            x = s.axis(y) - s.r(4.7, 18)
            s.plant("cypress", x, y, s.r(5.0, 10.2))
    if key in ("wild", "camp"):
        for x, y, h in (
            [(6.4, 14, 4.2), (-8.371, 28, 3.45)]
            if key == "wild"
            else [(9.72, 19.45, 5.33), (-11.77, 6.688, 4.86)]
        ):
            s.plant("acacia", x, y, h)
    if key in ("ferry", "spring"):
        for i in range(9 if key == "spring" else 4):
            x, y = (
                (s.r(-11.75, -4.06), s.r(15.4, 24.78))
                if key == "spring"
                else (s.r(4.95, 13), s.r(16, 23))
            )
            s.plant("palm", x, y, s.r(5.8, 11.15))
    if key not in ("ferry", "spring", "snow"):
        grass = "spring_grass" if key in ("post", "via") else "dry_grass"
        for j in range(23):
            y = s.r(-3, 37)
            sign = s.rng.choice([-1, 1])
            x = s.axis(y) + sign * (s.width / 2 + s.r(0.883, 4.1))
            if key not in ("assembly", "post", "camp") or abs(x) < s.width * 0.5 + 1.44:
                s.plant(grass, x, y, s.r(0.144, 0.389))
