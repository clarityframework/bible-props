from mesh import *

lights = []


def pieces(a, b, size, jitter=0.32):
    n = max(1, int(round((b - a) / size + R(-0.42, 0.42))))
    w = R(1 - jitter, 1 + jitter, n)
    cuts = np.r_[a, a + np.cumsum(w) * (b - a) / sum(w)]
    return zip((cuts[:-1] + cuts[1:]) * 0.5, np.diff(cuts))


def stone():
    x = R(-0.075, 0.075)
    return V([0.91 + x, 0.9, 0.88 - x]) * R(0.67, 1.06)


def wall(name, a, b, y, z0, z1, depth=0.46, side=False, row=0.315, cap=False):
    def place(x, z):
        return (y, x, z) if side else (x, y, z)

    turn = pi / 2 if side else 0
    sill = z0 - 0.074 if z0 <= 0 else z0 + 0.009
    block(
        name,
        "Mortar",
        place((a + b) / 2, (z1 + sill - 0.01) / 2),
        (b - a - 0.084, depth - 0.082, z1 - sill - 0.01),
        (0.54, 0.52, 0.48),
        turn,
        0.007,
        0,
    )
    for z, h in pieces(z0, z1, row, 0.24):
        for x, w in pieces(a, b, 0.4 + 1.1 * h):
            hue = stone() * min(1, 0.63 + max(0, z - 0.1) * 0.56)
            block(
                name,
                "Lime",
                place(x, z),
                (w - 0.008, depth + R(-0.014, 0.029), h - 0.009),
                hue,
                turn,
                R(0.014, 0.034),
                0.91,
                0,
            )
    if cap:
        for x, w in pieces(a, b, 1.12):
            block(
                name,
                "Paving",
                place(x, z1 + 0.066),
                (w - 0.008, depth + 0.09, 0.134),
                stone(),
                turn,
                0.019,
                0.78,
                2,
            )


def pave(name, a, b, l, r, z=0, sz=0.82):
    block(
        name,
        "Mortar",
        ((a + b) * 0.5, (l + r) * 0.5, z - 0.145),
        (b - a, r - l, 0.25),
        (0.35, 0.32, 0.3),
        0,
        0.003,
        0,
    )
    for y, d in pieces(l, r, sz * 0.68, 0.27):
        for x, w in pieces(a, b, sz, 0.44):
            color = stone() * R(0.64, 0.97) if z < 1 else V([1, 0.96, 0.92]) * R(0.85, 1.0)
            block(
                name,
                "Paving",
                (x, y, z - 0.045 + R(-0.004, 0.004)),
                (w - 0.006, d - 0.006, 0.09),
                color,
                R(-0.009, 0.009),
                R(0.009, 0.021),
                0.92 if z < 1 else 0.5,
                0,
            )


def planks(name, x, y, z, w, h, side=0, shade=1, bolts=True):
    m = spin(side)

    def at(a, b, c):
        return m @ V([a, b, c]) + [x, y, z]

    for a, s in pieces(-w / 2, w / 2, 0.155, 0.18):
        block(
            name,
            "Timber",
            at(a, 0, h / 2),
            (s - 0.002, 0.065, h - R(0.003, 0.011)),
            R(0.36, 0.72) * shade,
            side,
            0.004,
            0.57,
            1,
        )
    for t in (0.16, 0.8):
        block(
            name,
            "Timber",
            at(0, -0.05, h * t),
            (w - 0.015, 0.048, 0.1),
            0.74 * shade,
            side,
            0.006,
            0.44,
            2,
        )
        if bolts:
            for u in [-0.41, -0.31, 0.31, 0.41]:
                pole(
                    name,
                    "Iron",
                    at(w * u, -0.073, h * t),
                    at(w * u, -0.088, h * t),
                    0.015,
                    0.23,
                    8,
                    0.011,
                )
    if bolts:
        center = at(w * 0.28, -0.093, h * 0.46)
        pole(
            name,
            "Bronze",
            at(w * 0.28, -0.032, h * 0.49),
            at(w * 0.28, -0.096, h * 0.49),
            0.02,
            (0.63, 0.49, 0.26),
            12,
        )
        tube(
            name,
            "Bronze",
            [center + m @ [0.054 * cos(t), 0, 0.054 * sin(t)] for t in np.linspace(0, 2 * pi, 24)],
            0.007,
            (0.53, 0.37, 0.16),
            7,
        )


