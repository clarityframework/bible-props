"""Court and street on the first-century stone module. +Y points into the image."""

from cast import *

DYE = [0.352, 0.041, 0.026]
YARN = [0.678, 0.479, 0.271]
AZURE = [0.043, 0.137, 0.193]
IVORY = [0.784, 0.708, 0.561]
STONE = [0.813, 0.76, 0.664]


def masonry(n, x0, x1, y, h, style, z=0, row=0.414, depth=0.519):
    # The continuous backing starts behind the dressed faces.
    box(
        n,
        [(x0 + x1) / 2, y + 0.203, (z + h) / 2],
        [x1 - x0, 0.421, h - z],
        "Mortar",
        0.547,
        0.004,
        wear=0,
    )
    rows = max(1, round((h - z) / row))
    r = (h - z) / rows
    for j in range(rows):
        x = x0
        while x < x1 - 0.04:
            span = min(
                x1 - x, (0.6 if j % 2 else 1.125) if x == x0 else R(0.697, 1.377)
            )
            if x1 - x - span < 0.329:
                span = x1 - x
            ext = R(0.027, 0.076) if style > 1 else 0.04
            box(
                n,
                [x + span / 2, y - ext, r * (j + 0.5) + z],
                [span - 0.009, depth, r - 0.01],
                "Lime",
                V(STONE) * R(0.677, 1.066),
                0.021 if style > 1 else 0.009,
                wear=0.67,
            )
            x += span


def pavement(n, x0, x1, y0, y1, stride=0.56):
    box(
        n,
        [(x0 + x1) / 2, (y0 + y1) / 2, -0.132],
        [x1 - x0, y1 - y0, 0.168],
        "Mortar",
        0.574,
        0.003,
        wear=0,
    )
    y = y0
    while y < y1 - 0.062:
        w = min(R(0.88, 1.104) * stride, y1 - y)
        x = x0
        while x < x1 - 0.041:
            d = min(x1 - x, R(0.537, 1.162) * stride * 1.71)
            if x1 - x - d < 0.247:
                d = x1 - x
            box(
                n,
                [x + d / 2, y + w / 2, -0.041],
                [d - 0.009, w - 0.009, 0.082],
                "Paving",
                V(STONE) * R(0.645, 0.942),
                0.015,
                wear=0.88,
            )
            x += d
        y += w


def shaft(n, x, y, h, r, v):
    lathe(
        n,
        "Lime",
        [x, y, 0],
        [
            (1.38 * r, 0),
            (1.38 * r, 0.116),
            (r, 0.329),
            (0.846 * r, h - 0.493),
            (1.22 * r, h - 0.208),
        ],
        STONE,
        48,
        flute=0.023 if v > 1 else 0,
    )
    for rad, z, height in [
        (1.37, 0, 0.181),
        (1.166, 0.184, 0.084),
        (0.938, h - 0.557, 0.061),
        (1.335, h - 0.224, 0.161),
    ]:
        disk(n, [x, y, z], r * rad, height, "Lime", IVORY, 48)
    box(n, [x, y, h - 0.052], [2.872 * r, 2.87 * r, 0.104], "Lime", 0.819)
    if v >= 2:
        for z, a in [(0.265, 1.063), (h - 0.428, 1.003), (h - 0.233, 1.222)]:
            loop(n, [x, y, z], r * a, 0.018, "Lime", IVORY)
        for j in range(13):
            a = tau * j / 13
            x0 = x + r * 1.009 * cos(a)
            y0 = y + r * 1.009 * sin(a)
            ell(
                n,
                [x0, y0, h - 0.307],
                [0.144 * r, 0.255 * r, 0.096],
                "Lime",
                0.749,
                a,
                9,
            )


