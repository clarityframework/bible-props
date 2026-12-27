from living import *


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


def torch(s, n, p, h):
    s.profile(
        n,
        p,
        [
            (0.29 * h, 0),
            (0.29 * h, 0.035 * h),
            (0.111 * h, 0.078 * h),
            (0.069 * h, 0.155 * h),
            (0.036 * h, 0.26 * h),
            (0.047 * h, 0.61 * h),
            (0.088 * h, 0.691 * h),
            (0.049 * h, 0.743 * h),
            (0.184 * h, 0.911 * h),
            (0.155 * h, 0.932 * h),
            (0.068 * h, 0.863 * h),
        ],
        BRASS,
        GOLD,
        24,
        0.057,
    )
    s.band(n, p, h * 0.199, h * 0.9, 0.032 * h, IVORY, GOLD, 26)
    for i in range(7):
        a = i * 2.33
        top = p + h * V([0.041 * cos(a), 0.041 * sin(a), 0.896])
        s.profile(
            n,
            top,
            [
                (0.041 * h, 0),
                (0.051 * h, 0.054 * h),
                (0.034 * h, 0.167 * h),
                (0.001 * h, (0.322 + 0.116 * sin(i * 9.4)) * h),
            ],
            gold,
            WICK,
            10,
        )
    s.point(p + Z * h * 1.073, [1.0, 0.375, 0.062], 1.884 * h * h)


def darkstone(s, x, y, w, d, nx, ny, c):
    s.brick("Bed", [x, y, -0.175], [w, d, 0.327], c * 0.543)
    for i in range(nx):
        for j in range(ny):
            s.brick(
                "Tiles",
                [
                    x + ((i + 0.5) / nx - 0.5) * w,
                    y + ((j + 0.5) / ny - 0.5) * d,
                    -0.073,
                ],
                [w / nx - 0.011, d / ny - 0.011, 0.146],
                c * s.r.uniform(0.677, 1.043),
                FLAT,
            )


def arcade(s, keys, x, y, h, r):
    for u in [-1, 1]:
        post(s, keys, x + u * r, y, 0, h, 0.115 * r, OX)
        s.brick(keys, [x + u * r, y, h], [r * 0.378, r * 0.36, 0.251], BRASS, GOLD)
    for j, c in enumerate([IVORY, BRASS, AZURE, BRASS, stone]):
        s.arch(
            keys,
            [x, y, h],
            X,
            r * (0.918 + 0.068 * j),
            r * 0.071,
            r * (0.378 - 0.029 * j),
            c,
            GOLD if j % 2 else FLAT,
            29,
        )


def visit(s):
    darkstone(s, 0, -1.0, 13.8, 15.0, 15, 17, V([0.366, 0.241, 0.132]))
    for u in [-1, 1]:
        s.brick("Room", [5.993 * u, -0.87, 3.79], [0.472, 14.0, 7.58], stone * 0.856)
        s.brick("Dado", [5.709 * u, -0.87, 0.719], [0.14, 14.0, 1.439], OX)
        s.brick(
            "Back wall", [3.976 * u, 4.414, 3.94], [3.835, 0.637, 7.88], stone * 0.808
        )
        for y in (-5.0, -2.0, 1.0, 4.0):
            post(s, "Portico", 5.354 * u, y, 0, 5.026, 0.249, OX)
        for j in range(5):
            s.brick(
                "Piers",
                [u * (2.361 + 0.745 * j), 3.924, 0.58],
                [0.706, 0.285, 1.16],
                red * 0.74,
            )
            s.brick(
                "Fascia",
                [u * (2.361 + 0.745 * j), 3.92, 1.154],
                [0.741, 0.304, 0.074],
                BRASS,
                BRONZE,
            )
        # A small oil dish makes the ordinary state legible.
        s.brick("Bench", [3.558 * u, 0.63, 0.547], [1.492, 0.64, 1.094], cedar, WOOD)
        torch(s, "Oil dishes", V([3.432 * u, 0.64, 1.094]), 0.423)
        for i in range(4):
            x = 3.894 * u
            s.brick(
                "Leaves",
                [x, 0.562, 1.119 + i * 0.086],
                [0.42, 0.32, 0.074],
                stone * 0.744 if i % 2 else red * 0.5,
                CLOTH,
                0.07 * i,
            )
    for y in (-2.11, 1.0):
        s.brick("Ceiling beam", [0, y, 6.856], [11.621, 0.447, 0.433], cedar, WOOD)
    s.brick("Ceiling", [0, -1.11, 7.212], [11.74, 16.0, 0.44], cedar * 0.46)
    s.brick("Recess", [0, 5.418, 3.611], [5.428, 0.39, 7.367], AZURE * 0.391)
    s.brick("Lintel", [0, 4.434, 6.92], [4.818, 0.714, 1.466], stone)
    arcade(s, "Portal", 0, 3.796, 3.87, 2.061)
    for i in range(3):
        s.brick(
            "Threshold",
            [0, 3.32 - 0.429 * i, 0.0825 * (3 - i)],
            [4.363 + 0.39 * i, 0.977, 0.165 * (3 - i)],
            stone,
        )
    s.observer([-2.014, -0.481, 0])
    n = "Epiphany"
    s.robe(n, [0, 0, -2.106], 3.587, True)
    for u in [-1, 1]:
        s.wing(n, "messenger", [0.357 * u, 0.253, 0.736], u, 0.234, 1.121, PEARL, 0.107)
    for j in range(3):
        s.circle(n, [0, 0.879, 0.231], 1.964 + 0.048 * j, BRASS, HALO, 0.013, 1.294)


