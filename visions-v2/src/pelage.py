"""Metric cross sections, muscle relief and grouped wet guard hairs."""

from plumes import *
from scipy.interpolate import PchipInterpolator

PELT = 23
RIB = 24
FANG = V([0.735, 0.628, 0.42])
BLACK = V([0.012, 0.008, 0.007])
DUSK = V([0.084, 0.029, 0.014])
BASE = [
    V([0.45, 0.165, 0.036]),
    V([0.153, 0.078, 0.041]),
    V([0.511, 0.227, 0.054]),
    V([0.108, 0.134, 0.158]),
]


def profile(rows, n):
    a = V(rows, float)
    u = np.linspace(a[0, 0], a[-1, 0], n)
    return (u, *PchipInterpolator(a[:, 0], a[:, 1:])(u).T)


def power(x, k):
    return np.sign(x) * abs(x) ** k


class Sculpt:
    def __init__(self, s, j):
        self.s = s
        self.j = j
        self.name = "Wild" + str(j)
        self.r = np.random.default_rng(984 + j)
        self.offset = V([0.0, 0.0, 0.0])
        self.rot = yaw(0)
        self.scale = 1.0
        self.base = BASE[j]

    def pose(self, off=(0, 0, 0), a=0, scale=1):
        self.offset = V(off)
        self.rot = yaw(a)
        self.scale = scale

    def pos(self, p):
        return np.asarray(p) @ self.rot * self.scale + self.offset

    def tile(self, p, c, m=PELT):
        self.s.grid(self.name, m, self.pos(p), p[:, :, 0], p[:, :, 2], c)

    def loft(
        self, rows, c, n=32, N=30, axis=1, carve=None, pow=0.878, m=PELT, spots=False
    ):
        y, x, z, w, h = [v[:, None] for v in profile(rows, N)]
        a = lin(0, 2 * pi, n)[None, :]
        X = x + power(cos(a), pow) * w
        H = z + power(sin(a), pow) * h
        p = xyz(X, y, H) if axis == 1 else xyz(X, H, y)
        if carve is not None:
            p = carve(p, a)
        k = 1 + 0.041 * cos(7 * a + 2 * y) + 0.035 * sin(12 * a - 3 * y)
        if spots:
            q = a * 2.56 + 0.17 * cos(5 * y)
            b = y * 2.76 + 0.197 * sin(9 * a)
            d = np.hypot(q - np.floor(q) - 0.5, b - np.floor(b) - 0.5)
            k *= 1 - 0.827 * np.exp(-(((d - 0.283) / 0.118) ** 4))
        self.tile(p, c * k[..., None], m)
        # Close both terminal sections, including the small end of the nose.
        for edge in (0, -1):
            g = p[edge]
            cap = np.stack([g, g * 0.001 + g.mean(0) * 0.999])
            self.tile(cap, c, m)
        return p

    def oval(self, o, d, c, k=PELT, n=14, a=0):
        l, t = np.meshgrid(lin(0, 2 * pi, n), lin(-1.57, 1.57, n // 2))
        p = xyz(cos(t) * cos(l), cos(t) * sin(l), sin(t)) * d
        self.tile(o + p @ yaw(a), c, k)

    def line(self, rows, c, m=PELT, n=9, k=2):
        arr = V(rows, float)
        s = np.arange(len(arr))
        out = PchipInterpolator(s, arr)(lin(0, len(arr) - 1, (len(arr) - 1) * k))
        p = out[:, :3]
        t = unit(np.gradient(p, axis=0))
        e = Z if abs(t[0, 2]) < 0.91 else X
        axis = []
        for d in t:
            e = unit(e - d * np.dot(e, d))
            axis.append(e)
        axis = V(axis)
        b = lin(0, pi * 2, n)[None, :, None]
        q = (
            p[:, None]
            + axis[:, None] * cos(b) * out[:, 3, None, None]
            + np.cross(t, axis)[:, None] * sin(b) * out[:, -1, None, None]
        )
        self.tile(q, c, m)

    def locks(self, p, num, length, width, c, fall=1.0, back=0.228, part=False):
        # Thin curved clumps cling to the changing surface normal, taper and part.
        rng = self.r
        i = rng.integers(1, len(p) - 1, num)
        j = rng.integers(0, p.shape[1] - 1, num)
        pt = p[i, j]
        normal = unit(
            np.cross(np.gradient(p, axis=0)[i, j], np.gradient(p, axis=1)[i, j])
        )
        outside = pt - p.mean((0, 1))
        normal *= np.where((normal * outside).sum(-1, keepdims=True) < 0, -1, 1)
        L = length * rng.uniform(0.55, 1.22, (num, 1))
        W = width * rng.uniform(0.53, 1.35, (num, 1))
        direction = unit(
            V([0.0, back, -fall]) + normal * 0.328 + rng.normal(0, 0.093, (num, 3))
        )
        if part:
            direction = unit(direction + X * (0.394 * np.sign(pt[:, 0, None])))
        across = unit(np.cross(direction, normal))
        tone = c * rng.uniform(0.397, 1.04, (num, 1))
        datasets = []
        for t, r, a in [
            (0, 0.696, -0.14),
            (0.32, 1, 0.114),
            (0.66, 0.492, 0.117),
            (1, 0.023, 0.019),
        ]:
            pos = pt + L * (direction * t + normal * a) - Z * (L * t * t * 0.112)
            for side in (-1, 1):
                datasets.append(
                    (
                        pos + across * (W * side * r),
                        tone * (0.714 + 0.27 * t + side * 0.18),
                    )
                )
        shape = self.pos(np.stack([a for a, b in datasets], axis=1))
        colour = np.stack([b for a, b in datasets], axis=1)
        nor = np.broadcast_to(normal[:, None] @ self.rot, shape.shape)
        v = np.concatenate([shape, nor, shape[:, :, :2], colour], -1)
        tri = (np.arange(num)[:, None, None] * 8 + faces(4, 2)).reshape(-1, 3)
        self.s.add(self.name, PELT, (v.reshape(-1, 11), tri))

    def body(self):
        j = self.j
        color = self.base

        def ridge(p, a):
            x, y, z = np.moveaxis(p, 2, 0)
            scapula = np.exp(-(((y + 0.71 + 0.41 * (z - 2.741)) / 0.352) ** 2))
            p[..., 0] *= 1 + (
                0.15 * scapula + 0.056 * np.exp(-(((y - 0.277) / 0.426) ** 2))
            ) * np.exp(-(((z - 2.617) / 1.248) ** 2))
            p[..., 2] += (
                0.322 * np.exp(-(((y + 0.161) / 0.661) ** 2)) + 0.097 * np.cos(5 * a)
            ) * np.maximum(0, sin(a))
            if j == 1:
                p[..., 2] += 0.26 * np.tanh(x * 0.87)
            return p

        # High scapula and deep rib cage taper into a receding flank.
        p = self.loft(
            [
                (-2.221, 0, 2.713, 0.067, 0.103),
                (-1.907, 0, 2.562, 0.687, 0.887),
                (-1.432, 0, 2.241, 1.067, 1.341),
                (-0.668, 0, 2.089, 1.325, 1.491),
                (0.129, 0, 2.047, 1.393, 1.468),
                (0.928, 0, 1.94, 1.254, 1.282),
                (1.583, 0, 1.784, 1.067, 1.067),
                (2.52, 0, 1.637, 1.17, 1.199),
                (3.32, 0, 1.384, 1.052, 1.147),
                (3.96, 0, 1.277, 0.773, 0.978),
                (4.439, 0, 1.157, 0.056, 0.102),
            ],
            color * 0.689,
            70,
            65,
            carve=ridge,
            spots=j == 2,
        )
        self.locks(p, 535, 0.255 if j != 1 else 0.451, 0.031, color * 0.677)
        for sign in (-1, 1):
            rise = 0.513 if j == 1 and sign == 1 else 0.0
            y = 0.346 * sign
            base = V(
                [
                    [0.132, 1.165, -2.235, 0.254, 0.266],
                    [0.422, 1.122, -2.033, 0.286, 0.268],
                    [1.146, 1.092, -1.577, 0.316, 0.396],
                    [1.532, 1.122, -1.029, 0.372, 0.446],
                    [1.886, 1.031, -0.997, 0.517, 0.642],
                    [2.453, 1.044, -0.912, 0.581, 0.696],
                    [3.032, 0.977, -0.814, 0.486, 0.599],
                    [3.365, 0.847, -0.408, 0.3, 0.41],
                    [3.561, 0.756, -0.241, 0.046, 0.04],
                ]
            )
            base[:, 1] *= sign
            base[:, 0] += rise
            base[:, 2] += y
            limb = self.loft(base, color * 0.851, 25, 30, 2, spots=j == 2)
            self.locks(limb, 199, 0.27, 0.039, color * 0.61)
            for k in range(4):
                x = (0.805 + 0.187 * k) * sign
                self.oval(
                    [x, -2.389 + y, 0.226 + rise], [0.141, 0.422, 0.211], color * 0.713
                )
                self.line(
                    [
                        (x, -2.686 + y, 0.23 + rise, 0.055),
                        (x, -2.841 + y, 0.132 + rise, 0.049),
                        (x, -2.873 + y, 0.074 + rise, 0.006),
                    ],
                    DUSK,
                    FLAT,
                )
            self.oval([sign * 0.911, 2.838, 0.557], [0.445, 0.879, 0.941], color * 0.48)
            self.line(
                [
                    (sign * 0.806, 3.218, 0.12, 0.398),
                    (sign * 0.917, 2.891, -1.217, 0.173),
                    (sign * 0.87, 2.79, -2.404, 0.138),
                ],
                color * 0.402,
            )
        if j == 0:
            for sign in (-1, 1):
                self.s.wing(
                    self.name,
                    "eagle",
                    [1.108 * sign, 0.734, 2.992],
                    sign,
                    0.512,
                    1.587,
                    PEARL,
                    0.149,
                    False,
                )
        if j == 2:
            for sign in (-1, 1):
                self.s.wing(
                    self.name,
                    "high",
                    [0.938 * sign, 0.516, 3.421],
                    sign,
                    0.586,
                    1.316,
                    PEARL,
                    0.128,
                    False,
                )
                self.s.wing(
                    self.name,
                    "low",
                    [1.059 * sign, 0.641, 2.631],
                    sign,
                    0.104,
                    1.492,
                    NIGHT,
                    0.186,
                    False,
                )

    def head(self, center, r, ang=0):
        j = self.j
        bear = j == 1
        iron = j == 3
        c = self.base
        self.pose(center, ang, r)
        angle = [0.294, 0.251, 0.238, 0.278][j]
        self.rot = (
            V([[1.0, 0, 0], [0, cos(angle), sin(angle)], [0, -sin(angle), cos(angle)]])
            @ self.rot
        )
        length = 1.379 if bear else 1.164

        def skull(p, a):
            x, y, z = np.moveaxis(p, 2, 0)
            # Hollow eye sockets and emphasise cheekbones and frontal ridge.
            p[..., 1] += (
                0.083
                * np.exp(
                    -(((abs(x) - 0.341) / 0.244) ** 2) - ((z - 0.104) / 0.176) ** 2
                )
                * np.exp(-(((y + 0.56) / 0.283) ** 2))
            )
            p[..., 0] *= 1 + 0.124 * np.exp(
                -(((z + 0.021) / 0.164) ** 2) - ((y + 0.426) / 0.327) ** 2
            )
            arch = np.exp(
                -(((abs(x) - 0.314) / 0.184) ** 2)
                - ((z - 0.211 - 0.136 * (abs(x) - 0.3)) / 0.142) ** 2
            )
            p[..., 1] -= 0.087 * arch * (y < 0)
            p[..., 2] -= (
                0.057 * np.exp(-(((y + 0.326) / 0.386) ** 2)) * np.maximum(0, sin(a))
            )
            if not bear:
                crown = np.maximum(0.0, sin(a))
                p[..., 0] *= (
                    1 - 0.226 * crown**2 + 0.126 * np.exp(-(((z + 0.057) / 0.178) ** 2))
                )
                p[..., 2] += (
                    np.exp(-(((y + 0.73) / 0.304) ** 2))
                    * crown
                    * (0.193 * np.exp(-((x / 0.18) ** 2)) - 0.069)
                )
                p[..., 2] -= 0.106 * crown**2
            return p

        p = self.loft(
            [
                (-length, 0, -0.133, 0.122, 0.071),
                (-length + 0.106, 0, -0.117, 0.276, 0.152),
                (-0.769, 0, -0.081, 0.334, 0.223),
                (-0.572, 0, 0.013, 0.486, 0.397),
                (-0.289, 0, 0.047, 0.606, 0.553),
                (0.064, 0, 0.053, 0.662, 0.519),
                (0.378, 0, 0.034, 0.592, 0.563),
                (0.751, 0, -0.068, 0.494, 0.466),
                (0.991, 0, -0.141, 0.231, 0.248),
                (1.124, 0, -0.15, 0.038, 0.045),
            ],
            c * 0.799,
            66,
            57,
            carve=skull,
            spots=j == 2,
        )
        self.locks(p, 279, 0.117 if not bear else 0.162, 0.014, c * 0.715)
        # Exposed lower jaw and the dark recess between teeth.
        drop = 0.163 if bear or iron else 0.029
        self.loft(
            [
                (-length + 0.113, 0, -0.364 - drop, 0.113, 0.054),
                (-length + 0.274, 0, -0.357 - drop, 0.294, 0.109),
                (-0.593, 0, -0.331 - drop, 0.366, 0.186),
                (-0.246, 0, -0.296, 0.514, 0.201),
                (0.25, 0, -0.217, 0.493, 0.294),
                (0.464, 0, -0.203, 0.247, 0.269),
            ],
            c * 0.712,
        )
        self.oval(
            [0, -0.751, -0.307 - drop * 0.37],
            [0.328, 0.204 + drop, 0.113 + drop * 0.52],
            BLACK,
            FLAT,
        )
        self.loft(
            [
                (-length - 0.077, 0, -0.102, 0.017, 0.009),
                (-length - 0.061, 0, -0.067, 0.114, 0.064),
                (-length + 0.035, 0, -0.064, 0.147, 0.083),
                (-length + 0.145, 0, -0.014, 0.119, 0.068),
            ],
            BLACK,
            24,
            12,
            pow=0.651,
            m=FLAT,
        )
        for sign in (-1, 1):
            self.oval(
                [sign * 0.095, -length - 0.057, -0.079],
                [0.042, 0.019, 0.023],
                [0.002, 0.002, 0.002],
                FLAT,
            )
            # Curved, flattened ears directed outwards.
            self.line(
                [
                    (0.37 * sign, 0.027, 0.342, 0.173, 0.093),
                    (0.517 * sign, 0.074, 0.477, 0.162, 0.103),
                    (0.592 * sign, 0.123, 0.593, 0.143, 0.085),
                    (0.66 * sign, 0.174, 0.691, 0.064, 0.055),
                    (0.659 * sign, 0.176, 0.711, 0.008, 0.007),
                ],
                c * 0.783,
                PELT,
                16,
                3,
            )
            self.oval(
                [0.557 * sign, -0.006, 0.543],
                [0.093, 0.046, 0.123],
                DUSK,
                PELT,
                14,
                0.62 * sign,
            )
            # A narrowed golden eye under a heavy, swept-back brow.
            x = 0.34 * sign
            self.oval(
                [x, -0.671, 0.102], [0.097, 0.067, 0.061], BLACK, FLAT, 16, sign * 0.421
            )
            self.oval(
                [x, -0.725, 0.104],
                [0.035, 0.029, 0.038],
                V([0.603, 0.357, 0.074]),
                RIB,
                FLAT,
            )
            self.oval([x, -0.751, 0.109], [0.012, 0.005, 0.029], BLACK, FLAT)
            self.oval(
                [x - sign * 0.011, -0.753, 0.119], [0.009, 0.004, 0.008], IVORY, RIB, 10
            )
            self.line(
                [
                    (sign * 0.156, -0.693, 0.114, 0.003),
                    (sign * 0.257, -0.687, 0.158, 0.034),
                    (sign * 0.359, -0.648, 0.176, 0.037),
                    (sign * 0.437, -0.563, 0.174, 0.029),
                    (sign * 0.49, -0.384, 0.156, 0.003),
                ],
                c * 0.589,
                PELT,
                11,
                4,
            )
            if not bear and not iron:
                self.line(
                    [
                        (0.091 * sign, -0.783, 0.166, 0.006),
                        (0.239 * sign, -0.712, 0.179, 0.045),
                        (0.396 * sign, -0.666, 0.204, 0.071),
                        (0.502 * sign, -0.512, 0.196, 0.057),
                        (0.588 * sign, -0.311, 0.243, 0.012),
                    ],
                    c * 0.539,
                    PELT,
                    11,
                    4,
                )
                self.line(
                    [
                        (0.323 * sign, -0.676, 0.04, 0.013),
                        (0.449 * sign, -0.583, -0.054, 0.064),
                        (0.519 * sign, -0.502, -0.171, 0.071),
                        (0.442 * sign, -0.581, -0.329, 0.042),
                        (0.368 * sign, -0.705, -0.353, 0.009),
                    ],
                    c * 0.681,
                    PELT,
                    11,
                    4,
                )
                self.line(
                    [
                        (0.329 * sign, -0.67, 0.021, 0.008),
                        (0.266 * sign, -0.781, -0.003, 0.025),
                        (0.241 * sign, -0.89, -0.098, 0.027),
                        (0.274 * sign, -0.931, -0.17, 0.006),
                    ],
                    BLACK,
                    PELT,
                )
                self.line(
                    [
                        (0.389 * sign, -0.686, 0.128, 0.004),
                        (0.323 * sign, -0.705, 0.153, 0.016),
                        (0.266 * sign, -0.706, 0.123, 0.006),
                    ],
                    DUSK,
                    PELT,
                )
            self.line(
                [
                    (0.194 * sign, -0.67, 0.052, 0.018),
                    (0.294 * sign, -0.659, 0.035, 0.039),
                    (0.437 * sign, -0.573, 0.061, 0.048),
                    (0.541 * sign, -0.34, 0.156, 0.013),
                ],
                c * 1.122,
                PELT,
                9,
            )
            self.line(
                [
                    (sign * 0.177, -0.616, 0.081, 0.01),
                    (sign * 0.224, -0.637, 0.014, 0.026),
                    (sign * 0.338, -0.77, -0.144, 0.047),
                    (sign * 0.412, -0.69, -0.239, 0.01),
                ],
                DUSK,
            )
            # Whisker pads and a hooked lip. The bear's muzzle extends over the ribs.
            self.oval(
                [sign * 0.16, -length + 0.187, -0.213],
                [0.183, 0.251, 0.136],
                (c * 1.237 if bear or iron else [0.349, 0.198, 0.092]),
                PELT,
                20,
                0.123 * sign,
            )
            self.line(
                [
                    (0, -length + 0.004, -0.186, 0.013),
                    (sign * 0.042, -length + 0.012, -0.275, 0.028),
                    (sign * 0.215, -length + 0.017, -0.308, 0.024),
                    (sign * 0.333, -length + 0.171, -0.297, 0.022),
                    (sign * 0.419, -0.48, -0.166, 0.004),
                ],
                BLACK,
                FLAT,
            )
            if not bear and not iron:
                for i in range(8):
                    u = i / 7
                    self.line(
                        [
                            (0.219 * sign, -0.985, -0.171 - 0.087 * u, 0.003),
                            (
                                0.389 * sign,
                                -1.04 + 0.082 * u,
                                -0.18 - 0.086 * u,
                                0.0039,
                            ),
                            (
                                (0.544 + 0.117 * u) * sign,
                                -0.974,
                                -0.206 - 0.173 * u,
                                0.0004,
                            ),
                        ],
                        FANG,
                        FLAT,
                        5,
                        2,
                    )
            if not iron:
                self.line(
                    [
                        (0.252 * sign, -length + 0.031, -0.266, 0.043),
                        (0.253 * sign, -length - 0.008, -0.36, 0.024),
                        (
                            0.243 * sign,
                            -length + 0.008,
                            -0.469 if bear else -0.366,
                            0.004,
                        ),
                    ],
                    FANG,
                    RIB,
                    10,
                )

        if j == 0:
            self.line(
                [
                    (0, -0.793, -0.221, 0.026),
                    (0, -0.934, -0.31, 0.085),
                    (0, -0.972, -0.401, 0.091),
                    (0, -0.842, -0.503, 0.018),
                ],
                DUSK,
            )
            p = self.loft(
                [
                    (-0.415, 0, -0.337, 0.474, 0.286),
                    (-0.221, 0, -0.173, 0.812, 0.737),
                    (0.146, 0, -0.106, 0.931, 0.846),
                    (0.551, 0, -0.289, 1.153, 1.044),
                    (0.915, 0, -0.511, 1.219, 1.178),
                    (1.51, 0, -0.738, 1.142, 1.172),
                    (1.91, 0, -0.874, 0.867, 1.068),
                ],
                DUSK,
                46,
                42,
            )
            self.locks(p, 2968, 0.614, 0.064, V([0.19, 0.073, 0.029]), 1.0, 0.35, True)
            self.locks(p, 769, 0.56, 0.035, V([0.409, 0.164, 0.023]), 1.0, 0.101, True)
            for sign in (-1, 1):
                for i in range(36):
                    u = i / 36
                    start = V(
                        [(0.399 + 0.071 * sin(i * 2)) * sign, -0.343, 0.273 - 0.61 * u]
                    )
                    r = self.r.uniform(0.105, 0.213)
                    self.line(
                        [
                            [*start, 0.063],
                            [(0.599 + r) * sign, -0.381, 0.173 - 0.752 * u, 0.096],
                            [(0.681 + r) * sign, -0.281, -0.133 - 0.866 * u, 0.005],
                        ],
                        DUSK * self.r.uniform(0.62, 1.96),
                        PELT,
                        6,
                        2,
                    )
        if bear:
            # Three curved ribs held crosswise with a section behind the canines.
            for i in range(3):
                w = i - 1
                z = -0.376 + 0.063 * w
                y = -1.154 + 0.017 * i
                a = V([-0.678 - 0.059 * w, y + 0.089 + 0.059 * w, z + 0.07 * w - 0.074])
                b = V([1.479 - 0.12 * w, y + 0.629 - 0.064 * w, z - 0.721 + 0.287 * w])
                self.line(
                    [
                        [*a, 0.061, 0.042],
                        [
                            -0.581,
                            y + 0.063 + 0.054 * w,
                            z + 0.067 * w - 0.036,
                            0.064,
                            0.046,
                        ],
                        [-0.516, y - 0.04, z + 0.098 * w, 0.051, 0.033],
                        [-0.176, y - 0.052, z, 0.044, 0.03],
                        [0.213, y - 0.045, z, 0.045, 0.031],
                        [0.491, y - 0.029 * w, z - 0.049 + 0.047 * w, 0.05, 0.033],
                        [
                            1.034,
                            y + 0.191 - 0.063 * w,
                            z - 0.221 + 0.088 * w,
                            0.046,
                            0.029,
                        ],
                        [
                            1.312 - 0.099 * w,
                            y + 0.369 - 0.078 * w,
                            z - 0.438 + 0.167 * w,
                            0.059,
                            0.034,
                        ],
                        [*b, 0.084, 0.05],
                    ],
                    FANG * (0.641 + 0.081 * i),
                    RIB,
                    10,
                    4,
                )
                for q in (a, b):
                    self.oval(q, [0.079, 0.064, 0.073], FANG * 0.704, RIB, 10)
        if iron:
            for i in range(10):
                x = -0.475 + 0.95 * i / 9
                l = 0.71 + 0.219 * cos(i * 3.58)
                self.line(
                    [
                        (x, 0.113, 0.392, 0.119),
                        (x * 1.246, 0.132, 0.603, 0.09),
                        (x * 1.423, 0.388, 0.684 + l * 0.293, 0.066),
                        (x * 1.833, 0.33, 0.565 + l, 0.007),
                    ],
                    V([0.314, 0.219, 0.139]),
                    BRONZE,
                    12,
                    3,
                )
            for i in range(11):
                x = (i - 5) * 0.059
                l = 0.007 + 0.068 * abs(i - 5) / 5
                self.line(
                    [
                        (x, -1.135, -0.248, 0.034),
                        (x, -1.128, -0.33, 0.03),
                        (x, -1.079, -0.485 - l, 0.003),
                    ],
                    FANG * 0.69,
                    RIB,
                )
        self.pose()


def populate(s):
    for j in range(4):
        a = Sculpt(s, j)
        a.body()
        if j == 2:
            for sign in (-1, 1):
                for upper in [0, 1]:
                    p = V(
                        [
                            sign * (1.066 - 0.461 * upper),
                            -1.871 + 0.662 * upper,
                            2.969 + 1.277 * upper,
                        ]
                    )
                    skin = a.loft(
                        [
                            (1.51, 0.841 * sign, -0.37, 0.5, 0.53),
                            (2.103, 0.813 * sign, -0.492, 0.726, 0.982),
                            (2.599 + upper * 0.533, 0.859 * sign, -0.761, 0.686, 0.912),
                            (2.866 + upper * 1.003, p[0], p[1] + 0.539, 0.524, 0.568),
                            (p[2] + 0.179, p[0], p[1] + 0.174, 0.314, 0.358),
                        ],
                        a.base * 0.581,
                        42,
                        34,
                        2,
                        spots=True,
                    )
                    a.locks(skin, 166, 0.215, 0.019, a.base * 0.484)
                    a.head(p, 0.766 + 0.056 * upper, sign * (0.469 - 0.281 * upper))
        else:
            p = V(
                [
                    [0.135, -1.919, 3.517],
                    [0.173, -1.811, 3.212],
                    [0.0, 0.0, 0.0],
                    [0.0, -1.567, 3.395],
                ]
            )[j]
            a.head(p, [1.175, 1.137, 1.0, 1.323][j], [0.772, 0.029, 0.0, 0.488][j])