def court(v):
    with group("Plaza"):
        pavement("Plaza", -6.4, 9.6, -6.221, 1.913, 0.79)
        masonry("Rear", -6.51, 2.82, 1.671, 5.993, v, row=0.456)
        masonry("RearEast", 5.543, 9.51, 1.671, 5.993, v, row=0.456)
        masonry("Lintel", 2.82, 5.543, 1.671, 5.993, v, 3.597)
        box("Gate", [4.181, 1.82, 1.795], [2.751, 0.387, 3.59], c=0.589)
        for a in range(18):
            box(
                "Gate",
                [2.901 + a * 0.151, 1.581, 1.79],
                [0.144, 0.113, 3.569],
                c=R(0.46, 0.694),
            )
        for h in [0.421, 2.939]:
            box("Gate", [4.182, 1.502, h], [2.687, 0.066, 0.158], c=0.297)
        for x in [3.931, 4.466]:
            loop("Knocker", [x, 1.456, 1.185], 0.083, 0.018, "Bronze", 0.431, (0, 1, 0))
        for x in [-3.81, 2.302, 6.121]:
            shaft("Colonnade", x, 0.695, 4.83, 0.281, v)
        box("Header", [1.061, 0.703, 5.014], [12.31, 1.213, 0.368], "Lime", 0.92, 0.014)
        # Slatted overhang admits stripes of morning sun.
        for j in range(17):
            box(
                "Awning",
                [-4.427 + 0.635 * j, 0.947, 5.296],
                [0.17, 2.082, 0.227],
                c=0.647,
            )
    with group("Bema", [0, 0, 0]):
        for j in range(3):
            w, d = 4.572 - j * 0.694, 3.61 - j * 0.373
            z = (j + 1) * 0.158
            for u in [-1, 0, 1]:
                box(
                    "Steps",
                    [u * w / 3, 1.299 - d * 0.5, z - 0.079],
                    [w / 3 - 0.007, d, 0.158],
                    "Lime",
                    R(0.757, 0.905),
                    0.017,
                    wear=0.66,
                )
            if v > 1:
                box(
                    "Ledge",
                    [0, 1.282 - d, z - 0.044],
                    [w + 0.023, 0.059, 0.052],
                    "Lime",
                    0.837,
                    0.011,
                )
    with group("Seat", [0, 0, 0.474]):
        for i in (-1, 1):
            for j in (-1, 1):
                x = i * 0.217
                y = j * 0.192
                H = 0.854 if j > 0 else 0.656
                box("ChairFrame", [x, y, H / 2], [0.063, 0.067, H], c=0.296)
                box("Ferrule", [x, y, 0.036], [0.078, 0.081, 0.072], "Bronze", 0.412)
                if v >= 2:
                    for z in [0.113, 0.329, 0.492]:
                        box(
                            "Studs",
                            [x, y, z],
                            [0.068, 0.073, 0.016],
                            "Bronze",
                            (0.457, 0.266, 0.074),
                            0.003,
                        )
                    if j > 0:
                        ell(
                            "Finials",
                            [x, y, 0.88],
                            [0.052, 0.05, 0.054],
                            "Bronze",
                            (0.697, 0.436, 0.138),
                        )
            box("ChairFrame", [i * 0.217, 0, 0.645], [0.081, 0.481, 0.062], c=0.293)
            box("ChairFrame", [i * 0.217, 0, 0.346], [0.049, 0.411, 0.095], c=0.458)
            box("ChairFrame", [0, i * 0.192, 0.352], [0.401, 0.053, 0.081], c=0.471)
            box("ChairFrame", [i * 0.217, 0, 0.194], [0.041, 0.411, 0.046], c=0.54)
        for i in range(13):
            box(
                "ChairFrame",
                [(i - 6) * 0.028, 0, 0.431],
                [0.026, 0.421, 0.047],
                c=R(0.335, 0.603),
                b=0.004,
            )
        for i in range(7):
            box(
                "ChairFrame",
                [(i - 3) * 0.052, 0.192, 0.607],
                [0.027, 0.03, 0.327],
                c=0.309,
            )
        box("ChairFrame", [0, 0.195, 0.787], [0.48, 0.071, 0.134], c=0.36)
        if v >= 2:
            box("Inset", [0, 0.152, 0.786], [0.356, 0.019, 0.06], "Timber", 0.73)
            for x in [-0.151, 0, 0.151]:
                ell("Inset", [x, 0.136, 0.789], [0.017, 0.011, 0.017], "Bronze", GOLD)
    person(
        "Watch",
        [3.638 if v == 1 else 3.159 if v == 2 else 3.778, 0.177, 0],
        -44 if v == 1 else -77,
        1.768,
        IVORY,
        DYE,
        None,
        0.041,
        True,
        edition=v,
    )
    if v > 1:
        with group("BronzeBasin", [-1.066, -0.363, 0.474]):
            disk("Stand", [0, 0, 0], 0.168, 0.083, "Lime", 0.703)
            lathe(
                "Stand",
                "Lime",
                [0, 0, 0],
                [
                    (0.113, 0.072),
                    (0.072, 0.174),
                    (0.067, 0.489),
                    (0.128, 0.534),
                    (0.143, 0.561),
                    (0.002, 0.562),
                ],
                0.817,
            )
            lathe(
                "Basin",
                "Bronze",
                [0, 0, 0.56],
                [
                    (0.004, 0),
                    (0.097, 0),
                    (0.204, 0.079),
                    (0.242, 0.161),
                    (0.219, 0.167),
                    (0.199, 0.108),
                    (0.084, 0.024),
                    (0.004, 0.024),
                ],
                (0.489, 0.227, 0.077),
                41,
            )
            loop("Basin", [0, 0, 0.723], 0.237, 0.012, "Bronze", GOLD)
    if v >= 3:
        with group("Screen"):
            for i in range(6):
                x = -3.922 + i * 1.82
                box("Lattice", [x, -5.789, 2.313], [0.132, 0.142, 4.626], c=0.456)
            box("SunScreen", [1.049, -5.787, 4.511], [10.26, 0.304, 0.22], c=0.357)
        with group("Evidence", [0.88, 0.284, 0.474]):
            trestle("SideTable", 0, 0, 0, 0.76, 0.461, 0.495)
            for j in [-1, 0, 1]:
                pole(
                    "Roll",
                    "Stucco",
                    [-0.203, j * 0.078, 0.528],
                    [0.088, j * 0.078 + 0.034, 0.528],
                    0.033,
                    IVORY,
                    14,
                )
                loop(
                    "Thread",
                    [-0.061, j * 0.078 + 0.014, 0.528],
                    0.035,
                    0.004,
                    "Reed",
                    0.581,
                    [1, 0.08, 0],
                )
            vase("Wine", [0.238, 0.04, 0.495], 0.292, RED, False)


