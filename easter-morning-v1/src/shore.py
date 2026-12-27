"""Late table and lakeshore. No baked shadows or external maps."""

from land import *


def loaf(s, centre, broken):
    r = s.r
    for side in (-1, 1) if broken else (0,):
        a, t = np.meshgrid(lin(-pi / 2, pi / 2 if side else 3 * pi / 2, 111), lin(0.0001, pi - 0.0001, 57))
        d = (
            0.133
            * sin(t) ** 0.83
            * (1 + 0.044 * cos(a * 5) + 0.026 * sin(9 * a + 1.6 * t) + 0.016 * sin(16 * a))
        )
        z = 0.031 * (1 + cos(t)) + 0.0021 * sin(a * 5 + t * 8) * sin(t) ** 2
        x = 0.84 * d * cos(a)
        y = d * sin(a)
        crumb = 0.006 * sin(y * 109) + 0.003 * sin(y * 231 + z * 105) + 0.002 * cos(y * 643)
        lift = 0.0014 * cos(489 * x) * sin(293 * y) + 0.0031 * sin(63 * x + 2 * sin(31 * y)) * cos(y * 92)
        bands = (np.maximum(0, cos((x + 0.321 * y) * 116 + 1.48 * sin(y * 83)))) ** 11 * 0.005
        z += np.maximum(0, sin(t)) ** 0.85 * (lift * 0.74 - bands * 0.41)
        if side:
            x = (x + 0.031 + 0.14 * y) * side + crumb
        crust = (
            0.676
            + 0.173 * cos(t * 3 + a * 6)
            + 0.144 * sin(482 * y + 3 * t) * sin(x * 583)
            + 0.196 * sin(79 * y + 83 * x)
        )
        crust = np.clip(crust + bands * 117, 0.23, 1.42)
        s.grid("Loaf", CLAY, xyz(x, y, z) + centre, a, t, crust[..., None] * [0.713, 0.342, 0.103])
        if side:
            j, b = np.meshgrid(lin(0, 1, 13), np.arange(len(z)))

            def tween(q):
                return q[:, :1] * (1 - j) + q[:, -1:] * j

            p = xyz(tween(x) + r.normal(0, 0.0017, j.shape) * sin(pi * j), tween(y), tween(z))
            porosity = r.uniform(0.569, 1.16, j.shape)
            s.grid("Tear", FLAT, p + centre, j, b, porosity[..., None] * [0.982, 0.814, 0.592])
    if broken:
        for j in range(48):
            p = centre + r.uniform([-0.067, -0.16, 0.0008], [0.067, 0.16, 0.0009])
            s.ball("Crumb", p, [0.003, 0.0017, 0.0016], stone * 0.91, 6, CLAY)


