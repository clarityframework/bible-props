"""Placement script. Every cast has a small group and an optional back row."""

from rooms import *


class Assembly(Stage):
    def person(
        self,
        x,
        y,
        deg,
        role="会衆",
        group="man",
        style="guest",
        pose="stand",
        act="fold",
        z=0.0,
        scale=None,
        chair=True,
    ):
        i = len(self.actors) + 1
        if group == "child":
            style = "child"
        if scale is None:
            scale = (
                1.0
                if pose in ("sit", "recline")
                else (
                    0.728
                    if group == "child"
                    else 0.967
                    if group == "woman"
                    else 0.984 + 0.022 * sin(2.542 * i)
                )
            )
        code = f"P{i:02d}"
        row = dict(
            id=code,
            role=role,
            group=group,
            style=style,
            pose=pose,
            action=act,
            base=[x, y, z],
            yaw_deg=deg,
            tone=(i * 7 + self.number * 3) % 29,
            scale=float(scale),
        )
        self.actors.append(row)
        if pose == "sit" and chair:
            hy = 0.44 * scale
            C = V([x, y, z])
            A = yaw(np.radians(deg))

            def piece(local, dim, c):
                self.brick(f"S{i:02d}", C + V(local) @ A * scale, V(dim) * scale, c, WOOD, np.radians(deg))

            piece([0, 0, 0.403], [0.414, 0.612, 0.074], cedar)
            for u in [-1, 1]:
                for v in [-1, 1]:
                    piece([u * 0.148, v * 0.254, 0.183], [0.071, 0.065, 0.366], cedar * 0.61)
                piece([0, u * 0.254, 0.214], [0.33, 0.054, 0.06], cedar * 0.91)
            self.seats.append(dict(person=code, point=[x, y, z + hy, deg], foot_level=z))

    def leader(self, x, y, deg, act="prayer", style=None, z=0.0, role="司式者", group="man"):
        style = style or (
            "monk"
            if self.key in MONKS
            else "minister"
            if self.key in ["pulpit", "prayer", "plain"]
            else "guest"
            if self.era == "bible"
            else "priest"
        )
        self.person(x, y, deg, role, group, style, act=act, z=z)

    def witness(self, x, y, deg, i, pose="stand"):
        if self.key in MONKS:
            self.person(x, y, deg, "共同体の一員", "man", "monk", pose, "prayer" if pose != "sit" else "fold")
        else:
            group = ("woman", "man", "woman", "child", "man", "woman")[i % 6]
            if self.key == "supper":
                group = "man"
            self.person(
                x,
                y,
                deg,
                "子ども" if group == "child" else "参列者",
                group,
                pose=pose,
                act="prayer" if i % 3 and self.key not in ("supper", "family", "roll", "feast") else "fold",
                scale=0.762 if group == "child" else None,
            )

    def fill(self, n, pose="stand", start=-2.08):
        assert len(self.actors) <= n <= 20
        self.regular = n
        # A clear aisle and offsets between the sight lines of successive rows.
        for i in range(20 - len(self.actors)):
            row = i // 6
            col = i % 6
            x = (1 if col % 2 else -1) * ([2.21, 3.246, 1.168][col // 2] + 0.121 * (row % 2))
            y = start - 1.451 * row - (0.064 if col % 2 else 0)
            self.witness(x, y, np.degrees(atan2(0.13 - y, -x)) if pose == "stand" else 90, i, pose)
        for j, row in enumerate(self.actors):
            row["default"] = j < n
            outfit(self, row, self.era)

    def bowl(self, x, y, z, r=0.146, c=roof):
        a = V([x, y, z])
        self.profile(
            "Serving bowl",
            a,
            [
                (0.043, 0),
                (0.074, 0.027),
                (r, 0.087),
                (r, 0.098),
                (r - 0.01, 0.103),
                (0.079, 0.046),
                (0.002, 0.043),
            ],
            c,
            CLAY,
            20,
        )

    def jar(self, x, y, z, a=0.366):
        self.profile(
            "Vessel",
            [x, y, z],
            [
                (a * 0.16, 0),
                (a * 0.31, a * 0.24),
                (a * 0.321, a * 0.51),
                (a * 0.162, a * 0.76),
                (a * 0.13, a * 0.93),
                (a * 0.175, a * 0.96),
                (a * 0.17, a),
                (0.127 * a, a),
                (0.107 * a, a * 0.78),
            ],
            roof,
            CLAY,
            18,
        )
        self.band("Vessel stripe", [x, y, z], a * 0.323, 0.429 * a, 0.04 * a, cedar, CLAY, 18)

    def bread(self, x, y, z, wafer=False):
        self.profile(
            "Paten",
            [x, y, z],
            [(0.002, 0.004), (0.201, 0.005), (0.217, 0.021), (0.208, 0.027), (0.176, 0.015), (0.002, 0.015)],
            gold if wafer else roof,
            GOLD if wafer else CLAY,
            26,
        )
        if wafer:
            for i in range(4):
                self.profile(
                    "Wafer",
                    [x, y, z + 0.016 + i * 0.005],
                    [(0.089, 0), (0.089, 0.0049), (0.001, 0.005)],
                    WHITE,
                    FLAT,
                    26,
                )
        else:
            for j in range(2):
                q = V([x + (j - 0.5) * 0.166, y, z + 0.056])
                self.ball("Bread", q, [0.098, 0.149, 0.051], V([0.69, 0.348, 0.091]), 15, CLAY)
                for i in (-1, 0, 1):
                    self.ball(
                        "Score", q + [0, i * 0.054, 0.045 - 0.005 * abs(i)], [0.065, 0.01, 0.007], stone, 9
                    )

    def cup(self, x, y, z, simple=False):
        mat = CLAY if simple else GOLD
        a = V([x, y, z])
        self.profile(
            "Cup",
            a,
            [
                (0.068, 0),
                (0.079, 0.011),
                (0.04, 0.026),
                (0.021, 0.04),
                (0.02, 0.101),
                (0.061, 0.133),
                (0.094, 0.191),
                (0.101, 0.258),
                (0.094, 0.264),
                (0.089, 0.258),
                (0.079, 0.199),
                (0.003, 0.142),
            ]
            if not simple
            else [
                (0.051, 0),
                (0.055, 0.01),
                (0.083, 0.138),
                (0.074, 0.142),
                (0.068, 0.137),
                (0.045, 0.032),
                (0.001, 0.032),
            ],
            roof if simple else gold,
            mat,
            24,
        )
        self.ball(
            "Wine",
            a + [0, 0, 0.109 if simple else 0.219],
            [0.071 if simple else 0.087] * 2 + [0.003],
            red * 0.26,
            20,
        )

    def codex(self, x, y, z, scale=1.0):
        # Broken ruled lines distinguish an open spread from a plate. No quoted text.
        for sign in (-1, 1):

            def tile(p, dim, col, k=FLAT):
                self.brick("Open codex", V([x, y, z]) + V(p) * scale, V(dim) * scale, col, k)

            tile([sign * 0.154, 0, 0.016], [0.307, 0.416, 0.028], red * 0.41, WOOD)
            tile([sign * 0.149, 0, 0.048], [0.288, 0.395, 0.048], WHITE)
            for r in range(14):
                b = 0.144 - r * 0.022
                for j in range(4):
                    w = self.r.uniform(0.029, 0.049)
                    tile([sign * (0.064 + 0.052 * j), b, 0.0726], [w, 0.0043, 0.001], red if r == 0 else void)
            tile([sign * 0.014, -0.116, 0.075], [0.012, 0.251, 0.004], red, CLOTH)

    def table(self, x, y, w, d, h=0.81, linen=False, altar=False):
        c = marble if altar else cedar
        k = CUT if altar else WOOD
        self.brick("Altar" if altar else "Table top", [x, y, h - 0.056], [w, d, 0.112], c, k)
        for u in [-1, 1]:
            if altar:
                self.brick(
                    "Altar support",
                    [x + u * w * 0.35, y, (h - 0.115) * 0.5],
                    [0.28, d * 0.89, h - 0.114],
                    stone,
                    CUT,
                )
            else:
                for v in (-1, 1):
                    self.brick(
                        "Table leg",
                        [x + u * (w / 2 - 0.116), y + v * (d / 2 - 0.115), (h - 0.11) / 2],
                        [0.094, 0.099, h - 0.11],
                        cedar * 0.586,
                        WOOD,
                    )
        if linen:
            self.brick("White linen", [x, y, h + 0.007], [w + 0.03, d + 0.037, 0.014], WHITE, FLAX)
            for u in (-1, 1):
                self.brick(
                    "White linen",
                    [x + u * (w / 2 + 0.01), y, h - 0.213],
                    [0.016, d + 0.033, 0.437],
                    WHITE,
                    FLAX,
                )
                self.brick(
                    "Edge braid", [x + u * (w / 2 + 0.019), y, h - 0.363], [0.004, d + 0.034, 0.021], ochre
                )
            if self.key != "plain":
                self.brick(
                    "Antependium", [x, y - d * 0.5 - 0.014, h - 0.321], [0.594, 0.017, 0.636], red, FLAX
                )
                self.cross(x, y - d * 0.5 - 0.042, h - 0.325, 0.377, gold)
        return h + (0.014 if linen else 0)

    def baptism(self):
        k = self.key
        if k in ("basin", "octagon"):
            count = 8 if k == "octagon" else 4
            for i in range(count):
                a = i * 2 * pi / count
                r = 1.111 if count == 8 else (0.966 if i % 2 == 0 else 0.611)
                w = 2 * (1.25 * np.tan(pi / 8)) if count == 8 else (1.436 if i % 2 == 0 else 1.699)
                for z, h, t, col in [
                    (0.216, 0.432, 0.224, stone),
                    (0.366, 0.043, 0.234, BLUE),
                    (0.474, 0.097, 0.284, marble),
                ]:
                    self.brick("Font rim", [r * cos(a), r * sin(a), z], [t, w, h], col, FLAT, a)
            if count == 8:
                self.profile(
                    "Baptismal water", [0, 0, 0], [(1.128, 0.38), (0.001, 0.38)], GLASS, 15, 8, offset=pi / 8
                )
                for i in range(2):
                    self.brick(
                        "Baptism steps",
                        [0, -1.482 - 0.334 * i, 0.095 * (2 - i)],
                        [1.267, 0.353, 0.19 * (2 - i)],
                        marble,
                        CUT,
                    )
            else:
                self.brick("Baptismal water", [0, 0, 0.193], [1.851, 1.128, 0.373], GLASS, 15)
                for x in (-1.472, 1.472):
                    self.column(x, 1.088, 2.151, 0.105)
                self.arch("Canopy", [0, 1.088, 2.142], X, 1.419, 0.186, 0.367, stone, CUT, 17)
        if k == "font":
            self.profile(
                "Font",
                [0, 0, 0],
                [
                    (0.417, 0),
                    (0.415, 0.091),
                    (0.202, 0.145),
                    (0.132, 0.254),
                    (0.13, 0.603),
                    (0.21, 0.679),
                    (0.351, 0.746),
                    (0.403, 0.944),
                    (0.40, 0.988),
                    (0.354, 0.99),
                    (0.298, 0.784),
                    (0.002, 0.774),
                ],
                marble,
                FLAT,
                16,
            )
            self.band("Font braid", [0, 0, 0], 0.402, 0.91, 0.026, gold, GOLD, 16)
            self.profile("Baptismal water", [0, 0, 0], [(0.344, 0.924), (0.001, 0.924)], GLASS, 15, 24)
            self.person(0.596, 0, 180, "受洗者", "woman", "alb", act="prayer")
            self.leader(-0.83, 0.084, -6, "bless")
            self.witness(1.626, 0.726, 200, 0)
            self.witness(1.476, -0.571, 145, 1)
            self.candle(-1.418, 0.918, 0, 1.496)
        else:
            r = 1.37 if k == "basin" else 1.431 if k == "octagon" else 0.554
            self.person(-0.537 if k != "stream" else 0.26, 0, 171, "受洗者", "man", "alb", act="prayer")
            self.leader(-r, 0.08, -5, "bless", style="priest" if k == "octagon" else "guest", role="授ける人")
            self.witness(1.878, 0.33, 185, 0)
            self.witness(1.898, -0.658, 155, 1)
            self.jar(-1.941, -1.056, 0, 0.509)
            if k == "basin":
                self.jar(1.481, -0.92, 0.0, 0.58)
                self.brick("Basin stool", [1.786, 0.914, 0.234], [0.562, 0.522, 0.468], cedar, WOOD)
                self.brick("Folded cloth", [1.786, 0.914, 0.537], [0.575, 0.534, 0.137], WHITE, FLAX)
        self.fill(11, start=-2.437)

    def meal(self):
        k = self.key
        low = k == "supper"
        house = k in ["supper", "homecup", "family", "feast"]
        h = self.table(
            0.0,
            0.0,
            4.72 if low else 3.32 if house else 2.437,
            1.287 if house else 0.937,
            0.384 if low else 0.789 if house else 0.927,
            not house,
            k == "altar",
        )
        if k == "family":
            self.codex(0, 0.353, h, 1.17)
            self.candle(-1.156, 0.1, h)
        elif k == "feast":
            self.flowers([0, 0, h])
            for i in range(6):
                x = -3.682 + i % 3 * 0.733
                y = 1.42 - 0.868 * (i // 3)
                self.profile(
                    "Stone water jars",
                    [x, y, 0],
                    [
                        (0.22, 0),
                        (0.322, 0.32),
                        (0.319, 0.659),
                        (0.22, 0.747),
                        (0.235, 0.811),
                        (0.199, 0.824),
                        (0.188, 0.706),
                        (0.007, 0.223),
                    ],
                    self.mat(),
                    FLAT,
                    24,
                )
            for sign in (-1, 1):
                self.bowl(sign * 0.779, 0, h)
                self.jar(sign * 1.37, 0.12, h)
                self.candle(sign * 1.412, -0.452, h, old=True)
        else:
            self.bread(-0.229, 0.009, h, k in ("altar", "todaycup"))
            self.cup(0.247, 0, h, house)
            if not house:
                self.codex(0.73, 0.041, h, 0.713)
            for v in (-1, 1):
                self.candle(v * (1.426 if house else 1.021), 0.218, h, 0.423, house)
            if house:
                for i in [-1, 1]:
                    self.jar(i * 0.921, -0.131, h)
                    self.bowl(i * 0.671, 0.154, h)
                    if low:
                        self.bread(i * 1.86, 0.066, h)
                        self.bowl(i * 1.354, -0.292, h)
        if low:
            # Five at the back and four along each side.
            for x in (0, -0.876, 0.876, -1.752, 1.752):
                self.person(
                    x,
                    1.497,
                    -90,
                    "食卓の人",
                    style="disciple" if x == 0 else "guest",
                    pose="recline",
                    z=0.174,
                )
            for u in (-1, 1):
                for i in range(4):
                    self.person(
                        u * 3.101, 1.663 - 0.921 * i, 90 + u * 90, "食卓の人", pose="recline", z=0.174
                    )
            for row in self.actors:
                o = V(row["base"])
                rot = yaw(np.radians(row["yaw_deg"]))
                self.brick(
                    "Couch",
                    o + V([-0.227, 0, -0.087]) @ rot,
                    [1.911, 0.829, 0.174],
                    cedar,
                    WOOD,
                    np.radians(row["yaw_deg"]),
                )
                self.brick(
                    "Cushion",
                    o + V([-0.227, 0, 0.014]) @ rot,
                    [1.873, 0.789, 0.028],
                    PALETTE[row["tone"] % 10],
                    FLAX,
                    np.radians(row["yaw_deg"]),
                )
            self.fill(13, start=-2.862)
        elif k == "feast":
            self.person(-0.489, 1.272, -69, "結婚する人", "woman", "bride")
            self.person(0.487, 1.272, -111, "結婚する人", "man", "groom")
            self.witness(2.398, 0.9, 190, 1)
            self.witness(2.387, -0.15, 153, 2)
            self.fill(12, start=-1.796)
        elif house:
            self.person(
                0,
                1.312,
                -90,
                "読み手" if k == "family" else "食卓を囲む人",
                "woman" if k == "family" else "man",
                pose="sit",
                act="read",
            )
            for i, x in enumerate((-1.056, 1.056)):
                self.witness(x, 1.312, -90, i, "sit")
            for u in (-1, 1):
                self.witness(2.335 * u, 0.103, 90 + u * 90, 2 if u == 1 else 3, "sit")
            if k != "family":
                for i, x in enumerate((-1.126, 0, 1.126)):
                    self.witness(x, -1.309, 90, i + 1, "sit")
            self.fill(len(self.actors), start=-2.76)
        else:
            if k == "altar":
                self.leader(0, -0.916, 90, "offer")
            elif k == "plain":
                self.leader(-1.722, 0, 0, "offer")
            else:
                self.leader(0, 0.977, -90, "offer")
            self.witness(1.843, 0.264, 192, 1)
            self.witness(-1.697, 1.138, -64, 0)
            self.fill(15, "kneel" if k != "todaycup" else "stand", -2.041)

    def reading(self):
        k = self.key
        platform = k == "pulpit"
        h = 0.634 if platform else 0.0
        if platform:
            self.brick("Dais", [0, 0.569, h * 0.5], [2.229, 1.942, h], cedar, WOOD)
            for i in range(3):
                self.brick(
                    "Stair",
                    [1.267 + i * 0.35, 0.57, (3 - i) * 0.079],
                    [0.344, 1.136, (3 - i) * 0.158],
                    cedar,
                    WOOD,
                )
            for u in (-1, 1):
                self.brick("Parapet", [u * 0.973, 0.409, h + 0.46], [0.164, 1.56, 0.92], cedar, WOOD)
            for i in range(9):
                self.brick(
                    "Balusters", [(i - 4) * 0.232, -0.271, h + 0.48], [0.136, 0.131, 0.96], cedar * 0.67, WOOD
                )
            self.brick("Sounding board", [0, 0.43, 3.23], [2.746, 2.308, 0.196], cedar, WOOD)
        if k not in ["gather", "prayer"]:
            w = 2.094 if platform else 1.291 if k == "roll" else 0.938
            self.profile(
                "Reading desk",
                [0, 0, h],
                [(0.368, 0), (0.363, 0.107), (0.173, 0.204), (0.111, 0.75), (0.326, 0.917), (0.342, 0.981)],
                cedar,
                WOOD,
                8,
            )
            self.brick("Lectern", [0, 0, h + 1.017], [w, 0.548, 0.072], cedar, WOOD)
            if k == "roll":
                self.brick("Scroll", [0, 0, 1.059], [0.834, 0.449, 0.012], WHITE)
                for u in (-1, 1):
                    self.bar(
                        "Scroll",
                        [u * 0.425, -0.232, 1.135],
                        [u * 0.425, 0.232, 1.135],
                        0.082,
                        WHITE,
                        FLAT,
                        18,
                    )
                    self.bar(
                        "Spindle",
                        [u * 0.425, -0.348, 1.135],
                        [u * 0.425, 0.348, 1.135],
                        0.027,
                        cedar,
                        WOOD,
                        12,
                    )
                for j in range(3):
                    for i in range(13):
                        self.brick(
                            "Ruling",
                            [(j - 1) * 0.249, i * 0.029 - 0.18, 1.066],
                            [self.r.uniform(0.123, 0.206), 0.006, 0.001],
                            void,
                        )
            else:
                self.codex(0, 0, h + 1.056, 1.185 if not platform else 1.224)
        if k in ("prayer", "gather"):
            self.leader(0, 0, -90, "prayer", role="祈りを導く人")
            self.witness(-1.276, 0.313, -61, 0)
            self.witness(1.286, 0.274, -117, 1)
            self.fill(18, "kneel" if k == "prayer" else "stand", -1.363)
        else:
            self.leader(
                0,
                0.681,
                -90,
                "read",
                z=h,
                role="朗読者",
                style="reader" if k == "pews" else None,
                group="woman" if k == "pews" else "man",
            )
            if k == "refectory":
                for sign in (-1, 1):
                    x = sign * 1.764
                    z = self.table(x, -2.303, 0.934, 6.456)
                    for i in range(6):
                        y = 0.19 - i * 0.954
                        self.bowl(x, y, z)
                        self.witness(sign * 2.904, y, 90 + sign * 90, i, "sit")
                self.fill(13, start=-5.938)
            elif k == "office":
                for u in (-1, 1):
                    for i in range(6):
                        self.witness(u * 1.612, 0.121 - i * 0.987, 90 + u * 90, i)
                        self.brick(
                            "Stall", [u * 2.173, 0.121 - i * 0.987, 0.691], [0.123, 0.926, 1.382], cedar, WOOD
                        )
                        self.brick(
                            "Choir desk",
                            [u * 1.131, 0.121 - i * 0.987, 0.926],
                            [0.261, 0.812, 0.069],
                            cedar,
                            WOOD,
                        )
                        self.brick(
                            "Choir rail",
                            [u * 1.127, 0.121 - i * 0.987, 0.454],
                            [0.101, 0.671, 0.91],
                            cedar,
                            WOOD,
                        )
                self.fill(13, start=-6.102)
            else:
                self.witness(-1.745, 1.062, -44, 1)
                self.fill(20 if k == "pews" else 14, "sit", -1.584)

    def burial(self):
        k = self.key
        ancient = k in ("linen", "niche")
        h = 0.776 if k == "niche" else 0.648 if k == "linen" else 0.482
        if k == "niche":
            for row in range(4):
                z = 0.725 + row * 0.721
                self.brick("Loculus sill", [0, 0.484, z], [8.224, 2.033, 0.102], stone * 0.527, LEDGE)
                for x in (-3.793, -1.321, 1.321, 3.793):
                    self.brick(
                        "Tuff blocks", [x, 0.484, z + 0.364], [0.246, 2.028, 0.635], stone * 0.511, LEDGE
                    )
                self.brick("Recess", [0, 1.573, z + 0.322], [8.238, 0.136, 0.663], void)
                for j in (-1, 0, 1):
                    if row == 0 and not j:
                        continue
                    self.brick(
                        "Seal",
                        [j * 2.526, -0.416, z + 0.359],
                        [2.276, 0.204, 0.586],
                        self.mat() * 0.611,
                        LEDGE,
                    )
                    for iy in range(3):
                        self.brick(
                            "Inscribed line",
                            [j * 2.526, -0.52, z + 0.284 + iy * 0.061],
                            [0.623 - 0.086 * iy, 0.009, 0.014],
                            cedar,
                            WOOD,
                        )
            self.brick("Loculus foot", [0, 0.472, 0.346], [8.218, 2.05, 0.692], stone * 0.481, LEDGE)
        elif k == "linen":
            self.brick("Rock shelf", [0, 0, h / 2], [2.736, 1.222, h], stone, CUT)
            for side in [-1, 1]:
                self.brick("Rock pier", [side * 2.796, 1.561, 2.115], [1.346, 1.682, 4.23], self.mat(), LEDGE)
                self.jar(side * 1.18, 0.184, h, 0.296)
            self.arch("Cut arch", [0, 1.638, 1.451], X, 2.113, 0.977, 1.334, stone, LEDGE, 14)
        else:
            for x in (-0.78, 0.78):
                self.brick("Bier", [x, 0, h / 2], [0.111, 1.03, h], cedar, WOOD)
            self.brick("Coffin", [0, 0, h + 0.207], [2.014, 0.761, 0.413], cedar * 0.714, WOOD)
            self.brick("Lid", [0, 0, h + 0.443], [2.044, 0.796, 0.067], cedar, WOOD)
            for x in (-0.785, 0, 0.785):
                self.brick("Handle", [x, -0.396, h + 0.212], [0.23, 0.051, 0.047], gold * 0.74, BRONZE)
            if k == "cemetery":
                for x in (-0.513, 0, 0.513):
                    self.flowers([x, 0, h + 0.478], 0.246)
            else:
                self.brick("Pall", [0, 0, h + 0.489], [1.166, 0.81, 0.023], WHITE, FLAX)
                self.brick("Pall", [0, -0.398, h + 0.292], [1.166, 0.022, 0.408], WHITE, FLAX)
                self.brick("Pall cross", [0, 0, h + 0.506], [1.084, 0.068, 0.012], INK, CLOTH)
                self.brick("Pall cross", [-0.202, 0, h + 0.506], [0.06, 0.542, 0.012], INK, CLOTH)
        if ancient:
            # A single closed cloth envelope. There is no hidden human mesh.
            points = V(
                [
                    [-0.99, 0.008, 0.009],
                    [-0.95, 0.144, 0.104],
                    [-0.82, 0.165, 0.139],
                    [-0.694, 0.127, 0.117],
                    [-0.593, 0.217, 0.136],
                    [-0.418, 0.261, 0.146],
                    [-0.177, 0.246, 0.152],
                    [0.064, 0.21, 0.134],
                    [0.504, 0.176, 0.117],
                    [0.77, 0.137, 0.091],
                    [0.894, 0.121, 0.128],
                    [0.982, 0.012, 0.011],
                ]
            )
            x, a = np.meshgrid(points[:, 0], lin(0, 2 * pi, 24))
            wave = 1 + 0.037 * cos(x * 26 + a * 4) + 0.02 * sin(x * 81 - a * 3)
            y = sin(a) * points[:, 1] * wave
            z = h + 0.004 + (1 + cos(a)) * points[:, 2] * wave
            self.grid("Shroud", FLAX, xyz(x, y, z), x, a * 0.136, WHITE)
            for j in (3, 5, 7, 8, 9):
                t, u, v = points[j]
                a, b = np.meshgrid(lin(0, 2 * pi, 18), [t - 0.024, t + 0.024])
                self.grid(
                    "Binding",
                    CLOTH,
                    xyz(b, (u + 0.013) * cos(a), h + 0.002 + (1 + sin(a)) * (v + 0.013)),
                    b,
                    a * 0.12,
                    stone * 0.724,
                )
        for u in [-1, 1]:
            py = -1.148 if k == "niche" else 0.064
            self.person(
                u * 1.882,
                py,
                90 + 90 * u,
                "付き添い",
                "man" if k == "cloister" or u < 0 else "woman",
                "monk" if k == "cloister" else "guest",
                act="prayer",
            )
            if k == "niche":
                self.candle(u * 1.211, -0.867, 0, old=True)
        if not ancient:
            self.leader(0, 1.255, -90, "prayer")
        self.fill(7 if ancient else 11, start=-2.503 if k == "niche" else -1.63)

    def marriage(self):
        k = self.key
        self.leader(0, 1.081, -90, "bless")
        self.person(-0.532, -0.178, 10, "結婚する人", "woman", "bride", act="offer")
        self.person(0.532, -0.178, 170, "結婚する人", "man", "groom", act="offer")
        for u in (-1, 1):
            self.witness(u * 1.94, 0.23, 90 + 90 * u, int(u > 0))
            self.column(2.393 * u, -0.623, 1.035, 0.114)
            self.flowers(V([2.393 * u, -0.623, 1.035]))
        self.profile(
            "Ring stand",
            [0, 0.205, 0],
            [
                (0.172, 0),
                (0.172, 0.036),
                (0.042, 0.136),
                (0.037, 0.82),
                (0.227, 0.868),
                (0.225, 0.912),
                (0.001, 0.916),
            ],
            cedar,
            WOOD,
        )
        self.ball("Ring cushion", [0, 0.205, 0.941], [0.184, 0.163, 0.042], red)
        for x in (-0.029, 0.029) if k == "vows" else [0.0]:
            self.band("Ring", [x, 0.201, 0.983], 0.016, 0.0, 0.008, gold, GOLD, 28)
        if k == "vows":
            self.arch("Wedding arch", [0, 1.929, 1.674], X, 1.823, 0.063, 0.083, verd, FLAT, 36)
            for i in range(25):
                a = pi * i / 24
                self.flowers(V([1.858 * cos(a), 1.851, 1.674 + 1.858 * sin(a)]), 0.114)
            for u in [-1, 1]:
                self.bar("Wedding arch", [1.851 * u, 1.924, 0], [1.851 * u, 1.924, 1.77], 0.052, verd)
        self.fill(13, start=-1.868)

    def build(self):
        self.make_room()
        if self.key in MOURN:
            self.burial()
        elif self.key in ["porch", "vows"]:
            self.marriage()
        elif self.key in ("family", "feast") or self.meta["kind"] == "パンと杯":
            self.meal()
        elif self.meta["kind"] == "洗礼":
            self.baptism()
        else:
            self.reading()
        return self
