"""Footpaths, coastal water, a small field, a garden and a burial ground."""

from street import *
from sanctuary import pew


def land(c=olive):
    gbox("Soil", (0, 0, -0.107), (188, 141, 0.204), c, "Earth")


def hills():
    for i, d in enumerate([13, 26, 47]):
        u, v = np.meshgrid(np.linspace(-95, 95, 194), np.linspace(0, 1, 25))
        h = (1.13 + i * 3.127) * (
            1.173
            + 0.452 * np.sin(5 * v + 0.224 * u)
            + 0.497 * np.sin(0.111 * u - v * 0.4 + i)
        )
        z = np.sin(pi * v) ** 1.535 * h + R(-0.246, 0.231, v.shape) - 0.222
        fabric(
            "Ridge",
            np.stack([u, d + v * (d * 0.945), z], 2),
            "Earth",
            [olive, teal, blueblack][i],
        )


def grass(bounds, count=14060, meadow=False):
    x0, y0, x1, y1 = bounds
    x, y = R([x0, y0], [x1, y1], (count, 2)).T
    w = R(0.006, 0.022, count)
    h = R(0.069, 0.248, count)
    if meadow:
        h *= 1.42 + 0.501 * np.sin(3 * x + 1.672 * y)
        if y0 > 1:
            y -= 0.47 + 0.31 * np.sin(x * 2.1) + R(-0.31, 0.28, count)
        else:
            x += 0.437 * np.sin(2.16 * y) + R(-0.37, 0.341, count)
    v = R(0, 1, count)
    lean = R(0.044, 0.149, count) if meadow else R(-0.041, 0.067, count)
    z = np.zeros(count) - 0.013
    p = np.stack(
        [
            np.c_[x - w, y - w * v, z],
            np.c_[x + w, y + w * v, z],
            np.c_[x + lean * 0.324, y, h * 0.66],
            np.c_[x + lean, y + w * 4, h],
        ],
        axis=1,
    )
    f = (np.arange(count)[:, None, None] * 4 + V([[0, 1, 2], [2, 1, 3]])).reshape(-1, 3)
    c = V([0.332, 0.421, 0.125]) * R(0.63, 1.245, (count, 1))
    c += np.sin(x * 3 + 1.61 * y)[:, None] * [0.061, 0.033, 0.012]
    colors = (c[:, None, :] * V([0.38, 0.48, 0.838, 1.129])[None, :, None]).reshape(
        -1, 3
    )
    add("Grass", "Leaf", p, f, p[:, :, [0, 2]], colors)


def bench(x, y, ang=0):
    with at((x, y, 0), ang):
        for s in [-1, 1]:
            for j in [-0.189, 0.179]:
                pole(
                    "Leg", "Steel", (s * 0.783, j, 0), (s * 0.783, j, 0.422), 0.029, ink
                )
            pole(
                "Leg",
                "Steel",
                (s * 0.783, 0.166, 0.263),
                (s * 0.783, 0.307, 0.957),
                0.026,
                ink,
            )
        for k in range(5):
            gbox(
                "Bench",
                (0, 0.096 * (k - 2), 0.432),
                (1.972, 0.093, 0.041),
                R(0.718, 0.982),
                "Pine",
            )
        for k in range(3):
            gbox(
                "Bench",
                (0, 0.225 + k * 0.026, 0.606 + 0.132 * k),
                (1.971, 0.041, 0.117),
                R(0.571, 0.971),
                "Oak",
                0.005,
                axis(-0.181),
            )
    seats.append([x, y, 0.4525, round(ang * 180 / pi, 5)])