def court(s):
    x, y = np.meshgrid(lin(-103, 103, 8), lin(-68, 128, 8))
    s.grid("Sea of glass", 15, xyz(x, y, -0.068), x, y, V([0.063, 0.176, 0.156]))
    # The incandescent stream is a separate winding surface, resting on the sea.
    q, r = np.meshgrid(lin(-1, 1, 15), lin(-25, 1.94, 174))
    w = (1.006 - 0.073 * r) * (0.871 + 0.21 * cos(r * 1.107))
    center = (0.181 - 0.063 * r) * sin(r * 0.671)
    s.grid(
        "Torrent",
        FLOW,
        xyz(center + w * q, r, -0.034 + 0.023 * cos(q * 36 + r * 2) * sin(17 * q)),
        q,
        r,
        RUBY * (1.361 + 0.228 * sin(q * 33 + 2 * r))[..., None],
    )
    for sign in [-1, 1]:
        for j in range(49):
            r0 = s.r.uniform(-13, 1.21)
            p = V(
                [
                    (0.181 - 0.063 * r0) * sin(r0 * 0.671)
                    + sign * s.r.uniform(0.013, 0.73) * (1 - 0.021 * r0),
                    r0,
                    -0.027,
                ]
            )
            s.profile(
                "Tongues",
                p,
                [(0.073, 0), (0.041, 0.073), (0.003, s.r.uniform(0.123, 0.347))],
                BRASS,
                FLOW,
                8,
            )
    for j in range(8):
        w = 11.643 - 0.615 * j
        p = V([0, 3.177 + j * 0.036, 0.175 + j * 0.291])
        s.brick(
            "Steps", p, [w, 5.224 - j * 0.343, 0.351], AZURE * (0.779 + 0.28 * (j % 2))
        )
        s.brick(
            "Gold edges",
            p + [0, -(5.224 - j * 0.343) * 0.5, 0.111],
            [w + 0.022, 0.096, 0.051],
            BRASS,
            GOLD,
        )
    s.brick("Seat", [0, 3.164, 3.036], [4.093, 2.074, 1.423], AZURE * 0.62)
    s.brick("Cushion", [0, 3.167, 3.739], [3.772, 2.101, 0.23], RUBY * 0.673, CLOTH)
    s.brick("Dorsal", [0, 4.176, 5.393], [4.079, 0.476, 6.079], AZURE * 0.81)
    for u in (-1, 1):
        s.brick("Falls", [u * 1.991, 3.013, 3.713], [0.477, 2.496, 2.709], BRASS, GOLD)
        for j in (-1, 1):
            post(
                s,
                "Seat uprights",
                1.982 * u,
                3.016 + j * 1.121,
                2.37,
                3.184,
                0.184,
                IVORY,
            )
        s.ball("Finial", [1.983 * u, 1.886, 5.626], [0.226] * 3, BRASS, 18, GOLD)
        post(s, "Lapis", 2.366 * u, 4.131, 2.41, 5.947, 0.187, BRASS)
        s.circle("Burning wheel", [u * 1.761, 1.626, 2.97], 0.692, BRASS, FLOW, 0.103)
        for i in range(12):
            a = 2 * pi * i / 12
            p = V([u * 1.761, 1.626, 2.97])
            s.bar(
                "Burning wheel",
                p,
                p + V([cos(a), 0, sin(a)]) * 0.677,
                0.028,
                BRASS,
                GOLD,
            )
        for label in ("east", "west") if u == 1 else ():
            six(s, "Flank_" + label)
    s.arch("Crown", [0, 4.079, 8.127], X, 2.17, 0.361, 0.56, BRASS, GOLD, 29)
    for j in range(21):
        s.brick(
            "Inset",
            [0, 2.073, 2.611 + 0.049 * j],
            [3.872, 0.145, 0.021],
            BRASS * 0.731,
            BRONZE,
        )
    s.disk("Bright ground", V([0, 6.418, 6.321]), 6.03)
    for j, col in enumerate([BRASS, RUBY, TEAL, TEAL * 0.65, AZURE, BRASS]):
        s.circle(
            "Arch of light",
            V([0, 5.981, 6.321]),
            5.861 + 0.124 * j,
            col,
            GOLD if j % 5 == 0 else FLAT,
            0.064,
        )
    # An empty seat and a vertical field of radiance. No face.
    s.disk("Glory", V([0, 3.726, 6.267]), 1.765)
    for a in lin(0, 2 * pi, 72)[:-1]:
        p = V([0, 3.36, 6.213])
        d = V([cos(a), 0, sin(a)])
        s.bar(
            "Light shafts",
            p + d * 0.214,
            p + d * (1.259 + 0.295 * cos(4 * a)),
            0.046,
            IVORY,
            PURE,
            6,
            0.003,
        )
    s.ball("Glory", [0, 3.353, 6.211], [0.431, 0.061, 0.552], IVORY, 22, PURE)
    for i in range(7):
        x = (i - 3) * 1.241
        y = -0.495 + 0.108 * x * x
        torch(s, "Seven lamps", V([x, y, -0.061]), 1.314 + 0.088 * (i % 2))
    s.brick("Shore", [-3.07, -8.534, -0.211], [3.319, 3.617, 0.422], AZURE)
    s.observer([-2.731, -7.457, 0.0])