def meal():
    s = Model(553)
    s.plane("Earth", SOIL, [-3, -3.5, 0], [5.9, 0, 0], [0, 7, 0], 0.048, 0.002, 0.88)
    for j in range(5):
        y = (j - 2) * 0.193
        s.solid(
            "Boards",
            WOOD,
            [0, y, 0.464],
            [1.542, 0.192, 0.059],
            0,
            cedar * s.r.uniform(0.83, 1.24),
            0.018,
            0.007,
            5,
        )
        for k in range(144):
            x = s.r.uniform(-0.553, 0.54)
            z = 0.4937 + s.r.uniform(0, 0.00031)
            s.brick(
                "Grain",
                [x, y + s.r.uniform(-0.091, 0.091), z],
                [s.r.uniform(0.061, 0.42), s.r.uniform(0.0004, 0.002), 0.00025],
                cedar * s.r.uniform(0.37, 1.65),
                WOOD,
                0.005 * sin(k),
            )
    for x in [-0.614, 0.614]:
        for y in [-0.347, 0.347]:
            s.brick("Leg", [x, y, 0.219], [0.071, 0.077, 0.438], cedar, WOOD)
    # Aperture on the west side, +X in this local room.
    s.plane("Lime", CUT, [-3, -3, 0], [5.6, 0, 0], [0, 0, 3.14], 0.049, 0.012, 0.74)
    s.plane("Lime", CUT, [2.6, 3, 0], [-5.6, 0, 0], [0, 0, 3.14], 0.049, 0.012, 0.71)
    for y, w in [(-3, 1.709), (0.058, 2.96)]:
        s.plane("Lime", CUT, [2.595, y, 0], [0, w, 0], [0, 0, 3.14], 0.036, 0.014, 0.914)
        for i in range(6):
            s.solid(
                "Jamb",
                LEDGE,
                [2.59, y + (w - 0.094 if y < 0 else 0.094), 0.18 + 0.352 * i],
                [0.316, 0.216, 0.35],
                0,
                0.89,
                0.121,
                0.026,
                5,
            )
    s.brick("Lintel", [2.61, -0.614, 2.25], [0.35, 1.787, 0.28], cedar, WOOD)
    s.brick("Lime", [2.61, -0.614, 2.797], [0.181, 1.735, 0.85], stone, CUT)
    s.brick("Corner", [2.68, 3, 1.48], [0.168, 0.16, 3.22], stone, CUT)
    s.brick("Roof", [0, 0, 3.14], [6, 7, 0.23], cedar, WOOD)
    s.plane("Outside", SOIL, [2.61, -26, -0.011], [121, 0, 0], [0, 52, 0], 0.66, 0.01, 0.89)
    tree(s, [8.4, 1.76, 0], 3.24, 1)
    ridge(s)
    loaf(s, V([0.026, 0.011, 0.496]), True)
    return s


def coals(s):
    r = s.r
    for j in range(79):
        a = 2.4 * j
        d = 0.21 * np.sqrt((j + 0.1) / 79)
        o = V([d * cos(a), d * sin(a), 0.093 - 0.061 * (d / 0.21) ** 2 + r.uniform(-0.006, 0.016)])
        dims = r.uniform([0.04, 0.036, 0.03], [0.105, 0.082, 0.082])
        c = V([0.043, 0.029, 0.025]) * r.uniform(0.5, 1.99)
        if j % 5 == 0:
            c = V([0.315, 0.26, 0.207])
        s.solid("Char", DARK, o, dims, a, c, 0.344, 0.177, 4)
        for k in range(3):
            p = o + (r.uniform(-0.32, 0.32) * X + r.uniform(-0.4, 0.4) * Y + 0.439 * Z) * dims
            s.ball(
                "Embers",
                p,
                dims * [0.216, 0.11, 0.094],
                V([0.886, 0.363, 0.04]) * r.uniform(0.091, 1),
                7,
                WICK,
            )
    for j in range(348):
        a = r.uniform(-pi, pi)
        d = r.uniform(0.184, 0.306)
        s.solid(
            "Ash",
            DARK,
            [d * cos(a), d * sin(a), 0.002],
            r.uniform(0.004, 0.017, 3),
            a,
            stone * r.uniform(0.126, 0.46),
            0.38,
            0.166,
            2,
        )


