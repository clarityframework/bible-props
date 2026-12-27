"""Rental blocks, tabernae, porticoes and an irregular lava pavement."""

from atelier import *


def paving(s, p, w, d, large=False):
    x, y, z = p
    n = round(d / (0.84 if large else 0.528))
    s.b("Bedding", [x, y, z - 0.139], [w, d, 0.217], TUFA * 0.439, CHIPS)
    for j in range(n):
        count = round(w / (1.07 if large else 0.686)) + int(s.r.integers(-1, 2))
        cuts = lin(-w / 2, w / 2, count)
        cuts[1:-1] += s.r.uniform(-0.164, 0.164, count - 1)
        for i, (l, r) in enumerate(zip(cuts, cuts[1:])):
            loc = [x + (l + r) / 2, y - d / 2 + (j + 0.5) * d / n, z - 0.139 + s.r.uniform(-0.004, 0.004)]
            s.solid(
                "Lava",
                CUT,
                loc,
                [r - l - 0.008, d / n - 0.005, 0.277],
                s.r.uniform(-0.061, 0.061),
                V([0.269, 0.258, 0.237]) * s.r.uniform(0.628, 1.48),
                0.24,
                0.047,
                2,
            )


def awning(s, p, w, d, c):
    x, y, z = p
    a, b = np.meshgrid(lin(-0.5, 0.5, 52), lin(0, 1, 20))
    height = z - 0.529 * b - 0.173 * sin(pi * b) - 0.067 * cos(a * pi * 7) * sin(b * pi)
    col = (0.85 + 0.14 * np.sign(cos(a * 22)) * np.minimum(1, abs(cos(a * 22)) * 3))[..., None] * c
    s.grid("Canvas", FLAX, xyz(x + w * a, y - b * d, height), a * w, d * b, col)
    s.bar(
        "Awning rail",
        [x - w * 0.52, y - d, z - 0.551],
        [x + w * 0.52, y - d, z - 0.551],
        0.051,
        cedar,
        WOOD,
    )
    for side in (-1, 1):
        s.bar(
            "Awning braces",
            [x + side * w * 0.481, y, z - 1.383],
            [x + side * w * 0.481, y - d, z - 0.552],
            0.046,
            cedar,
            WOOD,
        )
        s.bar(
            "Awning supports",
            [x + side * w * 0.498, y, z],
            [x + side * w * 0.498, y - d, z - 0.533],
            0.056,
            cedar,
            WOOD,
        )


def balcony(s, x, y, z, w):
    s.b("Balcony deck", [x, y - 0.548, z], [w, 1.246, 0.16], cedar, WOOD)
    for i in (-1, 1):
        p = V([x + i * (w / 2 - 0.138), y, z - 0.939])
        s.bar("Corbel", p, p + Z * 0.932 - Y * 0.976, 0.078, cedar * 0.68, WOOD)
        s.b("Sill post", [p[0], y - 1.116, z + 0.49], [0.11, 0.124, 1.002], cedar * 0.81, WOOD)
        s.b("Short rail", [p[0], y - 0.54, z + 0.916], [0.074, 1.185, 0.116], cedar, WOOD)
    for t in [0.213, 0.918]:
        s.b("Handrail", [x, y - 1.126, z + t], [w, 0.138, 0.118], cedar, WOOD)
    for j in range(int(w / 0.164)):
        s.b(
            "Balusters",
            [x - 0.448 * w + 0.896 * w * j / (int(w / 0.164) - 1), y - 1.133, z + 0.53],
            [0.054, 0.045, 0.772],
            cedar * 0.8,
            WOOD,
        )


