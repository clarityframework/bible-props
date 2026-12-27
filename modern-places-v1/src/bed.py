from rooms import *


def duvet():
    # Mattress top at .544. Irregular perimeter curling under its own weight,
    # depressed channel and a doubled-back upper edge.
    a, b = np.meshgrid(np.linspace(-1, 1, 179), np.linspace(0, 1, 157))

    def folds(x, y):
        long = 0
        for cx, cy, width, length, angle, h in ridges:
            dx, dy = x - cx, y - cy
            u = (
                dx * cos(angle) + dy * sin(angle) + 0.01 * np.sin(dy * 17 + dx * 8)
            ) / width
            v = (-dx * sin(angle) + dy * cos(angle)) / length
            long += (
                h
                * np.exp(-v * v)
                * (np.exp(-u * u) - 0.48 * np.exp(-(((u - 1.56) * 1.347) ** 2)))
            )
        return (
            long
            + 0.005 * np.sin(23 * y + 15 * x + 0.57 * np.sin(36 * x))
            + 0.0041 * np.sin(y * 41 - 8 * x)
            + 0.0023 * np.sin(x * 66 - y * 31)
        )

    ridges = [
        (
            R(-0.81, 0.78),
            R(-0.37, 1.39),
            R(0.018, 0.079),
            R(0.12, 0.53),
            R(-1.45, 1.57),
            R(0.012, 0.067),
        )
        for _ in range(47)
    ]
    lip = 1.031 - 0.357 * a + 0.054 * np.sin(a * 4.3 - 0.88) + 0.036 * np.sin(a * 8.8)
    x = a * 0.991 + 0.054 * np.sin(3 * b - 1.2) + 0.029 * np.sin(9 * b + a * 2)
    y = -0.499 + b * (lip + 0.499) + 0.016 * np.sin(8 * a + 2 * b)
    sx, sy = np.maximum(0, np.abs(x) - 0.689), np.maximum(0, -0.119 - y)
    depth = np.hypot(sx, sy)
    h = np.exp(-((x - 0.187) ** 2 / 0.143 + (y - 0.683) ** 2 / 0.212))
    end = np.exp(-(((1 - b) / 0.111) ** 2))
    raised = 0.079 * end * (0.76 + 0.38 * np.sin(a * 6)) + 0.025 * np.sin(
        9 * x + 2 * y
    ) * np.sin(2 * y + 3 * x)
    crease = folds(x, y)
    z = (
        0.669
        - 0.067 * h
        + raised
        + 0.015 * np.sin(13 * y + x * 7)
        + 0.74 * crease
        - 0.893 * depth
    )
    xx = (
        x
        - np.sign(x) * sx * (0.827 + 0.162 * np.sin(y * 24))
        + depth * 0.035 * np.sin(y * 44 + 3 * x)
    )
    yy = y + sy * (0.79 + 0.158 * np.sin(x * 22))
    p = np.stack([xx - 2.96, yy, z], 2)
    cotton = V([0.744, 0.691, 0.553])
    fabric("Quilt", p, "Cotton", cotton, 0.92, 0.007)
    # Rolled-back pale underside with an irregular stitched hem.
    k = 53
    q = p[-k:][::-1].copy()
    u = np.linspace(0, 1, k)[:, None]
    q[:, :, 1] += np.sin(pi * u) * (0.063 + 0.042 * np.cos(a[:k] * 4))
    q[:, :, 0] += 0.059 * np.sin(u * 1.88) * np.cos(a[:k] * 2.94 + u)
    q[:, :, 2] += np.sin(pi * u**0.71) * (0.072 + 0.019 * np.cos(10 * a[:k])) + 0.02 * u
    q[:, :, 2] += 0.006 * np.sin(11 * a[:k] + 4 * u) * u + 0.012 * np.sin(
        13 * a[:k] - 5 * u
    ) * np.sin(u * pi)
    fabric(
        "Turnback",
        q,
        "Cotton",
        (0.968, 0.924, 0.816),
        1,
        0.0047,
        ([-4, -8], (0.366, 0.475, 0.417)),
    )
    for seam in [p[:, 0], p[:, -1], p[0]]:
        shell = seam[None, :, :].copy()
        down = np.linspace(0, 1, 6)[:, None]
        q = shell + np.stack(
            [
                0.004 * np.sin(down * pi) + 0 * seam[:, 0],
                -0.008 * np.sin(down * pi) + 0 * seam[:, 0],
                -0.032 * down + 0 * seam[:, 0],
            ],
            2,
        )
        fabric("Quilt", q, "Cotton", cotton)
    # Worn blanket pulled diagonally at the foot.
    f = p[6:35].copy()
    i, j = np.meshgrid(np.linspace(-1, 1, f.shape[1]), np.linspace(0, 1, len(f)))
    f[:, :, 2] += 0.03 + 0.014 * np.sin(i * 22 + j * 6) + 0.006 * np.cos(i * 17 - j * 2)
    f[:, :, 1] += 0.011 * np.sin(i * 5) + 0.012 * i - 0.045
    f[:, :, 0] += 0.043
    fabric(
        "FootThrow",
        f,
        "Knit",
        (0.184, 0.333, 0.336),
        1,
        0.004,
        ([2, 4, -5, -7], (0.72, 0.689, 0.49)),
    )
    for k in range(2, len(f) - 2, 2):
        tip = f[1, k]
        tube(
            "FootThrow",
            "Knit",
            [
                tip,
                tip + [0.004, -0.009, -0.015],
                tip + [R(-0.013, 0.014), -0.014, R(-0.082, -0.046)],
            ],
            0.0029,
            grey,
            4,
        )