def picnic(p, a=0):
    with at(p, a):
        u, v = np.meshgrid(np.linspace(-1, 1, 94), np.linspace(-1, 1, 82))
        z = 0.019 + 0.016 * (
            np.sin(9 * u + 6 * v) * np.sin(11 * u - 4 * v) + 1
        ) * np.maximum(u**6, v**8)
        c = np.broadcast_to(V([0.694, 0.416, 0.318]), u.shape + (3,)).copy()
        c[(np.abs(u) > 0.866) & (np.abs(u) < 0.922)] = ivory
        c[(np.abs(v) > 0.804) & (np.abs(v) < 0.859)] = honey
        c[np.cos(v * 63) > 0.8] *= 0.631
        fabric("Picnic", np.stack([u * 0.887, v * 0.672, z], 2), "Knit", c, 1, 0.005)
        book((0.247, -0.244, 0.021), -0.416, col=teal)
        mug((-0.176, 0.149, 0.019), -0.513, cream)
        bottle((-0.369, 0.311, 0.024))
        bag((0.524, 0.344, 0.022), -0.316, col=blue)
        fruit = V([-0.512, -0.211, 0.034])
        lathe(
            "Bowl",
            "Enamel",
            fruit,
            [
                (0.002, 0),
                (0.087, 0),
                (0.133, 0.065),
                (0.128, 0.071),
                (0.053, 0.011),
                (0.001, 0.011),
            ],
            ivory,
            37,
        )
        for i in range(4):
            q = (
                fruit + V([0.052 * cos(2.094 * i), 0.052 * sin(2.094 * i), 0.061])
                if i < 3
                else fruit + [0, 0, 0.128]
            )
            lathe(
                "Orchard",
                "Enamel",
                q,
                [
                    (0.042 * cos(z), 0.041 * sin(z))
                    for z in np.linspace(-1.556, 1.526, 13)
                ],
                wine if i % 2 else honey,
                17,
            )
            pole(
                "Stem", "Oak", q + [0, 0, 0.034], q + [0.006, 0, 0.057], 0.003, 0.349, 6
            )
        pen((0.147, -0.209, 0.061), 0.411)
        shoe("Slippers", [-1, -0.486, 0], -0.286, umber)
        shoe("Slippers", [-1.176, -0.411, 0], -0.591, umber)
    details.extend(
        [
            "Picnic",
            "Reader",
            "Mug",
            "Bottle",
            "Tote",
            "Bowl",
            "Orchard",
            "Pen",
            "Slippers",
        ]
    )


def make_meadow():
    land((0.391, 0.47, 0.161))
    hills()
    tree((-3.217, 1.326, -0.021), 7.048, 94)
    tree((7.618, 8.218, -0.036), 6.045, 71)
    tree((4.329, 12.171, -0.04), 4.133, 32)
    grass((-7, 1.275, 8, 9), 23294, True)
    for s in [-1, 1]:
        grass((s * 3.623 - 1.525, -5.45, s * 3.623 + 1.514, 1.44), 6177, True)
    for i in range(76):
        x = R(-4.09, 4.601)
        y = R(1.37, 6.98)
        z = R(0.282, 0.684)
        pole("Shoot", "Leaf", (x, y, -0.021), (x + 0.158, y, z), 0.004, olive, 5)
        for j in range(5):
            pts = V(
                [
                    [0, 0, 0],
                    [0.032, 0.017, 0.02],
                    [0.057, 0, 0.014],
                    [0.028, -0.013, 0.021],
                ]
            ) @ spin(1.256 * j).T + [x + 0.158, y, z]
            add(
                "Bloom",
                "Cotton",
                pts,
                [[0, 1, 2], [2, 3, 0]],
                pts[:, :2],
                ivory if i % 3 else honey,
            )
    # A grazing stop on the footpath. A bag supports a folded scarf.
    bench(-0.811, 0.122)
    bag((-1.529, 0.151, 0.451), 0.233, col=honey)
    book((-0.254, 0.143, 0.451), -0.221, col=wine)
    pen((-0.262, 0.122, 0.491), 0.397)
    bottle((-1.356, -0.019, 0.451))
    keys((-0.452, 0.08, 0.451))
    mug((-0.071, -0.032, 0.451), 0.431, ivory)
    u, v = np.meshgrid(np.linspace(-1, 1, 32), np.linspace(0, 1, 41))
    fabric(
        "Scarf",
        np.stack(
            [
                -1.448 + 0.239 * u,
                0.212 - 0.264 * v,
                0.818 + 0.018 * np.sin(u * 11 - v * 3) - 0.389 * v**4,
            ],
            2,
        ),
        "Knit",
        wine,
        1,
        0.005,
        ([-2, -5], ivory),
    )
    details.extend(["Tote", "Reader", "Pen", "Bottle", "Keys", "Mug", "Scarf"])
    stands.extend([[1.267, 0.129, 180], [0.647, -1.727, 0]])


