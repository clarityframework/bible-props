"""A high rented chamber, the shop, a domus and two forms of custody."""

from quarter import *


def painted(s, x, y, z, w, h, c):
    p = V([x, y, z])
    s.b("Wall pigment", p, [w, 0.044, h], c, LIME)
    for q in [-1, 1]:
        for col, offset, t in [(INK, 0.017, 0.064), (YELLOW, 0.112, 0.019), (WHITE, 0.179, 0.013)]:
            s.b(
                "Painted vertical",
                p + [q * (w / 2 - offset), -0.026, 0],
                [t, 0.013, h - 2 * offset],
                col,
                LIME,
            )
            s.b(
                "Painted band", p + [0, -0.026, q * (h / 2 - offset)], [w - 2 * offset, 0.013, t], col, LIME
            )
        s.b("Stalk", p + [q * (w * 0.5 - 0.242), -0.027, 0], [0.015, 0.011, h - 0.526], ochre)
        for i in range(9):
            point = p + [q * (w * 0.5 - 0.247), -0.041, h * (i - 4) / 12]
            s.bar("Vine", point, point + V([-0.098 * q, -0.013, 0.114]), 0.011, YELLOW, LIME, 6)
            s.ball("Leaf", point + V([-0.091 * q, -0.013, 0.102]), [0.028, 0.011, 0.053], ochre, 8, LIME)
    for i in range(8):
        a = 2 * pi * i / 8
        s.ball(
            "Rosette",
            p + V([0.073 * cos(a), -0.031, 0.073 * sin(a)]),
            [0.043, 0.012, 0.043],
            YELLOW,
            9,
            CALCITE,
        )
    s.ball("Rosette", p - Y * 0.04, [0.047, 0.015, 0.047], WHITE, 10, CALCITE)


def screen(s, x, y, z, w, h):
    for t in np.arange(-w / 2 + 0.083, w / 2, 0.16):
        s.b("Bars", [x + t, y, z + h * 0.5], [0.026, 0.039, h], cedar * 0.438, WOOD)
    for t in np.arange(0.138, h, 0.227):
        s.b("Bars", [x, y - 0.018, z + t], [w, 0.034, 0.029], cedar * 0.52, WOOD)


def table(s, p, w=1.62, d=0.938, h=0.79):
    P = V(p)
    for i in [-1, 1]:
        for j in [-1, 1]:
            q = P + V([i * (w * 0.5 - 0.134), j * (d * 0.5 - 0.119), 0])
            s.profile(
                "Turned leg",
                q,
                [
                    (0.055, 0),
                    (0.069, 0.04),
                    (0.042, 0.089),
                    (0.036, h * 0.58),
                    (0.064, h * 0.639),
                    (0.066, h * 0.78),
                    (0.051, h * 0.95),
                ],
                cedar * 0.813,
                WOOD,
                12,
            )
        s.b(
            "Table rail",
            P + [0, i * (d * 0.5 - 0.118), h - 0.138],
            [w - 0.217, 0.069, 0.117],
            cedar * 0.669,
            WOOD,
        )
    for i in range(5):
        s.b(
            "Table boards",
            P + [0, (i - 2) * d / 5, h - 0.034],
            [w, d / 5 - 0.004, 0.068],
            cedar * s.r.uniform(0.79, 1.17),
            WOOD,
        )
    return P + h * Z


def stool(s, x, y):
    for j in range(3):
        a = j * 2 * pi / 3
        v = V([cos(a), sin(a), 0])
        s.bar("Stool legs", V([x, y, 0]) + v * 0.234, V([x, y, 0.441]) + v * 0.153, 0.034, cedar, WOOD)
    s.profile(
        "Stool seat",
        [x, y, 0.431],
        [(0.011, 0), (0.261, 0), (0.263, 0.062), (0.008, 0.059)],
        cedar,
        WOOD,
        24,
    )


