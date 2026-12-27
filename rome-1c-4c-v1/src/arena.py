"""Street side only. Each blind entry ends well before the spectator area."""

from quarter import *


def gallery(s):
    # Standard 7.38 m wide bay. Independent facing, curved reveals and backing.
    for level, (z, h, r, spring) in enumerate(
        [(0, 10.49, 2.127, 4.911), (10.49, 11.73, 2.136, 5.377), (22.22, 11.84, 2.12, 5.681)]
    ):
        tint = WHITE * s.r.uniform(0.85, 1.047)
        s.portal([0, 0, z], r, spring, 2.076, 0.613, tint, CUT)
        s.barrel("Barrel", [0, 1.543, z + spring], r, 5.067, 31, tint, CUT)
        for side in [-1, 1]:
            s.b(
                "Side pier",
                [side * 2.964, 1.517, z + (h - 0.18) * 0.5],
                [1.669, 5.016, h - 0.183],
                MILK,
                CUT,
            )
            s.b("Pier foot", [side * 3.326, -1.009, z + 0.548], [0.801, 0.674, 1.098], WHITE, CUT)
        a, b = np.meshgrid(lin(0, pi, 31), [0.0, 1.0])
        for t in [-0.976, 3.876]:
            s.grid(
                "Arch face",
                CUT,
                xyz(r * cos(a), t, z + spring + r * sin(a) * (1 - b) + (h - spring) * b),
                a * r,
                b * (h - spring),
                tint,
            )
        s.b("Vault roof", [0, 1.468, z + h - 0.931], [7.44, 5.031, 1.908], MILK, CUT)
        s.ledges(
            "Order cornice",
            [0, 1.22, z + h - 1.202],
            7.43,
            4.834,
            [(0, 0.375), (0.225, 0.124), (0.097, 0.373), (0.48, 0.329)],
            MILK,
        )
        s.column([-3.69, -0.964, z + 0.122], h - 1.23, 0.543, WHITE, level)
        if level:
            s.b("Parapet", [0, 0.023, z + 0.606], [4.25, 1.751, 1.205], MILK, CUT)
            s.b("Inside shadow", [0, 7.237, z + h / 2], [7.59, 0.398, h], TUFA * 0.13, DARK)
            s.b("Gallery floor", [0, 3.228, z + 0.042], [7.4, 6.834, 0.237], TUFA, CUT)
    s.b("Attic", [0, 1.337, 40.797], [7.48, 4.752, 13.716], WHITE, CUT)
    s.b("Attic pilaster", [-3.679, -1.081, 40.528], [1.172, 0.712, 12.881], MILK, CALCITE)
    for z, d, t in [
        (34.82, 0.53, 0.576),
        (35.63, 0.198, 0.333),
        (44.117, 0.441, 0.281),
        (46.712, 0.227, 0.641),
        (47.42, 0.697, 0.737),
        (48.043, 0.841, 0.469),
    ]:
        s.b("Attic bands", [0, -1.17, z], [7.431, d, t], MILK, CALCITE)
    for i in range(3):
        x = (i - 1) * 2.498
        s.b("Mast socket", [x, -1.582, 44.947], [0.656, 1.023, 0.674], MILK, CUT)
        s.b("Awning mast", [x, -1.723, 47.957], [0.147, 0.154, 6.13], cedar, WOOD)


