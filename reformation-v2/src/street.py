from inside import *

EXT = ["steps", "market", "wharf"]


def pave(m, x, y, w, d, z=0):
    B = m.brick
    B("base", [x, y, z - 0.112], [w, d, 0.12], dark, CUT)
    n = round(d / 0.378)
    for j in range(n):
        xx = x - w / 2
        while xx < x + w / 2:
            right = min(x + w / 2, xx + m.r.uniform(0.37, 0.78))
            if right > x + w / 2 - 0.24:
                right = x + w / 2
            B(
                "flag",
                [
                    (xx + right) / 2,
                    y - d / 2 + (j + 0.5) * d / n,
                    z - 0.045 + m.r.uniform(-0.007, 0.006),
                ],
                [right - xx - 0.014, d / n - 0.014, 0.09],
                stone * m.r.uniform(0.42, 0.78),
                CUT,
                m.r.uniform(-0.017, 0.017),
            )
            xx = right


def portal(m):
    B = m.brick
    pave(m, 0, -4.3, 25, 11)
    radius = 1.279
    for j in range(7):
        z = 0.168 * (j + 1)
        B(
            "stair-base",
            [0, -2.09 + j * 0.329, z - 0.095],
            [5.25 - 0.142 * j, 2.454, 0.188],
            stone * 0.52,
            CUT,
        )
        for i in range(6):
            w = (5.42 - 0.147 * j) / 6
            B(
                "tread",
                [(i - 2.5) * w, -3.117 + j * 0.329, z - 0.038],
                [w - 0.008, 0.357, 0.076],
                stone * m.r.uniform(0.58, 0.92),
                CUT,
            )
    B("landing", [0, -0.392, z - 0.081], [4.471, 1.724, 0.162], stone * 0.7, CUT)
    top = 3.721
    for j in range(29):
        for i in range(-11, 12):
            w = 1.146
            a0 = i * w if j % 2 else (i - 0.5) * w
            B(
                "ashlar",
                [a0 + w / 2, 0.389, 0.173 + j * 0.351],
                [w - 0.014, 0.45, 0.34],
                stone * m.r.uniform(0.64, 0.98),
                CUT,
            )
    B("mortar", [0, 0.578, 4.95], [25, 0.294, 10.33], dark, CUT)

    def height(x, r):
        return top + np.sqrt(max(0, (1.5 * r) ** 2 - (abs(x) + 0.5 * r) ** 2))

    for j in range(22):
        w = 2 * radius / 22
        x = (j - 10.5) * w
        h = height(max(0, abs(x) + w * 0.36), radius)
        B(
            "leaves",
            [x, 0.061, (z + h) * 0.5],
            [w - 0.003, 0.133, h - z],
            oak * m.r.uniform(0.247, 0.57),
            OAK,
        )
    B("meeting", [0, -0.018, 3.321], [0.049, 0.063, 4.304], walnut, OAK)
    for s in [-1, 1]:
        x = s * 0.642
        for z0 in [1.57, 2.13, 3.204, 3.71]:
            B(
                "strap",
                [x + 0.164 * s, -0.024, z0],
                [0.953, 0.046, 0.059],
                iron * 0.29,
                BRONZE,
            )
            for a in [0, 0.098, -0.098]:
                m.beam(
                    "finial",
                    [s * 0.602, -0.036, z0],
                    [s * 0.337, -0.036, z0 + a],
                    0.026,
                    0.026,
                    black,
                    BRONZE,
                )
                m.ball(
                    "tip",
                    [s * 0.337, -0.042, z0 + a],
                    [0.047, 0.016, 0.026],
                    iron,
                    10,
                    BRONZE,
                )
            for i in range(6):
                m.ball(
                    "stud",
                    [s * (0.512 + i * 0.127), -0.053, z0],
                    [0.021, 0.014, 0.021],
                    lead * 0.62,
                    10,
                    BRONZE,
                )
        m.loop(
            "knocker",
            [s * 0.256, -0.114, 2.284],
            X * 0.101,
            Z * 0.101,
            0.018,
            iron,
            BRONZE,
        )
        m.ball(
            "boss", [s * 0.256, -0.072, 2.366], [0.072, 0.06, 0.072], gold, 14, BRONZE
        )
        for x1 in np.arange(0.114, 1.26, 0.147):
            for z1 in np.arange(3.952, height(x1, radius) - 0.071, 0.185):
                m.ball(
                    "stud",
                    [s * x1, -0.011, z1],
                    [0.016, 0.013, 0.016],
                    iron,
                    10,
                    BRONZE,
                )
        for j, d in enumerate([0.137, 0.081, 0.166, 0.112, 0.26]):
            r = radius + sum([0.137, 0.081, 0.166, 0.112, 0.26][:j])
            y = -0.017 - 0.074 * j
            c = stone * [0.64, 0.84, 0.58, 0.875, 0.71][j]
            for l in range(8):
                B(
                    "jamb",
                    [s * (r + d / 2), y, z + (top - z) * (l + 0.5) / 8],
                    [d, 0.281, (top - z) / 8 - 0.006],
                    c * m.r.uniform(0.81, 0.993),
                    CUT,
                )
            a = 0.5 * radius
            for l in range(16):
                wedge = np.arccos(a / (a + r + d / 2)) / 16
                t = (l + 0.5) * wedge
                u = V([cos(t), 0, s * sin(t)])
                B(
                    "arch",
                    [-s * a, y, top] + s * u * (r + d / 2 + a),
                    [d, 0.281, wedge * (r + a + d / 2)],
                    c * m.r.uniform(0.82, 1.03),
                    CUT,
                    axes=V([u, Y, np.cross(u, Y)]),
                )
        for z0 in [1.28, 1.49, 3.6, 3.791]:
            B(
                "moulding",
                [s * 1.692, -0.171, z0],
                [0.88, 0.718, 0.119],
                stone * 0.736,
                CUT,
            )
        B(
            "buttress",
            [s * 3.154, 0.047, 4.02],
            [0.723, 1.175, 8.04],
            stone * 0.863,
            CUT,
        )
        for z0 in [1.11, 4.485, 7.291]:
            B(
                "weathering",
                [s * 3.154, 0.047, z0],
                [0.813, 1.28, 0.187],
                stone * 0.642,
                CUT,
            )
    m.loop("oculus", [0, 0.043, 7.778], X * 1.17, Z * 1.17, 0.161, stone, CUT, 56)
    m.ball("shadow", [0, 0.101, 7.778], [1.105, 0.079, 1.105], black, 52)
    for a in np.arange(8) * pi / 4:
        u = X * cos(a) + Z * sin(a)
        m.loop(
            "tracery",
            u * 0.714 + V([0, -0.033, 7.778]),
            X * 0.312,
            Z * 0.312,
            0.044,
            stone,
            CUT,
            22,
        )
    u, v = np.meshgrid(lin(0, 1, 12), lin(0, 1, 22))
    m.grid(
        "posted",
        16,
        xyz(
            -0.936 + 0.411 * u,
            -0.028 - 0.028 * v**3 + 0.006 * sin(6 * u + v),
            3.033 - 0.566 * v,
        ),
        u,
        v,
        1,
        False,
    )
    for x0 in [-0.907, -0.556]:
        m.ball(
            "fastener", [x0, -0.037, 3.012], [0.013, 0.009, 0.013], black, 10, BRONZE
        )