def writing(s, p):
    # Roman writing kit. Blank reed sheet, wooden wax diptych and bronze stylus.
    P = V(p)
    for j in range(2):
        a = P + V([-0.331 + j * 0.211, -0.053, 0.017])
        s.b("Tablet rim", a, [0.206, 0.332, 0.027], ochre, WOOD)
        s.b("Tablet wax", a + Z * 0.014, [0.171, 0.287, 0.0039], INK, DARK)
    s.bar(
        "Stylus",
        P + V([-0.329, -0.144, 0.038]),
        P + [0.135, -0.026, 0.041],
        0.0064,
        BRASS,
        BRONZE,
        11,
        0.003,
    )
    s.b("Blank sheet", P + [0.226, 0.019, 0.004], [0.243, 0.352, 0.005], MILK, FLAX)
    for sign in [-1, 1]:
        a = P + V([0.229 + sign * 0.119, -0.156, 0.042])
        s.bar("Rolled sheet", a, a + Y * 0.354, 0.041, YELLOW * 1.217, FLAX, 21)
        s.bar("Inner curl", a - Y * 0.001, a + 0.355 * Y, 0.021, cedar, WOOD, 12)
    s.vase(P + [0.48, 0.144, 0], 0.163, False, INK)
    s.flame(P + V([-0.48, 0.169, 0]))


def bed(s, p, c=TERRA):
    x, y, z = p
    table(s, p, 2.117, 0.903, 0.489)
    s.b("Bed board", [x - 0.984, y, z + 0.574], [0.139, 0.938, 0.551], cedar, WOOD)
    s.solid("Stuffed pad", FLAX, [x, y, z + 0.575], [2.037, 0.873, 0.163], c=MILK * 0.881, n=4, rough=0.024)
    s.solid("Pillow", FLAX, [x - 0.717, y, z + 0.693], [0.451, 0.743, 0.144], c=MILK, rough=0.029, n=6)
    a, b = np.meshgrid(lin(-0.603, 0.603, 54), lin(-0.724, 0.724, 44))
    drop = np.maximum(abs(b) - 0.364, 0)
    h = 0.716 + 0.027 * sin(a * 24 + b * 1.854) + 0.013 * cos(13 * b + 7 * a) - drop
    w = 0.516 * np.tanh(4.638 * b) + drop * 0.065 * cos(31 * a)
    tone = np.where(((a < -0.427) & (a > -0.476)) | ((a > 0.427) & (a < 0.468)), 1.0, 0.0)
    s.grid("Coverlet", FLAX, xyz(x + 0.343 + a, y + w, z + h), a, b, c + (MILK - c) * tone[..., None])


def shell(s, w, d, h, rental=False, shop=False):
    # South entrance at -d/2. The opposite window is a true hole.
    r = s.r
    for side in [-1, 1]:
        x = side * (w / 2 + 0.156)
        s.b("Party wall", [x, 0, h * 0.5], [0.318, d + 0.413, h], MILK * 0.958, LIME)
        s.b(
            "Skirting",
            [x - side * 0.064, 0, 0.539],
            [0.228, d + 0.002, 1.081],
            POMPEII if rental else TUFA,
            LIME,
        )
        s.b("Stringer", [x - 0.067 * side, 0, 1.143], [0.237, d + 0.03, 0.064], cedar, WOOD)
        if s.late:
            for y in np.linspace(-d / 2 + 0.153, d / 2 - 0.151, 4):
                s.b("Brick ribs", [side * (w / 2 - 0.081), y, h * 0.5], [0.198, 0.272, h], MILK, BRICK)
    y = d * 0.5
    if shop:
        s.b("Back room", [0, y + 0.103, h * 0.5], [w, 0.25, h], MILK, BRICK if s.late else LIME)
    else:
        ww = 1.37 if rental else 1.07
        sill = 1.093
        for side in [-1, 1]:
            s.b(
                "Back wall",
                [side * (ww + w) * 0.25, y + 0.101, h * 0.5],
                [(w - ww) / 2, 0.268, h],
                MILK,
                LIME,
            )
        for base, t in [(0, sill), (h - 0.453, 0.453)]:
            s.b("Under window", [0, y + 0.106, base + t * 0.5], [ww, 0.27, t], MILK, LIME)
        s.opening([0, y - 0.129, sill], ww + 0.013, h - sill - 0.45, 0.091)
        s.b("Sill", [0, y - 0.118, sill - 0.06], [ww + 0.31, 0.49, 0.122], MILK, CUT)
        for side in [-1, 1]:
            s.b(
                "Window shutter",
                [side * (ww / 2 + 0.256), y - 0.313, (h + sill - 0.453) * 0.5],
                [0.43, 0.059, h - sill - 0.48],
                cedar,
                WOOD,
                -side * 0.459,
            )
        if rental:
            screen(s, 0, y + 0.135, sill, ww, h - 0.453 - sill)
        s.piece(
            "Upper street", lambda m: frontage(m, 1, 12.7, 4), [0, y + 6.0, -9.37 if not rental else -3.667]
        )
    # An opening towards the street, closed with timber outside shop hours.
    opening = 3.611 if shop else 1.15
    for side in [-1, 1]:
        s.b(
            "Street return",
            [side * (w + opening) * 0.25, -d / 2, h * 0.5],
            [(w - opening) / 2, 0.317, h],
            MILK,
            LIME,
        )
    s.b("Entrance head", [0, -d / 2, h - 0.255], [opening, 0.313, 0.51], MILK, LIME)
    s.b("Ceiling", [0, 0, h + 0.05], [w + 0.63, d + 0.591, 0.124], cedar * 0.873, WOOD)
    for j in np.arange(-d / 2 + 0.326, d / 2, 0.669):
        s.b("Joists", [0, j, h - 0.11], [w + 0.131, 0.162, 0.221], cedar * r.uniform(0.62, 1.12), WOOD)
    if not shop and not rental:
        for j in range(18):
            s.b(
                "Plank floor",
                [(j - 8.5) * w / 18, 0, -0.065],
                [w / 18 - 0.003, d, 0.131],
                cedar * r.uniform(0.63, 1.476),
                WOOD,
            )
        s.b("Attic landing", [0, -d * 0.5 - 1, -0.112], [w, 2.0, 0.219], cedar, WOOD)
    else:
        s.b("Paved floor", [0, 0, -0.089], [w + 0.292, d + 0.431, 0.178], MILK, CHIPS)
    s.haze = [[0.081, y + 1.0, -1.446], [-0.932, -d * 0.5 - 0.541, 0]]


