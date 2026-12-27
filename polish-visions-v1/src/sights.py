from terrain import *
from observer import witness

BRASS = V([0.968, 0.562, 0.184])
COLD = V([0.062, 0.117, 0.206])
FLOW = 18
bronze_tint = V([0.204, 0.081, 0.017])


def post(s, n, x, y, z, h, r, c):
    s.profile(
        n,
        [x, y, z],
        [
            (1.368 * r, 0),
            (1.374 * r, 0.076 * h),
            (1.036 * r, 0.083 * h),
            (r, 0.136 * h),
            (0.821 * r, 0.789 * h),
            (0.951 * r, 0.823 * h),
            (1.437 * r, 0.964 * h),
            (1.436 * r, h),
        ],
        c,
        FLAT,
        24,
        0.039,
    )
    for a in [0.086, 0.154, 0.778, 0.834, 0.948]:
        s.band(
            n,
            [x, y, z],
            r * (1.055 if a < 0.78 else 1.336),
            a * h,
            0.019 * h,
            BRASS,
            GOLD,
            24,
        )


def tongue(s, rng, name, pos, h, width, drift, fire=FLOW):
    a, t = np.meshgrid(lin(0, 2 * pi, 7), lin(0, 1, 10))
    phase = rng.uniform(0, 2 * pi)
    t2 = t * t
    w = (0.847 + 0.36 * sin(2 * a + 0.8 * t + phase)) * (0.49 + 0.94 * sin(pi * t) ** 0.7) * (
        1 - t
    ) ** 0.814 + 0.018
    x = width * (w * cos(a) + t * 0.619 * sin(9.21 * t + phase) + t2 * 0.879 * cos(phase))
    y = width * (0.765 * w * sin(a) + 0.51 * sin(7.311 * t + phase) * t) - drift * (t**1.273)
    z = t * h
    # Height in the red channel, fuel value in the second. Both remain
    # meaningful warm colours in a standard viewer with no custom shader.
    v = 0.042 + rng.uniform(0, 0.162)
    color = xyz(1 - 0.684 * t, 0.035 + v * (1 - t), 0.004 + (1 - t) * 0.012)
    s.grid(name, fire, xyz(x, y, z) + pos, a, t, color)


def hoop(s, key, p, u, v, r, width, c=gold, k=GOLD, n=72):
    w = np.cross(u, v)
    a, b = np.meshgrid(lin(0, 2 * pi, n), lin(0, 2 * pi, 10))
    q = (
        p
        + (r + width * cos(b))[..., None] * (cos(a)[..., None] * u + sin(a)[..., None] * v)
        + width * sin(b)[..., None] * w
    )
    s.grid(key, k, q, a, b, c)