def street(v):
    with group("Street"):
        # Rotated to run along +X. Each channel is cut down into the pavers.
        box("Bed", [0, 0, -0.133], [28, 5.733, 0.172], "Road", 0.467, 0.002, wear=0)
        for j, (a, b) in enumerate(
            [
                (-2.8665, -1.61),
                (-1.61, -0.831),
                (-0.831, -0.628),
                (-0.628, 0.628),
                (0.628, 0.831),
                (0.831, 1.61),
                (1.61, 2.8665),
            ]
        ):
            x = -13.0
            while x < 13.0:
                d = R(0.621, 1.071)
                drop = 0.033 if j in [2, 4] else 0
                box(
                    "Street",
                    [x + d * 0.5, (a + b) * 0.5, -0.05 - drop],
                    [d - 0.012, b - a - 0.013, 0.1],
                    "Paving",
                    R(0.609, 0.851),
                    0.016,
                    wear=0.731,
                )
                x += d
        for j, x in enumerate((-11.0, -6.6, -2.2, 2.2, 6.6, 11.0)):
            h = R(3.677, 5.961)
            y = R(3.048, 3.173)
            for a, b in [(-2.2, -1.231), (0.029, 2.2)]:
                masonry("Home" + str(j), x + a, x + b, y, h, v)
            masonry("Upper" + str(j), x - 1.231, x + 0.029, y, h, v, 2.236)
            for l in range(9):
                if v < 3:
                    box(
                        "Doors",
                        [x - 1.165 + 0.142 * l, y - 0.098, 1.12],
                        [0.138, 0.117, 2.24],
                        c=R(0.324, 0.781),
                    )
                else:
                    box(
                        "Doors",
                        [x - 0.603 + 0.124 * (l - 4), y - 0.098, 1.096],
                        [0.121, 0.117, 2.154],
                        c=R(0.324, 0.781),
                    )
            for u in (-1, 1):
                box(
                    "Frame",
                    [x - 0.603 + u * 0.65, y - (0.257 if v >= 3 else 0.163), 1.122],
                    [0.169, 0.421, 2.244],
                    "Lime",
                    IVORY,
                )
            box(
                "Frame",
                [x - 0.603, y - 0.137, 2.292],
                [1.682, 0.587, 0.21],
                "Lime",
                0.968,
            )
            if v >= 2:
                for z in [0.364, 1.913]:
                    box(
                        "Ties", [x - 0.602, y - 0.198, z], [1.16, 0.095, 0.085], c=0.429
                    )
                loop(
                    "Ring",
                    [x - 0.201, y - 0.213, 1.138],
                    0.067,
                    0.011,
                    "Bronze",
                    0.607,
                    [0, 1, 0],
                )
                box(
                    "Step",
                    [x - 0.633, y - 0.526, 0.076],
                    [1.583, 0.626, 0.152],
                    "Lime",
                    0.82,
                )
                for i in [0, 1]:
                    vase(
                        "Jars",
                        [x + 0.855 + i * 0.512, y - 0.697, 0.0],
                        0.566 + i * 0.194,
                        RED if i else EARTH,
                    )
        if v >= 3:
            for j in [-1, 1]:
                box(
                    "TimberEave",
                    [j * 2.722, 2.167, 1.492],
                    [0.117, 0.12, 2.984],
                    c=0.473,
                )
            for i in range(24):
                x = i * 0.269 - 3.107
                box(
                    "Braid",
                    [x, 1.505, 3.091],
                    [0.166, 0.105, 0.221],
                    "Wool",
                    RED if i % 3 == 0 else YARN,
                    0.007,
                )
        if v > 1:
            for i in range(-4, 5):
                box(
                    "Sunshade",
                    [0.779 * i, 2.381, 2.972],
                    [0.105, 1.931, 0.132],
                    c=0.793,
                )
            box("Sunshade", [0, 2.056, 3.068], [6.6, 1.108, 0.08], "Wool", 0.517)
    with group("Window", [0, -3.034, 0 if v == 1 else -0.331]):
        for x in (-2.56, 2.56):
            box("Reveals", [x, 0, 2.593], [2.797, 0.554, 5.186], "Lime", 0.729, 0.023)
        box("LowWall", [0, 0, 0.932], [2.395, 0.539, 1.864], "Lime", 0.78, 0.023)
        box("Sill", [0, 0, 1.926], [2.468, 0.748, 0.134], "Lime", 0.673, 0.034)
        box("Beam", [0, 0, 3.861], [2.465, 0.537, 1.158], "Timber", 0.387)
        if v > 1:
            vase("WindowJug", [-0.846, 0.0, 1.993], 0.412, EARTH, False)
            box(
                "Shutter", [1.054, -0.342, 2.643], [0.25, 0.102, 1.381], c=0.357, a=0.52
            )
    for j, (x, y) in enumerate(
        [
            (-2.963, 0.134),
            (-1.641, 0.428),
            (-0.409, 0.076),
            (0.877, 0.218),
            (2.183, 0.174),
            (3.457, 0.318),
        ]
    ):
        guard = j in (0, 3, 5)
        person(
            "Line" + str(j),
            [x, y, 0],
            93 + 4 * (j % 3),
            [1.729, 1.65, 1.741, 1.743, 1.695, 1.758][j],
            CREAM if guard else [0.649, 0.514, 0.317],
            DYE if guard else [AZURE, YARN, IVORY, DARK][j % 4],
            None if guard or j == 2 else IVORY,
            (-1) ** j * 0.162,
            guard,
            edition=v,
        )
    if v > 1:
        for i, x in enumerate(
            (
                [-3.16, -1.776, 0.652, 2.611, 3.651]
                if v < 3
                else [-2.391, -1.431, 0.413, 1.511, 3.582]
            )
        ):
            person(
                "Edge" + str(i),
                [x, 1.527, 0],
                -15 + i * 5 if v < 3 else (-53 + i * 28),
                1.51 + 0.041 * i,
                YARN,
                [AZURE, DYE, DARK][i % 3],
                IVORY if i % 2 else EARTH,
                edition=v,
            )
