"""Hand-set margins, edge spalls and worn paving. Metres. Z up."""

from mesh import *
from stone import Site, SURF, MASON, WOOD
from math import sin, cos, pi, radians, atan2
from functools import lru_cache

for material, hue in {
    "rock": "d0b897",
    "chalk": "dac6a5",
    "honey": "c7ab85",
    "lime": "ece1c9",
    "pave": "c3af92",
    "edge": "b69c80",
    "joint": "80715e",
    "mud": "897257",
    "silt": "69523a",
    "dark": "452d1c",
    "oak": "77452b",
    "cypress": "754324",
    "board": "946239",
    "iron": "332e29",
    "forge": "544c40",
    "clay": "b75f3c",
    "sienna": "944124",
    "handle": "ac8c62",
    "water": "45625f",
    "buff": "d29a66",
    "fibre": "9c793c",
    "leaf": "717332",
    "olive": "505932",
    "grass": "a39150",
    "linen": "d9caad",
    "haze": "a08d6e",
}.items():
    SURF[material] = (
        hue,
        0.249 if material == "water" else 0.415 if material in ("iron", "forge") else 0.826,
        2.26,
    )
WOOD.update(["dark", "cypress", "board"])
MASON.update(["rock", "honey", "pave", "edge"])


@lru_cache(None)
def bands(n, k):
    f = []
    for h in range(k - 1):
        for j in range(n):
            a = h * n + j
            b = h * n + (j + 1) % n
            f.extend([[a, b, b + n], [b + n, a + n, a]])
    for j in range(n):
        f.append([n * (k - 1) + j, n * (k - 1) + (j + 1) % n, n * k])
    for j in range(1, n - 1):
        f.append([0, j + 1, j])
    return V(f)


