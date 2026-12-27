"""Small-scale surface, landscape and flame patterns."""

from atelier import *


def floor(s, w, d, y=0, m="road"):
    with s.item("floor", (0, y, 0), role="ground"):
        s.box([0, 0, -0.135], [w, d, 0.27], m)


def distant(s, y, width=160):
    with s.item("ridge", (0, y, 0), role="terrain"):
        x = np.linspace(-width, width, 331)
        z = (
            5.7
            + 2.31 * np.cos(0.117 * x)
            + 1.9 * np.sin(0.173 * x)
            + 0.321 * np.sin(0.53 * x)
            + 0.27 * np.sin(0.73 * x)
            + s.rng.random(len(x)) * 0.36
        )
        a = np.linspace(0, 1, 24)[:, None]
        s.panel(
            np.stack(
                [
                    x + 0 * a,
                    12 * a + 0.1 * z + s.rng.random((24, len(x))) * 0.44,
                    a * (z + 0.32 * np.sin(a * 26 + x * 0.12)) - 0.27,
                ],
                2,
            ),
            "farbank",
        )


def slab(s, name, at, size, mat="stone", yaw=0, edge=0.018):
    with s.item(name, at, yaw):
        s.block([0, 0, size[2] * 0.5], size, mat, edge)


def flame(s, name, p, h, w):
    with s.item(name, p, role="fire"):
        t = np.linspace(0, 1, 14)[:, None]
        a = np.linspace(0, 2 * pi, 18)[None, :]
        r = w * np.sin(pi * t) ** 0.64 * (1.49 - 1.26 * t)
        s.panel(
            np.stack(
                [
                    r * np.cos(a) + w * t * np.cos(7 * t),
                    r * np.sin(a) - w * 0.42 * t * t,
                    h * t + 0 * a,
                ],
                2,
            ),
            "lamp",
            True,
        )
    s.wave.append(name)
    s.lamps.append(V(p) + Z * h * 0.67)


from typecase import *

SURF.update(
    paper=("fcf1d1", 0.854, 1.6),
    ink=("2b1b19", 0.81, 1.2),
    ivory=("e3c491", 0.93, 1.67),
    tallow=("ffdf99", 0.76, 0.76),
    pewter=("928681", 0.42, 1.7),
    velvet=("412134", 0.944, 1.14),
    binding=("64332a", 0.72, 1.36),
    felt=("24242b", 0.92, 1.01),
)
METAL["pewter"] = 0.52


def interior(s, cell=False):
    floor(s, 6.8, 7, 0, "slate" if cell else "pine")
    with s.item("walls", role="architecture"):
        s.block([0, 3.185, 1.65], [6.4, 0.37, 3.3], "basalt" if cell else "lime")
        s.block([3.19, -0.115, 1.65], [0.38, 6.22, 3.3], "stone")
        s.block([0, 0, 3.375], [6.71, 6.71, 0.15], "oak")
        for j in range(-3, 4):
            s.block([0, j * 0.928, 3.203], [6.22, 0.17, 0.194], "oak")
        if not cell:
            for j in range(-2, 3):
                s.block([j * 1.261, 2.94, 1.588], [0.144, 0.173, 3.176], "cedar")
            for z in [0.18, 0.977, 2.81]:
                s.block([0, 2.888, z], [5.967, 0.12, 0.151], "oak")
        for j in [-1, 1]:
            s.block(
                [-2.827, 0.24 + j * 1.996, 1.65],
                [0.363, 2.372, 3.3],
                "basalt" if cell else "lime",
            )
        sill = 1.268 if cell else 0.944
        for z, h in [(sill * 0.5, sill), (2.92, 0.76)]:
            s.block([-2.827, 0.24, z], [0.363, 1.62, h], "basalt" if cell else "lime")
        for j in range(7):
            s.rod(
                [-2.687, 0.24 + (j - 3) * 0.241, sill],
                [-2.687, 0.24 + (j - 3) * 0.241, 2.54],
                0.024,
                "iron" if cell else "oak",
            )
        if cell:
            for row in range(13):
                for j in range(10):
                    y = -2.93 + (j + 0.5 * (row % 2)) * 0.594
                    if -0.887 < y < 1.392 and 4 <= row <= 10:
                        continue
                    s.block(
                        [-2.594, y, 0.127 + row * 0.254],
                        [0.135, 0.589, 0.251],
                        "basalt" if (row + j) % 4 else "slate",
                        0.011,
                    )
            s.block([-2.51, 0.24, 1.217], [0.332, 1.82, 0.098], "stone")
        s.block([-2.681, 0.24, 1.938], [0.058, 1.627, 0.063], "iron" if cell else "oak")