def doors(s, l):
    count = 17
    for j in range(count):
        h = (j + 1) * 0.156
        p = V([0, -7.071 + j * 0.555, h * 0.5 - 0.022])
        w = 9.663 - j * 0.122
        s.brick("Flight", p, [w, 0.567, h + 0.044], stone * (0.33 + 0.036 * (j % 4)), CUT)
        if l >= 3:
            for t in range(8):
                x0 = -w * 0.5 + (t + 0.5) * w / 8
                s.brick(
                    "Treads",
                    [x0, p[1], h + 0.006],
                    [(w - 0.144) / 8, 0.522, 0.028],
                    stone * s.r.uniform(0.44, 0.763),
                    CUT,
                )
        if l > 1:
            s.brick(
                "Nosing",
                p + [0, -0.292, h * 0.5 - 0.021],
                [w + 0.023, 0.052, 0.061],
                BRASS * 0.422,
                BRONZE,
            )
            for side in (-1, 1):
                s.brick(
                    "Curb",
                    p + [side * (w / 2 - 0.247), 0, h * 0.5 + 0.074],
                    [0.427, 0.549, 0.206],
                    marble * 0.752,
                    CUT,
                )
    s.brick("Footing", [0, -10, -0.407], [12.444, 5.461, 0.814], stone * 0.372, CUT)
    s.brick("Sill", [0, 3.12, 1.25], [9.211, 2.133, 2.812], marble * 0.526, CUT)
    for sign in (-1, 1):
        post(s, "Jamb", sign * 3.073, 2.669, 2.622, 5.211, 0.393, COLD)
        n = "Door west" if sign < 0 else "Door east"
        s.at(n, [sign * 2.61, 2.59, 2.659], -0.943 * sign)
        s.brick(n, [-sign * 1.3001, 0, 2.474], [2.601, 0.166, 4.964], cedar * 0.573, WOOD)
        for i in range(7):
            s.brick(
                n,
                [-sign * (0.189 + i * 0.369), -0.088, 2.472],
                [0.362, 0.03, 4.934],
                cedar * (0.59 + 0.135 * (i % 3)),
                WOOD,
            )
        for i in range(3):
            x = -sign * 1.304
            z = 0.837 + 1.637 * i
            s.brick(n, [x, -0.134, z], [2.361, 0.081, 1.445], BRASS, GOLD)
            s.brick(n, [x, -0.181, z], [2.203, 0.091, 1.317], COLD * 0.447, FLAT)
            hoop(s, n, [x, -0.23, z], X, Z, 0.492, 0.031)
            if l > 1:
                for t in lin(0, pi * 2, 16)[:-1]:
                    u = X * cos(t) + Z * sin(t)
                    s.bar(
                        n, V([x, -0.246, z]), V([x, -0.246, z]) + u * 0.458, 0.025, gold, GOLD, 6, 0.004
                    )
        if l >= 3:
            for j in [1, 2]:
                for a in lin(0, 2 * pi, 12)[:-1]:
                    base = V([-2.391 * sign, -0.187, 1.462 + j * 0.927])
                    s.ball(
                        n,
                        base + 0.078 * (cos(a) * X + sin(a) * Z),
                        [0.021, 0.042, 0.021],
                        gold,
                        8,
                        BRONZE,
                    )
            for a in [0.226, 2.382]:
                s.brick(n, [-sign * a, -0.167, 2.506], [0.097, 0.173, 4.882], bronze_tint, BRONZE)
            for j in range(3):
                for d in [-1, 1]:
                    pt = V([-sign * 1.302, -0.234, 0.824 + j * 1.631]) + 0.78 * d * X
                    hoop(s, n, pt, X, Z, 0.148, 0.016, gold, GOLD, 24)
                    s.ball(n, pt, [0.057, 0.038, 0.057], BRASS, 10, GOLD)
        for u in [0.088, 2.527]:
            for z in lin(0.139, 4.783, 18):
                s.ball(n, [-sign * u, -0.111, z], [0.051, 0.047, 0.042], gold, 8, GOLD)
        if l > 1:
            for i in range(4):
                p = [sign * 2.82, 2.44, 3.012 + i * 1.278]
                s.brick("Hinges", p, [0.784, 0.427, 0.132], gold * 0.673, BRONZE)
        if l > 2:
            for j in range(4):
                y = -7.071 + (1 + 4 * j) * 0.555
                x = sign * (4.58 - j * 0.207)
                z = 0.156 * (2 + 4 * j)
                post(s, "Pillar", x, y, z + 0.092, 0.673, 0.118, stone)
                s.ball("Lamp bowl", [x, y, z + 0.764], [0.174, 0.174, 0.078], BRASS, 15, GOLD)
                tongue(s, s.r, "Wick", [x, y, z + 0.781], 0.347, 0.068, 0.091, 6)
    s.arch("Crown arch", [0, 2.651, 7.722], X, 2.768, 0.618, 0.88, stone, FLAT, 31)
    if l >= 2:
        for i in range(53):
            t = pi * (0.5 + i) / 53
            u = X * cos(t) + Z * sin(t)
            s.ball(
                "Pierced rim", V([0, 2.203, 7.722]) + 3.083 * u, [0.071, 0.039, 0.079], gold, 10, GOLD
            )


