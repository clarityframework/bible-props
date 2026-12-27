"""Two longitudinal banks of reused benches. No fixed liturgical furniture."""

from atelier import *

NUT = V([0.36, 0.174, 0.076])
JADE = V([0.068, 0.219, 0.18])
WINE = V([0.344, 0.061, 0.049])
D = (-1, 1)
PITCH = 0.68
SEAT = 0.44
STOOL = 0.365
WIDTH = 2.72


def bench(s):
    for d in D:
        s.solid(
            "Jointed planks",
            WOOD,
            [0, 0.097 * d, SEAT - 0.025],
            [WIDTH, 0.193, 0.05],
            0,
            NUT * (1 + 0.063 * d),
            0.07,
            0.004,
            7,
        )
        s.b("Under rail", [0, d * 0.122, 0.344], [WIDTH - 0.22, 0.048, 0.094], cedar, WOOD)
    for x in (-1.11, 0, 1.11):
        for d in D:
            s.profile(
                "Turned legs",
                [x, d * 0.123, 0],
                [
                    (0.044, 0),
                    (0.043, 0.021),
                    (0.046, 0.028),
                    (0.031, 0.061),
                    (0.035, 0.142),
                    (0.043, 0.155),
                    (0.037, 0.171),
                    (0.035, 0.239),
                    (0.049, 0.261),
                    (0.038, 0.291),
                    (0.043, 0.39),
                ],
                NUT,
                WOOD,
                14,
            )
            s.band("Ferrule", [x, d * 0.123, 0], 0.047, 0.026, 0.007, BRASS, BRONZE)
            s.ball("Dowel", [x, d * 0.146, 0.349], [0.012, 0.005, 0.012], NUT * 1.46, 10, WOOD)
            s.ball("Peg", [x, d * 0.112, 0.439], [0.01, 0.01, 0.0019], cedar, 10, WOOD)
        s.b("Brace", [x, 0, 0.134], [0.045, 0.239, 0.043], NUT, WOOD)


def stool(s, p, z=STOOL, regal=True):
    tone, k = (gold, GOLD) if regal else (NUT, WOOD)
    for d in D:
        for e in D:
            foot = p + V([0.245 * d, 0.179 * e, 0])
            s.profile(
                "Bossed feet",
                foot,
                [
                    (0.043, 0),
                    (0.045, 0.013),
                    (0.028, 0.033),
                    (0.031, 0.067),
                    (0.049, 0.091),
                    (0.036, 0.111),
                    (0.023, 0.127),
                    (0.035, z - 0.163),
                    (0.046, z - 0.134),
                    (0.035, z - 0.124),
                    (0.056, z - 0.097),
                    (0.044, z - 0.062),
                ],
                tone,
                k,
                24,
                0.035,
            )
            for r, h in [(0.039, 0.107), (0.045, z - 0.135)]:
                s.band("Collars", foot, r, h, 0.007, tone * 0.79, k, 16)
        s.b("Seat rails", p + [d * 0.246, 0, 0.137], [0.028, 0.359, 0.033], tone, k)
        s.b("Seat rails", p + [0, d * 0.18, 0.167], [0.49, 0.034, 0.024], tone, k)
        s.b("Frame", p + [0, d * 0.219, z - 0.076], [0.63, 0.022, 0.067], tone, k)
        for j in range(-8, 9):
            s.ball(
                "Beads",
                p + V([j * 0.034, 0.231 * d, z - 0.072]),
                [0.011, 0.007, 0.011],
                tone * 0.89,
                10,
                k,
            )
        s.b("Frame", p + [d * 0.303, 0, z - 0.077], [0.025, 0.432, 0.066], tone, k)
    for w, h, o in [(0.647, 0.018, 0.04), (0.638, 0.015, 0.055), (0.628, 0.012, 0.105)]:
        s.solid("Rim", k, p + [0, 0, z - o], [w, w - 0.164, h], 0, tone, 0.126, 0.005, 6)
    s.solid(
        "Seat pad",
        FLAX,
        p + [0, 0, z - 0.018],
        [0.604, 0.435, 0.036],
        0,
        PURPLE if regal else MILK,
        0.27,
        0.011,
        10,
    )


