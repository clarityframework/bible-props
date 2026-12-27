"""European periods for the Site builder. Local x across, +y into the building."""

from math import pi, cos, sin, sqrt, acos, atan2, ceil
from mesh import unit, V, rx, ry, rz, X, Y, Z, np
from stone import Site, SURF, MASON, WOOD

for key, value in {
    **{"leaf" + str(i): "ffffff" for i in range(4)},
    "ashlar": "c1b099",
    "flint": "877e72",
    "sandstone": "b59a79",
    "grout": "877965",
    "ivory": "e1d3ba",
    "chalk": "d2c3a9",
    "cream": "f1e3c6",
    "stone": "ac9d83",
    "plaster": "dfd0af",
    "ash": "706556",
    "soot": "352f29",
    "cedar": "8a5731",
    "dark": "482c1d",
    "oak": "644124",
    "thatch": "bb9151",
    "shingles": "515058",
    "slate": "5c6370",
    "tile": "a45134",
    "terracotta": "af5d3f",
    "red": "9b3525",
    "ink": "291d13",
    "brass": "d4a352",
    "gold": "e1b94b",
    "sage": "758358",
    "green": "5b702e",
    "leaf": "8f9e44",
    "grass": "81854e",
    "foliage": "375123",
    "river": "3d6a68",
    "water": "587e74",
    "rouge": "7b2025",
    "saffron": "df9225",
    "linen": "e2d3af",
    "wool": "855748",
    "blue": "304265",
    "verdigris": "427668",
    "iron": "403e37",
    "lead": "211b1b",
    "wax": "fff1bf",
    "parchment": "e8cf96",
    "binding": "633121",
    "glass_blue": "1633ce",
    "glass_azure": "1882ce",
    "glass_wine": "be1019",
    "glass_amber": "fa9d19",
    "glass_lily": "ffedbd",
    "glass_green": "0b9160",
    "glass_violet": "6e219c",
    "glass_clear": "cbdcd7",
}.items():
    SURF[key] = (
        value,
        0.16
        if key.startswith("glass") or key in ("water", "river")
        else 0.32
        if key in ("brass", "gold", "lead", "iron")
        else 0.86,
        2.41,
    )
WOOD.update(["dark", "shingles"])
MASON.update(["ashlar", "flint", "grout", "sandstone", "ivory", "plaster"])


def pos(along, h, d, z):
    return V([d, h, z] if along else [h, d, z], float)


def arc(r, k, t, inc=0):
    # Tangent at spring, both centres lie on the spring line, equal rise at the crown.
    off = (k * k - 1) * 0.5 * r
    rad = r + inc + off
    a = acos(off / rad) * V(t)
    return np.stack([rad * np.cos(a) - off, rad * np.sin(a)], -1)


def profile(r, k, u):
    off = (k * k - 1) * 0.5 * r
    return np.sqrt(np.maximum(0, (r + off) ** 2 - (off + abs(V(u))) ** 2))