def fish(s):
    o = V([-0.024, 0.012, 0.149])
    a, u = np.meshgrid(lin(0, 2 * pi, 61), lin(-0.176, 0.145, 133))
    R = np.interp(
        u,
        [-0.176, -0.157, -0.115, -0.064, -0.02, 0.024, 0.08, 0.114, 0.139, 0.145],
        [0.003, 0.029, 0.043, 0.056, 0.057, 0.052, 0.032, 0.018, 0.014, 0.006],
    )
    # Dark dorsal edge and staggered scales around the midline.
    cell = (u + 0.184) * 92.0
    pitch = a * 6.2 + 0.5 * (np.floor(cell) % 2)
    edge = np.hypot((cell % 1) - 0.53, (pitch % 1) - 0.5)
    scales = np.exp(-(((edge - 0.46) / 0.096) ** 2)) * np.clip((u + 0.111) * 116, 0, 1)
    p = xyz(1.27 * R * cos(a), u, 0.653 * R * sin(a) + 0.00069 * scales)
    m = (
        0.66
        + 0.438 * cos(a)
        + 0.183 * sin(112 * u + 0.36 * sin(8 * a))
        + 0.049 * cos(4 * a + 411 * u)
        - 0.148 * scales
        + 0.069 * s.r.normal(size=u.shape)
    )
    c = V([0.051, 0.043, 0.032]) + m[..., None] * [0.39, 0.343, 0.303]
    s.grid("Fish", CLAY, p + o, a, u, c)
    s.ball("Eye", o + [-0.012, -0.136, 0.022], [0.012, 0.011, 0.006], ochre * 0.64, 21)
    s.ball("Eye", o + [-0.012, -0.136, 0.026], [0.007, 0.006, 0.004], dark * 0.226, 19)
    s.ball("Eye", o + [-0.014, -0.136, 0.030], [0.00171, 0.0014, 0.00071], stone, 11)
    for kind, level, wid in [("Gill", -0.114, 0.98), ("Mouth", -0.171, 0.72)]:
        a = np.linspace(0.11, pi * 0.92, 26)
        y = level + sin(a) * (0.017 if kind == "Gill" else 0.005)
        d = np.interp(y, u[:, 0], R[:, 0])
        p = xyz(1.27 * d * cos(a), y, 0.653 * d * sin(a) + 0.00041) + o
        for A, B in zip(p, p[1:]):
            s.bar(kind, A, B, 0.001341, void, DARK, 6)
    j, v = np.meshgrid(lin(-1, 1, 44), lin(0, 1, 16))
    p = xyz(
        -0.04 - 0.037 * v + 0.021 * j * j * v,
        -0.006 + 0.086 * j + 0.023 * v,
        0.019 * sin(v * 3) + 0.003 * cos(j * 36),
    )
    s.grid("Dorsal fin", CLAY, p + o, j, v, (0.67 + 0.21 * cos(46 * j))[..., None] * [0.403, 0.227, 0.094])
    j, v = np.meshgrid(lin(-1, 1, 32), lin(0, 1, 18))
    p = xyz(
        j * (0.012 + v * 0.045), 0.126 + v * (0.057 + 0.026 * abs(j)), 0.002 * cos(j * 19) * v - 0.013 * v
    )
    s.grid("Tail", CLAY, p + o, j, v, (0.62 + 0.19 * cos(41 * j))[..., None] * [0.44, 0.243, 0.084])
    for x in [-1, 1]:
        p = xyz(
            x * (0.034 + 0.035 * v) - 0.005 * j,
            0.052 * v + 0.014 * j - 0.086,
            0.019 * (1 - v) + 0.002 * cos(j * 18),
        )
        s.grid("Fin", CLAY, p + o, j, v, (0.61 + 0.17 * cos(j * 37))[..., None] * [0.561, 0.325, 0.127])


