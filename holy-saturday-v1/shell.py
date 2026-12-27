"""Barred room. Metres, Z up. All structural sizes are ours."""

from math import pi, cos, sin
import numpy as np
from mesh import V, X, Y, Z, rz, rx, ry, unit
from wares import Place, light, jug, cup


def roof(s, w, d, cy, z):
    s.B([0, cy, z + 0.093], 2 * w + 1, 2 * d + 0.75, 0.186, "mud", 0.014)
    for x in np.arange(-w + 0.18, w + 0.08, 0.291):
        s.B([x, cy, z - 0.031], 0.276, d * 2 + 0.44, 0.062, "cedar", 0.003)
    for y in np.linspace(cy - d + 0.12, cy + d - 0.12, int(1 + 2 * d / 0.86)):
        s.B([0, y, z - 0.159], 2 * w + 0.3, 0.163, 0.194, "oak", 0.015)


def floor(s, w, d, cy, z, material="worn"):
    s.B([0, cy, z - 0.141], w * 2 + 0.72, d * 2 + 0.72, 0.166, "mud", 0.014)
    rows = int(d * 2 / 0.455)
    dy = 2 * d / rows
    for i in range(rows):
        edges = np.linspace(-w, w, int(2 * w / 0.744) + 1)
        edges[1:-1] += s.rng.uniform(-0.097, 0.101, len(edges) - 2) + (
            0.14 if i % 2 else -0.12
        )
        for a, b in zip(edges, edges[1:]):
            s.B(
                [0.5 * (a + b), cy - d + dy * (i + 0.5), z - 0.029],
                b - a - 0.003,
                dy - 0.003,
                0.058,
                material,
                0.0041,
            )


def section(s, p, a, w, h, mat, rough=False):
    R = rz(a)
    if not rough:
        s.B(p + Z * h * 0.5, w, 0.36, h, mat, 0.009, R)
    else:
        s.B(p + R[:, 1] * 0.105 + Z * h * 0.5, w, 0.15, h, "bond", 0.01, R)
        rows = round(h / 0.292)
        for k in range(rows):
            cuts = np.linspace(-w / 2, w / 2, max(1, round(w / 0.58)) + 1)
            cuts[1:-1] += s.rng.uniform(-0.072, 0.077, len(cuts) - 2) + (-1) ** k * 0.11
            for l, r in zip(cuts, cuts[1:]):
                depth = 0.197 + s.rng.uniform(-0.01, 0.032)
                s.B(
                    p
                    + R @ V([0.5 * (l + r), 0.03 - 0.5 * depth, (k + 0.5) * h / rows]),
                    r - l - 0.008,
                    depth,
                    h / rows - 0.008,
                    s.rng.choice([mat, "chalk", "wallrock", "ashlar"]),
                    0.015,
                    R,
                )


def wall(s, p, a, w, h, mat="cream", openings=(), rough=False):
    # Local +Y is outward. Every opening leaves a through-gap in the wall.
    R = rz(a)
    p = V(p)

    def span(l, r, z, t):
        if r > l and t > z:
            section(s, p + R @ V([(l + r) * 0.5, 0, z]), a, r - l, t - z, mat, rough)

    end = -w / 2
    for x, q, b, t in openings:
        assert x - q * 0.5 >= end and t <= h and x + q * 0.5 <= w / 2
        span(end, x - q * 0.5, 0, h)
        span(x - q * 0.5, x + q * 0.5, 0, b)
        span(x - q * 0.5, x + q * 0.5, t, h)
        c = p + R @ V([x, 0, 0])
        s.B(c + Z * (t + 0.081), q + 0.381, 0.407, 0.162, "oak", 0.009, R)
        if b > 0:
            s.B(c + Z * (b - 0.049), q + 0.196, 0.506, 0.098, "stone", 0.008, R)
            for e in np.arange(-q / 2 + 0.103, q / 2, 0.166):
                s.B(
                    c + R @ V([e, 0, (t + b) * 0.5]),
                    0.032,
                    0.043,
                    t - b,
                    "cedar",
                    0.005,
                    R,
                )
            s.B(c + R @ V([0, -0.031, 0.5 * (b + t)]), q, 0.026, 0.053, "oak", 0.003, R)
        end = x + q * 0.5
    span(end, w / 2, 0, h)


def surround(s, w, lo, hi, z, h, mat, backs, doors, sides, rough=False, ceiling=True):
    d = (hi - lo) * 0.5
    cy = (hi + lo) * 0.5
    s.node = "flags-" + str(int(z * 100))
    floor(s, w, d, cy, z, "cobble" if rough else "worn")
    s.node = "walls-" + str(int(100 * z))
    wall(s, [0, hi + 0.18, z], 0, 2 * w + 0.72, h, mat, backs, rough)
    wall(s, [0, lo - 0.18, z], pi, 2 * w + 0.72, h, mat, doors, rough)
    wall(s, [-w - 0.18, cy, z], pi * 0.5, d * 2, h, mat, sides, rough)
    wall(s, [w + 0.18, cy, z], -pi * 0.5, d * 2, h, mat, sides, rough)
    if ceiling:
        roof(s, w, d, cy, z + h)