def make_coast():
    gbox("Dune", (0, -14, -0.086), (198, 34.381, 0.171), (0.684, 0.592, 0.463), "Wall")
    u, v = np.meshgrid(np.linspace(-64, 64, 392), np.linspace(0, 1, 185))
    y = 2.664 + v**2 * 125

    def swell(x, y):
        return (
            np.sin(y * 2.274 + 0.712 * np.sin(x * 0.431) + x * 0.231)
            + 0.374 * np.sin(y * 5.72 - 1.133 * x)
            + 0.231 * np.cos(9.314 * y + 2.134 * x)
        )

    z = -0.179 + 0.131 * swell(u, y) + R(-0.023, 0.023, u.shape)
    fabric("Sea", np.stack([u, y, z], 2), "Water", (0.043, 0.151, 0.214))
    u, v = np.meshgrid(np.linspace(-17, 17, 384), np.linspace(0, 1, 103))
    edge = 2.774 + 0.131 * np.sin(2.121 * u) + 0.197 * np.cos(0.749 * u)
    y = edge + v * 10.053
    wave = swell(u, y)
    crest = np.maximum(0, wave - 0.539)
    z = 0.034 + 0.094 * wave + crest**2 * 0.092 - 0.361 * v**2
    z += R(-0.027, 0.027, z.shape)
    z = np.where(v < 0.06, 0.014 + 0.541 * (z - 0.02) + v * 0.375, z)
    z[0] = -0.021
    foam = np.clip(
        (wave - 0.776) * 1.994
        + 0.136 * np.cos(u * 31 + y * 43)
        + R(-0.194, 0.217, y.shape),
        0,
        1,
    )
    foam = np.maximum(foam, np.maximum(0.01, 1.08 - v * 33) * R(0.181, 0.961, y.shape))
    col = (
        np.array([0.061, 0.264, 0.299]) * (1 - foam[:, :, None])
        + V([0.795, 0.87, 0.901]) * foam[:, :, None]
    )
    fabric("Breakers", np.stack([u, y, z], 2), "Water", col)
    for i in range(236):
        x, y = R(-6, 6), R(1.47, 3.149)
        r = R(0.014, 0.094)
        lathe(
            "Pebble",
            "Earth",
            (x, y, 0.001),
            [(r, -0.008), (0.773 * r, 0.511 * r), (0.051 * r, 0.712 * r)],
            pal[i % 9],
            7,
            R(0, 6),
            0.112,
            stretch=(1, 1.443),
        )
    for s in [-1, 1]:
        for i in range(8):
            lathe(
                "Bluff",
                "Earth",
                (s * (14 + i * 2.74), 18 + i * 1.819, -0.5),
                [(4, 0), (3.471, 1.273), (2.282, 2.256), (0.076, R(2.65, 3.44))],
                grey,
                13,
                i,
                0.189,
                stretch=(1, 1.45),
            )
    grass((-5.824, -2.734, -2.552, 0.877), 4646)
    picnic((-1.161, 0.14, 0), 0.321)
    stands.extend([[1.068, 0.913, 180], [0.061, -1.717, 0]])