def bench(s, key, at, w, d, h=0.751, m="pine", yaw=0):
    with s.item(key, at, yaw):
        s.block([0, 0, h - 0.027], [w, d, 0.054], m, 0.006)
        for sign in [-1, 1]:
            for i in [-1, 1]:
                x = sign * (w / 2 - 0.067)
                y = i * (d / 2 - 0.081)
                s.block(
                    [x, y, (h - 0.054) * 0.5], [0.076, 0.076, h - 0.054], "oak", 0.005
                )
            s.block([sign * (w / 2 - 0.067), 0, 0.153], [0.057, d - 0.16, 0.077], m)
        s.block([0, 0, 0.154], [w - 0.17, 0.057, 0.054], "cedar")


def light(s, p):
    with s.item("candlestick", p):
        s.spin(
            [0, 0, 0],
            Z,
            [
                (0, 0),
                (0, 0.082),
                (0.013, 0.081),
                (0.027, 0.049),
                (0.036, 0.018),
                (0.061, 0.028),
                (0.089, 0.018),
                (0.132, 0.014),
                (0.148, 0.064),
                (0.159, 0.066),
                (0.147, 0.026),
                (0.194, 0.026),
                (0.194, 0),
            ],
            "bronze",
            32,
        )
        s.rod(Z * 0.194, Z * 0.357, 0.018, "tallow", 22)
        s.rod(Z * 0.357, Z * 0.368, 0.0025, "char")
    flame(s, "wick", V(p) + Z * 0.368, 0.06, 0.01)


def pen(s, p):
    with s.item("quill", p):
        s.rod(
            Z * 0.00191,
            [0.126 * 0.58, -0.144 * 0.58, 0.00191 + 0.23909 * 0.58],
            0.0022,
            "cream",
        )
        s.rod(
            [0.126 * 0.58, -0.144 * 0.58, 0.00191 + 0.23909 * 0.58],
            [0.126, -0.144, 0.306],
            0.0022,
            "cream",
            end=0.001,
        )
        u, t = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0.58, 1, 35))
        r = 0.044 * np.sin(pi * (t - 0.58) / 0.42).clip(0, 1) ** 0.664
        s.panel(
            np.stack(
                [
                    t * 0.126 + u * r * 0.729,
                    -t * 0.144 + u * r * 0.641,
                    t * 0.241
                    + 0.011 * (t - 0.36) ** 2
                    + 0.003 * u * u
                    + 0.061 * (t - 0.58) / 0.42,
                ],
                2,
            ),
            "paper",
        )


def desk(s, study):
    bench(s, "desk", [0, 0.817, 0], 1.715, 0.964)
    bench(s, "stool", [0, -0.066, 0], 0.511, 0.382, 0.395, "oak")
    if study:
        book(s, "folio", [-0.341, 0.761, 0.751], 7)
        light(s, [-0.551, 1.111, 0.751])
    with s.item("leaf", [0.158, 0.622, 0.751], -4):
        s.block([0, 0, 0.0007], [0.338, 0.419, 0.0014], "paper", 0.00016)
        lines(s, lambda u, v: V([-0.118 + u * 0.241, 0.145 - v * 0.187, 0.0019]), 12)
    pen(s, [0.01, 0.52455, 0.7524])
    with s.item("inkpot", [0.522, 0.693, 0.751]):
        s.spin(
            [0, 0, 0],
            Z,
            [
                (0, 0),
                (0, 0.042),
                (0.062, 0.047),
                (0.089, 0.029),
                (0.098, 0.035),
                (0.104, 0.029),
                (0.104, 0.022),
                (0.073, 0.021),
                (0.073, 0),
            ],
            "glazed",
            24,
        )
        s.rod(Z * 0.072, Z * 0.079, 0.021, "ink")


