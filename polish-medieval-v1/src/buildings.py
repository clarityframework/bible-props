"""Selected bays and room reconstructions at the scale of the cast."""

from stone import *
from motion import SPEED


def candle(n, x, y, z, h=0.185, power=0.34):
    disk(n, [x, y, z], 0.073, 0.021, "Bronze", 0.617)
    disk(n, [x, y, z + 0.018], 0.019, h, "Stucco", CREAM)
    ell(n + "Flame", [x, y, z + h + 0.033], [0.008, 0.007, 0.024], "WickLight", CREAM)
    LAMPS.append(dict(part=n, xyz=[x, y, z + h + 0.064], power=power))


def altar(x, y, z, v):
    box("Plinth", [x, y, z + 0.443], [1.831, 0.749, 0.886], "Lime", 0.734, 0.017)
    box("Table", [x, y, z + 0.95], [2.14, 0.851, 0.13], "Chalk", 0.942, 0.015)
    box("Cross", [x, y, z + 1.784], [0.086, 0.068, 1.542], "Timber", 0.81)
    box("Cross", [x, y - 0.061, z + 2.104], [0.853, 0.08, 0.094], "Timber", 0.854)
    if v > 1:
        for i in [-1, 1]:
            for j in range(2):
                candle(
                    "Wax",
                    x + i * (0.583 + 0.211 * j),
                    y - 0.111,
                    z + 1.015,
                    0.22 + j * 0.113,
                    0.288,
                )
        box(
            "Cover",
            [x, y - 0.449, z + 0.804],
            [0.714, 0.028, 0.452],
            "Wool",
            RUST,
            0.004,
        )
        box(
            "Braid",
            [x, y - 0.468, z + 0.634],
            [0.714, 0.015, 0.02],
            "Wool",
            GOLD,
            0.003,
        )


def cloister(v):
    with group("Passage"):
        paving(0, 0, 3.416, 18, v, 0.819)
        ashlar("Outer", 0, -1.939, 0, 18, 4, 0.46, side=True, v=v)
        ashlar("End", 0, 9.253, 0, 4, 4, 0.521, v=v)
        for j in range(7):
            y = -9 + 3 * j
            for s in (-1, 1):
                pier("TwinShaft", 1.708 + s * 0.149, y, 0, 2.185, 0.118, v)
            box("Crown", [1.708, y, 2.181], [0.702, 0.441, 0.125], "Lime", 0.852)
            if j < 6:
                ring(
                    "Arcade",
                    y + 1.5,
                    1.708,
                    2.211,
                    1.311,
                    0.521,
                    0.197,
                    v,
                    True,
                    top=3.823,
                )
            box("Joist", [0, y, 3.688], [3.641, 0.161, 0.237], c=0.456)
        box("Ceiling", [0, 0, 3.912], [4.139, 18, 0.199], c=0.36)
        for j in range(6):
            box("Purlin", [-1.437 + 0.566 * j, 0, 3.799], [0.115, 18, 0.115], c=0.767)
        box("Door", [-0.588, 8.917, 1.229], [1.45, 0.156, 2.458], c=0.565)
        ring("EndArch", -0.588, 8.804, 1.831, 0.71, 0.194, 0.171, v)
        if v >= 3:
            box(
                "Skirting", [-1.672, 0, 0.164], [0.123, 18, 0.334], "Lime", 0.641, 0.017
            )
            for j in range(4):
                y = 2.81 * j - 1.453
                box(
                    "Pilaster",
                    [-1.568, y, 1.81],
                    [0.356, 0.419, 3.612],
                    "Lime",
                    0.687,
                    0.015,
                )
                box(
                    "Cap",
                    [-1.554, y, 3.024],
                    [0.439, 0.562, 0.157],
                    "Chalk",
                    0.842,
                    0.013,
                )
            for j in range(8):
                x = -1.18 + j * 0.167
                box(
                    "Planks",
                    [x, 8.802, 1.173],
                    [0.164, 0.105, 2.346],
                    c=R(0.507, 0.841),
                )
            for z in [0.47, 1.47]:
                box(
                    "Hinge",
                    [-0.591, 8.744, z],
                    [1.298, 0.032, 0.093],
                    "Bronze",
                    0.176,
                    0.004,
                )
            loop(
                "Pull", [-0.137, 8.701, 1.048], 0.083, 0.012, "Bronze", 0.43, [0, 1, 0]
            )
            pole(
                "Peg",
                "Bronze",
                [-0.137, 8.669, 1.131],
                [-0.137, 8.877, 1.131],
                0.021,
                0.231,
                9,
            )
            for j in range(6):
                y = -9 + 3 * j
                pole(
                    "Spar",
                    "Timber",
                    [-1.647, y, 2.481],
                    [-0.555, y, 3.718],
                    0.078,
                    0.591,
                    8,
                )
                pole(
                    "Spar",
                    "Timber",
                    [1.643, y, 2.481],
                    [0.561, y, 3.718],
                    0.078,
                    0.589,
                    8,
                )
    with group("Garden"):
        box("Soil", [7.708, 0, -0.219], [12, 18, 0.399], "Road", (0.162, 0.308, 0.131))
        ashlar("Far", 0, 12.48, 0, 19, 5.56, 0.657, side=True, v=v)
        for i in range(8):
            y = i * 2 - 7.5
            box("Recess", [12.112, y, 2.874], [0.19, 0.802, 2.14], "Timber", 0.098)
            if v >= 2:
                for j in range(16):
                    base = V([R(2.1, 5), y + R(-0.84, 0.84), -0.043])
                    for k in range(6):
                        a = k * 2.4
                        tip = base + V([0.162 * cos(a), 0.161 * sin(a), R(0.14, 0.51)])
                        w = V([-0.039 * sin(a), 0.039 * cos(a), 0])
                        q = (base + tip) * 0.5 + [0, 0, 0.074]
                        add(
                            "HerbLeaf",
                            "Leaf",
                            [base, q + w, tip, q - w],
                            [[0, 1, 2], [2, 3, 0]],
                            [[0, 0], [0.1, 0.2], [0, 0.4], [-0.1, 0.2]],
                            [0.057, 0.201, 0.044],
                        )
    person("Walker", [-0.203, -1.47, 0], 180, v, "torch", BLACK, -LEAD)
    if v > 1:
        with group("DoorLights"):
            for j in [-1, 1]:
                x = -0.264 + 1.186 * j
                box("Bracket", [x, 8.791, 1.371], [0.217, 0.535, 0.087], c=0.401)
                candle("EndWax", x, 8.604, 1.4145, 0.157, 0.485)


