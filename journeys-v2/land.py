"""Continuous road corridor with local embankments and background relief."""

from math import pi
import numpy as np
from mesh import V, X, Y, Z, Piece, faces, normals, unit, rz
from stone import Site, SURF
from landforms import World, ramp
from green import flora
from tread import ground_mesh

SPEC = {
    "wild": ("judean_desert", 1.64, "sandstone", "trail", "dry_grass"),
    "via": ("rome", 4.2, "pasture", "seam", "spring_grass"),
    "passage": ("sinai", 1.94, "clay", "trail", "dry_grass"),
    "ferry": ("jordan", 2.5, "savanna", "road", "reed"),
    "snow": ("alps", 2.16, "snow", "rime", "fir"),
    "camp": ("sinai", 2.32, "dry", "trail", "dry_grass"),
    "assembly": ("judean_desert", 3.4, "dry", "trail", "dry_grass"),
    "post": ("rome", 4.74, "silt", "trail", "spring_grass"),
    "spring": ("jericho", 2.01, "dune", "trail", "reed"),
}
SURF.update(
    {
        "pasture": ("9f994c", 0.95, 2.491),
        "savanna": ("aea558", 0.958, 2.91),
        "snow": ("eaeff6", 0.76, 3.27),
        "rime": ("b7c6da", 0.816, 3.03),
        "trail": ("cd9f6b", 0.91, 2.1),
        "seam": ("6d5c4b", 0.94, 1.4),
        "basaltRoad": ("807573", 0.808, 1.072),
        "tuff": ("a09284", 0.91, 2.73),
        "sprig": ("65763c", 0.87, 0.218),
        "bark": ("675140", 0.9, 0.76),
        "hay": ("c9a962", 0.891, 0.61),
        "spikes": ("3f583b", 0.884, 0.902),
        "tealpool": ("157285", 0.143, 3.41),
        "wet": ("574330", 0.54, 1.41),
        "line": ("d5af69", 0.9, 0.556),
        "tow": ("b9a57b", 0.884, 0.883),
        "salt": ("fff5e6", 0.91, 0.267),
        "night": ("211e1f", 0.88, 0.629),
        "band": ("663936", 0.884, 0.57),
        "olivewood": ("9e7145", 0.818, 0.825),
        "pit": ("110d0a", 0.953, 1.91),
        "tar": ("49342b", 0.892, 1.343),
        "straps": ("683c27", 0.739, 0.53),
        "copperrim": ("ae7641", 0.446, 0.292),
        "claycup": ("ad5a36", 0.579, 0.35),
        "waterskin": ("704833", 0.672, 0.58),
    }
)


