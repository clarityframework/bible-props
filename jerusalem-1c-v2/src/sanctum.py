from forms import *

INS = """ΜΗΘΕΝΑΑΛΛΟΓΕΝΗΕΙΣΠΟ
ΡΕΥΕΣΘΑΙΕΝΤΟΣΤΟΥΠΕ
ΡΙΤΟΙΕΡΟΝΤΡΥΦΑΚΤΟΥΚΑΙ
ΠΕΡΙΒΟΛΟΥΟΣΔΑΝΛΗ
ΦΘΗΕΑΥΤΩΙΑΙΤΙΟΣΕΣ
ΤΑΙΔΙΑΤΟΕΞΑΚΟΛΟΥ
ΘΕΙΝΘΑΝΑΤΟΝ"""
# Hand constructed letter skeletons. Digit pairs give (x,z) in a 6 x 9 cell.
glyphs = {
    "Μ": "0009346960",
    "Η": "0009 0464 6069",
    "Θ": "2040616869491908000110 1454",
    "Ε": "69090060 0444",
    "Ν": "00096069",
    "Α": "003960 1454",
    "Λ": "003960",
    "Ο": "20606168091908011020",
    "Γ": "000969",
    "Ι": "103050 1959 3039",
    "Σ": "6909330060",
    "Π": "00096960",
    "Ρ": "00094968554404",
    "Υ": "093569 3530",
    "Τ": "0969 3930",
    "Κ": "0009 0369 2460",
    "Β": "00094968654404646001",
    "Δ": "00396000",
    "Φ": "3930 163858664312031638",
    "Ω": "001012030719496763525060",
    "Ξ": "0969 1454 0060",
}
glyphs.update(
    {
        "Ο": "105061685919080110",
        "Θ": "105061685919080110 1454",
        "Β": "00094968654404 044463614000",
        "Ρ": "00094968654404",
        "Φ": "3930 135364665717060413",
    }
)


def tablet(s):
    p = V([74.253, 4.18, 0.832])
    s.brick("Stele", p, [0.174, 0.934, 0.628], marble, CUT)
    s.brick("Stele", p - Z * 0.362, [0.271, 1.006, 0.109], stone, CUT)
    s.brick("Stele", p - Z * 0.642, [0.31, 0.89, 0.512], stone, CUT)
    for j, line in enumerate(INS.splitlines()):
        width = 0.0401
        for i, letter in enumerate(line):
            pos = p + X * 0.0873 + Y * (i - 0.5 * len(line) + 0.161) * width + Z * (0.216 - j * 0.0824)
            for path in glyphs[letter].split():
                xy = V(list(map(int, path))).reshape(-1, 2)
                pts = pos + xy[:, :1] * 0.00472 * Y + xy[:, 1:] * 0.00584 * Z
                for l, r in zip(pts, pts[1:]):
                    u = unit(r - l)
                    R = V([X, u, np.cross(X, u)])
                    s.brick(
                        "Letters_%d" % (j + 1),
                        (l + r) * 0.5,
                        [0.0027, np.linalg.norm(l - r) + 0.00243, 0.00466],
                        V([0.153, 0.033, 0.016]),
                        RED,
                        axes=R,
                    )
    assert (ROOT / "inscription.txt").read_text() == INS + "\n"


def rail(s, far):
    for start, end in [
        ([74, -45, 0], [74, 45, 0]),
        ([-110, 45, 0], [-110, -45, 0]),
        ([-110, -45, 0], [74, -45, 0]),
        ([74, 45, 0], [-110, 45, 0]),
    ]:
        p = V(start)
        w = np.linalg.norm(V(end) - p)
        u = (V(end) - p) / w
        ang = atan2(u[1], u[0])
        for base in [0, w / 2 + 3]:
            mid = p + (base + (w / 2 - 3) / 2) * u
            if far:
                s.brick("Soreg", mid + Z * 0.41, [w / 2 - 3, 0.28, 0.833], stone, FLAT, ang)
                continue
            s.brick("Soreg", mid + Z * 0.778, [w / 2 - 3, 0.34, 0.11], marble, CUT, ang)
            s.brick("Soreg", mid + Z * 0.12, [w / 2 - 3, 0.33, 0.24], stone, CUT, ang)
            for x in np.linspace(base, base + w / 2 - 3, round((w / 2 - 3) / 0.51)):
                s.brick("Soreg", p + u * x + 0.47 * Z, [0.22, 0.26, 0.61], marble, CUT, ang)
    if not far:
        tablet(s)