def nave(v):
    w = 3.86
    aisle = 7.145
    bay = 5.419
    L = 4 * bay
    with group("Stonework"):
        paving(0, L / 2, 14.29, L, v, 1.034)
        for sign in [-1, 1]:
            x = sign * w
            xx = sign * aisle
            for j in range(5):
                y = j * bay
                pier("Shaft", x, y, 0, 4.258, 0.474, v)
                if v > 1:
                    for a in [0, pi * 0.5, pi, pi * 1.5]:
                        pier(
                            "Respond",
                            x + 0.39 * cos(a),
                            y + 0.39 * sin(a),
                            0,
                            4.158,
                            0.145,
                            v,
                        )
                pier("UpperShaft", x - sign * 0.328, y, 4.258, 8.252, 0.279, v)
                box(
                    "Buttress",
                    [xx, y, 3.983],
                    [0.89, 1.453, 7.966],
                    "Lime",
                    0.71,
                    0.014,
                )
                if j == 4:
                    break
                u = y + bay * 0.5
                ring(
                    "Arcade",
                    u,
                    x,
                    4.258,
                    bay / 2 - 0.338,
                    0.939,
                    0.294,
                    v,
                    True,
                    1.22,
                    7.724,
                )
                box(
                    "Gallery",
                    [x, u, 10.317],
                    [0.61, bay - 0.006, 5.189],
                    "Lime",
                    0.625,
                    0.009,
                )
                box(
                    "Cornice",
                    [x, u, 7.729],
                    [0.998, bay - 0.005, 0.206],
                    "Chalk",
                    0.828,
                    0.009,
                )
                # Each tall opening faces an unobstructed bay.
                for a in [-1, 1]:
                    box(
                        "Reveal",
                        [xx, u + a * 1.948, 3.948],
                        [0.598, 1.517, 7.896],
                        "Lime",
                        0.702,
                    )
                box("Sill", [xx, u, 0.691], [0.646, 2.381, 1.382], "Lime", 0.883)
                box("Spandrel", [xx, u, 7.323], [0.626, 2.383, 1.211], "Lime", 0.801)
                lace("Glass", xx, u, 1.379, 6.722, 1.195, v)
                if v > 1:
                    for a in [-1, 0, 1]:
                        pier(
                            "Mullion",
                            xx - 0.106 * sign,
                            u + 1.141 * a,
                            1.337,
                            4.411,
                            0.086,
                            v,
                        )
                    for a in [-1, 1]:
                        ring(
                            "Lancet",
                            u + 0.573 * a,
                            xx - 0.153 * sign,
                            5.683,
                            0.503,
                            0.221,
                            0.122,
                            v,
                            True,
                            1.592,
                        )
                box(
                    "AisleRoof",
                    [(xx + x) * 0.5, u, 8.138],
                    [3.293, bay - 0.014, 0.421],
                    "Lime",
                    0.73,
                )
            for y in np.arange(0.094, L, 2.727):
                ring("Vault", 0, y, 12.51, w - 0.31, 0.319, 0.237, v, False, 1.51)
        box("RearWall", [0, L + 0.367, 16.543], [14.798, 0.507, 5.287], "Lime", 0.762)
        box("Roof", [0, L * 0.5, 18.412], [7.253, L, 0.338], "Lime", 0.49)
        for i in (-1, 1):
            ashlar("Apse", i * 4.634, L + 0.289, 0, 5.064, 14.22, 0.57, 0.794, v=v)
        ashlar("Apse", 0, L + 0.313, 0, 4.197, 6.23, 0.601, 0.618, v=v)
        box("Frieze", [0, L + 0.217, 12.312], [4.18, 0.393, 3.826], "Lime", 0.758)
        if v >= 3:
            box("Screen", [0, L + 0.279, 8.315], [4.307, 0.138, 4.321], "Lime", 0.751)
        wheel(0, L + 0.037, 8.315, 2.157, v)
        if v >= 3:
            for x in [-1.49, 0, 1.49]:
                lace("Choir", L - 0.289, x, 2.731, 5.31, 0.578, v, False)
                ring(
                    "ChoirTrim",
                    x,
                    L - 0.441,
                    4.964,
                    0.486,
                    0.291,
                    0.111,
                    v,
                    False,
                    1.408,
                )
                for s in [-1, 1]:
                    pier("ChoirJamb", x + s * 0.614, L - 0.3, 2.592, 2.317, 0.107, v)
                box(
                    "Pediment",
                    [x, L - 0.302, 2.689],
                    [1.503, 0.52, 0.158],
                    "Chalk",
                    0.77,
                    0.018,
                )
            for j in range(4):
                y = (j + 0.5) * bay
                for s in [-1, 1]:
                    x = s * 3.541
                    box(
                        "Lower",
                        [x, y, 8.832],
                        [0.182, bay - 0.009, 1.947],
                        "Lime",
                        0.784,
                    )
                    for u in [-1, 0, 1]:
                        ring(
                            "Balcony",
                            y + u * 1.348,
                            x - 0.185 * s,
                            8.733,
                            0.566,
                            0.282,
                            0.123,
                            v,
                            True,
                            1.35,
                        )
                        for a in [-1, 1]:
                            pier(
                                "GalleryPost",
                                x - 0.177 * s,
                                y + u * 1.348 + 0.536 * a,
                                7.863,
                                0.897,
                                0.086,
                                1,
                            )
    with group("Chancel"):
        altar(0, L - 1.96, 0, v)
        if v >= 3:
            for s in [-1, 1]:
                for j in range(5):
                    x = s * 2.967
                    y = 14.311 + j * 1.011
                    box("Stall", [x, y, 0.479], [0.513, 0.949, 0.097], c=0.664)
                    box(
                        "SeatBack",
                        [x + s * 0.244, y, 0.602],
                        [0.089, 0.979, 1.202],
                        c=0.441,
                    )
                    for i in [-1, 1]:
                        box(
                            "End",
                            [x, y + i * 0.437, 0.342],
                            [0.528, 0.067, 0.684],
                            c=0.594,
                        )
                        bead(
                            "Finial",
                            [x + s * 0.244, y + i * 0.421, 1.239],
                            [0.067, 0.067, 0.079],
                            0.74,
                            "Timber",
                        )
    person("Observer", [-2.144, 12.721, 0], 167, v, "watch", UMBER, 0.028)
    if v > 1:
        person(
            "Visitor", [1.712, 16.249, 0], 211, v, "watch", BLACK, -0.107, 0.96 * 1.7
        )