def wheels(s, l):
    s.brick("Smouldering earth", [0, 17, -0.4], [94, 80, 0.8], V([0.128, 0.084, 0.057]), DARK)
    for i in range(16 * l):
        y = s.r.uniform(1, 19)
        x = s.r.uniform(-10, 11)
        d = s.r.uniform(0.16, 1.492)
        rock(s, [x, y, -0.016], [d, d * 0.511, d * 0.436], hue=V([0.118, 0.053, 0.027]), n=2)
    for j, (x, y, r, ang) in enumerate(
        [
            (0.817, 0.751, 1.78, 0.34),
            (-3.662, 5.488, 1.74, -0.193),
            (4.983, 6.076, 1.84, -0.47),
            (-0.47, 10.893, 1.898, 0.63),
        ]
    ):
        p = V([x, y, r + 0.105])
        u = X * cos(ang) + Y * sin(ang)
        v = np.cross(Z, u)
        hoop(s, "Bronze rim", p, u, Z, r, 0.143, BRASS, BRONZE)
        hoop(s, "Inner rim", p, v, Z, r * 0.967, 0.144, V([0.131, 0.386, 0.37]), BRONZE)
        for sign in [-1, 1]:
            for d in [-1, 1]:
                hoop(s, "Fillet", p + v * 0.113 * sign, u, Z, r + d * 0.093, 0.027, gold, GOLD)
                hoop(
                    s,
                    "Inner fillet",
                    p + u * 0.111 * sign,
                    v,
                    Z,
                    r * 0.967 + d * 0.094,
                    0.027,
                    gold,
                    GOLD,
                )
        for axis, out in [(u, -v), (v, -u)]:
            for a in lin(0, pi * 2, 28 if j == 0 else 21)[:-1]:
                d = cos(a) * axis + sin(a) * Z
                w = np.cross(d, out)
                r1 = r if np.array_equal(axis, u) else r * 0.967
                center = p + r1 * d + out * 0.132
                s.ball("Eyes", center, [0.094, 0.078, 0.094], marble, 14, 22)
                s.ball("Iris", center + out * 0.058, [0.06, 0.057, 0.06], COLD, 12, 23)
                s.ball("Pupil", center + out * 0.085, [0.037] * 3, void, 10, 24)
                if l > 1:
                    for sign in [-1, 1]:
                        for t in [-1, 1]:
                            s.bar(
                                "Lid",
                                center + 0.08 * sign * d + out * 0.031,
                                center + t * w * 0.162 - out * 0.013,
                                0.018,
                                BRASS,
                                BRONZE,
                                7,
                                0.014,
                            )
                    s.ball("Glint", center + out * 0.108 + Z * 0.023, [0.014] * 3, marble, 8, 14)
            if l > 1:
                hoop(s, "Fire trace", p, axis, Z, r1 - 0.128, 0.014, BRASS, 18)
        count = 8 + l * 5
        for i in range(count):
            o = p + u * s.r.uniform(-0.993, 1.096) - Y * s.r.uniform(-0.84, 0.447)
            o[2] = -0.196
            tongue(
                s,
                s.r,
                "Near flame" if j == 0 else "Outer fire",
                o,
                s.r.uniform(0.52, 1.757),
                s.r.uniform(0.098, 0.21),
                0.182,
            )
    if l > 2:
        for i in range(42):
            o = [s.r.uniform(-2.99, 3.883), s.r.uniform(2.1, 7.3), -0.053]
            tongue(s, s.r, "Fire bed", o, s.r.uniform(0.34, 1.713), s.r.uniform(0.041, 0.311), 0.341)