def gate(s, x, z, label, h=17.0, far=False):
    c = marble
    tex = FLAT if far else CUT
    for side in (-1, 1):
        s.brick(label, [x, side * 5.413, z + h * 0.5], [5.2, 5.829, h], c, tex)
        s.brick(label, [x + 2.69, side * 3.08, z + 5], [0.279, 1.16, 10], gold, GOLD)
        s.brick(label, [x + 2.8, side * 3.08, z + 9.61], [0.37, 1.58, 0.582], stone, tex)
        s.brick(label, [x + 2.713, side * 6.31, z + h * 0.42], [0.463, 1.176, h * 0.84], stone, tex)
        s.brick(label, [x + 2.78, side * 6.31, z + h * 0.83], [0.555, 1.53, 0.7], marble, tex)
        s.brick(label, [x - 0.161, side * 2.327, z + 4.973], [4.81, 0.233, 9.934], gold * 0.478, BRONZE)
        if not far:
            for j in range(7):
                s.brick(
                    label,
                    [x + 2.86, side * 3.10, z + 0.745 + j * 1.373],
                    [0.162, 0.732, 0.838],
                    gold * 0.713,
                    BRONZE,
                )
    s.brick(label, [x, 0, z + (10 + h) * 0.5], [5.23, 5.14, h - 10], marble, tex)
    for dz, d, e, c, k in [
        (10.56, 0.978, 4.96, gold, GOLD),
        (h - 0.48, 1.31, 5.88, stone, tex),
        (h + 0.291, 0.34, 6.32, marble, tex),
    ]:
        s.brick(label, [x + 0.261, 0, z + dz], [e, 10.18 if dz == 10.56 else 17.534, d], c, k)
    s.brick(label, [x + 2.68, 0, z + 12.73], [0.2, 8.9, 2.85], gold * 0.64, GOLD)
    for i in [-1, 0, 1]:
        s.brick(label, [x + 2.843, 2.196 * i, z + 12.69], [0.19, 1.67, 1.863], cedar, WOOD)


def altar(s, far):
    k = FLAT if far else CUT
    p = V([-23.0, 2.0, 8.0])
    for z, w, h in [(0.25, 16, 0.5), (1.75, 15, 2.5), (3.75, 14, 1.5)]:
        s.brick("Altar", p + z * Z, [w, w, h], stone, k)
    s.brick("Altar thread", p + 2.518 * Z, [15.025, 15.023, 0.102], red, RED)
    for x in [-1, 1]:
        for y in [-1, 1]:
            s.brick("Horns", p + V([6.739 * x, 6.739 * y, 4.728]), [0.51, 0.51, 0.497], marble, k)
    s.brick("Hearth", p + 4.516 * Z, [11.893, 11.893, 0.11], dark)
    # 16 m inclined run on south, with a bearing at the altar.
    a = np.arcsin(4.50 / 16)
    d = 16 * cos(a)
    u = V([0, cos(a), sin(a)])
    n = np.cross(X, u)
    s.brick(
        "Ascent", p - Y * (7 + d / 2) + Z * 2.25 - n * 0.165, [8.0, 16.0, 0.33], stone, k, axes=V([X, u, n])
    )
    for i in range(27):
        s.brick(
            "Ascent",
            p - Y * (7 + d * (i + 0.5) / 27) + Z * (2.21 * (1 - (i + 1) / 27)),
            [7.983, d / 27 + 0.015, 4.421 * (1 - (i + 0.96) / 27)],
            marble,
            k,
        )
    if not far:
        for i in range(36):
            s.bar(
                "Firewood",
                p + V([-2.411, s.r.uniform(-1.39, 2.224), 4.636 + i * 0.027]),
                p + V([1.56, s.r.uniform(-2.16, 2.224), 4.76 + i * 0.027]),
                0.118,
                cedar * 0.51,
                WOOD,
                8,
            )
    s.profile(
        "Basin",
        [-36, -10, 8],
        [
            (1.12, 0),
            (1.17, 0.24),
            (0.562, 0.418),
            (0.65, 1.11),
            (1.29, 1.48),
            (1.39, 1.88),
            (1.28, 1.93),
            (0.803, 1.317),
        ],
        gold * 0.538,
        BRONZE,
        28,
    )


