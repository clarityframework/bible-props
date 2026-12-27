"""Small stands of trees built from branching stems and overlapping sprays."""

from math import pi, sin, cos
import numpy as np
from mesh import V, X, Y, Z, rz, unit, faces, normals
from stone import SURF

SURF.update(
    {
        "needles": ("354b3a", 0.876, 0.417),
        "pine-tips": ("66703b", 0.924, 0.381),
        "twig": ("453a31", 0.87, 0.735),
        "oldbark": ("554139", 0.871, 1.02),
    }
)


class Branches:
    def __init__(self, s, label, seed):
        self.rng = np.random.default_rng(seed)
        self.r = self.rng.uniform
        self.s = s
        self.s.node = label
        self.s.copies[label] = []
        self.data = {}

    def grids(self, p, key, tone=1.0):
        self.data.setdefault((key, p.shape[:2]), []).append((p.reshape(-1, 3), tone))

    def finish(self):
        for (key, (h, w)), items in self.data.items():
            points, tint = zip(*items)
            f = (faces(h, w)[None, :, :] + np.arange(len(items))[:, None, None] * h * w).reshape(-1, 3)
            p = V(points).reshape(-1, 3)
            self.s.add(p, f, key)
            self.s.parts[-1].tint = np.repeat(tint, h * w)

    def limb(self, p, q, r1, r2, tone=1.0, n=6, snow=False):
        u = unit(q - p)
        L = unit(np.cross(Z if abs(u[2]) < 0.91 else Y, u))
        up = np.cross(u, L)
        a = np.linspace(0, 2 * pi, n + 1)[:, None]
        ring = np.cos(a) * L + np.sin(a) * up
        self.grids(V([p + ring * r1, q + ring * r2]), "oldbark" if r1 > 0.043 else "twig", tone)
        if snow and abs(u[2]) < 0.73:
            a = np.linspace(-0.96, 0.96, 4)[:, None]
            cap = np.sin(a) * L + np.cos(a) * up * 1.49
            self.grids(V([p + cap * r1 * 1.059, q + cap * r2 * 1.079]), "snow")

    def twig(self, p, d, length, r, level):
        v = unit(d + V(self.r(-0.247, 0.247, 3)) + Z * 0.146)
        q = p + v * length
        self.limb(p, q, r, r * 0.65, self.r(0.86, 1.31), 5, level >= 2)
        if level == 0:
            return
        a = self.r(0, pi * 2)
        for j in range(3 if level >= 2 else 2):
            t = a + j * 2.31
            dr = unit(v * 0.647 + V([cos(t) * 0.783, sin(t) * 0.783, self.r(-0.13, 0.91)]))
            self.twig(
                p + (q - p) * self.r(0.67, 0.988), dr, length * self.r(0.46, 0.77), r * 0.48, level - 1
            )

    def bare(self):
        p = -0.414 * Z
        for j in range(7):
            q = p + Z * self.r(0.715, 1.071) + V([self.r(-0.211, 0.211), self.r(-0.171, 0.139), 0])
            self.limb(p, q, 0.182 * (1.0 - j * 0.132), 0.182 * (1 - (j + 1) * 0.132), n=8)
            if j > 1:
                for k in range(2):
                    a = j * 2.31 + k * 3.18
                    self.twig(
                        q,
                        V([cos(a), sin(a), self.r(0.25, 1.64)]),
                        self.r(0.94, 1.687),
                        0.091 - j * 0.0074,
                        3,
                    )
            p = q

    def spray(self, p, out, length, width, material, covered):
        # Loose sprays bend under snow. Slivers across both sides break up the silhouette.
        out = V(out)
        side = unit(np.cross(Z, out))
        u = np.linspace(0, 1, 8)
        f = u[:, None]
        arc = p + f * length * out + Z * length * (0.168 * f * f - 0.254 * f + 0.031 * np.sin(12 * f))
        span = width * (0.18 + 0.83 * np.sin(u * pi) ** 0.7)
        edge = span[:, None] * self.r(0.73, 1.23, (8, 1))
        profile = V([-1.0, 0.0, 1.0])[None, :, None]
        spine = arc[:, None, :] + edge[:, None, :] * (side * profile - Z * 0.618 * abs(profile))
        self.grids(spine, material, self.r(0.718, 1.116))
        for j in range(1, 7):
            origin = arc[j]
            for k in [-1, 1]:
                tip = origin + edge[j] * (
                    k * side * self.r(1.14, 1.636) + out * 0.577 - Z * self.r(0.451, 1.241)
                )
                self.grids(
                    V([[origin, origin + out * 0.106], [tip, tip + out * 0.026 + Z * 0.035]]),
                    material,
                    self.r(0.73, 1.265),
                )
        if covered:
            amt = self.r(0.81, 1.09)
            slope = V([-1.0, -0.784, 0.0, 0.813, 1.0])[None, :, None]
            mound = V([-0.676, 0.121, 0.521, 0.096, -0.68])[None, :, None]
            snow = arc[:, None, :] + edge[:, None, :] * (side * slope * amt + Z * mound) + 0.025 * Z
            self.grids(snow, "snow", self.r(0.94, 1.079))
            self.grids(np.stack([snow[-1], np.repeat(arc[-1:] - Z * 0.016, 5, axis=0)]), "snow")

    def fir(self):
        self.limb(-Z * 0.427, Z * 7.114, 0.159, 0.011, n=11)
        for i in range(14):
            h = 1.098 + i * 0.438
            size = 1.743 * (1.0 - i / 15) ** 0.781
            for j in range(7):
                t = i * 1.617 + j * (pi * 2 / 7) + self.r(-0.22, 0.22)
                u = V([cos(t), sin(t), 0.067 + i * 0.014])
                offset = Z * (h + self.r(-0.122, 0.112))
                length = size * self.r(0.667, 1.201)
                self.limb(offset, offset + u * length * 0.83 - Z * 0.09, 0.037, 0.016, n=5)
                self.spray(offset, u, length, 0.298 * size**0.7, "needles", self.r(0, 1) < 0.98)
                v = V([-u[1], u[0], 0.0])
                for sign in (-1, 1):
                    self.spray(
                        offset + u * length * self.r(0.23, 0.427) - Z * 0.065,
                        u * 0.721 + sign * v * 0.608,
                        0.509 * length,
                        0.181 * size**0.67,
                        "needles",
                        self.r(0, 1) < 0.914,
                    )
        for j in range(9):
            t = 2 * pi * j / 9
            self.spray(
                Z * 6.623,
                V([0.341 * cos(t), 0.341 * sin(t), 1]),
                self.r(0.37, 0.761),
                0.155,
                "needles",
                True,
            )

    def umbrella(self):
        p = -0.427 * Z
        for i in range(5):
            q = Z * (i + 1) * 0.983 + V([i * 0.096, 0.13 * np.sin(i), 0])
            self.limb(p, q, 0.253 - i * 0.023, 0.235 - i * 0.024, n=9)
            p = q
        for k in range(12):
            a = k * 2.4
            u = V([cos(a), sin(a), 0.0])
            v = V([-sin(a), cos(a), 0.0])
            q = p + u * self.r(0.91, 1.817) + Z * self.r(0.48, 1.41)
            self.limb(p, q, 0.117, 0.059)
            for j in range(3):
                end = q + u * self.r(0.511, 1.347) + v * (j - 1) * 0.957 + Z * self.r(0.43, 1.182)
                if k in (1, 5, 9):
                    end = end - u * 1.625 + Z * 0.751
                self.limb(q, end, 0.055, 0.021)
                for m in range(7):
                    t = 2 * pi * m / 7 + 0.122 * k
                    self.spray(
                        end,
                        [cos(t), sin(t), self.r(0.284, 0.894)],
                        self.r(0.681, 1.183),
                        0.424,
                        "pine-tips" if self.r(0, 1) < 0.424 else "needles",
                        False,
                    )


