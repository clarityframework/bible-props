"""Four envelopes with a paired street and nave. All fronts face -Y."""

from street import *


def cross(p, h, c=0.593, mat="Oak"):
    x, y, z = p
    gbox("Cross", (x, y, z), (0.103 * h, 0.086 * h, h), c, mat)
    gbox(
        "Cross",
        (x, y - 0.009 * h, z + 0.171 * h),
        (0.647 * h, 0.094 * h, 0.102 * h),
        c,
        mat,
    )


def courses(x0, x1, z0, z1, brick):
    # Recessed mortar, alternating joints, and low relief. No image facade.
    w, h = (0.219, 0.082) if brick else (0.594, 0.261)
    gap = 0.011 if brick else 0.016
    pts = []
    uv = []
    col = []
    f = []
    for j, z in enumerate(np.arange(z0, z1 - 0.03, h)):
        x = x0 - 0.5 * w * (j % 2)
        while x < x1:
            end = x + w * (1 if brick else R(0.583, 1.339))
            x1a, x2a = max(x, x0) + gap / 2, min(end, x1) - gap / 2
            a, b = z + gap / 2, min(z1, z + h) - gap / 2
            if x2a - x1a > 0.02:
                c = (
                    V([0.554, 0.153, 0.076] if brick else [0.701, 0.665, 0.581])
                    * R(0.492, 1.083)
                    * R(0.86, 1.074, 3)
                )
                delta = R(0.012, 0.036)
                lo = len(pts)
                for k in range(2):
                    r = 0.008 * k
                    for X, Z in [
                        (x1a + r, a + r),
                        (x2a - r, a + r),
                        (x2a - r, b - r),
                        (x1a + r, b - r),
                    ]:
                        pts.append([X, -0.011 - k * delta, Z])
                        uv.append([X, Z])
                        col.append(c * (0.72 + 0.28 * k))
                for i in range(4):
                    j1 = (i + 1) % 4
                    f.extend(
                        [
                            [lo + i, lo + j1, lo + i + 4],
                            [lo + i + 4, lo + j1, lo + j1 + 4],
                        ]
                    )
                f.extend([[lo + 4, lo + 5, lo + 6], [lo + 4, lo + 6, lo + 7]])
            x = end
    add("Bond", "Earth", pts, f, uv, col)


def curtain(x, y, w, h, style):
    # Two outlines on each panel keep the inside moulding in register with the street.
    for side in [-1, 1]:
        with at((x, y, 0), 0 if side < 0 else pi):
            gbox(
                "Opening",
                (0, -0.15, (w + h) / 2),
                (1.127, 0.07, h - w),
                blueblack,
                "White",
            )
            if style == 0:
                for i in range(18):
                    phi = pi * (i + 0.5) / 18
                    gbox(
                        "Arch",
                        (0.621 * cos(phi), -0.23, h - 0.56 + 0.621 * sin(phi)),
                        (0.191, 0.219, 0.104),
                        R(0.526, 0.876),
                        "Earth",
                        0.005,
                        roll(-phi),
                    )
            for z in np.arange(w + 0.17, h, 0.413):
                for xx in [-0.333, 0, 0.333]:
                    if style == 0 and z > h - 0.26 and xx:
                        continue
                    c = (
                        [blue, honey, teal, sea, wine][rng.integers(5)]
                        if style in [0, 2]
                        else lightblue
                    )
                    gbox(
                        "Leadlight",
                        (xx, -0.201, z),
                        (0.313, 0.037, 0.393),
                        c,
                        "Lamp" if style != 1 else "Pane",
                    )
            for xx in [-0.603, 0.603]:
                gbox(
                    "Reveal",
                    (xx, -0.171, (h + w) / 2),
                    (0.072, 0.168, h - w + 0.132),
                    ivory,
                    "White",
                )
            for z in [w - 0.03, h + 0.08]:
                gbox("Sill", (0, -0.171, z), (1.391, 0.194, 0.103), cream, "White")