def house(s, far):
    k = FLAT if far else CUT
    h = "Sanctuary"

    def put(x, y, z, w, d, t, c=marble, mat=k):
        s.brick(h, [x, y, z], [w, d, t], c, mat)

    # Overall 100 cubits square at the porch; west side narrows to 70.
    put(-67, 0, 9.5, 50, 35, 3)
    put(-73, 0, 45, 38, 32, 26)
    put(-71, 0, 31.43, 40, 34, 1.44)
    put(-90, 0, 21.2, 4, 35, 21)
    for side in [-1, 1]:
        put(-73, side * 11.25, 21, 38, 12.5, 20)
        put(-48, side * 15, 9.5, 12, 20, 3)
        put(-48, side * 15, 34.45, 12, 20, 46.9)
        put(-52.4, side * 4.13, 21, 3.2, 3.26, 20)
        put(-46.49, side * 5.12, 21, 8.98, 0.35, 20, gold, GOLD)
        for y in (6.127, 18.5, 23.88):
            put(-41.83, side * y, 32.45, 0.691, 1.042, 42.9, marble)
            for z in [11.4, 12.13, 52.5, 53.18]:
                put(-41.77, side * y, z, 0.954, 1.379, 0.645, gold, GOLD)
        for y in (8.22, 10.496, 12.772, 15.048, 17.324):
            for z in np.arange(13.488, 52.0, 3.149):
                put(-41.79, side * y, z, 0.45, 2.231, 3.083, gold * s.r.uniform(0.847, 1.0), GOLD)
        for z in (14.68, 28, 48.11):
            put(-48, side * 25.07, z, 12.33, 0.47, 0.572, stone)
        for z in (16.18, 22.0, 27.85):
            for j in range(11):
                put(-56.1 - j * 3.157, side * 17.58, z, 1.49, 0.224, 2.29, void, WOOD)
                put(-56.1 - j * 3.157, side * 17.67, z + 1.308, 1.98, 0.421, 0.281, stone)
    # Dark opening recedes to the inner doors. The interior is a separate scene.
    put(-51.13, 0, 20.93, 0.29, 6.78, 20.0, cedar, WOOD)
    for y in (-1.19, 1.19):
        for z in (13.5, 18.5, 23.5, 28.5):
            put(-50.954, y, z, 0.178, 2.19, 4.84, gold * 0.8, BRONZE)
            put(-50.812, y, z, 0.157, 1.84, 4.33, cedar, WOOD)
    put(-49, 0, 44.49, 14.0, 50, 26.98)
    for z in [31.68, 32.62, 33.56, 34.5, 35.44]:
        put(-41.61, 0, z, 1.16, 11 + (z - 31.68), 0.69, cedar, WOOD)
        put(-41, 0, z + 0.25, 0.174, 11.19 + (z - 31.68), 0.193, gold, GOLD)
    put(-41.86, 0, 44.71, 0.413, 12.11, 16.83, gold, GOLD)
    for y in np.linspace(-4.69, 4.69, 5):
        put(-41.58, y, 44.78, 0.194, 1.29, 10.134, cedar, WOOD)
        for z in (41.7, 44.93, 48.141):
            put(-41.27, y, z, 0.422, 1.554, 0.238, gold, GOLD)
    for z, rise, c, m in [
        (53.78, 0.631, stone, k),
        (54.67, 1.36, gold, GOLD),
        (55.74, 0.57, marble, k),
        (57.993, 0.471, gold, GOLD),
    ]:
        put(-48, 0, z, 14.469 + max(0, z - 54) * 0.25, 51.7, rise, c, m)
        put(-73, 0, z, 38.7, 33.98, rise, c, m)
    for y in np.linspace(-24.631, 24.631, 53):
        for x in [-41.73, -54.39]:
            s.bar("Finials", [x, y, 57.91], [x, y, 58.752], 0.173, gold, GOLD, 6, 0.021)
    for y in (-16.731, 16.731):
        for x in np.arange(-91, -54, 1.142):
            s.bar("Finials", [x, y, 57.91], [x, y, 58.752], 0.173, gold, GOLD, 6, 0.021)
    if not far:
        for side in [-1, 1]:
            for x in np.arange(-89.21, -55, 2.86):
                put(x, 16.078 * side, 43.46, 1.041, 0.374, 10.07, void)
                put(x, 16.319 * side, 43.46, 0.14, 0.23, 10.352, gold, GOLD)
        for j in range(18):
            t = j * 0.61
            at = V([-40.618, -5.69 + j * 0.641, 30.61 + 0.44 * sin(t)])
            s.bar("Vine", at, at + 0.65 * Y + Z * (0.44 * sin(t + 0.61) - 0.44 * sin(t)), 0.093, gold, GOLD)
            if j % 2 == 0:
                for i in range(7):
                    s.ball(
                        "Vine",
                        at + V([0.07 * sin(i), 0.23 * cos(3 * i), -0.23 * i]),
                        [0.195, 0.234 - 0.023 * i, 0.231],
                        gold,
                        n=9,
                        k=GOLD,
                    )


