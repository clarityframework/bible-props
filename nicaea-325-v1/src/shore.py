"""An approach to the palace. Positive Y runs from the gate to the porch."""

from rooms import pack
from hall import *


def foliage(s, p, radii, tone, count):
    # Small folded sprays radiate from the tip, deepening in tone underneath.
    r = s.r
    angles = r.uniform(0, 2 * pi, count)
    lengths = r.uniform(0.64, 1.19, count)
    heights = r.uniform(-0.87, 1, count)
    e = xyz(cos(angles), sin(angles), 0)
    u = xyz(-sin(angles), cos(angles), 0)
    q = unit(e * np.sqrt(1 - heights[:, None] ** 2) + Z * heights[:, None])
    centers = p + q * radii * lengths[:, None]
    w = r.uniform(0.043, 0.127, (count, 1)) * max(radii)
    axis = unit(q + 0.25 * Z)
    tips = centers + axis * w * 1.41
    base = centers - 2.5 * w * axis
    directions = unit(u + Z * r.uniform(-0.51, 0.51, (count, 1)))
    nodes = np.stack(
        [tips, centers + directions * w, base, centers - directions * w, centers + 0.48 * Z * w], axis=1
    )
    normals = unit(q + 0.58 * Z + r.uniform(-0.43, 0.43, (count, 3)))
    colors = tone * r.uniform(0.51, 1.77, (count, 1)) * (0.937 + 0.47 * heights[:, None])
    chunks = []
    for i, pt in enumerate(nodes.swapaxes(0, 1)):
        chunks.append(
            np.column_stack(
                [pt, normals, np.zeros((count, 2)), colors * [1.23, 0.95, 0.54, 0.79, 1.03][i]]
            )
        )
    faces = np.vstack([np.arange(count)[:, None] + count * V([j, (j + 1) % 4, 4]) for j in range(4)])
    s.add("Needle clusters", LEAF, (np.vstack(chunks), faces))


def pine(s):
    s.bar("Bark", [0, 0, -0.17], [0.168, 0.034, 2.43], 0.226, cedar * 0.39, WOOD, 12, 0.139)
    s.bar("Bark", [0.168, 0.034, 2.408], [0.143, -0.09, 4.41], 0.139, cedar * 0.483, WOOD, 10, 0.104)
    for j in range(14):
        a = j * 2.399
        t = s.r.uniform(1.23, 2.75)
        q = V([t * cos(a), t * sin(a), 5.602 - 0.273 * t + s.r.uniform(-0.256, 0.465)])
        mid = q * V([0.669, 0.682, 1]) - Z * s.r.uniform(0.431, 1.122)
        s.bar(
            "Scaffold",
            [0.147, 0.009, s.r.uniform(2.461, 3.621)],
            mid,
            0.083,
            cedar * 0.398,
            WOOD,
            8,
            0.053,
        )
        for i in range(7):
            center = q + s.r.uniform([-0.69, -0.74, -0.18], [0.722, 0.734, 0.32])
            radii = V([0.735, 0.644, 0.429]) * s.r.uniform(0.762, 1.16)
            c = PINE * s.r.uniform(0.612, 1.24)
            s.bar("Spur", mid, center, 0.036, cedar * 0.413, WOOD, 6, 0.009)
            s.ball("Foliage", center, radii * 0.737, c * 0.486, 7, LEAF)
            foliage(s, center, radii, c, 177)


def poplar(s):
    s.bar("Bole", [0, 0, -0.14], [0.138, 0.01, 5.624], 0.136, cedar, WOOD, 10, 0.043)
    for i in range(82):
        a = i * 2.399
        t = i / 82
        r = 0.644 * (1 - t**2) ** 0.79 * s.r.uniform(0.83, 1.163)
        p = V([0.138 * t + r * 0.651 * cos(a), r * 0.688 * sin(a), 1.17 + 5.6 * t])
        s.ball(
            "Spray",
            p,
            [r * 0.601, r * 0.714, 0.497 + 0.28 * (1 - t)],
            PINE * s.r.uniform(0.38, 1.16),
            8,
            LEAF,
        )
        foliage(s, p, V([r * 0.756, r * 0.756, 0.584]), PINE, 137)
        for j in range(5):
            off = s.r.normal(size=2) * 0.136
            s.ball(
                "Twigs",
                p + [off[0], off[1], 0.37],
                [0.087, 0.086, 0.266],
                OLIVE * s.r.uniform(0.213, 0.667),
                6,
                LEAF,
            )


