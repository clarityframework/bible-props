"""Rest places beside the roads. All doors and thresholds use open space."""

from math import sin, cos, pi
import numpy as np
from gear import V, X, Y, Z, rz, ry, rx, water, staff, bag, bundle, cart
from ways import boulder
from stone import hull_faces


def slabwall(s, c, w, d, h, m, rows, cols):
    for j in range(rows):
        x = np.linspace(-w / 2, w / 2, cols + 1)
        x[1:-1] += s.r(-0.095, 0.095, cols - 1) + (0.113 if j % 2 else -0.113)
        for a, b in zip(x, x[1:]):
            p = c + V([0.5 * (a + b), 0, h * (j + 0.5) / rows])
            s.B(p, b - a - 0.005, d + s.r(-0.023, 0.038), h / rows - 0.005, m, 0.019)


def inn(s):
    p = V([-6.655, 9.651, 0])
    s.node = "wayhouse"
    for j in (-1, 1):
        slabwall(s, p + 2.488 * j * X, 3.94, 0.455, 3.461, "ashlar", 10, 5)
        s.B(
            p + j * 4.235 * X + 3.331 * Y + Z * 1.726,
            0.415,
            6.627,
            3.452,
            "ashlar",
            0.033,
        )
        s.B(
            p + j * 1.755 * X - 1.918 * Y + Z * 1.27, 0.158, 0.154, 2.54, "cedar", 0.014
        )
        s.B(
            p + j * 3.771 * X - 1.918 * Y + Z * 1.27, 0.158, 0.154, 2.54, "cedar", 0.014
        )
        s.B(p + j * 0.583 * X + Z * 0.955, 0.118, 0.519, 1.91, "worn", 0.012)
        s.B(
            p + j * 2.76 * X - 0.801 * Y + 0.217 * Z, 2.833, 0.839, 0.434, "worn", 0.016
        )
    s.B(p + Y * 6.846 + Z * 1.715, 8.88, 0.462, 3.43, "clay")
    s.B(p + Y * 3.517 + Z * 3.571, 9.142, 7.621, 0.263, "mud", 0.012)
    s.B(p + Z * 2.014, 1.67, 0.459, 0.207, "cedar", 0.007)
    s.B(p + Z * 2.79, 1.045, 0.442, 1.343, "ashlar", 0.008)
    for i in range(17):
        s.B(
            p + X * (i - 8) * 0.531 + Y * 3.07 + Z * 3.399,
            0.116,
            7.11,
            0.115,
            "cedar",
            0.008,
        )
    for i in range(20):
        s.B(
            p + X * (i - 9.5) * 0.445 + 0.114 * Y + Z * 3.862,
            0.443,
            0.239,
            0.315,
            "mud",
            0.018,
        )
    s.B(p - 1.914 * Y + Z * 2.559, 8.753, 0.149, 0.14, "oak")
    for k in range(12):
        x, y = np.meshgrid(np.linspace(0, 1, 6), np.linspace(0, 1, 11))
        z = (
            2.859
            - 0.208 * y
            - 0.144 * np.sin(y * pi)
            - 0.051 * np.sin(x * pi)
            + 0.014 * np.sin(42 * x + y)
        )
        s.panel(
            p + np.stack([-4.398 + (k + x) * 0.733, -y * 2.22, z], axis=2),
            "flax" if k % 4 != 1 else "dye",
        )
    for j in range(6):
        bag(
            s,
            p + V([s.r(-3.78, -1.92), s.r(-1.03, -0.654), 0.434]),
            s.r(0.146, 0.218),
            "straw",
            False,
        )
    bundle(s, p + V([2.381, -0.743, 0.434]))
    water(s, p + V([1.764, -0.812, 0.434]))