def fence(y, span=8, gate=True):
    for x in np.arange(-span, span, 0.154):
        if gate and abs(x) < 0.901:
            continue
        h = 1.028 + R(-0.019, 0.019)
        gbox("Picket", (x, y, h / 2), (0.098, 0.042, h), 0.914, "White")
        gbox(
            "Picket",
            (x, y, h),
            (0.069, 0.041, 0.069),
            0.861,
            "White",
            0.003,
            roll(pi / 4),
        )
    for s in [-1, 1]:
        for x in [0.911, 3.919, 6.881]:
            gbox("Post", (s * x, y, 0.604), (0.132, 0.144, 1.209), cream, "White")
            lathe(
                "Finial",
                "White",
                (s * x, y, 1.206),
                [(0.104, 0), (0.076, 0.051), (0.006, 0.092)],
                ivory,
                4,
                pi / 4,
            )
        for h in [0.273, 0.788]:
            gbox(
                "Bar",
                (s * (span + 0.874) / 2, y + 0.042, h),
                (span - 0.88, 0.071, 0.061),
                0.76,
                "White",
            )


def make_yard():
    land()
    house((0.231, 4.289, -0.006), tone=lightblue)
    house((-10.239, 3.828, 0), tone=cream)
    house((10.128, 4.114, 0), tone=ivory)
    tree((-3.569, 1.761, 0), 7.581, 81)
    tree((4.076, 2.989, 0), 5.872, 61, True)
    tree((6.715, 7.312, 0), 8.317, 88)
    fence(-0.469)
    grass((-7, -2.517, -0.995, 3.713), 8073)
    grass((1.07, -1.736, 7, 3.791), 7141)
    for i in range(-6, 5):
        gbox("Path", (0, 0.878 * i, -0.045), (1.773, 0.868, 0.091), 0.656, "Earth")
    for j in [-1, 1]:
        blooms(
            (j * 1.403, -0.88, 0.001),
            1.564,
            "PotWest" if j < 0 else "PotEast",
            tone=honey if j == 1 else ivory,
        )
    # Rural mailbox with a barrel top and a raised signal.
    with at((1.982, -1.398, 0), -0.134):
        gbox("Mail", (0, 0, 0.552), (0.107, 0.107, 1.104), 0.714, "Oak")
        gbox("Mail", (0, 0, 1.187), (0.242, 0.537, 0.171), blue, "Steel")
        pole("Mail", "Enamel", (0, -0.268, 1.263), (0, 0.267, 1.263), 0.121, blue, 25)
        gbox("Pull", (0, -0.286, 1.321), (0.056, 0.038, 0.016), iron, "Steel")
        gbox("Flag", (0.126, 0, 1.383), (0.027, 0.021, 0.26), wine, "Enamel")
        gbox("Flag", (0.126, -0.034, 1.501), (0.027, 0.097, 0.061), wine, "Enamel")
        pole("News", "Cotton", (0, -0.163, 0.997), (0, 0.256, 0.997), 0.049, cream)
        ring("Band", "Knit", (0, 0.012, 0.997), 0.049, teal, 0.004, axis(pi / 2))
    shoe("Boots", [-0.58, -1.413, 0.002], -0.29, blue)
    shoe("Boots", [-0.413, -1.572, 0.002], -0.623, blue)
    with at((-1.432, -1.564, 0), -0.548):
        lathe(
            "Can",
            "Enamel",
            (0, 0, 0),
            [(0.003, 0), (0.146, 0), (0.139, 0.258), (0.119, 0.29), (0.107, 0.277)],
            teal,
            26,
        )
        pole(
            "Spout",
            "Steel",
            (0.084, 0, 0.116),
            (0.391, 0, 0.356),
            0.044,
            grey,
            14,
            0.022,
        )
        pole(
            "Spout",
            "Steel",
            (0.391, 0, 0.356),
            (0.449, 0, 0.391),
            0.029,
            grey,
            14,
            0.064,
        )
        tube(
            "Handle",
            "Steel",
            [
                (0.148 * cos(t), 0, 0.242 + 0.176 * sin(t))
                for t in np.linspace(0, pi, 18)
            ],
            0.017,
            teal,
            8,
        )
    for r in np.arange(0.29, 0.477, 0.031):
        ring("Hose", "Enamel", (-2.567, -1.118, 0.039), r, forest, 0.014)
    tube(
        "Hose",
        "Enamel",
        [
            (-2.877, -1.111, 0.044),
            (-2.876, -1.469, 0.043),
            (-2.713, -1.987, 0.037),
            (-2.119, -2.001, 0.018),
        ],
        0.014,
        forest,
        8,
    )
    light((0.194, 3.471, 2.049), 1.741, warm, 0.289)
    details.extend(
        ["Can", "Mail", "News", "Boots", "Hose", "PotWest", "PotEast", "Flag"]
    )
    stands.extend([[-0.123, -2.74, 180], [0.236, 0.176, 0]])