def hall(v, ward=False):
    end = 9.018 if ward else 6.018
    start = -4.982
    w = 4.224 if ward else 2.698
    with group("Room"):
        paving(0, (end + start) * 0.5, 2 * w, end - start, v)
        ashlar("Gable", 0, end + 0.228, 0, w * 2, 4.269, 0.479, 0.421, v=v)
        for s in [-1, 1]:
            x = s * w
            for j in range(5 if ward else 4):
                y = start + (j + 0.5) * 2.798
                for k in [-1, 1]:
                    ashlar(
                        "Wall",
                        y + k * 0.983,
                        x,
                        0,
                        0.82,
                        4.269,
                        0.439,
                        0.518,
                        side=True,
                        v=v,
                    )
                box("Wall", [x, y, 0.554], [0.523, 1.154, 1.108], "Lime", 0.88)
                box("Wall", [x, y, 3.744], [0.479, 1.147, 1.081], "Lime", 0.86)
                ring(
                    "Windows",
                    y,
                    x - s * 0.164,
                    2.555,
                    0.493,
                    0.238,
                    0.139,
                    v,
                    True,
                    1.239,
                    3.411,
                )
                box("Mullion", [x, y, 1.993], [0.356, 0.087, 1.816], "Chalk", 0.911)
                if v > 1:
                    box(
                        "Sill",
                        [x - 0.126 * s, y, 1.128],
                        [0.631, 1.355, 0.082],
                        "Chalk",
                        0.855,
                    )
                    for k in range(3):
                        box(
                            "Lattice",
                            [x, y, 1.712 + 0.429 * k],
                            [0.052, 1.134, 0.033],
                            "Timber",
                            0.433,
                            0.005,
                        )
                    for k in [-1, 1]:
                        box(
                            "Lattice",
                            [x, y + 0.284 * k, 1.877],
                            [0.043, 0.041, 1.532],
                            "Timber",
                            0.408,
                            0.005,
                        )
            box("Beam", [x - 0.314 * s, 2, 3.697], [0.204, end - start, 0.259], c=0.653)
        box("Ceiling", [0, 2.01, 4.401], [w * 2.1, 15.71, 0.31], c=0.431)
        for y in np.arange(-3.825, end, 1.327):
            box("Tie", [0, y, 3.997], [w * 1.99, 0.279, 0.468], c=0.626)
            if v >= 2:
                for sign in [-1, 1]:
                    pole(
                        "Brace",
                        "Timber",
                        [sign * (w - 0.27), y, 2.638],
                        [sign * (w - 1.637), y, 3.931],
                        0.131,
                        0.851,
                        8,
                    )
        if v >= 3:
            box("Plinth", [0, end - 0.068, 0.16], [2 * w, 0.249, 0.323], "Lime", 0.602)
            for s in [-1, 1]:
                box(
                    "Border",
                    [s * (w - 0.211), 1.971, 0.18],
                    [0.258, 13.74, 0.353],
                    "Lime",
                    0.632,
                )
        if not ward and v > 1:
            box("Snowbank", [-7.421, 0, 0.065], [8.936, 17, 0.171], "Chalk", SILVER)
            if v >= 3:
                box("Drift", [-5.551, 0, 0.629], [4.78, 16, 1.442], "Chalk", SILVER)
            for j in range(17):
                x = R(-9.876, -4.01)
                y = R(-6, 7)
                pole(
                    "Trunk", "Timber", [x, y, 0], [x, y, 4.317], 0.099, 0.38, 11, 0.019
                )
                for k in range(8):
                    z = R(1.33, 4.01)
                    a = R(0, 6.282)
                    pole(
                        "Twig",
                        "Timber",
                        [x, y, z],
                        [x + 0.916 * cos(a), y + 0.774 * sin(a), z + 1.536],
                        0.031,
                        0.432,
                        6,
                        0.006,
                    )