def oil(part, x, y, z, angle=0, power=1):
    def at(u, v, h):
        return spin(angle) @ [u, v, h] + [x, y, z]

    clay = (0.68, 0.38, 0.216)
    lathe(
        part,
        "Terracotta",
        (x, y, z),
        [
            (0.001, 0),
            (0.033, 0),
            (0.056, 0.018),
            (0.059, 0.031),
            (0.054, 0.042),
            (0.033, 0.05),
            (0.034, 0.055),
            (0.029, 0.057),
            (0.026, 0.056),
            (0.025, 0.042),
            (0.029, 0.02),
        ],
        clay,
        36,
        rough=0.014,
    )
    lathe(
        part,
        "Terracotta",
        at(0, -0.056, 0),
        [(0.006, 0.01), (0.023, 0.029), (0.026, 0.039), (0.02, 0.046), (0.01, 0.043), (0.01, 0.03)],
        clay,
        22,
        spin(angle),
        0.015,
        stretch=(1, 1.46),
    )
    lathe(part, "Water", (x, y, z + 0.046), [(0.026, 0), (0.0001, 0)], (0.039, 0.015, 0.009))
    base = at(0, -0.074, 0.048)
    pole(part, "Carbon", at(0, -0.058, 0.04), base, 0.0055, 0.071)
    lathe(
        part,
        "WickLight",
        base,
        [(0.002, 0), (0.008, 0.008), (0.0082, 0.015), (0.004, 0.029), (0.00025, 0.046)],
        1,
        12,
        frame((0.126, 0.01, 1)),
    )
    lights.append(dict(part=part, xyz=(base + [0, 0, 0.043]).round(5).tolist(), power=power))


def standard(x, y, z, angle, h, name):
    lathe(
        name,
        "Chalk",
        (x, y, z),
        [
            (0.001, 0),
            (0.177, 0),
            (0.179, 0.07),
            (0.134, 0.09),
            (0.091, 0.13),
            (0.078, 0.19),
            (0.059, h - 0.16),
            (0.068, h - 0.139),
            (0.085, h - 0.133),
            (0.087, h - 0.088),
            (0.153, h - 0.063),
            (0.162, h - 0.012),
            (0.148, h),
            (0.001, h),
        ],
        0.79,
        24,
        rough=0.009,
    )
    oil(name, x, y, z + h, angle, 1.05)


def urn(name, pos, h, mat="Terracotta", tint=(0.77, 0.335, 0.175), water=False):
    profile = [
        (0.001, 0),
        (0.245, 0),
        (0.261, 0.038),
        (0.261, 0.084),
        (0.303, 0.128),
        (0.369, 0.25),
        (0.421, 0.53),
        (0.425, 0.638),
        (0.403, 0.755),
        (0.363, 0.821),
        (0.289, 0.892),
        (0.277, 0.938),
        (0.294, 0.949),
        (0.305, 0.972),
        (0.302, 0.994),
        (0.271, 1),
        (0.248, 0.986),
        (0.241, 0.943),
        (0.266, 0.861),
        (0.328, 0.77),
        (0.362, 0.638),
        (0.001, 0.111),
    ]
    lathe(name, mat, pos, V(profile) * h, tint, 56, rough=0.008)
    for a in [0, pi]:
        tube(
            name,
            mat,
            [
                V(pos) + h * spin(a) @ [0.37 + 0.102 * cos(t), 0, 0.712 + 0.178 * sin(t)]
                for t in np.linspace(-1.48, 1.883, 16)
            ],
            0.032 * h,
            tint,
            9,
        )
    for z, r in [(0.194, 0.344), (0.228, 0.363), (0.816, 0.37), (0.841, 0.349)]:
        lathe(
            name,
            mat,
            pos,
            V([(r - 0.004, z - 0.014), (r + 0.002, z), (r - 0.006, z + 0.008)]) * h,
            V(tint) * 0.69,
            52,
            rough=0.004,
        )
    if water:
        lathe(
            name,
            "Water",
            V(pos) + [0, 0, 0.92 * h],
            [(0.261 * h, 0), (0.00001, 0)],
            (0.081, 0.142, 0.13),
            48,
        )


