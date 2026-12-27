from objects import *

ROOMS = ["shop", "cell", "lecture", "tower", "supper", "gaol"]


def window(m, x, y, z, w, h, vertical=False):
    B = m.brick
    for a in [-1, 1]:
        B("jamb", [x, y + a * w / 2, z + h / 2], [0.341, 0.12, h + 0.19], stone, CUT)
        B(
            "sill",
            [x + 0.04, y, z + h * (0.5 + a * 0.5)],
            [0.455, w + 0.246, 0.125],
            stone,
            CUT,
        )
    if vertical:
        for i in np.arange(-w * 0.4, w * 0.5, 0.16):
            m.bar("bar", [x, y + i, z], [x, y + i, z + h], 0.022, black, BRONZE, 10)
        B("grille", [x, y, z + h * 0.54], [0.034, w, 0.039], iron, BRONZE)
    else:
        B("mullion", [x, y, z + h * 0.5], [0.164, 0.097, h], walnut, OAK)
        B("transom", [x, y, z + h * 0.57], [0.127, w, 0.069], walnut, OAK)
        for side in [-1, 1]:
            for j in np.arange(-w / 2 - h, w / 2, 0.236):
                lo = max(0, -w / 2 - j)
                hi = min(h, w / 2 - j)
                if hi - lo > 0.027:
                    m.beam(
                        "lead",
                        [x, y + side * (lo + j), z + lo],
                        [x, y + side * (hi + j), z + hi],
                        0.011,
                        0.008,
                        iron * 0.43,
                        FLAT,
                    )


