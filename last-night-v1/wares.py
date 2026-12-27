"""Turned vessels, shaped bread and lamps. Dimensions are in metres."""

import numpy as np
from math import pi, sin, cos
from mesh import V, X, Y, Z, unit, rz, rx
from stone import Site, SURF

SURF.update(
    {
        "wine": ("671c27", 0.122, 0.37),
        "wineedge": ("7e2530", 0.21, 0.32),
        "slip": ("b5542e", 0.322, 0.27),
        "sliplight": ("d47a41", 0.403, 0.18),
        "sole": ("552c24", 0.52, 0.32),
        "crust": ("ca8636", 0.87, 0.205),
        "meal": ("f0c072", 0.877, 0.21),
        "scorch": ("904c20", 0.845, 0.151),
        "brine": ("99ae47", 0.748, 0.104),
        "bitter": ("57762e", 0.675, 0.183),
        "milk": ("f4edce", 0.89, 0.255),
        "sea": ("3a7f82", 0.62, 0.385),
        "pitcher": ("6d6457", 0.53, 0.265),
        "tow": ("b8a887", 0.93, 0.167),
        "dusk": ("3f4b5c", 0.82, 0.18),
        "oil": ("723d18", 0.148, 0.1),
        "wick": ("2c2116", 0.87, 0.144),
        "ember": ("ac6246", 0.74, 0.113),
        "blond": ("c0845c", 0.84, 0.419),
        "um": ("55312c", 0.9, 0.623),
    }
)


