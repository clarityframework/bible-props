from highland import *


def image_wall(s, name, k, x, y, z, w, h):
    u, t = np.meshgrid(lin(0, 1, 24), lin(0, 1, 32))
    s.grid(name, k, xyz(x + w * (u - 0.5), y, z + h * t), 0.001 + 0.998 * u, 0.999 - 0.998 * t, 1.0, False)


def house(s, x, y, z, w, d, h, c, label="House", door=True):
    front = y - d * 0.5
    if not door:
        s.brick(label, [x, y, z + h * 0.5], [w, d, h], c, CUT)
        s.brick(label, [x, front - 0.017, z + h * 0.29], [1.025, 0.039, h * 0.58], dark * 0.412)
    else:
        s.wall(
            label,
            x - w / 2,
            x + w / 2,
            front + 0.192,
            z,
            h,
            0.385,
            c,
            [opening(x, 1.125, 2.025)],
            course=0.547,
            show=False,
        )
        for i in [-1, 1]:
            s.brick(label, [x + i * (w - 0.41) / 2, y, z + h * 0.5], [0.41, d, h], c, CUT)
        s.brick(label, [x, y + (d - 0.427) * 0.5, z + h / 2], [w, 0.428, h], c, CUT)
        s.base(label, w, d, z, x, y)
    s.brick("Flat roof", [x, y, z + h], [w + 0.274, d + 0.295, 0.232], c * 0.782, CUT)
    for j in lin(x - w * 0.42, x + w * 0.42, max(2, int(w / 0.92))):
        s.brick("Joist", [j, front - 0.081, z + h - 0.173], [0.129, 0.298, 0.156], cedar, WOOD)
    return front


def bank(s):
    house(s, -4, 0.5, 0, 6.388, 5.86, 3.67, EARTH)
    for i in [-1, 1]:
        s.brick("Lintel", [-4 + 0.728 * i, -2.516, 1.076], [0.175, 0.188, 2.144], MILK, CUT)
        s.flame([-4 + i * 1.288, 0.874, 0], 0.876)
    s.brick("Small cross", [-4, 2.976, 1.584], [0.084, 0.034, 1.264], cedar, WOOD)
    s.brick("Small cross", [-4, 2.974, 1.798], [0.838, 0.037, 0.092], cedar, WOOD)
    s.palms(
        [
            [x, y, float(s.terrain(V([x]), V([y]))[0])]
            for x, y in [
                (165, 0.2),
                (170, 2.0),
                (166, 5.4),
                (163, 7.6),
                (157, 10.0),
                (162, 42.0),
                (161, 45.0),
                (161, 40.0),
                (-8, -3),
                (-9, -2.7),
                (-8, 0.6),
                (1, 2),
                (3, 4),
                (5, 6),
                (-4, 9),
                (-6.2, 8.4),
                (2, 22),
                (-3, 19),
                (-5, 13),
                (2, -12),
            ]
        ]
    )
    for j in range(12):
        house(
            s,
            -16.92 + (j % 2) * 5.46 + s.r.uniform(-0.41, 0.49),
            5 + j // 2 * 5.521 + s.r.uniform(-0.44, 0.44),
            0,
            4,
            4,
            s.r.uniform(2.656, 4.887),
            EARTH,
            "Hamlet",
            False,
        )
    for j in range(133):
        y = s.r.uniform(-37, 42)
        x = 7.34 + 1.37 * cos(y * 0.169) + s.r.uniform(0.02, 0.56)
        z = float(s.terrain(V([x]), V([y]))[0]) - 0.034
        for i in range(6):
            h = s.r.uniform(0.47, 1.523)
            p = V([x, y, z])
            q = p + s.r.uniform(-0.372, 0.371, 3) + h * Z
            s.bar("Reeds", p, q, 0.024, OLIVE * s.r.uniform(0.78, 2.46), LEAF, 4, 0.003)
    a, b = np.meshgrid(lin(-1, 1, 68), lin(0, 1, 16))
    for k in [-1, 1]:
        s.grid(
            "Hull",
            WOOD,
            xyz(
                23 + k * 0.99 * sin(b * pi / 2) * (0.019 + 1 - a * a),
                4 + 5 * a,
                -0.884 + b * 0.843 + 0.678 * a**4,
            ),
            a,
            b,
            cedar,
        )
    s.bar("Mast", [23, 4, -0.48], [23, 4, 6.7], 0.093, cedar, WOOD)
    s.bar("Yard", [23, 0.894, 6.263], [23, 7.131, 6.263], 0.061, cedar, WOOD)
    s.grid(
        "River sail",
        FLAX,
        xyz(
            23 + 0.53 * (1 - a**2) * sin(b * pi),
            4 + a * (3 - 0.621 * b),
            6.244 - b * 4.45 - 0.37 * (1 - a**2) * b,
        ),
        a * 3,
        b * 5,
        MILK,
    )
    s.people = [-0.96, -3.79, -0.006]
    s.stands = [[1.56, -3.732, 73], [-4, -0.766, 90]]
    s.cams = [
        ([-7.196, -20.1, 4.621], [2.521, 0.27, 2.795], 27, 0),
        ([-4.118, -1.638, 1.52], [-4, 2.91, 1.298], 23, 3),
        ([-18, -44, 14], [6, 0, 2.588], 29, 0),
        ([2.24, -6, 1.336], [22, 4, 2.381], 41, 0),
    ]