def doors(s):
    for j in range(22):
        p = V([0, -13.332 + 0.704 * j, 0.086 + j * 0.164])
        s.brick(
            "Steps",
            p,
            [10.324 - j * 0.15, 0.708, 0.186],
            stone * (0.447 + 0.136 * (j % 3)),
        )
        s.brick(
            "Nosing",
            p + [0, -0.351, 0.036],
            [10.31 - j * 0.15, 0.023, 0.032],
            BRASS,
            BRONZE,
        )
    s.brick("Sill", [0, 2.514, 3.619], [8.926, 2.591, 0.348], IVORY)
    for u in (-1, 1):
        post(s, "Pier", 3.446 * u, 2.841, 3.69, 6.917, 0.412, AZURE)
        n = "Leaf_right" if u > 0 else "Leaf_left"
        s.brick(n, [-1.47 * u, 0, 3.389], [2.939, 0.164, 6.778], cedar * 0.6, WOOD)
        for j in range(7):
            s.brick(
                n,
                [-(0.21 + j * 0.42) * u, -0.091, 3.389],
                [0.405, 0.036, 6.744],
                cedar * (0.63 + 0.088 * (j % 3)),
                WOOD,
            )
        for j in range(3):
            x = -u * 1.472
            z = 1.188 + j * 2.204
            s.brick(n, [x, -0.131, z], [2.594, 0.091, 2.073], BRASS, GOLD)
            s.brick(n, [x, -0.176, z], [2.331, 0.093, 1.842], AZURE * 0.632)
            s.circle(n, [x, -0.239, z], 0.696, BRASS, GOLD, 0.044)
            s.starlight(n, V([x, -0.287, z]), 0.553, BRASS, GOLD)
        for dx in (0.073, 2.868):
            for z in lin(0.071, 6.684, 28):
                s.ball(n, [-u * dx, -0.124, z], [0.054, 0.047, 0.055], BRASS, 7, GOLD)
    s.arch("Arch", [0, 2.826, 10.593], X, 3.132, 0.731, 0.817, stone, FLAT, 31)
    s.disk("Heights", V([0, 10.876, 8.242]), 5.324)
    s.brick(
        "Stepping stone", [0, -14.59, -0.129], [11.037, 4.496, 0.258], stone * 0.441
    )
    s.observer([-3.036, -7.701, 1.491])
    for j in range(19):
        n = "Falling" + str(j)
        s.starlight(n, V([0.0, 0.0, 0.0]), 1.0)
        s.bar(
            n,
            [0, 0.092, 0.213],
            [0, 0.104, 3.08 + 0.847 * sin(j)],
            0.066,
            IVORY,
            HALO,
            6,
            0.003,
        )


def panel(s):
    six(s, "Seraph")
    s.at("Seraph", [0, 0, 2.93])
    s.disk("Roundel", V([0, 1.55, 2.931]), 2.607)
    s.brick("Bed", [0, 0, -0.137], [21, 18, 0.274], AZURE)
    s.observer([-3.092, -0.254, 0])
    s.point([0, -0.826, 3.135], IVORY, 6.2)
