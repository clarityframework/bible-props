"""Painted plaster over sun-dried blocks. Bronze and wood fittings."""

from objects import *

MUD = (0.951, 0.817, 0.678)


def earth():
    box(
        "Ground",
        (0, 0, -0.173),
        (57, 57, 0.346),
        "Stucco",
        (0.79, 0.657, 0.473),
        0.002,
        wear=0,
    )


def wall(n, x1, x2, y, h, d=0.46, z=0, side=False, bare=False):
    def place(a, b, c, u, v, w, m, t, bvl=0.008):
        box(
            n,
            (b, a, c) if side else (a, b, c),
            (v, u, w) if side else (u, v, w),
            m,
            t,
            bvl,
            wear=0.22,
        )

    x = (x1 + x2) * 0.5
    place(
        x,
        y,
        (h + z) / 2,
        x2 - x1,
        d,
        h - z,
        "Brick" if bare else "Stucco",
        MUD if bare else (0.916, 0.908, 0.85),
    )
    if h - z > 0.6:
        if not bare:
            for offset, width, c in [
                (0.136, 0.226, RED),
                (0.286, 0.036, DARK),
                (0.349, 0.044, BLUE),
            ]:
                place(x, y, z + offset, x2 - x1 + 0.001, d + 0.028, width, "Stucco", c)
        place(
            x,
            y,
            h - 0.094,
            x2 - x1 + 0.025,
            d + 0.081,
            0.179,
            "Brick" if bare else "Lime",
            0.83,
        )


def entry(n, x, y, w, h, angle, cell=False):
    for a in [-1, 1]:
        box(
            n,
            (x + a * 0.663, y, 1.086),
            (0.224, 0.539, 2.172),
            "Timber" if cell else "Lime",
            0.787,
        )
    box(n, (x, y, 2.267), (1.632, 0.612, 0.202), "Timber" if cell else "Lime", 0.825)
    for x1, x2 in [(x - w * 0.5, x - 0.773), (x + 0.773, x + w * 0.5)]:
        wall(n, x1, x2, y, h, bare=cell)
    wall(n, x - 0.773, x + 0.773, y, h, z=2.369, bare=cell)
    door(n + "Leaf", [x - 0.49, y - 0.283, 0.026], angle, cell)


def beam(n, x, y, l, z):
    box(n, (x, y, z + 0.127), (l, 0.318, 0.254), c=0.654)
    for i, t in enumerate((RED, CREAM, BLUE)):
        box(n, (x, y - 0.167, z + 0.055 + 0.066 * i), (l, 0.02, 0.041), "Stucco", t)


def canopy(n, x, y, w, d, z):
    for i in np.arange(x - w * 0.5 + 0.158, x + w * 0.5, 0.536):
        box(n, (i, y, z + 0.113), (0.169, d, 0.226), c=R(0.587, 0.897))
    box(n, (x, y, z + 0.304), (w + 0.197, d + 0.131, 0.158), "Brick", 0.909)