class Place(Site):
    def __init__(self, name, seed=16):
        super().__init__(name, seed, 0.34, 1, 0)
        self.lights = []
        self.bays = []
        self.seat = []
        self.levels = []
        self.stand = []
        self.node = name

    def B(self, c, w, d, h, mat="oak", r=0.005, rot=None):
        self.block(V(c), [w, d, h], mat, r, rot)

    def round(self, c, xyz, m, rot=None, q=0.7, n=14):
        self.oval(V(c), xyz, m, rot, n, max(6, n // 2), power=q)

    def loop(self, c, r, h, m, axis=Z, n=23, b=5):
        self.ring(V(c), axis, r, h, m, n, b)


def cup(s, c, angle=0, full=True, n=23):
    c = V(c)
    s.spin(
        c,
        Z,
        [
            (0, 0),
            (0, 0.029),
            (0.002, 0.031),
            (0.005, 0.03),
            (0.009, 0.018),
            (0.014, 0.009),
            (0.021, 0.008),
            (0.026, 0.012),
            (0.031, 0.024),
            (0.046, 0.041),
            (0.064, 0.048),
            (0.097, 0.052),
            (0.109, 0.054),
            (0.112, 0.057),
            (0.116, 0.056),
            (0.116, 0.053),
            (0.109, 0.050),
            (0.095, 0.049),
            (0.066, 0.045),
            (0.049, 0.038),
            (0.035, 0.021),
            (0.034, 0),
        ],
        "slip",
        n,
    )
    s.loop(c + Z * 0.088, 0.0515, 0.0014, "sliplight", n=n)
    if n >= 22:
        for az in np.linspace(0.16, 2 * pi + 0.16, 15, endpoint=False):
            a = rz(az)
            s.round(
                c + 0.04827 * a[:, 0] + Z * 0.069,
                [0.0022, 0.005, 0.0077],
                "slip",
                a @ rx(0.6),
                0.79,
                8,
            )
        s.loop(c + Z * 0.081, 0.0503, 0.0009, "sliplight", n=n)
    for side in [-1, 1]:
        x = rz(angle) @ X * side
        pts = V(
            [
                c + x * r + Z * h
                for r, h in [
                    (0.049, 0.079),
                    (0.065, 0.077),
                    (0.075, 0.082),
                    (0.078, 0.095),
                    (0.074, 0.108),
                    (0.053, 0.11),
                ]
            ]
        )
        s.line(pts, 0.0033, "slip", 6)
        s.round(
            c + x * 0.069 + Z * 0.111,
            [0.018, 0.011, 0.0034],
            "sliplight",
            rz(angle),
            0.6,
            10,
        )
    if full:
        s.spin(
            c, Z, [(0.092, 0), (0.092, 0.0484), (0.094, 0.0484), (0.094, 0)], "wine", n
        )
        s.loop(c + Z * 0.094, 0.0476, 0.00086, "wineedge", n=n)


def jug(s, c, angle=0):
    c = V(c)
    a = rz(angle) @ X
    s.spin(
        c,
        Z,
        [
            (0, 0),
            (0, 0.031),
            (0.005, 0.032),
            (0.008, 0.028),
            (0.025, 0.033),
            (0.06, 0.051),
            (0.09, 0.0575),
            (0.115, 0.055),
            (0.14, 0.039),
            (0.157, 0.025),
            (0.174, 0.019),
            (0.19, 0.021),
            (0.199, 0.032),
            (0.204, 0.033),
            (0.207, 0.031),
            (0.205, 0.027),
            (0.196, 0.021),
            (0.186, 0.017),
            (0.153, 0.021),
            (0.136, 0.034),
            (0.114, 0.048),
            (0.094, 0.051),
            (0.07, 0),
        ],
        "pitcher",
        36,
    )
    s.line(
        [
            c + a * x + Z * z
            for x, z in [
                (0.043, 0.122),
                (0.068, 0.148),
                (0.084, 0.18),
                (0.083, 0.198),
                (0.072, 0.201),
                (0.054, 0.197),
                (0.03, 0.198),
            ]
        ],
        0.0057,
        "pitcher",
        10,
    )
    for h, w in [(0.091, 0.0575), (0.108, 0.056), (0.021, 0.032)]:
        s.loop(c + Z * h, w, 0.0014, "brass" if h == 0.108 else "pitcher", n=36)
    for t in np.linspace(0, 2 * pi, 22, endpoint=False):
        r = rz(t)
        s.round(
            c + 0.057 * r[:, 0] + Z * (0.099 + 0.002 * sin(4 * t)),
            (0.002, 0.004, 0.006),
            "pitcher",
            r @ rx(0.54),
            0.81,
            8,
        )


def platter(s, c, r=0.151, deep=False, mat="slip"):
    h = 0.27 if deep else 0.14
    points = [
        (0, 0),
        (0, 0.47),
        (0.04, 0.47),
        (0.045, 0.62),
        (h * 0.64, 0.84),
        (h, 0.985),
        (h + 0.016, 1),
        (h + 0.029, 0.978),
        (h + 0.018, 0.904),
        (0.081, 0.64),
        (0.067, 0.53),
        (0.067, 0),
    ]
    s.spin(c, Z, V(points) * r, mat, 28)
    s.loop(c + Z * (h + 0.018) * r, 0.946 * r, 0.012 * r, "sliplight", n=28)
    return c + Z * 0.067 * r


def flatbread(s, c, r=0.108, rich=True):
    a = np.linspace(0, 2 * pi, 29 if rich else 19)
    b = np.array(
        [0.003, 0.32, 0.75, 0.96, 1.0, 0.99, 0.91, 0.74, 0.53, 0.31, 0.01, 0.0]
    )[:, None]
    shift = s.rng.uniform(0, 7)
    shape = r * b * (1 + 0.035 * np.sin(5 * a + shift) + 0.022 * np.cos(8 * a))
    x = shape * np.cos(a)
    y = 0.912 * shape * np.sin(a)
    h = V([0, 0, 0, 0.001, 0.003, 0.005, 0.006, 0.0065, 0.007, 0.008, 0.008, 0.008])[
        :, None
    ]
    z = h + np.maximum(h * 105, 0) * (
        0.002 * np.sin(62 * x + shift) * np.cos(158 * y)
        + 0.0018 * np.sin(88 * y + 42 * x)
    )
    s.panel(V(c) + np.stack([x, y, z], axis=2), "meal", True)
    for k in range(34 if rich else 9):
        t = s.rng.uniform(0, 2 * pi)
        d = s.rng.uniform(0.06, 0.856)
        point = V(c) + V([r * d * cos(t), r * 0.91 * d * sin(t), 0.0063])
        sz = s.rng.uniform(0.0024, 0.008)
        s.oval(
            point,
            [sz, sz * 0.79, 0.00163],
            "scorch" if k % 6 == 1 else "crust",
            n=7,
            b=4,
        )


def herbs(s, c, rich=True):
    for k in range(15 if rich else 9):
        rot = rz(k * 2.399 + 0.5)
        u, v = np.meshgrid(
            np.linspace(0, 1, 10), [-1, -0.28, 0, 0.28, 1], indexing="ij"
        )
        a = s.rng.uniform(0.061, 0.119)
        l = 0.024 * (np.sin(u * pi) ** 0.67) * (0.83 + 0.18 * np.cos(u * 32 + k))
        z = (
            (0.018 + 0.0044 * k) * (0.41 + u)
            - 0.012 * u**3
            + 0.006 * np.cos(13 * u + k) * v**2
            + 0.012 * abs(v)
        )
        p = np.stack([a * (u - 0.09), l * v, z], axis=2) @ rot.T + V(c)
        s.panel(p, "brine" if k % 4 == 1 else "bitter")
        s.line(p[:, 2, :] + Z * 0.00082, 0.0011, "meadow", 4)


def light(s, c, angle=0):
    # Body and nozzle span 100 mm. Height excludes the fibre and fire.
    c = V(c)
    d = rz(angle) @ X
    s.spin(
        c,
        Z,
        [
            (0, 0),
            (0, 0.023),
            (0.002, 0.024),
            (0.006, 0.03),
            (0.012, 0.036),
            (0.018, 0.036),
            (0.023, 0.032),
            (0.024, 0.027),
            (0.021, 0.023),
            (0.018, 0.01),
            (0.017, 0.006),
            (0.009, 0.006),
            (0.009, 0),
        ],
        "baked",
        22,
    )
    s.loop(c + 0.023 * Z, 0.032, 0.002, "slip", n=26)
    s.loop(c + 0.021 * Z, 0.026, 0.0011, "sliplight", n=25)
    s.round(
        c + 0.045 * d + 0.013 * Z, [0.019, 0.012, 0.009], "baked", rz(angle), 0.63, 14
    )
    s.loop(c + 0.052 * d + 0.022 * Z, 0.009, 0.0018, "slip")
    s.rod(c + 0.052 * d + 0.021 * Z, c + 0.052 * d + 0.023 * Z, 0.008, "oil")
    s.rod(c + 0.052 * d + 0.023 * Z, c + 0.054 * d + 0.031 * Z, 0.0029, "wick")
    name = s.node
    s.node = f"flame-{len(s.lights)+1}"
    wick = c + 0.054 * d + 0.0435 * Z
    s.lights.append(wick)
    s.spin(
        wick,
        unit(Z - 0.11 * d),
        [(-0.014, 0), (-0.009, 0.0045), (-0.003, 0.0051), (0.004, 0.0032), (0.015, 0)],
        "lamp",
        10,
    )
    s.node = name


def tower(s, c, h=0.92):
    c = V(c)
    s.spin(
        c,
        Z,
        [
            (0, 0),
            (0, 0.144),
            (0.029, 0.154),
            (0.067, 0.092),
            (0.084, 0.095),
            (0.124, 0.044),
            (h - 0.136, 0.032),
            (h - 0.119, 0.058),
            (h - 0.100, 0.036),
            (h - 0.044, 0.069),
            (h - 0.018, 0.115),
            (h, 0.115),
            (h, 0),
        ],
        "bronze",
        18,
    )
    light(s, c + Z * h, 0.5)
