"""Interpretive building ensembles. Units are metres. No imported meshes."""

from sitekit import *
from words import bless, tablets


def waterway(s, x, w, reed):
    with s.group("bank"):
        # A low retaining bank and a raised water sheet meet along both edges.
        s.B(x, 0, 0.0, w, 117, 0.065, "water", 0)
        for sign in (-1, 1):
            u = x + sign * w / 2
            s.B(u, 0, 0, 0.58, 117, 0.28, "mud" if reed else "chalk")
            for y in np.arange(-46, 49, 7.26):
                if s.rng.random() > 0.23:
                    s.palm(
                        u + sign * s.rng.uniform(0.65, 2.8),
                        y,
                        0,
                        s.rng.uniform(5.14, 10.49),
                    )
            for i in range(78 if reed else 17):
                p = V(
                    [
                        u + sign * s.rng.uniform(-0.78, 0.38),
                        s.rng.uniform(-37, 32),
                        0.05,
                    ]
                )
                for j in range(9):
                    a = 2.397 * j
                    end = p + V(
                        [0.415 * cos(a), 0.415 * sin(a), s.rng.uniform(0.621, 1.61)]
                    )
                    d = 0.057 * V([-sin(a), cos(a), 0])
                    s.quad(
                        p - d * 0.48,
                        end - 0.25 * Z - d,
                        end,
                        end - 0.25 * Z + d,
                        "rush" if j % 2 else "meadow",
                    )
                if i % 2 == 0:
                    s.rod(p, p + 1.61 * Z, 0.023, "rush", 5)
                    s.rod(p + 1.42 * Z, p + 1.815 * Z, 0.048, "oak", 5)
        for i in range(230):
            p = V([x + s.rng.uniform(-0.466, 0.466) * w, s.rng.uniform(-49, 45), 0.071])
            d = X * s.rng.uniform(0.135, 1.42)
            s.quad(p - d, p - 0.023 * Y, p + d, p + 0.013 * Y, "aqua")


def stores(s, late):
    with s.group("magazines"):
        for j in range(4):
            for k in range(7):
                x = 16.96 + 4.73 * j
                y = -13.51 + 5.51 * k
                if late and j < 2:
                    s.wall(x, y - 2.16, 0, 4.53, 3.56, 1.06, 2.054, 0.43, "mud")
                    s.B(x, y, 0, 4.53, 3.99, 3.59, "mud")
                    a, t = np.meshgrid(np.linspace(0, pi, 15), [-2.38, 2.25])
                    s.panel(
                        np.stack(
                            (x + 2.265 * np.cos(a), y + t, 3.56 + np.sin(a) * 1.436), 2
                        ),
                        "sandy",
                    )
                    for side in (-2.373, 2.23):
                        s.panel(
                            [
                                np.stack(
                                    (
                                        x + 2.265 * np.cos(a[0]),
                                        y + side + 0 * a[0],
                                        3.56 + np.sin(a[0]) * h,
                                    ),
                                    1,
                                )
                                for h in (0, 1.436)
                            ],
                            "mud",
                        )
                else:
                    s.spin(
                        [x, y, 0],
                        Z,
                        [
                            (0, 2.18),
                            (2.305, 2.012),
                            (3.23, 1.72),
                            (3.88, 1.286),
                            (4.36, 0.52),
                            (4.52, 0.472),
                            (4.52, 0.339),
                            (4.17, 0.315),
                        ],
                        "mud",
                        17,
                    )
                    s.B(x, y - 2.056, 0, 0.768, 0.297, 0.76, "cedar")
                    s.ring([x, y, 3.029], Z, 1.81, 0.063, "reed", 17, 4)
                s.count("granaries")
    with s.group("brick-yard"):
        for j in range(2):
            s.B(1.56 + j * 6.29, -17, 0, 5.21, 4.84, 0.134, "clay")
            for side in (-1, 1):
                s.B(1.56 + j * 6.29 + side * 2.54, -17, 0, 0.18, 4.81, 0.352, "mud")
                s.B(1.56 + j * 6.29, -17 + side * 2.36, 0, 5.23, 0.18, 0.352, "mud")
        for j in range(14):
            for i in range(13):
                x = -13.52 + j * 0.582
                y = -18 + i * 0.415
                s.B(x, y, 0, 0.411, 0.211, 0.137, "mud" if i > 5 else "clay", 0.021)
                s.count("bricks")
        for i in range(6):
            x = -5.17 + i * 0.929
            y = -15.302
            for a in (-1, 1):
                s.B(x + a * 0.237, y, 0, 0.048, 0.289, 0.151, "oak")
                s.B(x, y + a * 0.13, 0, 0.674, 0.043, 0.151, "oak")
            s.B(x, y + 0.428, 0, 0.453, 0.22, 0.132, "clay")
        for j in range(4):
            s.courses(-10, -11.61 + j * 0.226, 0, 4, 0.22, 0.77, "sandy", 0.42, 0.14)