def reed_column(n, x, y, h, royal=False, z=0):
    w = 0.243 if royal else 0.172
    disk(n, [x, y, z], w * 1.8, 0.147, "Lime", 0.927, 32)
    lathe(
        n,
        "Stucco",
        [x, y, z],
        [
            (1.14 * w, 0.147),
            (1.19 * w, 0.173),
            (1.06 * w, 0.206),
            (w, 0.324),
            (0.831 * w, h - 0.56),
            (0.869 * w, h - 0.441),
        ],
        0.926,
        48,
    )
    # Segmented stalks terminating in a closed bud.
    col = BLUE if royal else GREEN
    for j in range(8):
        t = j * tau / 8
        pole(
            n,
            "Stucco",
            [x + w * 0.795 * cos(t), y + w * 0.795 * sin(t), z + 0.247],
            [x + 0.655 * w * cos(t), y + 0.655 * w * sin(t), z + h - 0.341],
            w * 0.264,
            col if royal else 0.927,
            10,
            0.218 * w,
        )
    for zz, t in [
        (0.195, RED),
        (0.281, BLUE),
        (0.336, OCHRE),
        (h - 0.934, col),
        (h - 0.861, RED),
        (h - 0.773, BLUE),
        (h - 0.688, OCHRE),
        (h - 0.606, DARK),
        (h - 0.523, col),
    ]:
        disk(
            n,
            (x, y, z + zz),
            w * (1.181 if zz < 0.5 else 0.971),
            0.068,
            "Stucco",
            t,
            36,
        )
    lathe(
        n,
        "Stucco",
        [x, y, z],
        [
            (w * 0.946, h - 0.496),
            (w * 1.174, h - 0.418),
            (w * 1.231, h - 0.297),
            (w * 0.997, h - 0.138),
            (w * 0.794, h - 0.11),
        ],
        col,
        48,
        flute=0.064,
    )
    for i in range(12):
        a = tau * i / 12
        pole(
            n,
            "Stucco",
            [x + w * 1.21 * cos(a), y + w * 1.21 * sin(a), z + h - 0.353],
            [x + w * 0.987 * cos(a), y + w * 0.987 * sin(a), z + h - 0.112],
            0.026,
            OCHRE,
            6,
            0.0011,
        )
    box(n, (x, y, z + h - 0.063), (w * 2.463, w * 2.463, 0.126), "Lime", 0.918)


def palm(n, x, y, h):
    for i in range(13):
        z = h * i / 13
        lathe(
            n,
            "Timber",
            [x, y, z],
            [(0.159, 0), (0.219, 0.039), (0.177, h / 13 + 0.019)],
            R(0.649, 0.858),
            10,
            rough=0.031,
        )
    for j in range(13):
        a = 2.396 * j
        v = V([cos(a), sin(a), 0])
        b = V([-sin(a), cos(a), 0])
        L = R(1.18, 2.447)

        def point(t):
            return (
                V([x, y, h])
                + v * t * L
                + V([0, 0, 1]) * (2.3 * t - L * 0.497 * t * t * 2.01)
            )

        tube(n, "Timber", [point(t) for t in np.linspace(0, 1, 19)], 0.012, 0.836, 5)
        for s in [-1, 1]:
            for t in np.linspace(0.1, 1, 26):
                p = point(t)
                tip = (
                    p
                    + v * 0.22
                    + s * b * (0.091 + 0.251 * sin(t * pi))
                    + [0, 0, R(-0.207, 0.069)]
                )
                add(
                    n,
                    "Leaf",
                    [p, point(t + 0.028), tip],
                    [[0, 1, 2]],
                    [[0, 0], [0, 0.04], [0.28, 0.18]],
                    V([0.214, 0.474, 0.086]) * R(0.594, 1.227),
                )


def marks(n, x, y, z, key, s=0.52):
    # Stand-alone lexemes with hand constructed sign paths.
    p = V([x, y, z])

    def point(a, b):
        return p + [s * a, 0, s * b]

    def line(pts, col=BLUE, w=0.034):
        tube(n, "Stucco", [point(a, b) for a, b in pts], s * w, col, 9)

    if key == "house":
        line(
            [
                (-0.144, -0.181),
                (-0.427, -0.181),
                (-0.427, 0.289),
                (0.427, 0.289),
                (0.427, -0.181),
                (0.091, -0.181),
            ],
            w=0.046,
        )
        line([(-0.01, -0.292), (-0.01, -0.524)], DARK, 0.044)
    if key == "life":
        line(
            [
                (0.197 * sin(a) * (0.63 - 0.33 * cos(a)), 0.141 + 0.241 * (1 - cos(a)))
                for a in np.linspace(0, tau, 39)
            ],
            BLUE,
            0.047,
        )
        line([(-0.274, 0.141), (0.274, 0.141)], w=0.049)
        line([(0, 0.141), (0, -0.559)], w=0.052)
    if key == "sun":
        loop(n, point(0, 0.178), 0.296 * s, 0.04 * s, "Stucco", RED, (0, 1, 0))
        ell(n, point(0, 0.178), [0.052 * s, 0.048 * s, 0.052 * s], "Stucco", RED)
        line([(0, -0.219), (0, -0.496)], DARK, 0.044)


