"""A reading of 1 Kgs 6–7. Distances here are in cubits, Z up."""

from sitekit import *
from tents import lamp, ark


def front(s):
    for x in (-6.76, 6.76):
        c = V([x, -7, 0])
        with s.group("shaft"):
            s.count("pillars")
            s.post(x, -7, 0, 18, 6 / pi, "bronze", 64)
        with s.group("capital"):
            s.spin(
                c + 18 * Z,
                Z,
                [
                    (0, 1.95),
                    (0.24, 2.19),
                    (0.41, 2.03),
                    (0.81, 2.22),
                    (1.43, 2.38),
                    (2.49, 2.21),
                    (2.85, 1.9),
                    (3.42, 2.04),
                    (4.55, 2.64),
                    (4.81, 2.84),
                    (5, 2.81),
                    (5, 0),
                ],
                "bronze",
                36,
            )
            for z, r in [
                (0.115, 2.04),
                (0.459, 2.13),
                (0.802, 2.21),
                (1.245, 2.355),
                (1.789, 2.382),
                (2.382, 2.241),
                (2.915, 1.99),
            ]:
                s.ring(c + (18 + z) * Z, Z, r, 0.064, "brass", 26, 4)
                s.count("chains")
            for j in range(16):
                a = j * pi / 8
                t = np.linspace(0, 1, 7)
                r = np.array([2.36, 2.38, 2.24, 2.07, 2.36, 2.67, 2.991])
                w = 0.185 * np.sin(pi * t) ** 0.57
                pts = []
                for k in (-1, 0, 1):
                    G = a + k * w
                    R = r - 0.103 * abs(k)
                    pts.append(
                        c + np.stack((np.cos(G) * R, np.sin(G) * R, 19 + t * 4), 1)
                    )
                s.panel(pts, "brass")
        with s.group("pomegranates"):
            for j in range(200):
                a = tau * j / 100
                s.oval(
                    c + V([2.399 * cos(a), 2.399 * sin(a), 19.24 + 0.552 * (j // 100)]),
                    [0.073, 0.073, 0.114],
                    "bronze",
                    n=6,
                    b=3,
                )
                s.count("fruit")


def bull(s, p, d):
    first = len(s.parts)
    R = rz(d)

    def pos(x, y, z):
        return p + R @ V([x, y, z])

    def lump(x, y, z, L, W, H):
        s.oval(pos(x, y, z), (L, W, H), "bronze", R, n=10, b=6)

    lump(0, 0, 1.73, 1.409, 0.584, 0.686)
    lump(1.08, 0, 2.01, 0.673, 0.481, 0.704)
    lump(1.62, 0, 2.184, 0.452, 0.428, 0.534)
    lump(1.934, 0, 1.921, 0.297, 0.325, 0.258)
    for t in (-1, 1):
        for a in (-0.939, 0.815):
            s.rod(
                pos(a, t * 0.326, 1.597),
                pos(a * 1.093, t * 0.327, 0.035),
                0.222,
                "bronze",
                7,
                0.098,
            )
            s.rod(
                pos(a * 1.093, t * 0.327, 0),
                pos(a * 1.093, t * 0.327, 0.202),
                0.132,
                "bronze",
                7,
                0.101,
            )
        s.rod(
            pos(1.504, t * 0.257, 2.423),
            pos(1.71, t * 0.721, 2.799),
            0.102,
            "brass",
            7,
            0.009,
        )
        s.oval(pos(1.882, t * 0.335, 2.266), [0.052] * 3, "brass", n=6, b=4)
    s.count("oxen")
    s.replace(first, "support", p, d)


def sea(s):
    c = V([-14, -27, 0])
    with s.group("twelve-oxen"):
        for d in np.arange(4) * pi / 2:
            for t in (-1, 0, 1):
                bull(s, c + rz(d) @ V([2.398, t * 1.52, 0]), d)
    p = c + Z * 2.405
    with s.group("sea"):
        s.spin(
            p,
            Z,
            [
                (0, 0),
                (0, 3.295),
                (0.418, 3.423),
                (1.109, 3.821),
                (2.22, 4.404),
                (3.49, 4.714),
                (4.2, 15 / pi),
                (4.478, 15 / pi),
                (4.821, 5),
                (5, 5),
                (5, 5 - 1 / 6),
                (4.8, 4.779),
                (4.54, 4.62),
                (3.431, 4.536),
                (2.263, 4.245),
                (1.113, 3.64),
                (0.175, 3.109),
                (0.175, 0),
            ],
            "bronze",
            80,
        )
    with s.group("sea-detail"):
        s.spin(p + 4.62 * Z, Z, [(0, 0), (0, 4.659)], "water", 72)
        for z in (0.41, 1.16, 4.146, 4.631, 4.803):
            r = np.interp(
                z, [0.41, 1.16, 4.146, 4.631, 4.803], [3.422, 3.857, 4.783, 4.89, 4.979]
            )
            s.ring(p + Z * z, Z, r, 0.069, "brass", 58, 5)
        for j in range(60):
            a = j * tau / 60
            s.oval(
                p + 4.891 * Z + 4.992 * V([cos(a), sin(a), 0]),
                (0.131, 0.17, 0.204),
                "brass",
                rz(a),
                n=7,
                b=4,
            )


def stands(s):
    for side in (-1, 1):
        for j in range(5):
            x = side * 25
            y = -4.4 + j * 7
            with s.group("carts"):
                s.B(x, y, 1.04, 3.73, 3.87, 1.52, "bronze")
                for z in (1.206, 2.369):
                    s.B(x, y, z, 4, 4, 0.129, "brass")
                s.post(x, y, 2.50, 0.50, 1.728, "bronze", 20)
                s.count("stands")
                for a in (-1, 1):
                    s.rod(
                        [x - 1.927, y + a * 1.21, 0.75],
                        [x + 1.927, y + a * 1.21, 0.75],
                        0.166,
                        "brass",
                        7,
                    )
                    for b in (-1, 1):
                        p = V([x + b * 1.934, y + a * 1.21, 0.75])
                        s.ring(p, X, 0.67, 0.08, "bronze", 16, 6)
                        for theta in np.arange(4) * pi / 4:
                            e = 0.656 * V([0, cos(theta), sin(theta)])
                            s.rod(p - e, p + e, 0.037, "brass", 5, caps=False)
                        s.count("wheels")
            with s.group("basins"):
                s.spin(
                    [x, y, 3],
                    Z,
                    [
                        (0, 1.342),
                        (0.253, 1.534),
                        (1.004, 1.868),
                        (1.148, 2),
                        (1.283, 2),
                        (1.27, 1.89),
                        (0.32, 1.33),
                        (0.128, 0),
                    ],
                    "bronze",
                    20,
                )
                s.count("basins")


def sanctuary(s):
    with s.group("pavement"):
        first = len(s.parts)
        s.paving(0, 1, 0, 65, 88, "chalk", 4.65)
        s.replace(first, "paving")
    with s.group("porch"):
        s.B(0, -5, -0.16, 20, 10, 0.16, "cream")
    with s.group("house"):
        # Measured to the inside of the lining. Rooms occupy y=[0,40],[40,60].
        s.B(0, 30, -0.099, 20, 60, 0.099, "gold")
        s.wall(0, -0.43, 0, 23, 30, 9, 16, 0.86, "cream")
        s.wall(0, 40, 0, 20, 20, 6, 13, 0.208, "gold")
        s.B(0, 60.74, 0, 22, 1.48, 30, "gold")
        s.B(0, 30, 30, 23, 62, 1.34, "cedar")
        s.B(0, 50, 20, 20, 20, 0.56, "gold")
        for a in (-1, 1):
            x = 10.68 * a
            s.B(x, 30, 0, 1.36, 60, 19.5, "gold")
            s.B(x, 30, 25.5, 1.36, 60, 4.5, "gold")
            for y in np.arange(0, 61, 6):
                s.B(x, y, 19.5, 1.36, 3.68 if 0 < y < 60 else 1.84, 6, "gold")
                if y < 60:
                    for k in (-0.72, 0, 0.72):
                        s.B(x, y + 3 + k, 19.5, 0.22, 0.124, 6, "cedar")
            for y in range(2, 60, 4):
                s.B(a * 9.898, y, 0, 0.239, 0.253, 19.6, "cedar")
                for z in (1.024, 11.2, 18.11):
                    s.B(a * 9.84, y, z, 0.138, 4, 0.38, "brass")
                for i in range(7):
                    theta = (i - 3) * 0.452
                    p = V([a * 9.785, y, 7])
                    s.rod(
                        p,
                        p + V([0, sin(theta) * 1.647, cos(theta) * 2.32]),
                        0.158,
                        "brass",
                        5,
                        0.027,
                        caps=False,
                    )
                s.post(a * 9.81, y, 1.52, 5.64, 0.141, "brass", 6)
        for y in np.arange(1.0, 60, 3.5):
            s.B(0, y, 29.366, 20, 0.669, 0.696, "cedar")
    with s.group("front"):
        s.B(0, -5, 23, 22, 11, 1, "cedar")
        s.B(0, -5, 24, 22.7, 11.69, 1.02, "cream")
        for z in (16.17, 16.71, 25.43, 28.4, 30.35):
            s.B(0, -1, z, 23.64, 0.682, 0.44, "brass")
        for d in (-1, 1):
            for j in range(6):
                s.B(d * 7.91, -1.03, j * 2.681, 6.78, 0.497, 2.661, "cream", 0.064)
            s.B(d * 4.712, -1.41, 0, 0.583, 0.532, 16.054, "gold")
            s.B(d * 4.41, 2.19, 0, 0.36, 4.38, 15.94, "cedar")
            s.B(d * 4.41, 37.65, 0, 2.83, 0.283, 13.46, "gold")
    for level, w in enumerate((5, 6, 7)):
        with s.group("chambers-" + str(level)):
            z = 5 * level
            for a in (-1, 1):
                x = a * (11.36 + w / 2)
                s.B(x, 30, z, w, 60, 0.258, "cedar")
                for j in range(0, 61, 10):
                    s.B(x, j, z, w, 0.46, 5, "stone")
                s.B(a * (11.36 + w + 0.312), 30, z, 0.624, 60, 5, "cream")
                for j in range(10):
                    s.B(
                        a * (11.99 + w), 3 + j * 6, z + 1.9, 0.044, 1.824, 1.84, "cedar"
                    )
                s.B(x, 30, z + 4.63, w + 1.59, 61, 0.37, "stone")
            s.B(0, 61.5 + w / 2, z, 23, w, 5, "cream")
    with s.group("great-figures"):
        for a in (-1, 1):
            c = V([5 * a, 50, 0])
            s.spin(c, Z, [(0, 1.25), (4, 0.82), (7, 1.446), (8, 0.688)], "gold", 14)
            s.oval(c + 9 * Z, [0.969, 0.907, 1], "gold", n=16, b=10)
            for d in (-1, 1):
                for i in range(7):
                    p = c + Z * (6.719 - 0.52 * i)
                    t = p + X * d * (5 - 0.24 * i) + Z * (2 + 0.14 * i)
                    s.quad(p, t, t - 0.49 * Z, p - 1.3 * Z, "gold")
    ark(s, 0, 50, 0)
    with s.group("nave"):
        for d in (-1, 1):
            for j in range(5):
                lamp(s, d * 6.49, 6 + j * 6.65, 0, 5.49, False)
                s.count("stands-light")
        s.B(0, 34, 0, 2.82, 2.25, 3.211, "gold")
        for z in (0.15, 2.77, 3.19):
            s.B(0, 34, z, 3.06, 2.46, 0.171, "brass")
        for h in (11.21, 11.94, 12.7):
            for i in range(41):
                f = i / 40
                s.ring(
                    [-3 + 6 * f, 39.481, h - 1.68 * sin(pi * f)],
                    Y if i % 2 else Z,
                    0.118,
                    0.027,
                    "gold",
                    8,
                    4,
                )


def temple(cubit=0.4572, seed=8):
    s = Court("temple", cubit, seed)
    s.ground("judean_desert", 56, 86, 358)
    sanctuary(s)
    front(s)
    sea(s)
    stands(s)
    s.at("outside", (41, -74, 28), (0, 3, 10), 56)
    s.at("inside", (1.051, 2.18, 4.352), (0, 28, 8.739), 86, 4.1)
    s.at("sea", (-4.3, -39.45, 7.65), (-14, -27, 3.594), 56)
    s.at("lily", (1.79, -16.42, 17.4), (6.82, -7, 20.17), 44)
    return s.finish((3.71, -11, 0))
