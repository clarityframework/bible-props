"""Stone court and entrance room. Z up, outside is -Y."""

from craft import *

LEVEL = 0.148
OPEN = 1.552
AXIS = 0.477
CHAIR = V([-5.184, -1.568, 0.474])


def floor(s):
    s.node = "Plaza.Slabs"
    # Recessed rain gutter, slotted coping stones and a side outfall.
    s.flagstones(-9.994, -7.531, -15, 0, 0, 16, 1.268)
    s.flagstones(-7.389, 10, -15, 0, 0, 17, 1.535)
    s.node = "Plaza.Runoff"
    for j in range(20):
        y = -0.375 - j * 0.75
        for a in (-1, 1):
            x = -7.46 + a * 0.092
            s.block([x, y, -0.047], [0.064, 0.747, 0.092], "edge", 0.011)
        s.block([-7.46, y, -0.092], [0.211, 0.75, 0.045], "silt")
        if j % 4 == 1:
            for t in range(6):
                s.block([-7.46, y + t * 0.039, -0.018], [0.126, 0.021, 0.029], "iron", 0.004)
    s.node = "Chamber.Paving"
    s.flagstones(-4.343, 4.343, 0.782, 6.219, LEVEL, 6)
    s.node = "Threshold"
    apron(s)


def front(s):
    s.node = "Chamber.Front"
    for lo, hi in [(-10.299, -2.377), (2.377, 10.297)]:
        s.wall([lo, 0.024, 0], [hi, 0.024, 0], -0.16, 5.966, 7, 0.728)
        for a, b in [(lo + 0.026, hi - 0.026)]:
            s.block([(a + b) / 2, -0.019, 0.188], [b - a, 0.256, 0.381], "edge", 0.025)
    s.wall([-2.377, 0.024, 0], [2.377, 0.024, 0], 4.476, 5.966, 2, 0.731)
    for lo, hi in [(-4.311, -1.826), (1.826, 4.311)]:
        s.wall([hi, 0.801, 0], [lo, 0.801, 0], 0.147, 4.476, 6, 0.426, mean=1.36)
    s.wall([4.311, 0.801, 0], [-4.311, 0.801, 0], 4.476, 5.297, 1, 0.336)
    s.node = "Gate.Jambs"
    for a in [-1, 1]:
        x = a * 2.106
        s.block([a * 1.714, 0.051, 2.061], [0.324, 0.416, 3.819], "rock", 0.022)
        s.block([a * 1.802, 0.429, 2.061], [0.063, 0.406, 3.806], "dark", 0.017)
        s.block([x, 0.198, 2.031], [0.57, 1.056, 3.761], "honey", 0.022)
        s.block([x, -0.299, 2.016], [0.488, 0.199, 3.717], "rock", 0.028)
        for v in [-1, 1]:
            s.block([x + v * 0.218, -0.414, 2.021], [0.048, 0.071, 3.744], "chalk", 0.009)
        s.block([x, -0.156, 0.344], [0.716, 0.795, 0.397], "edge", 0.03)
        s.block([x, -0.111, 0.58], [0.631, 0.754, 0.104], "chalk", 0.013)
        for z, w, d, h in [
            (3.682, 0.601, 0.774, 0.097),
            (3.786, 0.728, 0.912, 0.147),
            (3.901, 0.786, 1.042, 0.101),
        ]:
            s.block([x, -0.068, z], [w, d, h], "chalk", 0.009)
    for z, w, d, h, m in [
        (4.212, 4.763, 1.248, 0.534, "rock"),
        (4.514, 4.958, 1.421, 0.097, "chalk"),
        (4.675, 5.254, 1.577, 0.232, "honey"),
        (4.854, 5.428, 1.659, 0.123, "chalk"),
    ]:
        s.block([0, 0.098, z], [w, d, h], m, 0.022)
    for j in range(31):
        s.block([0.159 * (j - 15), -0.673, 4.681], [0.091, 0.133, 0.173], "rock", 0.009)
    s.block([0, 0.167, 3.912], [3.658, 0.159, 0.119], "dark", 0.011)
    s.block([0, -0.535, 4.223], [4.449, 0.052, 0.299], "edge", 0.014)
    s.block([0, -0.566, 4.223], [4.306, 0.046, 0.231], "rock", 0.016)
    s.node = "Coping"
    for j in range(11):
        x = (j - 5) * 1.888
        s.block([x, 0.281, 6.038], [1.879, 1.057, 0.162], "chalk", 0.019)
        s.block([x, 0.298, 6.198], [1.881, 1.107, 0.151], "rock", 0.017)