def papyrus(s, x, y, h, open_bell):
    p = V([x, y, 0])
    s.spin(
        p,
        Z,
        [
            (0, 0.947),
            (0.325, 0.951),
            (0.404, 0.804),
            (0.61, 0.663),
            (h - 0.26, 0.541),
            (h, 0.493),
        ],
        "cream",
        20,
    )
    for k, (z, l, r, m) in enumerate(
        [
            (0.434, 0.816, 0.717, "porphyry"),
            (0.565, 0.898, 0.676, "turq"),
            (0.816, 0.909, 0.685, "lapis"),
            (1.028, 1.277, 0.679, "reed"),
            (h - 2.314, h - 2.16, 0.582, "red"),
            (h - 2.11, h - 1.774, 0.579, "turq"),
            (h - 1.74, h - 1.57, 0.572, "blue"),
        ]
    ):
        s.post(x, y, z, l - z, r, m, 18)
    if open_bell:
        level = [h - 1.51, h - 1.173, h - 0.693, h - 0.462, h - 0.378]
        radius = [0.558, 0.686, 1.02, 1.234, 1.27]
    else:
        level = [h - 1.51, h - 0.996, h - 0.717, h - 0.447, h - 0.378]
        radius = [0.557, 0.865, 0.789, 0.628, 0.602]
    for i in range(18):
        a = np.linspace(i * tau / 18, (i + 1) * tau / 18, 3)
        r = V(radius)[:, None] * V([1, 1.037, 1])
        s.panel(
            np.stack(
                (x + np.cos(a) * r, y + np.sin(a) * r, V(level)[:, None] + 0 * r), 2
            ),
            ("turq", "blue", "green")[i % 3],
        )
        a = (i + 0.5) * tau / 18
        v = V([cos(a), sin(a), 0])
        t = np.cross(Z, v)
        q = p + Z * 1.29 + v * 0.68
        s.quad(
            q - 0.082 * t,
            q + v * 0.006 + 1.324 * Z,
            q + 0.082 * t,
            q - 0.174 * Z,
            "green" if i % 2 else "lapis",
        )
    s.post(x, y, h - 0.377, 0.123, radius[-1] * 1.021, "reed", 20)
    s.B(x, y, h - 0.254, 1.445, 1.445, 0.254, "porphyry")
    s.count("columns")