def ridge(s):
    for j, name in enumerate(["bare", "fir"]):
        label = "winter-" + name
        tree = Branches(s, label, s.seed + 152 + j)
        getattr(tree, name)()
        tree.finish()
    rng = np.random.default_rng(491 + s.seed)
    # A gap between two groups leaves a view into the far valley.
    for i, (y, d, h, kind) in enumerate(
        [
            (3.84, -5.91, 5.43, 0),
            (8.695, -5.24, 8.18, 1),
            (9.81, -9.52, 6.44, 1),
            (11.61, 3.228, 5.37, 0),
            (15.6, -5.48, 4.1, 0),
            (24.47, -6.49, 8.91, 1),
            (20.3, -9.76, 5.75, 1),
            (29.0, -4.831, 6.52, 0),
            (37.2, 4.935, 5.2, 1),
            (43.65, -6.282, 7.926, 1),
            (46.1, -9.13, 5.5, 0),
            (47.83, -4.764, 6.41, 1),
            (62.41, -7.14, 7.628, 1),
            (75.12, -11.97, 5.431, 0),
            (82.6, -7.4, 5.81, 1),
        ]
    ):
        p = s.point(s.axis(y) + d, y)
        s.copies["winter-fir" if kind else "winter-bare"].append((p, rng.uniform(-pi, pi), h / 7.1))