def gate(s):
    p = V([0, 21.113, 0])
    s.node = "gate"
    for j in [-1, 1]:
        slabwall(s, p + X * 10.32 * j, 16.44, 1.919, 6.11, "ashlar", 13, 14)
        s.B(p + V([j * 4.917, -0.754, 3.71]), 4.355, 3.57, 7.42, "mud", 0.029)
        slabwall(
            s, p + V([j * 4.917, -2.713, 0]), 4.521, 0.503, 7.412, "wallrock", 16, 5
        )
        s.B(p + V([j * 4.917, -1.091, 7.374]), 4.661, 4.122, 0.246, "worn", 0.034)
        for k in range(4):
            s.B(
                p + V([j * (3.064 + k * 1.216), -2.765, 7.802]),
                0.573,
                0.517,
                0.632,
                "coping",
                0.033,
            )
        for k in range(9):
            s.B(
                p + V([j * (7.715 + 1.226 * k), -0.706, 6.381]),
                0.542,
                0.502,
                0.624,
                "ashlar",
                0.023,
            )
        for k in range(7):
            s.B(
                p + V([j * 2.337, 0, 0.456 * (k + 0.5)]),
                0.468,
                2.366,
                0.45,
                "chalk",
                0.02,
            )
    for k in range(19):
        coords = [
            p + V([r * cos(t), y, 3.192 + r * sin(t)])
            for y in (-1.192, 1.192)
            for t in ((k + 0.009) * pi / 19, (k + 0.991) * pi / 19)
            for r in (2.105, 2.622)
        ]
        a = V(coords)
        s.add(a, hull_faces(a), "arch")
    for sign in [-1, 1]:
        for k in range(10):
            lo = k * 0.26
            hi = lo + 0.26
            x0 = np.sqrt(max(0, 2.62**2 - lo**2))
            x1 = np.sqrt(max(0, 2.62**2 - hi**2))
            pts = V(
                [
                    p + V([sign * x, y, 3.192 + z])
                    for y in (-0.997, 0.997)
                    for z, u in [(lo, x0), (hi, x1)]
                    for x in (u, 2.773)
                ]
            )
            s.add(pts, hull_faces(pts), "ashlar")
    s.B(p + Z * 5.933, 5.784, 2.042, 0.243, "coping", 0.013)
    s.node = "inspection"
    c = V([4.52, 11.212, 0])
    for x in (-1.191, 1.191):
        for y in [-1.18, 1.18]:
            s.B(c + V([x, y, 1.206]), 0.142, 0.14, 2.413, "pine")
        s.B(c + V([x, 0.017, 1.034]), 0.128, 2.435, 0.114, "oak")
        s.B(c + V([x, 0.017, 2.412]), 0.128, 2.761, 0.114, "oak")
    s.B(c + Z * 2.576, 2.971, 2.71, 0.214, "reed")
    for i in range(31):
        s.rod(
            c + V([0.091 * (i - 15), -1.419, 2.694]),
            c + V([0.091 * (i - 15), 1.416, 2.694]),
            0.051,
            "straw",
            6,
        )
    s.B(c + Z * 0.745 - Y * 0.927, 2.387, 0.608, 0.081, "cedar")
    for i in (-1, 1):
        s.B(c + V([i * 0.892, -0.917, 0.357]), 0.155, 0.505, 0.711, "oak")
    for j in (0, 1):
        bag(s, c + V([j * 0.293, -0.966, 0.793]), 0.131, "wicker")
    s.B(c + V([-1.337, -1.171, 1.931]), 0.142, 2.376, 0.112, "pine", 0.011, rx(1.18))
    s.B(c + V([-1.669, -1.161, 1.411]), 0.132, 0.142, 2.832, "oak")
    s.rod(
        c + V([-1.75, -1.224, 0.371]), c + V([-2.123, -1.224, 3.995]), 0.054, "pine", 9
    )
    for x in [-2.472, 2.438]:
        for j in range(4):
            a = V([x, 12.133 + j * 1.897, 0])
            s.rod(a, a + Z * 0.915, 0.064, "oak", 8)
            if j < 3:
                s.rope(a + Z * 0.811, a + Z * 0.811 + 1.897 * Y, 0.019, 0.103)