def egypt(late=False, seed=8):
    s = Court("egypt1250" if late else "egypt1450", 1.0, seed)
    s.ground("nile", 62, 61, 280)
    waterway(s, -28, 14.2, True)
    stores(s, late)
    h = 10 if late else 7.55
    with s.group("hypostyle"):
        s.paving(0, 9, 0, 29, 31, "chalk", 2.95)
        for x in (-10.68, -5.53, -2.64, 2.64, 5.53, 10.68):
            tall = abs(x) < 4
            ht = h + 2.45 * tall
            for j in range(5):
                papyrus(s, x, 1.71 + j * 4.982, ht, tall or not late)
            s.B(x, 11.83, ht, 1.538, 25.9, 0.717, "sandstone")
        for t in (-1, 1):
            s.B(t * 8.855, 11.7, h + 0.712, 11.24, 25.83, 0.521, "cream")
            s.B(t * 14.455, 11.7, 0, 0.67, 25.43, h + 0.75, "sandstone")
            s.B(t * 3.322, 11.7, h + 0.951, 0.355, 25.431, 0.436, "red")
            for j in range(39):
                s.B(
                    t * 3.32, -0.692 + j * 0.638, h + 1.38, 0.357, 0.114, 1.902, "cream"
                )
            s.B(t * 8.64, -1.55, 0, 12.04, 1.72, h + 1.521, "cream")
            s.replace(-1, "inscribe", t, h)
            for z in (0.496, h + 0.49, h + 0.918):
                s.B(t * 8.64, -2.51, z, 12.31, 0.28, 0.24, "red" if z < 1 else "lapis")
            for x in (4.19, 8.44, 12.63):
                bless(s, t * x, -2.459, 3.22, 1.151)
        for t in (-1, 1):
            for j in range(3):
                papyrus(s, t * (3.682 + 4.83 * j), -5.60, h * 0.821, not late)
            s.B(8.36 * t, -4, h * 0.821, 13.121, 5.12, 0.614, "sandstone")
            s.B(8.36 * t, -6.57, h * 0.821, 13.22, 0.171, 0.185, "turq")
        s.B(0, 11.82, h + 3.144, 7.345, 26.04, 0.561, "sandstone")
        s.B(0, -1.111, h - 0.49, 5.99, 2.614, 1.116, "sandstone")
        s.B(0, -2.487, h + 0.173, 5.82, 0.212, 0.22, "lapis")
        s.B(0, 24.19, 0, 29, 0.647, h + 1.355, "cream")
        s.replace(-1, "inscribe", 0, h)
        for i in range(4):
            s.B(
                0, 21.96, 0.235 * i, 6.75 - i * 0.71, 4.62 - i * 0.56, 0.235, "porphyry"
            )
        s.B(0, 21.45, 0.94, 1.716, 1.24, 1.52, "gold")
        s.B(0, 22.15, 0.94, 1.716, 0.34, 3.15, "gold")
        bless(s, 0, 23.731, 5.01, 1.958)
    s.at("outside", (-27.9, -38.85, 11.54), (1.26, -0.346, 3.63), 66)
    s.at("inside", (-0.52, 0.401, 1.77), (0.36, 11.54, 4.86), 79, 1.225)
    s.at("words", (4.56, -4.71, 4.44), (4.19, -2.459, 3.789), 71, 1.17)
    s.at("yard", (-5.64, -19.17, 1.38), (-5, -14.91, 0.21), 74)
    s.at("bank", (-24.58, -18.7, 2.3), (-18.63, -9, 2.333), 68)
    return s.finish((2.701, -4, 0))


foreign = {"egypt1450": egypt, "egypt1250": lambda seed=8: egypt(True, seed)}


def tiles(s, x, y, z, w, h, m="lapis", pitch=0.69):
    # Four sloped edges at each joint and a slightly irregular face depth.
    n = max(1, round(h / (pitch * 0.464)))
    k = max(1, round(w / pitch))
    p = []
    f = []
    for j in range(n):
        a = (
            np.arange(k + 1) / k
            if j % 2 == 0
            else np.r_[0, (np.arange(k) + 0.5) / k, 1]
        )
        for lo, hi in zip(a, a[1:]):
            x0 = x - w * 0.5 + w * lo + 0.004
            x1 = x - w * 0.5 + w * hi - 0.004
            z0 = z + h * j / n + 0.004
            z1 = z + h * (j + 1) / n - 0.004
            d = s.rng.uniform(0.014, 0.035)
            i = len(p)
            for b, t in ((0.0, 0.0), (0.012, -d)):
                p.extend(
                    [
                        [x0 + b, y + t, z0 + b],
                        [x1 - b, y + t, z0 + b],
                        [x1 - b, y + t, z1 - b],
                        [x0 + b, y + t, z1 - b],
                    ]
                )
            for q in range(4):
                r = (q + 1) % 4
                f.extend([[i + q, i + r, i + r + 4], [i + q, i + r + 4, i + q + 4]])
            f.extend([[i + 4, i + 5, i + 6], [i + 4, i + 6, i + 7]])
    s.add(p, f, m)