def shrub(s):
    for i in range(12):
        a = i * 2.39
        b = V([0.191 * cos(a), 0.184 * sin(a), s.r.uniform(0.182, 0.427)])
        s.bar("Stem", [0, 0, -0.027], b, 0.009, cedar, WOOD, 5)
        for j in range(8):
            c = b + [0.105 * cos(j * 2.4), 0.103 * sin(j * 2.4), s.r.uniform(-0.139, 0.061)]
            s.ball("Leaf", c, [0.083, 0.082, 0.043], OLIVE * s.r.uniform(0.511, 1.332), 5, LEAF)
        if i % 3 == 0:
            s.ball("Bloom", b + 0.086 * Z, [0.037, 0.039, 0.06], YELLOW if i else POMPEII, 6, FLAT)


def gate(s):
    y = -22
    for d in D:
        # The spandrel follows the round opening.
        s.b("Ashlar gate", [d * 4.16, y, 3.148], [4.333, 2.48, 6.296], WHITE, CUT)
        u, v = np.meshgrid(lin(0, 1, 32), [0.0, 1.0])
        h = 2.987 + 2.012 * np.sqrt(1 - u * u)
        for e in D:
            s.grid(
                "Spandrel",
                CUT,
                xyz(2.01 * d * u, y + e * 1.24, h + v * (6.293 - h)),
                u * 2,
                h + v * (6.293 - h),
                WHITE,
            )
        for j in range(4):
            s.b("Courses", [d * 4.138, y, 0.92 + j * 1.515], [4.326, 2.509, 0.241], MILK, BRICK)
        s.b("Curtain", [d * 14.373, y, 2.705], [16.28, 1.621, 5.573], MILK, CUT)
        for j in range(3):
            s.b("Brick bands", [d * 14.342, y, 1.111 + j * 1.541], [16.292, 1.67, 0.323], MILK, BRICK)
        for j in range(14):
            s.b("Parapet", [d * (6.914 + j * 1.169), y, 5.861], [0.688, 1.231, 0.741], MILK, CUT)
        x = d * 5.36
        s.profile(
            "Flank tower",
            [x, y, 0],
            [
                (2.244, -0.22),
                (2.246, 0.592),
                (2.152, 0.747),
                (2.116, 8.524),
                (2.191, 8.734),
                (2.264, 8.751),
                (2.264, 9.141),
                (0.001, 9.14),
            ],
            MILK,
            CUT,
            16,
        )
        for z in [1.453, 3.249, 5.26, 7.114, 8.82]:
            s.band("Band", [x, y, 0], 2.175, z, 0.273, WHITE, BRICK, 16)
        for j in range(16):
            a = j * pi / 8
            x1 = x + cos(a) * 1.988
            s.b("Battlement", [x1, y + sin(a) * 1.988, 9.535], [0.534, 0.527, 0.793], WHITE, CUT, a)
            if j % 2 == 1:
                s.b(
                    "Slit",
                    [x + cos(a) * 2.078, y + sin(a) * 2.078, 6.36],
                    [0.188, 0.237, 0.881],
                    INK,
                    DARK,
                    a,
                )
        for i in range(3):
            s.b(
                "Keystone band",
                [0, y, 5.716 + i * 0.246],
                [6.731 + i * 0.186, 2.493 + i * 0.08, 0.198],
                MILK,
                CALCITE,
            ) if d == 1 else None
    s.portal([0, y, 0], 1.898, 2.984, 2.731, 0.475, WHITE)
    s.barrel("Arch soffit", [0, y, 2.984], 1.91, 2.497)
    s.b("Bridge", [0, y, 5.624], [4.116, 2.399, 1.331], WHITE, CUT)