def codex(x, y, z, v):
    box("Binding", [x, y, z + 0.012], [0.528, 0.347, 0.024], "Timber", 0.392, 0.006)
    for i in [-1, 1]:
        box(
            "Folio",
            [x + 0.126 * i, y, z + 0.0375],
            [0.244, 0.317, 0.027],
            "Stucco",
            IVORY,
            0.003,
        )
        if v > 1:
            for j in range(3):
                box(
                    "Leaves",
                    [x + i * 0.2481, y, z + 0.03 + j * 0.006],
                    [0.001, 0.311, 0.001],
                    "Stucco",
                    0.478,
                    0.0001,
                    wear=0,
                )
        # Physical pen strokes. No font or sampled text is used.
        for a in range(9 if v == 1 else 17):
            if i == 1 and a > 10:
                break
            yy = y + 0.133 - a * (0.032 if v == 1 else 0.016)
            for k in range(2):
                xx = x + (0.125 * i) + 0.106 * (k - 0.5)
                if not a and not k:
                    box(
                        "Rubric",
                        [xx, yy, z + 0.0516],
                        [0.089, 0.004, 0.0011],
                        "Seed",
                        RUST,
                        0.0001,
                        wear=0,
                    )
                    continue
                for j in range(5 if v == 1 else 14):
                    if not k and j < 5 and a in (1, 2, 3):
                        continue
                    if j % 5 == 4:
                        continue
                    h = R(0.003, 0.0081)
                    box(
                        "Ink",
                        [xx - 0.042 + j * (0.0064 if v > 1 else 0.019), yy, z + 0.0516],
                        [0.003 if v > 1 else 0.01, h, 0.0009],
                        "Seed",
                        DARK,
                        0.00009,
                        wear=0,
                    )
        if v > 1:
            xx = x + i * 0.125 - 0.08
            box(
                "Initial",
                [xx, y + 0.1, z + 0.052],
                [0.032, 0.043, 0.0013],
                "Seed",
                SLATE,
                0.0003,
                wear=0,
            )
            for a in range(4):
                q = xx - 0.011 + a * 0.0063
                box(
                    "GoldLine",
                    [q, y + 0.101, z + 0.05295],
                    [0.003, 0.033 - 0.005 * (a % 2), 0.00071],
                    "Seed",
                    GOLD,
                    0.0001,
                    wear=0,
                )