def attic(s):
    s.tags.add("attic")
    shell(s, 3.74, 4.62, 2.941)
    bed(s, [-0.532, 1.573, 0], TEAL)
    writing(s, table(s, [0.791, -0.094, 0]))
    stool(s, 0.69, -1.011)
    s.vase([-1.549, 0.736, 0.002], 0.724)
    s.b("Chest", [-1.342, -0.364, 0.31], [0.67, 1.096, 0.62], cedar * 0.631, WOOD)
    s.b("Chest lid", [-1.342, -0.364, 0.634], [0.713, 1.14, 0.071], cedar, WOOD)
    s.flame([-0.634, 2.093, 1.096])
    s.spots = [[-0.616, 0.163, 83], [-0.511, -1.443, 108]]
    s.shot("chamber", "上階の小部屋と寝台", [-0.146, -2.166, 1.531], [-0.117, 1.52, 1.158], 85, 0, True)
    s.shot("table", "窓際の蝋板と灯皿", [0.442, -1.316, 1.716], [0.832, -0.011, 0.807], 67, 3, True)


def rental(s):
    s.tags.add("rental")
    shell(s, 5.76, 6.43, 3.467, True)
    bed(s, [-1.397, 2.43, 0], PURPLE)
    for sign in [-1, 1]:
        painted(s, sign * 1.796, 3.141, 1.769, 1.824, 2.473, ochre if not s.late else POMPEII)
    writing(s, table(s, [-1.287, 0.302, 0], 1.941, 1.067))
    stool(s, -1.71, 1.371)
    for i in range(3):
        stool(s, 1.897, 0.722 - 1.13 * i)
    s.vase([2.243, 2.436, 0], 0.96)
    s.vase([1.648, 2.556, 0], 0.756, True)
    s.flame([-0.864, 2.107, 0], 1.437)
    # Open interior door with a fixed bronze ring, adjoining the landing.
    s.planks([-1.272, -2.926, 0], 1.302, 2.737, 8, c=cedar * 0.78)
    s.bar("Ring lug", [-0.824, -2.896, 1.087], [-0.824, -2.796, 1.087], 0.051, BRASS, BRONZE)
    for i in range(16):
        t = V([i, i + 1]) * pi / 8
        a, b = V([-0.824, -2.779, 1.0]) + 0.092 * xyz(cos(t), 0, sin(t))
        s.bar("Ring", a, b, 0.012, BRASS, BRONZE)
    s.spots = [[0.365, 0.335, 100], [0.227, -1.308, 123], [0.583, 1.697, 203]]
    s.shot("lodging", "借家の窓と書き物の卓", [0.531, -2.966, 1.472], [-0.273, 1.598, 1.128], 84, 1, True)
    s.shot("writing", "卓の上の筆記具と灯火", [-0.831, -1.228, 1.446], [-1.32, 0.371, 0.896], 62, 3, True)


