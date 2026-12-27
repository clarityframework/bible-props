"""Stone lanes and an unoccupied square at first light."""

from math import pi, cos, sin
from mesh import V, unit, X, Y, Z, rx, ry, rz
from ground import Set
import numpy as np


def paving(s, r=13, coarse=False):
    s.node = "road"
    s.box([0, 0, -0.197], [2 * r + 8, 2 * r + 12, 0.353], "joint")
    for i in range(-12, 13):
        y = i * 0.527
        x = -6 + s.r(-0.65, 0.2)
        while x < 6:
            a = s.r(0.47, 1.27)
            s.b(
                [x + a * 0.5, y, -0.079],
                [a - 0.005, 0.521, 0.158],
                s.pick(["chalk", "stone", "sandstone", "stone", "lime"]),
                e=0.012,
            )
            x += a
    for i in range(780):
        x, y = s.r(-5.4, 5.4), s.r(-6, 6)
        if abs(x) < 0.7 or y < -0.4 and abs(x) < 1.76:
            continue
        h = s.r(0.004, 0.044)
        s.pebble(
            (x, y, 0.007), (h, h * 0.82, h * 0.41), s.pick(["cobble", "stone", "sandy"])
        )
    s.stand = [[0.18, -2.14, 0], [-0.74, -1.11, 0]]


def jar(s, c, r, mat="clay"):
    s.spin(
        V(c),
        Z,
        V(
            [
                (0, 0),
                (0, 0.24),
                (0.034, 0.32),
                (0.49, 0.54),
                (0.76, 0.421),
                (0.89, 0.226),
                (0.94, 0.217),
                (0.955, 0.247),
                (0.998, 0.25),
                (1, 0.183),
                (0.91, 0.19),
                (0.73, 0.383),
                (0.49, 0.486),
                (0.1, 0.222),
                (0.09, 0),
            ]
        )
        * r,
        mat,
        21,
    )
    for sign in (-1, 1):
        a = np.linspace(-pi * 0.5, pi * 0.5, 9)
        p = (
            V(c)
            + np.stack(
                [
                    sign * (0.319 + 0.195 * np.cos(a) - 0.096 * np.sin(a)),
                    a * 0,
                    0.771 + 0.131 * np.sin(a),
                ],
                1,
            )
            * r
        )
        s.line(p, 0.046 * r, mat)


def facade(s, c, w, h, yaw, door=False):
    R = rz(yaw)

    def b(x, z, depth, span, high, m, thick=0.371, e=0.014):
        s.b(V(c) + R @ V([x, depth, z]), [span, thick, high], m, R, e)

    b(0, h * 0.5, 0.56, w, h, "joint", 0.33)
    for j in range(round(h / 0.287)):
        z = 0.144 + j * 0.287
        left = -w * 0.5
        while left < w * 0.5 - 0.02:
            span = min(s.r(0.52, 1.17), w * 0.5 - left)
            if door and j < 7 and left + span > -0.681 and left < 0.681:
                if left < -0.707:
                    span = -0.681 - left
                else:
                    left = 0.684
                    continue
            b(
                left + span * 0.5,
                z,
                0.19,
                span - 0.009,
                0.281,
                s.pick(["sandstone", "chalk", "cream", "lime", "stone", "lime"]),
                0.365,
                s.r(0.009, 0.023),
            )
            left += span
    b(0, h + 0.001, 0.25, w + 0.207, 0.138, "sandy", 0.711)
    b(0, h + 0.179, 0.31, w, 0.23, "stone", 0.557)
    for a in [-1, 1]:
        x = a * w * 0.316
        b(x, min(2.52, h - 0.72), -0.008, 0.514, 0.726, "char", 0.052)
        for j in range(4):
            b(
                x + (j - 1.5) * 0.128,
                min(2.52, h - 0.72),
                -0.052,
                0.026,
                0.712,
                "cedar",
                0.053,
            )
        for sign in [-1, 1]:
            b(x, min(2.52, h - 0.72) + 0.388 * sign, -0.082, 0.672, 0.078, "pine", 0.21)
    if door:
        b(0, 2.101, 0.142, 1.92, 0.189, "stone", 0.478)
        b(0, 1.007, 0.37, 1.347, 2, "ebony", 0.037)
        for side in [-1, 1]:
            b(side * 0.684, 1, 0.049, 0.116, 2, "oak", 0.216)
        pivot = V(c) + R @ V([-0.624, -0.083, 0])
        T = R @ rz(-1.84)
        for j in range(7):
            s.b(
                pivot + T @ V([(j + 0.5) * 0.17, 0, 0.985]),
                [0.166, 0.093, 1.927],
                "cedar",
                T,
                0.006,
            )
        for z in [0.285, 1.041, 1.685]:
            s.b(pivot + T @ V([0.593, 0.065, z]), [1.19, 0.082, 0.107], "oak", T)
            for j in range(5):
                p = pivot + T @ V([0.073 + 0.232 * j, 0.121, z])
                s.bulb(p, [0.022] * 3, "iron", n=7)
        s.ring(pivot + T @ V([1.062, 0.13, 0.934]), T[:, 1], 0.088, 0.013, "iron")