def floor(s):
    s.b("Bedding", [0, 0, -0.07], [18, 36, 0.132], dark, CHIPS)
    for i in range(-9, 9):
        for j in range(-18, 18):
            s.b(
                "Paving",
                [i + 0.5, j + 0.5, -0.022],
                [0.996, 0.996, 0.044],
                (WHITE if abs(i + 0.5) < 2 else MILK) * s.r.uniform(0.78, 0.99),
                CALCITE,
            )
    for sign in D:
        for x, w, c in [
            (1.87, 0.18, JADE),
            (1.69, 0.051, WINE),
            (0.998, 0.14, JADE),
            (0.86, 0.046, WINE),
        ]:
            s.b("Stringer", [x * sign, 0, -0.005], [w, 35.99, 0.014], c, CALCITE)
    for j in range(-17, 18, 2):
        s.b(
            "Cut lozenge",
            [0, j, -0.004],
            [1.205, 1.205, 0.012],
            JADE if j % 4 == 1 else WINE,
            CALCITE,
            pi / 4,
        )
        s.b("Cut lozenge", [0, j, -0.002], [1.05, 1.05, 0.01], MILK, CALCITE, pi / 4)
        s.profile(
            "Porphyry disc",
            [0, j, 0],
            [(0.429, 0.0033), (0.427, 0.004), (0.002, 0.004)],
            WINE if j % 4 == 1 else JADE,
            CALCITE,
            48,
        )
        for sign in D:
            for k in range(-2, 2):
                s.b(
                    "Inlay",
                    [sign * 1.39, j + 0.25 + k * 0.5, -0.001],
                    [0.304, 0.304, 0.008],
                    JADE if k % 2 else WINE,
                    CALCITE,
                    pi / 4,
                )


def bay(s):
    s.b("Spandrel", [0, 0, 5.925], [0.59, 3.6, 0.85], MILK, LIME)
    for h, w, t, c in [
        (5.65, 0.761, 0.11, JADE),
        (6.19, 0.74, 0.085, WINE),
        (6.31, 0.856, 0.135, WHITE),
        (9.41, 0.731, 0.18, MILK),
    ]:
        s.b("Fascia", [0, 0, h], [w, 3.6, t], c)
    for d in D:
        s.b("Clerestory pier", [0, d * 1.379, 7.866], [0.51, 0.843, 3.043], MILK, LIME)
        s.b("Reveal", [0, d * 0.961, 7.898], [0.625, 0.111, 2.528], WHITE)
        for i in range(1, 6):
            s.b("Transom", [0, d * i * 0.151, 7.927], [0.074, 0.025, 2.606], cedar, WOOD)
    for h in (6.49, 9.258):
        s.b("Sill", [0, 0, h], [0.565, 1.922, 0.338], MILK)
    for h in (7.49, 8.31):
        s.b("Transom", [0, 0, h], [0.082, 1.854, 0.035], cedar, WOOD)
    for j in range(9):
        y = -1.6 + j * 0.4
        s.b("Dentil", [0, y, 6.095], [0.703, 0.174, 0.108], WHITE)
    s.b("Flank", [3.35, 0, 1.344], [0.47, 3.6, 2.7], MILK, LIME)
    s.b("Flank", [3.35, 0, 5.24], [0.47, 3.6, 1.07], MILK, LIME)
    for d in D:
        s.b("Reveal", [3.35, d * 1.29, 3.693], [0.47, 1.02, 2.02], MILK, LIME)
        s.b("Inset revetment", [3.099, d * 0.844, 1.143], [0.07, 1.455, 1.508], JADE)
        s.b("Inset revetment", [3.044, d * 0.844, 1.143], [0.05, 1.338, 1.375], TUFA)
        s.b("Inset revetment", [3.015, d * 0.844, 1.143], [0.026, 1.14, 1.21], MILK)
    for h, t, c in [
        (0.156, 0.31, JADE),
        (2.056, 0.217, WINE),
        (2.211, 0.058, YELLOW),
        (2.583, 0.211, WHITE),
        (4.774, 0.186, WHITE),
    ]:
        s.b("Flank cornice", [3.075, 0, h], [0.176, 3.6, t], c)
    for y in np.linspace(-0.66, 0.66, 7):
        s.b("Grille", [3.32, y, 3.7], [0.06, 0.037, 2.023], NUT, WOOD)
    for h in (3.344, 4.018):
        s.b("Grille", [3.32, 0, h], [0.08, 1.569, 0.05], NUT, WOOD)
    s.b("Lean to", [1.797, 0, 5.76], [3.35, 3.6, 0.123], NUT, WOOD)


