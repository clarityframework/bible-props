"""Architecture in local east, north, up coordinates. Front faces look to -Y."""

from forms import *

WATER = 15
BRICK, LIME, TILE, CALCITE, CHIPS = range(17, 22)
MILK = V([0.935, 0.874, 0.726])
WHITE = V([0.962, 0.933, 0.873])
TUFA = V([0.476, 0.368, 0.291])
TEAL = V([0.041, 0.173, 0.158])
INK = V([0.027, 0.021, 0.019])
POMPEII = V([0.569, 0.064, 0.039])
AZURE = V([0.026, 0.071, 0.101])
YELLOW = V([0.929, 0.553, 0.207])
PURPLE = V([0.186, 0.048, 0.065])
TERRA = V([0.578, 0.194, 0.101])
BRASS = V([0.754, 0.482, 0.178])
PATINA = V([0.229, 0.312, 0.233])
PINE = V([0.083, 0.162, 0.066])
OLIVE = V([0.293, 0.352, 0.167])


class Site(Model):
    def __init__(self, year, seed=5):
        super().__init__(seed)
        self.year = year
        self.late = year == 312
        self.lights = []
        self.haze = []
        self.lines = []
        self.sections = {}
        self.floor = 0.0
        self.spots = []
        self.tags = set()
        self.shots = {}

    def shot(self, key, title, eye, look, fov, hour=1, inside=False):
        assert key not in self.shots
        self.shots[key] = [title, eye, look, fov, hour, inside]

    def piece(self, label, make, p, angle=0, scale=1):
        if label not in self.sections:
            part = Site(self.year, int(self.r.integers(1000000)))
            make(part)
            tags = set()
            for text, k, v, f, poses in part.items():
                assert len(poses) == 1
                key = label + " / " + text
                self.add(key, k, (v, f))
                tags.add(key)
            self.sections[label] = (tags, part.lights, part.lines)
        tags, lights, lines = self.sections[label]
        for key in tags:
            self.at(key, p, angle, scale)
        for src in lights:
            self.lights.append((V(src) * scale @ yaw(angle) + p).tolist())
        for text, centre, width, h in lines:
            self.lines.append([text, (V(centre) * scale @ yaw(angle) + p).tolist(), width, h])

    def b(self, name, p, size, c=MILK, k=CALCITE, a=0, R=None):
        self.brick(name, p, size, c, k, a, R)

    def ledges(self, name, p, w, d, steps, c=MILK, k=CALCITE):
        x, y, z = p
        for span, t in steps:
            self.b(
                name,
                [x, y, z + t * 0.5],
                [w + 2 * span, d + 2 * span, t + 0.002],
                c * (1 - max(-span, 0) * 0.4),
                k,
            )
            z += t
        return z

    def flame(self, p, tall=0):
        p = V(p)
        if tall:
            self.profile(
                "Candelabrum",
                p,
                [
                    (0.21, 0),
                    (0.21, 0.045),
                    (0.132, 0.067),
                    (0.062, 0.139),
                    (0.046, tall * 0.31),
                    (0.031, tall * 0.86),
                    (0.098, tall - 0.08),
                    (0.18, tall - 0.03),
                    (0.18, tall),
                    (0.018, tall + 0.004),
                ],
                BRASS,
                BRONZE,
                16,
            )
            for z in [0.24, 0.29, tall - 0.187, tall - 0.139]:
                self.band("Fillets", p, 0.069, z, 0.035, BRASS, BRONZE, 16)
            p = p + Z * tall
        self.profile(
            "Oil lamp",
            p,
            [(0.072, 0), (0.128, 0.049), (0.143, 0.087), (0.087, 0.105), (0.049, 0.088), (0.01, 0.081)],
            TERRA,
            CUT,
            18,
        )
        self.profile(
            "Light",
            p,
            [(0.012, 0.081), (0.025, 0.127), (0.016, 0.16), (0.001, 0.221)],
            [1, 0.44, 0.044],
            WICK,
            11,
        )
        self.lights.append((p + Z * 0.183).tolist())

    def vase(self, p, h, amphora=False, c=TERRA):
        p = V(p)
        if amphora:
            shape = [
                (0.086, 0),
                (0.108, 0.064),
                (0.21, 0.484),
                (0.221, 0.632),
                (0.105, 0.704),
                (0.089, 0.92),
                (0.113, 0.93),
                (0.113, 0.995),
                (0.066, 1),
                (0.071, 0.805),
            ]
            for sign in (-1, 1):
                q = p + h * V([0.087 * sign, 0, 0.871])
                for x, z in [(0.176, 0.859), (0.189, 0.811), (0.193, 0.702), (0.176, 0.637)]:
                    a = p + h * V([x * sign, 0, z])
                    self.bar("Handles", q, a, 0.024 * h, c, CUT)
                    q = a
        else:
            shape = [
                (0.22, 0),
                (0.218, 0.064),
                (0.342, 0.175),
                (0.407, 0.507),
                (0.37, 0.71),
                (0.213, 0.87),
                (0.209, 0.943),
                (0.244, 0.948),
                (0.244, 1),
                (0.18, 0.994),
                (0.18, 0.8),
            ]
        self.profile("Ceramics", p, V(shape) * h, c, CUT, 22)
        self.ball(
            "Vessel interior",
            p + 0.806 * h * Z,
            [h * (0.076 if amphora else 0.19)] * 2 + [h * 0.021],
            INK,
            k=DARK,
        )

    def planks(self, p, w, h, n=8, k=WOOD, c=cedar, hinge=True):
        x, y, z = p
        for i in range(n):
            self.b(
                "Timber boards",
                [x + w * ((i + 0.5) / n - 0.5), y, z + h * 0.5],
                [w / n - 0.009, 0.066, h],
                c * self.r.uniform(0.61, 1.26),
                k,
            )
        if hinge:
            for level in [0.206, 0.784]:
                self.b(
                    "Straps",
                    [x, y - 0.047, z + h * level],
                    [w * 0.983, 0.05, min(0.113, h * 0.093)],
                    c * 0.781,
                    WOOD,
                )
                for i in [1, -1]:
                    self.ball(
                        "Studs",
                        [x + i * w * 0.397, y - 0.076, z + h * level],
                        [0.019, 0.019, 0.019],
                        BRASS,
                        9,
                        BRONZE,
                    )

    def opening(self, p, w, h, trim=0.14, top=True):
        x, y, z = p
        for sign in [-1, 1]:
            self.b("Jambs", [x + sign * (w + trim) * 0.5, y, z + h * 0.5], [trim, 0.285, h], MILK, CUT)
        if top:
            self.b("Lintel", [x, y, z + h + 0.088], [w + 2.44 * trim, 0.362, 0.176], WHITE, CUT)

    def barrel(self, name, centre, r, length, n=32, c=MILK, k=CUT):
        a, y = np.meshgrid(lin(0, pi, n), [-length / 2, length / 2])
        self.grid(name, k, xyz(r * cos(a), y, r * sin(a)) + centre, a * r, y, c)

    def portal(self, p, r, h, d, thick=0.32, c=MILK, k=CUT):
        x, y, z = p
        self.arch("Voussoir", [x, y, z + h], X, r, thick, d, c, k, 23)
        for i in [-1, 1]:
            self.b("Pier", [x + i * (r + thick * 0.5), y, z + h * 0.5], [thick, d, h], c, k)
            self.b(
                "Impost",
                [x + i * (r + thick * 0.5), y, z + h - 0.093],
                [thick + 0.155, d + 0.135, 0.188],
                c,
                CALCITE,
            )

    def column(self, p, h, r, c=WHITE, order=1, label="Order"):
        p = V(p)
        self.b(label, p + 0.161 * r * Z, [r * 2.88, r * 2.88, r * 0.323], c, CALCITE)
        self.profile(
            label,
            p,
            [
                (1.39 * r, 0.31 * r),
                (1.37 * r, 0.46 * r),
                (1.17 * r, 0.57 * r),
                (1.24 * r, 0.69 * r),
                (1.27 * r, 0.79 * r),
                (1.11 * r, 0.9 * r),
                (r, 1.18 * r),
                (0.991 * r, 0.36 * h),
                (0.831 * r, h - 1.66 * r),
                (0.91 * r, h - 1.53 * r),
                (0.824 * r, h - 1.44 * r),
                (0.876 * r, h - 1.27 * r),
                (1.27 * r, h - 0.612 * r),
                (1.33 * r, h - 0.528 * r),
            ],
            c,
            CALCITE,
            64 if order else 24,
            0.018 if order else 0,
        )
        self.b(label, p + (h - 0.261 * r) * Z, [2.654 * r] * 2 + [0.529 * r], c, CALCITE)
        if not order:
            return
        for j in range(10):
            angle = j * pi / 5
            axis = V([cos(angle), sin(angle), 0])
            b = np.cross(Z, axis)
            t, u = np.meshgrid(lin(-1, 1, 6), lin(0, 1, 7))
            x = (0.89 + 0.129 * u + 0.363 * u**3 + 0.04 * cos(10 * t)) * r
            y = 0.295 * r * t * (1 - 0.38 * u**4)
            z = h + r * (-1.53 + 1.064 * u - 0.217 * u**6 - 0.066 * t * t)
            self.grid(
                label,
                CALCITE,
                p + x[..., None] * axis + y[..., None] * b + z[..., None] * Z,
                r * t,
                r * u,
                c * 0.891,
            )
        if order == 2:
            for i in [-1, 1]:
                for j in [-1, 1]:
                    self.bar(
                        label,
                        p + r * V([1.137 * i, 1.27 * j, -0.64]) + Z * h,
                        p + r * V([1.137 * i, 1.377 * j, -0.64]) + Z * h,
                        0.268 * r,
                        c,
                        CALCITE,
                        16,
                    )

    def gable(self, p, w, d, rise, c=TERRA):
        x, y, z = p
        for sign in [-1, 1]:
            a = sign * np.arctan2(rise, w / 2)
            R = V([[cos(a), 0, -sin(a)], Y, [sin(a), 0, cos(a)]])
            self.b(
                "Tile roof",
                [x + sign * w / 4, y, z + rise * 0.5],
                [np.hypot(w * 0.5, rise) + 0.23, d + 0.24, 0.162],
                WHITE,
                TILE,
                R=R,
            )
            for end in [-1, 1]:
                self.b(
                    "Raking cornice",
                    [x + sign * w / 4, y + end * (d / 2 + 0.138), z + rise * 0.5 - 0.086],
                    [np.hypot(w * 0.5, rise) + 0.216, 0.25, 0.261],
                    c,
                    CALCITE,
                    R=R,
                )
                u, v = np.meshgrid([0.0, 0.999], [0.0, 0.999])
                self.grid(
                    "Tympanum",
                    LIME,
                    xyz(x + sign * w * 0.5 * u, y + end * d / 2, z + rise * (1 - u) * v),
                    u * w,
                    v * rise,
                    c * 0.742,
                )
        self.bar(
            "Ridge",
            [x, y - d / 2 - 0.162, z + rise + 0.056],
            [x, y + d / 2 + 0.162, z + rise + 0.056],
            0.126,
            TERRA,
            CUT,
            12,
        )