def loom(x, y):
    # Horizontal ground loom. Pegs and beams raised on compact supports.
    for s in (-1, 1):
        for b in (-1, 1):
            pole(
                "Pegs",
                "Timber",
                (x + s * 0.658, y + 1.181 * b, 0),
                (x + s * 0.658, y + 1.181 * b, 0.344),
                0.038,
            )
            for t in range(3):
                loop(
                    "Pegs",
                    [x + s * 0.658, y + 1.181 * b, 0.151 + 0.021 * t],
                    0.047,
                    0.009,
                )
        pole(
            "EndBeam",
            "Timber",
            [x - 0.816, y + s * 1.12, 0.191],
            [x + 0.816, y + s * 1.12, 0.191],
            0.043,
        )
        pole(
            "Support",
            "Timber",
            [x + s * 0.61, y + 0.115, 0.421],
            [x + s * 0.61, y + 0.358, 0],
            0.027,
        )
        pole(
            "Support",
            "Timber",
            [x + s * 0.61, y + 0.115, 0.421],
            [x + s * 0.61, y - 0.141, 0],
            0.027,
        )
    for j in range(97):
        px = x - 0.548 + j * 0.0114
        tube(
            "Warp",
            "Reed",
            [
                [px, y - 0.326, 0.226],
                [px, y + 0.039, 0.223],
                [px, y + 0.136, 0.289 + 0.096 * (j % 2)],
                [px, y + 0.619, 0.252],
                [px, y + 1.123, 0.227],
            ],
            0.0034,
            CREAM if j % 8 else RED,
            4,
        )
    for t, z in [(0.131, 0.418), (0.617, 0.227), (-0.219, 0.261)]:
        pole("Shed", "Reed", [x - 0.74, y + t, z], [x + 0.74, y + t, z], 0.018)
    box("Panel", (x, y - 0.678, 0.207), (1.114, 0.906, 0.024), "Wool", CREAM, 0.006)
    for c in (-1, 1):
        for j in range(4):
            box(
                "Panel",
                (x + c * (0.403 + 0.033 * j), y - 0.678, 0.223),
                (0.028, 0.902, 0.005),
                "Wool",
                [RED, BLUE, CREAM, DARK][j],
            )
    for j in range(55):
        a = x - 0.534 + j * 0.0196
        tube(
            "Thread",
            "Reed",
            [[a, y - 0.234, 0.224], [a, y - 0.291, 0.225], [a, y - 0.316, 0.224]],
            0.004,
            0.758,
            4,
        )
    pole(
        "Beater",
        "Reed",
        (x - 0.51, y - 0.604, 0.24),
        (x + 0.203, y - 0.285, 0.24),
        0.012,
    )
    for j in range(4):
        ell(
            "Flax",
            (x + 0.968, y + 0.219 * j, 0.093),
            (0.139, 0.082, 0.092),
            "Wool",
            R(0.73, 1),
        )
    pad("Weaver", x, y - 1.67, 0.002, 1.148, 0.549, BLUE)