def monuments(s):
    rng = np.random.default_rng(s.seed + 114)
    for i, (x, y, width, ht) in enumerate(
        [(-4.94, 6.622, 2.89, 2.18), (5.683, 15.32, 3.357, 2.82), (-5.373, 32.07, 2.544, 1.95)]
    ):
        s.node = "tomb-" + str(i + 1)
        p = s.point(x, y)
        R = rz((-1 if x > 0 else 1) * pi * 0.371)

        def layer(z, dx, dy, h, material):
            s.B(p + Z * z, dx, dy, h, material, 0.023, R)

        layer(-0.38, width + 0.63, 2.754, 1.03, "cobble")
        layer(0.239, width + 0.403, 2.49, 0.211, "ashlar")
        layer(0.408, width + 0.324, 2.445, 0.123, "chalk")
        height = ht - 0.468
        for j in range(4):
            z = 0.471 + height * (0.5 + j) / 4
            cuts = [-0.5, 0.0, 0.5] if j % 2 else [-0.5, -0.219, 0.289, 0.5]
            for l, r in zip(cuts, cuts[1:]):
                c = p + R[:, 0] * ((l + r) * 0.5 * width) + Z * z
                s.B(c, (r - l) * width - 0.011, 2.16, height / 4 - 0.007, "ashlar", 0.014, R)
        layer(ht + 0.062, width + 0.266, 2.461, 0.124, "chalk")
        layer(ht + 0.223, width + 0.451, 2.531, 0.171, "tuff")
        if i != 1:
            for k in range(5):
                layer(ht + 0.39 + k * 0.135, width + 0.24 - k * 0.316, 2.29 - k * 0.269, 0.144, "ashlar")
        else:
            layer(ht + 0.47, width - 0.096, 2.16, 0.329, "ashlar")
            layer(ht + 0.711, width + 0.073, 2.251, 0.167, "chalk")
        front = p - R[:, 1] * 1.133 + Z * (ht * 0.568)
        s.B(front, width * 0.622, 0.111, 0.811, "chalk", 0.043, R)
        s.B(front - R[:, 1] * 0.064, width * 0.529, 0.055, 0.608, "cobble", 0.023, R)
        for sign in (-1, 1):
            s.B(
                p + R[:, 0] * sign * (width * 0.5 - 0.14) - R[:, 1] * 1.081 + Z * (0.468 + height * 0.5),
                0.23,
                0.244,
                height,
                "chalk",
                0.012,
                R,
            )
    pine = Branches(s, "umbrella-pine", s.seed + 516)
    pine.umbrella()
    pine.finish()
    for x, y, h in [(7.531, 10.831, 7.762), (-7.521, 24.856, 8.087), (6.96, 51.33, 6.12)]:
        s.copies["umbrella-pine"].append((s.point(x, y), rng.uniform(-pi, pi), h / 8))
    for x, y in [
        (-5.6, 3.82),
        (-6.744, 10.381),
        (4.634, 12.36),
        (4.81, 20.17),
        (-3.844, 26.618),
        (5.37, 37.17),
    ]:
        for j in range(int(rng.integers(1, 4))):
            s.plant(
                "thorn",
                x + rng.uniform(-0.64, 0.64),
                y + rng.uniform(-1.0, 1.0),
                rng.uniform(0.59, 1.43),
            )


def outcrop(s, p, r, mat):
    # Rounded windward drift runs into the bedding on the upper face.
    rng = s.rng
    n = 10
    angle = np.linspace(0, 2 * np.pi, n + 1)
    radius = rng.uniform(0.741, 1.144, n)
    radius = np.r_[radius, radius[0]]
    offset = rng.uniform(-np.pi, np.pi)
    xy = np.stack([radius * np.cos(angle), radius * np.sin(angle) * 0.741, radius * 0], -1) @ rz(offset)
    low = rng.uniform(0.328, 0.652)
    cap = low * Z + 0.024 * xy[:, 0, None] * Z
    lip = xy * 0.643 + cap
    base = xy * 0.984 - Z * 0.329
    s.panel(p + r * V([base, xy + 0.035 * Z, lip, lip * V([0, 0, 1])]), mat, True)
    if r > 0.126 and rng.uniform() < 0.895:
        nose = xy * (0.871 + 0.132 * np.sin(angle * 3)[:, None]) + Z * (
            0.083 + 0.14 * np.sin(angle + offset)[:, None]
        )
        mid = xy * 0.741 + cap + Z * 0.019
        high = cap + Z * 0.153 + xy * 0.46
        crown = high * V([0.0, 0.0, 1.0]) + Z * 0.025
        s.panel(p + r * V([nose, mid, high, crown]), "snow", True)