def relief(s, x, y, z, d, u, lion):
    first = len(s.parts)

    # Model raised courses in profile, oriented towards the road.
    def p(a, b, t=0.056):
        return V([x + d * a * u, y - u * t, z + u * b])

    def polygon(v, m, t=0.056):
        pts = [p(a, b, t) for a, b in v]
        s.add(pts, [[0, i, i + 1] for i in range(1, len(v) - 1)], m)

    def stroke(v, m, w=0.019, t=0.098):
        s.line([p(a, b, t) for a, b in v], u * w, m, 5)

    m = "glaze" if lion else "honey"
    legs = [
        (-0.784, -1.115, -1.207),
        (-0.543, -0.756, -0.382),
        (0.49, 0.381, 0.304),
        (0.601, 0.947, 1.127),
    ]
    for j, (a, b, c) in enumerate(legs):
        polygon(
            [
                (a - 0.162, 1.011),
                (b - 0.061, 0.542),
                (c - 0.041, 0.117),
                (c + 0.114, 0.087),
                (c + 0.087, 0.177),
                (b + 0.062, 0.584),
                (a + 0.181, 1.043),
            ],
            "brass" if j in (1, 2) else m,
            0.041,
        )
        polygon(
            [
                (c - 0.045, 0.139),
                (c + 0.061, 0.129),
                (c + 0.156, 0.052),
                (c - 0.047, 0.046),
            ],
            "onyx",
            0.061,
        )
    polygon(
        [
            (-1, 1.153),
            (-0.811, 1.344),
            (-0.204, 1.288),
            (0.339, 1.362),
            (0.704, 1.503),
            (0.877, 1.234),
            (0.683, 0.802),
            (0.423, 0.723),
            (-0.154, 0.807),
            (-0.655, 0.867),
            (-0.963, 0.739),
        ],
        m,
    )
    polygon(
        [(0.291, 1.224), (0.977, 1.741), (1.245, 1.52), (0.793, 0.894), (0.584, 0.802)],
        m,
        0.064,
    )
    polygon(
        [
            (0.793, 1.51),
            (0.914, 1.788),
            (1.15, 1.802),
            (1.481, 1.473),
            (1.402, 1.347),
            (1.134, 1.348),
            (0.917, 1.411),
        ],
        m,
        0.075,
    )
    if lion:
        for i in range(7):
            a = 0.244 + 0.063 * i
            polygon(
                [
                    (a, 1.272 + 0.051 * i),
                    (a + 0.28, 1.511 + 0.049 * i),
                    (a + 0.209, 0.752 + 0.059 * i),
                ],
                "honey" if i % 2 else "bronze",
                0.078 + i * 0.002,
            )
        stroke([(1.165, 1.438), (1.39, 1.422), (1.468, 1.477)], "onyx", 0.024)
        polygon([(0.864, 1.648), (0.833, 1.818), (0.971, 1.751)], "honey", 0.119)
    else:
        stroke([(1.18, 1.371), (1.42, 1.41)], "onyx", 0.016)
        stroke([(0.802, 1.577), (0.637, 1.75), (0.879, 1.67)], "glaze", 0.034)
        for j in range(6):
            stroke(
                [
                    (0.583 + j * 0.037, 1.251 + j * 0.064),
                    (0.832 + j * 0.028, 1.104 + j * 0.038),
                ],
                "brass",
                0.023,
            )
        for j in range(4):
            a = -0.756 + j * 0.112
            stroke(
                [
                    (a, 1.194),
                    (a + 0.073, 1.194),
                    (a + 0.082, 1.128),
                    (a + 0.01, 1.128),
                    (a, 1.194),
                ],
                "lapis",
                0.012,
            )
        for j in range(2):
            for k in range(3):
                a = -0.752 + 0.456 * k + 0.091 * j
                stroke(
                    [(a, 0.912 + j * 0.169), (a + 0.437, 0.906 + j * 0.169)],
                    "brass",
                    0.011,
                    0.099,
                )
        for dx in (0, 0.14):
            stroke(
                [
                    (0.894 + dx, 1.674),
                    (0.975 + dx, 1.821),
                    (1.219 + dx, 1.932),
                    (1.272 + dx, 2.08),
                ],
                "glaze",
                0.032,
            )
        stroke(
            [(-0.812, 1.303), (-0.209, 1.253), (0.183, 1.292), (0.544, 1.419)],
            "lapis",
            0.033,
        )
    s.oval(p(1.16, 1.615, 0.103), V([0.041, 0.024, 0.047]) * u, "onyx", n=7, b=4)
    stroke(
        [
            (-0.85, 1.269),
            (-1.144, 1.166),
            (-1.216, 0.927),
            (-1.296, 0.557),
            (-1.46, 0.419),
        ],
        m,
        0.039,
    )
    polygon([(-1.468, 0.457), (-1.365, 0.446), (-1.527, 0.191)], "brass", 0.117)
    s.count("lions" if lion else "bulls")
    if s.root == "babylon":
        s.replace(first, "old-relief")