def press(s):
    bench(s, "bed", [0, 1.051, 0], 1.392, 1.334, 0.803, "oak")
    with s.item("screw-press", [0, 1.105, 0.803]):
        for i in [-1, 1]:
            s.block([i * 0.553, 0, 0.73], [0.177, 0.408, 1.46], "cedar")
        s.block([0, 0, 1.297], [1.388, 0.481, 0.19], "oak")
        s.block([0, 0.106, 0.103], [0.81, 0.614, 0.206], "oak")
        s.block([0, 0, 0.563], [0.827, 0.648, 0.128], "cedar")
        s.rod(Z * 0.627, Z * 1.716, 0.099, "pine", 28)
        s.rod([-0.695, 0, 0.793], [0.561, 0, 0.793], 0.041, "cedar", 20)
        for z in [0.717, 0.866, 1.488]:
            s.ring(Z * z, Z, 0.114, 0.031, "iron")
        for base in [0.921, 1.435]:
            a = np.linspace(0, 2 * pi * 5, 184)
            s.line(
                np.stack([0.102 * np.cos(a), 0.102 * np.sin(a), base + a * 0.00818], 1),
                0.013,
                "cedar",
            )
        for i in [-1, 1]:
            for h in (0.21, 1.15):
                s.block([i * 0.553, -0.213, h], [0.216, 0.031, 0.123], "iron")
                for j in [-1, 1]:
                    s.oval(
                        [i * 0.553 + j * 0.067, -0.234, h],
                        [0.013, 0.01, 0.013],
                        "brass",
                    )
    with s.item("type", [0, 0.645, 0.803]):
        s.block([0, 0, 0.037], [0.528, 0.482, 0.074], "iron")
    with s.item("lifted-sheet", [0, 0.82997, 0.877]):

        def edge(u, v):
            return V([0.385 * (u - 0.5), -0.342 * v, 0.00011 + 0.391 * v * v])

        s.panel(
            [
                [edge(u, v) for u in np.linspace(0, 1, 13)]
                for v in np.linspace(0, 1, 32)
            ],
            "paper",
        )
        lines(
            s,
            lambda u, v: edge(0.104 + 0.794 * u, 0.093 + 0.846 * v) + Z * 0.00059,
            24,
            2,
        )
        # The shadow of the fresh impression through the thin sheet.
        lines(
            s,
            lambda u, v: edge(0.896 - 0.794 * u, 0.093 + 0.846 * v) - Z * 0.00057,
            24,
            2,
        )


def church(s):
    floor(s, 11, 10, 1, "road")
    with s.item("church", role="architecture"):
        for sign in [-1, 1]:
            s.block([2.506 * sign, 1.18, 1.993], [2.512, 0.651, 3.986], "stone")
            for j in range(8):
                s.block(
                    [1.413 * sign, 0.791, 0.154 + j * 0.308],
                    [0.296, 0.421, 0.306],
                    "chalk",
                )
            for j in range(5):
                s.block(
                    [sign * (0.125 + j * 0.25), 0.96, 1.197],
                    [0.249, 0.117, 2.394],
                    "oak",
                    0.006,
                )
            for j in range(3):
                s.block(
                    [sign * 0.791, 0.884, 0.366 + j * 0.843],
                    [0.873, 0.034, 0.049],
                    "iron",
                )
        for k in range(32):
            a, b = pi * k / 32 + 0.001, pi * (k + 1) / 32 - 0.001

            def rim(t):
                return V(
                    [
                        [r * cos(t), y, 2.394 + r * sin(t)]
                        for r, y in [
                            (1.26, 0.667),
                            (1.56, 0.667),
                            (1.56, 0.871),
                            (1.26, 0.871),
                            (1.26, 0.667),
                        ]
                    ]
                )

            s.panel([rim(a), rim(b)], "chalk" if k % 4 else "stone")
        for side in [-1, 1]:
            s.ring([side * 0.168, 0.811, 0.939], Y, 0.081, 0.011, "iron")
            s.rod(
                [side * 0.168, 0.797, 1.02], [side * 0.168, 0.909, 1.02], 0.016, "iron"
            )
            for j in range(3):
                for i in range(5):
                    s.oval(
                        [side * (0.401 + i * 0.182), 0.859, 0.366 + j * 0.843],
                        [0.014, 0.011, 0.014],
                        "iron",
                    )
        s.block([0, 1.178, 3.197], [2.5, 0.551, 1.606], "stone")
    with s.item("notice", [0.36, 0.893, 1.514]):
        s.block([0, 0, 0], [0.405, 0.003, 0.519], "paper", 0.0006)
        letters(
            s,
            ["DISPVTATIO"],
            lambda u, v: V([-0.158 + u * 0.36, -0.0021, 0.224 - 0.041 * v]),
        )
        lines(s, lambda u, v: V([-0.148 + u * 0.296, -0.0022, 0.15 - v * 0.34]), 24, 2)
        s.rod([0, -0.013, 0.227], [0, 0, 0.227], 0.008, "iron")