def pew(x, y, w, register=False, modern=False):
    gbox("Pew", (x, y, 0.417), (w, 0.458, 0.07), 0.733, "Pine", 0.012)
    gbox(
        "Pew",
        (x, y - 0.201, 0.687),
        (w, 0.073, 0.531),
        0.632,
        "Pine",
        0.013,
        axis(0.137),
    )
    gbox(
        "Crown", (x, y - 0.237, 0.944), (w + 0.021, 0.096, 0.055), 0.756, "Pine", 0.015
    )
    gbox("Rack", (x, y - 0.291, 0.631), (w - 0.11, 0.091, 0.04), 0.465, "Oak")
    gbox("Rack", (x, y - 0.345, 0.664), (w - 0.11, 0.026, 0.096), 0.536, "Oak")
    for j in range(2):
        gbox(
            "Hymnal",
            (x + (-0.41 if j else 0.27), y - 0.289, 0.746),
            (0.139, 0.046, 0.216),
            wine if j else teal,
            "Knit",
            0.004,
            axis(0.097),
        )
    for s in [-1, 1]:
        gbox(
            "End",
            (x + s * (w / 2 - 0.049), y - 0.032, 0.391),
            (0.093, 0.502, 0.779),
            0.687,
            "Oak",
            0.008,
        )
    if modern:
        gbox(
            "Inset", (x, y - 0.152, 0.712), (w - 0.204, 0.047, 0.29), blueblack, "Canvas"
        )
    if register:
        seats.append([x, y + 0.012, 0.452, 180])


def platform(length, style):
    y = length - 1.126
    gbox("Platform", (0, y, 0.096), (5.987, 2.133, 0.194), 0.849, "Oak")
    gbox("Ledge", (0, y - 1.179, 0.046), (5.987, 0.263, 0.096), 0.666, "Oak")
    if style == 0:
        gbox("Stone", (0, y + 0.069, 0.656), (1.731, 0.759, 0.952), 0.839, "Earth")
    else:
        for s in [-1, 1]:
            gbox(
                "Leg",
                (s * 0.751, y + 0.069, 0.656),
                (0.171, 0.617, 0.952),
                0.783,
                "Oak",
            )
    gbox(
        "Slab",
        (0, y + 0.069, 1.151),
        (2.018, 0.884, 0.112),
        0.829,
        "Earth" if style == 0 else "Pine",
    )
    gbox("Cloth", (0, y + 0.033, 1.217), (2.143, 0.944, 0.021), ivory, "Cotton")
    gbox(
        "Fall",
        (0, y - 0.438, 0.993),
        (0.568, 0.022, 0.466),
        wine if style % 2 else teal,
        "Knit",
    )
    cross((0, y - 0.463, 0.996), 0.238, brass, "Steel")
    cross((0, length - 0.298, 2.832), 2.094, 0.529)
    for s in [-1, 1]:
        lathe(
            "Candle",
            "Steel",
            (s * 0.752, y, 1.229),
            [
                (0.018, 0),
                (0.084, 0.007),
                (0.093, 0.024),
                (0.026, 0.053),
                (0.018, 0.183),
                (0.071, 0.198),
                (0.071, 0.215),
            ],
            brass,
            16,
        )
        pole(
            "Wax",
            "Cotton",
            (s * 0.752, y, 1.438),
            (s * 0.752, y, 1.791),
            0.04,
            cream,
            16,
        )
        blooms(
            (s * 1.627, y, 0.201),
            2.472,
            "VaseEast" if s > 0 else "VaseWest",
            tone=cream if style % 2 else wine,
        )
    book((0.077, y - 0.152, 1.229), 0.051)
    gbox("Pulpit", (-2.231, y - 0.458, 0.771), (0.269, 0.229, 1.149), 0.748, "Oak")
    gbox(
        "Pulpit",
        (-2.231, y - 0.458, 1.34),
        (0.717, 0.501, 0.071),
        0.819,
        "Pine",
        0.01,
        axis(0.273),
    )
    tube(
        "Mic",
        "Ink",
        [
            (-2.395, y - 0.31, 1.414),
            (-2.448, y - 0.297, 1.685),
            (-2.297, y - 0.315, 1.742),
        ],
        0.012,
        ink,
        8,
    )
    light((0, y - 1, 3.71), 1.843, warm, 0.438, 0.215)


