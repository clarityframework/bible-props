"""Court, screens and movable furnishings. Design coordinate = one cubit."""

from sitekit import *


def hanging(s, center, across, width, height, bottom=0, mat="linen", fold=0.091):
    # Pin the two vertical seams, with a deeper festoon near the middle.
    normal = np.cross(across, Z)
    a, t = np.meshgrid(np.linspace(-0.5, 0.5, 21), np.linspace(0, 1, 6))
    sag = 0.13 * np.sin(pi * (a + 0.5)) ** 2 * t
    delta = fold * np.sin(10 * pi * a) * (1.2 - 0.23 * t) + 0.051 * np.sin(2 * pi * a)
    s.panel(
        center
        + (a * width)[..., None] * across
        + delta[..., None] * normal
        + (bottom + t * height - sag)[..., None] * Z,
        mat,
    )


def screen(s, y, width, height):
    first = len(s.parts)
    n = 30 if width > 12 else 20
    for i in range(n):
        x = (i + 0.5) * width / n - width / 2
        color = (
            "blue",
            "purple",
            "scarlet",
            "scarlet",
            "purple",
            "blue",
            "linen",
            "blue",
            "purple",
            "scarlet",
        )[i % 10]
        a, t = np.meshgrid(np.linspace(-0.5, 0.5, 7), np.linspace(0, 1, 8))
        z = t * height
        depth = (0.086 + 0.035 * t) * np.cos(a * tau)
        s.panel(np.stack([x + a * width / n, y + depth, z], -1), color)
        for up in (0.07, 0.911):
            for j in (0, 0.029):
                c = V([x, y, 0])
                path = [
                    c
                    + V(
                        [
                            d * width / n,
                            (0.086 + 0.035 * (up + j)) * cos(tau * d) - 0.01,
                            height * (up + j),
                        ]
                    )
                    for d in np.linspace(-0.5, 0.5, 7)
                ]
                s.line(path, 0.019, "plumage", 4)
        if i % 2 == 0:
            for side in (-1, 1):
                p = V([x, y - 0.15, height * 0.54])
                s.quad(
                    p + Z * 0.514,
                    p + side * 0.184 * X,
                    p - Z * 0.514,
                    p + side * 0.055 * X,
                    "plumage",
                )
                for k in range(4):
                    s.quad(
                        p + Z * (0.314 - 0.069 * k),
                        p + X * side * 0.21 + Z * (0.716 - 0.106 * k),
                        p + X * side * 0.19 + Z * (0.602 - 0.106 * k),
                        p + Z * (0.242 - 0.069 * k),
                        "linen",
                    )
    s.B(0, y - 0.129, height * 0.81, width, 0.026, 0.067, "plumage", 0.008)

    s.replace(first, "screen", y, width, height)


def fence(s):
    seq = [
        (V([-25, -50, 0]), X, 3, "east-left"),
        (V([-10, -50, 0]), X, 4, "east-entry"),
        (V([10, -50, 0]), X, 3, "east-right"),
        (V([25, -50, 0]), Y, 20, "side-north"),
        (V([25, 50, 0]), -X, 10, "west"),
        (V([-25, 50, 0]), -Y, 20, "side-south"),
    ]
    for p, v, n, key in seq:
        out = np.cross(v, Z)
        with s.group("cloth-" + key):
            if key == "east-entry":
                screen(s, -50, 20, 5)
            else:
                for i in range(n):
                    hanging(s, p + v * (i * 5 + 2.5), v, 5, 5)
        with s.group("post-" + key):
            for i in range(n):
                x, y, z = p + v * i * 5
                s.count("court-posts")
                s.B(x, y, 0, 0.413, 0.413, 0.386, "bronze")
                s.post(x, y, 0.383, 4.725, 0.103, "acacia", 9)
                s.post(x, y, 4.879, 0.234, 0.146, "silver", 10)
                s.rod(
                    p + v * i * 5 + 4.952 * Z,
                    p + v * (i + 1) * 5 + 4.952 * Z,
                    0.033,
                    "silver",
                    6,
                )
                if i % 2 == 0:
                    peg = p + v * 5 * i + out * 2.54
                    s.rod(peg, peg + 0.273 * Z, 0.05, "bronze", 6)
                    s.rod(p + v * 5 * i + 4.937 * Z, peg + 0.20 * Z, 0.019, "reed", 5)