class Scene(Site):
    def __init__(self, kind, when, seed=33, age=0.63, rich=0.52, lod=0):
        super().__init__(kind, seed, age, rich, lod)
        self.when = when
        self.shots = {}
        self.lights = []
        self.portals = []
        self.stairs = []
        self.rests = []
        self.springs = []
        self.stone_size = 0.771
        self.joints = []
        self.vary = self.rng.uniform
        self.arch_ratio = 1.0 if when < 1170 else 1.54
        self.node = "foundation"

    def walkable(self):
        if not hasattr(self, "_floor"):
            from visit import Floor

            self._floor = Floor(self)
        return self._floor

    def ground(self, x, y):
        return self.walkable().height(x, y)

    def camera(self, name, eye, aim, fov=69):
        self.shots[name] = (eye, aim, fov, 0.0)

    def support(self, name, foot, crown, spring):
        self.rests.append((name, foot, crown, spring))

    def piece(self, name):
        self.node = self.root + "." + name

    def beam(self, a, b, w, d=None, m="oak", edge=0.008):
        a, b = V(a), V(b)
        direction = unit(b - a)
        length = np.linalg.norm(b - a)
        u = unit(np.cross(direction, Z if abs(direction[2]) < 0.999 else X))
        self.block((a + b) * 0.5, [w, d or w, length], m, edge, V([u, np.cross(direction, u), direction]).T)

    def prism(self, along, points, axis, depth, m):
        # Extrusion of a convex profile in the vertical plane.
        n = len(points)
        p = [pos(along, h, axis + side * depth / 2, z) for side in (-1, 1) for h, z in points]
        faces = []
        for i in range(1, n - 1):
            faces.extend([[0, i, i + 1], [n, n + i + 1, n + i]])
        for j in range(n):
            k = (j + 1) % n
            faces.extend([[j, n + j, n + k], [j, n + k, k]])
        ix = V(faces)
        if along:
            ix = ix[:, ::-1]
        q = V(p)[ix].reshape(-1, 3)
        self.add(q, np.arange(len(q)).reshape(-1, 3), m)

    def courses(self, along, start, end, axis, z0, z1, d, m="ashlar", unit=0.755, height=0.36):
        # Full depth dressed stones with recessed continuous mortar.
        w = end - start
        height0 = z1 - z0
        if w < 0.001 or height0 < 0.001:
            return
        if m in ("plaster", "cream", "lime") or self.lod >= 2:
            self.span(along, start, end, axis, z0, z1, d, m, 0.009)
            return
        rubble = self.root in ("farm", "parish") and m in ("stone", "ashlar", "flint")
        # Cut the backing short of the edge, bed all stones in the core.
        inset = min(0.00076, w * 0.01)
        self.span(
            along,
            start + inset,
            end - inset,
            axis,
            z0 - 0.0014,
            z1 + 0.0012,
            d - (0.065 if rubble else 0.013),
            "grout",
            0,
        )
        if rubble:
            unit *= 0.76
            height *= 0.83
        rows = max(1, round(height0 / height))
        dz = self.vary(0.51, 1.67, rows) if rubble else self.vary(0.72, 1.35, rows)
        z = z0
        for span in height0 * dz / dz.sum():
            n = max(1, round(w / unit + self.vary(-0.39, 0.39)))
            widths = self.vary(0.32, 1.72, n) if rubble else self.vary(0.63, 1.34, n)
            x = start
            for step in widths * w / widths.sum():
                mat = (
                    m
                    if self.vary(0, 1) > 0.122
                    else {"ashlar": "stone", "stone": "sandstone", "flint": "ash", "ivory": "chalk"}.get(
                        m, m
                    )
                )
                gap = min(0.006, 0.09 * span, 0.09 * step) if rubble else 0.0026
                rough = self.vary(-0.011, 0.016)
                if not rubble and min(span, step) > 0.01:
                    self.joints.append((self.node, span, step, 2 * gap))
                if rubble and self.field.random() < 0.4:
                    mat = self.field.choice(["flint", "sandstone", "stone", "ash"])
                self.span(
                    along,
                    x + gap,
                    x + step - gap,
                    axis,
                    z + gap,
                    z + span - gap,
                    d + rough * (1.18 if rubble else 0.237),
                    mat,
                    min(0.043, span * 0.15) if rubble else 0.0016,
                )
                if rubble and min(span, step) > 0.069 and self.lod == 0:
                    from fieldstone import flake

                    flake(
                        self,
                        along,
                        x + 0.0037,
                        step - 0.0074,
                        axis,
                        z + 0.0037,
                        span - 0.0074,
                        d + rough * 1.39,
                    )
                x += step
            z += span

    def opening(self, along, c, axis, sill, width, clear, role="door"):
        self.portals.append((self.node, role, along, c, axis, sill, width, clear))

    def stairs_to(self, along, c, axis, width, n, rise=0.154, going=0.341):
        for j in range(n):
            h = rise * (n - j)
            self.block(
                pos(along, c, axis - going * (j + 0.5), -rise * n + h * 0.5),
                pos(along, width, going - 0.003, h),
                "stone",
                0.018,
            )
        self.stairs.append((n, rise, going, width, c, axis, along))

    def archway(self, along, c, axis, z, r, d, w=0.274, k=None, top=None, mat="chalk", mould=True):
        k = k or self.arch_ratio
        n = max(7, min(21, round(r * 5.465)))
        for side in (-1, 1):
            self.springs.append((self.node, pos(along, c + side * (r + w * 0.5), axis, z)))

            def point(t, inc=0):
                h, v = arc(r, k, t, inc)
                return (c + side * h, z + v)

            for j in range(n):
                lo = j / n
                hi = (j + 1) / n
                groove = 0.0016
                left, right = lo + groove, hi - groove
                points = [point(left), point(left, w), point(right, w), point(right)]
                if side < 0:
                    points.reverse()
                self.prism(along, points, axis, d + self.vary(-0.004, 0.006), mat if j % 5 else "ashlar")
                if top:
                    a, b = sorted([point(lo, w), point(hi, w)])
                    assert max(a[1], b[1]) <= top + 1e-4, (self.node, z, r, w, k, top, b)
                    self.prism(along, [a, b, (b[0], top), (a[0], top)], axis, d - 0.094, "stone")
            if mould:
                for outward in (-1, 1):

                    def trim(t):
                        u, h = point(t, w * 0.898)
                        return pos(along, u, axis + outward * d / 2, h)

                    self.line(
                        [trim(t) for t in np.linspace(0, 1, 2 * n + 1)], min(0.068, w * 0.226), mat, 8
                    )

    def bay(
        self,
        along,
        c,
        axis,
        span,
        base,
        top,
        d,
        sill,
        spring,
        r,
        arch=None,
        glass=None,
        m="ashlar",
        role="window",
    ):
        k = arch or self.arch_ratio
        w = min(0.247, 0.27 * r, (span / 2 - r) * 0.8)
        assert w > 0.035
        self.courses(along, c - span / 2, c + span / 2, axis, base, sill, d, m)
        for side in (-1, 1):
            a, b = sorted([c + side * span / 2, c + side * (r + w)])
            self.courses(along, a, b, axis, sill, top, d, m)
            a, b = sorted([c + side * (r + w), c + side * r])
            self.courses(along, a, b, axis, sill, spring, d + 0.091, "chalk", height=0.46)
        cap = z = spring + float(arc(r, k, 1, w)[1]) + 0.022
        if z > top:
            raise ValueError(("bay too low", self.node, top, z))
        self.archway(along, c, axis, spring, r, d + 0.112, w, k, cap)
        self.courses(along, c - r - w, c + r + w, axis, cap, top, d, m)
        if sill > base + 0.145 and role != "door":
            self.span(
                along, c - r - w - 0.118, c + r + w + 0.118, axis, sill - 0.112, sill, d + 0.172, "chalk"
            )
        self.opening(along, c, axis, sill, 2 * r, spring - sill, role)
        if glass:
            from colour import lights

            lights(self, along, c, axis, sill, spring, r, k, glass)

    def pier(self, x, y, bottom, h, r, cluster=False, mat="chalk"):
        base = min(0.325, h * 0.09)
        for u, width, dz in [(0, 2.64, 0.35), (0.35, 2.38, 0.31), (0.66, 2.18, 0.34)]:
            for side in (0, 1):
                z = bottom + (u + dz * 0.5) * base if not side else bottom + h - (u + dz * 0.5) * base
                self.block([x, y, z], [width * r, width * r, base * dz], mat, 0.012)
        count = max(2, round((h - 2 * base) / 0.681))
        step = (h - 2 * base) / count
        for j in range(count):
            z = bottom + base + j * step
            self.rod(
                [x, y, z],
                [x, y, z + step + 0.0012],
                r * self.vary(0.986, 1.009),
                mat if j % 3 else "ashlar",
                22,
            )
        if cluster:
            for a in np.arange(6) * pi / 3:
                u, v = x + r * cos(a) * 0.981, y + r * sin(a) * 0.981
                self.rod([u, v, bottom + base], [u, v, bottom + h - base], r * 0.202, "ivory", 9)
        for z in (bottom + base, bottom + h - base):
            self.ring([x, y, z], Z, r, r * 0.107, mat, 20, 6)
        self.support(self.node, bottom, bottom + h, bottom + h)

    def candle(self, x, y, z, h=0.213, r=0.025):
        self.rod([x, y, z], [x, y, z + h], r, "wax", 12)
        self.rod([x, y, z + h], [x, y, z + h + 0.019], 0.003, "soot", 5)
        self.oval([x, y, z + h + 0.033], [0.013, 0.012, 0.035], "lamp", ry(0.19), 9, 6)
        self.lights.append([x, y, z + h + 0.052])

    def candelabrum(self, x, y, z, h):
        self.spin(
            [x, y, z],
            Z,
            [
                (0, 0.153),
                (0.076, 0.154),
                (0.112, 0.061),
                (0.21, 0.032),
                (h - 0.16, 0.03),
                (h - 0.115, 0.057),
                (h - 0.083, 0.026),
                (h - 0.036, 0.115),
                (h, 0.114),
                (h, 0),
            ],
            "brass",
            16,
        )
        self.candle(x, y, z + h, 0.243, 0.033)

    def roofline(self, x, y0, y1, z, hw, rise, m="slate", rafters=True, ends=True):
        # Ridge along Y. Overlapping rows with a real drip edge.
        for side in (-1, 1):
            p0 = V([x, y0, z + rise])
            p1 = V([x + side * hw, y0, z])
            slope = p1 - p0
            R = ry(side * atan2(rise, hw))
            n = max(3, round(np.linalg.norm(slope) / (0.297 if m != "thatch" else 0.239)))
            self.block(
                (p1 + p0) / 2 + Y * (y1 - y0) * 0.5, [np.linalg.norm(slope), y1 - y0, 0.113], m, 0.012, R
            )
            for j in range(n):
                t = (j + 0.505) / n
                mid = p0 + t * slope + Z * 0.064
                self.block(
                    mid + Y * (y1 - y0) * 0.5,
                    [np.linalg.norm(slope) / n + 0.013, y1 - y0, 0.072],
                    m,
                    0.008,
                    R @ ry(side * -0.052),
                )
            if rafters:
                for y in np.linspace(y0 + 0.094, y1 - 0.094, max(3, round((y1 - y0) / 0.878))):
                    self.beam([x, y, z + rise - 0.157], [x + side * hw, y, z - 0.157], 0.094, 0.154)
        self.beam([x, y0 - 0.06, z + rise + 0.082], [x, y1 + 0.06, z + rise + 0.082], 0.165, 0.146, m)
        if ends:
            for y in (y0 + 0.22, y1 - 0.22):
                self.prism(
                    False,
                    [(x - hw + 0.075, z - 0.006), (x + hw - 0.075, z - 0.006), (x, z + rise - 0.062)],
                    y,
                    0.274,
                    "plaster",
                )

    def earth(self, z=-0.035, m="grass", rad=60):
        self.piece("ground")
        self.box([0, 0, z - 0.125], [rad * 2, rad * 2, 0.25], m)

    def cross(self, x, y, z, size=1, m="brass"):
        self.block([x, y, z], [0.119 * size, 0.065 * size, 1.24 * size], m)
        self.block([x, y, z + 0.17 * size], [0.795 * size, 0.069 * size, 0.125 * size], m)