def timber(s):
    r = 2.18
    s.portal([0, 0, 0.014], r, 3.013, 2.11, 0.671, MILK, CUT)
    s.barrel("Barrel", [0, 1.455, 3.012], r, 4.984, 23, MILK, CUT)
    for side in [-1, 1]:
        s.b("Piers", [side * 2.948, 1.343, 3.133], [1.582, 4.624, 6.477], MILK, LIME)
    a, b = np.meshgrid(lin(0, pi, 26), [0.0, 1.0])
    s.grid(
        "Face",
        LIME,
        xyz(r * cos(a), -0.917, 3.012 + r * sin(a) * (1 - b) + 3.319 * b),
        r * a,
        b * 3.38,
        MILK,
    )
    s.b("String course", [0, 1.21, 6.249], [7.446, 5.166, 0.641], WHITE, CUT)
    for j in range(2):
        z = 6.57 + 4.136 * j
        s.b("Gallery floor", [0, 1.054, z], [7.42, 5.367, 0.34], cedar, WOOD)
        for i in [-1, 0, 1]:
            s.b("Uprights", [i * 3.523, -1.472, z + 2.221], [0.287, 0.318, 4.296], cedar, WOOD)
        for i in [-1, 1]:
            for a in [-1, 1]:
                s.bar(
                    "Diagonal",
                    [1.656 * i + a * 1.527, -1.281, z + 0.18],
                    [1.656 * i - a * 1.527, -1.281, z + 3.991],
                    0.114,
                    cedar,
                    WOOD,
                )
        s.b("Gallery rail", [0, -1.662, z + 0.753], [7.416, 0.369, 1.113], POMPEII if j else ochre, LIME)
        s.b("Brass trim", [0, -1.683, z + 1.322], [7.415, 0.383, 0.09], YELLOW)
        s.b("Roof edge", [0, -1.453, z + 3.726], [7.411, 0.638, 0.27], cedar, WOOD)
        s.b("Shaded gallery", [0, 3.556, z + 2.061], [7.416, 0.239, 4.12], INK, LIME)
    s.b("Roof tiles", [0, 0.617, 15.032], [7.394, 6.176, 0.327], MILK, TILE)