def glass(s, l):
    shelf(s, l, "glass")
    for i in range(8):
        width = 11.4 - i * 0.64
        q = V([0, 5.041 + i * 0.062, 0.031 + i * 0.262])
        s.brick("Stair", q, [width, 6.012 - i * 0.322, 0.273], COLD * (0.68 + 0.31 * (i % 2)), CUT)
        s.brick(
            "Gold edges",
            q - Y * (6.012 - i * 0.322) * 0.5 + 0.079 * Z,
            [width + 0.022, 0.076, 0.042],
            BRASS,
            GOLD,
        )
    s.brick("Seat", [0, 5.14, 2.636], [4.261, 2.79, 1.41], COLD * 0.58, LEDGE)
    if l >= 3:
        for j in range(22):
            a = -1.849 + j * 0.176
            s.brick(
                "Carving", [a, 3.752, 2.661], [0.044, 0.065, 0.812 + 0.139 * cos(7 * a)], BRASS, BRONZE
            )
            s.brick(
                "Carving", [a, 5.857, 5.442], [0.037, 0.069, 2.317 - 0.47 * cos(1.73 * a)], BRASS, BRONZE
            )
        for sign in [-1, 1]:
            for j in range(10):
                a = 0.144 + 0.117 * j
                p = V([sign * 1.563, 3.859, 3.932])
                end = p + V([sign * 0.821 * cos(a), 0.081, 1.653 * sin(a)])
                s.bar("Fans", p, end, 0.064, BRASS, GOLD, 10, 0.036)
    s.brick("Cushion", [0, 5, 3.363], [4.027, 2.676, 0.234], [0.266, 0.041, 0.033], CLOTH)
    s.brick("Dorsal", [0, 6.11, 4.588], [4.415, 0.495, 5.161], COLD * 0.769, LEDGE)
    for sign in [-1, 1]:
        x = 2.197 * sign
        s.brick("Armrest", [x, 5.017, 3.412], [0.432, 2.871, 2.846], gold * 0.57, GOLD)
        post(s, "Back pillar", x, 6.128, 1.978, 5.381, 0.316, BRASS)
        post(s, "Uprights", x, 3.637, 1.956, 3.18, 0.274, marble)
        s.ball("Finial", [x, 3.637, 5.218], [0.206] * 3, BRASS, 20, GOLD)
        if l > 1:
            for t in lin(0, 2 * pi, 14)[:-1]:
                s.bar(
                    "Feathering",
                    [x, 3.387, 4.108],
                    [x + 0.217 * cos(t), 3.412, 4.108 + 0.332 * sin(t)],
                    0.014,
                    BRASS,
                    GOLD,
                )
    s.arch("Back arch", [0, 6.14, 7.031], X, 1.963, 0.503, 0.511, BRASS, GOLD, 27)
    for i in range(7):
        x = (i - 3) * 1.595
        y = 0.453 + 0.069 * x * x
        h = 1.314 + 0.139 * (i % 2)
        post(s, "Lamps", x, y, -0.139, h, 0.083, BRASS)
        s.ball("Bowl", [x, y, h - 0.104], [0.228, 0.228, 0.12], BRASS, 16, GOLD)
        tongue(s, s.r, "Light", [x, y, h - 0.079], 0.62, 0.087, 0.13, 6)
    if l > 1:
        for i, c in enumerate(([0.164, 0.618, 0.363], [0.236, 0.783, 0.612], [0.268, 0.748, 0.379])):
            hoop(s, "Emerald arch", [0, 7.96, 4.85], X, Z, 4.912 + i * 0.121, 0.07, V(c), 21, 147)


