"""Small chamber and a separate writing table, including corrected copy."""

from hall import *


def pack(s):
    s.solid("Satchel", FLAX, [0, 0, 0.212], [0.57, 0.298, 0.426], 0, NUT, 0.39, 0.044, 12)
    s.solid("Overlap", FLAX, [0, -0.132, 0.32], [0.549, 0.062, 0.212], 0, cedar, 0.28, 0.034, 8)
    for x in (-0.147, 0.147):
        s.b("Strap", [x, -0.165, 0.228], [0.041, 0.016, 0.322], dark, WOOD)
        s.b("Brass toggle", [x, -0.177, 0.235], [0.066, 0.019, 0.018], BRASS, BRONZE)
        for y in (-0.12, 0.12):
            s.b("Strap", [x, y, 0.273], [0.034, 0.03, 0.293], dark, WOOD)
        s.b("Strap", [x, 0, 0.426], [0.037, 0.256, 0.018], dark, WOOD)
    s.bar("Blanket roll", [-0.334, 0, 0.532], [0.334, 0, 0.532], 0.11, MILK, FLAX, 26)
    for d in D:
        s.bar("Rope", [0.195 * d, 0, 0.532], [0.219 * d, 0, 0.532], 0.115, cedar, FLAX, 24)
        s.ball("Fold", [0.332 * d, 0, 0.532], [0.013, 0.11, 0.11], MILK * 0.77, 20, FLAX)
        a = np.linspace(0, pi * 6, 53)
        t = xyz(0.346 * d, (0.013 + 0.0048 * a) * cos(a), 0.532 + (0.013 + 0.0048 * a) * sin(a))
        for u, v in zip(t, t[1:]):
            s.bar("Selvage", u, v, 0.0038, TUFA, FLAX, 6)


def table(s):
    for j in range(4):
        s.solid(
            "Tabletop",
            WOOD,
            [0, 0.48 + (j - 1.5) * 0.234, 0.731],
            [2.084, 0.233, 0.078],
            0,
            NUT * s.r.uniform(0.75, 0.96),
            0.036,
            0.003,
            12,
        )
    for x in D:
        for y in D:
            p = V([x * 0.868, 0.48 + y * 0.349, 0])
            s.profile(
                "Table legs",
                p,
                [
                    (0.055, 0),
                    (0.044, 0.148),
                    (0.056, 0.189),
                    (0.038, 0.211),
                    (0.031, 0.397),
                    (0.052, 0.48),
                    (0.049, 0.534),
                    (0.058, 0.694),
                ],
                NUT,
                WOOD,
                16,
            )
            s.band("Ring", p, 0.058, 0.179, 0.027, BRASS, BRONZE)
        s.b("Brace", [0, 0.48 + x * 0.361, 0.62], [1.751, 0.041, 0.138], cedar, WOOD)
        s.b("Brace", [x * 0.871, 0.48, 0.225], [0.048, 0.728, 0.059], cedar, WOOD)
    stool(s, V([0.0, -0.494, 0]), 0.442, False)
    s.seat.append([0, -0.494, 0.442, 0])


def leaf(s, x, y, a, k):
    u, v = np.meshgrid(lin(-0.5, 0.5, 42), lin(-0.5, 0.5, 53))
    z = (
        0.7711
        + 0.0027 * (0.5 + 0.5 * sin(v * 21 + 5 * u))
        + 0.0087 * (u * 2) ** 10
        + 0.0117 * (2 * v) ** 10 * (1 + 0.55 * cos(8 * u))
    )
    p = xyz(u * 0.354 + 0.00124 * sin(47 * v), v * 0.428 + 0.0014 * sin(56 * u), z) @ yaw(a) + [x, y, 0]
    s.grid("Dittography" if k == 23 else "Clean copy", k, p, 0.5 + u, 0.5 - v, WHITE, False)


def wax(s):
    for d in D:
        p = V([-0.577 + 0.16 * d, 0.296, 0.786])
        s.solid("Tabula", WOOD, p, [0.308, 0.394, 0.029], 0, NUT, 0.072, 0.002, 9)
        s.b("Wax", p + [0, 0, 0.015], [0.266, 0.343, 0.005], V([0.164, 0.084, 0.031]), FLAT)
        for j in range(10):
            start = p + [-0.105, 0.133 - j * 0.029, 0.0179]
            s.bar("Ruling", start, start + [0.208, 0, 0], 0.00055, INK, FLAT, 6)
        for i in D:
            s.b("Hinge", p + [0.151 * -d, i * 0.125, 0.012], [0.027, 0.011, 0.017], dark, FLAX)
    # incised first word
    from ink import D as pen

    for i, ch in enumerate("ΠΙΣΤΕΥΟΜΕΝ"):
        p = V([-0.836 + i * 0.0205, 0.445, 0.8044])
        for stroke in pen[ch].split():
            points = [
                p + V([int(a) * 0.0024, -int(b) * 0.0022, 0]) for a, b in zip(stroke[::2], stroke[1::2])
            ]
            for a, b in zip(points, points[1:]):
                s.bar("Incision", a, b, 0.00075, YELLOW, FLAT, 5)
    s.bar("Stylus", [-0.577, 0.173, 0.806], [-0.344, 0.243, 0.806], 0.0043, BRASS, BRONZE, 12, 0.002)
    s.bar("Flat end", [-0.576, 0.173, 0.806], [-0.603, 0.164, 0.806], 0.004, BRASS, BRONZE, 12, 0.009)