def make_cemetery():
    land()
    hills()
    for i, (x, y) in enumerate(
        [
            (-4.481, -1.163),
            (4.731, 2.943),
            (-7.161, 6.169),
            (1.532, 10.726),
            (8.617, 8.881),
        ]
    ):
        tree((x, y, -0.041), R(5.687, 7.381), 53, i % 2)
    for s in [-1, 1]:
        grass((s * 4.552 - 2.767, -0.814, s * 4.552 + 2.767, 8.741), 7102)
    for i in range(-4, 5):
        if i == 0:
            continue
        for j in range(4):
            x, y = i * 1.868 + R(-0.077, 0.077), j * 2.491 + 0.34
            h = R(0.57, 1.118)
            w = R(0.635, 0.91)
            c = V([0.692, 0.695, 0.666]) * R(0.378, 1.086)
            box("Plinth", (x, y, 0.089), (w + 0.198, 0.414, 0.186), c, "Earth", 0.021)
            box("Marker", (x, y, h / 2 + 0.156), (w, 0.187, h), c, "Earth", 0.019)
            if (i + j) % 3:
                t = np.linspace(0, pi, 19)
                for s in [-1, 1]:
                    p = np.stack(
                        [
                            w * 0.5 * np.cos(t) + x,
                            0 * t + y + s * 0.093,
                            h + 0.124 + 0.173 * np.sin(t),
                        ],
                        1,
                    )
                    add(
                        "Crown",
                        "Earth",
                        np.vstack((p, [x, y + s * 0.093, h + 0.126])),
                        [[k, k + 1, 19] for k in range(18)],
                        np.vstack([p[:, [0, 2]], [x, h + 0.126]]),
                        c,
                    )
                t, v = np.meshgrid(t, [-1, 1])
                fabric(
                    "Crown",
                    np.stack(
                        [
                            w * 0.5 * np.cos(t) + x,
                            v * 0.093 + y,
                            h + 0.124 + 0.173 * np.sin(t),
                        ],
                        2,
                    ),
                    "Earth",
                    c,
                )
            if (j + i) % 3 == 0 or i == -1:
                blooms(
                    (x + 0.166, y - 0.334, 0),
                    R(0.872, 1.507),
                    "Flowers",
                    tone=cream if j % 2 else wine,
                )
    gbox("Path", (0, 2, -0.056), (1.417, 16.22, 0.112), 0.61, "Earth")
    bench(2.261, -1.473, 0)
    bag((2.951, -1.462, 0.452), -0.237)
    book((1.683, -1.44, 0.452), -0.441)
    tissue((1.634, -1.402, 0.492), 0.133)
    keys((1.903, -1.533, 0.452), -0.247)
    bottle((1.472, -1.421, 0.452))
    for s in [-1, 1]:
        lathe(
            "Lantern",
            "Steel",
            (-1.868 + s * 0.306, -0.013, 0.003),
            [
                (0.094, 0),
                (0.078, 0.033),
                (0.069, 0.171),
                (0.092, 0.207),
                (0.018, 0.241),
            ],
            brass,
            6,
        )
        pole(
            "Candle",
            "Cotton",
            (-1.868 + s * 0.306, -0.013, 0.243),
            (-1.868 + s * 0.306, -0.013, 0.317),
            0.038,
            cream,
        )
    details.extend(
        ["Flowers", "Tote", "Reader", "Tissue", "Keys", "Bottle", "Lantern", "Candle"]
    )
    stands.extend([[0.089, -2.478, 180], [-0.243, 0.038, 90]])