def scriptorium(v):
    hall(v)
    with group("Desk"):
        trestle("Desk", 0, 0.131, 0, 1.424, 0.675, 0.879)
        codex(0.013, 0.034, 0.879, v)
        disk("Horn", [0.376, 0.073, 0.879], 0.055, 0.087, "Bronze", 0.279)
        disk("Liquid", [0.376, 0.073, 0.966], 0.044, 0.002, "Water", DARK)
        if v >= 2:
            box(
                "Straightedge",
                [-0.416, -0.076, 0.882],
                [0.168, 0.022, 0.006],
                c=0.441,
                b=0.001,
            )
            for i in range(31):
                box(
                    "Cuts",
                    [-0.49 + i * 0.005, -0.081, 0.8852],
                    [0.00053, 0.008 if i % 5 == 0 else 0.004, 0.00022],
                    "Seed",
                    DARK,
                    0.00005,
                    wear=0,
                )
            box(
                "Scraper",
                [-0.391, 0.037, 0.883],
                [0.081, 0.014, 0.008],
                c=0.286,
                b=0.001,
            )
            box(
                "Blade",
                [-0.471, 0.037, 0.881],
                [0.08, 0.018, 0.003],
                "Silver",
                0.823,
                0.0004,
            )
            candle("Light", -0.569, 0.277, 0.879, 0.117, 0.259)
            for j in range(4):
                if v == 2:
                    box(
                        "Bound",
                        [0.406, 0.289, 0.907 + j * 0.056],
                        [0.293, 0.196, 0.055],
                        c=0.476,
                        a=0.041 * j,
                    )
                else:
                    for dz in [-0.0245, 0.0245]:
                        box(
                            "Bound",
                            [0.406, 0.289, 0.907 + j * 0.056 + dz],
                            [0.307, 0.213, 0.007],
                            c=0.476,
                            b=0.001,
                            a=0.025 * j,
                            wear=0,
                        )
        if v >= 3:
            for j in range(4):
                box(
                    "Pages",
                    [0.406, 0.289, 0.907 + j * 0.056],
                    [0.284, 0.192, 0.0426],
                    "Stucco",
                    IVORY * 0.816,
                    0.002,
                    0.025 * j,
                )
                box(
                    "Spine",
                    [0.411, 0.193, 0.911 + j * 0.056],
                    [0.303, 0.026, 0.052],
                    "Wool",
                    UMBER,
                    0.005,
                    0.041 * j,
                )
            for s in [-1, 1]:
                for j in range(4):
                    box(
                        "Rib",
                        [0.403 + s * 0.098, 0.179, 0.911 + j * 0.056],
                        [0.011, 0.007, 0.048],
                        "Wool",
                        RUST,
                        0.001,
                    )
            loop("InkRim", [0.376, 0.073, 0.967], 0.049, 0.008, "Bronze", 0.476)
    person("Copyist", [-0.012, -0.549, 0], 180, v, "reader", UMBER)
    with group("Cupboard"):
        for s in [-1, 1]:
            box("Ends", [s * 0.91, 5.421, 1.1525], [0.083, 0.564, 2.305], c=0.58)
        for j in range(5):
            top = 0.159 + 0.509 * j
            box("Shelf", [0, 5.421, top], [1.883, 0.579, 0.067], c=0.752)
            if j < 4:
                for i in range(5):
                    for t in range(1 + int(R(0.05, 3.9))):
                        box(
                            "Books",
                            [(i - 2) * 0.332, 5.297, top + 0.067 + t * 0.067],
                            [0.307, 0.283, 0.067],
                            c=R(0.251, 0.749),
                            a=R(-0.163, 0.13),
                        )
    with group("Study"):
        for j in range(2):
            for s in [-1, 1]:
                x = s * 1.358
                y = 1.575 + 2.127 * j
                trestle("DeskBank", x, y, 0, 1.282, 0.672, 0.879)
                if v > 1:
                    box(
                        "Book",
                        [x, y, 0.931],
                        [0.36, 0.257, 0.103],
                        c=0.57,
                        a=R(-0.39, 0.38),
                    )
                    trestle(
                        "Stool",
                        x + (0.533 if s == -1 and j == 1 else 0.028),
                        y - 0.736,
                        0,
                        0.419,
                        0.366,
                        0.437,
                    )
        if v > 1:
            altar(1.727, 5.233, 0, v)
    if v > 1:
        person(
            "Reader", [-1.496, 2.931, 0], 177, v, "watch", BLACK, 0.026, 0.971 * 1.70
        )


