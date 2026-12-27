"""Dining layout in local coordinates. The edge is origin, +Y points to the feet."""

from math import pi, cos, sin
import numpy as np
from mesh import V, X, Y, Z, rz, ry, rx, unit
from wares import Place, platter, flatbread, herbs, light, tower, cup, jug


def layouts(z):
    for i in range(5):
        yield V([(i - 2) * 0.88, 1.22, z]), 0.0, 0.88
    for side in (-1, 1):
        for i in range(4):
            yield V([side * 2.20, 0.48 - 0.92 * (i + 0.5), z]), -side * pi / 2, 0.92


def table(s, p, R, w):
    x, y = R[:, 0], R[:, 1]
    c = p - y * 0.37
    s.B(c + Z * 0.279, w - 0.003, 0.74, 0.042, "acacia", 0.004, R)
    for i in (-1, 1):
        for j in (-1, 1):
            foot = c + x * i * (w * 0.5 - 0.0745) + y * j * (0.37 - 0.071)
            s.B(foot + 0.129 * Z, 0.076, 0.076, 0.258, "cedar", 0.004, R)
    for q in [-0.315, -0.301, 0.301, 0.315]:
        s.B(c + q * y + Z * 0.3004, w - 0.012, 0.004, 0.00073, "oak", 0, R)
    return p + Z * 0.3


def couch(s, p, R, w, i):
    x, y = R[:, 0], R[:, 1]
    c = p + 1.055 * y
    s.B(c + Z * 0.095, w - 0.062, 1.981, 0.061, "cedar", 0.007, R)
    for a in (-1, 1):
        for b in (-1, 1):
            s.B(
                c + x * a * (w * 0.5 - 0.098) + y * b * 0.91 + Z * 0.03225,
                0.092,
                0.094,
                0.0645,
                "oak",
                0.005,
                R,
            )
    s.round(c + 0.178 * Z, [0.5 * w - 0.021, 0.991, 0.0525], "tow", R, 0.31, 20)
    u, t = np.meshgrid(np.linspace(-1, 1, 17), np.linspace(-1, 1, 29), indexing="ij")
    xd = u * (0.5 * w - 0.018)
    yd = t * 0.999
    wrinkles = 0.0034 * np.cos(u * 12 + 5 * t + i) * np.sin(19 * t + u * 4)
    drop = 0.065 * np.abs(t) ** 16 + 0.068 * np.abs(u) ** 10
    z = 0.234 + wrinkles - drop
    quilt = c + xd[:, :, None] * x + yd[:, :, None] * y + z[:, :, None] * Z
    s.panel(quilt, "linen" if i % 3 else "flax")
    ink = ["teal", "red", "dye", "indigo"][i % 4]
    for j in (2, 4, 24, 26):
        k = quilt[:, j, :] + Z * 0.0019
        s.panel(np.stack([k, k + y * (0.014 if j % 2 == 0 else 0.009)], axis=1), ink)
    s.round(
        p + y * 0.461 + Z * 0.286 - x * 0.124,
        [0.224, 0.147, 0.059],
        ink,
        R @ rz(0.06),
        0.54,
        17,
    )
    for a in (-1, 1):
        q = p + y * 1.768 + Z * 0.236 + x * a * (w * 0.5 - 0.083)
        s.line([q, q - 0.097 * y, q - 0.12 * y - 0.064 * Z], 0.004, "flax", 5)


def setting(s, p, angle, w, i):
    R = rz(angle)
    x, y = R[:, 0], R[:, 1]
    t = table(s, p, R, w)
    rich = i in (1, 2, 6, 7, 11)
    c = t - 0.047 * x - 0.302 * y
    b = platter(s, c, 0.153, False, "slip" if i % 3 else "baked")
    flatbread(s, b + 0.001 * Z, 0.115, rich)
    cup(s, t + 0.241 * x - 0.203 * y, angle + 0.1, n=28 if rich else 16)
    if i % 2 == 0 or i == 1:
        loc = platter(s, t + 0.16 * x - 0.553 * y, 0.137, True, "pitcher")
        herbs(s, loc, rich)
    if i in [1, 3, 6, 8, 10, 12]:
        base = t - 0.254 * x - 0.565 * y
        s.spin(
            base,
            Z,
            [
                (0, 0),
                (0, 0.072),
                (0.014, 0.071),
                (0.033, 0.039),
                (0.048, 0.023),
                (0.126, 0.019),
                (0.145, 0.04),
                (0.156, 0.044),
                (0.172, 0.045),
                (0.172, 0),
            ],
            "bronze",
            16,
        )
        light(s, base + 0.172 * Z, angle - 1.14)
    if i in [0, 7, 9]:
        jug(s, t - 0.259 * x - 0.554 * y, angle + pi)
    return c


