"""A nine-post, six-strip tent. Reusable cloth, fire and tether modules."""

from math import sin, cos, pi
import numpy as np
from gear import V, X, Y, Z, rz, rx, ry, bag, saddle, bundle, cart, staff, water

W = 6.4
D = 6 * 0.6858


def shelter(s, p, fine=True):
    # Black hair strips run along the long axis. Tension is highest above the posts.
    def canopy(u, v):
        h = (
            2.413
            - 0.638 * abs(v)
            - 0.103 * u * u
            - 0.175 * np.sin(pi * u) ** 2
            - 0.08 * np.sin(pi * v) ** 2
        )
        h += 0.009 * np.sin(44 * v + u * 4) + 0.014 * np.cos(17 * v - 12 * u)
        return p + np.stack([u * W / 2, v * D / 2, h], axis=-1)

    u, v = np.meshgrid(
        np.linspace(-1, 1, 41 if fine else 19), np.linspace(-1, 1, 25 if fine else 13)
    )
    top = canopy(u, v)
    s.panel(top, "night")
    for k in range(7):
        pts = top[k * (4 if fine else 2)]
        s.panel(np.stack([pts + Z * 0.007, pts + Z * 0.014 + Y * 0.024]), "fleece")
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            t = canopy(float(a), float(b))
            s.rod(t - Z * (t[2] - p[2] + 0.042), t, 0.048, "pine", 8)
            if a == b == 0:
                continue
            q = t - 0.073 * Z
            edge = p + X * a * (W / 2 + 1.203) + Y * b * (D / 2 + 0.978)
            if fine:
                s.rod(t - Z * 0.083, t + Z * 0.049, 0.063, "cedar", 10)
                s.ring(q, X, 0.071, 0.012, "straps", 10, 4)
            s.rod(edge - 0.126 * Z, edge + 0.189 * Z + X * a * 0.043, 0.031, "oak", 6)
            s.rope(q, edge + Z * 0.114, 0.013, 0.027)
    for k, edge in enumerate(
        [top[-1], top[:, 0], top[:, -1], top[:, top.shape[1] // 2]]
    ):
        i = np.linspace(0, 1, len(edge))
        if k == 3 and not fine:
            continue
        a, b = np.meshgrid(i, np.linspace(0, 1, 13 if fine else 5))
        z = (1 - b) * edge[None, :, 2] + b * (p[2] + 0.063 + 0.028 * np.cos(a * 31))
        pts = np.broadcast_to(edge, (len(b), len(edge), 3)).copy()
        pts[:, :, 2] = z
        axis = 1 if k == 0 else 0
        pts[:, :, axis] += (
            0.089 * np.cos(a * 41) + 0.041 * np.sin(23 * a + b * 4)
        ) * np.sin(b * pi)
        s.panel(pts, "goat" if k != 3 else "band")
        if fine:
            delta = Y * 0.006 if k == 0 else X * 0.006
            for n in (2, 9, 11):
                band = np.stack([pts[n], pts[n] + 0.04 * Z])
                for d in [-1, 1]:
                    s.panel(band + delta * d, "dye" if n != 9 else "straw")
    if fine:
        for k in [-1, 1]:
            c = p + X * k * 1.561 + Y * 0.072
            s.B(c + 0.019 * Z, 2.518, 3.67, 0.038, "dye", 0.005)
            for a in (-1, 1):
                for i in (0, 1, 2, 4):
                    s.B(
                        c + X * (1.164 - 0.051 * i) * a + 0.041 * Z,
                        0.032,
                        3.593,
                        0.006,
                        "dune" if i < 2 else "teal",
                        0.002,
                    )
            s.bulb(c + 0.951 * Y + Z * 0.171, [1.073, 0.461, 0.142], "straw", q=0.44)
            s.bulb(
                c + X * 0.594 * k + 0.876 * Y + 0.356 * Z, [0.379, 0.26, 0.099], "linen"
            )
            s.B(
                p + X * 1.604 * k - Y * D * 0.5 + Z * 1.413, 3.129, 0.028, 0.214, "band"
            )
            for i in range(27):
                x = (i + 0.5) * 3.126 / 27
                s.rod(
                    p + X * k * x - Y * D * 0.5 + Z * 1.342,
                    p
                    + X * k * (x + 0.008)
                    - Y * (D * 0.5 + 0.008)
                    + Z * s.r(1.146, 1.256),
                    0.009,
                    "flax",
                    4,
                )


def fire(s, p, rich):
    idx = len(s.lights) + 1
    s.node = "hearth-" + str(idx)
    s.bulb(p + 0.031 * Z, [0.566, 0.55, 0.043], "char")
    for t in np.linspace(0, 2 * pi, 13, endpoint=False):
        s.bulb(
            p + V([0.533 * cos(t), 0.53 * sin(t), 0.086]),
            [0.132, 0.119, 0.114],
            s.rng.choice(["basalt", "cobble", "slate"]),
            rz(t),
            0.71,
            7,
        )
    for k in range(7):
        a = rz(k * 2.4)[:, 0]
        s.rod(p + 0.432 * a + 0.082 * Z, p - 0.056 * a + 0.257 * Z, 0.049, "burnt", 7)
    s.node = "flame-" + str(idx)
    s.lights.append(p + Z * 0.389 - Y * 0.276 - X * 0.115)
    for k in range(17 if rich else 5):
        q = p + V([s.r(-0.195, 0.195), s.r(-0.161, 0.16), s.r(0.087, 0.239)])
        h = s.r(0.134, 0.396)
        t, a = np.meshgrid(
            np.linspace(0, 1, 10), np.linspace(0, pi * 2, 10), indexing="ij"
        )
        radial = (
            h * (0.051 + 0.172 * np.sin((0.166 + 0.812 * t) * pi)) * (1 - t) ** 0.74
        )
        xx = q[0] + radial * np.cos(a) + 0.034 * np.sin(8 * t + k) * t
        yy = q[1] + radial * np.sin(a) + 0.027 * np.sin(9 * t + k) * t
        s.panel(np.stack([xx, yy, q[2] + h * t], 2), "lamp", True)
    s.node = "wood"
    if rich:
        for a in [-1, 1]:
            s.rod(p + X * a * 0.76, p + X * a * 0.64 + Z * 0.995, 0.03, "pine")
        s.rod(p - X * 0.781 + Z * 0.95, p + X * 0.781 + Z * 0.95, 0.033, "cedar")
        for a in [-1, 1]:
            s.rod(p + Z * 0.95, p + X * a * 0.191 + Z * 0.739, 0.007, "iron")
        s.spin(
            p + Z * 0.456,
            Z,
            [
                (0, 0),
                (0.031, 0.123),
                (0.108, 0.199),
                (0.209, 0.177),
                (0.281, 0.159),
                (0.291, 0.174),
                (0.289, 0.146),
                (0.194, 0.154),
                (0.126, 0),
            ],
            "iron",
            18,
        )


def ties(s, p):
    s.node = "tether"
    for j in (-1, 0, 1):
        x = p + j * 2.03 * X
        s.rod(x - 0.129 * Z, x + 0.995 * Z, 0.061, "cedar", 10)
        for k in range(4):
            s.ring(x + Z * (0.826 + k * 0.022), Z, 0.061, 0.014, "line", 12, 5)
        if j < 1:
            s.rope(x + 0.888 * Z, x + 2.03 * X + 0.888 * Z, 0.022, 0.119)
        s.rope(x + 0.842 * Z, x - 0.96 * Y + 0.04 * Z, 0.012, 0.241)
        s.ring(x - 0.966 * Y + 0.046 * Z, Z, 0.221, 0.013, "line", 18, 5)
    a = p - 0.886 * Y - X * 0.75
    s.B(a + Z * 0.18, 1.12, 0.467, 0.356, "oak")
    s.B(a + Z * 0.358, 1.122, 0.492, 0.046, "wicker")


def family(s):
    p = V([-5.731, 11.632, 0])
    s.node = "goat-hair"
    shelter(s, p)
    s.tents.append(p)
    fire(s, p - 4.51 * Y, True)
    ties(s, V([5.3, 16, 0]))
    s.node = "loads"
    for i in range(13):
        q = p + V(
            [-2.513 + 0.435 * (i % 4), -2.793 - 0.43 * ((i // 4) % 2), 0.369 * (i // 8)]
        )
        bag(s, q, s.r(0.171, 0.222), s.rng.choice(["tow", "linen", "hide", "flax"]))
    s.node = "saddle"
    saddle(s, V([-2.394, 6.749, 0]))
    s.node = "staff"
    staff(s, V([-2.975, 6.919, 0]))
    s.rope(V([-2.916, 6.919, 0.745]), V([-2.717, 6.777, 0.751]), 0.013, 0.018, "straps")
    s.node = "water"
    water(s, V([-3.198, 6.68, 0]), 1.19)
    s.node = "carry"
    bundle(s, V([-3.17, 6.26, 0]))
    s.node = "cart"
    cart(s, V([3.367, 8.629, 0]))


def many(s):
    proto = "black-tent"
    s.node = proto
    shelter(s, V([0.0, 0.0, 0.0]), False)
    s.copies[proto] = []
    for row in range(5):
        for col in range(10):
            k = row * 10 + col
            c = V(
                [
                    (col - 4.5) * 11.6
                    + (1.746 if col > 4 else -1.746)
                    + s.r(-0.51, 0.51),
                    -5 + row * 10.2 + s.r(-0.59, 0.56),
                    0,
                ]
            )
            s.copies[proto].append((c, s.r(-0.175, 0.182), s.r(0.861, 1.041)))
            s.tents.append(c)
            if k in (3, 5, 6, 14, 18, 22, 25, 31, 37, 44):
                fire(s, c - 4.331 * Y, False)
            s.node = "stored"
            for _ in range(2):
                bag(s, c + V([s.r(-2, -0.61), -2.514, 0]), 0.27, "flax", False)
    ties(s, V([12.0, -0.51, 0.0]))
    s.node = "loaded"
    cart(s, V([-10.845, -12.0, 0.0]), False)