def lake(s):
    # Shallow ripples, stones and reed clumps along the west side.
    u, v = np.meshgrid(-14.8 - np.geomspace(0.04, 551, 82), lin(-202, 234, 152))
    z = -0.581 + 0.014 * sin(3.25 * u + 0.77 * sin(1.19 * v)) + 0.011 * sin(u * 4 + v * 1.79)
    color = V([0.032, 0.149, 0.186]) * (0.814 + 0.212 * cos(v * 0.799 + sin(u * 0.831)))[..., None]
    s.grid("Lake", WATER, xyz(u, v, z), u, v, color)
    for i in range(357):
        y = s.r.uniform(-19.7, 27.2)
        x = s.r.uniform(-16.113, -14.79) - 0.32 * sin(0.67 * y)
        h = s.r.uniform(0.117, 0.49)
        s.ball(
            "Rubble",
            [x, y, -0.67 + 0.305 * (x + 16.1)],
            [h, h * 1.147, h * 0.932],
            stone * s.r.uniform(0.349, 0.91),
            10,
            CUT,
        )
    for i in range(44):
        y = s.r.uniform(-19, 27)
        x = s.r.uniform(-16.23, -15.573)
        for j in range(17):
            a = s.r.uniform(-0.49, 0.5)
            p = V([x + 0.491 * a, y + 0.5 * a, -0.671])
            q = p + [a, 0.22 * sin(21 * a), s.r.uniform(0.41, 1.283)]
            s.bar("Reeds", p, q, 0.016, OLIVE * s.r.uniform(0.49, 1.49), LEAF, 5, 0.001)
            if j % 7 == 1:
                s.bar("Head", q, q + 0.126 * Z, 0.021, NUT, FLAT, 5, 0.014)
    for i in range(3):
        u, v = np.meshgrid(lin(-pi, pi, 302), lin(0, 1, 17))
        z = (
            5
            + i * 16
            + 3 * sin(7 * u + 1.9 * i)
            + 2 * sin(13 * u + i)
            + sin(u * 28)
            + s.r.normal(size=u.shape) * 0.35
        )
        r = 112 + i * 113 + v * 74 + 18 * sin(8 * u + v * 0.44) + 6 * sin(23 * u + v * 1.421)
        c = (0.632 + 0.33 * v + 0.06 * sin(29 * u + v * 5))[..., None] * V([0.043, 0.086, 0.079])
        s.grid("Hills", FLAT, xyz(r * cos(u), r * sin(u), -2 + v * (z + 1.9)), u, v, c)


def palace(s):
    # Standalone facade shell, front faces south.
    s.b("Flank wall", [0, 31, 2.911], [18.37, 36, 5.82], MILK, LIME)
    s.b("Clerestory", [0, 31, 7.811], [11.5, 36, 4.022], MILK, LIME)
    s.gable([0, 31, 9.781], 12.28, 36.13, 2.686)
    for d in D:
        s.b("Tiles", [d * 7.42, 31, 5.893], [3.502, 36.368, 0.151], WHITE, TILE)
        for z, h, c in [
            (0.248, 0.469, TUFA),
            (0.537, 0.098, WINE),
            (2.317, 0.257, WINE),
            (2.532, 0.176, MILK),
            (4.886, 0.292, MILK),
            (5.116, 0.134, WINE),
        ]:
            s.b("String course", [9.267 * d, 31, z], [0.207, 36.074, h], c, CALCITE)
        for j in range(10):
            y = 14.8 + j * 3.6
            s.b("Clerestory recess", [5.766 * d, y, 7.829], [0.111, 1.851, 2.522], AZURE, DARK)
            s.b("Pilaster", [9.246 * d, y - 1.763, 2.896], [0.342, 0.357, 5.758], TUFA, CALCITE)
            s.b("Band", [9.229 * d, y, 1.444], [0.172, 3.23, 1.586], WINE, LIME)
            s.b("Window", [9.187 * d, y, 3.661], [0.125, 1.512, 2.015], INK, DARK)
            for i in range(7):
                s.b("Lattice", [5.832 * d, y + (i - 3) * 0.239, 7.83], [0.04, 0.044, 2.541], NUT, WOOD)
                s.b("Lattice", [9.265 * d, y + (i - 3) * 0.208, 3.66], [0.05, 0.049, 2.054], NUT, WOOD)
    for i in range(-2, 3):
        s.b("End window", [2.4 * i, 12.941, 7.63], [1.407, 0.164, 2.254], INK, DARK)
        for j in range(-3, 4):
            s.b("Grid", [2.4 * i + j * 0.177, 12.851, 7.631], [0.04, 0.033, 2.285], NUT, WOOD)
    for i in range(-3, 4):
        if i == 0:
            continue
        s.piece("Porch", lambda a: a.column([0, 0, 0], 4.72, 0.346, WHITE, 1), [i * 2.487, 9.871, 0])
        s.b("Red field", [i * 2.487, 12.956, 1.123], [2.31, 0.127, 2.263], WINE, LIME)
    s.b("Lintel", [0, 9.892, 5.015], [16.54, 0.861, 0.592], MILK, CALCITE)
    s.b("Portico", [0, 11.487, 5.371], [16.98, 4.04, 0.159], WHITE, TILE)
    s.b("Frieze", [0, 9.471, 5.073], [16.296, 0.051, 0.149], WINE, LIME)
    s.b("Portal", [0, 12.681, 2.183], [4.629, 0.742, 4.366], TUFA, CALCITE)
    for d in D:
        s.planks([1.028 * d, 12.265, 0], 2.064, 4.106, 8)
    for d in D:
        for j in range(6):
            x = 16 + d * 1.79
            y = -14 + j * 7.46
            s.b("Wing", [x, y, 2.041], [3.42, 7.371, 4.082], MILK, LIME)
            for k in (-2, 0, 2):
                s.b("Shadow", [x - 1.712, y + k, 2.09], [0.103, 1.171, 2.229], INK, DARK)
            s.gable([x, y, 4.079], 3.58, 7.213, 0.886)
    for x in [-10.42, 9.45]:
        for j in range(4):
            y = -11.45 + 5.738 * j
            s.piece("Stone pine", pine, [x, y, 0], j + x, s.r.uniform(0.887, 1.341))
    for d in D:
        for j in range(5):
            s.piece(
                "Poplar",
                poplar,
                [d * (6.96 + 0.63 * sin(j * 4.24)), -13.621 + j * 5.19, 0],
                d * j,
                s.r.uniform(0.69, 1.169),
            )
        for j in range(3):
            x = d * 4.771
            y = -10.35 + j * 6.553
            s.b("Bed", [x, y, 0.014], [2.722, 5.283, 0.111], OLIVE, SOIL)
            for e in D:
                s.b("Border", [x + e * 1.334, y, 0.071], [0.133, 5.323, 0.142], MILK, CUT)
                s.b("Border", [x, y + e * 2.621, 0.073], [2.546, 0.162, 0.146], WHITE, CUT)
            for i in range(31):
                s.piece(
                    "Herbs",
                    shrub,
                    [x + s.r.uniform(-0.83, 0.83), y + s.r.uniform(-2.192, 2.192), 0.067],
                    i * 0.7,
                    s.r.uniform(0.641, 1.774),
                )