def cinders(s, c, size):
    c = V(c)
    for j in range(13):
        a = 2 * pi * j / 13
        s.b(
            c + V([size * cos(a), size * sin(a), 0.074]),
            [size * 0.38, size * 0.41, 0.161],
            s.pick(["ash", "flint", "slate"]),
            rz(a),
            0.031,
        )
    for i in range(84):
        a, r = s.r(0, pi * 2), size * s.r(0.05, 0.89)
        h = s.r(0.04, 0.162) * size
        s.pebble(
            c + V([r * cos(a), r * sin(a), 0.016]),
            [h, h, 0.031],
            s.pick(["ash", "char", "flint", "ebony"]),
        )
    for i in range(7):
        angle = s.r(0, pi)
        p = 0.64 * size * V([cos(angle), sin(angle), 0])
        q = (i % 3 - 1) * 0.096 * unit(np.cross(p, Z))
        s.rod(
            c - p + q + Z * 0.062,
            c + p + q + Z * (0.071 + 0.03 * (i % 3)),
            0.043,
            "char",
            8,
            0.028,
        )


def shoe(s, c, t):
    R = rz(t)
    c = V(c)
    s.bulb(c + Z * 0.021, [0.146, 0.064, 0.02], "oak", R, n=21, q=0.78)
    for x in [-0.024, 0.062]:
        a = np.linspace(-1, 1, 15)
        for u in [-0.014, 0.014]:
            p = np.stack(
                [x + 0.025 * a + u, a * 0.059, 0.028 + 0.059 * np.cos(a * 1.61)], 1
            )
            s.line(c + p @ R.T, 0.011, "hide", 8)
    for i in [-1, 1]:
        s.line(
            [
                c + R @ V([x, i * y, z])
                for x, y, z in [
                    (-0.098, 0.043, 0.028),
                    (-0.09, 0.051, 0.084),
                    (-0.126, 0.036, 0.071),
                    (-0.16, 0.008, 0.036),
                ]
            ],
            0.009,
            "hide",
        )


def abandoned(s):
    paving(s)
    s.node = "lane"
    for i in range(3):
        for a in [-1, 1]:
            facade(
                s,
                [a * (2.57 + 0.064 * i), 0.136 + 4.69 * i, 0],
                4.65,
                4.591 if i % 2 == 0 else 3.444,
                -a * pi / 2,
                (i == 0 and a == 1) or (i == 1 and a == -1),
            )
    facade(s, [0.3, 11, 0], 5.82, 4.592, 0, True)
    s.woody()
    s.place("olive", [1.73, 7, 0], 1, 1.3)
    s.node = "baskets"
    for xx, yy, scale in [(-1.925, -0.408, 0.297), (-1.913, 0.551, 0.487)]:
        p = V([xx, yy, 0])
        for j in range(11):
            s.ring(
                p + Z * (0.049 + scale * 0.114 * j),
                Z,
                scale * (0.696 + 0.032 * j),
                scale * 0.057,
                "reed",
                21,
                5,
            )
        for j in range(16):
            a = pi * j / 8
            d = V([cos(a), sin(a), 0])
            s.rod(
                p + d * 0.71 * scale + Z * 0.012,
                p + d * scale + Z * scale * 1.31,
                0.012,
                "pine",
                4,
            )
    s.node = "shade"
    for j in [-1, 1]:
        s.rod(
            [-2.4, 1.87 + j * 1.92, 2.93],
            [-0.31, 1.87 + j * 1.92, 2.476],
            0.049,
            "oak",
            8,
        )
    for j in range(9):
        u, v = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(j / 9, (j + 1) / 9, 4))
        s.panel(
            np.stack(
                [
                    -1.376 + u * 1.048,
                    v * 3.86 - 0.06,
                    2.707 - 0.244 * u - 0.167 * (1 - u * u) - 0.158 * np.sin(v * pi),
                ],
                2,
            ),
            "pale" if j % 3 else "rust",
        )
    s.node = "fallen"
    c = V([-0.88, -0.11, 0.043])
    R = rz(-0.64)
    s.rod(c - R[:, 0] * 1.13, c + R[:, 0] * 1.84, 0.039, "pine", 12, 0.028)
    p = c + R[:, 0] * 1.74
    s.rod(p - R[:, 1] * 0.443, p + R[:, 1] * 0.443, 0.026, "brass", 10)
    s.rod(p + R[:, 0] * 0.1, p + R[:, 0] * 0.315, 0.066, "iron", 8, 0.001)
    for low, hi, m in [
        (-0.4, -0.351, "gold"),
        (-0.351, 0.35, "cloak"),
        (0.35, 0.4, "gold"),
    ]:
        u, v = np.meshgrid(np.linspace(0, 1, 41), np.linspace(low, hi, 14))
        parts = np.stack(
            [
                -0.916 * u,
                v + 0.225 * u,
                0.018
                + 0.075 * np.sin(18 * v + 3 * u) ** 6
                + 0.153 * np.sin(7 * u + 2 * v) ** 6 * u,
            ],
            2,
        )
        s.panel(p + parts @ R.T, m)
    shoe(s, [0.742, 0.25, 0], -0.68)
    shoe(s, [1.172, 0.69, 0], 1.318)
    cinders(s, [1.288, 1.83, 0], 0.57)
    jar(s, [-2.18, 1.12, 0], 0.616)
    jar(s, [1.929, 3.78, 0], 0.76, "taupe")
    s.shots = [
        (
            [-0.236, -4.13, 1.285],
            [0.02, 1.21, 0.769],
            72,
            0.011,
            "amber",
            "敷石に旗と履物、右には開いたままの扉",
        ),
        (
            [1.95, -2.214, 0.693],
            [0.659, 0.341, 0.272],
            61,
            0.009,
            "alba",
            "重なった布と火の消えた炉",
        ),
    ]


