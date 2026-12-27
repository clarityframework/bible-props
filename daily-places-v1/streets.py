"""Staggered courses and broken lime coats, timber ceilings, the distant town."""

from objects import Store
from mesh import V, Z, rz, rx, unit
import numpy as np
from math import pi, cos, sin


class Block(Store):
    def __init__(self, key, era, seed):
        super().__init__(key, era, seed)
        self.thick = 0.42
        self.rich = 0.8 if key == "villa" else 0.4
        self.wallmat = "honey" if era == "judea" else "clay" if self.city else "chalk"
        self.finish = "plaster" if not self.city else "milk"
        self.crowd = []
        self.stations = []
        self.dyes = (
            ("rock", "chalk", "honey", "stone") if not self.late else ("chalk", "milk", "rock", "pave")
        )

    def masonry(self, along, start, end, axis, z0, z1, d, m, finish=None):
        if end - start < 0.002 or z1 - z0 < 0.002:
            return
        w = end - start
        h = z1 - z0
        face = 0.084
        self.span(along, start, end, axis, z0, z1, d - face * 2, "joint", 0)
        for side in [-1, 1]:
            surf = axis + side * d * 0.5
            inner = side * (-1 if axis > 0 else 1) > 0
            # Interrupt beds of lime with the ends of fired courses.
            n = max(1, round(h / (0.169 if self.city else 0.282 if self.late else 0.388)))
            weight = self.v(0.813, 1.218, n)
            if self.late:
                weight *= np.where(np.arange(n) % 5 == 3, 0.61, 1.0)
            cuts = np.r_[z0, z0 + h * np.cumsum(weight) / sum(weight)]
            for row, (u, v) in enumerate(zip(cuts, cuts[1:])):
                baked = self.city or (self.late and row % 5 in (2, 3))
                count = max(1, round(w / self.v(0.478, 0.609) if baked else w / self.v(0.713, 1.02)))
                dx = self.v(0.74, 1.21, count)
                if row % 2:
                    dx[0] *= 0.56
                edges = np.r_[start, start + w * dx.cumsum() / dx.sum()]
                for j, (a, b) in enumerate(zip(edges, edges[1:])):
                    color = (
                        self.rng.choice(("clay", "oldbrick", "chalkbrick", "tile"))
                        if baked
                        else self.rng.choice(self.dyes)
                    )
                    depth = face - self.v(0.001, 0.011)
                    self.span(
                        along,
                        a + 0.003,
                        b - 0.003,
                        surf + side * (depth * 0.5 - face),
                        u + 0.003,
                        v - 0.003,
                        depth,
                        color,
                        0.012 if baked else 0.026,
                    )
            if not finish:
                continue
            if self.late and h > 2.57:
                for pad in [0.329, 0.483]:
                    self.span(
                        along,
                        start,
                        end,
                        surf + side * 0.028,
                        z1 - pad - 0.068,
                        z1 - pad,
                        0.014,
                        "oldbrick" if pad < 0.4 else "chalkbrick",
                        0.003,
                    )
            if self.late and z0 < 0.24 and h > 1.27:
                for j in range(2):
                    dz = 0.301 + j * 0.096
                    for a in np.arange(start, end - 0.02, 0.391):
                        self.span(
                            along,
                            a,
                            min(end, a + 0.385),
                            surf - side * 0.0005,
                            dz,
                            dz + 0.081,
                            0.009,
                            "tile" if j else "oldbrick",
                            0.003,
                        )
            f = finish
            level = 0.576 if inner else 0.784
            if self.late:
                level = 0.761 if inner else 0.93
            if self.city:
                level = 0.16
            if self.root == "villa":
                level = 0.118
            if z0 > 0.74 or h < 1.22:
                level = 0.012
            elif w > 0.51:
                level *= self.v(0.651, 1.425)
            top = z1 - 0.013
            if z0 + level + 0.082 > top:
                continue
            # A cut lime skin with a thickness and a broken curling lower edge.
            L = max(5, round(w * 41))
            x = np.linspace(start, end, L + 1)
            t = np.linspace(0, 1, L + 1)
            u = self.v(-1.4, 1.4)
            wave = (
                0.217 * np.sin(x * 6 + u)
                + 0.194 * np.cos(x * 4.13 - u)
                + 0.079 * np.cos(x * 17 + u)
                + self.v(-0.070, 0.070, L + 1)
                + 0.081 * np.sin(x * 23.4 + u * 1.51)
                + 0.093 * np.cos(x * 11.3 - u)
            )
            r = z0 + level * (1 + wave)
            if w > 1.362 and h > 1.91 and z0 < 0.52:
                r += np.exp(-(((t - self.v(0.13, 0.84)) / 0.128) ** 2)) * self.v(0.017, 0.652)
            r = np.minimum(top - 0.032, r)
            fields = [
                (r, 0.001),
                (r + 0.013, 0.017),
                (r + (top - r) * 0.37, 0.022),
                (r + (top - r) * 0.72, 0.021),
                (top, 0.014),
                (top + 0.005, 0.001),
            ]
            points = []
            for z, offset in fields:
                line = np.stack(
                    np.broadcast_arrays(x, surf + side * (offset + self.v(-0.003, 0.003, L + 1)), z), -1
                )
                points.append(line[:, [1, 0, 2]] if along else line)
            self.panel(points, f)
            if z0 < 0.1 and h > 2:
                if self.city or self.rich > 0.66:
                    self.span(
                        along,
                        start,
                        end,
                        surf + side * 0.027,
                        0.31,
                        0.785,
                        0.018,
                        "sienna" if self.city else "ochre" if self.late else "rose",
                        0.006,
                    )
                    for z in [0.284, 0.835, 0.876]:
                        self.span(
                            along,
                            start,
                            end,
                            surf + side * 0.0275,
                            z,
                            z + 0.019,
                            0.021,
                            "madder" if z != 0.835 else "wine",
                            0.003,
                        )
                if self.late:
                    self.span(
                        along,
                        start,
                        end,
                        surf + side * 0.026,
                        z1 - 0.208,
                        z1 - 0.171,
                        0.019,
                        "sienna",
                        0.004,
                    )
                    self.span(
                        along,
                        start,
                        end,
                        surf + side * 0.026,
                        z1 - 0.101,
                        z1 - 0.079,
                        0.018,
                        "oldbrick",
                        0.004,
                    )

    def lid(self, x0, x1, y0, y1, z, slope=0.0):
        self.node = "Roof.Rafters"
        for y in np.linspace(y0 + 0.29, y1 - 0.29, max(3, round((y1 - y0) / 0.705))):
            self.block([0.5 * (x0 + x1), y, z - 0.088], [x1 - x0, 0.157, 0.176], "dark", 0.017)
        self.node = "Roof.Boards"
        count = max(3, round((x1 - x0) / 0.248))
        for x in np.linspace(x0, x1, count, endpoint=False):
            d = (x1 - x0) / count
            self.block(
                [x + d / 2, (y0 + y1) / 2, z + 0.027], [d - 0.002, y1 - y0, 0.054], "board", 0.005
            )
        self.block(
            [0.5 * (x0 + x1), 0.5 * (y0 + y1), z + 0.124],
            [x1 - x0, y1 - y0, 0.142],
            "clay" if self.city else "plaster",
            0.018,
        )

    def trees(self, x, y, z, k):
        self.node = "Olive"
        base = V([x, y, z])
        r = self.rng
        self.rod(base, base + [0.26, 0, 1.96 * k], 0.132 * k, "bark", 10, end=0.089 * k)
        for j in range(6):
            a = j * 2.4
            p = base + k * V([1.04 * sin(a), 1.12 * cos(a), self.v(2.19, 3.097)])
            self.rod(base + [0.142, 0, 1.28 * k], p, 0.075 * k, "bark", 7, end=0.017 * k)
            for i in range(12):
                b = p + r.normal(0, 0.265, 3) * k
                self.rod(p, b, 0.013 * k, "bark", 5, end=0.004 * k, caps=False)
                self.oval(
                    b,
                    [0.323 * k, 0.199 * k, 0.163 * k],
                    "olive" if i % 3 else "leaf",
                    rz(a + i),
                    n=7,
                    b=4,
                )
                for _ in range(29):
                    q = b + r.normal(0, 0.126, 3) * k
                    u = r.normal(0, 0.078, 3) * k
                    v = unit(np.cross(u, Z)) * 0.026 * k
                    self.quad(q - u, q + v, q + u, q - v, "leaf" if i % 2 else "olive")

    def skyline(self, floor=-3.38):
        self.node = "Skyline"
        self.box([0, 16, floor - 0.061], [94, 26, 0.103], "soil")
        for j in range(4):
            y = 8.36 + 5.74 * j
            for i in range(-6, 7):
                x = i * 5.6 + self.v(-0.83, 0.83)
                w = self.v(3.25, 5.69)
                z = floor + self.v(2.31, 5.98) + j * 0.843
                d = self.v(3.1, 5.29)
                c = self.rng.choice(("chalk", "honey", "rose", "plaster", "pave"))
                self.block([x, y, (z + floor) * 0.5], [w, d, z - floor], c, 0.05)
                if self.city or (self.late and i % 3 == 1):
                    for r in (-1, 1):
                        self.block(
                            [x, y + r * d * 0.25, z + d * 0.048],
                            [w + 0.26, d * 0.55, 0.128],
                            "tile" if j % 2 else "oldbrick",
                            0.012,
                            rx(-r * 0.211),
                        )
                        for k in range(10):
                            self.rod(
                                [x - w / 2 + k * w / 10, y, z + d * 0.112 + 0.049],
                                [x - w / 2 + k * w / 10, y + r * d * 0.52, z + 0.039],
                                0.052,
                                "clay",
                                5,
                                caps=False,
                            )
                else:
                    for r in (-1, 1):
                        self.box([x, y + r * (d * 0.5 - 0.067), z + 0.174], [w, 0.16, 0.356], c)
                        self.box([x + r * (w * 0.5 - 0.073), y, z + 0.174], [0.16, d, 0.35], c)
                for k in (-1, 0, 1):
                    self.box(
                        [x + k * w * 0.26, y - d * 0.5 - 0.016, z - 0.877],
                        [0.38, 0.04, 0.553],
                        "distant" if self.v(0, 1) < 0.32 else "ash",
                    )
        if self.late:
            for x, y, z in [(-6, 18, 7.21), (16, 27, 9.14)]:
                self.spin(
                    [x, y, floor],
                    Z,
                    [(0, 2.42), (z, 2.42), (z + 0.16, 2.54), (z + 0.31, 2.45)],
                    "oldbrick",
                    24,
                )
                self.spin(
                    [x, y, floor + z + 0.31],
                    Z,
                    [(1.831 * sin(u), 2.394 * cos(u)) for u in np.linspace(0, pi / 2, 11)],
                    "slate",
                    32,
                )
        self.trees(-4.93, 6.21, floor, 1.48)

    def awning(self, x, y, z, w, length, m, fall=0.317, roll=0.082, across=False):
        # Both ends sit on header beams. Narrow hems continue around the valley.
        def at(u, v, q):
            return V([x + v, y + u, q]) if across else V([x + u, y + v, q])

        for v in [-0.5, 0.5]:
            self.beam(
                at(-w / 2, v * length, z + v * fall - 0.036),
                at(w / 2, v * length, z + v * fall - 0.036),
                0.064,
                0.072,
                "oak",
            )
        u = np.linspace(-0.5, 0.5, 51)
        v = np.linspace(-0.5, 0.5, 19)[:, None]
        phase = self.v(0, 2 * pi)
        height = (
            z
            + v * fall
            - (0.25 - v * v) * roll * 4
            + 0.035 * np.sin(u * 39 + v * 0.93 + phase)
            + 0.018 * np.cos(u * 17 + phase)
        )
        sheet = np.stack(np.broadcast_arrays(u * w, v * length, height + 0.02), -1)
        if across:
            sheet = sheet[:, :, [1, 0, 2]]
        sheet += V([x, y, 0])
        a = sheet[0].copy()
        a[:, 2] -= 0.154 + 0.038 * np.cos(u * 11)
        a[:, int(not across)] -= 0.046
        sheet = np.concatenate([a[None], sheet])
        for i, j in zip([0, 2, 3, 4, 46, 47, 48], [2, 3, 4, 46, 47, 48, 50]):
            self.panel(sheet[:, i : j + 1], m if i in (0, 3, 4, 47, 48) else "undyed")
        self.line(a, 0.0045, "flax", 4)
        for i in range(0, 51, 2):
            self.rod(a[i], a[i] + [0.007, -0.01, -self.v(0.029, 0.063)], 0.004, "flax", 4, caps=False)

    def curtain(self, x, y, z, w, h, c="flax", along=False):
        u = np.linspace(-0.5, 0.5, 36)
        t = np.linspace(0, 1, 15)[:, None]
        d = w * u * (1 - 0.21 * np.sin(t * pi)) + 0.07 * t
        a = V([x, y, z])
        ripple = (
            0.047 * np.sin(33 * u + 2 * t) + 0.026 * np.sin(16 * u - t * 4) + 0.031 * np.cos(t * 2.5)
        )
        p = np.stack(np.broadcast_arrays(d, ripple, -h * t + 0.023 * t * np.cos(u * 19)), -1)
        if along:
            p = p[:, :, [1, 0, 2]]
        self.panel(p + a, c)
        self.line(p[-1] + a, 0.008, "madder", 5)
        self.line(p[-2] + a, 0.005, "madder", 5)
        for x0 in p[-1, ::2]:
            self.rod(x0 + a, x0 + a + [0.006, 0, -0.051], 0.006, "reed", 4, caps=False)