def boards(s):
    for side in (-1, 1):
        with s.group("boards-" + ("north" if side > 0 else "south")):
            for i in range(20):
                x = side * 5.1
                y = (i + 0.5) * 1.5
                s.count("side-boards")
                s.B(x, y, 0.38, 0.2, 1.5, 9.62, "gold", 0.031)
                for d in (-0.4, 0.4):
                    s.B(x, y + d, 0, 0.136, 0.27, 0.38, "gold")
                    for sign in (-1, 1):
                        s.B(
                            x + sign * 0.107,
                            y + d,
                            0,
                            0.076,
                            0.53,
                            0.38,
                            "silver",
                            0.009,
                        )
                        s.B(
                            x,
                            y + d + sign * 0.202,
                            0,
                            0.138,
                            0.126,
                            0.38,
                            "silver",
                            0.009,
                        )
                    s.count("sockets")
        with s.group("bars"):
            for z, a, b in [
                (2, 0, 15),
                (2, 15, 30),
                (5, 0, 30),
                (8, 0, 15),
                (8, 15, 30),
            ]:
                s.rod([side * 4.91, a, z], [side * 4.91, b, z], 0.095, "gold")
                s.count("bars")
            for z in [2, 5, 8]:
                for j in range(10):
                    s.ring(
                        [side * 4.915, 1.5 + j * 3, z], Y, 0.119, 0.029, "gold", 10, 4
                    )
    with s.group("rear-boards"):
        for i in range(8):
            x = (i - 3.5) * 1.5
            s.B(x, 30.11, 0.38, 1.5, 0.22, 9.62, "gold", 0.028)
            s.count("rear-boards")
            for d in (-0.41, 0.41):
                s.B(x + d, 30.11, 0, 0.27, 0.141, 0.38, "gold")
                for sign in (-1, 1):
                    s.B(
                        x + d,
                        30.11 + sign * 0.112,
                        0,
                        0.076 + 0.454,
                        0.081,
                        0.38,
                        "silver",
                        0.008,
                    )
                    s.B(
                        x + d + sign * 0.202,
                        30.11,
                        0,
                        0.126,
                        0.143,
                        0.38,
                        "silver",
                        0.008,
                    )
                s.count("sockets")
    with s.group("bars"):
        for z, a, b in [(2, -5, 0), (2, 0, 5), (5, -5, 5), (8, -5, 0), (8, 0, 5)]:
            s.rod([a, 29.91, z], [b, 29.91, z], 0.093, "gold")
            s.count("bars")
    for y, n, key in [(0, 5, "front"), (20, 4, "veil")]:
        with s.group("support-" + key):
            for x in np.linspace(-4.56, 4.56, n):
                s.post(x, y, 0.276, 9.728, 0.143, "gold", 16)
                s.B(x, y, 0, 0.456, 0.453, 0.34, "bronze" if n == 5 else "silver")
                s.count(key + "-posts")
        with s.group("screen-" + key):
            screen(s, y - 0.277, 10, 10)