def bed(n, x, y, v, sick=False):
    with group(n, [x, y, 0]):
        box(n + "Boards", [0, 0, 0.316], [1.039, 2.087, 0.156], c=0.6)
        for i in [-1, 1]:
            for j in [-1, 1]:
                box(n + "Posts", [i * 0.496, j, 0.342], [0.097, 0.097, 0.684], c=0.721)
                bead(
                    n + "Knob",
                    [i * 0.496, j, 0.716],
                    [0.058, 0.058, 0.063],
                    0.72,
                    "Timber",
                )
        box(n + "Back", [0, 1, 0.618], [0.997, 0.074, 0.411], c=0.644)
        box(n + "Mattress", [0, 0, 0.47], [1.013, 1.925, 0.174], "Wool", IVORY, 0.081)
        bead(n + "Pillow", [0, 0.733, 0.602], [0.416, 0.211, 0.107], IVORY)
        a, b = np.meshgrid(np.linspace(-1.49, 1.49, 42), np.linspace(-1.045, 0.575, 47))
        u = np.clip(a, -1, 1)
        xx = 0.497 * u + 0.115 * (a - u)
        z = (
            0.585
            - 0.641 * np.maximum(0, abs(a) - 1)
            + 0.013 * np.sin(12 * b + 4 * a)
            + 0.009 * np.cos(27 * a - 5 * b)
        )
        if sick:
            z += (
                0.218
                * np.exp(-((a / 0.651) ** 2))
                * np.clip((1.2 + b) * 0.981, 0.14, 1)
            )
            z += 0.064 * np.exp(-(((b + 0.795) / 0.118) ** 2) - (a / 0.49) ** 2)
        if v > 1:
            z += 0.008 * np.cos(24 * (b + a * 0.249)) + 0.017 * np.sin(9 * a + b * 3)
        q = np.stack([xx, b, z], 2)
        hull(n + "Blanket", "Wool", q, RUST if sick else IVORY * 0.866)
        if v > 1:
            for i in [1, 3, 4, -2, -4]:
                tube(n + "Blanket", "Wool", q[i], 0.007, CREAM if sick else UMBER, 6)
        if sick:
            c = V([0.619, 0.382, 0.265])
            bead("PatientBody", [0, 0.377, 0.638], [0.193, 0.248, 0.119], IVORY)
            bead("PatientNeck", [0, 0.554, 0.693], [0.073, 0.12, 0.075], c, "Seed")
            bead("PatientHead", [0, 0.703, 0.766], [0.097, 0.127, 0.104], c, "Seed")
            bead("PatientHair", [0, 0.785, 0.763], [0.108, 0.084, 0.104], UMBER)
            bead("PatientFace", [0, 0.679, 0.854], [0.021, 0.032, 0.031], c, "Seed")
            for i in [-1, 1]:
                bead(
                    "PatientEye",
                    [i * 0.044, 0.714, 0.861],
                    [0.019, 0.006, 0.003],
                    DARK,
                    "Seed",
                )


def ward(v):
    hall(v, True)
    bed("Occupied", 0, 0, v, True)
    for j in range(3):
        for i in [-1, 1]:
            bed(
                "Rest" + str(j) + ("A" if i == 1 else "B"),
                i * 2.696,
                2.474 * j + 1.612,
                v,
            )
    bed("RestRear", 0.768, 6.311, v)
    person(
        "Helper",
        [-0.849, 0.562, 0],
        90,
        v,
        "nurse",
        V([0.145, 0.123, 0.112]),
        0.041,
        1.64,
    )
    with group("Supplies"):
        altar(-0.32, 8.258, 0, v)
        trestle("Stool", 0.939, 0.741, 0, 0.548, 0.548, 0.698)
        vase("Pitcher", [0.975, 0.777, 0.698], 0.306, 0.67)
        if v > 1:
            candle("Candle", 0.778, 0.611, 0.698, 0.136, 0.498)
            lathe(
                "Bowl",
                "Terracotta",
                [-0.388, 0.562, 0.892],
                [
                    (0.000001, 0),
                    (0.071, 0),
                    (0.087, 0.044),
                    (0.105, 0.093),
                    (0.098, 0.097),
                    (0.083, 0.056),
                    (0.076, 0.015),
                    (0.000001, 0.015),
                ],
                [0.626, 0.318, 0.096],
            )
            disk("Broth", [-0.388, 0.562, 0.963], 0.087, 0.004, "Water", OCHRE)