def face(name, mat, origin, u, v, col=1, repeat=(1, 1)):
    p = V(origin) + np.array([[0, 0], [1, 0], [0, 1], [1, 1]]) @ V([u, v])
    add(name, mat, p, grid(2, 2), V([[0, 1], [1, 1], [0, 0], [1, 0]]) * repeat, col)


def bedrock(name, x, y, z, a, b, h, col=0.87, mat="Tuff", k=0.056):
    block(name, mat, (x, y, z), (a, b, h), col, 0, k, 0.98, 3)


def slab(name, x, y, z, w, d, h, mat="Stucco", col=0.88, angle=0, b=0.014):
    block(name, mat, (x, y, z + h / 2), (w, d, h), col, angle, b, 0.46)


def section(name, a, b, c, height, holes=(), side=False, d=0.39, mat="Stucco", col=0.91, z0=0):
    def panel(x, y, z, w):
        if y - x < 0.001 or w - z < 0.001:
            return
        u, v = (c, (x + y) / 2) if side else ((x + y) / 2, c)
        slab(name, u, v, z, y - x, d, w - z, mat, col, side * pi / 2)

    for l, r, lo, hi in holes:
        panel(a, l, z0, height)
        panel(l, r, z0, lo)
        panel(l, r, hi, height)
        a = r
    panel(a, b, z0, height)


def column(name, x, y, r, h, z=0, tint=0.99, fluted=False):
    slab(name, x, y, z, 2.73 * r, 2.73 * r, 0.39 * r, "Paving", 0.99)
    ring = [
        (0.01, 0.32),
        (1.24, 0.37),
        (1.29, 0.52),
        (1.24, 0.62),
        (1.07, 0.67),
        (0.99, 0.85),
        (1.1, 0.91),
        (1.11, 1.04),
        (1, 1.09),
    ]
    top = [
        (0.84, 1.3),
        (0.93, 1.25),
        (0.96, 1.16),
        (0.9, 1.05),
        (0.92, 0.93),
        (1.07, 0.66),
        (1.24, 0.54),
        (1.28, 0.41),
        (1.22, 0.36),
        (0.1, 0.36),
    ]
    for prof, base in [(ring, z), (top, z + h)]:
        lathe(
            name,
            "Chalk",
            (x, y, base),
            [(a * r, b * r * (-1 if base > z else 1)) for a, b in prof],
            1,
            40,
        )
    lathe(
        name,
        "Chalk",
        (x, y, z),
        [(0.975 * r, 1.05 * r), (0.996 * r, h * 0.29), (0.94 * r, h * 0.59), (0.824 * r, h - 1.28 * r)],
        tint,
        72 if fluted else 36,
        rough=0.002,
        flute=0.043 if fluted else 0,
    )
    slab(name, x, y, z + h - 0.42 * r, 2.76 * r, 2.76 * r, 0.42 * r, "Chalk", 1)
    if fluted:
        for a in np.arange(14) * pi / 7:
            m = spin(a)
            lathe(
                name,
                "Chalk",
                m @ [1.003 * r, 0, h - 0.786 * r] + [x, y, z],
                V([(0.085, -0.26), (0.206, -0.06), (0.157, 0.14), (0.012, 0.25)]) * r,
                0.95,
                8,
                m,
            )