def covers(s):
    # Parameter distances follow the material around the two eaves.
    # Corners are presented as returns, not a textile dynamics simulation.
    for layer, (m, length, n, start) in enumerate(
        [
            ("linen", 28, 10, 0),
            ("goat", 30, 11, -2),
            ("ramskin", 30.19, 1, -2.097),
            ("hide", 30.31, 1, -2.18),
        ]
    ):
        w = 5.289 + layer * 0.089
        h = 10.05 + 0.087 * layer
        end = 30.246 + layer * 0.11
        with s.group("canopy-" + str(layer + 1)):
            for i in range(n):
                s.count("layer-" + str(layer + 1))
                a = start + i * 4
                b = a + 4 if n > 1 else end + 9.82 + 0.061 * layer
                # The doubled first width is returned along the underside.
                if layer == 1 and i == 0:
                    path = np.array([-2, -1, 0, 1, 2])
                    yy = abs(path)
                    drop = np.where(path < 0, 0.039, 0.0)
                else:
                    path = np.unique(
                        np.r_[
                            np.linspace(a, b, 6 if n > 1 else 26),
                            np.clip(end, a, b),
                            np.clip(end + h - 0.017, a, b),
                        ]
                    )
                    yy = np.minimum(path, end) + np.maximum(0, path - end - h + 0.017)
                    drop = np.clip(path - end, 0, h - 0.017)
                # Fold the two triangular halves of the gusset outwards.
                # Insert the diagonal and keep both runs isometric.
                knots = w + drop[(drop > 0) & (drop < length / 2 - w)]
                across = np.unique(
                    np.r_[
                        np.linspace(-length / 2, -w, 6),
                        np.linspace(-w, w, 13),
                        np.linspace(w, length / 2, 6),
                        knots,
                        -knots,
                    ]
                )
                x = np.clip(across, -w, w)
                down = np.maximum(abs(across) - w, 0)
                points = []
                for j, (y, d) in enumerate(zip(yy, drop)):
                    wave = 0.021 * sin(2 * pi * y / 1.81) * np.minimum(1, down)
                    extra = np.minimum(down, d)
                    xx = x + wave + np.sign(x) * extra * 0.6
                    yy1 = y + extra * 0.8
                    zz = h - np.maximum(down, d) - 0.011 * np.sin(3 * x)
                    points.append(np.stack((xx, yy1, zz), 1))
                s.panel(points, m)
                s.parts[-1].weave_shape = (len(yy), len(x), 3)
                if layer == 0:
                    s.parts[-1].corner = (across, down, drop)
            if layer < 2:
                with s.group("clasps-" + str(layer + 1)):
                    y = 20.0 if layer == 0 else 22.0
                    for v in np.linspace(
                        -length * 0.5 + 0.151, length * 0.5 - 0.151, 50
                    ):
                        d = max(abs(v) - w, 0)
                        p = V([np.clip(v, -w, w), y, h - d])
                        s.ring(
                            p,
                            X if d < 0.001 else Z,
                            0.074,
                            0.017,
                            "gold" if layer == 0 else "bronze",
                            7,
                            4,
                        )
                        for v0 in [-0.09, 0.09]:
                            s.rod(
                                p + Y * v0,
                                p + Y * (1.9 * v0),
                                0.022,
                                "blue" if layer == 0 else "goat",
                                5,
                            )
                        s.count("fasteners-" + str(layer + 1))
    first = len(s.parts)
    with s.group("woven"):
        for j in range(10):
            for x in (-3, 0, 3):
                c = V([x, 2 + 4 * j, 10.02])
                for sign in (-1, 1):
                    for k, m in enumerate(("scarlet", "purple", "blue")):
                        q = c + k * 0.173 * Y
                        s.quad(
                            q,
                            q + X * sign * 0.959 + 0.576 * Y,
                            q + X * sign * 0.957 + 0.721 * Y,
                            q + 0.135 * Y,
                            m,
                        )
                    s.quad(
                        c + 0.61 * Y,
                        c + sign * 0.19 * X,
                        c - 0.683 * Y,
                        c + 0.021 * X * sign,
                        "purple",
                    )
    s.replace(first, "embroidery")
    with s.group("tie-downs"):
        for j in range(7):
            for d in (-1, 1):
                a = V([7.88 * d, 4.87 * j, 0.138])
                s.rod(a, a - Z * 0.138, 0.06, "bronze", 6)
                s.rod(a, [5.58 * d, j * 4.87, 10.221], 0.026, "reed", 5)


def altar(s):
    with s.group("bronze-altar"):
        for d in (-1, 1):
            s.B(0, -32 + d * 2.41, 0, 5, 0.18, 3, "bronze", 0.045)
            s.B(d * 2.41, -32, 0, 0.18, 4.64, 3, "bronze", 0.045)
        for i in range(15):
            t = (i - 7) * 0.312
            s.B(t, -32, 1.42, 0.047, 4.64, 0.078, "bronze", 0.009)
            s.B(0, -32 + t, 1.35, 4.64, 0.047, 0.07, "bronze", 0.009)
    with s.group("altar-horns"):
        for d in (-1, 1):
            for a in (-1, 1):
                x = d * 2.37
                y = -32 + a * 2.37
                s.spin(
                    [x, y, 3],
                    Z,
                    [
                        (0, 0.206),
                        (0.14, 0.203),
                        (0.36, 0.137),
                        (0.57, 0.044),
                        (0.617, 0),
                    ],
                    "bronze",
                    13,
                )
                s.ring([d * 2.65, y, 1.55], Y, 0.185, 0.05, "bronze", 16, 6)
            s.rod([2.65 * d, -36.5, 1.55], [2.65 * d, -27.5, 1.55], 0.104, "bronze", 12)
        for i in range(7):
            t = i % 3
            s.rod(
                [-1.5, -33.5 + i * 0.444, 1.74 + t * 0.2],
                [1.5, -33 + i * 0.372, 1.69 + t * 0.2],
                0.212,
                "char",
                9,
            )
    with s.group("washstand"):
        s.spin(
            [0, -14, 0],
            Z,
            [
                (0, 1.034),
                (0.14, 1.134),
                (0.252, 1.107),
                (0.297, 0.725),
                (0.694, 0.646),
                (0.89, 0.551),
                (1.16, 0.623),
                (1.44, 1.27),
                (1.82, 1.43),
                (2.06, 1.46),
                (2.13, 1.506),
                (2.19, 1.476),
                (2.17, 1.356),
                (1.973, 1.339),
                (1.54, 1.084),
                (1.244, 0.52),
                (1.234, 0),
            ],
            "bronze",
            42,
        )
        s.spin([0, -14, 1.952], Z, [(0, 0), (0, 1.33)], "water", 40)
        for z, r in [(0.48, 0.71), (0.94, 0.569), (1.843, 1.43)]:
            s.ring([0, -14, z], Z, r, 0.042, "brass", 33, 6)