def service(seed=16):
    s = Place("service", seed)
    c = V([0, 0.19, 0])
    s.node = "serving-board"
    s.B([0, 0.249, -0.023], 1.277, 1.24, 0.046, "acacia", 0.008)
    s.node = "breads"
    flatbread(s, platter(s, c, 0.153), 0.107)
    s.node = "winecup"
    cup(s, V([0.232, 0.12, 0]), -0.087)
    s.node = "greens"
    herbs(s, platter(s, V([-0.283, 0.24, 0]), 0.129, True, "pitcher"))
    s.node = "waterjug"
    jug(s, V([0.179, 0.39, 0]), 0.11)
    s.node = "lucerna"
    light(s, V([-0.069, 0.425, 0]), -0.24)
    tower(s, V([-0.486, -0.187, 0]), 0.419)
    tower(s, V([0.492, -0.221, 0]), 0.288)
    return s


def fit(p, angle):
    R = rz(angle)

    def loc(a, b, h):
        return p + R @ V([a, b, h])

    return dict(
        head=loc(-0.086, 0.186, 0.606),
        shoulder=loc(0.062, 0.357, 0.523),
        elbow=loc(0.111, 0.114, 0.382),
        wrist=loc(0.052, -0.115, 0.362),
        hand=loc(0.002, -0.181, 0.351),
        toe=loc(0.07, 1.90, 0.294),
    )


def figures(hall):
    f = Place("scale", 51)
    for j, (p, angle, w) in enumerate(hall.bays):
        R = rz(angle)
        x, y = R[:, 0], R[:, 1]
        f.node = "scale-" + str(j + 1)
        c = fit(p, angle)
        skin = "blond" if j % 3 else "skin"
        cloth = ["indigo", "milk", "amber", "teal", "pale", "dye"][j % 6]
        if cloth == "amber":
            cloth = "cloth"

        def pair(a, b, r, t, mat):
            f.rod(a, b, r, mat, 12, end=t)
            f.round(b, [t] * 3, mat, n=12, q=0.99)

        # Weight rests on the left side. The free arm reaches over the edge.
        shoulder = c["shoulder"]
        trunk = p - 0.062 * x + 0.421 * y + 0.465 * Z
        pelvis = p + 0.007 * x + 0.906 * y + 0.372 * Z
        pair(trunk, pelvis, 0.172, 0.144, cloth)
        f.round(trunk, [0.177, 0.174, 0.184], cloth, R, 0.95)
        pair(trunk, c["head"], 0.062, 0.06, skin)
        f.round(c["head"], [0.095, 0.114, 0.132], skin, R, 0.91, 20)
        f.round(
            c["head"] + 0.031 * y + 0.057 * Z, [0.101, 0.112, 0.086], "um", R, 0.83, 16
        )
        f.round(
            c["head"] - 0.108 * y - 0.003 * Z, [0.016, 0.026, 0.024], skin, R, 0.87, 10
        )
        f.round(
            c["head"] - 0.083 * y - 0.044 * Z, [0.071, 0.046, 0.064], "um", R, 0.86, 12
        )
        for sign in [-1, 1]:
            eye = c["head"] + x * sign * 0.039 - y * 0.108 + Z * 0.021
            f.round(eye, [0.012, 0.004, 0.006], "char", R, 0.98, 8)
        pair(shoulder, c["elbow"], 0.067, 0.045, cloth)
        pair(c["elbow"], c["wrist"], 0.045, 0.024, skin)
        f.round(c["hand"], [0.038, 0.068, 0.021], skin, R @ rz(-0.4), 0.73, 14)
        for k in range(4):
            a = c["hand"] - 0.043 * y + x * (k - 1.5) * 0.016
            pair(a, a - 0.048 * y - 0.021 * x, 0.0076, 0.0063, skin)
        q = trunk - 0.102 * x
        left = p - 0.259 * x + 0.329 * y + 0.276 * Z
        pair(q, left, 0.061, 0.043, cloth)
        pair(left, c["head"] - 0.071 * x + 0.024 * y - 0.083 * Z, 0.044, 0.028, skin)
        for side in [-1, 1]:
            knee = (
                p + x * (side * 0.101 + 0.071) + y * (1.38 + side * 0.028) + Z * 0.347
            )
            ankle = p + x * (side * 0.075 - 0.03) + y * 1.805 + Z * 0.303
            pair(pelvis + x * side * 0.069, knee, 0.117, 0.094, cloth)
            pair(knee, ankle, 0.092, 0.046, cloth)
            f.round(ankle + y * 0.067, [0.055, 0.122, 0.063], skin, R, 0.65, 10)
    return f


def set_out(s, z):
    s.bays = list(layouts(z))
    for i, (p, a, w) in enumerate(s.bays):
        s.node = "pad-" + str(i + 1)
        couch(s, p, rz(a), w, i)
        s.node = "place-" + str(i + 1)
        setting(s, p, a, w, i)