def steeple(p, sz, kind):
    with at(p):
        w = sz
        gbox(
            "Base",
            (0, 0, sz * 0.721),
            (w, w, 1.442 * w),
            ivory if kind else 0.631,
            "White" if kind else "Earth",
        )
        for a in [0, pi / 2, pi, -pi / 2]:
            with at((0, 0, 0), a):
                gbox(
                    "Bell",
                    (0, -0.502 * w, 0.954 * w),
                    (0.528 * w, 0.08 * w, 0.639 * w),
                    ink,
                    "Ink",
                )
                for z in np.arange(0.67, 1.22, 0.091):
                    gbox(
                        "Bell",
                        (0, -0.546 * w, z * w),
                        (0.582 * w, 0.032 * w, 0.043 * w),
                        0.629,
                        "Oak",
                    )
        gbox("Rim", (0, 0, w * 1.461), (1.171 * w, 1.16 * w, 0.11 * w), ivory, "White")
        lathe(
            "Steeple",
            "Steel",
            (0, 0, 1.509 * w),
            [(0.844 * w, 0), (0.561 * w, 0.314 * w), (0.011, 1.45 * w)],
            teal if kind == 0 else blueblack,
            4,
            pi / 4,
        )
        cross((0, 0, w * 3.177), 0.686 * w, brass, "Steel")


