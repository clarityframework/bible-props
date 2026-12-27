"""Load bearing blocks, through-openings, arcade rings and carpentry."""

import itertools
from math import cos, pi, sin

import numpy as np
from scipy.spatial import ConvexHull

from mesh import Model, V, Z, rz, unit
from portal import BEARING, LINTEL

# Albedo, roughness and scale of the relief field, metres.
SURF = {
    "lime": ("dfcdaa", 0.87, 4.37),
    "cream": ("f0dfbc", 0.84, 3.36),
    "chalk": ("c6a67d", 0.9, 3.5),
    "stone": ("bca078", 0.92, 2.78),
    "sandy": ("c99e69", 0.91, 2.83),
    "basalt": ("716863", 0.89, 2.97),
    "clay": ("ae653e", 0.87, 1.72),
    "mud": ("bd8553", 0.92, 1.87),
    "soil": ("aa8459", 0.93, 4.75),
    "joint": ("958266", 0.96, 3.17),
    "ash": ("67584b", 0.95, 2.41),
    "slate": ("796758", 0.85, 2.51),
    "pine": ("976038", 0.79, 1.95),
    "cedar": ("704028", 0.73, 1.38),
    "oak": ("573621", 0.83, 1.51),
    "reed": ("c09055", 0.91, 1.52),
    "red": ("9b4230", 0.78, 2.61),
    "indigo": ("346479", 0.43, 2.6),
    "tile": ("ac5331", 0.68, 2.5),
    "gold": ("d8a24b", 0.31, 1.24),
    "iron": ("514b41", 0.45, 0.88),
    "marble": ("eee4cd", 0.48, 4.14),
    "green": ("758654", 0.84, 2.12),
    "olive": ("4e603a", 0.89, 2.56),
    "aqua": ("417378", 0.24, 3.25),
    "cloth": ("c68147", 0.98, 3.41),
    "pale": ("ead5a5", 0.95, 3.1),
    "figure": ("4b7183", 0.78, 1.71),
    "lamp": ("ffb362", 0.66, 0.71),
}
WOOD = {"pine", "cedar", "oak", "reed"}
MASON = {
    "stone",
    "chalk",
    "basalt",
    "clay",
    "mud",
    "lime",
    "cream",
    "sandy",
    "joint",
    "marble",
    "slate",
    "ash",
}
CORNER = np.repeat(V(list(itertools.product([-1.0, 1.0], repeat=3))), 3, axis=0)
DIR = np.tile(np.eye(3), (8, 1))
BEVEL_N = unit(CORNER * (0.151 + 0.849 * DIR))


def hull_faces(p):
    hull = ConvexHull(p)
    f = hull.simplices.copy()
    a, b, c = p[f].transpose(1, 0, 2)
    flip = np.einsum("ij,ij->i", np.cross(b - a, c - a), hull.equations[:, :3]) < 0
    f[flip] = f[flip, ::-1]
    return f


BEVEL_F = hull_faces(CORNER * (0.8 + DIR * 0.2))