def merlons(s, x, y, z, w, m):
    n = round(w / 1.44)
    for j in range(n):
        for t in range(3):
            s.B(
                x + w * ((j + 0.5) / n - 0.5),
                y,
                z + t * 0.299,
                1.081 - t * 0.256,
                1.08,
                0.299,
                m,
                0.011,
            )


def babylon(seed=8):
    s = Court("babylon", 1.0, seed)
    s.ground("babylon", 70, 77, 351)
    waterway(s, 26, 9.76, False)
    with s.group("procession"):
        s.paving(0, -10, 0, 12.47, 53, "stone", 1.76)
        for sign in (-1, 1):
            s.B(5.683 * sign, -14, 0, 1.58, 29, 0.063, "porphyry")
            s.B(6.922 * sign, -15.25, 0, 0.878, 26.5, 2.016, "deep")
            s.B(6.922 * sign, -15.25, 2.016, 1.05, 26.5, 0.244, "honey")
            for j in range(8):
                y = -26 + j * 3.187
                first = len(s.parts)
                relief(s, 0, 0, 0.32, sign, 0.807, True)
                R = rz(-sign * pi / 2)
                for q in s.parts[first:]:
                    q.p[:] = q.p @ R.T + [sign * 6.48, y, 0]
                    q.n[:] = q.n @ R.T
    with s.group("gateway"):
        for t in (-1, 1):
            x = t * 7.21
            s.B(x, 2.922, 0, 7.58, 6.0, 14.11, "deep")
            tiles(s, x, -0.088, 0, 7.58, 14.11)
            s.replace(-1, "front-bricks", t)
            s.B(t * 14.89, 3.19, 0, 7.78, 3.88, 8.26, "lapis")
            tiles(s, t * 14.89, 1.239, 0, 7.78, 8.26, "deep")
            s.replace(-1, "side-bricks", t)
            merlons(s, x, 0.443, 14.11, 7.58, "lapis")
            merlons(s, t * 14.89, 1.76, 8.26, 7.78, "deep")
            for side in (-1, 1):
                for k, m in enumerate(("honey", "turq", "glaze")):
                    s.B(
                        x + side * (3.728 - 0.122 * k),
                        -0.149,
                        0.28,
                        0.12,
                        0.163,
                        13.47,
                        m,
                        0.008,
                    )
            for z in (0.32, 3.227, 6.194, 9.093, 12.162, 13.66):
                for k, m in enumerate(("glaze", "honey", "turq")):
                    s.B(x, -0.151, z + 0.101 * k, 7.57, 0.157, 0.105, m, 0.01)
            for j in range(4):
                for x0 in (x - 1.671, x + 1.671):
                    relief(s, x0, -0.132, 0.94 + j * 2.95, -t, 0.944, j % 2 == 1)
            for x0 in np.linspace(x - 3.056, x + 3.056, 8):
                for i in range(8):
                    a = tau * i / 8
                    s.oval(
                        [x0 + 0.23 * sin(a), -0.234, 13.011 + 0.23 * cos(a)],
                        [0.072, 0.054, 0.175],
                        "glaze",
                        ry(a),
                        n=6,
                        b=4,
                    )
                s.oval([x0, -0.217, 13.011], [0.151, 0.071, 0.151], "honey", n=7, b=4)
        s.archway(0, 3, 0, 6.032, 3.42, 4.43, "deep", 35)
        s.B(0, 3, 9.462, 6.84, 4.43, 2.721, "lapis")
        tiles(s, 0, 0.776, 9.462, 6.84, 2.72, "lapis")
        for k in range(3):
            r = 3.44 + 0.225 * k
            color = ("turq", "glaze", "honey")[k]
            for t in (-1, 1):
                s.B((r + 0.108) * t, 0.675, 0, 0.22, 0.343, 6.034, color, 0.012)
            for a in np.linspace(0, pi, 33)[:-1]:
                v = lambda b, r: [r * cos(b), 0.58, 6.032 + r * sin(b)]
                s.quad(
                    v(a, r),
                    v(a, r + 0.213),
                    v(a + pi / 32, r + 0.213),
                    v(a + pi / 32, r),
                    color,
                )
        tablets(s, 0, 0.713, 10.738, False, 0.709)
        merlons(s, 0, 1.34, 12.18, 6.84, "lapis")
    with s.group("hall"):
        s.wall(0, 18, 0, 34, 11, 7.36, 7.94, 1.42, "baked")
        s.B(0, 31, 11, 35, 27, 0.74, "cedar")
        s.B(0, 44, 0, 34, 1.87, 11, "deep")
        s.paving(0, 31, 0, 34, 25, "stone", 3.1)
        for t in (-1, 1):
            s.B(16.91 * t, 31, 0, 1.144, 27, 11, "baked")
            for i in range(8):
                x = t * (2.62 + 1.721 * i)
                s.B(x, 42.826, 0, 0.378, 0.567, 10.93, "turq")
                for a in (-1, 1):
                    for j in range(4):
                        s.rod(
                            [x, 42.481, 6.51],
                            [x + 0.82 * a, 42.408, 7.472 + 0.831 * j],
                            0.113,
                            "glaze",
                            6,
                            0.032,
                        )
            for j in range(4):
                relief(s, t * (3.75 + j * 3.61), 42.392, 0.67, -t, 1.115, True)
        for z in (3.226, 3.508, 10.361):
            s.B(0, 42.451, z, 32.81, 0.85, 0.214, "honey")
        for j in range(7):
            s.B(0, 39, j * 0.163, 7.42 - 0.57 * j, 6.516 - 0.439 * j, 0.163, "porphyry")
        s.B(0, 39.111, 1.141, 2.16, 1.63, 1.363, "gold")
        s.B(0, 39.951, 1.142, 2.16, 0.254, 3.666, "gold")
        for y in range(20, 44, 2):
            s.B(0, y, 10.45, 33, 0.624, 0.586, "cedar")
        tablets(s, 0, 42.23, 5.623, False, 0.557)
    s.at("outside", (1.521, -25.26, 6.119), (0, 1.53, 7.127), 68)
    s.at("inside", (4.069, 23.69, 2.69), (0, 40.79, 4.324), 79, 2.538)
    s.at("bull", (9.16, -4.231, 2.135), (8.882, -0.181, 1.916), 56)
    s.at("words", (0.134, -4.365, 10.78), (0, 0.69, 11.12), 65, 1.1)
    s.at("canal", (22.149, -12.89, 4.744), (13.25, 3.072, 4.33), 74)
    return s.finish((2.45, -1.91, 0.001))