def arch(name, x, y, h, r, d, t=0.29, angle=0, mat="Paving", col=0.98, k=19, fill=False):
    # Voussoirs and optional spandrel. Local extruded axis +Y.
    rot = spin(angle)
    for i in range(k):
        a, b = i * pi / k + 0.001, (i + 1) * pi / k - 0.001
        e = R(-0.006, 0.006)
        prof = [
            (r * cos(a), r * sin(a)),
            ((r + t) * cos(a), (r + t) * sin(a)),
            ((r + t) * cos(b), (r + t) * sin(b)),
            (r * cos(b), r * sin(b)),
        ]

        def solid(outline, depth, tint):
            p = np.array([[u, j, v] for j in (-depth, depth) for u, v in outline])
            for ids in (
                [0, 1, 3, 2],
                [5, 4, 6, 7],
                [4, 0, 7, 3],
                [1, 5, 2, 6],
                [4, 5, 0, 1],
                [3, 2, 7, 6],
            ):
                q = p[ids]
                uv = (
                    q[:, [0, 2]]
                    if ids[0] in [0, 5]
                    else np.array([[0, 0], [2 * depth, 0], [0, t], [2 * depth, t]])
                )
                add(name, mat, q, grid(2, 2), uv, tint, rot=rot, pos=[x, y, h])

        solid(prof, d / 2 + e, V(col) * R(0.74, 1.02))
        if fill:
            solid(
                [prof[1], (prof[1][0], r + t + 0.12), (prof[2][0], r + t + 0.12), prof[2]],
                d / 2 - 0.033,
                col,
            )


def terrain(x, y, z, w, d, col=1, loose=0):
    slab("Ground", x, y, z - 0.29, w, d, 0.29, "Road", col)
    for i in range(loose):
        a, b = R(x - w * 0.47, x + w * 0.47), R(y - d * 0.47, y + d * 0.47)
        s = R(0.028, 0.104)
        block(
            "Scree",
            "Lime",
            (a, b, z),
            (s * 1.38, s, s * R(0.45, 0.85)),
            stone(),
            R(-3, 3),
            s * 0.27,
            0.98,
        )


def ceiling(name, x1, x2, y1, y2, z, side=False):
    slab(name, (x1 + x2) / 2, (y1 + y2) / 2, z, x2 - x1 + 0.17, y2 - y1 + 0.17, 0.26, "Stucco")
    if side:
        for y in np.arange(y1 + 0.32, y2, 0.68):
            slab(name, (x1 + x2) / 2, y, z - 0.176, x2 - x1 + 0.097, 0.139, 0.19, "Timber", 0.73)
    else:
        for x in np.arange(x1 + 0.32, x2, 0.68):
            slab(name, x, (y1 + y2) / 2, z - 0.176, y2 - y1 + 0.097, 0.139, 0.19, "Timber", 0.73, pi / 2)


def table(name, x, y, z, w, d, h):
    for i in (-1, 1):
        for j in (-1, 1):
            lathe(
                name,
                "Timber",
                (x + i * w * 0.407, y + j * d * 0.34, z),
                [
                    (0.042, 0),
                    (0.054, 0.031),
                    (0.043, 0.069),
                    (0.029, 0.108),
                    (0.041, h * 0.64),
                    (0.056, h * 0.67),
                    (0.049, h * 0.71),
                    (0.048, h - 0.06),
                ],
                0.65,
                12,
            )
    slab(name, x, y, z + h - 0.083, w, d, 0.083, "Timber", 0.74)
    for j in (-1, 1):
        slab(name, x, y + j * d * 0.34, z + h - 0.151, w * 0.85, 0.059, 0.087, "Timber", 0.47)


def scroll(name, x, y, z, a=0, w=0.37):
    m = spin(a)
    for i in range(2):
        p = m @ [-w * 0.5, 0, 0.035 + i * 0.034] + [x, y, z]
        p2 = m @ [w * 0.5, 0, 0.035 + i * 0.034] + [x, y, z]
        pole(name, "Wool", p, p2, 0.032, [0.827, 0.745, 0.52], 20)
        for j in (-1, 1):
            t = [x, y, z + 0.035 + i * 0.034]
            pole(
                name,
                "Timber",
                m @ [j * w * 0.305, 0, 0] + t,
                m @ [j * (w * 0.305 + 0.014), 0, 0] + t,
                0.033,
                0.42,
                16,
            )