def river(s):
    s.base("Plan", 24.0, 24.5)
    for side in [-1, 1]:
        x = 11.56 * side
        holes = [(-7.19, 1.298, 0, 2.689), (0, 0.723, 2.871, 4.442), (6.043, 0.764, 2.921, 4.51)]
        s.wall("Side chapels", -11.44, 11.41, x, 0, 6.917, 0.88, EARTH, holes, True, 0.547)
        s.wall(
            "Outer",
            -12,
            12,
            11.84 * side,
            0,
            6.935,
            0.82,
            MILK,
            [opening(0, 1.936, 3.177)] if side < 0 else [],
            course=0.721,
        )
        for k in [-1, 1]:
            s.brick(
                "Long room cap", [side * 8.46, k * 5.925, 6.982], [7.166, 12.537, 0.365], EARTH * 0.879, CUT
            )
        for y in [-9.913, -5.568, -1.223, 3.122, 7.467]:
            s.column([side * 4.861, y, 0], 4.96, 0.445, V([0.411, 0.284, 0.227]))
            if y < 6:
                s.archway([side * 4.861, y + 2.1725, 4.966], 1.81, 0.37, 0.711, BRICK, True)
        s.wall(
            "High openings",
            -11.556,
            11.528,
            side * 4.898,
            7.143,
            2.771,
            0.71,
            BRICK,
            [(i, 1.089, 0.483, 1.969) for i in [-8, -4, 0, 4, 8]],
            True,
            0.462,
        )
        s.brick("Under arcade", [side * 4.861, 9.794, 3.571], [0.723, 4.572, 7.162], MILK, CUT)
        s.brick("Raised end", [0, 11.587 * side, 8.314], [10.053, 0.74, 3.216], EARTH, CUT)
        s.flame([side * 2.346, 3.671, 0])
        s.flame([side * 2.731, -4.807, 0])
    s.brick("Upper roof", [0, 0, 10.025], [10.772, 24.482, 0.348], cedar, WOOD)
    for y in lin(-11.8, 11.7, 19):
        s.brick("Beam", [0, y, 9.757], [10.617, 0.282, 0.287], cedar, WOOD)
    apse(s, 0, 7.651, 0.01, 3.642, 4.988, MILK)
    altar(s, [0, 8.481, 0])
    # North aisle, west-facing partition. Pigment plane is just in front of the plaster.
    s.brick("Plaster", [-8, 4.089, 3.33], [5.614, 0.39, 6.692], MILK, CUT)
    image_wall(s, "Tempera", 17, -8, 3.889, 3, 0.685, 0.69)
    for k in [-1, 1]:
        s.brick("Painted border", [-8 + k * 0.626, 3.883, 3.34], [0.133, 0.012, 2.743], POT)
        for z in lin(2.143, 4.543, 11):
            s.brick("Border detail", [-8 + k * 0.627, 3.87, z], [0.069, 0.014, 0.107], ochre)
    s.flame([-7.131, 2.695, 0], 2.23)
    s.flame([-8.89, 2.672, 0], 1.691)
    carved_door(s, 0, -12.383, 1.937, 3.175, BRICK)
    s.palms([[-13, -10, 0], [16, 2, 0], [17, -10, 0], [-19, 15, 0], [20, 11, 0], [20, -11, 0]])
    s.people = [3.22, -14.53, -0.006]
    s.stands = [[0.65, -15.437, 90], [1.28, 1.817, 90], [-8.35, 0.172, 90]]
    s.cams = [
        ([-23, -45.9, 9.822], [0, 0, 4.111], 35, 0),
        ([-1.874, -9.297, 1.791], [0.44, 6.9, 3.749], 24, 3),
        ([-39, -54, 21], [2, 0, 3.226], 29, 2),
        ([-8.049, 2.724, 3.306], [-8, 3.889, 3.345], 30, 3),
    ]