foreign["babylon"] = babylon


def double_bull(s, x, y, turned):
    # Opposed foreparts take the ends of two beam runs. Use a mould
    # with flutes cut directly into the shaft to keep the vertex count down.
    c = V([float(x), float(y), 0])
    R = rz(pi * 0.5 if turned else 0)
    s.spin(
        c,
        Z,
        [(0, 1.487), (0.403, 1.479), (0.501, 1.028), (0.751, 1.066), (1.051, 0.776)],
        "slate",
        18,
    )
    a = np.linspace(0, tau, 53)
    flute = 0.822 + 0.033 * np.cos(a * 26)
    r = V([1, 0.811])[:, None] * flute
    s.panel(
        c
        + np.stack(
            (np.cos(a) * r, np.sin(a) * r, V([0.812, 14.78])[:, None] + 0 * r), 2
        ),
        "marble",
        True,
    )
    s.spin(
        c,
        Z,
        [
            (14.53, 0.741),
            (14.936, 1.057),
            (15.451, 1.302),
            (15.71, 0.889),
            (16.635, 0.721),
            (17.218, 1.173),
            (17.347, 1.146),
        ],
        "chalk",
        16,
    )
    s.B(x, y, 17.347, 1.85, 1.627, 1.082, "marble", 0.042, R)
    mark = len(s.parts)
    for a in (-1, 1):

        def at(t, b, h):
            return c + R @ V([a * t, b, h])

        for b in (-1, 1):
            s.rod(
                at(2.311, b * 0.423, 19.61),
                at(2.473, b * 0.794, 20),
                0.147,
                "slate",
                6,
                0.012,
                caps=False,
            )
            s.rod(
                at(0.973, b * 0.606, 18.377),
                at(2.074, b * 0.566, 18.307),
                0.201,
                "slate",
                6,
                0.169,
                caps=False,
            )
            s.oval(
                at(1.002, b * 0.511, 17.792), (0.391, 0.345, 0.469), "chalk", R, 7, 4
            )
        s.oval(at(1.05, 0, 18.782), (1.255, 0.761, 0.704), "marble", R, 10, 6)
        s.oval(at(2.107, 0, 19.132), (0.612, 0.706, 0.864), "marble", R, 10, 6)
        s.oval(at(2.651, 0, 19.013), (0.333, 0.51, 0.371), "marble", R, 9, 5)
        for b in (-1, 1):
            s.oval(at(2.383, b * 0.61, 19.319), (0.126, 0.105, 0.105), "slate", R, 7, 4)
            s.rod(
                at(2.074, b * 0.545, 19.552),
                at(1.931, b * 0.97, 19.66),
                0.166,
                "slate",
                6,
                0.044,
            )
    s.replace(mark, "capital", x, y, turned)
    s.count("columns")