from fronts import street_fronts


def barrel(m, o, s=1):
    o = V(o)
    for j in range(19):
        a, b = np.meshgrid(lin(j, j + 0.977, 2) * 2 * pi / 19, lin(0, 0.899, 9))
        r = 0.302 + 0.066 * sin(b * pi / 0.899)
        m.grid(
            "staves",
            OAK,
            o + xyz(r * cos(a), r * sin(a), b) * s,
            a * 0.363,
            b,
            oak * m.r.uniform(0.56, 1.11),
        )
    for z in [0.073, 0.29, 0.631, 0.834]:
        r = 0.303 + 0.066 * sin(z * pi / 0.899)
        m.profile(
            "hoops",
            o,
            [(r * s, s * (z - 0.012)), (r * s, s * (z + 0.012))],
            iron * 0.48,
            BRONZE,
            27,
        )
    m.profile(
        "head", o, [(0.302 * s, 0.898 * s), (0.001 * s, 0.898 * s)], cedar, OAK, 30
    )


def square(m):
    pave(m, 0, -0.72, 26, 16)
    street_fronts(m, "market")
    # Preserve the original stream for unchanged stalls, pottery and paving.
    m.r.random(6 * (7 + 2 + 36))
    for i, x in enumerate([-4.626, 4.671]):
        for j in [-1, 1]:
            m.brick(
                "stall", [x + j * 1.496, 1.84, 1.23], [0.094, 0.094, 2.461], cedar, OAK
            )
        m.brick("stall-tie", [x, 1.84, 2.385], [3.212, 0.073, 0.105], cedar, OAK)
        for j in range(11):
            u, v = np.meshgrid(lin(-1, 1, 7), lin(-1, 1, 10))
            m.grid(
                "awning",
                FLAX,
                xyz(
                    x + (j - 5) * 0.313 + 0.1565 * u,
                    1.831 + v,
                    2.498
                    - 0.361 * abs(v)
                    - 0.096 * cos((j + 0.5 * u) * 0.31 - 1.56)
                    + 0.014 * sin((j + 0.5 * u) * 4.32),
                ),
                u * 0.155,
                v,
                [burg, moss][i] if j % 2 else vellum,
            )
        table(m, x, 1.824, 2.945, 1.101)
        for j in [-1, 1]:
            barrel(m, [x + j * 1.316, 0.762, 0], 0.84)
        if i:
            for j in range(5):
                books(m, x + (j - 2) * 0.456, 1.728, 0.81, j % 3 + 1)
        else:
            for j in range(8):
                m.profile(
                    "pot",
                    [x + 0.321 * (j - 3), 1.687, 0.81],
                    [
                        (0.082, 0),
                        (0.14, 0.17),
                        (0.065, 0.264),
                        (0.061, 0.354),
                        (0.052, 0.354),
                        (0.052, 0.238),
                    ],
                    roof * m.r.uniform(0.45, 1.2),
                    CLAY,
                    16,
                )
    for j in range(15):
        a = 2 * pi * j / 15
        m.brick(
            "fountain",
            [1.299 + 1.112 * cos(a), -0.176 + 1.112 * sin(a), 0.389],
            [0.201, 0.479, 0.772],
            stone * m.r.uniform(0.68, 1.0),
            CUT,
            a,
        )
    m.profile(
        "well", [1.299, -0.176, 0], [(1.044, 0.587), (0.001, 0.587)], moss, BRONZE, 36
    )
    m.profile(
        "shaft",
        [1.299, -0.176, 0],
        [
            (0.389, 0.2),
            (0.328, 0.853),
            (0.183, 0.92),
            (0.156, 2.262),
            (0.25, 2.4),
            (0.176, 2.52),
        ],
        stone,
        CUT,
        18,
        flute=0.069,
    )
    m.ball("orb", [1.299, -0.176, 2.65], [0.191] * 3, gold, 22, GOLD)


