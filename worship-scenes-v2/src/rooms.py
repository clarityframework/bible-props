"""Rooms are open at the camera side. Origin on the walking surface."""

from people import *
import csv

with (ROOT / "catalog.psv").open() as stream:
    CATALOG = {d["key"]: d for d in csv.DictReader(stream, delimiter="|")}
SAGE = V([0.149, 0.226, 0.154])
BLUE = V([0.038, 0.103, 0.152])
GLASS = V([0.361, 0.642, 0.633])
MONKS = {"cloister", "office", "refectory"}
OUTDOOR = {"stream", "cemetery", "cloister", "porch"}
HOMES = {"supper", "homecup", "gather", "family", "feast", "basin"}
MOURN = {"niche", "linen", "cloister", "cemetery"}
EVENING = {"supper", "gather", "office", "niche", "basin", "prayer"}


class Stage(Model):
    def __init__(self, key):
        self.key = key
        self.meta = CATALOG[key]
        self.era = self.meta["world"]
        self.number = list(CATALOG).index(key)
        super().__init__(5674 + self.number)
        self.lamps = []
        self.actors = []
        self.seats = []
        self.mode = 3 if key in EVENING else 1

    def candle(self, x, y, z, h=0.243, old=False):
        o = V([x, y, z])
        if old:
            h = 0.092
            self.ball("Oil bowl", o + [0, 0, 0.047], [0.116, 0.088, 0.046], roof, 12, CLAY)
            self.profile(
                "Oil bowl", o, [(0.066, 0.073), (0.069, 0.084), (0.052, 0.09), (0.003, 0.083)], cedar, CLAY
            )
            self.bar("Wick", o + Z * 0.085, o + Z * 0.109, 0.009, void)
        else:
            self.profile(
                "Candle holder",
                o,
                [(0.083, 0), (0.081, 0.027), (0.037, 0.04), (0.031, 0.076), (0.059, 0.087)],
                gold * 0.69,
                GOLD,
            )
            self.bar("Wax", o + Z * 0.065, o + Z * h, 0.034, WHITE, FLAT, 14)
            self.ball("Wax", o + Z * h, [0.034, 0.034, 0.007], WHITE)
        self.ball("Flame", o + Z * (h + 0.043), [0.017, 0.013, 0.039], gold, 10, WICK)
        self.lamps.append([x, y, z + h + 0.072])

    def cross(self, x, y, z, h, c=cedar):
        self.brick("Cross", [x, y, z], [0.074 * h, 0.055 * h, h], c, WOOD)
        self.brick("Cross", [x, y - 0.009, z + h * 0.18], [0.62 * h, 0.054 * h, 0.069 * h], c, WOOD)

    def column(self, x, y, h, r=0.18, base=0, tone=stone):
        self.profile(
            "Columns",
            [x, y, base],
            [
                (r * 1.4, 0),
                (r * 1.4, 0.19),
                (r * 1.18, 0.235),
                (r * 1.18, 0.31),
                (r, 0.344),
                (0.841 * r, h - 0.41),
                (r * 1.197, h - 0.34),
                (r * 1.031, h - 0.254),
                (r * 1.5, h - 0.088),
                (r * 1.5, h),
            ],
            tone,
            FLAT,
            16,
        )
        self.band("Capital", [x, y, base], r * 1.186, h - 0.349, 0.063, gold * 0.57, BRONZE, 16)

    def flowers(self, o, r=0.255):
        for i in range(21 if r > 0.15 else 11):
            a = i * 2.4
            d = r * np.sqrt((i + 0.25) / (21 if r > 0.15 else 11))
            p = V(o) + [d * cos(a), d * sin(a), 0.166 - 0.146 * (d / r) ** 2]
            c = [WHITE, stone, red, SAGE, marble][i % 5]
            self.bar("Leaf", o, p, 0.027, verd)
            self.ball("Flowers", p, [0.034, 0.042, 0.043], SAGE, 7)
            for j in range(5):
                ang = 2 * pi * (j / 5 + i * 0.211)
                self.ball(
                    "Petals",
                    p + [0.027 * cos(ang), 0.028 * sin(ang), 0.034 + 0.011 * sin(ang * 3)],
                    [0.023, 0.024, 0.021],
                    c,
                    6,
                )
            self.ball("Heart", p + Z * 0.048, [0.013, 0.013, 0.011], ochre, 6)

    def paving(self):
        # A full bed supports every joint, without a gap below the feet.
        self.brick("Floor", [0, -2.12, -0.167], [10.9, 12.96, 0.328], stone * 0.43, FLAT)
        if self.key in {"stream", "cemetery", "cloister"}:
            self.brick(
                "Floor",
                [0, -2, -0.051],
                [56, 32, 0.102],
                SAGE * 1.92 if self.key != "stream" else stone,
                SOIL,
            )
        elif self.era == "modern" or self.key in ["plain", "prayer", "pulpit", "refectory"]:
            for i in range(55):
                col = V([0.372, 0.22, 0.113]) * self.r.uniform(0.751, 1.11)
                self.brick("Boards", [(i - 27) * 0.2, -2, -0.041], [0.198, 12.61, 0.082], col, WOOD)
        else:
            for i in range(16):
                for j in range(11):
                    tone = self.mat()
                    if self.key in ["octagon", "altar", "office", "porch"]:
                        tone = marble * 0.8 if (i + j) % 2 else V([0.289, 0.266, 0.216])
                    self.brick("Floor", [j - 5, 3.84 - i * 0.803, -0.059], [0.994, 0.797, 0.118], tone, CUT)

    def outside(self):
        for i in range(33):
            x = self.r.uniform(-23, 23)
            y = self.r.uniform(7.2, 18)
            h = self.r.uniform(3.1, 7.1)
            self.bar("Bark", [x, y, -0.2], [x, y, h * 0.65], 0.109, cedar, WOOD, 7, 0.062)
            self.ball(
                "Tree",
                [x, y, h * 0.58],
                [0.22, 0.29, h * 0.486],
                verd * self.r.uniform(0.354, 0.738),
                9,
                LEAF,
            )
            for j in range(5):
                q = V([x, y, h * 0.622]) + self.r.uniform([-0.81, -0.96, -0.29], [0.82, 0.81, 1])
                self.bar("Bough", [x, y, h * 0.28], q, 0.076, cedar, WOOD, 7, 0.02)
                self.ball(
                    "Leaves",
                    q,
                    self.r.uniform([0.53, 0.521, 0.5], [1.116, 1.27, 1.21]),
                    verd * self.r.uniform(0.445, 1.29),
                    11,
                    LEAF,
                )
            self.ball(
                "Distant hill",
                [x, 27, -4.1],
                [13, 9, self.r.uniform(4.9, 9.6)],
                SAGE * self.r.uniform(0.68, 1.37),
                14,
            )
        for i in range(723):
            x = self.r.uniform(-15, 15)
            y = self.r.uniform(4.29, 8.64)
            self.ball(
                "Understory",
                [x, y, self.r.uniform(0, 0.567)],
                [0.316, 0.415, 0.382],
                verd * self.r.uniform(0.31, 1.49),
                7,
                LEAF,
            )
        for i in range(140):
            x = self.r.uniform(-11, 11)
            y = self.r.uniform(3.1, 6.0)
            self.ball(
                "Grasses",
                [x, y, 0.084],
                self.r.uniform([0.044, 0.09, 0.13], [0.31, 0.29, 0.26]),
                verd * self.r.uniform(0.5, 1.45),
                7,
                LEAF,
            )

    def apse(self):
        k = self.key
        if k == "porch":
            for u in (-1, 1):
                self.brick("Narthex pier", [3.297 * u, 1.984, 2.5], [3.217, 0.88, 5.01], stone, CUT)
                self.brick("Church door", [0.789 * u, 2.165, 1.66], [1.576, 0.161, 3.313], cedar * 0.55, WOOD)
                for i in range(5):
                    self.brick(
                        "Iron bands",
                        [0.783 * u, 2.056, 0.326 + i * 0.651],
                        [1.561, 0.09, 0.061],
                        void,
                        BRONZE,
                    )
                for j in range(3):
                    self.column((1.728 + 0.273 * j) * u, 1.788 - 0.135 * j, 3.212, 0.143)
            for j in range(3):
                self.arch(
                    "Archivolt",
                    [0, 1.61 - 0.135 * j, 3.216],
                    X,
                    1.623 + 0.271 * j,
                    0.262,
                    0.61,
                    marble,
                    CUT,
                    25,
                )
            self.ball("Tympanum", [0, 2.08, 3.296], [1.826, 0.15, 1.72], BLUE)
            self.cross(0, 1.844, 4.01, 1.0, gold)
        if k in (
            "plain",
            "prayer",
            "pulpit",
            "pews",
            "todaycup",
            "font",
            "vows",
            "altar",
            "office",
            "octagon",
        ):
            if k not in ("plain", "pulpit", "prayer"):
                self.brick(
                    "Hanging",
                    [0, 3.134, 2.668],
                    [2.237, 0.118, 4.732],
                    BLUE if self.era == "modern" else red,
                    FLAX,
                )
                for u in (-1, 1):
                    self.brick("Braid", [u * 1.034, 3.05, 2.652], [0.047, 0.07, 4.728], gold, GOLD)
                self.cross(0, 2.979, 3.14, 2.012, marble if self.era == "modern" else gold)
            else:
                for j in range(-2, 3):
                    self.brick("High pane", [j * 0.429, 3.176, 3.27], [0.381, 0.092, 2.764], GLASS)
                    self.brick("Mullion", [j * 0.429 - 0.203, 3.078, 3.27], [0.048, 0.16, 2.84], cedar, WOOD)
            for u in (-1, 1):
                x = 3.015 * u
                self.column(x - 1.141, 2.845, 3.712)
                self.column(x + 1.141, 2.845, 3.712)
                self.arch("Tracery", [x, 2.845, 3.712], X, 1.01, 0.286, 0.53, self.mat(1), FLAT, 24)
                for row in range(7):
                    for j in range(-2, 3):
                        c = (
                            GLASS
                            if k in ("prayer", "plain", "pulpit")
                            else [GLASS, ochre, red, BLUE][(row + abs(j)) % 4]
                        )
                        self.brick(
                            "Light well", [x + 0.363 * j, 3.128, 1.367 + 0.386 * row], [0.338, 0.089, 0.36], c
                        )
                self.brick("Sill", [x, 2.96, 1.112], [2.24, 0.392, 0.171], marble)
        if k in ("basin", "octagon", "niche", "linen"):
            for j in range(-6, 7):
                h = 1.0 + abs(j) * 0.236
                if k in ("niche", "linen"):
                    for q in range(5):
                        self.brick(
                            "Rock",
                            [(j + 0.23 * (q % 2)) * 0.827, 3.312, q * 0.8 + 0.396],
                            [0.824, 0.613, 0.789],
                            self.mat() * 0.776,
                            LEDGE,
                        )
                else:
                    self.brick(
                        "Fresco",
                        [j * 0.76, 3.07, 2.637],
                        [0.753, 0.119, 2.294],
                        BLUE if k == "octagon" else roof,
                    )
                    for u in (-1, 1):
                        self.bar(
                            "Painted vine",
                            [j * 0.76, 2.997, 1.89],
                            [j * 0.76 + 0.307 * u, 2.997, 2.916],
                            0.018,
                            stone,
                        )
                        for r in range(5):
                            self.ball(
                                "Painted olives",
                                [j * 0.76 + 0.061 * u * r, 2.991, 2.112 + r * 0.199],
                                [0.094, 0.012, 0.063],
                                SAGE * 1.84,
                                8,
                            )

    def make_room(self):
        k = self.key
        self.paving()
        if k in OUTDOOR:
            self.outside()
        if k == "stream":
            self.brick("Stream", [0, 0.83, 0.118], [26, 3.482, 0.238], [0.092, 0.251, 0.203], 15)
            for i in range(78):
                x = self.r.uniform(-7, 7)
                y = self.r.uniform(2.18, 2.95)
                self.ball(
                    "Bank stones",
                    [x, y, 0.116],
                    [0.338, 0.278, self.r.uniform(0.16, 0.448)],
                    self.mat(),
                    8,
                    LEDGE,
                )
            return
        if k == "cemetery":
            for j in range(11):
                x = (j - 5) * 1.036
                self.brick("Gravestones", [x, 2.836, 0.426], [0.691, 0.185, 0.845], self.mat(1), CUT)
                self.ball("Gravestones", [x, 2.836, 0.845], [0.343, 0.093, 0.227], stone, 14)
                if j % 2:
                    self.flowers([x, 2.467, 0.062], 0.16)
            return
        if k == "cloister":
            for j in range(-3, 4):
                self.column(j * 2.24, 2.817, 2.719)
                self.arch(
                    "Ambulatory", [1.12 + j * 2.24, 2.817, 2.719], X, 1.02, 0.234, 0.567, stone, CUT, 17
                )
            self.brick("Cloister roof", [0, 4.26, 4.114], [16, 3.67, 0.392], roof)
            for u in [-1, 1]:
                self.cross(u * 2.81, 1.926, 0.606, 1.17, stone)
            return
        if k == "octagon":
            self.brick("Floor", [0, 4.617, -0.086], [10.153, 2.314, 0.17], marble, CUT)
            for i in range(5):
                a = i * pi / 4
                e = V([cos(a), sin(a), 0])
                self.brick("Octagonal wall", e * 5.472 + Z * 2.75, [0.3, 4.551, 5.5], stone, FLAT, a)
                self.brick("Lower frieze", e * 5.309 + Z * 0.631, [0.042, 4.435, 1.227], red * 0.63, FLAT, a)
                for j in range(7):
                    q = e * 5.238 + V([-sin(a), cos(a), 0]) * (j - 3) * 0.578
                    self.brick("High mosaic", q + Z * 3.101, [0.034, 0.565, 3.587], BLUE, FLAT, a)
                    self.brick("Gold leaf", q + Z * 2.262 - e * 0.021, [0.01, 0.548, 0.064], gold, GOLD, a)
                    if (j + i) % 2:
                        self.brick(
                            "High pane", q + Z * 3.489 - e * 0.024, [0.02, 0.347, 1.823], GLASS, FLAT, a
                        )
            self.cross(0, 5.111, 3.42, 2.081, gold)
            for u in (-1, 1):
                self.brick("Outer wall", [u * 5.442, -3.227, 2.744], [0.298, 6.814, 5.49], stone)
                self.candle(2.599 * u, 1.6, 0, 0.975)
            for i in range(8):
                a = pi / 8 + i * pi / 4
                q = 4.71 * V([cos(a), sin(a), 0])
                self.column(*q[:2], 4.77, 0.185, tone=red * 0.59)
            self.profile(
                "Cornice",
                [0, 0, 0],
                [(4.962, 4.76), (4.98, 5.14), (4.498, 5.14), (4.451, 4.76), (4.962, 4.76)],
                stone,
                FLAT,
                8,
                offset=pi / 8,
            )
            self.profile(
                "Dome",
                [0, 0, 0],
                [(4.908, 5.14), (4.675, 5.615), (3.75, 6.4), (1.35, 7.31)],
                BLUE,
                FLAT,
                8,
                offset=pi / 8,
            )
            return
        home = k in HOMES or k == "roll"
        h = 3.74 if home else 5.572
        light = marble * 0.846 if self.era == "modern" else stone
        if k in ("niche", "linen"):
            light = V([0.376, 0.234, 0.126])
        self.brick(
            "North wall",
            [0, 3.493, h / 2],
            [10.652, 0.421, h],
            light,
            LEDGE if k in ("linen", "niche") else FLAT,
        )
        for sign in [-1, 1]:
            x = 5.21 * sign
            self.brick("Side wall", [x, -2.379, 0.547], [0.371, 11.981, 1.094], light, CUT)
            for i in range(5):
                y = 2.786 - 2.75 * i
                self.brick("Window pier", [x, y, (1.09 + h) * 0.5], [0.4, 1.355, h - 1.09], light)
                self.brick("Window head", [x, y - 1.22, h - 0.328], [0.471, 2.781, 0.656], light)
                if k not in ("niche", "linen"):
                    self.column(sign * 4.739, y, h - 0.15, 0.151, tone=cedar if home else stone)
                else:
                    self.brick("Rough rock", [x, y - 1.22, h * 0.5], [0.45, 2.79, h], light, LEDGE)
            if k in HOMES or k == "roll":
                x = 3.116 * sign
                self.brick("Shutter", [x, 3.22, 2.147], [1.231, 0.145, 1.487], void * 0.879)
                for j in range(-3, 4):
                    self.brick("Lattice", [x + 0.186 * j, 3.124, 2.149], [0.044, 0.077, 1.575], cedar, WOOD)
                for j in range(3):
                    self.brick(
                        "Window frame", [x, 3.102, 1.363 + j * 0.777], [1.536, 0.148, 0.088], cedar, WOOD
                    )
                for j in range(9):
                    self.brick(
                        "Lower dado",
                        [(j + 0.5) * 0.552 * sign, 3.171, 0.516],
                        [0.551, 0.138, 0.979],
                        roof * 0.537 if self.era != "modern" else SAGE,
                    )
        if home or k in ["refectory", "niche", "office", "plain", "prayer", "pulpit", "linen"]:
            for j in range(8):
                self.brick("Beams", [0, 2.984 - j * 1.549, h - 0.051], [10.437, 0.256, 0.284], cedar, WOOD)
            self.brick(
                "Ceiling", [0, -2.411, h + 0.163], [10.44, 11.815, 0.19], cedar if home else stone * 0.761
            )
        self.apse()
        for x in (-2.64, 2.64):
            self.brick("Wall shelf", [x, 2.73, 1.193], [0.841, 1.078, 0.134], cedar, WOOD)
            self.candle(x, 2.578, 1.26, 0.36, home and self.era != "modern" or k in ("linen", "niche"))