def frontage(s, style=0, w=10.76, floors=4, ground=True, low=3.94):
    r = s.r
    c = [YELLOW * 0.91, MILK, TERRA * 0.91, WHITE, ochre, MILK * 0.837][style % 6]
    depth = 8.11
    n = 3 if w < 10 else 4
    height = low + (floors - 1) * 3.189
    k = BRICK if s.late and style % 3 != 1 else LIME
    s.b(
        "Insula mass",
        [0, depth * 0.5 + 0.11, height * 0.5],
        [w, depth, height],
        WHITE if k == BRICK else c,
        k,
    )
    s.b("Dado", [0, 0.071, 0.677], [w - 0.047, 0.183, 1.341], POMPEII if style % 2 else TUFA, LIME)
    s.b("Plinth", [0, 0.069, 0.14], [w, 0.29, 0.283], TUFA * 0.931, CUT)
    for side in [-1, 1]:
        s.b(
            "Quoin",
            [side * (w - 0.43) / 2, 0.087, height * 0.5],
            [0.433, 0.372, height],
            MILK if not s.late else WHITE,
            BRICK if s.late else CUT,
        )
    for i in range(2):
        x = w * (i - 0.5) / 2
        shutter = w * 0.353
        s.b("Shadow in shop", [x, -0.028, 1.435], [shutter + 0.25, 0.126, 2.87], INK * 0.51, DARK)
        s.opening([x, -0.063, 0.01], shutter + 0.132, 2.82, 0.196)
        if i != (style % 2) or not ground:
            s.planks([x, -0.114, 0.016], shutter + 0.103, 2.764, 11)
        else:
            s.b("Lava sill", [x, -0.331, 0.488], [shutter - 0.32, 0.759, 0.999], c * 0.836, LIME)
            s.b("Counter", [x, -0.317, 1.001], [shutter - 0.21, 0.832, 0.112], MILK, CALCITE)
            for j in range(4):
                s.vase(
                    [x + (j - 1.5) * 0.478, -0.43, 1.052],
                    r.uniform(0.219, 0.504),
                    False,
                    TERRA * r.uniform(0.734, 1.304),
                )
            awning(s, [x, -0.241, 3.385], shutter + 0.138, 1.236, [MILK, POMPEII, TEAL, YELLOW][style % 4])
            s.flame([x - shutter * 0.42, -0.463, 1.053])
        if s.late:
            s.arch("Relieving arch", [x, -0.041, 1.702], X, shutter * 0.509, 0.222, 0.174, MILK, BRICK, 17)
    for j in range(floors - 1):
        z = low + j * 3.189
        s.b("Level", [0, 0.007, z], [w + 0.086, 0.439, 0.199], TUFA if style % 2 else MILK, CUT)
        for i in range(n):
            x = (i - (n - 1) * 0.5) * (w - 0.47) / n
            h = r.uniform(1.431, 1.626)
            base = z + 0.8
            if (i + 2 * j + style) % 5 == 1:
                base = z + 0.161
                h += 0.639
                balcony(s, x, 0.021, z + 0.083, 2.392)
            s.b("Window niche", [x, 0.066, base + h * 0.5], [1.071, 0.117, h], void * 0.37, DARK)
            s.b(
                "Lintel",
                [x, 0.035, base + h + 0.061],
                [1.448, 0.321, 0.138],
                MILK if s.late else cedar,
                CUT if s.late else WOOD,
            )
            s.b("Window sill", [x, 0.037, base - 0.082], [1.369, 0.462, 0.148], MILK, CUT)
            if s.late and style % 2 == 0:
                s.arch("Window arch", [x, 0.013, base + h - 0.341], X, 0.557, 0.173, 0.159, TERRA, CUT, 14)
            if (i + j + style) % 5 == 2:
                s.planks([x, -0.016, base], 1.038, h, 6, c=cedar * 0.736)
            else:
                if (i + 3 * j + style) % 4 == 2:
                    s.b(
                        "Lit room",
                        [x, -0.013, base + h * 0.5],
                        [0.85, 0.043, h * 0.908],
                        V([0.146, 0.061, 0.033]),
                        SHADE,
                    )
                for sign in [-1, 1]:
                    a = r.uniform(0.12, 1.52)
                    s.b(
                        "Shutters",
                        [x + sign * (0.536 + 0.256 * cos(a)), -0.059 - 0.256 * sin(a), base + h * 0.5],
                        [0.524, 0.052, h - 0.017],
                        cedar * r.uniform(0.536, 1.13),
                        WOOD,
                        -sign * a,
                    )
                for m in [-1, 0, 1]:
                    s.b(
                        "Small grille",
                        [x + 0.268 * m, -0.033, base + h * 0.5],
                        [0.027, 0.035, h],
                        cedar * 0.708,
                        WOOD,
                    )
    s.b(
        "Wood eaves",
        [0, depth * 0.5, height + 0.104],
        [w + 0.106, depth + 0.79, 0.209],
        cedar * 0.813,
        WOOD,
    )
    for j in range(int(w / 0.582)):
        s.b("Joists", [-w * 0.468 + j * 0.582, -0.218, height - 0.061], [0.123, 0.594, 0.174], cedar, WOOD)
    # A longitudinal ridge, covered with overlapping pan and cover tiles.
    M = V([[1, 0, 0], [0, 0.981, 0.194], [0, -0.194, 0.981]])
    s.b("Roof tiles", [0, depth / 2, height + 1.035], [w + 0.143, depth + 1.0, 0.247], MILK, TILE, R=M)