def shop(s):
    s.tags.add("taberna")
    shell(s, 5.01, 6.0, 3.83, False, True)
    s.b(
        "Rendered counter",
        [-0.477, -0.883, 0.471],
        [3.123, 0.818, 0.952],
        POMPEII if not s.late else WHITE,
        LIME if not s.late else BRICK,
    )
    s.b("Stone counter", [-0.477, -0.883, 0.971], [3.216, 0.889, 0.114], MILK, CALCITE)
    for j in range(3):
        p = V([-1.228 + 0.844 * j, -0.91, 1.021])
        s.profile("Dolia", p, [(0.253, 0), (0.262, 0.047), (0.193, 0.081), (0.179, 0.003)], TERRA, CUT, 36)
        s.ball("Fruit bottom", p + [0, 0, 0.013], [0.186, 0.186, 0.019], INK, 14)
        for k in range(28):
            a = k * 2.4
            radius = np.sqrt(k / 29) * 0.163
            c = [PURPLE, OLIVE, YELLOW][j]
            s.ball(
                "Produce",
                p + V([radius * cos(a), radius * sin(a), 0.154 - 0.418 * radius]),
                [0.042, 0.044, 0.046],
                c * s.r.uniform(0.409, 1.26),
                8,
                CUT,
            )
    for j in range(3):
        z = 0.784 + j * 0.807
        s.b("Shelf", [0, 2.629, z], [4.243, 0.594, 0.094], cedar * 0.861, WOOD)
        for i in range(8):
            x = 1.837 - i * 0.525
            s.vase(
                [x, 2.623, z + 0.047],
                s.r.uniform(0.312, 0.651),
                i % 3 == 1,
                [TERRA, MILK * 0.748, ochre, TEAL][(i + j) % 4],
            )
        for sign in (-1, 1):
            s.bar(
                "Bracket",
                [sign * 1.62, 2.96, z - 0.444],
                [sign * 1.62, 2.363, z - 0.051],
                0.047,
                cedar,
                WOOD,
            )
    for i in range(4):
        s.vase([2.073, 1.98 - i * 0.657, 0], 1.063, True, TERRA * s.r.uniform(0.69, 1.078))
    table(s, [-1.835, 1.137, 0], 1.0, 1.087, 0.834)
    s.flame([-1.839, 1.137, 0.835])
    s.flame([0.85, -0.885, 1.032])
    s.spots = [[0.688, 0.456, 255], [-0.328, -2.22, 90], [0.137, 1.489, 85]]
    s.shot(
        "counter", "一階の店と埋め込みの大壺", [0.138, -2.926, 1.436], [-0.314, 1.367, 1.189], 82, 1, True
    )
    s.shot("wares", "店の棚と陶器", [0.696, 0.486, 1.492], [0.164, 2.641, 1.692], 73, 0, True)