def gulf(s):
    c = V([0.763, 0.636, 0.515])
    s.base("Courtyard bounds", 96, 85)
    for sign in [-1, 1]:
        s.wall(
            "Monastery",
            -48,
            48,
            42.07 * sign,
            0,
            3.26,
            0.86,
            c,
            [opening(0, 3.57, 2.818)] if sign < 0 else [],
            show=False,
        )
        s.wall("Monastery", -41.64, 41.64, 47.58 * sign, 0, 3.251, 0.84, c, side=True, show=False)
    for j in range(19):
        x = (-35.25 + j * 7.53) if j < 10 else (-31.91 + (j - 10) * 7.53)
        house(s, x, (32.14 if j < 10 else 22.95), 0, 7.236, 7.431, 3.501, c * 0.91, "Cell")
    s.base("Chapel", 14.673, 22.54, 0.014, 0, -3)
    for side in [-1, 1]:
        s.wall(
            "Side",
            -14.27,
            8.27,
            side * 7.029,
            0,
            6.751,
            0.626,
            c,
            [(-4.67, 1.146, 0, 2.11), (1.651, 0.853, 3.434, 5.49)],
            True,
            0.524,
        )
        s.wall(
            "End",
            -7.31,
            7.31,
            -3 + 10.91 * side,
            0,
            6.77,
            0.713,
            c,
            [opening(0, 1.742, 2.76)] if side == -1 else [],
            course=0.619,
        )
        for j in range(5):
            y = -11.653 + 3.985 * j
            s.brick("Pier", [side * 3.41, y, 1.724], [0.758, 0.711, 3.451], c, CUT)
            if j < 4:
                s.archway([side * 3.41, y + 1.991, 3.424], 1.695, 0.281, 0.81, c, True)
        s.brick("Cupboard wall", [side * 4.81, 4.361, 2.51], [4.12, 0.611, 5.074], c, CUT)
        s.flame([side * 2.44, 0.79, 0])
        s.flame([side * 1.2, -7.937, 0])
    s.brick("Roof", [0, -3, 6.811], [15.072, 22.874, 0.345], c, CUT)
    for y in lin(-13.5, 7.5, 14):
        s.brick("Timber", [0, y, 6.401], [14.65, 0.38, 0.39], cedar, WOOD)
    s.archway([0, 4.27, 3.27], 2.761, 0.494, 0.72, MILK)
    for m in [-1, 1]:
        s.brick("Arch base", [m * 2.979, 4.27, 1.621], [0.53, 0.688, 3.334], MILK, CUT)
    altar(s, [0, 5.728, 0])
    s.brick("Wall cross", [0, 7.492, 3.52], [0.231, 0.175, 2.44], cedar, WOOD)
    s.brick("Wall cross", [0, 7.49, 3.711], [2.208, 0.181, 0.23], cedar, WOOD)
    carved_door(s, 0, -14.402, 1.742, 2.76, c)
    for m in [-1, 1]:
        for j in range(4):
            house(
                s,
                m * (34.8 + 1.191 * (j % 2)),
                9.45 - 11.581 * j,
                0,
                15.032,
                9.617,
                4.368 + (j % 3) * 0.621,
                c * 0.89,
                "Service hall",
            )
    s.palms(
        [
            [26, 13, 0],
            [-23, 13, 0],
            [25, -27, 0],
            [-27, -30, 0],
            [-19, -23, 0],
            [-10, -13, 0],
            [-12, -11, 0],
            [14, -7, 0],
            [16, -4, 0],
        ]
    )
    s.people = [3.75, -15.619, 0]
    s.stands = [[-0.29, -19.6, 90], [0.775, -2.221, 90], [16, 11.91, 0]]
    s.cams = [
        ([16, -39, 5.28], [0, -8, 3.629], 33, 2),
        ([1.37, -10.783, 1.812], [0, 2.367, 2.886], 24, 3),
        ([-77, -108, 39], [0, 0, 2.209], 26, 0),
        ([1.562, -1.663, 1.318], [0, 5.914, 2.57], 34, 3),
    ]