def interior(m, tag):
    r = m.r
    B = m.brick
    c = tag in ["cell", "gaol", "tower"]
    cold = tag in ["tower", "gaol"]
    x = 1.99 if c else 3.17
    y = 2.18 if c else 3.01
    h = 3.15 if c else 3.88
    a = 0.745 if c else 1.05
    w = 1.1 if c else 2.06
    z = 1.78 if tag == "gaol" else 1.02
    tall = 0.827 if tag == "gaol" else (1.51 if c else 1.86)
    if cold:
        for j in range(17):
            for i in range(10):
                B(
                    "flags",
                    [(i - 4.5) * 0.45, (j - 9.6) * 0.327, -0.041],
                    [0.445, 0.322, 0.08],
                    stone * r.uniform(0.31, 0.69),
                    CUT,
                )
    else:
        for j in range(39):
            B(
                "planks",
                [0, y - 0.125 - 0.247 * j, -0.041],
                [x * 2 + 0.142, 0.244, 0.08],
                oak * r.uniform(0.37, 0.88),
                OAK,
            )
    B("floor", [0, 0, -0.131], [x * 2 + 0.23, 2 * y + 1, 0.12], black)
    walls = [(V([0, y, 0]), 2 * x, X), (V([x, 0, 0]), 2 * y, Y)]
    for p, b, u in walls:
        if cold:
            rows = round(h / 0.283)
            for j in range(rows):
                lo = -b * 0.5
                while lo < b * 0.5:
                    hi = min(b * 0.5, lo + r.uniform(0.48, 0.91))
                    if hi > b * 0.5 - 0.18:
                        hi = b * 0.5
                    B(
                        "block",
                        p + u * (lo + hi) / 2 + Z * (j + 0.5) * h / rows,
                        [0.206, 0.208, h / rows - 0.012] + u * (hi - lo - 0.221),
                        stone * r.uniform(0.32, 0.78),
                        CUT,
                    )
                    lo = hi
            B(
                "mortar",
                p
                + V([Y[0], Y[1], 0]) * 0.087
                + x * 0
                + Z * h * 0.5
                + (X - Y) * 0.087 * u[1],
                [0.13, 0.13, h] + u * (b - 0.135),
                dark,
                CUT,
            )
        else:
            B(
                "lime",
                p + Z * h * 0.5,
                [0.206, 0.206, h] + u * (b - 0.19),
                marble * 0.704,
                CUT,
            )
            for height in [0.12, 1.0, h - 0.285]:
                B(
                    "tie",
                    p + Z * height,
                    [0.254, 0.254, 0.155] + u * (b - 0.204),
                    cedar,
                    OAK,
                )
            for t in lin(-0.48, 0.48, 4):
                B("stud", p + u * t * b + Z * h * 0.5, [0.242, 0.244, h], walnut, OAK)
            if tag in ["lecture", "supper"]:
                for v in np.arange(-b * 0.5 + 0.116, b * 0.5, 0.21):
                    B(
                        "panelling",
                        p + u * v + Z * 0.53,
                        [0.31, 0.31, 0.952] - u * 0.106,
                        oak * r.uniform(0.38, 0.71),
                        OAK,
                    )
    for l, rgt in [(-y, a - w / 2), (a + w / 2, y)]:
        B(
            "window-wall",
            [-x, (l + rgt) / 2, h / 2],
            [0.244, rgt - l + 0.007, h],
            stone * (0.53 if cold else 0.938),
            CUT,
        )
    for lo, hi in [(0, z), (z + tall, h)]:
        B(
            "spandrel",
            [-x, a, (lo + hi) / 2],
            [0.244, w, hi - lo],
            stone * (0.66 if cold else 0.923),
            CUT,
        )
    window(m, -x, a, z, w, tall, tag == "gaol")
    for v in np.arange(-y + 0.21, y, 0.86):
        B("beam", [0, v, h - 0.121], [2 * x, 0.183, 0.247], walnut, OAK)
    B("ceiling", [0, 0, h + 0.055], [2 * x, 2 * y, 0.11], cedar, OAK)
    if not cold:
        for a0 in np.arange(-y + 0.21, y, 0.86):
            for side in [-1, 1]:
                m.beam(
                    "knee",
                    [side * (x - 0.138), a0, h - 0.809],
                    [side * (x - 0.792), a0, h - 0.196],
                    0.121,
                    0.119,
                    cedar,
                )
        # Pegged panel rails, short braces and bevelled stops at the post feet.
        for u0 in np.linspace(-0.48, 0.48, 5):
            for a0 in [1.03, h - 0.286]:
                for b0 in [-0.042, 0.042]:
                    m.ball(
                        "peg",
                        [2 * x * u0 + b0, y - 0.134, a0],
                        [0.014, 0.01, 0.014],
                        pine,
                        8,
                        OAK,
                    )
            B(
                "skirting",
                [2 * x * u0, y - 0.073, 0.137],
                [0.274, 0.154, 0.249],
                oak,
                OAK,
            )
        for x0 in [-x * 0.77, x * 0.764]:
            m.beam(
                "knee",
                [x0, y - 0.14, h - 0.277],
                [x0 + 0.486, y - 0.14, h - 0.916],
                0.076,
                0.09,
                walnut,
            )
    if tag not in ["gaol", "tower"]:
        dx = x - 0.178
        dy = -1.33 if not c else -0.95
        for j in range(8):
            B(
                "door",
                [dx, dy + 0.136 * (j - 3.5), 1.064],
                [0.108, 0.135, 2.128],
                oak * m.r.uniform(0.54, 0.81),
                OAK,
            )
        for side in [-1, 1]:
            B("frame", [dx, dy + side * 0.591, 1.1], [0.176, 0.102, 2.2], cedar, OAK)
        B("frame", [dx, dy, 2.191], [0.201, 1.292, 0.119], walnut, OAK)
        for height in [0.371, 1.71]:
            B(
                "hinge",
                [dx - 0.068, dy + 0.189, height],
                [0.024, 0.812, 0.048],
                black,
                BRONZE,
            )
        m.loop(
            "knocker",
            [dx - 0.096, dy - 0.311, 1.121],
            Y * 0.073,
            Z * 0.073,
            0.013,
            iron,
            BRONZE,
        )
    if tag == "gaol":
        for j in range(7):
            B("door", [1.91, 0.178 * j - 0.45, 1.05], [0.065, 0.173, 2.11], walnut, TAR)
        for l in [0.345, 1.63]:
            B("bars", [1.856, 0.11, l], [0.054, 1.28, 0.095], black, BRONZE)