def chamber(s):
    s.node = "Chamber.SideWalls"
    for a in (-1, 1):
        x = a * 4.29
        p, q = sorted([0.712, 6.234], reverse=a > 0)
        s.wall([x, p, 0], [x, q, 0], 0.065, 5.198, 7, 0.58, 1.316)
    s.wall([-4.311, 6.204, 0], [4.311, 6.204, 0], 0.073, 5.198, 7, 0.581)
    s.node = "Chamber.Roof"
    for j in range(9):
        s.block([0, 1.029 + j * 0.634, 4.813], [9.152, 0.221, 0.316], "dark", 0.024)
    for j in range(32):
        s.block([-4.479 + j * 0.289, 3.631, 5.022], [0.287, 5.813, 0.171], "oak")
    s.block([0, 3.644, 5.214], [9.738, 6.278, 0.321], "mud", 0.039)
    s.node = "Chamber.Skirting"
    for x in (-4.218, 4.218):
        s.block([x, 3.403, 0.365], [0.183, 5.571, 0.423], "edge")
    s.block([0, 6.131, 0.365], [8.39, 0.164, 0.423], "edge")


def panel(s, side):
    name = "Door.Left" if side < 0 else "Door.Right"
    s.node = name
    c = V([side * OPEN, AXIS, LEVEL])
    s.hinges[name] = c
    s.angles[name] = radians(-side * (86 if side < 0 else 76))

    def p(x, y, z):
        return c + V([-side * x, y, z])

    s.rod(c + Z * 0.004, c + Z * 3.793, 0.093, "dark", 24)
    top = 3.706
    for j in range(7):
        u = 0.023 + (j + 0.5) * 0.2177
        s.block(p(u, 0, 1.866), [0.216, 0.144, top - 0.027], "cypress" if j % 3 else "board", 0.009)
        for a in (-1, 1):
            s.block(p(u + 0.097, a * 0.072, 1.867), [0.011, 0.014, top - 0.036], "oak", 0.004)
    for a in [-1, 1]:
        for u in (0.112, 1.452):
            s.block(p(u, a * 0.098, 1.869), [0.151, 0.064, 3.641], "oak", 0.011)
        for i, z in enumerate([0.207, 1.021, 2.111, 2.798, 3.524]):
            s.block(p(0.771, a * 0.124, z), [1.515, 0.091, 0.161], "dark", 0.014)
            s.block(p(0.774, a * 0.168, z), [1.496, 0.031, 0.087], "iron", 0.007)
            for j in range(7):
                x = 0.127 + 0.216 * j
                s.rod(p(x, a * 0.182, z), p(x, a * 0.203, z), 0.032, "forge", 9, 0.026)
                s.oval(p(x, a * 0.207, z), [0.023, 0.012, 0.024], "iron", n=9, b=4)
        for j in range(4):
            for i in range(5):
                s.oval(
                    p(0.34 + 0.214 * i, a * 0.071, [0.624, 1.568, 2.482, 3.155][j]),
                    [0.022, 0.017, 0.022],
                    "forge",
                    n=10,
                    b=5,
                )
        knocker(s, side, a, p)
    s.block(p(0.766, 0, 0.064), [1.514, 0.181, 0.068], "iron", 0.009)
    for t in [0.168, 1.06, 2.128, 3.567]:
        s.rod(p(0, 0, t - 0.077), p(0, 0, t + 0.077), 0.106, "iron", 20)


def knocker(s, side, a, p):
    u = 1.188
    s.rod(p(u, a * 0.071, 1.448), p(u, a * 0.105, 1.448), 0.131, "iron", 28, 0.111)
    s.ring(p(u, a * 0.11, 1.448), Y, 0.089, 0.011, "forge", 24)
    s.rod(p(u, a * 0.076, 1.448), p(u, a * 0.223, 1.448), 0.032, "forge", 14)
    s.ring(p(u, a * 0.207, 1.441), X, 0.052, 0.022, "iron")
    s.ring(p(u, a * 0.21, 1.262), Y, 0.154, 0.021, "forge", 44, 11)
    s.oval(p(u, a * 0.211, 1.096), [0.042, 0.039, 0.039], "iron", n=14, b=8)