def oasis(s):
    c = V([0.784, 0.466, 0.247])
    for side in [-1, 1]:
        s.wall("Earth wall", *sorted([side * 3.8, side * 61]), 28.0, 0, 11.5, 12, c, course=1.025)
        s.brick("Wall walk", [side * 32.39, 22.742, 11.93], [57.22, 0.831, 0.878], c, CUT)
        for j in range(4):
            x = side * (6.223 + 15.273 * j)
            s.brick("Buttress", [x, 20.399, 5.378], [5.313, 5.264, 10.782], c * 0.916, CUT)
            s.brick("Head", [x, 20.454, 10.91], [5.685, 5.672, 0.62], c, CUT)
        for i in range(6):
            for j in range(3):
                x = side * (10 + 10.116 * j)
                y = 8.7 - 10.223 * i
                if j == 0 and side == -1 and i == 2:
                    continue
                house(
                    s,
                    x,
                    y,
                    0,
                    9.256,
                    9.368,
                    s.r.uniform(3.211, 5.458),
                    c * s.r.uniform(0.745, 1.133),
                    "Oasis",
                    False,
                )
    s.brick("Gate", [0, 28, 9.745], [7.604, 12, 3.51], c, CUT)
    s.archway([0, 28, 4.414], 3.761, 0.742, 12, c)
    house(s, -10, -11.746, 0, 9.211, 9.143, 3.972, c, "House")
    for m in [-1, 1]:
        s.flame([-10 + m * 1.49, -10.63, 0])
        s.brick("Wall textile", [-10 + m * 1.88, -7.644, 2.038], [1.704, 0.045, 2.623], TEAL, FLAX)
        for j in range(7):
            s.brick(
                "Stripe", [-10 + m * 1.88, -7.674, 1.092 + 0.357 * j], [1.671, 0.043, 0.116], ochre, FLAX
            )
    for j in range(15):
        x = (-1) ** j * (5.397 + s.r.uniform(0.18, 1.61))
        y = s.r.uniform(-39, 10)
        for dy in [-0.81, 0.81]:
            s.bar("Awning post", [x * 0.609, y + dy, 0], [x * 0.609, y + dy, 2.562], 0.04, cedar, WOOD)
        u, t = np.meshgrid(lin(0.0, 1.0, 16), lin(-0.87, 0.87, 19))
        s.grid(
            "Awning",
            FLAX,
            xyz(x * 0.609 * (1 - u) + u * 5.41 * np.sign(x), y + t, 2.582 + 0.452 * u - 0.24 * sin(u * pi)),
            u,
            t,
            (TEAL if j % 3 == 1 else POT if j % 3 == 2 else MILK),
        )
    for j in range(33):
        x = s.r.uniform(2.6, 4.554) * (-1) ** j
        y = s.r.uniform(-32, 7.4)
        s.profile(
            "Storage",
            [x, y, 0],
            [(0.081, 0.011), (0.267, 0.172), (0.32, 0.45), (0.206, 0.698), (0.161, 0.727), (0.157, 0.692)],
            POT * s.r.uniform(0.66, 1.317),
            CLAY,
            15,
        )
    s.people = [-0.844, -11.846, -0.006]
    s.stands = [[0, -6.78, 90], [-10, -12.84, 90], [0, 2, 90]]
    s.cams = [
        ([2.631, -24.763, 3.587], [-0.19, 16.36, 4.529], 31, 2),
        ([-10.86, -15.14, 1.741], [-9.53, -8.36, 1.854], 32, 3),
        ([48, -57, 34], [0, 0, 4.45], 29, 0),
        ([-0.188, 4.259, 2.758], [0.465, 21, 4.986], 30, 2),
    ]


