"""Millimetre props fitted to the scene in metres. Only documented historical ranges are admitted."""

import numpy as np
from mesh import V, X, Z, rz, ry, rx
from math import sin, cos, pi
from household.shapes import Shape
from household.kitchen import kitchen
from household.tools import casket, spindle, lampstand
from stone import SURF
from craft import Yard

PERIODS = ("judea", "roman", "east")
ALLOWED = {
    6: "jr",
    7: "jr",
    8: "jr",
    9: "e",
    10: "e",
    15: "jr",
    16: "e",
    17: "jr",
    22: "e",
    23: "e",
    32: "e",
}
for m, c in dict(
    plaster="e1cfad",
    milk="e3dac8",
    rose="bd7d65",
    ochre="d6954e",
    pumpkin="da9954",
    oldbrick="965341",
    chalkbrick="b17655",
    bronze="9d713a",
    copper="855023",
    mould="697467",
    root="65482e",
    bark="4d3522",
    lagoon="327073",
    rust="b45d37",
    madder="9f3823",
    wine="722e32",
    indigo="394d64",
    saffron="da9633",
    teal="397473",
    stripe="bc8042",
    flax="b69969",
    undyed="e4ceaa",
    paper="e9c98f",
    leek="858744",
    apple="b54523",
    grape="503040",
    purple="5b3846",
    bread="c2803a",
    toast="894729",
    paste="d99c50",
    pot="bd7144",
    terracotta="914629",
    distant="50392c",
    fur="806044",
    nose="473a31",
    hoof="382b26",
    hide="91775c",
    salt="cdb797",
    wax="522d20",
).items():
    SURF[m] = (c, 0.37 if m in ["bronze", "copper"] else 0.9, 1.65)
DEFAULT = [
    "pot",
    "oak",
    "stone",
    "reed",
    "flax",
    "bronze",
    "sienna",
    "bread",
    "apple",
    "ash",
    "salt",
    "board",
    "iron",
    "terracotta",
]


