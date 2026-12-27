"""Three independent domestic settings. Metres, Z up. All structural sizes are ours."""

from math import pi, cos, sin
import numpy as np
from mesh import V, X, Y, Z, rz, rx, ry, unit
from wares import Place, light, tower, jug, cup
from setting import set_out, service

DECK = 3.12
STAIR = 0.286
RISE = DECK / 18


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
        for i in [-0.111, width + 0.111]:
            s.B(c + V([i, -0.237, 0.944]), 0.122, 0.136, 0.12, "oak")
            s.B(c + V([i, -0.306, 1.018]), 0.079, 0.036, 0.19, "iron")
        s.B(
            c + V([width * 0.5, -0.238, 1.055]), width + 0.52, 0.092, 0.1, "pine", 0.005
        )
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


def wash(s, c):
    s.node = "washing"
    c = V(c)
    stool(s, c, 0.993, 0.506, 0.498)
    p = c + Z * 0.498 - 0.182 * X
    s.spin(
        p,
        Z,
        [
            (0, 0),
            (0, 0.11),
            (0.008, 0.115),
            (0.026, 0.129),
            (0.074, 0.189),
            (0.118, 0.206),
            (0.124, 0.218),
            (0.134, 0.218),
            (0.134, 0.202),
            (0.082, 0.185),
            (0.051, 0.152),
            (0.013, 0.107),
            (0.013, 0),
        ],
        "bronze",
        44,
    )
    s.spin(p, Z, [(0.082, 0), (0.082, 0.185), (0.087, 0.186), (0.087, 0)], "water", 46)
    for a in (-1, 1):
        s.loop(p + a * 0.21 * X + 0.112 * Z, 0.045, 0.006, "brass", X)
    jug(s, c + 0.262 * X + 0.077 * Y + 0.498 * Z, 0.07)
    x, v = np.meshgrid(
        np.linspace(-0.111, 0.111, 27), np.linspace(0, 1, 46), indexing="ij"
    )
    t = np.minimum(v / 0.29, 1)
    y = -0.074 - 0.187 * np.sin(pi * t * 0.5) - 0.004 * np.cos(x * 125)
    z = (
        0.507
        - 0.011 * t**8
        - 0.351 * np.maximum(v - 0.29, 0) / 0.71
        + 0.004 * np.cos(103 * x)
        + 0.024 * x * v
    )
    towel = c + np.stack([x + 0.188, y, z], 2)
    s.panel(towel, "milk")
    for j in [38, 40]:
        s.panel(towel[:, j : j + 2] - Y * 0.001, "indigo")