def church(k):
    street()
    a = [4.641, 3.631, 4.687, 5.451][k]
    b = [6.31, 5.968, 6.36, 6.478][k]
    h = [5.548, 4.154, 4.693, 5.321][k]
    stone = k == 0
    shade = [
        (0.632, 0.617, 0.562),
        (0.865, 0.856, 0.732),
        (0.72, 0.483, 0.381),
        (0.795, 0.826, 0.811),
    ][k]
    gbox("Nave", (0, 0, -0.076), (2 * a, 2 * b, 0.151), 0.724, "Oak")
    for x in np.arange(-a, a, 0.214):
        gbox("Seam", (x, 0, -0.0005), (0.007, 2 * b, 0.002), 0.233, "Oak", 0.0006)
    for s in [-1, 1]:
        wall("NaveWall", -a - 0.11, a + 0.11, s * b, z1=h, thick=0.266, tint=shade)
        wall("NaveWall", -b, b, s * a, True, z1=h, thick=0.266, tint=shade)
        with at((s * a, 0, 0), -s * pi / 2):
            for y in [-3.844, -1.27, 1.314, 3.912]:
                curtain(y, 0, 1.237, h - 0.671, k)
                if k != 3:
                    gbox(
                        "Buttress",
                        (y - 1.234, -0.241, (h - 0.641) / 2),
                        (0.37, 0.49, h - 0.641),
                        shade,
                        "Earth" if stone else "White",
                    )
                gbox("Wainscot", (y, 0.221, 0.501), (2.569, 0.178, 0.972), 0.526, "Oak")
                gbox("Dado", (y, 0.221, 1.006), (2.576, 0.241, 0.077), 0.662, "Pine")
        if k in [0, 2]:
            with at((a * s, 0, 0), s * pi / 2):
                courses(-b, b, 0.137, h - 0.021, k == 2)
        for y in np.linspace(-b + 0.529, b - 0.529, 5):
            gbox("Post", (s * (a - 0.317), y, h / 2), (0.201, 0.234, h), 0.646, "Oak")
        door((s * 0.49, -b - 0.244, 0.001), paint=blueblack if k % 2 else umber)
        door((s * 0.49, -b + 0.159, 0), pi, paint=blueblack if k % 2 else umber)
        curtain(s * (a * 0.586), -b, 1.166, h - 0.749, k)
        for z in [0.204, 0.354]:
            gbox(
                "Skirt",
                (s * (a / 2 + 0.532), -b - 0.156, z),
                (a - 1.064, 0.152, 0.167),
                0.508,
                "Earth",
            )
        for y in np.linspace(-3.738, b - 3.328, 6):
            pew(s * a * 0.479, y, a * 0.958 - 1.47, abs(y + 3.738) < 0.001, k == 3)
        for j, y in enumerate([-3.299, -0.452, 2.074]):
            dome((s * a * 0.452, y, h - 0.136), 1.588, warm, 0.941 + k * 0.107)
        blooms((s * 1.451, -b - 0.511, 0), 2.043, "EntryFlowers", tone=wine)
    if k == 3:
        gbox(
            "Flat",
            (0, 0, h + 0.175),
            (2 * a + 0.816, b * 2 + 0.931, 0.381),
            ivory,
            "Wall",
        )
        for x in np.arange(-a + 0.23, a - 0.1, 0.459):
            if abs(x) > 1.191:
                gbox("Fin", (x, -b - 0.258, h / 2), (0.077, 0.417, h), 0.649, "Pine")
        gbox("Atrium", (0, -b - 0.205, h - 0.942), (5.399, 0.271, 1.68), teal, "Glass")
        gbox("Porch", (0, -b - 0.767, 2.762), (6.317, 1.656, 0.22), ivory, "Wall")
        x = 3.948
        gbox("Bell", (x, -b - 0.377, 3.892), (1.746, 0.596, 7.784), 0.733, "Wall")
        cross((x, -b - 0.715, 5.621), 3, ink, "Steel")
    else:
        rise = [2.693, 2.844, 2.061][k]
        angle = np.arctan(rise / a)
        for s in [-1, 1]:
            gbox(
                "Roof",
                (s * a * 0.5, 0, h + 0.5 * rise),
                (np.hypot(a, rise) + 0.559, 2 * b + 0.84, 0.206),
                (0.268, 0.293, 0.297) if stone else blueblack,
                "Earth",
                0.014,
                roll(s * angle),
            )
            for y in np.linspace(-b + 0.529, b - 0.529, 5):
                gbox(
                    "Truss",
                    (s * a * 0.472, y, h + 0.461 * rise - 0.224),
                    (np.hypot(a, rise), 0.213, 0.273),
                    0.659,
                    "Oak",
                    0.005,
                    roll(s * angle),
                )
            pts = V(
                [
                    [-a, s * (b + 0.028), h - 0.027],
                    [a, s * (b + 0.028), h - 0.027],
                    [0, s * (b + 0.028), h + rise],
                ]
            )
            add("Gable", "Wall", pts, [[0, 1, 2]], pts[:, [0, 2]], shade)
            gbox(
                "Rake",
                (s * a * 0.481, -b - 0.382, h + 0.493 * rise),
                (np.hypot(a, rise) + 0.416, 0.211, 0.182),
                ivory,
                "White",
                0.009,
                roll(s * angle),
            )
        if k in [0, 2]:
            with at((0, -b - 0.134, 0)):
                courses(-a - 0.13, a + 0.13, 0.031, h, k == 2)
        if k == 1:
            for z in np.arange(0.102, h + rise - 0.039, 0.165):
                width = min(a, a * max(0, 1 - (z - h) / rise))
                if width > 0.023:
                    gbox(
                        "Lap",
                        (0, -b - 0.144, z),
                        (width * 2, 0.041, 0.152),
                        cream,
                        "White",
                    )
        for y in np.linspace(-b + 0.529, b - 0.529, 5):
            gbox("Tie", (0, y, h - 0.221), (a * 2, 0.187, 0.231), 0.736, "Oak")
        steeple(
            (0 if k != 0 else -2.94, -b + 1.113, h + rise * (0.73 if k else -0.08)),
            [2.113, 1.361, 1.794][k],
            k,
        )
        if stone:
            gbox(
                "Tower",
                (-2.94, -b + 1.113, 0.49 * h),
                (2.186, 2.216, h),
                0.677,
                "Earth",
            )
        ring(
            "Wheel",
            "Oak",
            (0, -b - 0.225, h - 0.731),
            0.808,
            umber,
            0.084,
            axis(pi / 2),
        )
        pole(
            "Wheel",
            "Lamp",
            (0, -b - 0.256, h - 0.731),
            (0, -b - 0.213, h - 0.731),
            0.792,
            honey,
            36,
        )
        for r in np.arange(12) * pi / 6:
            pole(
                "Rose",
                "Oak",
                (0, -b - 0.296, h - 0.731),
                (0.78 * cos(r), -b - 0.296, h - 0.731 + 0.78 * sin(r)),
                0.042,
                0.427,
            )
        gbox(
            "Hood",
            (0, -b - 0.544, 2.575),
            (2.697, 1.376, 0.152),
            0.716,
            "Pine",
            0.009,
            axis(0.182),
        )
        for s in [-1, 1]:
            gbox(
                "Pillar",
                (s * 1.159, -b - 1, 0.0 + 1.21),
                (0.146, 0.157, 2.42),
                ivory,
                "White",
            )
    light((0, -b - 1.109, 2.291), 0.865, warm, 0.339, 0.213)
    gbox(
        "Aisle",
        (0, -0.759, 0.004),
        (1.293, 9.598, 0.009),
        [wine, teal, wine, sea][k],
        "Cotton",
    )
    for s in [-1, 1]:
        gbox(
            "Selvedge",
            (s * 0.562, -0.759, 0.009),
            (0.039, 9.42, 0.002),
            honey,
            "Cotton",
        )
    platform(b, k)
    if k == 0:
        for y in [-4.664, -1.802, 1.206, 4.227]:
            for s in [-1, 1]:
                pole(
                    "Column",
                    "Earth",
                    (s * 3.844, y, 0),
                    (s * 3.844, y, 2.736),
                    0.221,
                    shade,
                    13,
                    0.179,
                )
                for z, r in [
                    (0.141, 0.306),
                    (0.264, 0.239),
                    (2.487, 0.295),
                    (2.656, 0.256),
                ]:
                    pole(
                        "Column",
                        "Earth",
                        (s * 3.844, y, z - 0.071),
                        (s * 3.844, y, z + 0.074),
                        r,
                        shade,
                        12,
                    )
            for j in range(25):
                t = pi * (j + 0.5) / 25
                gbox(
                    "Vault",
                    (3.844 * cos(t), y, 2.639 + 3.844 * sin(t)),
                    (0.428, 0.353, 0.526),
                    V(shade) * R(0.786, 1.017),
                    "Earth",
                    0.014,
                    roll(-t),
                )
    elif k == 1:
        for x in np.arange(-a + 0.21, a, 0.262):
            gbox("Lining", (x, b - 0.155, 1.983), (0.253, 0.036, 3.915), 0.977, "Pine")
    elif k == 2:
        with at((0, b - 0.141, 0)):
            courses(-2.113, 2.113, 0.127, 4.373, True)
    else:
        for s in [-1, 1]:
            for x in np.arange(0.947, 4.518, 0.219):
                gbox(
                    "Slat",
                    (x * s, b - 0.215, 2.577),
                    (0.119, 0.186, 5.162),
                    0.721,
                    "Oak",
                )
    gbox("Apron", (0, -b - 0.963, -0.016), (2.28, 1.962, 0.037), 0.762, "Wall")
    rows = np.linspace(-3.738, b - 3.328, 6)
    book((-a * 0.473 + 0.268, rows[1] + 0.031, 0.453), 0.264, "Missal", wine)
    bag((a * 0.493, rows[2] + 0.03, 0.454), 0.196)
    bottle((0.971, rows[3] + 0.078, 0.453))
    tissue((-1.312, rows[4] + 0.064, 0.453), 0.134)
    details.extend(
        [
            "Hymnal",
            "Reader",
            "Missal",
            "Tote",
            "VaseEast",
            "VaseWest",
            "Mic",
            "Candle",
            "Wax",
            "EntryFlowers",
            "Bottle",
            "Tissue",
        ]
    )
    stands.extend([[-0.162, -4.772, 180], [0.114, 1.083, 0], [1.861, -8.032, 180]])


def make_stone():
    church(0)


def make_timber():
    church(1)


def make_brick():
    church(2)


def make_concrete():
    church(3)