def cargo(s):
    bench(s, "packing-board", [0.405, 0.576, 0], 1.696, 0.962, 0.83)
    with s.item("bundle", [0, 0.611, 0.83]):
        for i in range(4):
            closed(
                s,
                [0, 0, i * 0.058],
                0.334,
                0.433,
                0.058,
                "binding" if i % 2 else "hide",
            )
        # Cloth stays above the covers, the folds fall to the board.
        for i in [-1, 1]:
            x = np.array([0.42, 0.248, 0.223, 0.216, 0.209, 0.196, 0.16, 0.029])
            z = np.array([0.009, 0.022, 0.088, 0.176, 0.237, 0.269, 0.266, 0.256])
            u, v = np.meshgrid(np.linspace(-1, 1, 53), np.arange(8))
            s.panel(
                np.stack(
                    [
                        i * x[v] + 0.019 * np.sin(7 * u + i),
                        u * 0.29,
                        z[v] + 0.007 * np.cos(14 * u + v * 0.59),
                    ],
                    2,
                ),
                "kersey",
            )
        for j in [-1, 1]:
            s.line(
                [
                    [-0.228, j * 0.135, 0.004],
                    [-0.235, j * 0.135, 0.221],
                    [-0.193, j * 0.135, 0.28],
                    [0, j * 0.135, 0.264],
                    [0.194, j * 0.135, 0.28],
                    [0.234, j * 0.135, 0.22],
                    [0.236, j * 0.135, 0.007],
                ],
                0.007,
                "rope",
                9,
            )
        s.ring([0, -0.134, 0.274], Y, 0.022, 0.006, "rope")
        for i in [-1, 1]:
            s.line(
                [
                    [0, -0.135, 0.279],
                    [i * 0.104, -0.15, 0.276],
                    [i * 0.156, -0.232, 0.276],
                    [i * 0.205, -0.298, 0.176],
                    [i * 0.181, -0.302, 0.087],
                ],
                0.005,
                "rope",
                9,
            )


def table(s):
    bench(s, "board", [0, 0.69, 0], 1.84, 0.871, 0.781)
    book(s, "reader-folio", [-0.057, 0.597, 0.781], -4, False)
    light(s, [0.639, 0.619, 0.781])
    with s.item("food", [-0.493, 0.875, 0.781]):
        s.oval([0, 0, 0.064], [0.172, 0.119, 0.064], "loaf", n=28, b=16, power=0.761)
        s.spin(
            [-0.246, -0.094, 0],
            Z,
            [
                (0, 0),
                (0, 0.061),
                (0.073, 0.149),
                (0.083, 0.141),
                (0.017, 0.061),
                (0.017, 0),
            ],
            "cedar",
            31,
        )


def pottery(s, p, r, m):
    s.spin(
        p,
        Z,
        [
            (r * a, r * b)
            for a, b in [
                (0, 0),
                (0, 0.78),
                (0.21, 0.72),
                (0.84, 1.11),
                (1.38, 0.94),
                (1.66, 0.53),
                (2.01, 0.54),
                (2.09, 0.664),
                (2.16, 0.602),
                (2.16, 0.444),
                (1.77, 0.425),
                (1.4, 0.645),
                (0.9, 0.853),
                (0.46, 0.62),
                (0.46, 0),
            ]
        ],
        m,
        23,
    )
    s.line(
        [
            V(p) + [r * a, 0, r * b]
            for a, b in [
                (0.488, 1.95),
                (1.104, 1.974),
                (1.467, 1.698),
                (1.419, 1.231),
                (1.071, 0.988),
            ]
        ],
        r * 0.107,
        m,
        10,
    )