def wharf(m):
    pave(m, 2, 3.677, 37, 7.3)
    for j in range(28):
        m.brick(
            "edge",
            [(j - 8) * 1.146, 0, -0.449],
            [1.136, 0.36, 0.979],
            stone * m.r.uniform(0.55, 0.81),
            CUT,
        )
    street_fronts(m, "wharf")
    m.r.random(7 * (7 + 2 + 36))
    u, v = np.meshgrid(lin(-1, 1, 281), lin(0, 1, 236))
    t = (
        0.033 * sin(26 * u - 22 * v)
        + 0.061 * sin(u * 49 + v * 68)
        + 0.023 * cos(v * 148 - u * 51)
        + 0.009 * cos(u * 115 + v * 218)
    )
    m.grid(
        "river",
        DARK,
        xyz(25 * u, -18 * v, -0.81 + 0.51 * t),
        u,
        v,
        V([0.057, 0.164, 0.169])
        * (0.849 + 1.81 * t + 0.08 * sin(v * 448 + u * 65))[..., None],
    )
    for s in [-1, 1]:
        m.profile(
            "bollard",
            [s * 3.14, -0.216, -1.1],
            [(0.198, 0), (0.176, 1.71), (0.208, 1.77), (0.001, 1.77)],
            walnut,
            TAR,
            14,
        )
        for j in range(5):
            m.loop(
                "rope",
                [s * 3.14, -0.216, 0.24 + j * 0.037],
                X * 0.191,
                Y * 0.191,
                0.021,
                pine,
                FLAX,
            )
        m.bar(
            "rope",
            [s * 3.14, -0.216, 0.34],
            [s * 3.688, -1.761, -0.183],
            0.02,
            pine,
            FLAX,
        )
        for j in range(8):
            a, b = np.meshgrid(lin(-1, 1, 52), [j / 8, (j + 1) / 8])
            m.grid(
                "barge",
                OAK,
                xyz(
                    (4.022 + 0.333 * b) * a,
                    -1.723 + s * (1 - a**6) * (0.694 + 0.462 * b),
                    -0.96 + 0.872 * b + 0.411 * a**4,
                ),
                a * 4,
                b,
                oak * m.r.uniform(0.44, 0.81),
            )
    for x in np.arange(-3.889, 4, 0.441):
        y = (1 - (x / 4.363) ** 6) * 0.869
        m.brick(
            "thwarts",
            [x, -1.723, -0.31 + 0.329 * (x / 4.29) ** 4],
            [0.386, y * 2, 0.048],
            cedar,
            OAK,
        )
    for i in range(5):
        barrel(m, [i * 0.788 - 1.67, -1.756, -0.281], 0.754)
    for i in range(5):
        barrel(m, [-3.8 + i * 0.87, 2.976, 0.006], 0.981)
    table(m, 0.49, 1.308, 2.442, 1.091)
    for j in range(3):
        for i in range(4):
            m.solid(
                "bolt",
                FLAX,
                [2.419 + 0.739 * j, 1.083, 0.128 + 0.257 * i],
                [0.726, 0.679, 0.261],
                c=[moss, burg, stone][i % 3],
                n=4,
            )
    from parcel import open_bale, parcel

    open_bale(m)
    paste(m, parcel(), [-0.338, 1.293, 0.81], -0.126)
    for i in range(3):
        m.profile(
            "bolt",
            [1.168 + i * 0.141, 1.457, 0.810],
            [(0.066, 0), (0.068, 0.466), (0.001, 0.466)],
            [burg, moss, stone][i],
            FLAX,
        )
    barrel(m, [-1.471, 1.174, 0])


if __name__ == "__main__":
    import sys

    for key in sys.argv[1:] or EXT:
        m = Model(349)
        dict(steps=portal, market=square, wharf=wharf)[key](m)
        m.save(key)