def writing(s):
    table(s)
    wax(s)
    leaf(s, -0.018, 0.328, -0.056, 23)
    leaf(s, 0.471, 0.331, 0.047, 22)
    for i in range(3):
        a = V([-0.286, 0.66 + 0.089 * i, 0.812])
        s.bar("Roll", a, a + 0.457 * X, 0.043, MILK, FLAX, 35)
        for u in (0, 0.457):
            s.ball("Cut edge", a + X * u, [0.002, 0.042, 0.042], TUFA, 22, FLAX)
        for u in (0.067, 0.341):
            s.bar("Ties", a + u * X, a + (u + 0.017) * X, 0.044, WINE, FLAX, 20)
    s.flame([0.813, 0.736, 0.771])
    s.vase([0.799, 0.444, 0.77], 0.162, False, AZURE)
    for i in range(3):
        s.bar(
            "Reed",
            [0.799, 0.444, 0.91],
            [0.74 + 0.019 * i, 0.477 + 0.021 * i, 1.163 + 0.017 * i],
            0.004,
            NUT,
            WOOD,
        )
    s.bar("Pen", [0.212, 0.454, 0.777], [0.198, 0.18, 0.777], 0.0057, TUFA, WOOD, 12, 0.0037)
    s.bar("Nib", [0.198, 0.18, 0.777], [0.197, 0.162, 0.777], 0.0038, INK, WOOD, 12, 0.0008)
    for j in range(3):
        y = 1.94
        z = 0.461 + 0.42 * j
        s.b("Rack", [0.12, y, z], [2.05, 0.369, 0.044], NUT, WOOD)
        for i in range(s.r.integers(4, 14)):
            a = V([-0.772 + i * 0.146, y - 0.192 + s.r.uniform(-0.041, 0.064), z + 0.083])
            s.bar("Archives", a, a + 0.326 * Y, 0.061, MILK * s.r.uniform(0.63, 1), FLAX, 16)
            s.ball("End", a, [0.06, 0.007, 0.06], TUFA, 14, FLAX)
            s.ball("Core", a - 0.006 * Y, [0.022, 0.007, 0.022], cedar, 10)
    for i in D:
        s.b("Cheek", [0.12 + i * 1.003, 1.94, 0.891], [0.056, 0.41, 1.782], cedar, WOOD)
    s.b("Rack", [0.12, 1.94, 1.799], [2.061, 0.421, 0.056], NUT, WOOD)
    s.shot("desk", "書記の卓", [-1.59, -1.92, 1.566], [0, 0.392, 0.935], 68, 0, True)
    s.shot("tablet", "ろう板と鉄筆", [-0.783, -0.263, 1.413], [-0.564, 0.286, 0.84], 53, 1, True)
    s.shot("revision", "ΘΕΟΝ の重複を訂正", [-0.028, 0.347, 1.143], [-0.019, 0.434, 0.805], 51, 1, True)
    s.shot("folio", "二つの写し", [0.163, -0.078, 1.475], [0.196, 0.321, 0.799], 65, 1, True)