def curtains():
    pole("Rod", "Oak", [-4.462, -2.041, 2.38], [-4.462, 2.167, 2.38], 0.021, 0.64, 24)
    for sign in (-1, 1):
        edge = 0.116 + 1.914 * sign
        for i in range(9):
            ring(
                "Rod",
                "Steel",
                (-4.462, edge - sign * i * 0.063, 2.38),
                0.038,
                brass,
                0.005,
                axis(pi / 2),
            )
        a, b = np.meshgrid(np.linspace(0, 1, 97), np.linspace(0, 1, 76))
        wave = a * 46 + 0.518 * np.cos(5 * b + 3 * a) + 0.64 * b * np.sin(13 * a)
        tuck = 0.055 + 0.036 * b + 0.031 * np.sin(b * 4)
        x = -4.462 + tuck * np.sin(wave) + 0.009 * np.sin(wave * 2 + 2) + 0.086 * b**3
        y = edge - sign * (
            a * (0.39 + 0.257 * b)
            + 0.057 * b * np.sin(4.71 * b)
            + 0.014 * np.sin(wave - 0.41)
        )
        z = 2.354 - 2.248 * b + 0.011 * b * np.cos(wave) + 0.044 * a * np.sin(b * 6.28)
        p = np.stack([x, y, z], 2)
        fabric(
            "Sheers",
            p,
            "Veil",
            (0.748, 0.746, 0.659),
            1.19,
            0.004,
            ([-3, -5], (0.534, 0.506, 0.429)),
        )


def bed():
    c = -2.96
    for x in [c - 0.581, c + 0.581]:
        for y in [-0.039, 1.844]:
            box("Bedstead", (x, y, 0.152), (0.083, 0.083, 0.304), 0.41, "Oak")
    box(
        "Bedstead",
        (c, 0.884, 0.291),
        (1.484, 2.151, 0.178),
        0.65,
        "Oak",
        0.015,
        0,
        0.83,
        3,
    )
    for i in range(5):
        box(
            "Bedstead",
            (c, 1.994, 0.344 + 0.15 * i),
            (1.498, 0.065, 0.146),
            R(0.49, 0.729),
            "Oak",
            0.008,
            0,
            0.75,
            3,
        )
    rounded(
        "Sheet",
        "Cotton",
        (c, 0.897, 0.455),
        (1.421, 2.083, 0.222),
        (0.844, 0.838, 0.755),
        ex=0.167,
    )
    rounded(
        "Pillow",
        "Cotton",
        (c - 0.38, 1.586, 0.683),
        (0.709, 0.517, 0.229),
        (0.836, 0.812, 0.702),
        0.106,
        0.53,
        0.23,
    )
    rounded(
        "Pillow",
        "Cotton",
        (c + 0.306, 1.553, 0.653),
        (0.7, 0.524, 0.203),
        (0.93, 0.912, 0.778),
        -0.157,
        0.47,
        0.58,
    )
    duvet()
    curtains()
    mark("Bed", "Sheet", -2.313, 1.128, pi / 2, 0.559, "seat")
    # Understated colour patches inside the wall frame.
    box(
        "Frame",
        (-2.838, 2.272, 1.644),
        (0.517, 0.044, 0.382),
        0.44,
        "Oak",
        0.005,
        0.007,
    )
    box("Frame", (-2.838, 2.243, 1.644), (0.472, 0.017, 0.342), ivory)
    u, z = np.meshgrid(np.linspace(-1, 1, 28), np.linspace(-1, 1, 24))
    a = np.exp(-((u - 0.49) ** 2 + (z - 0.26) ** 2) * 2.6)
    c = (
        V([0.285, 0.347, 0.326])
        + a[:, :, None] * [0.449, 0.246, 0.024]
        + (z + 0.219 * np.sin(3 * u))[:, :, None] * [0.08, 0.126, 0.118]
    )
    p = np.stack([-2.838 + u * 0.184, 0 * u + 2.233, 1.644 + z * 0.128], 2)
    fabric("Frame", p, "Cotton", c)