def tree(s):
    s.bar("Trunk", [0, 0, -0.12], [0.16, -0.09, 4.45], 0.223, cedar * 0.47, WOOD, 9, 0.123)
    r = s.r
    for j in range(13):
        angle = r.uniform(0, 2 * pi)
        reach = r.uniform(0.82, 2.83)
        end = V([reach * cos(angle), reach * sin(angle), 5.54 - 0.238 * reach + r.uniform(-0.36, 0.44)])
        s.bar("Bough", [0.141, -0.066, r.uniform(2.81, 3.8)], end, 0.076, cedar * 0.381, WOOD, 7, 0.022)
        for k in range(5):
            s.ball(
                "Canopy",
                end + r.uniform([-0.61, -0.59, -0.18], [0.695, 0.617, 0.273]),
                [0.797, 0.941, 0.431],
                PINE * r.uniform(0.37, 1.44),
                7,
                LEAF,
            )


def people(s, points):
    for j, p in enumerate(points):
        name = "Walker " + str(j % 7)
        if j < 7:
            passer(s, name, [TERRA, WHITE, PURPLE, TEAL, ochre, MILK, POMPEII][j] * 0.797, j)
        s.at(name, p, s.r.uniform(0, 2 * pi), s.r.uniform(0.919, 1.076))