def queue(s):
    colors = ["dye", "indigo", "flax", "pale", "fleece", "teal", "hide"]
    for i in range(9):
        s.node = "queue-" + str(i + 1)
        p = V([s.r(1.149, 1.693), 6.397 + 1.512 * i, 0])
        m = colors[i % 7]
        h = s.r(0.922, 1.058)
        s.spin(
            p,
            Z,
            V(
                [
                    (0.121, 0),
                    (0.114, 0.249),
                    (0.303, 0.227),
                    (0.859, 0.166),
                    (1.022, 0.205),
                    (1.303, 0.198),
                    (1.372, 0.226),
                    (1.433, 0.087),
                    (1.449, 0),
                ]
            )
            * h,
            m,
            13,
        )
        s.bulb(p + Z * 1.553 * h, [0.116, 0.118, 0.161], "skin")
        s.bulb(p + Z * 1.656 * h, [0.135, 0.149, 0.093], colors[-1 - i % 7], q=0.608)
        s.ring(p + Z * 0.954 * h, Z, 0.198, 0.021, "straps", 11, 4)
        for d in (-1, 1):
            a = p + X * 0.084 * d + Y * (i % 2 - 0.5) * d * 0.13
            s.bulb(a + Z * 0.063, [0.079, 0.143, 0.06], "straps")
            s.rod(a + 0.035 * Z, a + 0.255 * Z, 0.048, "skin", 7)
            q = p + X * 0.19 * d + Z * 1.318 * h
            e = p + X * 0.267 * d + Z * 1.035 * h
            w = e + Y * 0.254
            s.rod(q, e, 0.077, m, 9)
            s.rod(e, w, 0.045, "skin", 8)
            s.bulb(w, [0.044, 0.072, 0.043], "skin")
        if i % 2 == 0:
            bundle(s, p - Y * 0.217 + Z * 0.986 * h, 0, 0.418)
        else:
            water(s, p + X * 0.304 + Z * 0.714, 0.714)
    s.node = "loaded-cart"
    cart(s, V([1.618, 1.375, 0]), False)


def ford(s):
    s.node = "river"
    u, v = np.meshgrid(np.linspace(-144, 144, 259), np.linspace(-1, 1, 42))
    y = 32 + 1.58 * np.sin(u * 0.161) + v * 8.274
    z = (
        -0.309
        + 0.012 * np.sin(4.37 * u + 7.24 * v)
        + 0.007 * np.cos(12.36 * v - 3.19 * u)
    )
    s.panel(np.stack([u, y, z], 2), "water")
    for k in range(27):
        x = s.r(-8.7, 9.517)
        y = (25.54 if k % 2 else 38.386) + 1.58 * sin(0.161 * x)
        if abs(x) > 2:
            s.plant("reed", x, y, s.r(0.8, 1.844))
    s.node = "jetty"
    for j in range(17):
        s.B([0, 23.941 + j * 0.315, 0.034], 2.407, 0.308, 0.068, "cedar", 0.006)
    for x in (-1.041, 1.041):
        for y in (26.7, 28.76, 35.373, 36.71):
            s.rod([x, y, -1.116], [x, y, 0.457], 0.071, "pine")
        s.B([x, 27.71, -0.066], 0.155, 2.773, 0.148, "oak")
    for j in range(16):
        s.B([0, 35.033 + j * 0.298, 0.034], 2.392, 0.292, 0.068, "cedar", 0.005)
    c = V([0, 31.987, -0.143])
    s.node = "ferry"
    for x in (-0.811, 0, 0.811):
        s.rod(
            c + X * x - Y * 2.545 - Z * 0.124,
            c + X * x + Y * 2.545 - Z * 0.124,
            0.179,
            "burnt",
            12,
        )
    for i in range(21):
        s.B(c + Y * (i - 10) * 0.252 + Z * 0.089, 2.352, 0.245, 0.074, "pine", 0.007)
    for i in (-1, 1):
        s.B(c + X * 1.107 * i + Z * 0.21, 0.118, 5.266, 0.159, "oak", 0.009)
        for j in (-1, 1):
            s.rod(
                c + V([i * 1.085, j * 2.522, 0]),
                c + V([i * 1.085, j * 2.522, 0.963]),
                0.044,
                "cedar",
            )
        s.rope(
            c + V([i * 1.085, -2.522, 0.89]),
            c + V([i * 1.085, 2.522, 0.89]),
            0.017,
            0.183,
        )
    s.rod(c + V([0.881, -1.861, 0.21]), c + V([0.981, 1.561, 0.196]), 0.026, "reed")
    for sign in (-1, 1):
        q = V([-1.871, 32 + sign * 8.222, 0])
        s.rod(q - Z * 0.48, q + Z * 1.357, 0.106, "cedar")
    s.rope(V([-1.871, 23.778, 1.271]), V([-1.871, 40.222, 1.271]), 0.022, 0.669)
    s.rope(c + V([-1.085, 0.062, 0.693]), V([-1.871, 32, 0.603]), 0.027, 0.083)