def cottage(n, x, y, v):
    with group(n, [x, y, 0]):
        box(n + "Plaster", [0, 0, 2.558], [3.741, 4.01, 5.116], "Stucco", 0.867)
        for i in range(-2, 3):
            box(n + "Beam", [i * 0.889, -2.067, 2.533], [0.128, 0.153, 5.066], c=0.352)
        for z in [0.194, 2.379, 4.935]:
            box(n + "Oak", [0, -2.165, z], [3.801, 0.185, 0.158], c=0.528)
        for s in [-1, 1]:
            box(
                n + "Shutters",
                [s * 0.439, -2.061, 3.681],
                [0.696, 0.211, 0.897],
                c=0.312,
            )
            pole(
                n + "Beam",
                "Timber",
                [s * 1.798, -2.151, 2.451],
                [s * 0.939, -2.151, 4.728],
                0.082,
                0.571,
                8,
            )
        for i in range(2):
            a = np.array([-1.0, 1.0])[i]
            for j in range(10):
                box(
                    n + "Tile",
                    [a * (j + 0.5) * 0.196, 0, 6.321 - 0.126 * j],
                    [0.247, 4.416, 0.15],
                    "Brick",
                    0.54,
                    0.012,
                )
        P = V(
            [
                [-1.928, 0, 5.066],
                [1.928, 0, 5.066],
                [0.008, 0, 6.317],
                [-0.008, 0, 6.317],
            ]
        )
        prism(n + "Gable", "Stucco", P, P, 4.037, 0.876)


def gate(v):
    with group("Crossing"):
        paving(0, 1, 12, 23, v, 0.707)
        box("Roadbed", [0, 0, -0.297], [43, 46, 0.397], "Road", 0.58)
        for s in [-1, 1]:
            x = 4.283 * s
            ashlar("Gatehouse", x, 0, 0, 4.761, 8.49, 3.484, 0.686, v=v)
            ashlar("Tower", x + 0.718 * s, -0.96, 0, 4.16, 10.148, 4.16, 0.684, v=v)
            for j in range(4):
                box(
                    "Battlements",
                    [x + 0.718 * s + (j - 1.5) * 1.029, -2.738, 10.505],
                    [0.602, 0.542, 0.719],
                    "Lime",
                    0.833,
                )
                box(
                    "Slit",
                    [x + 0.718 * s, -3.061, 1.419 + 2.436 * j],
                    [0.146, 0.083, 0.716],
                    "Timber",
                    0.105,
                )
            if v > 1:
                box(
                    "Cornice",
                    [x + 0.718 * s, -3.114, 9.481],
                    [4.419, 0.435, 0.231],
                    "Chalk",
                    0.838,
                )
                pier("Jamb", 2.263 * s, -1.796, 0, 3.027, 0.23, v)
        ring("Portal", 0, 0, 3.027, 1.891, 3.572, 0.366, v, False, 1.253, 8.49)
        for j in range(16):
            x = -1.836 + 0.244 * j
            pole(
                "Grate",
                "Timber",
                [x, -1.851, 5.648 - 0.219 * (j % 2)],
                [x, -1.851, 8.422],
                0.081,
                0.533,
                7,
            )
        for z in (5.886, 6.714, 7.541, 8.321):
            box("Band", [0, -1.926, z], [3.843, 0.098, 0.143], "Bronze", 0.203)
        if v >= 2:
            for x in [-2.151, 2.151]:
                box("Gate", [x, 0.111, 1.915], [0.656, 2.812, 3.832], c=0.432)
                for z in [0.511, 1.867, 3.117]:
                    box(
                        "Strap",
                        [x * 0.841, 0.111, z],
                        [0.049, 2.718, 0.091],
                        "Bronze",
                        0.311,
                    )
    cottage("Shop", 3.173, 7.117, v)
    cottage("House", -2.617, 9.913, v)
    person("Guest", [-0.293, -2.658, 0], 170, v, "pilgrim", RUST, 0.188)
    if v >= 3:
        cottage("Beyond", -1.496, 16.958, v)
        with group("GateFootings"):
            for x in [-1.774, 1.774]:
                for z in [0.182]:
                    box(
                        "Flank",
                        [x * 1.515, 0.686, z],
                        [1.132, 3.414, 0.35],
                        "Lime",
                        0.526,
                    )
    if v >= 2:
        cottage("Inn", 2.047, 13.181, v)
        person("Wayfarer", [-0.973, 1.052, 0], 191, v, "worker", UMBER, -0.131, 1.596)