def make_memorial():
    shell(8.964, 10.827, 3.361, tone=(0.715, 0.661, 0.572), tile=False)
    for x in [-2.43, 2.431]:
        for y in [-3.37, -0.291, 2.841]:
            dome((x, y, 3.333), 2.418, warm, 0.257)
        for y in [-3.938, -2.764, -1.59, -0.416, 0.758]:
            pew(x, y, 2.832, y in [-2.764, 0.758])
    gbox("Pall", (0, -1.163, 0.003), (1.679, 7.887, 0.009), teal, "Coat")
    for s in [-1, 1]:
        for j in [-1, 1]:
            gbox(
                "Bier",
                (s * 0.844, 3.389 + j * 0.263, 0.317),
                (0.104, 0.113, 0.634),
                0.465,
                "Pine",
            )
        desk((s * 2.269, 3.663, 0.793), 0.839, 0.737)
        blooms((s * 2.269, 3.664, 0.793), 1.991, "LilyA" if s == 1 else "LilyB")
        for x in [s * 1.98, s * 2.56]:
            lathe(
                "Candlestick",
                "Steel",
                (x, 3.443, 0.794),
                [
                    (0.064, 0),
                    (0.069, 0.018),
                    (0.018, 0.091),
                    (0.013, 0.227),
                    (0.069, 0.259),
                ],
                brass,
                18,
            )
            pole(
                "Wax", "Cotton", (x, 3.443, 1.048), (x, 3.443, 1.314), 0.042, ivory, 18
            )
    for z, w, d, h in [
        (0.583, 2.301, 0.876, 0.096),
        (0.791, 2.181, 0.811, 0.346),
        (0.968, 2.263, 0.866, 0.079),
        (1.054, 2.121, 0.752, 0.122),
        (1.133, 1.919, 0.639, 0.069),
    ]:
        box("Closed", (0, 3.396, z), (w, d, h), 0.649, "Pine", 0.027, 0, 0.197, 2)
    for x in [-0.763, 0, 0.763]:
        tube(
            "Pulls",
            "Steel",
            [
                (x - 0.237, 2.998, 0.803),
                (x - 0.204, 2.922, 0.775),
                (x + 0.204, 2.922, 0.775),
                (x + 0.237, 2.998, 0.803),
            ],
            0.019,
            brass,
            9,
        )
        blooms((x, 3.406, 1.167), 0.736, "Spray", False, ivory)
    for s in [-1, 1]:
        print_art((s * 3.011, 5.291, 1.986))
        u, v = np.meshgrid(np.linspace(0, 1, 94), np.linspace(0, 1, 51))
        fabric(
            "Drape",
            np.stack(
                [
                    s * (0.206 + 1.747 * u + 0.36 * np.sin(v * pi * 0.966)),
                    5.171 + 0.086 * np.cos(33 * u + 1.374 * v),
                    0.12 + v * 3.239,
                ],
                2,
            ),
            "Knit",
            teal,
        )
        blooms((s * 0.348, 3.375, 1.165), 0.91, "Spray", False, cream)
    light((0, 2.187, 2.741), 1.741, warm)
    book((-1.51, 0.76, 0.453), 0.121)
    tissue((-2.963, 0.784, 0.453))
    bag((1.377, -1.538, 0.454), 0.271)
    details.extend(
        [
            "Hymnal",
            "Tote",
            "Reader",
            "Tissue",
            "Candlestick",
            "Wax",
            "LilyA",
            "LilyB",
            "Spray",
        ]
    )
    stands.extend([[0.135, -2.276, 180], [-0.116, 2.131, 180]])