class Yard(Site):
    def __init__(self, seed=111):
        super().__init__("Court", seed, 0.66, 0.33, 0)
        self.v = self.rng.uniform
        self.hinges = {}
        self.angles = {}
        self.blocks = []
        self.tops = []

    def beam(self, a, b, w, d, m, edge=0.008):
        a, b = V(a), V(b)
        delta = b - a
        z = unit(delta)
        x = unit(np.cross(z, Z if abs(z[2]) < 0.999 else X))
        self.block((a + b) / 2, [w, d, np.linalg.norm(delta)], m, edge, V([x, np.cross(z, x), z]).T)

    def dress(self, c, w, h, depth, U=X, VV=Z, boss=True, mat=None):
        # Coordinates increase counterclockwise around the four edges.
        v = self.v
        c = V(c)
        W = np.cross(U, VV)
        a, b = w / 2, h / 2
        m = min(a, b)
        draft = min(0.44 * m, v(0.066, 0.094))
        cut = min(m * 0.216, v(0.009, 0.024))
        relief = min(draft * 0.34, v(0.015, 0.023))
        pattern = V([[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]])
        width = v(0.012, 0.067, 4)
        if v(0, 1) < 0.47:
            width[self.rng.integers(4)] += v(0.047, 0.151)
        width = np.minimum(width, m * 0.451)
        t = np.empty((4, 6))
        for i in range(4):
            s = 2 * (b if i % 2 else a)
            t[i] = [
                width[i] / s,
                v(0.238, 0.294),
                v(0.327, 0.481),
                v(0.515, 0.682),
                v(0.716, 0.77),
                1 - width[(i + 1) % 4] / s,
            ]
        g = t[:, :, None]
        shell = (pattern[:-1, None, :] * (1 - g) + pattern[1:, None, :] * g).reshape(-1, 2) * 2 - 1
        chip = v(0.002, 0.012, 24)
        pick = self.rng.choice(24, 2, replace=False)
        chip[pick] += v(0.009, 0.047, 2)
        chip = np.minimum(chip, cut * 0.9 + 0.024)
        wear = v(0.001, 0.005) if boss else v(0.0005, 0.002)
        if boss:
            rings = [
                (0.004, -depth, 0),
                (0.001, -cut - 0.006, 0.21),
                (0.012, 0.000, 0.714),
                (draft - 0.011, 0, 0.23),
                (draft + 0.003, relief - 0.005, 0.101),
                (draft + 0.022, relief, 0),
                (0.455 * m, relief, 0),
            ]
        else:
            rings = [
                (0.001, -depth, 0),
                (0.001, -cut * 1.53, 0.2),
                (0.013, -0.004, 0.62),
                (0.056, 0, 0.083),
                (0.47 * m, 0, 0),
            ]
        planes = []
        for q, (inset, z, k) in enumerate(rings):
            uv = shell * (V([a, b]) - min(inset, m * 0.79) - chip[:, None] * k)
            d = z - (chip * k if q < 4 else 0) + v(-wear, wear, len(uv)) if q else np.full(len(uv), z)
            planes.append(c + uv[:, :1] * U + uv[:, 1:] * VV + d[:, None] * W)
        top = relief if boss else -0.001
        pts = np.vstack([*planes, c + top * W])
        faces0 = bands(24, len(rings))
        material = mat or self.rng.choice(["rock", "honey", "chalk", "rock", "rock"])
        # Pair the rings with their local normals, keep the arris between flank and face.
        ns = normals(pts, faces0)
        ns[48:] = unit(ns[48:] + W * (0.491 if boss else 0.81))
        self.add(pts, faces0, material, ns)
        self.blocks.append((self.node, *c, w, h, draft if boss else 0, top, float(self.parts[-1].tint)))

    def wall(self, start, end, z0, z1, rows, depth=0.591, mean=1.624, back=True, mat=None):
        # Ordered left to right as seen from the finished side.
        A, B = V(start), V(end)
        length = np.linalg.norm(B - A)
        U = unit(B - A)
        W = np.cross(U, Z)
        if back:
            self.beam(
                A - depth * 0.717 * W + Z * (z0 + z1) * 0.5,
                B - depth * 0.717 * W + Z * (z0 + z1) * 0.5,
                depth * 0.606,
                z1 - z0,
                "joint",
                0.004,
            )
        dz = self.v(0.913, 1.114, rows)
        z = z0
        for row, h in enumerate(dz / dz.sum() * (z1 - z0)):
            n = max(1, round(length / mean + self.v(-0.841, 0.844)))
            sizes = self.v(0.589, 1.336, n)
            x = 0
            for w in length * sizes / sizes.sum():
                self.dress(
                    A + (x + 0.5 * w) * U + Z * (z + 0.5 * h) + W * self.v(-0.006, 0.008),
                    w - 0.009,
                    h - 0.009,
                    depth * 0.527,
                    U,
                    Z,
                    True,
                    mat,
                )
                x += w
            z += h

    def flagstones(self, x0, x1, y0, y1, z, rows, size=1.473):
        self.block([(x0 + x1) * 0.5, (y0 + y1) * 0.5, z - 0.138], [x1 - x0, y1 - y0, 0.204], "joint", 0)
        dy = self.v(0.79, 1.157, rows)
        y = y0
        for step in (y1 - y0) * dy / dy.sum():
            n = max(1, round((x1 - x0) / size + self.v(-0.837, 1.124)))
            widths = self.v(0.617, 1.399, n)
            x = x0
            for w in widths * (x1 - x0) / widths.sum():
                at = V([x + w * 0.5, y + step * 0.5, z + self.v(-0.002, 0.002)])
                self.dress(at, w - 0.009, step - 0.009, 0.137, X, Y, False, "pave")
                self.tops.append((at, w, step))
                if z == 0 and self.v(0, 1) < 0.277:
                    # Short dressed sections crossing the direction of travel.
                    for j in range(6):
                        u = x + 0.094 + self.v(0, 0.078)
                        v = y + step * (0.27 + 0.082 * j)
                        a = V([u, v, z + 0.0013])
                        b = V([x + w - 0.13, v + self.v(-0.009, 0.017), z + 0.0013])
                        self.beam(a, b, 0.009, 0.004, "edge", 0)
                x += w
            y += step