def truss(s):
    s.b("Tie beam", [0, 0, 9.627], [12.27, 0.32, 0.35], cedar, WOOD)
    s.b("Pendant", [0, 0, 10.86], [0.31, 0.29, 2.73], NUT, WOOD)
    for d in D:
        r = (V([5.91 * d, 0, 9.72]), V([0, 0, 12.31]))
        for a, b, w in [(*r, 0.266), ([0, 0, 9.76], [3.172 * d, 0, 10.891], 0.159)]:
            u = unit(V(b) - a)
            s.b(
                "Principal rafter",
                (V(a) + b) * 0.5,
                [np.linalg.norm(V(b) - a), w, w],
                NUT,
                WOOD,
                R=V([u, Y, np.cross(u, Y)]),
            )
        for j in (2.45, 5.18):
            s.b("Clasp", [j * d, 0, 9.647], [0.197, 0.353, 0.408], BRASS, BRONZE)
        for j in range(5):
            s.b(
                "Ceiling batten",
                [d * (0.49 + 1.21 * j), 0, 12.06 - j * 0.531],
                [0.134, 3.6, 0.14],
                NUT,
                WOOD,
            )


def hall(s):
    floor(s)
    for side in D:
        for j in range(10):
            y = (j - 4.5) * 3.6
            s.piece("Bay", bay, [side * 5.65, y, 0], 0 if side > 0 else pi)
            s.piece("King post", truss, [0, y, 0]) if side == 1 else None
            for row in range(3):
                x = side * (2.38 + row * 1.168)
                yy = (j - 4.5) * 3.02
                s.piece("Bench", bench, [x, yy, 0], side * pi / 2)
                s.seat.extend([[x, round(yy + (i - 1.5) * PITCH, 4), SEAT, -side * 90] for i in range(4)])
        for j in range(10):
            s.piece(
                "Peristyle",
                lambda a: a.column([0, 0, 0], 5.5, 0.41, WHITE, 1),
                [side * 5.65, (j - 4.5) * 3.6, 0],
            )
    s.gable([0, 0, 9.78], 12.28, 36.13, 2.686)
    for side in D:
        s.b("End wall", [0, side * 18, 5.955], [12, 0.42, 1.196], MILK, LIME)
        s.b("High lintel", [0, side * 18, 9.288], [12, 0.42, 1.029], MILK, LIME)
        for j in range(-2, 3):
            x = j * 2.4
            for d in D:
                s.b("Pier", [x + 0.944 * d, side * 18, 7.684], [0.516, 0.42, 2.32], MILK, LIME)
                s.b("Jamb", [x + 0.705 * d, side * 17.761, 7.672], [0.106, 0.222, 2.41], WHITE)
            for dx in np.arange(-3, 4) * 0.168:
                s.b("Screen", [x + dx, side * 18, 7.672], [0.028, 0.066, 2.27], NUT, WOOD)
            for h in (7.24, 8.04):
                s.b("Screen", [x, side * 18, h], [1.418, 0.078, 0.034], NUT, WOOD)
        for z, h, c in [
            (8.847, 0.149, WHITE),
            (8.983, 0.08, WINE),
            (6.525, 0.135, WHITE),
            (5.757, 0.102, JADE),
        ]:
            s.b("Entablature", [0, side * 17.694, z], [11.44, 0.238, h], c)
        for i in range(-26, 27):
            s.b(
                "Rhombus",
                [i * 0.206, side * 17.753, 5.999],
                [0.121, 0.099, 0.121],
                WINE if i % 2 else JADE,
                CALCITE,
                R=V([[0.707, 0, 0.707], Y, [-0.707, 0, 0.707]]),
            )
        a = side * np.arctan2(2.686, 6.14)
        s.b(
            "Soffit",
            [side * 3.07, 0, 11.012],
            [6.712, 36.1, 0.076],
            NUT * 0.866,
            WOOD,
            R=V([[cos(a), 0, -sin(a)], Y, [sin(a), 0, cos(a)]]),
        )
        for edge in D:
            s.b("Return", [6.031 * edge, side * 18, 2.889], [6.439, 0.42, 5.78], MILK, LIME)
        if side == 1:
            s.b("Back wall", [0, 18, 2.76], [5.651, 0.42, 5.52], WHITE, LIME)
            for i in range(-5, 6):
                x = i * 1.55
                s.b("End veneer", [x, 17.751, 1.356], [1.531, 0.107, 2.702], JADE)
                s.b("Vein-cut panel", [x, 17.674, 1.356], [1.36, 0.057, 2.462], MILK)
                s.b("Vein-cut panel", [x, 17.63, 1.356], [1.162, 0.044, 2.223], WINE if i % 2 else TUFA)
            for z, h, c in [
                (0.172, 0.311, JADE),
                (2.698, 0.165, JADE),
                (2.858, 0.102, YELLOW),
                (5.49, 0.213, WINE),
                (6.214, 0.225, WHITE),
            ]:
                s.b("End moulding", [0, 17.669, z], [17.89 if z < 5.7 else 11.81, 0.361, h], c)
            for i in range(-2, 3):
                s.column([i * 2.46, 17.382, 0], 5.437, 0.271, JADE, 1)
            for i in (-1, 1):
                s.flame([i * 2.47, 15.97, 0], 1)
        else:
            s.b("Lintel", [0, -18, 5.041], [5.66, 0.42, 1.687], MILK)
            for e in D:
                s.planks([e * 1.4, -18.02, 0], 2.79, 4.254, 12)
    stool(s, V([0.0, 15.0, 0.004]))
    s.seat.append([0, 15.0, STOOL + 0.004, 180])
    s.spots = [
        [0, -16, 0],
        [0, -8, 0],
        [0, 0, 0],
        [0, 10, 0],
        [1.34, 15, -90],
        [-1.34, 15, 90],
        [6.9, 0, 90],
        [-6.9, -5, -90],
    ]
    for h, key in enumerate(("dawn", "day", "dusk")):
        s.shot(key, "入口から奥の席", [0.24, -16.61, 2.037], [0, 6, 3.78], 77, h, True)
    s.shot("seats", "長椅子の組み方", [0.68, -13.75, 1.171], [3.013, -10.75, 0.701], 65, 0, True)
    s.shot("gold", "端の中央の小椅子", [-0.704, 13.41, 0.834], [-0.176, 14.6025, 0.351], 51, 2, True)
    s.shot("banks", "両側の配置", [-2.825, 16.681, 5.2], [0.36, 1.148, 1.32], 73, 1, True)
    s.shot("light", "高窓と小屋組", [1.57, 9.921, 2.771], [-3, 2.618, 7.022], 78, 2, True)
