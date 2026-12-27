"""Working metres. +X west in the prospect from the northern ridge."""

from math import cos, sin, pi
import numpy as np
from mesh import V, X, Y, Z, rx, ry, rz, unit, smooth, Piece
from stone import Site, SURF

SURF.update(
    {
        "moss": ("495330", 0.94, 4.15),
        "pewter": ("89837b", 0.245, 1.17),
        "cloak": ("6f2924", 0.88, 0.55),
        "rust": ("a4502e", 0.92, 0.66),
        "smalt": ("31596a", 0.85, 0.69),
        "flint": ("878073", 0.90, 3.36),
        "lichen": ("757348", 0.94, 2.47),
        "ebony": ("241914", 0.75, 0.53),
        "old": ("b2a48b", 0.95, 0.58),
        "bark": ("664029", 0.91, 1.42),
        "tallow": ("e1b657", 0.8, 0.6),
        "taupe": ("87715c", 0.88, 1.1),
        "dyed": ("543944", 0.942, 1.31),
        "marl": ("c7a271", 0.935, 3.97),
        "storm": ("39414e", 0.696, 1.42),
        "spruce": ("354729", 0.96, 2.5),
    }
)
from stone import METAL

METAL.update(pewter=0.898)


class Set(Site):
    def __init__(self, key, seed=70, detail=1):
        super().__init__(key, seed, 0.61, 1, detail)
        self.key = key
        self.r = self.rng.uniform
        self.pick = self.rng.choice
        self.copies = {}
        self.stand = []
        self.lights = []
        self.actors = []
        self.clock = 0
        self.smoke = key == "siege"
        self.shots = []

    def expanded(self):
        for p in self.parts:
            if p.node not in self.copies:
                yield p
            else:
                for pos, angle, h in self.copies[p.node]:
                    R = rz(angle).astype("f")
                    q = Piece(
                        p.node, p.mat, p.p @ R.T * h + V(pos, "f"), p.n @ R.T, p.f
                    )
                    q.tint = p.tint
                    yield q

    def place(self, key, pos, angle=0, h=1):
        self.copies.setdefault(key, []).append((V(pos), angle, h))

    def b(self, c, s, m, rot=None, e=0.009):
        self.block(V(c), s, m, e, rot)

    def bulb(self, c, s, m, rot=None, n=11, q=0.75):
        self.oval(V(c), s, m, rot, n, max(4, n // 2), q)

    def pebble(self, c, r, m):
        p = V(
            [
                [-1, 0, -0.32],
                [0.54, -0.72, -0.37],
                [0.6, 0.9, -0.51],
                [-0.51, -0.4, 0.42],
                [0.34, -0.3, 0.73],
                [0.29, 0.58, 0.4],
            ]
        )
        self.add(
            V(c) + p * V(r) * self.r(0.76, 1.25, p.shape),
            [
                (0, 2, 1),
                (3, 4, 5),
                (0, 1, 4),
                (0, 4, 3),
                (1, 2, 5),
                (1, 5, 4),
                (2, 0, 3),
                (2, 3, 5),
            ],
            m,
        )

    def upland(self, radius=220, offset=40):
        self.node = "escarpment"
        u, v = np.meshgrid(np.linspace(-1, 1, 255), np.linspace(0, 1, 43))
        for j in range(3):
            y = offset + radius * (v * 0.37 + j * 0.39)
            x = u * (radius * 1.5 + y)
            z = (
                0.064
                + 0.031 * np.sin(x * 0.049 + 0.024 * y)
                + 0.013 * np.cos(x * 0.092 + y * 0.091)
                + 0.01 * np.sin(x * 0.118 - y * 0.114)
                + 0.004 * np.cos(0.19 * x + 0.172 * y)
                + 0.0022 * self.rng.normal(size=x.shape)
            ) * (0.73 + j * 0.58)
            z = radius * (z * np.sin(pi * v) ** 1.7 - 0.026)
            self.panel(np.stack((x, y, z), 2), ["lichen", "flint", "marl"][j])

    def woody(self, key="olive"):
        old = self.node
        self.node = key

        def fork(c, d, r, k):
            p = c + d
            self.rod(c, p, r, "bark", 6, r * 0.59)
            if k > 0:
                for i in range(2):
                    t = self.r(0, pi * 2)
                    fork(
                        p,
                        unit(0.57 * d + 0.68 * V([cos(t), sin(t), self.r(0.17, 0.85)]))
                        * (0.48 + 0.345 * k),
                        r * 0.66,
                        k - 1,
                    )
            else:
                for _ in range(10):
                    offset = self.r(-0.76, 0.76, 3)
                    c1 = p + offset
                    self.rod(p, c1, 0.012, "bark", 5, 0.004)
                    self.bulb(
                        c1,
                        self.r(0.263, 0.598, 3),
                        self.pick(["olive", "spruce", "moss", "lichen"]),
                        n=7,
                        q=1,
                    )
                    q = self.parts[-1]
                    q.p[:] = c1 + (q.p - c1) * self.r(0.727, 1.28, (len(q.p), 1))
                    # Keep the meridian closed.
                    pts = q.p.reshape(5, 8, 3)
                    pts[:, -1] = pts[:, 0]
                    pts[0] = pts[0, 0]
                    pts[-1] = pts[-1, 0]
                    for i in range(8):
                        a = c1 + self.r(-0.44, 0.44, 3)
                        d = self.r(-0.14, 0.14, 3)
                        self.add(
                            [a, a + X * 0.19 + d, a + Y * 0.19 + d, a + Z * 0.159 + d],
                            [(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)],
                            self.pick(["moss", "lichen", "spruce"]),
                        )

        fork(-Z * 0.12, V([-0.15, 0.16, 1.53]), 0.203, 3)
        self.node = old

    def berm(self, x, y):
        d = abs(y)
        return smooth(5, 16, d) * (
            1.12
            + 0.91 * np.sin(x * 0.19 + y * 0.122)
            + 1.21 * np.cos(x * 0.041 - y * 0.24)
            + 0.37 * np.sin(x * 0.712 - 0.42 * y)
            + 0.118 * np.cos(0.86 * x + y * 0.52)
        )

    def track(self):
        self.node = "path"
        x, y = np.meshgrid(np.linspace(-113, 113, 199), np.linspace(-63, 63, 127))
        self.panel(np.stack([x, y, self.berm(x, y) - 0.012], 2), "soil")
        x, y = np.meshgrid(np.linspace(-108, 108, 211), np.linspace(-1, 1, 25))
        y = y * (4.39 + 0.27 * np.sin(0.84 * x))
        self.panel(np.stack([x, y, x * 0], 2), "marl")
        self.woody()
        for i in range(24):
            x = self.r(-72, 72)
            y = self.r(9, 28)
            self.place(
                "olive",
                (x, y, self.berm(x, y) - 0.12),
                self.r(0, pi * 2),
                self.r(0.44, 1.64),
            )
        self.node = "shoulder"
        for i in range(2310):
            x, y = self.r(-69, 69), self.r(-11, 23)
            r = self.r(0.013, 0.066) if abs(y) < 4.6 else self.r(0.06, 0.427)
            z = 0 if abs(y) < 4.11 else self.berm(x, y) - 0.012
            rock = self.pick(["sandstone", "ash", "stone", "moss", "lichen", "sandy"])
            if y < -4.1 and r > 0.19:
                self.bulb(
                    [x, y, z], [r, r * 0.76, r * 0.49], rock, rz(self.r(0, pi)), n=7
                )
            else:
                self.pebble([x, y, z], [r, r * 0.8, r * 0.73], rock)
        self.upland(262, 47)
        self.stand = [[-10, -3.85, -90], [4, -3.9, -90]]