def chamber(s):
    s.tags.add("cistern")
    s.pave([0, 0, 0], 5.423, 6.261, edge=0.833)
    for sign in [-1, 1]:
        for i in range(5):
            left = -3.34
            while left < 3.39:
                right = min(left + s.r.uniform(0.791, 1.666), 3.43)
                if right > 3.03:
                    right = 3.43
                s.solid(
                    "Wall stone",
                    CUT,
                    [2.926 * sign, (left + right) * 0.5, 0.241 + 0.462 * i],
                    [0.641, right - left - 0.009, 0.459],
                    c=TUFA * s.r.uniform(0.68, 1.181),
                    rounding=0.109,
                    rough=0.023,
                    n=3,
                )
                left = right
        s.b("Tufa core", [sign * 3.213, 0, 1.163], [0.326, 7.361, 2.461], TUFA * 0.46, CUT)
    # Shallow corbelled barrel with a small opening for light from above.
    for i in range(18):
        a = (i + 0.5) * pi / 18
        for j in range(6):
            y = (j - 2.5) * 1.13
            R = V([[sin(a), 0, -cos(a)], Y, [cos(a), 0, sin(a)]])
            if j == 3 and i in [8, 9]:
                continue
            s.b(
                "Vault stones",
                [2.884 * cos(a), y, 2.283 + 2.884 * sin(a)],
                [0.489, 1.123, 0.53],
                TUFA * s.r.uniform(0.572, 1.17),
                CUT,
                R=R,
            )
    for x in [-0.417, -0.139, 0.139, 0.417]:
        s.b("Roof grate", [x, 0.564, 5.062], [0.028, 1.136, 0.091], cedar * 0.542, WOOD)
    # End wall. The closed shutter sits below the high grille.
    for side in [-1, 1]:
        for i in range(10):
            if i in (5, 6):
                for j in [-1, 1]:
                    s.b(
                        "Transom surround",
                        [j * 1.704, 3.253 * side, i * 0.511 + 0.247],
                        [2.212, 0.412, 0.501],
                        TUFA * 0.73,
                        CUT,
                    )
            else:
                for j in range(4):
                    s.b(
                        "End blocks",
                        [(j - 1.5) * 1.405, 3.253 * side, i * 0.511 + 0.247],
                        [1.4, 0.423, 0.503],
                        TUFA * s.r.uniform(0.618, 1.047),
                        CUT,
                    )
        for cap, top in [(0, 2.551), (3.558, 5.294)]:
            s.b(
                "Mortar bed",
                [0, side * 3.546, (cap + top) * 0.5],
                [5.719, 0.237, top - cap],
                TUFA * 0.569,
                CUT,
            )
        screen(s, 0, 3.177 * side, 2.531, 1.239, 1.061)
    s.opening([0.302, 2.973, 0], 1.181, 1.936, 0.213)
    s.planks([0.302, 2.912, 0.027], 1.176, 1.919, 8, c=cedar * 0.661)
    s.b("Bolt", [0.741, 2.807, 1.079], [0.712, 0.091, 0.093], PATINA * 0.54, BRONZE)
    for i in range(13):
        s.b(
            "Rush mat",
            [-1.652, 0.116 * i - 0.742, 0.021],
            [1.502, 0.112, 0.039],
            ochre * s.r.uniform(0.427, 0.783),
            FLAX,
        )
    s.vase([-2.089, 1.665, 0.001], 0.584)
    s.b("Ledge", [-1.463, 2.31, 0.195], [0.772, 0.663, 0.391], TUFA, CUT)
    s.flame([-1.523, 2.19, 0.391])
    s.spots = [[0.35, 1.013, 90], [1.317, -0.836, 131]]
    s.shot("cell", "石室の鉄格子と灯皿", [1.648, -2.609, 1.461], [-0.136, 2.37, 1.676], 81, 3, True)
    s.shot("grate", "天井の採光口と石積み", [-1.59, -2.831, 1.086], [0.207, 0.951, 2.979], 88, 1, True)
    s.haze = [[0, -3.628, 2.432]]