def estate():
    earth()
    # A walled open court, a shaded hall at the back, work room on the right.
    wall("Rear", 0.068, 5.4, 5.28, 3.711)
    wall("Joint", -0.124, 0.315, 5.132, 3.711)
    wall("Rear", -5.36, -4.323, 5.0, 3.711)
    for x in [-4.572, 0.116]:
        wall("RearAnnex", 5.0, 8.215, x, 3.43, 0.416, side=True)
    wall("RearAnnex", -4.594, 0.107, 8.215, 3.43)
    canopy("StoreRoof", -2.134, 6.62, 4.984, 3.559, 3.414)
    for i in range(3):
        sack("RearStore" + str(i), [-2.792 + i * 0.64, 7.531, 0], tied=True)
    for a in [-1, 1]:
        wall("Sides", -4.612, 5.28, a * 5.252, 3.709, 0.417, side=True, bare=True)
    wall("Entry", -5.42, 5.42, -4.767, 1.314, bare=True)
    for x in [-4.667, -2.482, 0.0, 2.482, 4.667]:
        reed_column("PalmHall", x, 1.735, 3.221)
    beam("Lintel", 0, 1.735, 10.666, 3.221)
    canopy("Canopy", 0, 3.369, 10.719, 3.675, 3.475)
    entry("House", -2.124, 5.0, 4.401, 3.711, 81)
    # Recess behind the door.
    pad("Carpet", -0.211, 3.337, 0.001, 2.221, 1.866, BLUE)
    for j in range(3):
        vase("Pottery", [-4.39, 2.527 + 0.722 * j, 0], 0.527 + 0.146 * j)
    trestle("Sideboard", 2.038, 4.041, 0, 1.574, 0.56, 0.638)
    for a in (-0.432, 0.187):
        vase("LinenVessel", [2.037 + a, 4.062, 0.638], 0.426, BLUE)
    marks("HouseWord", 0.969, 5.03, 1.89, "house", 0.632)
    for a in [-1, 1]:
        box(
            "PlaqueEdge",
            (0.969, 5.042, 1.811 + a * 0.498),
            (0.944, 0.024, 0.036),
            "Stucco",
            RED,
        )
    for a, b in [(-4.404, -3.794), (-2.772, 1.403)]:
        wall("Workshop", a, b, 2.027, 1.154, d=0.261, side=True, bare=True)
    wall("WorkshopBack", 1.919, 5.139, 1.39, 2.71, 0.276, bare=True)
    wall("WorkshopFront", 2.038, 5.142, -4.227, 2.71, 0.271, bare=True)
    for y in (-3.922, 1.014):
        pole("Porch", "Timber", (2.129, y, 1.143), (2.129, y, 2.712), 0.063, 0.769)
    canopy("Awning", 3.658, -1.427, 3.284, 5.713, 2.739)
    loom(3.434, -1.018)
    for x, y in [(-3.711, -2.108), (-3.559, 0.354)]:
        box("Planter", (x, y, 0.119), (1.382, 1.324, 0.238), "Brick")
        box("Soil", (x, y, 0.187), (1.209, 1.21, 0.144), "Road", 0.369)
        palm("Garden", x, y, 3.941)
    for x in np.arange(-1.616, 1.621, 0.528):
        for y in [-2.966, -2.408, -1.852, -1.296]:
            box("Paving", (x, y, 0.01), (0.521, 0.551, 0.029), "Lime", 0.828, 0.007)


