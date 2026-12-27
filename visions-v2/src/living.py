"""Symbolic silhouettes in the depth of the cloud and sea."""

from plumes import *

FUR = 10
OX = V([0.184, 0.065, 0.017])
LION = V([0.52, 0.225, 0.047])
BROWN = V([0.118, 0.055, 0.029])
IRON = V([0.151, 0.16, 0.149])


def mask(s, n, base, angle, r, kind, c, bright=False):
    R = yaw(angle)

    def m(offset):
        return base + V(offset) @ R * r

    def orb(loc, d, col, j=12, k=FUR):
        Scene.ball(s, n, k, m(loc), V(d) * r, col, angles=R, n=j)

    def stick(a, b, d, u, col, k=FUR):
        s.bar(n, m(a), m(b), r * d, col, k, 12, r * u)

    if kind == "human":
        orb([0, 0, 0], [0.439, 0.513, 0.641], IVORY, 22, PURE)
        return
    if kind == "eagle":
        orb([0, 0, 0.021], [0.523, 0.565, 0.553], IVORY if bright else c)
        stick([0, -0.489, 0], [0, -1.055, -0.178], 0.276, 0.064, BRASS, GOLD)
        stick([0, -1.055, -0.178], [0, -0.981, -0.37], 0.077, 0.005, BRASS, GOLD)
        return
    bear = kind == "bear"
    monster = kind == "iron"
    ox = kind == "ox"
    cat = kind in ["lion", "leopard"]
    if kind == "lion":
        for j, a in enumerate(lin(0, 2 * pi, 38)[:-1]):
            t = V([-sin(a), 0, cos(a)])
            q = V([0.644 * cos(a), -0.058, 0.714 * sin(a)])
            h = 1.586 + 0.134 * sin(5 * a) + 0.191 * sin(a * 21)
            tail = q * h + [0.11 * cos(a * 3), 0.313, -0.378]
            # Taper curled locks twice, changing tangent towards the breast.
            for m0 in range(4):
                center = (
                    q + t * (m0 - 1.5) * 0.089 - Y * (0.133 + 0.115 * sin(a * 23 + m0))
                )
                middle = (
                    0.554 * center
                    + 0.446 * tail
                    - Y * 0.076
                    + t * 0.137 * cos(7 * a - m0 * 0.19)
                )
                tone = OX * s.r.uniform(0.266, 1.397)
                stick(center, middle, 0.137, 0.072, tone)
                stick(middle, tail + t * (m0 - 1.5) * 0.092, 0.072, 0.004, tone * 0.844)
            orb(q, [0.261, 0.31, 0.247], OX * s.r.uniform(0.47, 1.072))
    orb([0, 0.04, 0], [0.781 if monster else 0.611, 0.679, 0.673], c, 24)
    snout = 1.067 if bear else 1.046 if ox or monster else 0.972
    for u in [-1, 1]:
        cheek = V([u * 0.362, -0.403, -0.112])
        orb(cheek, [0.203, 0.198, 0.293], c * 0.843)
        if cat and not bright:
            for i in range(7):
                o = cheek + [0, -0.09, 0.149 - i * 0.052]
                stick(
                    o,
                    o + [0.29 * u, 0.069, -0.214 - 0.075 * sin(i)],
                    0.098,
                    0.003,
                    c * (1.0 - 0.041 * i),
                )
        orb(
            [0.451 * u, 0.071, 0.485 if not ox else 0.205],
            [0.147, 0.134, 0.193 if not bear else 0.141],
            c * 0.7,
        )
        if not bright:
            orb([0.46 * u, -0.041, 0.515], [0.079, 0.03, 0.088], c * 0.23)
            # Recess the eye in a shaded orbit and end the lid at the temple.
            orb([u * 0.238, -0.595, 0.114], [0.117, 0.054, 0.055], INK, 14)
            orb([u * 0.224, -0.633, 0.114], [0.058, 0.021, 0.036], BRASS * 0.871, 12)
            orb([u * 0.226, -0.653, 0.114], [0.024, 0.008, 0.029], INK, 9)
            stick(
                [u * 0.076, -0.673, 0.141],
                [u * 0.371, -0.538, 0.268],
                0.049,
                0.111,
                c * 0.747,
            )
            stick(
                [u * 0.12, -0.617, 0.096],
                [u * 0.324, -0.583, 0.023],
                0.041,
                0.02,
                c * 0.341,
            )
        if ox:
            stick(
                [u * 0.421, 0.02, 0.318],
                [u * 1.109, 0.162, 0.703],
                0.156,
                0.085,
                BRASS,
                GOLD,
            )
            stick(
                [u * 1.109, 0.162, 0.703], [u * 1.237, 0.031, 1.09], 0.087, 0.007, IVORY
            )
    if cat or bear:
        stick(
            [0, -0.443, 0.168],
            [0, -snout + 0.095, -0.142],
            0.162,
            0.222,
            c * (1.147 if cat else 1.543),
        )
        tone = c * 0.65 + IVORY * (0.325 if cat else 0.12)
        orb([0, -0.715, -0.391], [0.318, 0.306, 0.193], INK * 1.26)
        orb([0, -0.671, -0.529], [0.302, 0.333, 0.136], tone * 0.844)
        for u in [-1, 1]:
            orb([u * 0.162, -0.802, -0.242], [0.197, 0.228, 0.169], tone, 18)
            stick(
                [u * 0.198, -0.984, -0.33],
                [u * 0.184, -1.015, -0.486],
                0.048,
                0.009,
                IVORY * 0.667,
            )
            stick([0, -1.001, -0.358], [u * 0.207, -0.993, -0.364], 0.021, 0.01, INK)
            if cat:
                for i in range(7):
                    a = V(
                        [
                            u * (0.144 + 0.052 * (i % 3)),
                            -1.005 + 0.026 * (i % 3),
                            -0.275 + 0.02 * i,
                        ]
                    )
                    orb(a, [0.0135, 0.018, 0.012], OX, 6)
                    stick(
                        a,
                        a
                        + [
                            u * (0.471 + 0.067 * cos(i * 6.314)),
                            -0.095,
                            -0.191 + 0.058 * i,
                        ],
                        0.0057,
                        0.001,
                        IVORY * 0.754,
                    )
        orb([0, -snout, -0.112], [0.173, 0.104, 0.089], INK * 1.461, 16)
        for u in [-1, 1]:
            stick(
                [u * 0.141, -snout, -0.078],
                [0, -snout - 0.061, -0.217],
                0.067,
                0.028,
                INK,
            )
    else:
        orb([0, -0.501, -0.187], [0.432, 0.52, 0.287], c * 1.06, 18)
        orb([0, -snout, -0.105], [0.306, 0.125, 0.135], INK * 1.92, 14)
        if not bright:
            orb([0, -0.579, -0.534], [0.436, 0.411, 0.135], c * 0.43)
    if bear:
        for i in range(3):
            for j in range(5):
                a = V(
                    [
                        0.142 * (i - 1) + 0.101 * (i - 1) * j,
                        -1.012 - 0.083 * j,
                        -0.428 - 0.011 * j * j,
                    ]
                )
                b = a + [0.101 * (i - 1), -0.083, -0.011 * (2 * j + 1)]
                stick(a, b, 0.032, 0.031, stone)
    if monster:
        for j in range(10):
            a = (j - 4.5) * 0.269
            p = V([0.753 * sin(a), -0.163, 0.69 * cos(a)])
            q = p + [0.377 * sin(a), 0.087, 0.553 * (0.63 + 0.367 * cos(4 * a))]
            tip = q + [0.372 * sin(a), 0.576, 0.386 + 0.249 * cos(3 * a)]
            stick(p, q, 0.111, 0.071, BRASS * 0.73, BRONZE)
            stick(q, tip, 0.075, 0.002, stone * 0.673, BRONZE)
        for j in range(9):
            p = V([(j - 4) * 0.085, -1.091 + j * 0.0001, -0.205])
            stick(
                p,
                p + [0.003, -0.05, -0.251 - 0.084 * cos(j * pi)],
                0.057,
                0.006,
                IRON * 2.86,
                BRONZE,
            )
    if kind == "leopard":
        for i in range(33):
            a = s.r.uniform(0.6, 2.511)
            b = s.r.uniform(-0.48, 1.4)
            orb(
                [
                    0.624 * cos(a) * cos(b),
                    0.04 - 0.681 * sin(a) * cos(b),
                    0.67 * sin(b),
                ],
                [0.057, 0.049, 0.043],
                INK,
                6,
            )