def pantry(s):
    with s.item("hearth", [-1.373, 2.448, 0]):
        for side in [-1, 1]:
            s.block([0.911 * side, 0, 0.737], [0.308, 0.412, 1.474], "basalt")
        s.block([0, 0, 1.595], [2.268, 0.471, 0.242], "cedar")
        s.block([0, 0.06, 2.351], [1.916, 0.328, 1.268], "chalk")
        s.block([0, 0, 0.081], [1.54, 0.52, 0.162], "basalt")
        s.rod([-0.836, 0, 1.271], [0.836, 0, 1.271], 0.028, "iron")
        for j in range(3):
            s.rod(
                [0.26 * j - 0.451, 0, 0.197],
                [0.426, 0.012, 0.376 + j * 0.112],
                0.03,
                "char",
            )
        s.spin(
            [0, -0.104, 0.579],
            Z,
            [
                (0, 0),
                (0, 0.163),
                (0.113, 0.244),
                (0.29, 0.201),
                (0.307, 0.214),
                (0.31, 0.181),
                (0.147, 0.149),
                (0.135, 0),
            ],
            "iron",
            27,
        )
        for a in [-1, 1]:
            s.line(
                [[a * 0.204, -0.097, 0.834], [a * 0.202, -0.097, 1.05], [0, 0, 1.268]],
                0.012,
                "iron",
            )
        for j in range(7):
            pottery(
                s,
                [-0.847 + j * 0.261, -0.061, 1.716],
                0.097 + 0.021 * sin(j * 1.79),
                ["glazed", "pewter", "clay"][j % 3],
            )
    with s.item("pitcher", [0.718, 0.916, 0.781]):
        pottery(s, [0, 0, 0], 0.091, "glazed")


def stacks(s):
    with s.item("books", [0.555, 0.996, 0.751]):
        for j in range(4):
            closed(
                s,
                [0.012 * cos(j), 0.009 * sin(j), j * 0.063],
                0.22,
                0.254,
                0.063,
                ["oak", "binding", "olive", "kersey"][j],
            )
    with s.item("register", [-0.671, 0.586, 0.751], -8):
        closed(s, [0, 0, 0], 0.094, 0.193, 0.031, "binding")
        for i in [-1, 1]:
            s.block([0, i * 0.065, 0.032], [0.087, 0.018, 0.002], "brass")
    with s.item("wax-pot", [0.464, 0.485, 0.751]):
        pottery(s, [0, 0, 0], 0.047, "glazed")


def drying(s):
    with s.item("line", [0, 2.296, 0], role="rack"):
        for i in [-1, 1]:
            s.rod([i * 1.762, 0, 0], [i * 1.762, 0, 2.473], 0.057, "oak")
            s.rod([i * 1.762, -0.348, 0.056], [i * 1.762, 0.345, 0.056], 0.043, "oak")
        s.line(
            [[1.762 * a, 0, 2.3 - 0.126 * (1 - a * a)] for a in np.linspace(-1, 1, 47)],
            0.008,
            "rope",
            8,
        )
        for j in range(7):
            x = (j - 3) * 0.469
            u, v = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(0, 1, 19))

            def point(a, b):
                t = x + 0.197 * a
                return [
                    t,
                    -0.009 - 0.054 * b * b - 0.016 * np.cos(5 * a + b) * b,
                    2.301 - 0.126 * (1 - (t / 1.762) ** 2) - b * 0.511,
                ]

            s.panel(np.stack(point(u, v), 2), "paper")
            lines(
                s,
                lambda a, b: V(point(a * 1.56 - 0.78, 0.091 + b * 0.817)) - Y * 0.0028,
                17,
                2,
            )
    with s.item("stack", [-0.476, 0.626, 0.803]):
        for i in range(21):
            s.block(
                [0.002 * sin(i), 0, 0.0017 + i * 0.0034],
                [0.311, 0.384, 0.0034],
                "paper",
                0.0007,
            )