def gate(s):
    s.node = "Boundary"
    for a in (-1, 1):
        x = a * 10
        lo, hi = [-0.041, -15.377] if a > 0 else [-15.377, -0.041]
        s.wall([x, lo, 0], [x, hi, 0], -0.222, 4.014, 5, 0.739)
        s.block([x, -14.993, 1.911], [0.172, 0.171, 4.097], "rock")
        for j in range(9):
            s.block([a * 10.229, -0.874 - j * 1.731, 4.062], [0.941, 1.723, 0.153], "chalk")
        lo, hi = sorted([a * 10.335, a * 1.683])
        s.wall([hi, -15, 0], [lo, -15, 0], -0.203, 4.014, 5, 0.793)
        for j in range(5):
            s.block([a * (2.561 + 1.76 * j), -15.216, 4.062], [1.747, 1.004, 0.149], "chalk")
        s.block([a * 1.872, -15.187, 2.161], [0.573, 1.021, 4.369], "rock")
        s.block([a * 1.872, -15.187, 3.348], [0.789, 1.154, 0.197], "chalk")
    s.node = "OuterGate"
    s.block([0, -15.193, 3.681], [4.758, 1.214, 0.539], "rock")
    s.block([0, -15.181, 4.061], [5.143, 1.413, 0.237], "chalk")
    s.block([0, -15.179, 4.348], [4.929, 1.273, 0.367], "rock")
    s.block([0, -15.177, 4.617], [5.184, 1.445, 0.177], "chalk")
    s.block([0, -15.829, -0.081], [3.527, 1.765, 0.157], "pave")
    s.node = "Beyond"
    s.block([0, -35.101, -0.297], [68, 44, 0.397], "soil", 0)
    for i in range(12):
        x = s.v(-27, 27)
        s.oval(
            [x, s.v(-55, -39), -2.82], s.v([9, 4, 6], [21, 9, 9]), "haze", ry(s.v(-0.231, 0.23)), 15, 7
        )
    for j in range(13):
        x, y = s.v(-16, 16), s.v(-37, -23)
        h = s.v(1.745, 5.724)
        s.block([x, y, h * 0.5 - 0.12], [s.v(2.8, 5.741), 4.262, h], "rock")
        s.block([x, y, h - 0.153], [4.572, 4.543, 0.147], "pave")


def passage(s):
    s.node = "OneSide.Shelter"
    for j in range(4):
        y = -2.01 - 3.669 * j
        x = 7.447
        s.block([x, y, 0.203], [0.65, 0.643, 0.413], "edge")
        s.block([x, y, 0.469], [0.596, 0.533, 0.144], "rock")
        s.block([x, y, 1.806], [0.298, 0.325, 2.56], "oak", 0.029)
        for a in (-1, 1):
            s.beam([x, y, 2.227], [x, y + a * 0.848, 3.046], 0.146, 0.156, "dark")
        s.beam([x, y, 2.376], [x + 0.714, y, 3.211], 0.157, 0.172, "oak")
    s.block([7.447, -7.5, 3.139], [0.329, 14.889, 0.296], "dark")
    s.block([9.886, -7.5, 3.39], [0.283, 14.956, 0.269], "dark")
    for k in range(29):
        y = -0.379 - 0.5087 * k
        s.beam([6.918, y, 3.307], [10.127, y, 3.676], 0.125, 0.167, "cypress")
    for k in range(18):
        x = 6.961 + 0.176 * k
        s.block([x, -7.5, 3.462 + 0.115 * (x - 7)], [0.174, 14.994, 0.127], "oak", 0.009, ry(-0.115))
    s.block([8.449, -7.5, 3.757], [3.306, 14.842, 0.133], "mud", 0.028, ry(-0.115))
    s.block([6.79, -7.5, 3.477], [0.133, 14.936, 0.323], "cypress")
    s.node = "OneSide.Bench"
    for j in range(3):
        y = -3.92 - j * 3.673
        s.block([9.374, y, 0.397], [0.658, 3.148, 0.16], "rock")
        for a in [-1, 1]:
            s.block([9.374, y + a * 1.142, 0.161], [0.572, 0.221, 0.321], "pave")