def oasis(s):
    s.node = "spring-fed"
    r, t = np.meshgrid(np.linspace(0, 1, 19), np.linspace(0, pi * 2, 57))
    s.panel(
        np.stack(
            [
                -6.58 + r * 5.21 * np.cos(t),
                10.16 + r * 7.26 * np.sin(t),
                -0.319 + 0.012 * np.cos(r * 7 + t * 5),
            ],
            2,
        ),
        "tealpool",
    )
    for j in range(18):
        a = s.r(0, pi * 2)
        x = -6.58 + 4.22 * cos(a)
        y = 10.16 + 6.044 * sin(a)
        s.plant("reed", x, y, s.r(0.81, 1.425))
    for x, y, h in [
        (-9.924, 6.267, 8.714),
        (-2.494, 14.451, 9.32),
        (-2.71, 5.778, 6.938),
    ]:
        s.plant("palm", x, y, h)
    s.node = "empty-well"
    p = V([3.849, 7.611, 0])
    for j in range(-7, 4):
        for k in range(15):
            a = (k + 0.5 * (j % 2)) * pi * 2 / 15
            s.B(
                p + V([0.788 * cos(a), 0.788 * sin(a), 0.187 * (j + 0.5)]),
                0.237,
                0.319,
                0.183,
                s.rng.choice(["chalk", "wallrock", "ashlar"]),
                0.014,
                rz(a),
            )
    s.spin(
        p - 1.221 * Z, Z, [(0, 0), (0, 0.691), (0.071, 0.691), (0.071, 0)], "silt", 25
    )
    for a in [-1, 1]:
        s.rod(p + X * a * 1.267, p + X * a * 1.267 + Z * 2.11, 0.083, "oak")
    s.rod(p - X * 1.456 + Z * 1.979, p + X * 1.456 + Z * 1.979, 0.075, "cedar")
    for j in range(15):
        s.ring(p + X * (j - 7) * 0.027 + Z * 1.979, X, 0.08, 0.015, "line", 13, 5)
    s.rod(p + Y * 0.082 + Z * 0.09, p + Y * 0.082 + Z * 1.989, 0.014, "line")
    water(s, p + Y * 1.063 + X * 0.65)
    s.node = "heaped-stones"
    p = V([3.998, 13.116, 0])
    for j in range(4):
        n = 11 - j
        for i in range(n):
            a = 2 * pi * i / n + j * 0.612
            q = p + V(
                [
                    cos(a) * (0.691 - 0.062 * j),
                    sin(a) * (0.662 - 0.062 * j),
                    j * 0.224 + 0.121,
                ]
            )
            boulder(
                s,
                q,
                [0.275, 0.216, 0.236],
                s.rng.choice(["slate", "basalt", "chalk", "worn"]),
            )
    for k in range(4):
        boulder(
            s,
            p + V([0.166 * cos(k * pi / 2), 0.166 * sin(k * pi / 2), 0.808]),
            [0.286, 0.222, 0.169],
            "basalt",
        )
    s.node = "grave"
    c = V([3.887, 17.93, 0])
    s.bulb(c, [0.761, 1.431, 0.419], "silt", q=0.726, n=16)
    for a in (-1, 1):
        for j in range(8):
            boulder(
                s,
                c + V([0.671 * a, (-3.5 + j) * 0.316, 0.109]),
                [0.149, 0.216, 0.188],
                "tuff",
            )
        s.B(
            c + Y * a * 1.221 + Z * (0.43 if a > 0 else 0.19),
            0.571,
            0.176,
            0.861 if a > 0 else 0.381,
            "chalk",
            0.025,
        )


def extras(s):
    if s.key == "spring":
        oasis(s)
    if s.key == "ferry":
        ford(s)
    if s.key == "post":
        inn(s)
        gate(s)
        queue(s)