def tablet(s):
    c = V([0.446, 0.366, 0.289])
    # Terraced earth court and a timber hall with a columned porch behind the tablet.
    s.base("Terrace", 16.33, 13.44, 0, 0, 3.96)
    s.wall("Reed plaster", -6.89, 6.89, 9.57, 0, 4.79, 0.38, MILK, course=0.71, show=False)
    for i in [-1, 1]:
        s.wall("Return", 2.143, 9.58, i * 6.728, 0, 4.742, 0.371, MILK, side=True, course=0.71, show=False)
        for j in range(5):
            x = (j - 2) * 3.362
            y = 2.211 if i == -1 else 8.955
            s.bar("Pillar", [x, y, 0.111], [x, y, 4.578], 0.226, red * 0.719, WOOD, 18, 0.182)
            s.profile("Stone shoe", [x, y, 0], [(0.39, 0), (0.39, 0.12), (0.26, 0.208)], c, CUT, 14)
            for k in range(4):
                s.brick(
                    "Bracket",
                    [x, y, 4.138 + 0.16 * k],
                    [0.584 + k * 0.366, 0.636 + k * 0.228, 0.154],
                    cedar,
                    WOOD,
                )
            s.brick("Cross tie", [x, 5.671, 4.829], [0.204, 10.236, 0.277], cedar, WOOD)
        s.brick("Tie", [0, y, 4.794], [15.921, 0.237, 0.329], red, WOOD)
    for m in [-1, 1]:
        x, t = np.meshgrid(lin(-8.667, 8.667, 161), lin(0, 1, 29))
        p = xyz(x, 5.527 + m * t * 5.422, 7.493 - 2.77 * t + 0.47 * t**4 + 0.203 * (x / 8.667) ** 8 * t)
        s.grid("Grey tile", DARK, p, x, t, (0.179 + 0.035 * cos(x * 29))[..., None] * [1.0, 0.97, 0.874])
        for j in range(0, len(x[0]), 2):
            line(s, "Roof rolls", p[:, j], 0.047, dark, DARK)
    s.bar("Ridge", [-8.81, 5.527, 7.574], [8.81, 5.527, 7.574], 0.139, dark, DARK)
    # Sloping sides, wider at the base. Tortoise and tablet share a 2.79 m envelope.
    s.ball("Tortoise", [0, 0, 0.341], [0.772, 0.712, 0.349], c, 28, LEDGE)
    for i in [-1, 1]:
        for j in [-1, 1]:
            s.ball("Feet", [0.636 * i, 0.437 * j, 0.104], [0.221, 0.191, 0.104], c, 14, LEDGE)
    s.ball("Tortoise head", [0, -0.767, 0.397], [0.187, 0.319, 0.181], c, 21, LEDGE)
    for m in [-1, 1]:
        s.ball("Eye", [0.144 * m, -0.864, 0.453], [0.042, 0.058, 0.048], INK, 10)
    s.brick("Socket", [0, 0, 0.682], [1.14, 0.538, 0.275], c, CUT)
    for m in [-1, 1]:
        x, t = np.meshgrid(lin(-1, 1, 3), [0.0, 1.0])
        b = 0.51 - 0.0475 * t
        s.grid("Inscribed block", CUT, xyz(b * x, m * 0.129, 0.82 + 1.97 * t), x, t, c)
        s.grid("Inscribed block", CUT, xyz(b * m, 0.129 * x, 0.82 + 1.97 * t), x, t, c)
    s.brick("Cap", [0, 0, 2.758], [0.925, 0.277, 0.064], c, CUT)
    image_wall(s, "Carved characters", 18, 0, -0.131, 0.889, 0.873, 1.622)
    for h in [0.901, 1.976, 2.497]:
        s.brick("Band", [0, -0.139, h], [0.893, 0.023, 0.016], c, CUT)
    s.brick("Tablet sign", [0, -0.15, 2.643], [0.048, 0.036, 0.235], stone, CUT)
    s.brick("Tablet sign", [0, -0.15, 2.677], [0.17, 0.036, 0.051], stone, CUT)
    for i in [-1, 1]:
        t = lin(0, 1, 15)
        for j in range(3):
            line(
                s,
                "Lotus",
                xyz(
                    i * (0.381 - 0.069 * j) * sin(t * 2.49),
                    -0.164,
                    2.537 + 0.061 * j + 0.072 * sin(2 * pi * t),
                ),
                0.012,
                stone * 0.768,
                CUT,
            )
        s.flame([i * 1.616, -0.226, 0.002], 1.442)
    for i in [-1, 1]:
        s.flame([2.151 * i, 7.952, 0], 1.423)
        s.brick("Silk hanging", [i * 4.34, 9.351, 2.36], [1.772, 0.038, 3.078], red, FLAX)
        for j in range(2):
            s.brick("Silk edging", [i * 4.34, 9.325, 1.032 + j * 2.603], [1.778, 0.037, 0.117], ochre, FLAX)
    s.brick("Painted wood", [1.433, 9.333, 2.58], [0.135, 0.09, 1.861], cedar, WOOD)
    s.brick("Painted wood", [1.433, 9.333, 2.826], [1.342, 0.09, 0.136], cedar, WOOD)
    s.people = [-3.067, -1.171, 0]
    s.stands = [[-1.622, -2.071, 90], [2.17, 0.461, 90], [1.264, 6.113, 90]]
    s.cams = [
        ([5.182, -10.542, 2.61], [0, 0.316, 2.11], 34, 2),
        ([-0.58, 2.951, 1.73], [1.433, 8.928, 2.313], 27, 3),
        ([18, -24, 7.322], [0, 4.39, 3.734], 34, 0),
        ([0.018, -3.63, 1.766], [0, -0.135, 1.781], 37, 2),
    ]