def hall(s):
    s.tags.add("hall_late" if s.late else "hall_early")
    # A sunken pool and a rectangular opening on the same axis.
    W, D = 12.84, 17.9
    for j in [-1, 1]:
        s.b("Floor side", [j * 4.017, 0, -0.101], [4.83, D, 0.202], WHITE, CALCITE)
        s.b("Floor end", [0, j * 5.601, -0.101], [3.205, 6.717, 0.202], WHITE, CALCITE)
        for h in [1.849, 1.937, 2.394]:
            s.b("Tessellated border", [h * j, 0, 0.002], [0.052, h * 2 + 1.19, 0.01], INK, DARK)
            s.b("Tessellated border", [0, (h + 0.57) * j, 0.0025], [h * 2 + 0.025, 0.054, 0.011], INK, DARK)
        for i in range(-16, 17):
            s.b(
                "Porphyry lozenge",
                [j * 2.158, i * 0.166, 0.004],
                [0.104, 0.104, 0.014],
                TERRA if i % 2 else AZURE,
                CALCITE,
                pi / 4,
            )
        s.ledges("Pool edge", [j * 1.628, 0, -0.347], 0.188, 4.68, [(0, 0.377), (0.026, 0.077)])
        s.ledges("Pool edge", [0, j * 2.274, -0.347], 3.178, 0.18, [(0, 0.377), (0.026, 0.077)])
    s.b("Pool bed", [0, 0, -0.331], [3.324, 4.614, 0.128], TEAL, CUT)
    s.b("Rain pool", [0, 0, -0.191], [3.171, 4.419, 0.231], TEAL, WATER)
    for side in [-1, 1]:
        s.b("Side of hall", [6.523 * side, 0, 3.421], [0.262, 18.16, 6.881], MILK, LIME)
        for j in range(6):
            s.piece(
                "Painted wall " + str(j % 2),
                lambda m: painted(
                    m, 0, 0, 0, 2.784, 4.71, POMPEII if j % 2 else (AZURE if s.late else ochre)
                ),
                [side * 6.367, (j - 2.5) * 2.89, 3.351],
                -side * pi / 2,
            )
        s.b("Stone skirting", [6.358 * side, 0, 0.47], [0.149, 17.897, 0.961], AZURE, CALCITE)
        for y in [-3.118, 3.118]:
            s.piece(
                "Hall columns",
                lambda t: t.column(
                    [0, 0, 0], 5.671, 0.301, WHITE if not s.late else V([0.574, 0.32, 0.188]), 1
                ),
                [side * 2.676, y, 0.001],
            )
        s.b("Architrave", [side * 2.676, 0, 5.752], [0.539, 17.99, 0.416], cedar * 0.639, WOOD)
        s.b("Rafters", [0, side * 3.118, 6.091], [12.84, 0.687, 0.416], cedar, WOOD)
        s.b("Roof wings", [side * 4.522, 0, 6.423], [4.201, 18.528, 0.373], cedar * 0.634, WOOD)
        s.b("Roof front", [0, side * 5.976, 6.423], [4.893, 6.459, 0.377], cedar, WOOD)
        for j in range(17):
            s.b("Under-roof", [side * 4.576, j - 8, 6.207], [3.884, 0.242, 0.18], cedar * 0.931, WOOD)
        s.b("Front wall", [0, side * 8.97, 3.144], [12.838, 0.267, 6.362], TERRA * 0.943, LIME)
        for sign in [-1, 1]:
            painted(s, sign * 4.213, side * 8.731, 3.093, 3.376, 4.479, AZURE)
        s.b("Doorway", [0, side * 8.747, 2.018], [4.415, 0.116, 4.031], INK)
        s.opening([0, side * 8.571, 0], 4.638, 4.148, 0.399)
        s.planks([0, side * 8.63, 0], 4.472, 4.063, 16, WOOD, cedar * 0.678)
        for j in range(3):
            y = -3.61 + j * 3.18
            x = side * 4.429
            s.b("Bench seat", [x, y, 0.476], [0.647, 2.66, 0.14], cedar * 0.857, WOOD)
            for t in [-1, 1]:
                s.b("Bench supports", [x, y + t * 1.081, 0.214], [0.44, 0.155, 0.431], cedar, WOOD)
            s.flame([x + side * 1.331, y, 0], 1.582)
        for j in range(3):
            s.vase([side * (3.472 + j * 0.681), 7.947, 0], 1.58 - 0.317 * j, True)
        s.flame([side * 2.799, 5.61, 0], 1.684)
    writing(s, table(s, [0, 5.782, 0], 2.642, 1.279, 0.861))
    s.spots = [[-0.49, -4.41, 90], [3.372, -0.263, 120], [-0.28, 4.05, 90], [3.641, 5.77, 180]]
    s.shot("hall", "広間と雨水を受ける浅い池", [-0.742, -7.966, 1.657], [0.358, 2.627, 1.929], 82, 1, True)
    s.shot("bench", "漆喰の飾り壁と長い腰掛け", [3.524, -5.635, 1.62], [-0.524, 3.416, 1.134], 74, 3, True)
    s.shot("wall", "壁画と列柱", [0.232, 1.652, 1.531], [6.414, 1.292, 2.473], 77, 2, True)
    s.haze = [[0, 0, 4.131], [1.39, -2, 4.89]]