def tower(v):
    with group("Workyard"):
        box("Floor", [0, 0, -0.254], [77, 77, 0.508], "Road", 0.739, 0.018, wear=0)
        for s in [-1, 1]:
            ashlar("Pier", 1.777 * s, 4.141, 0, 1.714, 8.144, 1.916, 0.486, v=v)
            ashlar(
                "Return",
                6.423,
                2.138 * s,
                0,
                4.654,
                7.372,
                0.967,
                0.541,
                side=True,
                v=v,
            )
            ashlar(
                "BrokenTop",
                1.932 * s,
                4.114,
                8.142,
                1.417,
                0.514 if s == 1 else 1.941,
                1.617,
                0.486,
                v=v,
            )
        ring("Lintel", 0, 4.143, 2.638, 0.921, 1.897, 0.296, v, False, 1.251, 8.141)
        ashlar("Back", 0, 8.594, 0, 5.188, 8.561, 1.072, 0.486, v=v)
    with group("Scaffolding"):
        for i in range(6):
            x = -3.425 + 1.37 * i
            for y in [1.721, 2.919]:
                pole(
                    "Upright",
                    "Timber",
                    [x, y, 0],
                    [x + 0.037, y, R(8.692, 9.619)],
                    0.071,
                    0.616,
                    10,
                    0.054,
                )
            for j in range(4):
                h = 1.976 * (j + 1)
                pole("Ledger", "Timber", [x, 1.521, h], [x, 3.07, h], 0.064, 0.847, 9)
                if i < 5:
                    for k in range(4):
                        box(
                            "Deck",
                            [x + 0.685, 1.881 + 0.309 * k, h + 0.087],
                            [1.365, 0.298, 0.053],
                            c=R(0.541, 0.861),
                        )
                    if v >= 2:
                        pole(
                            "Diagonal",
                            "Timber",
                            [x, 1.626, h - 1.657],
                            [x + 1.37, 1.626, h - 0.127],
                            0.043,
                            0.793,
                            8,
                        )
                        for k in range(3):
                            loop(
                                "Cord",
                                [x, 1.721, h + k * 0.019],
                                0.086,
                                0.011,
                                "Reed",
                                0.788,
                                k=10,
                            )
        pole(
            "Hoist",
            "Timber",
            [2.843, 3.021, 6.184],
            [2.843, 2.914, 11.068],
            0.148,
            0.731,
        )
        pole(
            "Crane",
            "Timber",
            [2.843, 2.979, 10.683],
            [4.167, -0.484, 10.402],
            0.119,
            0.717,
        )
        pole(
            "Rope",
            "Reed",
            [4.167, -0.484, 10.402],
            [4.167, -0.484, 0.14],
            0.027,
            0.726,
            8,
        )
        if v >= 2:
            for j in range(5):
                box(
                    "Stack",
                    [3.841, -0.496, 0.16 + j * 0.321],
                    [0.937, 0.78, 0.318],
                    "Lime",
                    R(0.81, 0.983),
                    0.009,
                )
    with group("CutStone"):
        for i in range(12):
            x = 1.186 + (i % 3) * 0.837
            y = -2.311 + (i // 3) * 0.586
            box(
                "Stock",
                [x, y, 0.16],
                [0.809, 0.539, 0.32],
                "Lime",
                R(0.773, 0.983),
                0.016,
            )
        if v > 1:
            for i in range(72):
                x, y = R(-3.981, 3.941), R(-5.413, 1.381)
                if abs(x) < 0.881 or x > 1 and y > -2.69:
                    continue
                h = R(0.047, 0.101)
                box(
                    "Chips",
                    [x, y, h * 0.5],
                    [h * 0.917, h * 1.614, h],
                    "Lime",
                    R(0.581, 0.939),
                    0.013,
                    a=R(0, 6.28),
                    wear=0.436,
                )
    if v >= 3:
        cottage("YardHouse", -6.633, 7.813, v)
        cottage("Workshop", 7.173, 10.462, v)
        cottage("Depot", -11.33, 9.453, v)
        with group("Lifting"):
            for i in range(13):
                z = 0.293 + i * 0.453
                pole(
                    "Rung",
                    "Timber",
                    [1.607, 0.412 + z * 0.263, z],
                    [2.183, 0.412 + z * 0.263, z],
                    0.028,
                    0.64,
                    10,
                )
            for x in [1.667, 2.123]:
                pole(
                    "Ladder",
                    "Timber",
                    [x, 0.412, 0],
                    [x, 2.135, 6.547],
                    0.046,
                    0.578,
                    9,
                )
            for s in [-1, 1]:
                pole(
                    "Loop",
                    "Reed",
                    [4.167, -0.484, 2.273],
                    [3.841 + s * 0.413, -0.893, 0.219],
                    0.018,
                    0.698,
                )
            for j in range(8):
                x = -3.294 + (j % 2) * 0.78
                box(
                    "Supplies",
                    [x, -2.286, 0.145 + 0.291 * (j // 2)],
                    [0.746, 0.558, 0.29],
                    "Lime",
                    R(0.566, 0.914),
                )
    person(
        "Carrier",
        [-0.846, -2.908, 0],
        112 if v >= 3 else 127,
        v,
        "stone",
        SLATE,
        -0.196,
    )
    if v >= 2:
        person("Mason", [0.437, 0.528, 0], 218, v, "worker", UMBER, 0.113)