def door(s, p, width=1.224, h=2.026, angle=0, bar=True):
    s.node = "barred" if bar else "open-leaf"
    # Closed leaf lies on a north-facing opening. Rotate about the left pintle.
    c = V(p)
    R = rz(angle)
    for i in range(7):
        s.B(
            c + R @ V([(i + 0.5) * width / 7, 0, h * 0.5]),
            width / 7 - 0.003,
            0.067,
            h - 0.008,
            "cedar",
            0.004,
            R,
        )
    for t in [0.204, h - 0.221]:
        s.B(
            c + R @ V([width * 0.5, -0.060, t]),
            width - 0.03,
            0.053,
            0.118,
            "oak",
            0.006,
            R,
        )
        for k in range(7):
            s.round(
                c + R @ V([(k + 0.5) * width / 7, -0.088, t]),
                [0.013, 0.006, 0.013],
                "bronze",
                n=8,
            )
    for side in [0.054, width - 0.054]:
        s.B(c + R @ V([side, 0.047, h * 0.5]), 0.081, 0.032, h - 0.06, "oak", 0.004, R)
    s.loop(c + R @ V([width - 0.192, -0.074, 1.21]), 0.064, 0.009, "iron", R[:, 1])
    s.rod(
        c + R @ V([width - 0.192, -0.085, 1.274]),
        c + R @ V([width - 0.192, -0.026, 1.274]),
        0.013,
        "iron",
    )
    if bar:
        s.node = "sockets"
        for i in [-0.111, width + 0.111]:
            s.B(c + V([i, -0.237, 0.944]), 0.122, 0.136, 0.12, "oak")
            s.B(c + V([i, -0.306, 1.018]), 0.079, 0.036, 0.19, "iron")
        s.node = "bolt"
        s.B(
            c + V([width * 0.5, -0.238, 1.055]), width + 0.52, 0.092, 0.1, "pine", 0.005
        )
        s.node = "jamb"
        for dx in [-0.132, width + 0.132]:
            s.B(c + V([dx, -0.175, h * 0.5]), 0.131, 0.049, h, "cedar", 0.003)


def stool(s, c, w=0.493, d=0.422, h=0.438):
    c = V(c)
    for a in (-1, 1):
        for b in (-1, 1):
            p = c + V([a * (w / 2 - 0.052), b * (d / 2 - 0.052), 0])
            s.spin(
                p,
                Z,
                [
                    (0, 0),
                    (0, 0.032),
                    (0.049, 0.029),
                    (0.073, 0.038),
                    (0.106, 0.033),
                    (h - 0.094, 0.033),
                    (h - 0.053, 0.041),
                    (h - 0.042, 0.04),
                    (h - 0.042, 0),
                ],
                "oak",
                10,
            )
        s.B(c + V([0, a * (d / 2 - 0.053), 0.15]), w - 0.113, 0.036, 0.048, "cedar")
    s.B(c + Z * (h - 0.021), w, d, 0.042, "pine", 0.006)


def weave(s, c, w, h, mat="teal", rot=0):
    # Suspended cloth with a scalloped edge and distinct woven bands.
    c = V(c)
    x, t = np.meshgrid(np.linspace(-0.5, 0.5, 38), np.linspace(0, 1, 34), indexing="ij")
    R = rz(rot)
    y = -0.031 - 0.047 * np.cos(x * 35 + 1.2 * t) - 0.019 * np.sin(53 * x - 1.8 * t)
    z = -h * t + 0.048 * np.sin(4 * x + 0.3) * t + 0.024 * t * np.cos(21 * x)
    a = c + np.stack([w * x, y, z], axis=2) @ R.T
    s.panel(a, mat)
    for j in [2, 28, 30]:
        s.panel(a[:, j : j + 2] - 0.0016 * R[:, 1], "dune")
    s.rod(c - R[:, 0] * (w * 0.5 + 0.1), c + R[:, 0] * (w * 0.5 + 0.1), 0.033, "acacia")


def shutter(seed=16):
    s = Place("shutter", seed)
    surround(
        s,
        2.61,
        -2.22,
        2.22,
        0,
        2.78,
        "mud",
        [(0, 1.26, 0, 2.051)],
        [],
        [(0.424, 0.553, 1.692, 2.273)],
    )
    door(s, [-0.615, 2.424, 0])
    s.node = "storage"
    for x in (-1.85, 1.93):
        s.B([x, 1.584, 0.303], 0.889, 0.651, 0.604, "cedar", 0.016)
        s.B([x, 1.584, 0.637], 0.938, 0.679, 0.066, "pine")
        for a in (-1, 1):
            s.B([x + a * 0.321, 1.247, 0.298], 0.045, 0.02, 0.596, "iron", 0.002)
            s.B([x + a * 0.321, 1.584, 0.678], 0.041, 0.677, 0.014, "iron", 0.002)
    light(s, V([-1.759, 1.501, 0.67]))
    s.node = "storage"
    jug(s, V([2.016, 1.59, 0.67]))
    weave(s, [-2.495, 0.414, 2.27], 1.095, 1.917, "dusk", pi * 0.5)
    for j in (-1, 1):
        p = V([1.471 * j, -0.217, 0])
        s.B(p + Z * 0.009, 1.076, 1.947, 0.018, "flax", 0.004)
        for k in range(46):
            a = p + Y * (k * 0.041 - 0.931) + Z * 0.017
            s.rod(a - X * 0.525, a + X * 0.525, 0.014, "reed", 6)
        for k in (-0.43, 0, 0.43):
            s.B(p + X * k + Z * 0.032, 0.028, 1.925, 0.003, "dye", 0.001)
        s.round(p + Y * 0.625 + Z * 0.114, [0.403, 0.232, 0.081], "pale", q=0.46)
        s.B([j * 2.38, -0.88, 0.61], 0.289, 0.239, 1.22, "oak", 0.01)
    s.node = "empty-stools"
    stool(s, [-0.633, -1.474, 0])
    stool(s, [0.707, -1.751, 0])
    s.stand = [(0.161, 0.796, 0), (0.186, -0.433, 0)]
    s.levels = [0, 0]
    s.seat = [(-0.633, -1.474, 0.438, 0), (0.707, -1.751, 0.438, 0)]
    return s