def prison():
    earth()
    # A narrow upper slit throws light onto the reed mat and restraints.
    wall("Rear", -3.34, 3.34, 4.776, 3.563, bare=True)
    for x in [-3.247, 3.247]:
        wall("Corridor", 3.119, 4.781, x, 3.563, 0.382, side=True, bare=True)
    wall("South", -3.34, 3.34, -3.219, 3.563, bare=True)

    entry("Cell", 1.091, 2.647, 3.748, 3.563, 0, True)
    wall("Wall", -3.062, -0.783, 2.647, 3.563, bare=True)
    # Actual opening on the west, with a few heavy round timbers.

    wall("Sides", -3.386, 3.119, 3.247, 3.563, 0.382, side=True, bare=True)
    for a, b, z, h in [
        (-3.386, -0.56, 0, 3.563),
        (0.817, 3.119, 0, 3.563),
        (-0.56, 0.817, 0, 2.096),
        (-0.56, 0.817, 2.917, 3.563),
    ]:
        wall("Sides", a, b, -3.247, h, 0.382, z=z, side=True, bare=True)
    for y in [-0.378, -0.059, 0.291, 0.592]:
        pole("Bars", "Timber", [-3.23, y, 2.012], [-3.23, y, 2.973], 0.051, 0.461)
    canopy("Ceiling", 0, 0, 6.697, 6.672, 3.334)
    box("LockBar", (1.123, 2.237, 0.824), (1.661, 0.152, 0.146), c=0.426)
    for x in [0.39, 1.78]:
        tube(
            "Knot",
            "Reed",
            [
                [x, 2.351, 0.727],
                [x, 2.132, 0.738],
                [x, 2.117, 0.899],
                [x, 2.331, 0.935],
            ],
            0.023,
            0.57,
        )
    pad("RushMat", -1.977, 0.712, 0.002, 1.241, 2.317, 0.428)
    for j in range(81):
        x = -2.562 + j * 0.0145
        pole(
            "Mat",
            "Reed",
            (x, -0.467, 0.026),
            (x, 1.838, 0.026),
            0.009,
            R(0.441, 0.923),
            5,
        )
    for i in range(124):
        x = R(-2.62, -1.56)
        y = R(-0.318, 1.718)
        pole(
            "Straw",
            "Reed",
            [x, y, 0.045],
            [x + R(-0.197, 0.28), y + R(-0.171, 0.316), R(0.052, 0.111)],
            0.0037,
            OCHRE,
            4,
        )
    for i in [-1, 1]:
        box(
            "Stocks",
            (-0.619, -0.127, 0.103 + i * 0.041),
            (0.944, 0.212, 0.084),
            c=0.483,
        )
    for x in [-0.811, -0.446]:
        loop("Shackle", [x, -0.127, 0.128], 0.083, 0.016, "Reed", 0.556, [0, 1, 0])
        for j in [-1, 1]:
            pole(
                "Shackle",
                "Timber",
                [x + j * 0.081, -0.135, 0.148],
                [x + j * 0.081, -0.135, 0.236],
                0.017,
                0.651,
            )
    vase("Jar", [-1.027, 1.929, 0], 0.451)
    lathe(
        "Bowl",
        "Terracotta",
        [-0.734, 1.527, 0],
        [
            (0.001, 0),
            (0.092, 0),
            (0.152, 0.093),
            (0.137, 0.101),
            (0.067, 0.021),
            (0.001, 0.019),
        ],
        RED,
    )
    for j in range(7):
        loop("Hemp", [-1.617, -0.939, 0.016 + 0.018 * j], 0.186, 0.0135, "Reed", 0.646)
    tube(
        "Hemp",
        "Reed",
        [
            [-1.49, -0.782, 0.014],
            [-1.289, -0.706, 0.014],
            [-0.611, -0.416, 0.013],
            [-0.438, -0.218, 0.159],
        ],
        0.013,
        0.685,
    )


