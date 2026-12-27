"""Local +Y runs along the nave, dimensions in metres."""

from forms import *
import sys

sys.path.insert(0, str(ROOT / "src/tools"))
from buildings import Site, setting, opening
from stone import SURF
from landforms import World, ramp

TEAL = V([0.043, 0.188, 0.185])
POT = V([0.463, 0.141, 0.044])
MILK = V([0.871, 0.763, 0.529])
BRICK = V([0.609, 0.174, 0.079])
INK = V([0.054, 0.029, 0.022])
EARTH = V([0.725, 0.452, 0.238])
ROSE = V([0.489, 0.196, 0.121])
OLIVE = V([0.122, 0.17, 0.042])
keys = "arc column red white bank field cross cone gulf oasis tablet river".split()
region = [0, 0, 1, 1, 1, 2, 2, 3, 4, 4, 4, 5]
ja = [
    "石の三廊堂",
    "柱上の修行地",
    "赤煉瓦の修道院",
    "白石の修道院",
    "ナイルの岸",
    "アクスムの石柱",
    "十字形の岩窟教会",
    "円錐屋根の教会",
    "湾岸の東方教会",
    "高昌の土城",
    "長安の石碑",
    "ヌビアの壁画堂",
]
dates = [480, 455, 610, 530, 600, 350, 1220, 1100, 825, 750, 781, 850]