def boat(s):
    # Waterlines around the keel, ending in a higher stern.
    label = "Return"

    def P(u, t, side):
        y = side * 1.15 * (0.004 + np.maximum(0, 1 - abs(u) ** 2.63) ** 0.70) * np.sin(t * pi / 2) ** 0.73
        z = -0.47 + 1.16 * t + 0.39 * abs(u) ** 3.8 * (0.54 + 0.46 * t) * (1 - 0.18 * u)
        return xyz(u * (3.62 + 0.53 * t), y, z)

    for side in [-1, 1]:
        for j in range(9):
            u, t = np.meshgrid(lin(-1, 1, 104), lin(j / 9, (j + 1) / 9, 4))
            p = P(u, t, side)
            s.grid(label, WOOD, p, u, t, cedar * s.r.uniform(0.59, 1.14))
            q = p[-1]
            for a, b in zip(q, q[1:]):
                s.bar(label, a, b, 0.014 if j != 8 else 0.047, cedar * 0.47, WOOD, 5)
    for j in [-1, 1]:
        s.bar(label, [j * 3.62, 0, -0.263], [j * 4.204, 0, 1.229], 0.064, cedar * 0.461, WOOD, 9)
    for x in [-2.49, -1.3, 0, 1.3, 2.49]:
        s.brick(label, [x, 0, 0.493], [0.278, 1.993 - 0.051 * x * x, 0.08], cedar, WOOD)
    for j, x in enumerate([-1.3, 0, 1.3]):
        s.ball(
            label,
            [x, 0.132 * (-1) ** j, 0.952],
            [0.189, 0.24, 0.453],
            [roof, stone * 0.73, TEAL][j],
            13,
            FLAX,
        )
        s.ball(label, [x, 0.182 * (-1) ** j, 1.466], [0.115, 0.105, 0.158], cedar, 12)
        s.ball(label, [x - 0.017, 0.182 * (-1) ** j, 1.541], [0.119, 0.107, 0.114], dark * 0.45, 11, FLAX)
        for side in (-1, 1):
            p = V([x + 0.31, side * 0.551, 0.771])
            arm = V([x + 0.062, side * 0.165 + 0.132 * (-1) ** j, 1.257])
            elbow = (arm + p) / 2 + [-0.076, side * 0.085, -0.053]
            s.bar(label, arm, elbow, 0.103, [roof, stone * 0.73, TEAL][j], FLAX, 9, 0.067)
            s.bar(label, elbow, p, 0.062, cedar, CLAY, 9, 0.046)
            s.ball(label, p, [0.067, 0.063, 0.071], cedar, 9)
            s.bar(label, p, p + [0.61, side * 1.94, -0.918], 0.029, cedar, WOOD, 8)
            s.bar(
                label,
                p + [0.45, side * 1.67, -0.818],
                p + [0.742, side * 2.53, -1.193],
                0.073,
                cedar,
                WOOD,
                8,
            )
    for j in range(22):
        u = np.linspace(0, 1, 25)
        v = np.where(j % 2, u, 1 - u) + (j // 2) / 10
        p = xyz(
            -4.12 - 4.6 * u,
            0.05 + (v - 1) * u * 1.146,
            1.034 * np.maximum(0, 1 - u * 3) ** 1.54 + 0.019 * sin(v * 35),
        )
        for a, b in zip(p, p[1:]):
            s.bar(label, a, b, 0.009, stone * 0.74, FLAT, 4)
    s.at(label, [8.77, 5.18, -0.14], pi + 0.674)
    s.glide = {label: [-3.43, -2.739, 0.0]}


def shore():
    s = Model(214)
    ridge(s, True)
    x, y = np.meshgrid(np.r_[lin(-16, 1, 62), lin(1.01, 4.3, 62)], lin(-18, 18, 132))
    z = -np.maximum(0, x - 1.0) * (0.326 + 0.083 * cos(y * 2 + x))
    s.grid(
        "Shore",
        SOIL,
        xyz(x, y, z),
        x,
        y,
        (0.703 + 0.062 * cos(3 * x + y * 4))[..., None] * [0.88, 0.766, 0.689],
    )
    x, y = np.meshgrid(
        np.r_[lin(0.93, 25, 288), 29, 43, 70, 150, 372], np.r_[-400, -24, lin(-13, 19, 248), 30, 50, 400]
    )
    z = (
        -0.14
        + 0.017 * sin(x * 5.34 + y * 0.763)
        + 0.014 * sin(x * 6 - y * 1.39)
        + 0.006 * cos(y * 4.9 + x * 13)
        + 0.003 * sin(y * 12 - 29 * x)
    )
    s.grid("Ripples", 15, xyz(x, y, z), x, y, [0.027, 0.103, 0.123])
    r = s.r
    scatter(
        s,
        (
            (x, y, -max(0, x - 1) * 0.34, r.uniform(0.016, 0.163))
            for x, y in r.uniform([-0.91, -3.6], [1.81, 4.1], (771, 2))
            if np.hypot(x, y) > 0.65
        ),
    )
    scatter(
        s,
        (
            (x, y, -0.006, r.uniform(0.008, 0.031))
            for x, y in r.uniform([-1, -0.96], [0.82, 0.981], (433, 2))
            if np.hypot(x, y) > 0.38 and np.hypot(x - 0.026, y - 0.321) > 0.16
        ),
    )
    coals(s)
    fish(s)
    loaf(s, V([0.026, 0.347, 0.002]), False)
    boat(s)
    return s