def seat(s, p, back=True):
    x, y, z = p
    m = "dark" if back else "cypress"
    for a in [-1, 1]:
        for b in [-1, 1]:
            u = x + a * 0.217
            t = y + b * 0.192
            h = 0.854 if back and b > 0 else 0.451
            s.block([u, t, z + h / 2], [0.062, 0.063, h], m, 0.009)
            s.block([u, t, z + 0.033], [0.071, 0.071, 0.066], "forge", 0.007)
        s.block([x + a * 0.211, y, z + 0.351], [0.044, 0.341, 0.081], "oak", 0.009)
        s.block([x, y + a * 0.19, z + 0.361], [0.397, 0.059, 0.076], "oak", 0.008)
        s.beam(
            [x + a * 0.211, y - 0.184, z + 0.175],
            [x + a * 0.211, y + 0.184, z + 0.175],
            0.032,
            0.049,
            "oak",
        )
    for i in range(13):
        s.block(
            [x + (i - 6) * 0.028, y, z + 0.431],
            [0.027, 0.419, 0.047],
            "board" if i % 2 else "oak",
            0.004,
        )
    if back:
        for j in range(7):
            s.block([x + (j - 3) * 0.052, y + 0.192, z + 0.603], [0.026, 0.027, 0.342], "oak", 0.006)
        s.block([x, y + 0.191, z + 0.786], [0.484, 0.056, 0.137], m, 0.011)
        s.block([x, y + 0.158, z + 0.784], [0.36, 0.019, 0.057], "cypress", 0.005)
        for a in [-1, 1]:
            s.oval([x + a * 0.219, y + 0.193, z + 0.871], [0.046, 0.043, 0.038], "oak")
            s.block([x + a * 0.219, y - 0.144, z + 0.517], [0.046, 0.046, 0.236], "oak")
            s.block([x + a * 0.217, y + 0.015, z + 0.645], [0.068, 0.46, 0.059], "dark")
            s.rod(
                [x + a * 0.216, y - 0.228, z + 0.351],
                [x + a * 0.216, y - 0.238, z + 0.351],
                0.014,
                "forge",
                9,
            )


def bema(s):
    s.node = "Bema.Steps"
    x = CHAIR[0]
    for j in range(3):
        w, d = 4.572 - j * 0.694, 3.61 - j * 0.373
        z = 0.158 * (j + 1)
        s.block([x, -0.269 - d * 0.5, z - 0.092], [w + 0.038, d + 0.058, 0.199], "rock", 0.022)
        for i in range(3):
            s.dress(
                [x + (i - 1) * w / 3, -0.269 - d * 0.5, z],
                w / 3 - 0.007,
                d - 0.008,
                0.081,
                X,
                Y,
                False,
                "chalk" if j == 2 else "pave",
            )
        s.block([x, -0.269 - d - 0.019, z - 0.046], [w + 0.063, 0.08, 0.091], "honey", 0.014)
    s.node = "Bema.Chair"
    seat(s, CHAIR)


def table(s):
    s.node = "Chamber.Table"
    x, y, z = -1.573, 3.186, LEVEL + 0.769
    for j in range(5):
        s.block(
            [x, y + (j - 2) * 0.163, z - 0.032],
            [1.687, 0.161, 0.064],
            "board" if j != 1 else "oak",
            0.01,
        )
    for a in [-1, 1]:
        for b in [-1, 1]:
            u, v = x + a * 0.685, y + b * 0.285
            s.block([u, v, z - 0.416], [0.088, 0.089, 0.711], "oak")
            s.rod([u, v + b * 0.046, z - 0.154], [u, v + b * 0.051, z - 0.154], 0.019, "dark")
        s.block([x + a * 0.686, y, z - 0.138], [0.078, 0.516, 0.132], "cypress")
        s.block([x, y + a * 0.281, z - 0.151], [1.313, 0.072, 0.146], "oak")
        s.block([x + a * 0.685, y, LEVEL + 0.19], [0.068, 0.491, 0.077], "cypress")
    s.block([x, y, LEVEL + 0.187], [1.31, 0.072, 0.079], "oak")
    s.node = "Chamber.Stool"
    seat(s, [x + 0.211, y + 0.893, LEVEL], False)
    s.node = "Chamber.Jug"
    o = V([x + 0.473, y - 0.092, z])
    s.spin(
        o,
        Z,
        [
            (0, 0.072),
            (0.019, 0.076),
            (0.046, 0.099),
            (0.093, 0.116),
            (0.157, 0.123),
            (0.21, 0.107),
            (0.246, 0.072),
            (0.286, 0.047),
            (0.362, 0.044),
            (0.376, 0.056),
            (0.39, 0.053),
            (0.391, 0.043),
            (0.371, 0.036),
            (0.279, 0.039),
            (0.218, 0.091),
            (0.132, 0.104),
            (0.016, 0.042),
            (0.016, 0),
        ],
        "clay",
        37,
    )
    for h, r in [(0.162, 0.121), (0.177, 0.119), (0.284, 0.046), (0.354, 0.044)]:
        s.ring(o + h * Z, Z, r, 0.003, "sienna")
    a = np.linspace(0, pi, 29)
    s.line(
        o
        + np.stack(
            [
                0.074 + 0.094 * np.sin(a) - 0.032 * np.cos(a),
                0.021 * np.sin(a),
                0.276 + 0.068 * np.cos(a),
            ],
            1,
        ),
        0.016,
        "clay",
        11,
    )
    s.node = "Chamber.Basin"
    p = V([x - 0.151, y + 0.028, z])
    s.spin(
        p,
        Z,
        [
            (0, 0.108),
            (0.017, 0.115),
            (0.021, 0.163),
            (0.057, 0.206),
            (0.083, 0.231),
            (0.121, 0.243),
            (0.144, 0.238),
            (0.148, 0.217),
            (0.112, 0.214),
            (0.069, 0.172),
            (0.042, 0.134),
            (0.034, 0),
        ],
        "chalk",
        56,
    )
    s.ring(p + 0.131 * Z, Z, 0.24, 0.006, "honey", 48, 9)
    s.rod(p + 0.094 * Z, p + 0.101 * Z, 0.205, "water", 48)