def district(s):
    s.tags.add("brick" if s.late else "rubble")
    s.tags.add("pavement")
    paving(s, [0, 3, 0], 4.194, 26.0)
    s.b("Street bed", [0, 12, -0.309], [24, 57, 0.55], TUFA, CUT)
    for sign in [-1, 1]:
        for j in range(41):
            s.b(
                "Pavement",
                [sign * 2.556, j * 1.146 - 9.3, 0.016],
                [1.051, 1.141, 0.181],
                TUFA * s.r.uniform(0.84, 1.341),
                CUT,
            )
        for j in range(4):
            st = (j * 3 + (1 if sign < 0 else 0)) % 6
            h = [4, 5, 3, 4][j] if s.late else [4, 3, 4, 3][j]
            s.piece(
                "Shopfront " + str(sign) + "-" + str(j),
                lambda t: frontage(t, st, 10.601, h),
                [sign * 2.985, -6.18 + j * 10.63, 0.107],
                -pi / 2 * sign,
            )
        for i in range(5):
            s.vase(
                [sign * 2.293, -1.184 + i * 0.663, 0.108],
                s.r.uniform(0.526, 0.976),
                True,
                TERRA * s.r.uniform(0.764, 1.167),
            )
    s.piece("Corner block", lambda t: frontage(t, 5, 13, 4), [0.615, 32, 0.002])
    for j in range(8):
        for side in (-1, 1):
            s.b(
                "Paving continuation",
                [1.025 * side, 17.18 + j * 2.1, -0.123],
                [2.043, 2.089, 0.241],
                TUFA * 0.562,
                CUT,
            )
    for y in [1.83, 8.54, 12.611, 19.71]:
        s.bar("Upper tie", [-3.0, y, 7.33], [3.0, y, 7.457], 0.034, cedar, WOOD)
    for i, c in enumerate([WHITE, ochre, TERRA]):
        x, y = np.meshgrid(lin(-0.59, 0.59, 23), lin(0, 1, 12))
        s.grid(
            "Drying wool",
            FLAX,
            xyz(
                x + 1.337 * (i - 1), 8.54 + 0.043 * cos(18 * x) + 0.13 * y, 7.39 - y * 1.372 - 0.14 * x * x
            ),
            x,
            y,
            c,
        )
    people(s, [[-0.79, 7.41, 0], [0.58, 11.53, 0], [1.091, 12.093, 0], [-1.445, 19.73, 0]])
    s.haze = [[-1.74, 2.9, 0], [0.87, 10.25, 0.1], [-2.32, 17, 0]]
    s.spots = [[0.754, 2.364, 83], [-0.55, -2.774, 86], [1.48, 4.614, 94]]
    s.shot("street", "敷石の路地と上階の張り出し", [-0.819, -6.07, 1.636], [0.641, 5.36, 3.569], 75, 1)
    s.shot("upper", "屋根の間の空と物干し", [1.15, -2.096, 5.32], [-1.217, 9.14, 8.757], 81, 0)
    s.shot("front", "縁石と店の開口", [-1.87, 1.654, 1.57], [2.873, 5.951, 1.39], 68, 2)