class Store(Yard):
    def __init__(self, key, era, seed):
        super().__init__(seed)
        self.root = self.node = key
        self.era = era
        self.late = era == "east"
        self.city = era == "roman"
        self.stamp = era[0]
        self.used = []
        self.lights = []
        self.points = []
        self.camera = []
        self.detail = []
        self.hour = 1
        self.entry = []
        self.access = []
        self.hues = ["undyed", "flax", "stripe", "wine", "madder", "teal", "saffron", "indigo"]

    def prop(self, i, p, angle=0, fine=False):
        if self.stamp not in ALLOWED[i]:
            raise ValueError((self.root, i, self.era))
        s = Shape(i, age=0.56, seed=int(self.rng.integers(3, 2**22)), far=not fine)
        if not kitchen(s):
            {17: lampstand, 22: casket, 23: spindle}[i](s)
        mat = DEFAULT.copy()
        if i in [15, 7]:
            mat[0] = "terracotta"
        if i == 6:
            mat[0] = "sienna"
        R = rz(angle)
        start = len(self.parts)
        for k, (v, f) in s.fitted().items():
            self.add(p + v[:, :3] @ R.T, f, mat[k], v[:, 3:6] @ R.T)
        pts = np.concatenate([x.p for x in self.parts[start:]])
        self.used.append([self.node, i, *np.round(np.ptp(pts, 0), 5).tolist()])
        return pts[:, 2].max()

    def lamp(self, x, y, z, post=False, angle=0):
        prev = self.node
        self.node = "Light.Stand"
        if post:
            if self.late:
                self.spin(
                    [x, y, z],
                    Z,
                    [
                        (0, 0.15),
                        (0.031, 0.15),
                        (0.074, 0.073),
                        (0.12, 0.052),
                        (0.18, 0.032),
                        (1.11, 0.024),
                        (1.148, 0.06),
                        (1.19, 0.068),
                        (1.221, 0.136),
                        (1.25, 0.139),
                        (1.25, 0),
                    ],
                    "board",
                    20,
                )
                z += 1.25
            else:
                z = self.prop(17, [x, y, z])
        self.node = "Light.Oil"
        h = self.prop(16 if self.late else 15, [x, y, z], angle)
        wick = V([x, y, h - 0.017]) + rz(angle) @ X * (0.041 if self.late else 0.058)
        self.rod(wick - 0.009 * Z, wick + 0.012 * Z, 0.0038, "ash", 6)
        self.lights.append(wick + 0.045 * Z)
        self.node = prev

    def jug(self, x, y, z, h=0.52, m=None, handles=2):
        m = m or ("pot" if self.late else "terracotta" if self.city else "buff")
        w = 0.373 if self.late else 0.315 if self.city else 0.381
        at = V([x, y, z])
        a = rz(self.v(-0.26, 0.26))
        rings = [
            (0, 0),
            (0, 0.179),
            (0.035, 0.18),
            (0.083, 0.156),
            (0.225, w * 0.77),
            (0.42, w * 0.967),
            (0.58, w),
            (0.71, w * 0.9),
            (0.78, w * 0.716),
            (0.841, 0.138),
            (0.935, 0.135),
            (0.975, 0.17),
            (1, 0.163),
            (1, 0.122),
            (0.867, 0.101),
            (0.81, 0.13),
            (0.664, w * 0.79),
            (0.41, w * 0.82),
            (0.15, 0.121),
            (0.131, 0),
        ]
        self.spin(at, Z, V(rings) * h, m, 24)
        for j in range(handles):
            xx = a @ X * (1 - 2 * j)
            self.line(
                [
                    at + (xx * x1 + Z * u) * h
                    for x1, u in [
                        (w * 0.88, 0.664),
                        (w * 1.113, 0.73),
                        (w * 1.095, 0.799),
                        (w * 0.94, 0.887),
                        (0.224, 0.915),
                        (0.119, 0.889),
                    ]
                ],
                h * 0.027,
                m,
            )
        if self.late:
            for i in range(6):
                self.ring(
                    at + Z * (0.455 + i * 0.026) * h,
                    Z,
                    (0.976 + 0.023 * sin(pi * i / 5)) * h * w,
                    0.007 * h,
                    m,
                    n=20,
                    b=4,
                )
        elif self.city:
            self.ring(at + Z * 0.936 * h, Z, 0.133 * h, 0.009 * h, "sienna", n=20, b=5)

    def table(self, x, y, z, w, d, h, m="board"):
        d0 = 0.054
        for i in (-1, 1):
            for j in (-1, 1):
                xx = x + i * (w * 0.5 - 0.085)
                yy = y + j * (d * 0.5 - 0.081)
                self.block([xx, yy, z + (h - d0) * 0.5], [0.073, 0.077, h - d0], m, 0.007)
            self.block(
                [x, y + i * (d * 0.5 - 0.081), z + h - 0.104], [w - 0.24, 0.048, 0.085], "oak", 0.006
            )
            self.block([x + i * (w * 0.5 - 0.085), y, z + 0.164], [0.046, d - 0.23, 0.052], "oak", 0.004)
        k = max(2, int(d / 0.159))
        for i in range(k):
            self.block(
                [x, y + d * ((i + 0.5) / k - 0.5), z + h - d0 / 2], [w, d / k - 0.002, d0], m, 0.005
            )
        return z + h

    def loaf(self, x, y, z, r=0.117):
        self.oval([x, y, z + r * 0.34], [r, 0.85 * r, 0.366 * r], "bread", n=18, b=8, power=0.78)
        if self.city:
            for a in np.arange(4) * pi / 4:
                self.line(
                    [
                        [
                            x + cos(a) * r * t,
                            y + 0.85 * sin(a) * r * t,
                            z + r * (0.71 - 0.18 * t * t - 0.132 * t**6),
                        ]
                        for t in np.linspace(-0.94, 0.94, 13)
                    ],
                    0.0029,
                    "toast",
                    5,
                )
        else:
            for a in [-0.36, 0.15, 0.61]:
                self.line(
                    [
                        [x + r * (a + t * 0.27), y + t * r, z + r * (0.711 - 0.144 * (a * a + t * t))]
                        for t in np.linspace(-0.43, 0.43, 7)
                    ],
                    0.004,
                    "paste",
                    5,
                )

    def lowcup(self, x, y, z, r=0.105):
        if not self.late:
            self.prop(6, [x, y, z], self.v(0, 2 * pi))
        else:
            self.spin(
                [x, y, z],
                Z,
                V(
                    [
                        (0, 0),
                        (0, 0.42),
                        (0.14, 0.43),
                        (0.28, 0.68),
                        (0.59, 1.0),
                        (0.65, 0.99),
                        (0.64, 0.91),
                        (0.39, 0.637),
                        (0.19, 0.32),
                        (0.18, 0),
                    ]
                )
                * r,
                "sienna",
                24,
            )
            self.ring([x, y, z + r * 0.62], Z, r * 0.972, 0.004, "pot")

    def basket(self, x, y, z, r=0.286, h=0.246, load=None):
        a = np.linspace(0, 2 * pi, 53)
        self.spin(
            [x, y, z],
            Z,
            [
                (0, 0),
                (0, 0.704 * r),
                (h * 0.62, 0.93 * r),
                (h, r),
                (h, r - 0.014),
                (0.51 * h, 0.859 * r),
                (0.11 * h, 0.671 * r),
                (0.11 * h, 0),
            ],
            "fibre",
            22,
        )
        for j in range(12):
            t = (j + 0.45) / 12
            R = (0.704 + 0.43 * t - 0.13 * t * t) * r + 0.002
            rr = R + 0.006 * np.cos(a * 7 + j * pi)
            self.line(
                np.stack(
                    [
                        x + rr * np.cos(a),
                        y + rr * np.sin(a),
                        z + h * (t + 0.013 * np.sin(8 * a + 0.34 * j)),
                    ],
                    1,
                ),
                h * 0.038,
                "reed" if j % 2 else "fibre",
                4,
            )
        self.ring([x, y, z + h], Z, r, h * 0.052, "reed", n=48, b=7)
        for j in range(14):
            g = j * pi / 7
            self.line(
                [
                    [x + cos(g) * r * t, y + sin(g) * r * t, z + h * u]
                    for t, u in [(0.7, 0), (0.951, 0.62), (1.01, 1)]
                ],
                h * 0.024,
                "reed",
                4,
            )
        if load:
            for j in range(28):
                t = np.sqrt(j / 28) * 0.854
                g = j * 2.39996
                c = [
                    x + t * cos(g) * r,
                    y + t * sin(g) * r,
                    z + h + 0.096 - 0.13 * t * t + self.v(-0.008, 0.012),
                ]
                tint = load if j % 9 else "ochre"
                if load == "grape":
                    for t in range(6):
                        q = V(c) + 0.037 * V([sin(t * 1.3), cos(t * 1.3), 0.89 if t == 5 else 0])
                        self.oval(q, [0.026, 0.024, 0.029], load if t % 4 else "purple", n=8, b=5)
                else:
                    T = ry(0.38 * sin(j)) @ rx(0.39 * cos(j * 1.71))
                    radius = (
                        r * V([0.18, 0.172, 0.171 if load == "apple" else 0.203]) * self.v(0.893, 1.14)
                    )
                    self.oval(c, radius, tint, T, n=22, b=13, power=0.91)
                    self.rod(
                        c + T @ Z * radius[2] * 0.90, c + T @ Z * (radius[2] + 0.011), 0.00278, "bark", 6
                    )
                    if j % 4 == 0:
                        p = c + T @ Z * (radius[2] + 0.005)
                        self.quad(
                            p,
                            p + [0.019, -0.012, 0.005],
                            p + [0.048, 0.005, 0.003],
                            p + [0.018, 0.011, 0.008],
                            "leaf",
                        )