def table(m, x, y, w, d, z=0.81, c=oak):
    for i in range(4):
        m.brick(
            "board",
            [x, y + d * (i - 1.5) * 0.25, z - 0.029],
            [w, d * 0.25 - 0.002, 0.058],
            c * m.r.uniform(0.78, 1.04),
            OAK,
        )
    for a in [-1, 1]:
        for b in [-1, 1]:
            m.profile(
                "leg",
                [x + a * w * 0.398, y + b * d * 0.372, 0],
                [
                    (0.056, 0),
                    (0.068, 0.055),
                    (0.04, z * 0.31),
                    (0.042, z * 0.64),
                    (0.067, z * 0.72),
                    (0.069, z - 0.043),
                ],
                cedar,
                OAK,
                12,
            )
        m.brick(
            "rail",
            [x, y + a * d * 0.38, z - 0.104],
            [w * 0.87, 0.064, 0.099],
            walnut,
            OAK,
        )
        m.brick(
            "rail", [x + w * a * 0.398, y, 0.152], [0.057, d * 0.795, 0.079], cedar, OAK
        )
    m.brick("rail", [x, y, 0.162], [w * 0.79, 0.051, 0.075], oak, OAK)


def books(m, x, y, z, count=4):
    return stack(m, x, y, z, count, round((x + 20) * 1000 + y * 37))


def chair(m, x, y):
    table(m, x, y, 0.48, 0.448, 0.456, cedar)
    for i in [-1, 1]:
        m.brick(
            "back", [x + i * 0.193, y - 0.18, 0.698], [0.044, 0.044, 0.701], oak, OAK
        )
    for z in [0.68, 0.91]:
        m.brick("back", [x, y - 0.18, z], [0.402, 0.05, 0.136], oak, OAK)


def case(m, x, y, z):
    B = m.brick
    B("type-case", [x, y, z + 0.017], [1.428, 0.72, 0.034], cedar, OAK)
    for i in range(13):
        B(
            "long-divider",
            [x + (i - 6) * 0.118, y, z + 0.055],
            [0.011, 0.722, 0.076],
            pine,
            OAK,
        )
    for j in range(7):
        B(
            "short-divider",
            [x, y + (j - 3) * 0.118, z + 0.055],
            [1.416, 0.012, 0.076],
            oak,
            OAK,
        )
    for i in range(12):
        for j in range(6):
            x0 = x + (i - 5.5) * 0.118
            y0 = y + (j - 2.5) * 0.118
            B("sorts", [x0, y0, z + 0.043], [0.099, 0.096, 0.024], black)
            for a in range(3):
                for b in range(4):
                    if m.r.random() < 0.18:
                        continue
                    X0 = V(
                        [
                            x0 + (a - 1) * 0.03,
                            y0 + (b - 1.5) * 0.022,
                            z + m.r.uniform(0.061, 0.068),
                        ]
                    )
                    B(
                        "slug",
                        X0,
                        [0.025, 0.017, 0.026],
                        lead * m.r.uniform(0.48, 1),
                        FLAT,
                        m.r.uniform(-0.11, 0.11),
                    )
                    B(
                        "face",
                        X0 + [0, 0, 0.014],
                        [0.013, 0.004, 0.003],
                        black,
                        FLAT,
                        m.r.uniform(-1, 1),
                    )


def line(m, x0, y, z, n):
    a = lin(0, 1, 32)
    w = n * 0.409

    def cord(u):
        return xyz(x0 + w * u, y, z - 0.12 * sin(pi * u))

    for j in range(32):
        m.bar("line", cord(a[j]), cord(a[j + 1]), 0.005, walnut)
    for side in [-1, 1]:
        bound = -3.101 if side == -1 else 3.101
        p0 = cord(float(side > 0))
        m.bar("line", p0, [bound, y, z + 0.037], 0.005, walnut)
        m.ball("peg", [bound, y, z + 0.037], [0.109, 0.021, 0.024], walnut)
    for i in range(n):
        xc = (i + 0.5) / n
        u, v = np.meshgrid(lin(0, 1, 12), lin(0, 1, 13))
        p = cord(xc + (u - 0.5) * 0.33 / w) + xyz(
            0, 0.019 * sin(u * 8 + i) * v + 0.08 * v * v, -0.46 * v
        )
        m.grid("drying-paper", 15 + i % 2, p, u, v, 1.0, False)
        for side in [-1, 1]:
            m.brick(
                "pin",
                cord(xc + side * 0.111 / w),
                [0.018, 0.029, 0.093],
                pine,
                OAK,
                0.12 * i,
            )