def arena(s):
    s.tags.add("flavian" if s.late else "circus")
    s.tags.add("entry")
    s.pave([0, -1, 0], 48, 37, edge=1.273)
    s.b("Apron", [0, 0, -0.285], [372, 288, 0.394], TUFA, CHIPS)
    if s.late:
        for i in range(-40, 40):
            t = i * pi / 40
            x, y = 94 * sin(t), 78 * (1 - cos(t))
            angle = np.arctan2(78 * sin(t), 94 * cos(t))
            aspect = np.hypot(94 * cos(t), 78 * sin(t)) / 94
            s.piece("Flavian bay", gallery, [x, y, 0], angle, [aspect, 1, 1])
            if i % 2 == 0:
                s.piece(
                    "Attic opening",
                    lambda t: (
                        t.b("Niche", [0, -1.072, 40.442], [1.79, 0.173, 2.657], INK, DARK),
                        t.opening([0, -1.121, 39.12], 1.913, 2.631, 0.126),
                    ),
                    [x, y, 0],
                    angle,
                    [aspect, 1, 1],
                )
            if i:
                s.piece(
                    "Shadow",
                    lambda t: t.b(
                        "Darkness", [0, 4.267, 5.163], [7.811, 0.185, 10.341], TUFA * 0.139, DARK
                    ),
                    [x, y, 0],
                    angle,
                    [aspect, 1, 1],
                )
    else:
        for i in range(-14, 15):
            x = i * 7.384
            s.piece("Circus bay", timber, [x, 0, 0])
            if i:
                s.b("Shop closure", [x, 2.743, 3.1], [5.021, 0.147, 6.226], INK, DARK)
                if i % 3 == 1:
                    s.planks([x, 0.031, 0.016], 4.264, 4.891, 18)
                if i % 4 == 1:
                    awning(s, [x, -1.223, 4.219], 3.953, 2.028, [PURPLE, TEAL, YELLOW][i % 3])
    # Both galleries stop at a closed grille. No geometry beyond the access route.
    h = 4.911 if s.late else 3.013
    r = 2.121 if s.late else 2.17
    s.barrel("Deep soffit", [0, 8.336, h], r, 8.558, 45, TUFA, BRICK if s.late else CUT)
    s.b("Passage roof", [0, 8.212, h + r + 0.208], [6.0, 8.647, 0.471], TUFA, CUT)
    for side in [-1, 1]:
        s.b(
            "Passage wall",
            [side * (r + 0.301), 8.353, h * 0.5],
            [0.66, 8.992, h],
            MILK if not s.late else WHITE,
            BRICK if s.late else CUT,
        )
        for y in [3.873, 7.197, 10.517]:
            s.b("Passage rib", [side * 1.995, y, h * 0.493], [0.362, 0.381, h * 0.998], TUFA, CUT)
            s.flame([side * 1.737, y - 0.312, 0], 1.52)
    for y in [3.873, 7.197, 10.517]:
        s.arch("Transverse rib", [0, y, h], X, r - 0.252, 0.24, 0.372, TUFA, CUT, 29)
    s.b("Passage end", [0, 12.493, (h + r) / 2], [5.192, 0.475, h + r + 0.331], TUFA * 0.368, CUT)
    for x in np.linspace(-2, 2, 24):
        s.b("Gate bars", [x, 11.738, h * 0.489], [0.064, 0.079, h], cedar * 0.53, WOOD)
    for u in [1.0, 2.451]:
        s.b("Gate braces", [0, 11.626, u], [4.361, 0.116, 0.124], cedar, WOOD)
    for i in [-2, -1, 0, 1, 2]:
        s.flame([7.394 * i + 2.871, -1.781, 0], 1.73)
    people(s, [(s.r.uniform(-21, 21), s.r.uniform(-15, -3), 0.001) for j in range(27)])
    skyline(s, -55.72 if not s.late else -117.46)
    for side in [-1, 1]:
        for i in range(11):
            s.piece(
                "Pine", tree, [side * (67 + 5 * i), -12.0 + i * 3.331, -0.241], i, 1.667 + 0.59 * sin(i)
            )
        for i in range(7):
            s.piece(
                "Nearby block " + str(i % 3),
                lambda m: frontage(m, i % 5, 13.7, 3 + i % 3, False),
                [side * (89.0 + i * 13.71), -9 + 3.1 * cos(i), -0.149],
                i * 0.107,
            )
    for side in (-1, 1):
        for i in range(15):
            s.piece(
                "Arcade paving",
                lambda t: t.pave([0, 0, 0], 15.936, 11.94, edge=1.19),
                [side * (7.99 + 15.97 * (i % 5)), -24.48 - 12.01 * (i // 5), -0.031],
            )
        for i in range(15):
            x = (2 + i) * 4.73 * side
            s.profile(
                "Street post",
                [x, -17.912, -0.07],
                [
                    (0.274, 0),
                    (0.283, 0.135),
                    (0.193, 0.24),
                    (0.173, 1.123),
                    (0.209, 1.236),
                    (0.18, 1.33),
                    (0.018, 1.39),
                ],
                TUFA * 1.46,
                CUT,
                12,
            )
        for j in range(5):
            x = side * (34 + 15.921 * j)
            s.piece("Approach", lambda t: t.pave([0, 0, 0], 15.906, 32.82, edge=1.28), [x, -1.77, -0.052])
    for i in range(3):
        s.b("Footway", [0, -20.12 - i * 2.295, -0.305], [65.0 + 12.5 * i, 2.302, 0.498], TUFA * 0.733, CUT)
    for i in [-1, 1]:
        for j in range(5):
            s.piece(
                "Street row " + str(j % 2),
                lambda m: frontage(m, 1 + j % 3, 12.03, 2 + j % 2, False),
                [i * (14.0 + 12.176 * j), -29.3 if not s.late else -88.2, -0.12],
                pi,
            )

    s.haze = [[-22.0, -8.0, 1.271], [16.5, -3.0, 0.19]]
    s.spots = [[-1.0, -5.0, 96], [0.574, 6.027, 270], [-0.706, 9.12, 251]]
    s.shot(
        "arena",
        "外周の列柱とアーチ",
        [-24.11, -64.19, 3.11] if s.late else [-27.31, -26.56, 2.29],
        [-1.139, 12.36, 22.09] if s.late else [0.19, 0, 6.133],
        88 if s.late else 74,
        1,
    )
    s.shot("entry", "薄暗い入口通路から外へ", [0.31, 10.873, 1.519], [-0.133, 1.468, 2.111], 75, 2, True)
    s.shot("inside", "入口の通路と格子戸", [-0.626, -1.21, 1.761], [0.18, 6.411, 2.347], 74, 3, True)