def table():
    x, y, z = -1.727, 1.491, 0.617
    id = "Bedside"
    for s in (-1, 1):
        box(
            id,
            (x + s * 0.286, y, z * 0.5),
            (0.038, 0.489, z),
            0.57,
            "Oak",
            0.006,
            0,
            0.74,
        )
    box(id, (x, y, 0.146), (0.571, 0.456, 0.035), 0.66, "Oak")
    box(id, (x, y + 0.222, 0.359), (0.55, 0.022, 0.498), 0.48, "Oak")
    box(id, (x, y, z - 0.024), (0.648, 0.549, 0.048), 0.91, "Oak", 0.009, 0, 0.86, 4)
    box(
        id, (x, y - 0.352, 0.472), (0.528, 0.034, 0.196), 0.81, "Oak", 0.007, 0, 0.83, 3
    )
    box(id, (x, y - 0.147, 0.39), (0.501, 0.376, 0.029), 0.49, "Oak")
    for s in [-1, 1]:
        box(id, (x + s * 0.245, y - 0.147, 0.45), (0.023, 0.378, 0.144), 0.59, "Oak")
    aperture(id, x, y - 0.369, 0.473, 0.026, brass)
    # A face-down phone rests with one end a few millimetres above the oak.
    a = -0.317
    m = spin(a) @ axis(0.069)
    center = V([x + 0.052, y - 0.132, z + 0.014])
    box(
        "Phone",
        center,
        (0.078, 0.154, 0.011),
        (0.042, 0.049, 0.059),
        "Ink",
        0.0048,
        m,
        0.096,
        2,
    )
    box(
        "Phone",
        center + m @ [0, 0, -0.00568],
        (0.072, 0.146, 0.001),
        (0.08, 0.121, 0.167),
        "Screen",
        0.00029,
        m,
    )
    for dx in [-0.021, 0.0]:
        p = center + m @ [dx, 0.053, 0.0048]
        pole("Phone", "Steel", p, p + m @ [0, 0, 0.0029], 0.0081, 0.057, 24)
        pole(
            "Phone",
            "Glass",
            p + m @ [0, 0, 0.0029],
            p + m @ [0, 0, 0.0034],
            0.0062,
            0.08,
            24,
        )
    glass("Water", x + 0.194, y + 0.102, z, 0.045, 0.139)
    for h, t, col in [
        (0.004, 0.006, blue),
        (0.021, 0.031, ivory),
        (0.038, 0.006, blue),
    ]:
        box(
            "Book",
            (x - 0.157, y + 0.091, z + h),
            (0.178, 0.231, t),
            col,
            "Cotton",
            0.0016,
            -0.17,
        )
    box(
        "Book",
        (x - 0.158, y - 0.047, z + 0.003),
        (0.015, 0.067, 0.003),
        umber,
        "Knit",
        0.001,
    )
    # Wire spectacles, lenses, bridge and folded arms.
    o = V([x - 0.139, y - 0.121, z + 0.011])
    m = spin(0.193) @ axis(0.229)
    for s in (-1, 1):
        t = np.linspace(0, 2 * pi, 41)
        path = [o + m @ [s * 0.034 + 0.029 * cos(q), 0.021 * sin(q), 0] for q in t]
        tube("Specs", "Steel", path, 0.00192, (0.53, 0.278, 0.097), 8)
        lathe(
            "Specs",
            "Glass",
            o + m @ [s * 0.034, 0, 0],
            [(0.0275, 0), (0.00001, -0.0015)],
            0.82,
            36,
            m,
            stretch=(1, 0.711),
        )
        tube(
            "Specs",
            "Steel",
            [
                o + m @ [s * 0.061, 0.005, 0],
                o + m @ [s * 0.059, 0.011, 0.009],
                o + m @ [-s * 0.037, 0.025, 0.004],
                o + m @ [-s * 0.052, 0.021, 0.002],
            ],
            0.0018,
            0.254,
            7,
        )
    tube(
        "Specs",
        "Steel",
        [
            o + m @ [-0.007, 0.002, 0],
            o + m @ [0, 0.005, 0.003],
            o + m @ [0.007, 0.002, 0],
        ],
        0.002,
        0.31,
        8,
    )