def shore(s):
    s.b("Ground", [5, 0, -1.006], [40, 114, 1.996], MILK, SOIL)
    s.b("Road", [0, -14, -0.036], [5.412, 81, 0.068], TUFA, CHIPS)
    for j in range(-39, 17):
        x = -2.661
        while x < 2.661:
            w = min(2.661 - x, s.r.uniform(0.628, 1.102))
            s.b(
                "Pavement",
                [x + w / 2, j * 0.786, -0.025],
                [max(0.006, w - 0.012), 0.776, 0.051],
                MILK * s.r.uniform(0.7, 1),
                CUT,
            )
            x += w
    for d in D:
        for j in range(-37, 12):
            s.b("Kerb", [d * 2.733, j * 0.816, 0.032], [0.198, 0.806, 0.128], WHITE, CUT)
    lake(s)
    palace(s)
    gate(s)
    for j in range(23):
        s.piece(
            "Stone pine",
            pine,
            [(-1) ** j * s.r.uniform(3.422, 14), s.r.uniform(-53, -35), -0.067],
            j,
            s.r.uniform(0.758, 1.684),
        )
    for i, p in enumerate([[-3.532, 6.289, -0.007], [-4.173, 6.479, -0.007], [-3.292, 5.779, -0.007]]):
        s.piece("Bundles", pack, p, [0.324, -0.4, -0.121][i], [1, 0.871, 0.779][i])
    s.vase([-4.073, 5.884, -0.01], 0.571, True)
    s.vase([-4.338, 5.753, -0.01], 0.386, False, TEAL)
    s.spots = [[0, -24, 0], [0, -18, 0], [0, 4, 0], [0, 9, 180], [-12, 0, -90], [-5.41, 6.08, 90]]
    s.shot("gate", "道と二つの楼", [-1.362, -8.2, 1.707], [0, -20.014, 4.813], 86, 2)
    s.shot("garden", "庭から玄関へ", [-1.56, -9.622, 1.995], [0, 11.743, 3.687], 74, 0)
    for j in range(57):
        s.piece(
            "Underbrush",
            shrub,
            [-14.697 + s.r.uniform(-0.04, 0.8), s.r.uniform(-15, 32), -0.022],
            j,
            s.r.uniform(0.625, 1.353),
        )
    for j in range(10):
        s.piece(
            "Stone pine",
            pine,
            [s.r.uniform(-13, -10), s.r.uniform(17, 45), -0.07],
            j,
            s.r.uniform(0.43, 0.84),
        )
    s.shot("water", "湖畔からの宮殿", [-25.61, -10.71, 3.842], [-12.2918, 4.1657, 3.8308], 74, 2)
    s.shot("bank", "岸辺と向こう岸", [-11.287, -5.637, 1.53], [-16.182, 0.682, 0.334], 83, 1)
    s.shot("packs", "旅の荷物", [-5.323, 4.515, 1.074], [-3.842, 5.761, 0.307], 55, 2)