def palace():
    earth()
    wall("North", -6.812, 6.812, 7.341, 6.189, 0.726)
    for x in [-6.532, 6.532]:
        for a, b in [(-6.483, -2.23), (-0.491, 1.468), (3.276, 7.131)]:
            wall("Piers", a, b, x, 6.164, 0.668, side=True)
        wall("Breastwork", -6.483, 7.138, x, 2.413, 0.604, side=True)
        wall("UpperWall", -6.483, 7.138, x, 6.164, 0.694, 4.497, True)
    for x in (-4.84, -2.429, 2.429, 4.84):
        for y in (-4.214, -1.357, 1.514, 4.318):
            reed_column("Bundled", x, y, 5.546, True)
        box("Beams", (x, 0.218, 5.692), (0.411, 13.786, 0.293), c=0.672)
    canopy("Roof", 0, 0.341, 13.13, 13.514, 5.839)
    for i in range(4):
        box(
            "Dais",
            (0, 4.27 + 0.183 * i, 0.065 + 0.132 * i),
            (3.624 - 0.11 * i, 3.396 - 0.359 * i, 0.132),
            "Lime",
            0.783,
            0.027,
        )
    pad("Centre", 0, -1.773, 0.003, 2.91, 8.138, RED)
    pad("SeatMat", 0, 4.391, 0.529, 2.831, 1.136, BLUE)
    trestle("Throne", 0, 4.51, 0.548, 0.917, 0.666, 0.516)
    box("Throne", (0, 4.787, 1.416), (0.922, 0.103, 0.936), c=0.697)
    box("Throne", (0, 4.71, 1.486), (0.728, 0.051, 0.586), "Wool", BLUE)
    for sign in [-1, 1]:
        for y in [4.216, 4.788]:
            pole(
                "Throne",
                "Timber",
                [sign * 0.419, y, 1.021],
                [sign * 0.419, y, 1.357],
                0.042,
                0.554,
            )
            loop("GoldBands", [sign * 0.419, y, 1.29], 0.043, 0.011, "Gold", GOLD)
        box("Arms", (sign * 0.419, 4.486, 1.368), (0.081, 0.638, 0.061), "Gold", GOLD)
    for s in (-1, 1):
        x = s * 0.386
        for z in [0.605, 0.948]:
            box("GoldBands", (x, 4.245, z), (0.097, 0.102, 0.04), "Gold", GOLD, 0.004)
        ell("Paw", (x, 4.198, 0.595), (0.061, 0.086, 0.051), "Timber", 0.526)
        for i in range(-1, 2):
            ell(
                "Paw",
                (x + i * 0.036, 4.129, 0.578),
                (0.021, 0.038, 0.032),
                "Gold",
                GOLD,
            )
    for i in range(-6, 7):
        x = i * 0.053
        box(
            "Slats",
            (x, 4.681, 1.479),
            (0.034, 0.019, 0.516),
            "Stucco",
            TURQ if i % 2 else BLUE,
            0.003,
        )
    for s in (-1, 1):
        box(
            "SeatBorder",
            (0, 4.664, 1.48 + 0.261 * s),
            (0.721, 0.034, 0.035),
            "Gold",
            GOLD,
        )
    box("Cushion", (0, 4.436, 1.093), (0.733, 0.489, 0.058), "Wool", RED, 0.022)
    box("Edge", (0, 4.741, 1.902), (0.951, 0.095, 0.046), "Gold", GOLD)
    for sign in [-1, 1]:
        for x in [1.672, 4.412]:
            box(
                "Outer", (sign * x, 6.963, 3.049), (0.629, 0.058, 4.877), "Stucco", BLUE
            )
            for j in range(5):
                box(
                    "Bands",
                    (sign * x, 6.924, 1.139 + j * 0.941),
                    (0.593, 0.029, 0.105),
                    "Stucco",
                    OCHRE,
                )
    for x, key in [(-0.816, "life"), (0.812, "sun")]:
        marks("Reading_" + key, x, 6.949, 3.219, key, 0.958)
    for i, t in enumerate((DARK, RED, BLUE, OCHRE)):
        box(
            "Frieze", (0, 6.925, 4.577 + 0.138 * i), (12.347, 0.134, 0.123), "Stucco", t
        )
    for x in [-3.612, 3.612]:
        vase("Amphora", [x, 3.849, 0], 1.438, BLUE)
        pad("Gifts", x, 0.027, 0, 1.413, 1.772, OCHRE)
        for i in [-1, 0, 1]:
            vase("Flask", [x + i * 0.379, 0.137 + i * 0.256, 0.022], 0.543 + 0.137 * i)
    trestle("Tribute", 1.291, 4.19, 0.531, 0.647, 0.523, 0.597)
    cup("SilverCup", [1.255, 4.073, 1.128])
    seal("Signet", [1.386, 4.023, 1.128])
    box("Folio", (1.398, 4.272, 1.139), (0.232, 0.176, 0.022), "Wool", CREAM, 0.0013)