class Place(Model):
    def __init__(self, key, land=True):
        j = keys.index(key)
        seed = 931 + 13 * j
        super().__init__(seed)
        self.lights = []
        self.key = key
        self.region = region[j]
        self.age = dates[j]
        self.site = Site("church", seed, 0.335, 0.676, 2)
        setting(
            self.site,
            ["byzantium", "egypt", "galilee", "byzantium", "persia", "egypt"][self.region],
            self.age,
        )
        self.hue = [stone, MILK, EARTH, ROSE, EARTH, MILK][self.region]
        self.ink = {}
        self.nodes = {}
        self.world = World(
            ["carmel", "judean_desert", "alps", "alps", "sinai", "nile"][self.region]
            if key != "bank"
            else "nile",
            6,
            seed=seed,
        )
        if land:
            self.land()

    def terrain(self, x, y):
        r = np.hypot(x, y)
        k = self.key
        extent = {"white": 47, "red": 35, "gulf": 79, "oasis": 75, "arc": 29}.get(k, 24)
        f = self.world.h(np.asarray(x), np.asarray(y), False)
        f = (f - 11) * [0.88, 0.422, 1.18, 1.47, 0.679, 0.31][self.region]
        f = np.clip(f, -0.085 * r, 0.211 * r) + 0.017 * r
        w = [0.087, 0.051, 0.109, 0.143, 0.081, 0.021][self.region]
        if k in ["bank", "river"]:
            f *= 0.12
            w = 0.014
        f += (
            w
            * r
            * ramp(77, 225, r)
            * (
                0.651
                + 0.297 * cos(0.037 * y + 0.015 * x)
                + 0.23 * cos(0.037 * x - 0.049 * y)
                + 0.123 * sin(0.088 * x - y * 0.061)
            )
        )
        f = np.minimum(f, r * 0.228)
        z = -0.006 + ramp(extent, 176 + extent, r) * f
        if k == "cross":
            z += 12 * ramp(-0.105, 0.102, np.maximum(abs(x) - 11, abs(y) - 11.5))
        if k in ["bank", "gulf", "river"]:
            bank = {"river": 52, "gulf": 83, "bank": 8.8}[k] + 1.4 * cos(y * 0.169)
            z -= ramp(-1.62, 4.87, x - bank) * (9 + abs(f))
            if k != "gulf":
                z += (9 + abs(f)) * ramp(133, 153, x)
            else:
                z = np.minimum(z, 1.0 - ramp(74, 95, x) * 4)
        return z

    def land(self):
        a = np.unique(np.r_[np.arange(0, 18, 0.47), np.arange(18, 90, 1.97), np.geomspace(92, 2580, 67)])
        a = np.r_[-a[:0:-1], a]
        x, y = np.meshgrid(
            np.unique(np.r_[a, -11.14, -10.86, 10.86, 11.14]),
            np.unique(np.r_[a, -11.64, -11.36, 11.36, 11.64]),
        )
        z = self.terrain(x, y)
        r = np.hypot(x, y)
        k = self.key
        scale = [0.748, 0.96, 0.721, 0.716, 0.81, 0.90][self.region]
        shade = (
            scale
            + (1 - ramp(15, 64, r))
            * (
                0.126 * cos(0.21 * x + 0.14 * y) * sin(0.18 * x)
                - 0.092 * cos(x * 0.141 - y * 0.36)
                + 0.076 * sin(1.13 * x - y)
            )
            + 0.093 * cos(0.025 * x + 0.032 * y)
        )
        tint = [
            V([0.92, 0.94, 0.726]),
            V([1, 0.93, 0.823]),
            V([0.71, 0.676, 0.61]),
            V([0.81, 0.866, 0.616]),
            V([0.937, 0.847, 0.811]),
            V([1, 0.926, 0.757]),
        ][self.region]
        c = tint * shade[..., None]
        if k in ["arc", "field", "cone", "cross"]:
            c *= 1 + ramp(16, 84, r)[..., None] * [-0.51, -0.08, -0.54]
        if k in ["river", "bank"]:
            c *= 1 + ramp(-36, 6, x)[..., None] * [-0.47, 0.11, -0.57]
        self.grid("Terrain", 1 if k == "cross" else 2, xyz(x, y, z), x, y, c)
        if k in ["river", "bank", "gulf"]:
            a = np.r_[lin(0, 176, 157), 288, 516, 3300] if k == "gulf" else lin(0, 152, 142)
            x, y = np.meshgrid(a, np.r_[-3000, -192, lin(-109, 109, 136), 295, 3219])
            self.grid(
                "Water",
                15,
                xyz(x, y, -0.476 + 0.056 * cos(2 * x + y * 0.61) + 0.023 * sin(x * 4 + 2.01 * y)),
                x,
                y,
                [0.023, 0.117, 0.142],
            )
        for j in range(10):
            self.solid(
                "Chip" + str(j),
                LEDGE,
                [0.0, 0.0, 0.0],
                [1.0, 0.72, 0.617],
                0,
                self.hue * self.r.uniform(0.55, 1.0),
                0.46,
                0.15,
                2,
            )
        for j in range(430):
            a = self.r.uniform(-pi, pi)
            d = self.r.uniform(20, 84)
            x = d * cos(a)
            y = d * sin(a)
            z = float(self.terrain(np.array([x]), np.array([y]))[0])
            if k == "gulf" or k == "oasis" or abs(x) < 12 or abs(y) < 9:
                continue
            self.at("Chip" + str(j % 10), [x, y, z - 0.024], a, self.r.uniform(0.065, 1.035))
        if k in ["gulf", "oasis"]:
            for j in range(10):
                self.at("Chip" + str(j), [59.0, j * 2.0, -0.02], j, 0.153)

    def import_parts(self, label, c, k=CUT):
        for p in self.site.parts:
            v = p.p
            n = unit(p.n)
            hue = c if p.mat != "cedar" else cedar
            color = np.broadcast_to(hue * p.tint, v.shape)
            # A continuous planar coordinate for each axis-aligned face.
            uv = xyz(v[:, 0] + 0.786 * v[:, 1], v[:, 2] - 0.837 * v[:, 1]) / (1.7 if k == CUT else 2.1)
            f = p.f
            a, b, d = v[f].transpose(1, 0, 2)
            f = f[np.linalg.norm(np.cross(b - a, d - a), axis=1) > 1.0e-10]
            if not len(f):
                continue
            keep, f = np.unique(f, return_inverse=True)
            self.add(label, k, (np.column_stack((v, n, uv, color))[keep], f.reshape(-1, 3)))
        self.site.parts.clear()

    def wall(self, label, lo, hi, axis, z, h, d, c, holes=(), side=False, course=0.45, show=True):
        # Builder creates the load-bearing core, lintels, sills and real openings.
        s = self.site
        s.wall(lo, hi, axis, z, h, holes, side, d=d, mat="stone", finish=None, role=label)
        self.import_parts(label, c * 0.813)
        if not show or self.key == "cross":
            return
        # A shallow course facing. Split it at every boundary of an opening.
        cuts = np.unique([*lin(0, h, max(1, round(h / course))), *[v for p in holes for v in p[2:]]])
        for bottom, top in zip(cuts, cuts[1:]):
            if top - bottom < 0.032:
                continue
            intervals = [(lo, hi)]
            for at, w, low, up in holes:
                if (bottom + top) / 2 > low and (bottom + top) / 2 < up:
                    intervals = [
                        (l, r)
                        for a, b in intervals
                        for l, r in [(a, min(at - w * 0.5, b)), (max(a, at + w * 0.5), b)]
                        if r - l > 0.05
                    ]
            for a, b in intervals:
                num = max(1, round((b - a) / (course * 2.62)))
                knots = lin(a, b, num)
                knots[1:-1] += self.r.uniform(-1, 1, num - 1) * (b - a) * 0.31 / num
                for l, r in zip(knots, knots[1:]):
                    p = [(l + r) / 2, axis, z + 0.5 * (top + bottom)]
                    size = [r - l - 0.013, d + self.r.uniform(0.018, 0.044), top - bottom - 0.018]
                    if side:
                        p[:2] = p[1::-1]
                        size[:2] = size[1::-1]
                    if size[0] > 0.002 and size[1] > 0.002:
                        self.brick(label + " facing", p, size, c * self.r.uniform(0.783, 1.052), CUT)

    def column(self, p, h, r, c=stone):
        self.site.lod = 1
        self.site.column(*p, h, r)
        self.site.lod = 2
        self.import_parts("Column", c)

    def archway(self, p, r, w, d, c, side=False):
        self.site.lod = 1
        self.site.arch(*p, r, w, d, count=17, along=side)
        self.site.lod = 2
        self.import_parts("Wedge", c)

    def base(self, name, w, d, z=0, x=0, y=0):
        self.brick(name, [x, y, z - 0.098], [w, d, 0.196], self.hue * 0.808, CUT)

    def flame(self, p, high=1.244):
        x, y, z = p
        if high:
            self.profile(
                "Stand",
                p,
                [
                    (0.16, 0),
                    (0.147, 0.05),
                    (0.058, 0.122),
                    (0.034, high - 0.105),
                    (0.117, high - 0.034),
                    (0.143, high),
                ],
                cedar,
                WOOD,
            )
            self.brick("Plate", [x, y, z + high], [0.256, 0.228, 0.027], cedar, WOOD)
        self.profile(
            "Lamp",
            [x, y, z + high + 0.013],
            [(0.018, 0), (0.098, 0.023), (0.107, 0.068), (0.072, 0.084), (0.023, 0.091)],
            POT,
            CLAY,
            14,
        )
        p = V([x + 0.094, y, z + high + 0.086])
        self.ball("Spout", p, [0.064, 0.032, 0.026], POT, n=12, k=CLAY)
        self.ball("Flame", p + [0.037, 0, 0.059], [0.016, 0.012, 0.052], ochre, n=10, k=WICK)
        self.lights.append((p + [0.037, 0, 0.062]).tolist())

    def palms(self, points):
        if not points:
            return
        name = "Date palm"
        for j in range(16):
            self.bar(
                name,
                [0.072 * sin(0.17 * j), 0, j * 0.414],
                [0.072 * sin(0.17 * j + 0.17), 0, (j + 1) * 0.414],
                0.209,
                cedar * (0.74 + 0.18 * cos(j)),
                WOOD,
                9,
                0.167,
            )
        for j in range(22):
            a = j * 2.4
            u = V([cos(a), sin(a), 0])
            v = np.cross(Z, u)
            t = lin(0, 1, 12)
            p = (
                6.57 * Z
                + t[:, None] * u * (2.68 - 0.069 * j)
                + (t * (1.805 + 0.119 * j) - t * t * 3.125)[:, None] * Z
            )
            for l, r in zip(p, p[1:]):
                self.bar(name, l, r, 0.033, OLIVE, LEAF, 4)
            for i in range(1, 12):
                w = 0.37 * sin(i / 12 * pi) ** 0.54
                for side in [-1, 1]:
                    q = p[i]
                    end = q + v * w * side + 0.32 * u - 0.18 * Z
                    m, n = np.meshgrid([-0.064, 0.064], [0.0, 1.0])
                    self.grid(
                        name,
                        LEAF,
                        q + (end - q) * n[..., None] + u * (m * (1.01 - n))[..., None],
                        m,
                        n,
                        OLIVE * self.r.uniform(0.67, 1.327),
                    )
        for i, p in enumerate(points):
            self.at(name, p, i * 1.49, self.r.uniform(0.83, 1.462))