def setup(key):
    m = Model(99 + ROOMS.index(key))
    interior(m, key)
    B = m.brick
    if key == "shop":
        table(m, 1.918, 0.32, 1.94, 1.0, 0.932)
        case(m, 1.807, 0.29, 0.932)
        table(m, -1.618, 1.58, 2.005, 0.801)
        case(m, -1.571, 1.585, 0.81)
        table(m, 0.67, 2.432, 2.84, 0.705)
        for i in range(5):
            books(m, i * 0.471 - 0.258, 2.39, 0.81, 2 + i % 3)
        for j in range(3):
            line(m, -2.783, 2.38 - 1.058 * j, 3.072 + j * 0.241, 13)
        for i in range(4):
            B(
                "ream",
                [2.688, 0.166, 0.9465 + i * 0.029],
                [0.304, 0.263, 0.029],
                vellum,
                FLAX,
                0.035 * i,
            )
        B("stock", [1.986, -1.418, 0.26825], [0.661, 0.575, 0.5385], walnut, TAR)
        for j in range(3):
            B(
                "ream",
                [2.003, -1.446, 0.597 + j * 0.119],
                [0.548, 0.446, 0.119],
                vellum,
                FLAX,
                0.034 * j,
            )
        chair(m, -1.774, 0.84)
        # Join the shallow drawers to a fixed carcass and the shelves to the rear wall.
        B("case-back", [-1.79, 1.87, 0.447], [1.59, 0.037, 0.618], walnut, OAK)
        for x in (0.012, 2.391):
            B("shelf-return", [x, 2.837, 1.721], [0.059, 0.184, 0.549], walnut, OAK)
        # Bank of shallow sort drawers with turned pulls.
        for j in range(4):
            for i in range(4):
                x = -2.368 + 0.388 * i
                B(
                    "drawer",
                    [x, 1.59, 0.292 + 0.124 * j],
                    [0.376, 0.585, 0.119],
                    oak * m.r.uniform(0.37, 0.714),
                    OAK,
                )
                m.ball(
                    "pull",
                    [x, 1.269, 0.295 + 0.124 * j],
                    [0.029, 0.036, 0.029],
                    walnut,
                    n=9,
                    k=OAK,
                )
        for k in range(2):
            B(
                "type-shelf",
                [1.221, 2.681, 1.606 + 0.371 * k],
                [2.836, 0.334, 0.038],
                oak,
                OAK,
            )
            for j in range(8):
                B(
                    "ream",
                    [-0.028 + j * 0.34, 2.678, 1.7355 + 0.371 * k],
                    [0.304, 0.291, 0.221],
                    vellum * m.r.uniform(0.73, 0.98),
                    FLAX,
                    m.r.uniform(-0.034, 0.034),
                )
                B(
                    "binding-string",
                    [-0.028 + j * 0.34, 2.532, 1.7355 + 0.371 * k],
                    [0.018, 0.012, 0.22],
                    cedar,
                    OAK,
                )
        for j in range(7):
            a = 2 * pi * j / 7
            B(
                "sort-pie",
                [-0.727 + 0.153 * sin(a), -0.924 + 0.177 * cos(a), 0.909],
                [0.043, 0.015, 0.006],
                lead * 0.52,
                BRONZE,
                a,
            )
        for j in range(3):
            B(
                "paper-stack",
                [-1.151, 2.718, 0.1555 + j * 0.312],
                [0.884, 0.364, 0.313],
                walnut,
                OAK,
            )
            B(
                "panels",
                [-1.151, 2.534, 0.161 + j * 0.312],
                [0.783, 0.041, 0.241],
                oak,
                OAK,
            )
            m.ball(
                "handle",
                [-1.151, 2.487, 0.161 + j * 0.312],
                [0.035] * 3,
                gold,
                12,
                BRONZE,
            )

    if key in ["cell", "gaol"]:
        B("cot", [1.103, 0.852, 0.28], [0.938, 2.13, 0.167], cedar, OAK)
        for dx in [-0.388, 0.388]:
            for dy in [-0.903, 0.903]:
                B(
                    "cot",
                    [1.103 + dx, 0.852 + dy, 0.283],
                    [0.11, 0.113, 0.566],
                    walnut,
                    OAK,
                )
        m.solid(
            "mattress",
            FLAX,
            [1.1, 0.85, 0.421],
            [0.865, 2, 0.122],
            c=stone * 0.724,
            n=8,
        )
        u, v = np.meshgrid(lin(-1, 1, 36), lin(-1, 1, 44))
        m.grid(
            "blanket",
            FLAX,
            xyz(
                1.1 + 0.502 * u,
                0.556 + 0.72 * v,
                0.534
                + 0.012 * sin(u * 19 + v * 4)
                - 0.235 * u**32
                - 0.076 * ((1 - v) * 0.5) ** 16,
            ),
            u,
            v,
            moss if key == "cell" else dark,
        )
        if key == "cell":
            table(m, -1.025, 0.625, 1.228, 0.666)
            opened(m, [-1.06, 0.615, 0.81], 0.146, 0.218)
            paste(m, object_model("candle"), [-0.65, 0.765, 0.81])
            chair(m, -1.174, 0.038)
            B("cross", [0, 2.04, 1.873], [0.09, 0.05, 0.926], walnut, OAK)
            B("cross", [0, 2.038, 2.047], [0.602, 0.051, 0.088], walnut, OAK)
        else:
            for j in range(370):
                B(
                    "straw",
                    [
                        -0.052 + m.r.uniform(-1, 1),
                        0.78 + m.r.uniform(-1, 1),
                        m.r.uniform(0.002, 0.012),
                    ],
                    [0.134, 0.005, 0.003],
                    pine * m.r.uniform(0.53, 0.98),
                    FLAT,
                    m.r.uniform(0, pi),
                )
            m.loop(
                "ring", [-0.474, 1.98, 1.026], X * 0.098, Z * 0.098, 0.018, iron, BRONZE
            )
            for j in range(13):
                m.loop(
                    "links",
                    [-0.47 + 0.029 * sin(j * 0.7), 1.963 - 0.007 * j, 0.93 - 0.073 * j],
                    Z * 0.055,
                    (X if j % 2 else Y) * 0.034,
                    0.009,
                    iron,
                    BRONZE,
                    20,
                )
            m.profile(
                "bowl",
                [-0.89, 0.26, 0],
                [
                    (0.07, 0.009),
                    (0.149, 0.11),
                    (0.138, 0.11),
                    (0.061, 0.022),
                    (0.001, 0.022),
                ],
                roof,
                CLAY,
                24,
            )
    if key == "lecture":
        B("stage", [0, 1.993, 0.141], [4.993, 1.698, 0.282], oak, OAK)
        B("stage", [0, 1.051, 0.072], [2.29, 0.251, 0.144], cedar, OAK)
        B("lectern", [0, 1.744, 0.836], [1.252, 0.636, 1.11], walnut, OAK)
        for u in np.arange(-0.566, 0.64, 0.139):
            B("panels", [u, 1.405, 0.799], [0.107, 0.037, 0.943], oak, OAK)
        B("ledge", [0, 1.736, 1.398], [1.412, 0.803, 0.069], oak, OAK)
        opened(m, [-0.171, 1.67, 1.4325], 0.198, 0.271)
        paste(m, object_model("glass"), [0.443, 1.65, 1.4325])
        for j in range(3):
            for x in [-1.42, 1.42]:
                table(m, x, 0.46 - j * 1.077, 2.116, 0.461, 0.834, cedar)
                table(m, x, -0.015 - j * 1.077, 2.064, 0.274, 0.453, oak)
                books(m, x + 0.494 * cos(j), 0.427 - j * 1.077, 0.834, 1)
        B("back-board", [0, 2.811, 2.066], [2.437, 0.135, 2.099], cedar, OAK)
        from post import board

        board(m)
    if key == "tower":
        table(m, -0.48, 0.566, 2.371, 1.12)
        opened(m, [-0.675, 0.369, 0.81])
        for name, loc in [
            ("letter", (0.123, 0.356)),
            ("spectacles", (-0.594, 0.735)),
            ("quill", (-0.246, 0.57)),
            ("candle", (-1.412, 0.861)),
            ("seal", (0.142, 0.622)),
            ("glass", (0.431, 0.921)),
        ]:
            paste(
                m, object_model(name), [*loc, 0.80896 if name == "spectacles" else 0.81]
            )
        books(m, -1.276, 0.395, 0.81, 3)
        chair(m, -0.633, -0.346)
        for j in range(3):
            B("shelf", [0.621, 1.793, 0.698 + j * 0.456], [2.16, 0.415, 0.05], oak, OAK)
            shelves(m, 0.723 + j * 0.456, j)
        for x in [-0.492, 1.721]:
            B("post", [x, 1.824, 0.985], [0.076, 0.42, 1.972], cedar, OAK)
    if key == "supper":
        table(m, 0, 0.019, 3.48, 1.304)
        u, v = np.meshgrid(lin(-1, 1, 88), lin(-1, 1, 72))
        m.grid(
            "cloth",
            FLAX,
            xyz(
                u * 1.806,
                v * 0.754,
                0.831 - 0.35 * u**74 - 0.349 * v**50 + 0.004 * sin(u * 95 + v),
            ),
            u * 1.831,
            v * 0.733,
            np.where(
                (abs(v) > 0.637)[..., None] & (abs(v) < 0.713)[..., None], moss, vellum
            ),
        )
        for i in [-1, 0, 1]:
            chair(m, 1.09 * i, -0.986)
            for j in [-1, 1]:
                p = [i * 1.09, 0.426 * j, 0.834]
                m.profile(
                    "dish",
                    p,
                    [
                        (0.001, 0.003),
                        (0.109, 0),
                        (0.182, 0.046),
                        (0.174, 0.052),
                        (0.106, 0.013),
                        (0.001, 0.013),
                    ],
                    stone,
                    BRONZE,
                    36,
                )
                m.ball("bread", V(p) + Z * 0.052, [0.094, 0.066, 0.048], pine, 16, OAK)
                m.profile(
                    "cup",
                    V(p) + X * 0.265,
                    [
                        (0.046, 0.001),
                        (0.03, 0.016),
                        (0.017, 0.067),
                        (0.053, 0.128),
                        (0.048, 0.129),
                        (0.01, 0.082),
                    ],
                    iron,
                    BRONZE,
                    24,
                )
        for x in [-0.618, 0.589]:
            paste(m, object_model("candle"), [x, 0, 0.832])
        table(m, 0, 2.389, 3.72, 0.611)
        for x in [-1.41, -0.94, 1.0, 1.383]:
            m.profile(
                "jug",
                [x, 2.346, 0.81],
                [
                    (0.12, 0),
                    (0.149, 0.106),
                    (0.152, 0.218),
                    (0.061, 0.321),
                    (0.048, 0.428),
                    (0.064, 0.446),
                    (0.047, 0.452),
                    (0.043, 0.391),
                ],
                moss,
                BRONZE,
                26,
            )
        paste(m, object_model("chain"), [-0.294, 2.336, 0.81])
    if key == "cell":
        m.brick("board", [1.126, 1.729, 0.368], [0.92, 0.086, 0.459], oak, OAK)
        m.solid(
            "pillow", FLAX, [1.114, 1.5, 0.544], [0.689, 0.331, 0.169], c=stone, n=6
        )
        m.brick("stool", [-0.856, 1.924, 0.1195], [0.817, 0.26, 0.241], cedar, OAK)
    if key == "supper":
        for x in (0.038, 2.39):
            B("shelf-return", [x, 2.829, 1.769], [0.065, 0.188, 1.047], walnut, OAK)
        for j in range(3):
            m.brick(
                "dresser",
                [1.183, 2.67, 1.361 + j * 0.382],
                [2.793, 0.292, 0.043],
                oak,
                OAK,
            )
            for i in range(6):
                m.loop(
                    "lip",
                    [0.141 + i * 0.416, 2.616, 1.530 + j * 0.382],
                    X * 0.134,
                    Z * 0.134,
                    0.014,
                    stone,
                    FLAT,
                )
                m.ball(
                    "bowl",
                    [0.141 + i * 0.416, 2.64, 1.530 + j * 0.382],
                    [0.137, 0.042, 0.137],
                    stone,
                    22,
                    BRONZE,
                )
    return m


if __name__ == "__main__":
    import sys

    for key in sys.argv[1:] or ROOMS:
        setup(key).save(key)