def cherub(s, p, side, h):
    mark = len(s.parts)
    s.oval(p + h * Z * 0.28, h * V([0.12, 0.163, 0.283]), "gold", n=12, b=8)
    s.oval(
        p + h * V([-0.081 * side, 0, 0.593]),
        h * V([0.12, 0.112, 0.143]),
        "gold",
        n=13,
        b=8,
    )
    for sign in (-1, 1):
        for i in range(6):
            u = i / 5
            start = p + h * V([0, sign * 0.115, 0.34 + 0.087 * u])
            end = p + h * V(
                [
                    -side * (0.52 + 0.206 * u),
                    sign * (0.36 - 0.21 * u),
                    0.724 + 0.271 * u,
                ]
            )
            s.rod(start, end, h * 0.073, "gold", 7, 0.014)

    s.replace(mark, "cherub", p, side, h)


def ark(s, x, y, z):
    with s.group("ark"):
        s.B(x, y, z, 2.5, 1.5, 1.5, "gold", 0.038)
    with s.group("cover"):
        s.B(x, y, z + 1.5, 2.5, 1.5, 0.088, "gold", 0.023)
    with s.group("ark-trim"):
        for side in (-1, 1):
            for upper in (0.078, 1.386):
                s.B(x, y + side * 0.755, z + upper, 2.53, 0.056, 0.064, "gold", 0.015)
                s.B(x + side * 1.239, y, z + upper, 0.076, 1.52, 0.065, "gold", 0.008)
            for dx in (-0.987, 0.987):
                s.ring(
                    [x + dx, y + 0.838 * side, z + 0.41], X, 0.111, 0.025, "gold", 18, 6
                )
            s.rod(
                [x - 2.328, y + side * 0.838, z + 0.41],
                [x + 2.328, y + side * 0.838, z + 0.41],
                0.063,
                "gold",
                12,
            )
            cherub(s, V([x + side * 0.919, y, z + 1.588]), side, 1.179)


def lamp(s, x, y, z=0, h=3.63, full=True):
    c = V([x, y, z])
    u = h / 3.63
    s.spin(
        c,
        Z,
        [
            (a * u, b * u)
            for a, b in [
                (0, 0),
                (0, 0.52),
                (0.08, 0.52),
                (0.213, 0.367),
                (0.298, 0.184),
                (0.43, 0.121),
                (0.57, 0.061),
                (3.212, 0.061),
            ]
        ],
        "gold",
        16,
    )
    for k in range(1, 4):
        start = 2.434 - 0.563 * k
        s.oval(c + Z * start * u, [0.125 * u, 0.125 * u, 0.174 * u], "gold", n=10, b=5)
        for d in (-1, 1):
            p = []
            for a in np.linspace(0, pi * 0.5, 10):
                p.append(
                    c
                    + u
                    * V(
                        [
                            d * 0.517 * k * sin(a),
                            0,
                            start + (3.196 - start) * (1 - cos(a)),
                        ]
                    )
                )
            s.line(p, 0.053 * u, "gold", 8)
            if full:
                for j in (3, 6, 8):
                    s.oval(p[j], [0.093 * u, 0.094 * u, 0.124 * u], "gold", n=8, b=4)
    for k in range(-3, 4):
        p = c + u * V([k * 0.517, 0, 3.174])
        s.spin(
            p,
            Z,
            [
                (a * u, b * u)
                for a, b in [
                    (0, 0.068),
                    (0.065, 0.116),
                    (0.139, 0.126),
                    (0.18, 0.084),
                    (0.235, 0.154),
                    (0.308, 0.21),
                    (0.378, 0.232),
                    (0.407, 0.232),
                    (0.408, 0.157),
                    (0.35, 0),
                ]
            ],
            "gold",
            13 if full else 8,
        )
        s.fire(p + Z * 0.363 * u, 0.213 * u)
        if full:
            s.count("lights")
        elif k != 0:
            s.lights.pop()