class Site(Model):
    def __init__(self, kind, seed, age, rich, lod):
        super().__init__(kind)
        self.rng = np.random.default_rng(seed)
        self.seed = seed
        self.field = np.random.default_rng([463, seed])
        self.age = age
        self.rich = rich
        self.lod = lod
        self.openings = []
        self.places = []
        self.walks = []
        self.beams = []
        self.drains = []
        self.wallmat = "stone"
        self.finish = None
        self.thick = 0.51
        self.stone_size = 0.59
        self.centre = (0, 0, 2)
        self.view = (8, -14, 6)
        self.inside = (0, -2, 1.65)
        self.target = (0, 3, 1.5)
        self.bound = None

    def add(self, p, f, m, n=None):
        super().add(p, f, m, n)
        var = 0.106 if m in MASON | WOOD else 0.058
        self.parts[-1].tint = float(self.rng.uniform(1 - var, 1 + var))

    def block(self, c, size, m, edge=0.018, R=None):
        size = V(size)
        if np.min(size) <= 1e-6:
            raise ValueError("Nonpositive block " + str(size))
        if not edge or self.lod == 2 or (self.lod == 1 and min(size) < 0.105):
            self.box(c, size, m, R)
            return
        a = self.age
        radius = min(edge * (0.56 + a * 0.81), 0.21 * min(size))
        cutoff = radius * self.rng.uniform(0.64, 1.41, (24, 3))
        p = CORNER * (size * 0.5 - (1 - DIR) * cutoff)
        # The bearing planes stay put. Worn corners stop at the original face.
        n = BEVEL_N
        if m in MASON and min(size) > 0.062:
            # Shear the two corners of each leading edge individually.
            r = self.rng.uniform(0.08, 0.55, (8, 1)) * radius * a
            p -= CORNER * np.repeat(r, 3, axis=0) * DIR
            n = unit(BEVEL_N + self.rng.uniform(-0.11, 0.11, (24, 3)) * a)
        if m in MASON and min(size) > 0.062:
            # Dress bearing planes square. A flat centre with a narrow arris,
            # or split fieldstone with long diagonal facets and chipped ends.
            rubble = self.root in ("parish", "farm") and m in (
                "flint",
                "stone",
                "ashlar",
                "ash",
                "sandstone",
            )
            if rubble:
                shear = self.field.uniform(0.001, 0.094, (8, 3))
                shear[:, :2] *= 0.7
                p -= CORNER * np.repeat(shear, 3, 0) * np.minimum(size, 0.33) * DIR
                n = unit(DIR * CORNER + 0.36 * n)
            else:
                p = CORNER * (size * 0.5 - (1 - DIR) * cutoff * np.minimum(1, 0.00145 / max(radius, 1e-9)))
                n = unit(CORNER * (DIR + 0.006))
        if R is not None:
            p = p @ R.T
            n = n @ R.T
        self.add(c + p, BEVEL_F, m, n)

    def span(self, along, start, end, axis, z0, z1, d, m, edge=0.018):
        if end - start < 0.001 or z1 - z0 < 0.001:
            return
        c = [(start + end) / 2, axis, (z0 + z1) / 2]
        size = [end - start, d, z1 - z0]
        if along:
            c[:2] = c[1::-1]
            size[:2] = size[1::-1]
        self.block(c, size, m, edge)

    def masonry(self, along, start, end, axis, z0, z1, d, m, finish=None):
        if end - start < 0.002 or z1 - z0 < 0.002:
            return
        rng = self.rng
        if self.lod == 2:
            self.span(along, start, end, axis, z0, z1, d, finish or m, 0)
            return
        brick = m in ("mud", "clay")
        high = z1 - z0
        face = min(d * 0.224, 0.109)
        # A continuous rubble core, with separate shallow wythes on the two sides.
        inside = d - 2 * face
        self.span(
            along,
            start,
            end,
            axis,
            z0,
            z1,
            inside,
            "ash" if m == "basalt" else "joint",
            0,
        )
        for side in (-1, 1):
            bed = axis + side * inside * 0.5
            f = finish
            if f and self.rich < 0.56 and side == 1:
                f = None
            skim = z0
            if f and high > 0.69:
                skim = min(z1 - 0.02, z0 + (0.23 if self.rich > 0.72 else 0.52))
                self.span(along, start, end, bed + side * face * 0.5, skim, z1, face, f, 0.021)
                if self.rich > 0.67 and z0 < 0.5 and high > 1.52:
                    for h, t, paint in [
                        (0.37, 0.074, "red"),
                        (0.487, 0.019, "red"),
                        (high - 0.235, 0.053, "red"),
                        (high - 0.157, 0.024, "gold"),
                    ]:
                        self.span(
                            along,
                            start,
                            end,
                            bed + side * (face + 0.006),
                            z0 + h,
                            z0 + h + t,
                            0.012,
                            paint,
                            0.004,
                        )
            else:
                skim = z1
            if skim - z0 < 0.015:
                continue
            dz = 0.14 if brick else 0.285
            if self.lod == 1 and brick:
                dz = 0.182
            n = max(1, round((skim - z0) / dz))
            weights = np.linspace(1.0 if brick else 1.37, 1.0 if brick else 0.68, n) * rng.uniform(
                0.965, 1.035, n
            )
            heights = np.r_[z0, z0 + np.cumsum(weights) / sum(weights) * (skim - z0)]
            for j, (bottom, top) in enumerate(zip(heights, heights[1:])):
                length = 0.33 if brick else self.stone_size * (1.34 - 0.53 * j / n)
                if self.lod == 1:
                    length *= 1.24
                cnt = max(1, round((end - start) / length) + int(j % 2 and end - start > 0.49))
                lengths = rng.uniform(0.88 if brick else 0.57, 1.13 if brick else 1.39, cnt)
                if j % 2 and cnt > 1:
                    lengths[0] *= 0.51
                x = np.r_[start, start + np.cumsum(lengths) / sum(lengths) * (end - start)]
                gap = 0.002 if brick else 0.0035
                for a, b in zip(x, x[1:]):
                    w = face * rng.uniform(0.775, 1.07)
                    self.span(
                        along,
                        a + gap,
                        b - gap,
                        bed + side * w * 0.5,
                        bottom + gap * 0.56,
                        top - gap * 0.56,
                        w,
                        m,
                        0.018 if brick else 0.047,
                    )

    def wall(
        self,
        x0,
        x1,
        y,
        z,
        h,
        holes=(),
        along=False,
        d=None,
        mat=None,
        finish="auto",
        role="Wall",
    ):
        self.node = role
        d = d or self.thick
        m = mat or self.wallmat
        plaster = self.finish if finish == "auto" else finish
        start = x0

        def jamb(a, b, q, height):
            self.masonry(along, a, b, y, z, z + q, d, m, plaster)
            self.masonry(along, a, b, y, z + q + LINTEL, z + height, d, m, plaster)

        holes = sorted(holes)
        for index, (c, w, sill, head) in enumerate(holes):
            a, b = c - w / 2, c + w / 2
            if a < start - 0.00001 or b > x1 + 0.00001 or head > h - 0.145:
                raise ValueError("Opening outside " + role)
            next_left = holes[index + 1][0] - holes[index + 1][1] * 0.5 if index + 1 < len(holes) else x1
            bearing = min(
                BEARING,
                (next_left - b) * 0.49 if index + 1 < len(holes) else next_left - b,
                a - start,
            )
            if bearing < 0.125:
                raise ValueError("Narrow bearing " + role)
            self.masonry(along, start, a - bearing, y, z, z + h, d, m, plaster)
            jamb(a - bearing, a, head, h)
            jamb(b, b + bearing, head, h)
            if sill > 0:
                self.masonry(along, a, b, y, z, z + sill - 0.092, d, m, plaster)
                self.span(along, a, b, y, z + sill - 0.092, z + sill, d + 0.11, "chalk")
                if self.lod != 2:
                    for q in np.arange(a + 0.11, b - 0.049, 0.135):
                        self.span(
                            along,
                            q - 0.014,
                            q + 0.014,
                            y,
                            z + sill,
                            z + head,
                            0.035,
                            "oak",
                            0.005,
                        )
            self.masonry(along, a, b, y, z + head + LINTEL, z + h, d, m, plaster)
            lintel = "cedar" if self.rich < 0.6 and w < 1.45 else "chalk"
            self.span(
                along,
                a - bearing,
                b + bearing,
                y,
                z + head,
                z + head + LINTEL,
                d,
                lintel,
            )
            # Projecting end grain or stone trim covers the joint.
            for side in (-1, 1):
                self.span(
                    along,
                    a - 0.255,
                    b + 0.255,
                    y + side * (d / 2 + 0.027),
                    z + head,
                    z + head + LINTEL,
                    0.054,
                    lintel,
                )
                if sill == 0 and self.lod < 2:
                    for p in (a, b):
                        self.span(
                            along,
                            p - 0.055,
                            p + 0.055,
                            y + side * (d / 2 + 0.021),
                            z,
                            z + head,
                            0.042,
                            lintel,
                            0.008,
                        )
                    if self.rich > 0.66:
                        self.span(
                            along,
                            a - 0.295,
                            b + 0.295,
                            y + side * (d / 2 + 0.048),
                            z + head + LINTEL,
                            z + head + 0.226,
                            0.096,
                            "cream",
                        )
            self.openings.append((along, c, y, z, sill, w, head, d))
            start = b + bearing
        self.masonry(along, start, x1, y, z, z + h, d, m, plaster)

    def floor(self, x0, x1, y0, y1, z=0, m="chalk", size=0.81):
        self.node = "Paving"
        self.box(
            [(x0 + x1) / 2, (y0 + y1) / 2, z - 0.096],
            [x1 - x0, y1 - y0, 0.181],
            "joint",
        )
        if self.lod == 2 or m == "soil":
            self.box([(x0 + x1) / 2, (y0 + y1) / 2, z - 0.015], [x1 - x0, y1 - y0, 0.03], m)
            return
        for j in range(max(1, round((y1 - y0) / size))):
            d = (y1 - y0) / max(1, round((y1 - y0) / size))
            n = max(1, round((x1 - x0) / size) + j % 2)
            cuts = self.rng.uniform(0.71, 1.32, n)
            xs = np.r_[x0, x0 + np.cumsum(cuts) * (x1 - x0) / sum(cuts)]
            for a, b in zip(xs, xs[1:]):
                self.block(
                    [(a + b) / 2, y0 + (j + 0.5) * d, z - 0.015],
                    [b - a - 0.008, d - 0.008, 0.0314],
                    m,
                    0.002,
                )

    def roof(self, x0, x1, y0, y1, z, pitch=0.024, mat="lime", beams=True):
        self.node = "Roof"
        dx = x1 - x0
        dy = y1 - y0
        cx = (x0 + x1) / 2
        cy = (y0 + y1) / 2
        if beams and self.lod != 2:
            for x in np.linspace(x0 + 0.285, x1 - 0.285, max(2, round(dx / 0.64))):
                self.block([x, cy, z + 0.106], [0.167, dy + 0.12, 0.212], "cedar", 0.013)
                self.beams.append((x, y0, y1, z))
        if self.lod == 2 and beams:
            self.box([cx, cy, z + 0.106], [dx, dy, 0.212], "cedar")
        thick = 0.212 if beams else 0.0
        if self.lod == 0:
            for y in np.linspace(y0 + 0.05, y1 - 0.05, max(2, round(dy / 0.126))):
                self.block([cx, y, z + thick + 0.026], [dx, 0.11, 0.052], "reed", 0.011)
            thick += 0.052
        from mesh import CF, CN, CUBE

        a = CUBE * [dx + 0.17, dy + 0.18, 0.154] * 0.5
        a[:, 2] += (a[:, 1] + dy * 0.5 + 0.09) * pitch * (CUBE[:, 2] + 1) * 0.5
        self.add(a + [cx, cy, z + thick + 0.077], CF, mat, CN)
        self.drains.append([cx, y0 - 0.09, z + thick + 0.154])
        if self.lod < 2:
            for x in (x0 + 0.34, x1 - 0.34):
                self.block(
                    [x, y0 - 0.21, z + thick + 0.108],
                    [0.202, 0.48, 0.086],
                    "chalk",
                    0.019,
                )
                for s in (-1, 1):
                    self.block(
                        [x + 0.082 * s, y0 - 0.21, z + thick + 0.187],
                        [0.038, 0.48, 0.072],
                        "chalk",
                        0.009,
                    )
        return z + thick + 0.154 + pitch * (dy + 0.18)

    def column(self, x, y, z, h, r, m="chalk", style="plain"):
        self.node = "Column"
        if self.lod == 2:
            self.rod([x, y, z], [x, y, z + h], r, m, n=7, end=0.795 * r)
            return
        base = 0.91 * r
        top = 1.23 * r
        self.block([x, y, z + 0.19 * r], [2.96 * r, 2.96 * r, 0.38 * r], m, 0.019)
        self.spin(
            [x, y, z],
            Z,
            [
                (0.38 * r, 0),
                (0.38 * r, 1.37 * r),
                (0.57 * r, 1.37 * r),
                (0.69 * r, 1.1 * r),
                (0.8 * r, 1.26 * r),
                (base, 1.16 * r),
                (base, 0),
            ],
            m,
            24,
        )
        length = h - top - base
        # Drums separated by very small dry joints. Mild entasis.
        count = max(1, round(length / (1.15 if style != "wood" else length)))
        for i in range(count):

            def rad(t):
                return r * (1 - 0.184 * t + 0.041 * sin(pi * t))

            a = i / count
            b = (i + 1) / count
            r0, r1 = rad(a), rad(b)
            self.spin(
                [x, y, z + base + a * length],
                Z,
                [
                    (0, 0),
                    (0, 0.96 * r0),
                    (0.019, r0),
                    ((b - a) * length - 0.02, r1),
                    ((b - a) * length - 0.003, r1 * 0.978),
                    ((b - a) * length - 0.003, 0),
                ],
                m,
                24 if self.lod == 1 else 36,
            )
        self.spin(
            [x, y, z + h - top],
            Z,
            [
                (0, 0),
                (0, 0.87 * r),
                (0.14 * r, 0.99 * r),
                (0.24 * r, 0.9 * r),
                (0.76 * r, 1.31 * r),
                (0.87 * r, 1.4 * r),
                (0.87 * r, 0),
            ],
            m,
            24,
        )
        self.block([x, y, z + h - 0.18 * r], [2.96 * r, 2.96 * r, 0.36 * r], m)
        if style in ("royal", "ionic"):
            for dx in (-1, 1):
                for side in (-1, 1):
                    self.rod(
                        [x + dx * r, y + side * r * 0.95, z + h - 0.66 * r],
                        [x + dx * r, y + side * r * 1.24, z + h - 0.66 * r],
                        r * 0.49,
                        "gold" if style == "royal" else m,
                        n=20,
                    )
            for t in np.linspace(0, 2 * pi, 13)[:-1]:
                self.oval(
                    [x + cos(t) * 0.994 * r, y + sin(t) * 0.994 * r, z + h - 1.28 * r],
                    [0.19 * r, 0.14 * r, 0.53 * r],
                    "gold" if style == "royal" else m,
                    rz(t),
                    n=8,
                    b=4,
                )

    def arch(self, x, y, z, r, w, d, m="stone", count=15, along=False):
        self.node = "Arch"
        if self.lod == 2:
            count = 9
        for i in range(count):
            a = (i + 0.004) * pi / count
            b = (i + 0.996) * pi / count
            outer = r + w + (0.055 if i == count // 2 else self.rng.uniform(-0.015, 0.015))
            corners = V(
                [[q * cos(t), s * d / 2, q * sin(t)] for s in (-1, 1) for t in (a, b) for q in (r, outer)]
            )
            if along:
                corners = corners[:, [1, 0, 2]]
            center = V([x, y, z])
            f = hull_faces(corners)
            p = corners[f].reshape(-1, 3)
            self.add(p + center, np.arange(len(p)).reshape(-1, 3), m)