def four(s):
    n = "Creature"
    p = V([0, 0, 3.048])
    s.cloth(
        n,
        p - Z * 2.491,
        2.91,
        [
            (0, 0.146, 0.136, 0, 0),
            (0.055, 0.151, 0.14, 0, 0),
            (0.431, 0.113, 0.114, 0, 0),
            (0.801, 0.169, 0.161, 0, 0),
            (0.87, 0.111, 0.121, 0, 0),
        ],
        AZURE,
    )
    for j, (a, kind, c) in enumerate(
        [
            (0, "human", IVORY),
            (-pi / 2, "lion", LION),
            (pi / 2, "ox", OX),
            (pi, "eagle", IVORY),
        ]
    ):
        mask(s, n, p + V([0, -0.337, 0.181]) @ yaw(a), a, 0.519, kind, c, True)
    s.ball(n, p + 0.179 * Z, [0.44, 0.438, 0.424], gold, 28, HALO)
    s.disk(n, p + 4.4 * Y + 0.34 * Z, 1.948)
    for sign in [-1, 1]:
        s.wing(
            n, "raised", [sign * 0.31, 0.126, 2.63], sign, 0.527, 1.232, PEARL, 0.039
        )
        s.wing(
            n, "cover", [sign * 0.27, -0.39, 2.514], sign, -1.237, 0.806, NIGHT, -0.142
        )
        s.bar(
            n,
            [0.183 * sign, 0, 0.78],
            [0.183 * sign, 0.004, 0.189],
            0.082,
            BRASS,
            BRONZE,
        )
        s.ball(
            n, [0.183 * sign, -0.047, 0.107], [0.115, 0.211, 0.106], BRASS, 14, BRONZE
        )
    for j in range(2):
        center = V([-2.486 if not j else 2.486, 0.17, 1.123])
        s.circle("Rims", center, 1.038, BRASS, GOLD, 0.076)
        s.circle("Rims", center, 1.031, BRASS, GOLD, 0.047, ratio=0.437)
        for a in lin(0, 2 * pi, 24)[:-1]:
            q = V([cos(a), 0, sin(a)])
            s.ball(
                "Rims", center + q * 1.031 - Y * 0.054, [0.063, 0.057, 0.071], IVORY, 9
            )
    s.point([0, -0.987, 3.516], IVORY, 7.825)
    s.brick("Pavement", [0, 0, -0.26], [24, 24, 0.518], AZURE)
    s.observer([-4.2, -1.316, 0])