def make(seed=111):
    s = Yard(seed)
    for f in [floor, front, chamber, gate, passage, bema, table]:
        f(s)
    for a in (-1, 1):
        panel(s, a)
    surroundings(s)
    finishing(s)
    return s


def apron(s):
    # One dressed monolith, rounded nose and transverse cuts depressed into the top.
    x = np.linspace(-2.575, 2.575, 163)
    d = np.exp(-(((x + 0.13) / 0.913) ** 2))
    slices = []
    for y, z in [(-0.764, -0.036), (-0.79, 0.115), (-0.789, 0.133), (-0.779, 0.144), (-0.739, 0.148)]:
        slices.append((y, z))
    for j in range(7):
        mid = -0.625 + j * 0.056
        for dy, z in [(-0.018, 0.148), (-0.006, 0.148), (0, 0.144), (0.006, 0.148), (0.021, 0.148)]:
            slices.append((mid + dy, z))
    slices.extend(
        [
            (-0.159, 0.148),
            (0.073, 0.148),
            (0.377, 0.148),
            (0.781, 0.148),
            (0.787, 0.126),
            (0.787, -0.036),
        ]
    )
    rows = []
    for i, (y, z) in enumerate(slices):
        top = z > 0.12
        Z0 = z - 0.009 * d * (1 if top else 0) * max(0.1, 0.78 - y * 0.33)
        Y0 = y + d * 0.028 * (i <= 3)
        p = V([x, Y0 + s.v(-0.0017, 0.0017, len(x)), Z0 + s.v(-0.00084, 0.00084, len(x))]).T
        rows.append(p)
    s.panel(V(rows), "chalk")
    s.block([0, 0, 0.048], [5.135, 1.551, 0.162], "honey", 0.013)
    for sign in [-1, 1]:
        s.block([2.566 * sign, 0, 0.051], [0.029, 1.555, 0.173], "edge", 0.008)
        s.ring([sign * OPEN, AXIS, LEVEL], Z, 0.133, 0.017, "forge")