def bed(s):
    s.b("Cot", [0.67, 1.364, 0.353], [2.27, 0.979, 0.127], cedar, WOOD)
    for x in D:
        for y in D:
            s.profile(
                "Posts",
                [0.67 + x * 1.067, 1.364 + y * 0.424, 0],
                [
                    (0.058, 0),
                    (0.05, 0.164),
                    (0.074, 0.237),
                    (0.045, 0.314),
                    (0.047, 0.534),
                    (0.071, 0.56),
                    (0.002, 0.605),
                ],
                NUT,
                WOOD,
                15,
            )
    s.solid("Mattress", FLAX, [0.67, 1.364, 0.482], [2.031, 0.851, 0.161], 0, MILK, 0.454, 0.03, 13)
    s.solid("Bolster", FLAX, [1.371, 1.36, 0.639], [0.502, 0.726, 0.172], -0.056, WHITE, 0.64, 0.051, 15)
    u, v = np.meshgrid(lin(-0.615, 0.65, 86), lin(-0.965, 0.416, 123))
    fall = np.minimum(0, v + 0.492)
    z = 0.583 + fall - 0.017 * np.exp(-(((v + 0.49) / 0.082) ** 2))
    z += (
        0.014 * sin(u * 15 + 0.8 * cos(v * 8)) + 0.009 * cos(u * 29 + v * 4) + 0.007 * cos(u * 9 + v * 12)
    )
    y = 1.364 + np.maximum(v, -0.492) + fall * 0.215
    y += fall * 0.083 * sin(21 * u + v)
    color = np.where(
        ((abs(u + 0.591) < 0.026) | (abs(u + 0.524) < 0.009) | (abs(u - 0.411) < 0.064))[..., None],
        YELLOW,
        TEAL,
    )
    s.grid("Mantle", FLAX, xyz(u + 0.311, y, z + 0.012), u, v, color)
    s.piece("Travel gear", pack, [-1.195, 1.455, 0], 0.177)
    s.b("Chest", [-1.707, 0.026, 0.335], [0.606, 1.299, 0.67], cedar, WOOD)
    s.b("Lid", [-1.707, 0.026, 0.704], [0.645, 1.327, 0.068], NUT, WOOD)
    for i in D:
        s.b("Hasp", [-1.706, 0.468 * i, 0.742], [0.646, 0.051, 0.009], BRASS, BRONZE)
        s.b("Hasp", [-1.398, 0.468 * i, 0.346], [0.024, 0.051, 0.683], BRASS, BRONZE)
    s.flame([-1.657, -0.188, 0.74])
    s.vase([-1.755, 0.199, 0.74], 0.274, False, MILK)
    s.vase([1.711, -0.534, 0], 0.642, True)
    stool(s, V([0.73, 0.046, 0.0]), 0.439, False)
    s.seat.append([0.73, 0.046, 0.439, 180])
    s.shot("cot", "寝台と荷袋", [-0.846, -1.896, 1.326], [0.31, 1.19, 0.761], 73, 0, True)
    s.shot("chest", "荷ほどき前の部屋", [1.79, -1.574, 1.195], [-0.45, 0.714, 0.669], 74, 2, True)


def rooms(s, write):
    for i in D:
        s.b("Stucco", [0, 2.298 * i, 1.745], [4.84, 0.263, 3.49], MILK, LIME)
        s.b("Sill", [2.284 * i, 0, 0.558], [0.266, 4.496, 1.119], MILK, LIME)
        s.b("Header", [2.284 * i, 0, 3.076], [0.266, 4.496, 0.851], MILK, LIME)
        for j in D:
            s.b("Pier", [2.284 * i, j * 1.559, 1.886], [0.266, 1.392, 1.539], MILK, LIME)
        for z, t, c in [
            (0.356, 0.704, WINE if write else TEAL),
            (0.755, 0.035, YELLOW),
            (0.817, 0.054, WINE),
            (2.674, 0.05, TUFA),
            (2.764, 0.028, YELLOW),
        ]:
            s.b("Paint", [0, 2.161 * i, z], [4.32, 0.023, t], c, LIME)
            s.b("Paint", [2.14 * i, 0, z], [0.029, 4.32, t], c, LIME)
        for y in np.arange(-0.74, 0.75, 0.212):
            s.b("Window bars", [2.289 * i, y, 1.885], [0.053, 0.026, 1.561], NUT, WOOD)
        s.b("Window rail", [2.289 * i, 0, 1.819], [0.066, 1.746, 0.039], NUT, WOOD)
        s.b("Ledge", [2.154 * i, 0, 1.096], [0.331, 1.942, 0.096], WHITE)
        for j in range(-2, 3):
            x = 0.83 * j
            for d in D:
                s.b("Border", [x + d * 0.377, 2.156 * i, 1.752], [0.021, 0.041, 1.543], WINE, LIME)
                s.b("Border", [x, 2.156 * i, 1.752 + d * 0.765], [0.767, 0.043, 0.018], WINE, LIME)
    s.planks([0, -2.071, 0], 1.182, 2.195)
    s.b("Mortar", [0, 0, -0.059], [4.45, 4.45, 0.118], MILK, CHIPS)
    s.b("Roof", [0, 0, 3.446], [4.68, 4.68, 0.157], cedar, WOOD)
    for i in range(-2, 3):
        s.b("Joists", [i * 0.89, 0, 3.212], [0.146, 4.39, 0.354], NUT, WOOD)
    s.spots = [[-0.521, -1.259, 0], [0.723, -1.29, 0], [-1.079, -0.809, 46]]
    if write:
        writing(s)
    else:
        bed(s)