def chair():
    o = V([-4.019, -1.67, 0])
    m = spin(2.73)

    def pt(*a):
        return m @ V(a) + o

    id = "Chair"
    for x in [-0.192, 0.192]:
        for y in [-0.189, 0.189]:
            pole(
                id,
                "Oak",
                pt(x * 1.12, y * 1.11, 0),
                pt(x, y, 0.439),
                0.021,
                0.66,
                11,
                0.032,
            )
        pole(id, "Oak", pt(x, 0.19, 0.347), pt(x, 0.243, 0.912), 0.027, 0.81)
    box(id, pt(0, 0, 0.446), (0.474, 0.468, 0.059), 0.85, "Oak", 0.019, m, 0.93, 3)
    for z in [0.726, 0.858]:
        box(id, pt(0, 0.239, z), (0.463, 0.038, 0.104), 0.72, "Oak", 0.007, m, 0.78)
    a, b = np.meshgrid(np.linspace(-1, 1, 85), np.linspace(-1, 1, 113))
    h = 0.963 - 0.076 * a**2
    x = a * (0.279 + 0.057 * b) + 0.015 * np.sin(b * 6)
    z = h - np.sqrt(0.0036 + (0.73 * b) ** 2) + 0.064 + 0.021 * np.sin(a * 18) * b
    y = (
        0.226
        + 0.083 * np.tanh(21 * b)
        + (0.026 + 0.012 * b) * np.sin(12 * a + 0.97 * np.sin(4 * b + a))
        + 0.009 * np.sin(27 * a + 4 * b)
    )
    back = b < -0.581
    y[back] += 0.68 * (b[back] + 0.581)
    z = np.where(
        back, 0.492 + 0.013 * np.cos(a * 17 + 4 * b) + 0.007 * np.sin(9 * b + a), z
    )
    pts = np.stack([x, y, z], 2) @ m.T + o
    coat = (0.31, 0.374, 0.388)
    fabric("Jacket", pts, "Coat", coat, 1, 0.005, ([4, -5], (0.062, 0.088, 0.117)))
    for sign in [-1, 1]:
        a, b = np.meshgrid(np.linspace(0, 2 * pi, 35), np.linspace(0, 1, 52))
        r = (
            0.086
            - 0.033 * b
            + 0.006 * np.sin(a * 5 + b * 8)
            + 0.007 * np.sin(37 * b + 2 * a)
        )
        p = (
            np.stack(
                [
                    sign * (0.222 + 0.107 * np.sin(b * 2) + r * np.cos(a)),
                    0.226 - 0.139 * b + r * np.sin(a),
                    0.913 - 0.67 * b + 0.021 * np.cos(a),
                ],
                2,
            )
            @ m.T
            + o
        )
        fabric(
            "Sleeves", p, "Coat", coat, 1.2, 0.0028, ([-2, -5], (0.052, 0.087, 0.104))
        )
    shoe("BedShoes", [-3.702, -1.087, 0.001], -0.45, (0.28, 0.159, 0.103))
    shoe("BedShoes", [-3.487, -1.146, 0.001], -0.86, (0.28, 0.159, 0.103))