def surroundings(s):
    s.node = "Approach"
    s.block([0, -4, -0.578], [80, 58, 0.773], "soil", 0)
    for a in (-1, 1):
        s.block([a * 7.431, 3.788, 2.402], [5.521, 7.443, 5.11], "honey")
        s.block([a * 7.431, 3.973, 5.018], [5.544, 7.265, 0.191], "mud")
        s.block([a * 9.98, 3.639, 5.213], [0.39, 7.385, 0.441], "rock")
        s.block([a * 10.148, -0.092, 2.071], [0.465, 0.61, 4.362], "honey")
        for j in range(5):
            y = -18.439 + 5.268 * j
            x = a * s.v(15.24, 16.822)
            h = s.v(1.866, 4.478)
            s.block([x, y, h * 0.5 - 0.182], [4.859, 5.007, h], "rock")
            s.block([x, y, h - 0.184], [5.033, 5.192, 0.193], "mud")
            for sign in (-1, 1):
                s.block([x + sign * 2.377, y, h + 0.067], [0.115, 5.16, 0.358], "edge")
                s.block([x, y + sign * 2.481, h + 0.067], [4.751, 0.123, 0.358], "edge")
            for i in range(6):
                s.rod(
                    [x - a * 2.569, y - 2.056 + i * 0.792, h - 0.477],
                    [x - a * 2.2, y - 2.056 + i * 0.792, h - 0.477],
                    0.083,
                    "dark",
                )
        s.block([a * 7.234, -20.107, 0.412], [8.231, 0.539, 1.188], "rock")
        s.flagstones(min(a * 10.782, a * 12.861), max(a * 10.782, a * 12.861), -22, 6.492, -0.117, 24)
    s.flagstones(-2.467, 2.467, -29, -16.38, -0.061, 12)
    for j in range(11):
        y = 7.044
        s.block([1.846 * (j - 5), y, 5.333], [1.84, 0.377, 0.783], "rock")
    s.node = "Scree"
    for k in range(96):
        x, y = (
            [-9.834, s.v(-14.73, -0.446)]
            if k % 3 == 0
            else [s.v(-9.797, 9.757), -14.878]
            if k % 3 == 1
            else [s.v(4.131, 9.886), -0.307]
        )
        if abs(x) < 2.296:
            continue
        for i in range(s.rng.integers(2, 7)):
            u, v = x + s.v(-0.162, 0.173), y + s.v(-0.154, 0.159)
            r = s.v(0.007, 0.042)
            s.oval(
                [u, v, 0.001],
                [r, 0.724 * r, 0.541 * r],
                s.rng.choice(["edge", "mud", "silt"]),
                rz(s.v(0, 6)),
                6,
                3,
                0.67,
            )
        if k % 5 == 0:
            for j in range(s.rng.integers(7, 16)):
                a = s.v(0, 6.28)
                w = V([cos(a), sin(a), 0])
                n = V([sin(a), -cos(a), 0])
                p = V([x, y, 0]) + w * s.v(0, 0.069)
                length = s.v(0.049, 0.254)
                head = p + (w * 0.561 + Z) * length
                s.rod(p, head, 0.0025, "olive", 4)
                for t in (0.26, 0.57, 0.83):
                    root = p + t * (head - p)
                    tip = root + w * 0.063 + n * 0.027 + Z * s.v(-0.012, 0.045)
                    s.quad(
                        root,
                        (root + tip) * 0.5 + n * 0.017 + 0.01 * Z,
                        tip,
                        (root + tip) * 0.5 - n * 0.017,
                        "leaf" if t > 0.5 else "olive",
                    )


def finishing(s):
    # A shallow weather-stop and the rebates behind it at the inner edge.
    s.node = "Threshold"
    for j in range(2):
        s.block(
            [0, 0.686 + j * 0.055, LEVEL - 0.0013],
            [3.064, 0.021, 0.005],
            "silt" if j == 1 else "edge",
            0.001,
        )
    s.node = "Chamber.Table"
    for j in [-1, 1]:
        for a in [-1, 1]:
            s.rod(
                [-1.573 + a * 0.655, 3.186 + j * 0.31, 0.781],
                [-1.573 + a * 0.655, 3.186 + j * 0.329, 0.781],
                0.016,
                "handle",
                12,
            )
    # Chips under the wall and along the channel; nesting smaller grains around each spall.
    s.node = "Grit"
    for j in range(52):
        x = s.v(-7.9, 8.7)
        y = -s.v(0.185, 0.376)
        if j % 2:
            x = -7.46 + s.rng.choice([-1, 1]) * s.v(0.095, 0.171)
            y = s.v(-14.79, -0.2)
        elif -7.65 < x < 2.66:
            continue
        for k in range(s.rng.integers(6, 19)):
            d = s.v(0.002, 0.018)
            s.oval(
                [x + s.v(-0.052, 0.047), y + s.v(-0.109, 0.136), 0.001],
                [d, d * 0.773, d * 0.691],
                s.rng.choice(["silt", "mud", "pave", "edge"]),
                rz(s.v(0, 6)),
                6,
                3,
                0.717,
            )
    s.node = "OuterGate"
    for a in (-1, 1):
        s.block([a * 1.695, -16.291, 1.669], [0.262, 1.454, 3.285], "oak")
        for h in [0.191, 1.481, 3.035]:
            s.block([a * 1.695, -16.322, h], [0.284, 1.472, 0.116], "iron")
    s.node = "Boundary"
    for a in (-1, 1):
        s.block([a * 9.981, -0.118, 2.057], [0.28, 0.313, 4.172], "edge", 0.017)