def courts(far=False):
    s = Model(315)
    k = FLAT if far else CUT
    rail(s, far)
    for y in [-1, 1]:
        s.brick("Sacred enclosure", [-17.25, 34.6 * y, 10.01], [163.6, 1.7, 20], stone, k)
        for z in [8.21, 15.355, 19.83]:
            s.brick("Inner courses", [-17.25, 34.6 * y, z], [163.7, 2.18, 0.46], marble, k)
        for x in [-74, -43, -14, 24]:
            s.brick("Inner lintels", [x, 34.61 * y, 12.27], [8.3, 3.29, 18.68], marble, k)
            s.brick("Inner door", [x, 36.22 * y, 9.52], [5.14, 0.32, 10.17], cedar, WOOD)
    for x, z in [(63.5, 3.0), (-4.0, 6.75)]:
        for j in [-1, 1]:
            s.brick("Inner enclosure", [x, 20.93 * j, 10.1], [2.21, 26.39, 20.156], marble, k)
            s.brick("Court coping", [x, 20.93 * j, 20.171], [2.75, 26.69, 0.713], stone, k)
        gate(s, x, z, "Bronze entrance" if x > 0 else "Inner gate", 18 if x > 0 else 19.257, far)
    s.brick("Back", [-98.36, 0, 10.01], [1.611, 69, 20.128], stone, k)
    s.brick("Women floor", [29.75, 0, 1.475], [67.5, 67.5, 3.014], stone, k)
    for x in (6.1, 53.43):
        for side in (-1, 1):
            s.brick("Open corner court", [x, 13.63 * side, 6.14], [19.993, 0.71, 6.26], marble, k)
            s.brick(
                "Open corner court",
                [x + (9.97 if x < 20 else -9.97), 23.75 * side, 6.14],
                [0.693, 19.988, 6.28],
                stone,
                k,
            )
    # Fifteen curved risers. Deepest should be at the bottom.
    for j in range(15):
        radius = 11.74 - 0.432 * j
        a, y = np.meshgrid(lin(-pi * 0.5, pi * 0.5, 37), [0, 1])
        z = 3.25 + 0.25 * j
        p = xyz(-4 + radius * cos(a), radius * sin(a), z - y * 0.261)
        s.grid("Fifteen", k, p, a * radius, y, marble)
        b = radius * (1 - y) + 0.001
        s.grid("Fifteen", k, xyz(-4 + b * cos(a), b * sin(a), z), a * radius, y, stone)
    s.brick("Inner floor", [-50.75, 0, 3.366], [93.45, 67.52, 6.756], stone, k)
    s.brick("Priests floor", [-53.5, 0, 7.368], [88.0, 67.45, 1.256], stone, k)
    for j in range(12):
        s.brick("EastSteps", [66.3 + j * 0.27, 0, 1.5 - 0.125 * j], [0.28, 22.99, 3 - 0.25 * j], marble, k)
    s.brick("Top landing", [65, 0, 1.5], [2.41, 23.0, 3.0], stone, k)
    l = -42.0
    for j in range(12):
        w = 1.32 if j in (0, 4, 8) else 0.598
        s.brick("PorchAscent", [l + w / 2, 0, 9.466 - j * 0.125], [w, 31.0, 3.058 - 0.25 * j], marble, k)
        l += w
    altar(s, far)
    house(s, far)
    if not far:
        for y in (-1, 1):
            for i in range(12):
                l = -96.0
                while l < -8:
                    r = min(-8, l + s.r.uniform(2.4, 5.3))
                    if r > -8.7:
                        r = -8.0
                    s.brick(
                        "Inner stone joints",
                        [(l + r) / 2, 33.748 * y, 8.52 + i],
                        [r - l - 0.023, 0.065, 0.973],
                        s.mat(1),
                        CUT,
                    )
                    l = r
        s.pave([-24.0, 0, 8.03], 29.0, 66.0)
        s.pave([30, 0, 3.044], 61, 24.23, edge=2.0)
        s.pave([77, 3, 0.016], 14, 23, edge=1.481)
        figure(s)
        for p in [
            [-36, -4, 8.03],
            [-15, -9, 8.029],
            [-39.185, 7, 10.244],
            [71, -3, 0.014],
            [19, 2, 3.04],
            [22, -1, 3.04],
        ]:
            s.at("Scale_170", p, s.r.uniform(-0.41, 0.41))
    return s