def city(s, l):
    shelf(s, l, "city")
    crags(s, True)
    # Remote, luminous, square enclosure. Twelve courses and three openings on each side.
    base = 41.74
    s.brick("Column of light", [0, 404, 11.802], [187, 179, 60.812], [1, 0.67, 0.185], 20)
    for i in range(12):
        w = 195.71 + 2 * i
        color = V([0.717, 0.431, 0.154]) * (0.413 + 0.556 * (i % 3) / 2)
        s.brick("Foundation", [0, 404, base + i * 1.562], [w, w, 1.685], color, 8 if i % 3 else 21)
    for j in range(4):
        a = j * pi * 0.5
        u = cos(a) * X + sin(a) * Y
        out = np.cross(u, Z)
        p = V([0, 404, base + 17.95]) + out * 106.417
        for i in [-1, 0, 1]:
            q = p + u * i * 71
            for sign in [-1, 1]:
                s.brick(
                    "Pearl wall",
                    q + u * sign * 21.094 + Z * 9.77,
                    [28.778, 4.106, 19.679],
                    V([0.677, 0.463, 0.263]),
                    GOLD,
                    a,
                )
                x0 = q + u * sign * 10.101
                s.brick("Turret", x0 + Z * 12, [6.381, 7.366, 24.117], SALT, BRONZE, a)
                s.brick("Turret crown", x0 + Z * 24.21, [7.266, 8.016, 1.683], BRASS, 14, a)
            s.arch("Portal", q + Z * 10.82, u, 6.671, 1.999, 4.996, gold, 14, 13)
            s.brick("Gateway", q + Z * 6 - out * 1.11, [13.96, 1.276, 12.343], marble, 14, a)
        if l > 1:
            for i in range(-23, 24):
                if abs(i) % 16 in (0, 1, 15):
                    continue
                s.brick(
                    "Crenellation",
                    p + u * i * 4.435 + Z * (20 + 0.04 * sin(i * 4.2)),
                    [2.12, 4.331, 2.168],
                    BRASS,
                    8,
                    a,
                )
    # Individual plots on an irregular grid keep the stonework apart.
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, y = 10.39 * i + s.r.uniform(-0.49, 0.49), 10.39 * j + s.r.uniform(-0.49, 0.49)
            h = s.r.uniform(10, 25) + max(0, 58 - np.hypot(x, y) * 0.667) * s.r.uniform(0.56, 0.987)
            w, d = s.r.uniform(5.264, 9.113, 2)
            z = base + 17.43 + s.r.uniform(-0.293, 0.193)
            s.brick(
                "Dwellings",
                [x, y + 404, z + h * 0.5],
                [w, d, h + 0.014],
                gold * s.r.uniform(0.24, 0.521),
                8 if (i + j) % 3 else 12,
            )
            if i % 3 or j % 3:
                s.brick("Coping", [x, y + 404, z + h + 0.211], [w + 0.233, d + 0.278, 0.698], gold, 8)
                if abs(i) < 7 and abs(j) < 6 and (i + j) % 3:
                    s.brick(
                        "Parapet", [x, y + 404, z + h + 1.057], [w * 0.82, d * 0.83, 1.254], gold, 14
                    )
                    s.ball(
                        "Roof",
                        [x, y + 404, z + h + 1.31],
                        [w * 0.411, d * 0.436, 2.83],
                        gold * 0.713,
                        12,
                        8,
                    )
            if i % 2 and j % 2:
                for u in [-1, 0, 1]:
                    s.brick(
                        "Windows",
                        [x + u * w * 0.274, y + 404 - d * 0.5, z + h - 2.014],
                        [w * 0.112, 0.422, 1.86],
                        gold,
                        14,
                    )
    for axis in [X, Y, -X, -Y]:
        side = np.cross(axis, Z)
        for j in [-1, 0, 1]:
            o = V([0, 404, base + 18.031]) + side * 106.41 + axis * j * 71
            for sig in [-1, 1]:
                for z in [3.681, 14.137, 17.835]:
                    s.brick(
                        "Stone frieze",
                        o + sig * axis * 24.133 + side * 2.182 + Z * z,
                        [20.693, 0.451, 0.489],
                        gold,
                        14,
                        np.arctan2(axis[1], axis[0]),
                    )
                for u in range(6):
                    c = o + side * 2.03 + axis * sig * (14.469 + 3.629 * u)
                    s.bar("Carved pier", c, c + Z * 18.8, 0.452, BRASS, GOLD, 9)


BUILD = dict(doors=doors, deep=ocean, wheels=wheels, glass=glass, valley=bones, city=city)


def build(k, l):
    s = Model(852 + KEYS.index(k))
    witness(s, k, l)
    BUILD[k](s, l)
    s.save(k)
