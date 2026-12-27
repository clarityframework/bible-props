from craft import *
from outer import column


def goods(s):
    s.jar()
    s.jar("Lime flask", LIME * 0.81)
    for i, color in enumerate((RUSSET, verd, stone * 0.69)):
        s.profile(
            "Tray" + str(i),
            [0, 0, 0],
            [(0.183, 0), (0.204, 0.042), (0.241, 0.117), (0.232, 0.139), (0.221, 0.098)],
            cedar,
            WOOD,
            16,
        )
        for j in range(4):
            s.band("Tray" + str(i), [0, 0, 0], 0.203 + j * 0.011, 0.014 + 0.029 * j, 0.019, DUST, FLAT, 17)
        for j in range(51):
            a = j * 2.37
            r = 0.028 * np.sqrt(j)
            p = V([cos(a) * r, sin(a) * r, 0.204 - 1.97 * r * r + s.r.normal(0, 0.009)])
            s.ball("Tray" + str(i), p, [0.032, 0.032, 0.04], color * s.r.uniform(0.576, 1.37), 7)
    for j, c in enumerate((red, TEAL, stone, cedar * 0.93, ochre, verd)):
        visitor(s, "Guest" + str(j), c, j)


def stall(s, side, t, idx):
    z = stepz(t)
    tint = [V([0.804, 0.551, 0.32]), TEAL, RUSSET, stone * 0.76, red, verd][idx % 6]
    x = side * 3.366
    for d in (-1, 1):
        for f in (-1, 1):
            p = V([x + f * 1.326, -t + d * 1.817, z])
            s.bar("Stall poles", p - Z * 0.633, p + Z * (2.931 - 0.237 * f), 0.073, cedar, WOOD, 9, 0.051)
            if d == 1:
                s.bar("Side braces", p + Z * 2, p + [0, -0.81, 0.742], 0.04, cedar * 0.77, WOOD)
        s.brick("Trestle", [x, -t + d * 1.21, z + 0.36], [1.07, 0.143, 0.721], cedar, WOOD)
    s.awning("Suncloth", [x, -t, z + 2.769], 2.89, 3.91, tint, 0.048, 0.212)
    for j in range(5):
        s.brick(
            "Table boards",
            [x + (j - 2) * 0.225, -t, z + 0.777],
            [0.216, 3.34, 0.088],
            cedar * s.r.uniform(0.61, 1.096),
            WOOD,
        )
    for q in range(5):
        p = V([x - side * 0.177, -t + (q - 2) * 0.623, z + 0.824])
        s.at("Tray" + str((idx + q // 3) % 3), p, s.r.uniform(-pi, pi), 1.07)
        if q % 2 == 0:
            s.at("Jar", p + [side * 0.405, 0, 0], 0, 0.659)
    p = V([x + side * 0.11, -t + 1.99, stepz(t - 1.99)])
    s.at("Lime flask", p, 0.14, 1.515)
    s.at("Jar", p + [side * 0.51, 0.44, 0], 1.52, 1.138)
    s.lamp([x + side * 0.028, -t + 1.531, z + 0.823])
    s.at("Guest" + str(idx % 6), [side * 4.514, -t, z], pi * (side < 0), s.r.uniform(0.956, 1.061))


def make_street():
    s = Site(462)
    goods(s)
    r = s.r
    for j, (t, q) in enumerate(zip(MARKS, MARKS[1:])):
        z = stepz(t)
        w = width(q if q == 600 else t)
        bare = 261 <= t <= 302
        mid = (t + q) * 0.5
        s.brick(
            "Subgrade",
            [0, -mid, z - 1.46],
            [w + 0.16, q - t + 0.009, 2.48],
            DUST * 0.746,
            SOIL if bare else FLAT,
        )
        walk = "Stone grade" if not bare else "Earth grade"
        s.brick(
            walk,
            [0, -mid, z - 0.227],
            [w, q - t, 0.444],
            DUST if bare else stone * 0.654,
            SOIL if bare else FLAT,
        )
        if not bare:
            count = max(1, round((q - t) / 1.0))
            for k in range(count):
                y = -t - (k + 0.5) * (q - t) / count
                n = max(4, round(w / 1.64))
                left = -w * 0.5
                for i in range(n):
                    right = w * 0.5 if i == n - 1 else (i + 1 + r.uniform(-0.183, 0.183)) / n * w - w * 0.5
                    s.brick(
                        "L1000 flag" if 116 <= t <= 131 else "Slabs",
                        [(left + right) / 2, y, z - 0.257],
                        [right - left - 0.009, (q - t) / count - 0.007, 0.514],
                        stone * r.uniform(0.716, 1.021),
                        CUT,
                    )
                    left = right
        for side in (-1, 1):
            s.brick(
                "Verge",
                [side * (w / 2 + 3.813), -mid, z - 0.83],
                [7.6, q - t + 0.004, 1.583],
                DUST * 0.85,
                SOIL if 88 < t < 171 else FLAT,
            )
    for t in range(262, 302, 4):
        for j in range(3):
            s.brick(
                "Stockpiled slabs",
                [-3.261, -t, stepz(t) + 0.252 + j * 0.497],
                [1.04, 2, 0.492],
                s.mat(1),
                CUT,
                r.uniform(-0.13, 0.13),
            )
    # A limestone inspection cover and a stepped podium along the east edge.
    z = stepz(124.0)
    s.brick("Drain lid", [3.23, -124.0, z - 0.062], [0.53, 0.60, 0.15], dark * 2.62, LEDGE)
    for i in range(5):
        s.brick(
            "Podium",
            [4.767 + 0.144 * i, -122, z + 0.125 + i * 0.25],
            [2.051 - 0.288 * i, 3.735 - 0.596 * i, 0.251],
            V([0.644, 0.41, 0.292]),
            CUT,
        )
    s.brick("Podium cap", [5.34, -122, z + 1.373], [0.9, 1.35, 0.25], stone * V([0.898, 0.707, 0.652]), CUT)
    for side in (-1, 1):
        for j, t in enumerate(np.arange(76, 204, 9.89)):
            x = side * 8.977
            w = r.uniform(6.91, 8.117)
            d = r.uniform(7.21, 8.498)
            h = r.uniform(3.32, 5.12)
            z = stepz(t)
            if side > 0 and abs(t - 122) < 8:
                continue
            s.building(
                "Shop",
                [x, -t, z],
                w,
                d,
                h,
                r.uniform(0.774, 1.081),
                100 < t < 158,
                front=(1 if t > 123 else -1),
            )
            s.brick("Shutter", [x - side * w / 2, -t, z + 1.202], [0.084, 2.32, 2.324], cedar * 0.428, WOOD)
            for u in (-1, 1):
                s.brick(
                    "Shop jamb",
                    [x - side * w / 2, -t + 1.316 * u, z + 1.324],
                    [0.36, 0.312, 2.673],
                    s.mat(),
                    CUT,
                )
            s.brick("Shop lintel", [x - side * w / 2, -t, z + 2.54], [0.42, 3.282, 0.367], cedar, WOOD)
            if j % 3 == 1:
                s.building("Loft", [x, -t - 0.592, z + h + 0.26], w * 0.751, d * 0.711, 3.0, 1.0, False)
            if j % 2:
                s.vine(V([x - side * w / 2, -t - 0.958, z + h]), num=23)
        for j, t in enumerate([105.6, 112.5, 118.52, 128.3, 135.66, 143.13, 152.2]):
            if side > 0 and j == 2:
                continue
            stall(s, side, t + (1.361 if side > 0 else 0), j + (side > 0) * 2)
    for i in range(33):
        t = r.uniform(99, 160)
        if abs(t - 128) < 2.627 or abs(t - 123) < 1.232:
            continue
        s.at(
            "Guest" + str(i % 6),
            [r.choice([-1.0, 1.0]) * r.uniform(1.22, 2.166), -t, stepz(t)],
            r.uniform(-pi, pi),
            r.uniform(0.83, 1.072),
        )
    for n in range(10):
        t = 90 + n * 3
        for side in (1, -1):
            s.at("Jar", [side * 4.1, -t, stepz(t)], n, r.uniform(0.8, 1.45))
    # The pool is a local approximation, adjoining the wide end of the route.
    p = V([0.0, -611.0, stepz(600.0) - 2.63])
    s.brick("Water", p, [37.86, 19.84, 0.32], [0.077, 0.185, 0.149], 15)
    for i in range(11):
        s.brick(
            "Pool steps",
            [0, -600.0 - i * 0.519, stepz(600.0) - 0.16 - i * 0.227],
            [37, 0.52, 0.32],
            s.mat(),
            CUT,
        )
    for sign in [-1, 1]:
        s.brick("Pool bank", p + [19.2 * sign, 0, -1.07], [1.57, 22.08, 6.38], stone)
    s.brick("Pool bank", p + [0, -10.56, -1.07], [39.56, 1.17, 6.38], stone)
    return s.attach(ORIGIN, twist)