def line(s, name, points, r, c, k=FLAT):
    for a, b in zip(points, points[1:]):
        s.bar(name, a, b, r, c, k, 7)


def truss(s, x, y, z, width, length, rise, c=roof):
    # Paired sloping rafters and roof planes with a full ridge.
    for side in [-1, 1]:
        a = np.arctan(2 * rise / width)
        u = V([cos(a), 0, -side * sin(a)])
        p = V([x + side * width * 0.25, y, z + rise / 2])
        span = np.hypot(width * 0.5, rise)
        s.brick(
            "Pitched roof", p, [span + 0.21, length + 0.32, 0.185], c, CLAY, axes=V([u, Y, np.cross(u, Y)])
        )
        for ay in lin(-length * 0.5, length * 0.5, max(3, int(length / 1.36))):
            q = p + ay * Y
            s.brick(
                "Rafter",
                q - 0.187 * Z,
                [span + 0.18, 0.137, 0.225],
                cedar,
                WOOD,
                axes=V([u, Y, np.cross(u, Y)]),
            )
            s.brick(
                "Tile roll",
                q + 0.103 * Z,
                [span + 0.18, 0.074, 0.061],
                c * 0.79,
                CLAY,
                axes=V([u, Y, np.cross(u, Y)]),
            )
    s.bar(
        "Ridge cap",
        [x, y - length * 0.5 - 0.176, z + rise],
        [x, y + length * 0.5 + 0.176, z + rise],
        0.156,
        c * 0.69,
        CLAY,
        11,
    )
    for sign in [-1, 1]:
        j, t = np.meshgrid(lin(-1, 1, 24), [0, 1])
        s.grid(
            "Pediment",
            CUT,
            xyz(x + j * width * 0.5, y + sign * (length / 2 - 0.03), z + t * (1.001 - abs(j)) * rise),
            j * width * 0.5,
            t * rise,
            s.hue * 0.832,
        )


def apse(s, x, y, z, r, h, c):
    for i in range(18):
        t = (i + 0.5) * pi / 18
        s.brick(
            "Apse",
            [x + r * cos(t), y + r * sin(t), z + h / 2],
            [r * pi / 18 + 0.043, 0.344, h],
            c * s.r.uniform(0.82, 1.055),
            CUT,
            t + pi / 2,
        )
    a, b = np.meshgrid(lin(0, pi, 52), lin(0.00001, pi * 0.499, 23))
    s.grid(
        "Half dome",
        CUT,
        xyz(x + r * cos(a) * cos(b), y + r * sin(a) * cos(b), z + h + r * sin(b)),
        r * a,
        r * b,
        c,
    )
    s.grid(
        "Recess",
        CUT,
        xyz(x + (r + 0.11) * cos(a) * b / 1.58, y + (r + 0.11) * sin(a) * b / 1.58, z - 0.001),
        a * r,
        b * r,
        c,
    )