def furnishings(s):
    with s.group("table"):
        s.B(3.37, 12, 1.387, 2, 1, 0.113, "gold", 0.027)
        for d in (-1, 1):
            for a in (-1, 1):
                s.post(3.37 + d * 0.895, 12 + a * 0.402, 0, 1.389, 0.068, "gold", 10)
            s.B(3.37, 12 + d * 0.459, 1.181, 1.91, 0.07, 0.196, "gold", 0.013)
    with s.group("bread"):
        for d in (-1, 1):
            for k in range(6):
                s.oval(
                    [3.37 + d * 0.433, 12, 1.556 + k * 0.102],
                    [0.356, 0.357, 0.061],
                    "reed",
                    n=12,
                    b=5,
                )
    with s.group("incense"):
        s.B(0, 17, 0, 1, 1, 2, "gold")
    with s.group("incense-rim"):
        for d in (-1, 1):
            s.B(0, 17 + d * 0.479, 1.86, 1.053, 0.078, 0.146, "gold")
            for a in (-1, 1):
                s.post(0.456 * d, 17 + a * 0.452, 1.96, 0.26, 0.081, "gold", 8, 0.039)
    with s.group("seven-light"):
        lamp(s, -3.211, 12, 0, 3.76)
    ark(s, 0, 25, 0)


def camp(s):
    with s.group("pastoral-camp"):
        for row in range(4):
            for j in range(-5, 6):
                x = j * 18 + s.rng.uniform(-3, 3)
                y = 65 + row * 16 + s.rng.uniform(-3, 3)
                w = s.rng.uniform(4, 7)
                d = s.rng.uniform(3, 4.5)
                h = s.rng.uniform(4.26, 6.314)
                m = ("goat", "hide", "ramskin", "fleece")[s.rng.integers(4)]
                s.panel(
                    [
                        [
                            [
                                x + t * w,
                                y + r * d,
                                h * (1 - 0.47 * abs(t) ** 0.77) - 0.37 * (1 - r * r),
                            ]
                            for t in (-1, -0.54, 0, 0.54, 1)
                        ]
                        for r in (-1, 0, 1)
                    ],
                    m,
                )
                for sign in [-1, 1]:
                    s.quad(
                        [x + sign * w, y - d, 0],
                        [x + sign * w, y + d, 0],
                        [x + sign * w, y + d, h * 0.53],
                        [x + sign * w, y - d, h * 0.53],
                        m,
                    )
                    s.post(x, y + sign * d, 0, h, 0.092, "acacia", 6)
                    for k in [-1, 1]:
                        s.rod(
                            [x + w * sign, y + k * d, h * 0.53],
                            [x + sign * (w + 1.57), y + k * d * 1.28, 0],
                            0.038,
                            "reed",
                            4,
                        )
                s.B(x, y + d, 0, 2 * w, 0.08, h * 0.53, m, 0)
                s.count("camp")


def tent(cubit=0.4572, seed=8):
    s = Court("tent", cubit, seed)
    s.ground("sinai", 116, 138, 638)
    fence(s)
    boards(s)
    covers(s)
    altar(s)
    furnishings(s)
    camp(s)
    s.at("outside", (66, -105, 51), (0, 2.5, 2), 72)
    s.at("inside", (1.64, 1.28, 4.18), (-0.19, 14.8, 3.84), 78, 1.845)
    s.at("ark", (3.87, 21.34, 3.10), (0, 25, 1.41), 56, 1.85)
    s.at("light", (0.544, 6.63, 2.75), (-3.062, 12, 2.13), 58, 0.55)
    s.at("altar", (7.71, -42.56, 6.36), (0, -30.6, 1.93), 58)
    s.at("entry", (9, -61, 5), (0, -50, 2.76), 70)
    s.at("weave", (1.8, 4, 3.69), (0, 10.699, 9.386), 78, 2.0)
    s.at("court", (19, -46.3, 15.18), (-1, -7, 3), 61)
    return s.finish((5.24, -31, 0))