def skyline(s, d):
    # Silhouette of unidentifiable tiled blocks and scattered pines behind a street.
    for i in range(-7, 8):
        x = 10.11 * i
        if abs(x) < 8:
            continue
        s.piece(
            "Outer blocks " + str(i % 3),
            lambda t: __import__("quarter").frontage(t, i % 6, 10.084, 3 + i % 3, False),
            [x, d - 0.419 * abs(i), -0.092],
            pi,
        )
    for i in range(24):
        x = s.r.uniform(-100.0, 100.0)
        s.piece("Fringe", tree, [x, d - 11.0 - s.r.uniform(0, 7), -0.34], i, s.r.uniform(1.391, 3.461))


def passer(s, name, c, idx):
    skin = V([0.594, 0.316, 0.178]) * [1.213, 0.92, 0.774, 1, 0.829, 1.08, 1.138][idx]
    # Feet and exposed shins under a short or full-length tunic.
    long = idx in (0, 2, 5, 6)
    for sign in (-1, 1):
        x = sign * 0.067 * sin(idx * 2)
        a = V([x, 0.088 * sign, 0.106])
        b = V([0.0, 0.117 * sign, 0.477])
        s.bar(name, a, b, 0.041, skin, FLAT, 9, 0.067)
        s.bar(name, b, [0, 0.096 * sign, 0.989], 0.069, skin, FLAT, 9, 0.086)
        s.ball(name, [x - 0.045, 0.093 * sign, 0.05], [0.127, 0.06, 0.05], cedar * 0.56, 9)
        for zz in [0.101, 0.172]:
            s.bar(name, a + [0, 0, zz - 0.113], a + [0, 0, zz - 0.09], 0.053, cedar * 0.71)
    waist = 0.899 + 0.049 * sin(idx)
    a, u = np.meshgrid(
        lin(0, 2 * pi, 36), V([0, 0.061, 0.131, 0.493, 0.548, 0.568, 0.63, 0.841, 0.93, 0.982, 1.0])
    )
    hem = 0.13 if long else 0.564
    height = hem + (1.429 - hem) * u
    r = (
        0.181
        + 0.046 * (u - 0.721) ** 2
        - 0.019 * u
        + 0.017 * sin(9 * a + 3 * u + idx) * cos(7 * u)
        + 0.011 * cos(7 * a + 2 * u)
    )
    drape = xyz(r * cos(a) * 0.857, r * sin(a) * (1 + 0.225 * u), height + 0.013 * sin(7 * a))
    s.grid(name, CLOTH, drape, a * 0.172, u, c * (0.8 + 0.137 * cos(6 * a - 1.4 * u))[..., None])
    s.band(name, [0, 0, 0], 0.198, waist, 0.053, cedar * 0.37, WOOD, 21)
    s.bar(name, [0, 0, 1.344], [0, 0, 1.529], 0.065, skin)
    s.ball(name, [-0.017, 0, 1.557], [0.103, 0.097, 0.136], skin, 12)
    s.ball(name, [-0.107, 0, 1.558], [0.028, 0.019, 0.03], skin, 8)
    s.ball(name, [-0.002, 0, 1.633], [0.109, 0.103, 0.069], cedar * 0.166, 11)
    s.ball(name, [0.039, 0, 1.572], [0.083, 0.101, 0.104], cedar * 0.171, 10)
    for side in [-1, 1]:
        s.ball(name, [-0.111, 0.037 * side, 1.58], [0.008, 0.015, 0.0058], INK, 7)
        elbow = V([-0.108, 0.228 * side, 1.051 + 0.052 * cos(idx * 3 + side)])
        palm = V([-0.244, 0.113 * side, 1.0 + 0.159 * cos(5 * idx + side)])
        s.bar(name, [0, 0.176 * side, 1.37], elbow, 0.084, c, CLOTH, 10, 0.072)
        s.bar(name, elbow, palm, 0.057, skin, FLAT, 9, 0.042)
        s.ball(name, palm, [0.054, 0.045, 0.073], skin, 8)
    if idx % 3 != 1:
        a, t = np.meshgrid(lin(-0.5, 0.5, 13), lin(0, 2 * pi, 30))
        p = xyz(
            0.216 * cos(t),
            0.213 * sin(t),
            1.236 + 0.167 * sin(t) + 0.234 * a + 0.018 * sin(24 * a + t) + 0.058 * cos(t),
        )
        s.grid(name, FLAX, p, a * 0.548, t * 0.121, MILK * 0.783 if idx % 2 else c * 0.574)