def wall(s):
    s.node = "paving"
    s.box([0, -4, -0.24], [55, 14, 0.48], "soil")
    s.node = "wall"
    facade(s, [0, 0, 0], 17, 4.592, 0)
    s.b([0.4, -0.104, 2.36], [10, 0.23, 3.79], "lime", e=0.019)
    for j in range(20):
        s.b(
            [(j - 9.5) * 0.537, -0.162, 0.222],
            [0.531, 0.214, 0.427],
            s.pick(["chalk", "stone", "sandy"]),
        )
    for j in [-1, 1]:
        for i in range(13):
            s.b(
                [j * 3.84, -0.342, 0.18 + i * 0.36],
                [0.512, 0.566, 0.354],
                "chalk",
                e=0.019,
            )
    jar(s, [2.69, -0.79, 0], 0.654)
    jar(s, [2.19, -0.67, 0], 0.383, "clay")
    s.stand = [[0, -1, 0], [-1, -0.8, 0]]
    s.shots = [
        (
            [-0.55, -4.783, 1.079],
            [0.166, 0, 0.964],
            68,
            0.002,
            "shadows",
            "横から光の当たる壁に動く影",
        ),
        ([1.2, -5, 1.61], [0, 0, 0.949], 69, 0.002, "shadows", "石の継ぎ目と影"),
    ]


def square(s):
    after = s.key == "ashes"
    paving(s)
    s.node = "yard"
    for a in [-1, 1]:
        facade(s, [5.4 * a, 2, 0], 14, 3.445, -a * pi / 2)
        facade(s, [3.96 * a, 6.34, 0], 5.87, 2.583, 0)
    s.upland(144, 12)
    s.woody()
    for j in range(9):
        s.place("olive", [s.r(-6, 6), s.r(7, 11), 0], s.r(0, pi), s.r(0.82, 1.42))
    c = V([0.043, 1.08, 0])
    s.node = "timber"
    s.rod(c, c + Z * 2.91, 0.162, "char" if after else "pine", 11, 0.128)
    if after:
        cinders(s, c, 1.05)
        for i in range(138):
            a = s.r(-pi, pi)
            d = s.r(0.14, 1.63)
            s.pebble(
                c + V([cos(a) * d, sin(a) * d, 0.008]),
                [0.131, 0.139, 0.049],
                s.pick(["ash", "char", "flint"]),
            )
        s.node = "sprigs"
        for i in range(4):
            b = c + V([0.742, -1.36 + i * 0.069, 0.029])
            s.rod(b, b - X * 0.729 + Y * 0.42, 0.008, "moss", 6, 0.005)
            for j in range(7):
                s.bulb(
                    b - X * 0.112 * j + Y * (0.06 * j + 0.04 * (-1) ** j),
                    [0.071, 0.029, 0.017],
                    "olive",
                    rz(-0.57 + 0.64 * (-1) ** j),
                    8,
                )
            for j in range(5):
                s.bulb(
                    b + V([0.037 * cos(j * 1.26), 0.037 * sin(j * 1.26), 0.04]),
                    [0.042, 0.036, 0.023],
                    "linen",
                    n=8,
                )
    else:
        for i in range(5):
            u, v = (X, Y) if i % 2 == 0 else (Y, X)
            for a in [-1, 1]:
                p = c + Z * (0.092 + i * 0.156) + a * v * 0.558
                s.rod(p - u * 0.81, p + u * 0.81, 0.084, "pine", 9, 0.074)
        for j in range(5):
            s.ring(c + Z * (1.25 + 0.032 * j), Z, 0.159, 0.016, "reed", 23, 7)
        s.line(
            [
                c + X * 0.17 + Z * 1.31,
                c + X * 0.36 + Z * 0.67,
                c + X * 0.681 + Z * 0.065,
                c + X * 1.053 + Z * 0.016,
            ],
            0.016,
            "reed",
        )
    s.shots = [
        (
            [-2.56, -6.04, 1.615],
            [0, 1.13, 1.403],
            55,
            0.012,
            "alba" if after else "moon",
            "朝の広場、残る灰と花" if after else "夜明け前の広場、積まれた木",
        )
    ]


def build(s):
    if s.key == "street":
        abandoned(s)
    elif s.key in ("ranks", "runners"):
        wall(s)
    elif s.key in ("square", "ashes"):
        square(s)
    else:
        from ridge import siege

        siege(s)