def susa(seed=8):
    s = Court("susa", 1.0, seed)
    s.ground("babylon", 86, 94, 375)
    with s.group("terrace"):
        s.B(0, 21, -0.411, 103, 86, 0.421, "chalk")
        s.paving(0, -35, 0, 97, 35, "stone", 4.55)
        for a in (-1, 1):
            s.B(a * 41, -38, 0, 11.1, 38, 7.319, "baked")
            for y in (-50, -29.41):
                s.palm(33.1 * a, y, 0, 9.11)
            s.B(a * 38, 57, 0, 18, 22, 20, "cream")
        s.B(0, 58, 0, 58, 1, 20, "deep")
        tiles(s, 0, 57.47, 0, 58, 11, "turq", 1.094)
        for j in range(16):
            relief(s, (j - 7.5) * 3.588, 57.31, 1.13, 1 if j < 8 else -1, 1.12, True)
        for z in (0.667, 3.801, 7.55, 10.75):
            for j, m in enumerate(["turq", "glaze", "honey", "deep"]):
                s.B(0, 57.317, z + j * 0.199, 58, 0.36, 0.205, m, 0.01)
        for x in (-21, -11, 0, 11, 21):
            tablets(s, x, 57.19, 5.156, True, 1.006)
    with s.group("central-36"):
        coords = np.linspace(-24.21, 24.21, 6)
        for x in coords:
            for y in coords:
                double_bull(s, x, 29 + y, False)
            s.B(x, 19, 19.445, 1.895, 78, 0.707, "cedar")
            s.B(0, 29 + x, 20.081, 94, 1.443, 0.92, "cedar")
    with s.group("porches-36"):
        for x in coords:
            for j in range(2):
                double_bull(s, x, -4.936 - 9.267 * j, False)
                for a in (-1, 1):
                    double_bull(s, a * (33.331 + 9.267 * j), 29 + x, True)
        for a in (-1, 1):
            for j in range(2):
                s.B(a * (33.331 + 9.267 * j), 29, 19.471, 1.822, 58, 0.709, "cedar")
        for y in (-4.936, -14.203):
            s.B(0, y, 20.083, 58, 1.448, 0.927, "cedar")
    with s.group("roof"):
        s.B(0, 29, 20.983, 95, 58, 0.37, "cedar")
        s.B(0, -9.75, 20.983, 58, 19.51, 0.37, "cedar")
        for j, m in enumerate(("deep", "honey", "turq")):
            s.B(0, -19.497, 21.27 + 0.272 * j, 58.632, 0.683, 0.289, m, 0.011)
        for a in (-1, 1):
            s.B(38.41 * a, -9.6, 0, 18.76, 19.52, 18.41, "cream")
            tiles(s, 38.41 * a, -19.39, 0.15, 18.76, 6.918, "lapis", 0.852)
            for i in range(4):
                relief(s, (31.54 + i * 4.54) * a, -19.51, 1.85, -a, 1.391, True)
            tablets(s, 38.41 * a, -19.44, 8.439, True, 1.25)
    s.at("outside", (18, -78, 8.368), (0, -7.443, 9.168), 77)
    s.at("inside", (-1.756, 4.616, 2.271), (0, 54, 12.142), 83, 2.742)
    s.at("words", (38.29, -29, 8.492), (38.41, -19.44, 9.096), 67)
    s.at("capital", (7.171, -21.604, 17.771), (4.842, -14.203, 18.175), 55, 4.622)
    return s.finish((-3.056, -20.144, 0.011))


foreign["susa"] = susa