def steps(s, lo, span):
    s.node = "lane"
    y = lo - 0.36
    s.B([0, y - 2.668, -0.153], span, 5.45, 0.239, "silt", 0.012)
    for j in range(10):
        for i in range(round(span / 0.664)):
            n = round(span / 0.664)
            s.B(
                [(i + 0.5 - n / 2) * span / n, y - 0.267 - j * 0.534, -0.022],
                span / n - 0.008,
                0.527,
                0.044,
                "road",
                0.008,
            )
    s.node = "stairs"
    s.B([0, y - 0.702, (DECK - 0.129) * 0.5], 1.72, 1.4, DECK - 0.129, "wallrock", 0.02)
    s.B([0, y - 0.702, DECK - 0.0645], 1.72, 1.4, 0.129, "worn", 0.009)
    for i in range(17):
        x = 0.86 + (i + 0.5) * STAIR
        h = DECK - (i + 1) * RISE
        s.B(
            [x, y - 0.702, 0.5 * (h - 0.09)],
            STAIR - 0.002,
            1.353,
            h - 0.09,
            "chalk",
            0.012,
        )
        s.B([x, y - 0.702, h - 0.045], STAIR - 0.002, 1.398, 0.09, "coping", 0.006)
        if i % 3 == 1:
            s.B([x, y - 1.324, h + 0.301], 0.102, 0.12, 0.614, "cedar", 0.011)
    s.B([0.29, y - 1.343, DECK + 0.307], 0.105, 0.11, 0.625, "cedar", 0.009)
    s.B([-0.79, y - 1.343, DECK + 0.307], 0.105, 0.11, 0.625, "cedar", 0.009)
    s.rod(
        [-0.841, y - 1.344, DECK + 0.611], [0.87, y - 1.344, DECK + 0.611], 0.054, "oak"
    )
    s.rod(
        [0.86, y - 1.324, DECK + 0.611],
        [0.86 + 17 * STAIR, y - 1.324, DECK + 0.611 - 17 * RISE],
        0.057,
        "oak",
    )
    for i in range(32):
        p = [(i % 8 - 3.5) * span / 8, y - 5.41, 0.148 + 0.296 * (i // 8)]
        s.B(p, span / 8 - 0.007, 0.426, 0.293, "wallrock", 0.018)
    if lo > -5:
        tower(s, V([-2.872, y - 1.66, 0]), 1.167)


def upper(seed=16):
    s = Place("upper", seed)
    z = DECK
    set_out(s, z)
    surround(
        s,
        5.16,
        -5.54,
        4.37,
        z,
        3.78,
        "cream",
        [(-3.55, 1.1, 1.34, 2.69), (3.55, 1.1, 1.34, 2.69)],
        [(0, 1.327, 0, 2.16)],
        [(-2.55, 0.862, 1.56, 2.49), (2.55, 0.862, 1.56, 2.49)],
    )
    s.node = "border"
    for m, h, th in [
        ("dye", 0.38, 0.654),
        ("dune", 0.753, 0.045),
        ("dye", 0.824, 0.042),
        ("dye", 3.203, 0.132),
        ("pine", 3.319, 0.079),
    ]:
        s.B([0, 4.353, z + h], 10.315, 0.029, th, m, 0.003)
        for side in (-1, 1):
            s.B([side * 5.143, -0.59, z + h], 0.029, 9.90, th, m, 0.003)
    for side in (-1, 1):
        for x in (2.47, 4.444):
            s.B([side * x, 4.344, z + 1.99], 0.156, 0.044, 2.25, "dye")
            s.B([side * x, 4.315, z + 1.99], 0.044, 0.013, 2.25, "dune")
    weave(s, [0, 4.227, z + 2.995], 3.99, 1.96, "teal")
    tower(s, [2.61, -7.68, 0], 1.53)
    tower(s, [-2.809, -4.766, z], 0.881)
    for x in [-3.53, 3.53]:
        tower(s, [x, 4.043, z], 1.096)
    for x in [-4.73, 4.73]:
        tower(s, [x, -0.739, z], 1.235)
    wash(s, [-3.61, -4.43, z])
    stool(s, [-4.57, -4.285, z])
    stool(s, [3.089, -4.21, z])
    stool(s, [4.316, -4.256, z], 0.941, 0.609, 0.71)
    light(s, V([4.15, -4.24, z + 0.71]))
    jug(s, V([4.545, -4.23, z + 0.71]))
    door(s, [-0.605, -5.913, z], angle=-1.539, bar=False)
    s.node = "street-storey"
    section(s, V([-7.52, -8.59, 0]), pi / 2, 5.24, 4.695, "wallrock")
    section(s, V([-6.548, -5.72, 0]), pi, 2.056, 5.016, "chalk")
    section(s, V([7.621, -0.541, 0]), -pi / 2, 10.854, 4.334, "wallrock")
    s.B([6.51, -0.586, -0.101], 2.32, 10.687, 0.202, "cobble")
    section(s, V([6.59, 4.55, 0]), 0, 2.154, 3.322, "mud")
    wall(
        s,
        [0, -5.72, 0],
        pi,
        11.04,
        DECK - 0.224,
        "wallrock",
        [(-2.695, 0.87, 0.807, 1.81), (3.346, 0.994, 0.838, 1.69)],
        True,
    )
    for x in (-5.34, 5.34):
        section(s, V([x, -0.585, 0]), pi / 2, 9.91, DECK - 0.224, "wallrock", True)
    section(s, V([0, 4.55, 0]), 0, 11.04, DECK - 0.224, "wallrock", True)
    s.B([0, -5.722, z - 0.029], 1.327, 0.363, 0.058, "coping")
    steps(s, -5.54, 15.48)
    s.stand = [
        (0, -4.1, 0),
        (0.65, -0.518, 180),
        (-0.75, -0.2, 0),
        (0, -6.5, 90),
        (5.97, -8.666, 180),
    ]
    s.levels = [z, z, z, z, 0]
    s.seat = [(3.089, -4.21, z + 0.438, 0)]
    return s


def column(s, c, h):
    s.spin(
        V(c),
        Z,
        [
            (0, 0),
            (0, 0.265),
            (0.103, 0.267),
            (0.121, 0.239),
            (0.137, 0.248),
            (0.16, 0.248),
            (0.212, 0.176),
            (0.257, 0.166),
            (h - 0.33, 0.137),
            (h - 0.283, 0.174),
            (h - 0.222, 0.144),
            (h - 0.144, 0.229),
            (h - 0.106, 0.269),
            (h, 0.269),
            (h, 0),
        ],
        "marble",
        24,
    )
    for z, r in [(0.18, 0.213), (h - 0.27, 0.165)]:
        s.loop(V(c) + Z * z, r, 0.012, "dye")


def vault(s):
    s.node = "vault"
    # A pair of transverse round arch rings on piers. No solid face in the opening.
    for y in (-1.27, 1.27):
        for a in [-1, 1]:
            s.B([a * 2.26, y, 0.549], 1.552, 0.48, 1.098, "basalt", 0.016)
            s.B([a * 2.26, y, 1.15], 1.577, 0.531, 0.104, "coping", 0.012)
        for j in range(21):
            left = (j + 0.017) * pi / 21
            right = (j + 0.983) * pi / 21
            coords = []
            for k in (-0.221, 0.221):
                for t in (left, right):
                    for r in (1.484, 1.684):
                        coords.append([r * cos(t), y + k, 1.202 + r * sin(t)])
            from stone import hull_faces

            p = V(coords)
            s.add(
                p, hull_faces(p), s.rng.choice(["chalk", "cobble", "basalt", "joint"])
            )


def court(seed=16):
    s = Place("court", seed)
    z = DECK
    tower(s, [-2.209, 2.301, z], 1.05)
    tower(s, [0.86, 1.89, 0], 0.78)
    tower(s, [2.223, -1.82, z], 1.412)
    tower(s, [-2.15, -1.63, z], 0.937)
    tower(s, [-1.04, -1.73, 0], 0.81)
    surround(
        s,
        3.035,
        -3.16,
        3.16,
        z,
        3.651,
        "marble",
        [(0, 1.543, 0, 2.413)],
        [(0, 1.32, 0, 2.126)],
        [(-1.61, 0.98, 1.71, 2.76), (1.38, 0.852, 1.71, 2.76)],
    )
    s.node = "waiting-area"
    for x in [-2.743, 2.743]:
        stool(s, [x, 0.011, z], 0.458, 2.998, 0.453)
    for x in (-1.472, 1.472):
        column(s, [x, 1.368, z], 3.396)
    for y in [-0.456, 0.511]:
        for x in (-2.715, 2.715):
            s.round([x, y, z + 0.501], [0.204, 0.407, 0.051], "dye", q=0.52)
    for band in (-1, 1):
        for n in range(8):
            s.B(
                [band * (1.216 + n * 0.227), 3.145, z + 1.44],
                0.041,
                0.025,
                2.87,
                "porphyry",
                0.003,
            )
        for zz, h, mat in [
            (0.276, 0.541, "teal"),
            (0.615, 0.068, "red"),
            (1.414, 1.401, "teal"),
            (2.195, 0.06, "red"),
            (2.324, 0.064, "cedar"),
        ]:
            s.B([band * 3.018, 0.155, z + zz], 0.031, 1.898, h, mat)
        s.B([band * 1.93, 3.119, z + 0.348], 2.174, 0.04, 0.681, "porphyry")
        s.B([band * 1.93, 3.114, z + 0.744], 2.206, 0.061, 0.077, "dune")
    weave(s, [0, 3.059, z + 2.473], 1.845, 2.468, "purple")
    for n in range(4):
        h = 0.86 - 0.071 * n
        for k in range(4):
            a = rz(pi * 0.5 * k + pi * 0.25)
            center = V([0.0, -0.401, z + 0.003]) + a @ V([h, 0, 0])
            s.B(
                center, 0.065, h * 2, 0.005, ["dye", "milk", "ink", "teal"][n], 0.001, a
            )
    s.round([0, -0.401, z + 0.003], [0.505, 0.505, 0.003], "red", q=0.96, n=28)
    for k in range(10):
        a = rz(k * pi / 5)
        s.round(
            V([0, -0.401, z + 0.007]) + a @ V([0.251, 0, 0]),
            [0.217, 0.067, 0.002],
            "milk",
            a,
            n=10,
        )
    s.B([0, -3.34, z - 0.029], 1.323, 0.36, 0.058, "coping")
    door(s, [-0.605, -3.538, z], angle=-1.53, bar=False)
    surround(
        s,
        3.035,
        -3.16,
        3.16,
        0,
        DECK - 0.224,
        "basalt",
        [(0, 0.851, 1.871, 2.423)],
        [(1.917, 1.17, 0, 1.93)],
        [],
        True,
        False,
    )
    vault(s)
    s.node = "lower"
    s.B([-1.917, -3.34, -0.029], 1.17, 0.36, 0.058, "coping")
    for x in [-2.05, 2.05]:
        s.B([x, 2.74, 0.202], 1.62, 0.722, 0.404, "slate", 0.012)
        jug(s, V([x, 2.711, 0.404]))
    for i in range(5):
        p = V([-2.45 + i * 0.397, 0.11, 0])
        s.rod(p, p + Z * 0.165, 0.166, "flax", 12)
        s.loop(p + 0.164 * Z, 0.155, 0.011, "wicker")
        s.loop(p + 0.16 * Z, 0.114, 0.008, "cedar")
    steps(s, -3.16, 13.32)
    s.stand = [
        (-0.38, -1.924, 0),
        (1.701, -0.282, 0),
        (-0.429, -2.413, 0),
        (0.041, 0.046, 0),
    ]
    s.levels = [z, z, 0, 0]
    s.seat = [(2.743, -1.116, z + 0.453, 90), (-2.743, -1.116, z + 0.453, -90)]
    return s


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
    stool(s, [-0.633, -1.474, 0])
    stool(s, [0.707, -1.751, 0])
    s.stand = [(0.161, 0.796, 0), (0.186, -0.433, 0)]
    s.levels = [0, 0]
    s.seat = [(-0.633, -1.474, 0.438, 0), (0.707, -1.751, 0.438, 0)]
    return s


ROOMS = {"upper": upper, "court": court, "shutter": shutter, "service": service}


def waiting(seed=16):
    s = court(seed)
    s.stand = s.stand[:2]
    s.levels = s.levels[:2]
    return s


def stone_room(seed=16):
    s = court(seed)
    s.stand = s.stand[2:]
    s.levels = s.levels[2:]
    s.seat = []
    return s


def upper_ground(x, y):
    if -5.91 <= y <= 4.37 and abs(x) <= 5.16:
        return DECK
    if -7.299 <= y <= -5.9:
        if abs(x) <= 0.86:
            return DECK
        if 0.86 < x <= 0.86 + 17 * STAIR:
            return DECK - RISE * (1 + int((x - 0.86) / STAIR))
    if -11.24 <= y <= -5.90 and abs(x) <= 7.74:
        return 0.0
    raise ValueError("outside paved region")


def waiting_ground(x, y):
    if max(abs(x) / 3.035, abs(y) / 3.16) <= 1:
        return DECK
    raise ValueError("outside gallery")


def stone_ground(x, y):
    if max(abs(x) / 3.035, abs(y) / 3.16) <= 1:
        return 0.0
    raise ValueError("outside lower floor")


def shutter_ground(x, y):
    if max(abs(x) / 2.61, abs(y) / 2.22) <= 1:
        return 0.0
    raise ValueError("outside room")