class Land(Site):
    def __init__(self, key, seed=19, red=0.0):
        if not 0 <= red <= 1:
            raise ValueError("red outside [0,1]")
        self.red = red
        super().__init__(key, seed, 0.465, 1, 0)
        self.key = key
        self.copies = {}
        self.lights = []
        self.stand = []
        self.tents = []
        self.inscription = []
        region, self.width, self.base, self.road, _ = SPEC[key]
        self.land = World(region, km=6, seed=seed)
        self.r = self.rng.uniform
        self.bank = (
            60 if key == "assembly" else 17 if key == "post" else 12 if key in ("camp", "spring") else 0
        )
        self.build_ground()

    def B(self, p, w, d, h, m, r=0.005, rot=None):
        self.block(V(p), [w, d, h], m, r, rot)

    def bulb(self, p, xyz, m, rot=None, q=0.72, n=11):
        self.oval(V(p), xyz, m, rot, n, max(4, n // 2), power=q)

    def rope(self, p, q, r=0.012, slack=0.034, mat="line"):
        t = np.linspace(0, 1, 9)[:, None]
        self.line(p + (q - p) * t - 4 * t * (1 - t) * Z * slack, r, mat, 5)

    def expanded(self):
        for part in self.parts:
            if part.node not in self.copies:
                yield part
            else:
                for pos, angle, scale in self.copies[part.node]:
                    R = rz(angle).astype("f")
                    inst = Piece(
                        part.node,
                        part.mat,
                        part.p @ R.T * scale + V(pos, "f"),
                        part.n @ R.T,
                        part.f,
                    )
                    inst.tint = part.tint
                    yield inst

    def plant(self, id, x, y, h, angle=None):
        key = "botany-" + id
        default = dict(
            thorn=1.15,
            acacia=5.0,
            palm=9.0,
            cypress=10.0,
            reed=1.7,
            dry_grass=0.35,
            spring_grass=0.39,
        )[id]
        if key not in self.copies:
            before = self.node
            self.node = key
            v, f = flora(id, 2, default, self.key == "snow")
            for mat in np.unique(f[:, 3]):
                tris = f[f[:, 3] == mat, :3]
                select, inv = np.unique(tris, return_inverse=True)
                q = v[select]
                color = {
                    0: "bark",
                    1: "sprig",
                    2: "bark",
                    3: "claycup",
                    4: "spikes" if id == "cypress" else "sprig",
                    5: "hay",
                    6: "salt",
                }[int(mat)]
                self.add(q[:, :3], inv.reshape(-1, 3), color, q[:, 3:6])
                self.parts[-1].tint = np.clip(np.sqrt(q[:, 6:9].mean(1)) / 0.391, 0.53, 1.35)
            self.node = before
            self.copies[key] = []
        p = self.original_anchor(x, y) if id == "acacia" or self.key == "post" else self.point(x, y)
        self.copies[key].append(
            (
                p - Z * (0.022 * h),
                self.r(-pi, pi) if angle is None else angle,
                h / default,
            )
        )

    def axis(self, y):
        # Rotate the bends together with the shoulders to preserve road width.
        k = self.key
        y = V(y)
        gentle = ramp(1, 40, y)
        u = (7.1 * np.sin(y / 12) + 21 * np.sin(y / 39) + 14 * np.sin(y / 24.91)) * ramp(24, 138, y)
        if k in ("post", "camp", "assembly", "spring", "ferry", "via"):
            return u * ramp(33 + self.bank, 147 + self.bank, y) * (0.21 if k == "via" else 1.0)
        return u + (0.78 if k == "wild" else 1.28) * np.sin(0.238 * y) + 1.2 * np.sin(0.121 * y)

    def field(self, x, y, side):
        k = self.key
        w = self.land
        d = abs(side)
        extra = np.hypot(
            np.maximum(0, d - self.bank),
            np.maximum(0, abs(y - 13) - (self.bank if self.bank else 8)),
        )
        rough = w.n(x, y, 1.2, 8) * 0.041 + w.n(x, y, 0.354, 12) * 0.018
        relief = w.h(x * 1.8, y * 1.8)
        wave = w.n(x, y, 15, 14) * 0.42 + w.n(x, y, 4, 4) * 0.138 + rough
        blend = ramp(0, 31, d - self.width / 2)
        base = 0.021 * np.maximum(y - 24, 0)
        if k == "wild":
            ridge = (
                d * (0.289 + 0.093 * np.sin(0.367 * y + 0.1 * x))
                + 1.27 * np.sin(y * 0.119 + x * 0.098)
                + wave
            )
            near = (ridge + 0.29 * np.sin(ridge * 5.4) * ramp(1, 3, ridge)) * (
                0.664 + 0.311 * ramp(-6, 10, x)
            )
            far = relief * 0.54
        elif k in ("passage", "snow"):
            ridge = (0.921 if k == "passage" else 0.67) * (
                1.27 + 0.43 * np.sin(0.163 * y + 0.024 * x) + 0.153 * w.n(x, y, 21, 36)
            )
            near = (np.maximum(side, 0) * ridge - np.maximum(-side, 0) * 0.426) + wave * 2
            near += np.maximum(-side - 53, 0) * 1.01 * (1.0 + 0.29 * np.sin(0.153 * y - 0.14 * x))
            base = np.maximum(y - 24, 0) * 0.124 + (0.95 * np.sin(0.167 * y)) * ramp(24, 39, y)
            far = relief * (0.56 if k == "snow" else 0.88)
        else:
            near = wave + (0.107 * d + 0.214 * wave * d**0.61) * ramp(7, 32, d)
            far = relief * (0.26 if k in ("via", "post") else 0.43)
        depth = np.hypot(x, y)
        high = near * ramp(0, 1.33, d - self.width / 2)
        if k in ("passage", "snow"):
            high = high * ramp(0, 4.75, d - self.width / 2)
        if self.bank:
            high *= ramp(0.2, 15, extra)
        z = base + high
        if self.bank:
            z = z * ramp(0.3, 18, extra)
        z = z + (far - z) * ramp(53, 274, depth) * ramp(1, 92, d + np.maximum(y - 69, 0))
        z += rough * ramp(0, 2.1, d - self.width / 2) * ramp(self.bank, self.bank + 1, extra)
        if k == "via":
            z -= 0.007 * (1 - ramp(2.09, 2.16, d))
        if k == "passage":
            z = base + (z - base) * (0.12 + 0.88 * ramp(3.35, 7.3, d))
        if k == "spring":
            z -= 1.339 * (1 - ramp(0.54, 0.71, np.hypot(x - 3.849, y - 7.611)))
        return z

    def original_grid(self):
        x = np.unique(
            np.r_[
                0,
                self.width / 2,
                np.arange(0.24, 3.8, 0.395),
                np.arange(4, 16, 0.75),
                np.geomspace(16, 132, 19),
                np.geomspace(144, 2900, 38),
            ]
        )
        if self.key == "spring":
            x = np.unique(np.r_[x, np.arange(2.97, 4.76, 0.079)])
        x = np.r_[-x[::-1][:-1], x]
        y = np.unique(
            np.r_[
                -670,
                -270,
                -119,
                -61,
                -40,
                -31,
                -25,
                np.arange(-21, 46, 0.519),
                np.arange(46, 102, 2.0),
                np.geomspace(102, 2750, 62),
            ]
        )
        if self.key == "spring":
            y = np.unique(np.r_[y, np.arange(6.77, 8.53, 0.082)])
        return x, y

    def original_anchor(self, x, y):
        if not hasattr(self, "coarse"):
            u, v = self.original_grid()
            d, b = np.meshgrid(u, v)
            self.coarse = u, v, self.field(d + self.axis(b), b, d)
        return V([x, y, self.interpolate(x, y, *self.coarse)])

    def build_ground(self):
        if self.key != "via":
            return ground_mesh(self)
        x, y = self.original_grid()
        self.xx = x
        self.yy = y
        u, b = np.meshgrid(x, y)
        a = u + self.axis(b)
        z = self.field(a, b, u)
        self.zz = z
        P = np.stack([a, b, z], axis=2).reshape(-1, 3)
        f = faces(*u.shape)
        N = normals(P, f)
        fd = abs(u.ravel()[f].mean(1))
        grade = N[:, 2][f].mean(1)
        tag = np.where(fd < self.width / 2, self.road, self.base).astype("U24")
        slope = {"snow": "slate", "passage": "basalt", "wild": "clay"}.get(self.key, "chalk")
        if self.key == "ferry":
            tag[abs(P[f, 1].mean(1) - 32) < 4.7] = "silt"
        crag = (1 - ramp(0.453, 0.825, N[:, 2])) * (0.48 if self.key == "snow" else 0.192)
        variation = (
            0.107 * self.land.n(a, b, 12.2, 41)
            + 0.053 * self.land.n(a, b, 2.91, 82)
            + 0.064 * np.sin(z * 0.561)
        )
        var = np.clip(
            variation + 0.067 * self.land.n(a, b, 0.914, 19) + 0.051 * np.cos(z * 6.5),
            -0.33,
            0.26,
        ).ravel()
        self.node = "ground"
        for value in np.unique(tag):
            select, inv = np.unique(f[tag == value], return_inverse=True)
            self.add(P[select], inv.reshape(-1, 3), str(value), N[select])
            self.parts[-1].tint = (1 + var[select] * (0.37 if value in (self.road, "snow") else 1.0)) * (
                1 - crag[select]
            )

    def ground(self, x, y):
        # Same diagonals as the exported grid. Interpolate in the row's local coordinates.
        if self.key == "via" and abs(x) <= 2.1 and -7 <= y < 24:
            return 0.0
        return self.interpolate(x, y, self.xx, self.yy, self.zz)

    def interpolate(self, x, y, a, b, z):
        j = int(np.clip(np.searchsorted(b, y) - 1, 0, len(b) - 2))
        v = (y - b[j]) / (b[j + 1] - b[j])
        offset = x - ((1 - v) * self.axis(b[j]) + v * self.axis(b[j + 1]))
        i = int(np.clip(np.searchsorted(a, offset) - 1, 0, len(a) - 2))
        u = (offset - a[i]) / (a[i + 1] - a[i])
        p, q, r, t = z[j : j + 2, i : i + 2].ravel()
        return float(
            p * (1 - u - v) + q * u + r * v
            if u + v <= 1
            else t * (u + v - 1) + r * (1 - u) + q * (1 - v)
        )

    def point(self, x, y):
        return V([x, y, self.ground(x, y)])