def wild(s, j):
    n = "Wild" + str(j)
    kind = ["lion", "bear", "leopard", "iron"][j]
    c = [LION, BROWN, LION * 0.872, AZURE * 0.414][j]

    def meat(o, d, l=1.0):
        s.ball(n, o, d, c * l, 18, FUR)

    meat([0, 0.234, 1.713], [1.598, 1.692, 1.986], 0.61)
    meat([0, -0.152, 2.871], [1.306, 1.436, 1.43], 0.793)
    for u in [-1, 1]:
        bias = 0.623 if j == 1 and u > 0 else 0.0
        shoulder = V([1.09 * u, -0.64, 2.689 + bias])
        elbow = V([1.293 * u, -0.995, 1.743 + bias])
        paw = V([(1.423 + 0.1 * j) * u, -2.048, 0.452 + 1.22 * bias])
        meat(shoulder, [0.722, 0.844, 0.989], 0.894)
        s.bar(n, shoulder, elbow, 0.631, c * 0.804, FUR, 14, 0.561)
        meat(elbow, [0.586, 0.547, 0.583], 0.752)
        s.bar(n, elbow, paw, 0.562, c * 0.722, FUR, 14, 0.399)
        for d in range(4):
            meat(
                paw + V([0.203 * (d - 1.5), -0.148, 0.021]), [0.138, 0.462, 0.29], 0.913
            )
    if j == 2:
        for u in [-1, 1]:
            for tier in range(2):
                pos = V(
                    [
                        u * (1.163 - 0.543 * tier),
                        -0.941 + 0.555 * tier,
                        3.561 + 1.288 * tier,
                    ]
                )
                s.bar(
                    n, [pos[0] * 0.4, 0, 2.941], pos, 0.512, c * 0.732, FUR, 13, 0.448
                )
                mask(s, n, pos, 0.37 * u * (1.4 - tier), 0.869, kind, c)
            s.wing(
                n,
                "high",
                [u * 0.974, 0.46, 3.754],
                u,
                0.558,
                1.426,
                PEARL,
                0.174,
                False,
            )
            s.wing(
                n, "low", [u * 1.073, 0.674, 2.618], u, 0.016, 1.55, NIGHT, 0.245, False
            )
        for i in range(211):
            a = s.r.uniform(-2.934, -0.257)
            z = s.r.uniform(-1.234, 1.22)
            p = V(
                [
                    1.604 * cos(a) * cos(z),
                    0.226 + 1.696 * sin(a) * cos(z),
                    1.724 + 1.997 * sin(z),
                ]
            )
            s.ball(n, p, [0.082, 0.067, 0.084], INK, 6, FUR)
    else:
        mask(
            s,
            n,
            V([0.15 if j == 1 else 0, -1.087, 4.061]),
            0,
            1.711 if j != 3 else 1.676,
            kind,
            c,
        )
        if j == 0:
            for u in (-1, 1):
                s.wing(
                    n,
                    "eagle",
                    [u * 1.146, 0.941, 3.298],
                    u,
                    0.689,
                    1.667,
                    PEARL,
                    0.161,
                    False,
                )
        elif j == 1:
            for i in range(159):
                a = s.r.uniform(-2.88, -0.196)
                h = s.r.uniform(-0.71, 0.873)
                p = V(
                    [
                        1.628 * cos(a) * cos(h),
                        0.2 + 1.681 * sin(a) * cos(h),
                        1.673 + 2.07 * sin(h),
                    ]
                )
                s.bar(n, p, p - Z * 0.455, 0.084, BROWN * 0.677, FUR, 6, 0.001)
        else:
            for u in [-1, 1]:
                for i in range(9):
                    t = i * 0.277
                    s.bar(
                        n,
                        [0.945 * u, 0.422, 1.535 + t],
                        [(2.745 - 0.057 * i) * u, 1.379, 2.26 + t],
                        0.29,
                        AZURE * 0.6,
                        FUR,
                        9,
                        0.004,
                    )


def deep(s):
    for i in range(4):
        wild(s, i)
    x, y = np.meshgrid(lin(-51, 51, 336), lin(-39, 71, 351))
    h = 0.42 * sin(0.868 * x + 1.2 * y) + 0.21 * sin(1.76 * y - 0.228 * x)
    s.grid("Spindrift", OCEAN, xyz(x, y, h), x, y, V([0.027, 0.095, 0.106]))
    s.brick(
        "Witness ledge",
        [-9.716, -14.661, -0.366],
        [4.233, 3.169, 3.11],
        V([0.133, 0.092, 0.055]),
        DARK,
        0.181,
    )
    s.observer([-8.426, -13.734, 1.189])
    for i in range(57):
        x, y = s.r.uniform([-25, -25], [-9.11, -12.81])
        s.solid(
            "Rocks",
            DARK,
            [x, y, -0.188],
            s.r.uniform([1.0, 2.0, 1.1], [4.0, 6.0, 3.29]),
            s.r.uniform(-1.4, 1.0),
            V([0.143, 0.126, 0.108]),
            rough=0.096,
            n=2,
        )
