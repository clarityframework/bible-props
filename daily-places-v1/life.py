"""Trade, road and domestic activity."""

from math import sin, cos, pi
import numpy as np
from mesh import V, X, Y, Z, rz, ry, unit


def balance(s, x, y, z):
    p = V([x, y, z])
    s.rod(p, p + Z * 0.64, 0.021, "bronze")
    s.spin(p, Z, [(0, 0.087), (0.028, 0.083), (0.044, 0.064), (0.061, 0.023)], "bronze", 14)
    at = p + Z * 0.623 - 0.065 * Y
    s.rod(p + 0.623 * Z, at, 0.02, "copper")
    s.rod(at - X * 0.358 - 0.025 * Z, at + X * 0.358 + 0.025 * Z, 0.013, "bronze")
    for side in (-1, 1):
        a = at + side * (0.34 * X + 0.024 * Z)
        b = a - 0.367 * Z
        s.spin(
            b,
            Z,
            [
                (0, 0),
                (0.017, 0.085),
                (0.045, 0.125),
                (0.056, 0.129),
                (0.058, 0.122),
                (0.046, 0.113),
                (0.009, 0),
            ],
            "bronze",
            20,
        )
        for g in np.linspace(0, 2 * pi, 4)[:-1]:
            s.rod(a, b + 0.052 * Z + V([cos(g), sin(g), 0]) * 0.121, 0.003, "fibre", 5)
        s.ring(b + Z * 0.053, Z, 0.127, 0.004, "gold", 20, 4)


def coins(s, x, y, z, n, r=0.209):
    for i in range(n):
        a = i * 2.39
        d = r * np.sqrt(i / n)
        p = V([x + d * cos(a), y + d * sin(a) * 0.7, z])
        h = s.v(0.002, 0.009)
        s.rod(p, p + h * Z, 0.014, "gold" if i % 8 else "bronze", 12)
        s.ring(p + h * Z, Z, 0.011, 0.001, "gold", 12, 3)


def market(s):
    s.node = "Street"
    s.flagstones(-10, 10, -9, 6.7, 0, 14, 1.28)
    s.wall(
        -10,
        10,
        5.01,
        0,
        4.8,
        [
            (-8.46, 1.09, 0, 2.17),
            (-3.76, 1.12, 0, 2.21),
            (0, 1.51, 0, 2.3),
            (4.18, 1.18, 0, 2.26),
            (8.24, 1.27, 0, 2.19),
        ],
        role="Shops",
    )
    s.wall(-10, 10, 8, 0, 4.77, role="Back")
    s.lid(-10, 10, 4.59, 8.28, 4.84)
    for j in range(-4, 5):
        s.block([j * 2.2, 4.771, 3.994], [0.67, 0.082, 0.648], "dark")
    s.node = "Street"
    s.block([0, 6.883, -0.082], [20, 3.273, 0.164], "stone")
    for x in [-8.46, -3.76, 0, 4.18, 8.24]:
        s.block([x, 7.38, 1.324], [2.017, 0.14, 2.684], "dark")
        for k in range(6):
            s.block([x - 0.637 + k * 0.244, 5.712, 1.092], [0.23, 0.112, 2.184], "oak")
    s.trees(7.46, 1.91, 0, 1.59)
    s.trees(-7.59, 1.23, 0, 1.47)
    s.skyline(-0.178)
    for i, x in enumerate([-5.19, -1.74, 1.74, 5.19]):
        s.node = ["Stall.Bread", "Stall.Fruit", "Stall.Textiles", "Stall.Exchange"][i]
        z = 2.87 + s.v(-0.15, 0.16)
        tone = (
            ["undyed", "flax", "rust", "undyed"] if not s.late else ["saffron", "wine", "teal", "undyed"]
        )[i]
        s.awning(x, 2.662, z, 3.41, 4.13, tone, 0.511, 0.171)
        for side in [-1, 1]:
            xx = x + 1.612 * side
            s.rod([xx, 0.597, 0], [xx, 0.597, z - 0.31], 0.05, "oak", 10, end=0.042)
            s.rod([xx, 0.597, 1.98], [xx - 0.531 * side, 0.597, z - 0.301], 0.032, "board", 7)
            for v in range(3):
                s.ring([xx, 0.597, z - 0.381 - v * 0.022], Z, 0.051, 0.008, "fibre", 12, 4)
        t = s.table(x, 1.1, 0.004, 2.867, 0.94, 0.84)
        if i == 0:
            for a in range(8):
                for b in range(3):
                    s.loaf(x - 1.158 + a * 0.316, 0.82 + b * 0.279, t, s.v(0.117, 0.153))
            for a in range(6):
                s.loaf(x - 0.763 + a * 0.29, 1.0, t + 0.089, 0.122)
            s.basket(x - 1.025, 0.057, 0, 0.331, 0.423)
            s.jug(x - 0.38, 0.292, 0, 0.682)
            if s.late:
                s.prop(10, [x + 1.08, 1.417, t + 0.086])
        elif i == 1:
            for j, fruit in enumerate(["apple", "leek", "grape", "apple"]):
                s.basket(x - 1.066 + 0.701 * j, 1.065, t, 0.322, 0.233, fruit)
            s.basket(x + 0.39, 0.017, 0, 0.368, 0.43, "leek")
            s.basket(x + 1.11, 0.198, 0, 0.313, 0.279, "apple")
            for k in range(4):
                s.jug(x - 1.15 + 0.49 * k, 2.14, 0, 0.56 + s.v(0, 0.44))
        elif i == 2:
            s.rod([x - 1.656, 2.29, 2.322], [x + 1.656, 2.29, 2.322], 0.048, "oak", 10)
            for side in [-1, 1]:
                s.rod([x + side * 1.56, 2.29, 0], [x + side * 1.56, 2.29, 2.322], 0.044, "oak")
            for j, hue in enumerate(["rust", "undyed", "teal", "saffron"]):
                s.curtain(x - 1.142 + j * 0.741, 2.273, 2.323, 0.742, s.v(1.43, 1.87), hue)
                for k in range(3 + j % 2):
                    s.oval(
                        [x + j * 0.686 - 1.021, 1.078, t + 0.046 + k * 0.091],
                        [0.321, 0.394, 0.047],
                        s.hues[(j + 3 * k) % 8],
                        rz(s.v(-0.126, 0.126)),
                        14,
                        6,
                        0.37,
                    )
            if s.late:
                s.prop(23, [x - 0.41, 0.941, t + 0.369])
        else:
            balance(s, x - 0.23, 1.088, t)
            coins(s, x + 0.511, 0.935, t, 29)
            s.lowcup(x + 1.035, 1.19, t)
            if s.late:
                s.prop(22, [x - 0.903, 1.013, t])
            if s.city:
                s.prop(7, [x - 1.223, 0.965, t])
            s.jug(x - 0.923, -0.047, 0, 0.884)
            s.jug(x - 1.411, 0.238, 0, 0.579)
        s.lamp(x + 1.328, 1.41, t)
    s.lamp(-2.32, -0.465, 0, True)
    s.lamp(2.93, -0.404, 0, True)
    s.access.append([-6.62, 6.62, -5.86, -1.18])
    s.camera = [
        ([-1.73, -8.93, 2.08], [0.01, 1.7, 1.6], 76),
        ([6.517, -4.27, 1.54], [2.84, 1.12, 1.22], 69),
    ]
    s.detail = [
        ([-2.21, -0.551, 1.62], [-1.886, 1.08, 1.031], 51),
        ([5.977, -0.554, 1.51], [5.165, 1.06, 1.19], 45),
        ([-4.346, -0.33, 1.39], [-5.15, 1.016, 0.89], 46),
    ]
    s.crowd = [0, -3.511, 0]


def wheel(s, x, y, z):
    a = V([x, y, z])
    r = 0.548
    s.ring(a, Y, r, 0.043, "board", 44, 8)
    s.ring(a, Y, r + 0.04, 0.015, "iron", 44, 6)
    for q in np.linspace(0, 2 * pi, 11)[:-1]:
        s.rod(a, a + 0.539 * V([sin(q), 0, cos(q)]), 0.0235, "oak", 7, end=0.016)
    s.rod(a - Y * 0.108, a + Y * 0.108, 0.083, "board")


def cart(s, x, y):
    s.node = "Cart"
    s.rod([x, y - 0.917, 0.606], [x, y + 0.917, 0.606], 0.063, "dark")
    for side in [-1, 1]:
        wheel(s, x, y + side * 0.791, 0.606)
        s.beam(
            [x - 1.12, y + 0.544 * side, 0.725], [x + 2.76, y + 0.544 * side, 0.691], 0.097, 0.096, "oak"
        )
        for i in [-1, 0, 1]:
            s.block([x + i * 0.91, y + 0.627 * side, 1.023], [0.064, 0.065, 0.61], "dark")
        for j in range(3):
            s.block([x, y + 0.672 * side, 0.88 + 0.162 * j], [2.048, 0.056, 0.127], "board")
    for i in range(8):
        s.block([x - 0.936 + 0.266 * i, y, 0.801], [0.263, 1.27, 0.054], "pine")
    for j in [-0.658, -0.14, 0.41]:
        s.jug(x + j, y, 0.829, s.v(0.506, 0.762))


def pack_animal(s, x, y, h=1.0, flip=1):
    s.node = "Pack.Animal"

    def pt(u, v, w):
        return V([x + u * h * flip, y + v * h, w * h])

    def bulk(c, r, m, a=0):
        s.oval(pt(*c), V(r) * h, m, ry(a * flip), 18, 9)

    bulk((0, 0, 0.993), (0.683, 0.238, 0.315), "hide")
    bulk((-0.437, 0, 1.03), (0.274, 0.229, 0.271), "hide")
    bulk((0.474, 0, 1.238), (0.228, 0.174, 0.446), "hide", 0.46)
    bulk((0.771, 0, 1.443), (0.332, 0.128, 0.144), "fur", 0.592)
    bulk((1.015, 0, 1.269), (0.139, 0.114, 0.111), "salt", 0.592)
    for side in [-1, 1]:
        bulk((0.571, side * 0.093, 1.71), (0.059, 0.042, 0.18), "fur", -0.365)
        bulk((0.58, side * 0.13, 1.73), (0.027, 0.008, 0.129), "nose", -0.365)
        bulk((0.759, 0.116 * side, 1.496), (0.034, 0.018, 0.027), "nose")
        bulk((1.084, 0.084 * side, 1.291), (0.037, 0.024, 0.017), "nose")
        s.line(
            [
                pt(0.609, 0.083 * side, 1.587),
                pt(0.788, 0.142 * side, 1.417),
                pt(0.97, 0.121 * side, 1.332),
                pt(1.068, 0, 1.356),
            ],
            0.012 * h,
            "dark",
        )
        for f in [-1, 1]:
            u = 0.433 * f
            a = pt(u, side * 0.142, 0.993)
            b = pt(u - f * 0.062, 0.137 * side, 0.72)
            c = pt(u + (0.025 if f == 1 else -0.142), 0.151 * side, 0.463)
            d = pt(u + side * 0.064, 0.145 * side, 0.164)
            e = pt(u + side * 0.064 + 0.023, 0.145 * side, 0.074)
            for a1, b1, r1, r2 in [
                (a, b, 0.117, 0.084),
                (b, c, 0.082, 0.048),
                (c, d, 0.045, 0.032),
                (d, e, 0.032, 0.037),
            ]:
                s.rod(a1, b1, r1 * h, "hide", 9, end=r2 * h)
            bulk((u + (0.025 if f == 1 else -0.142), 0.151 * side, 0.463), (0.066, 0.049, 0.063), "fur")
            bulk((u + side * 0.064 + 0.049, 0.145 * side, 0.052), (0.074, 0.047, 0.052), "hoof")
    s.line([pt(-0.62, 0, 1.15), pt(-0.758, -0.062, 0.917), pt(-0.774, -0.035, 0.46)], 0.026 * h, "nose")
    bulk((-0.78, -0.03, 0.401), (0.042, 0.053, 0.17), "nose")
    bulk((-0.04, 0, 1.262), (0.334, 0.262, 0.089), "madder")
    for j in [-1, 1]:
        bulk((-0.04, j * 0.256, 1.129), (0.294, 0.117, 0.179), "flax")
    for j in np.arange(-0.26, 0.281, 0.251):
        s.line(
            [
                pt(j, 0.359, 1.09),
                pt(j, 0.318, 1.277),
                pt(j, 0, 1.359),
                pt(j, -0.318, 1.277),
                pt(j, -0.359, 1.09),
            ],
            0.013 * h,
            "oak",
            6,
        )


def inn(s):
    s.flagstones(-7, 7, -7, 6.43, 0, 13, 1.413)
    for z in [0, 3.153]:
        s.wall(
            -7.4,
            7.4,
            6.13,
            z,
            3.153,
            [
                (-5.55, 1.12, 0, 2.16),
                (-2.66, 1.03, 0, 2.07),
                (0, 1.611, 0, 2.18),
                (2.87, 0.96, 0, 2.12),
                (5.46, 1.01, 0, 2.13),
            ],
            role="Rooms",
        )
        for side in [-1, 1]:
            s.wall(
                -6.5,
                5.918,
                side * 7.17,
                z,
                3.153,
                [(-3.1, 1.09, 0, 2.13), (0.302, 1.12, 0, 2.19), (3.67, 1.06, 0, 2.18)],
                along=True,
                role="Side",
            )
        s.wall(-7.4, 7.4, 8.11, z, 3.153, role="Rear")
    # U gallery returns on both sides, independently supported and railed.
    s.node = "Walkway"
    for z in (0, 3.153):
        s.block([0, 7.153, z - 0.093], [14.5, 2.125, 0.186], "oak")
        for x in [-6, -3.15, 0, 3.15, 6]:
            s.block([x, 7.811, z + 1.1], [2.61, 0.135, 2.2], "dark")
        for d in (-1, 1):
            s.block([d * 8.08, -0.37, z - 0.091], [1.74, 12.759, 0.182], "oak")
            s.block([d * 8.95, -0.37, z + 1.54], [0.32, 12.77, 3.1], "ash")
    for a, b in [
        ([-6.91, 4.05], [6.91, 4.05]),
        ([5.283, -6.48], [5.283, 4.05]),
        ([-5.283, -6.48], [-5.283, 4.05]),
    ]:
        u = unit(V([*b, 0]) - V([*a, 0]))
        v = Y if u[0] else X * np.sign(a[0])
        k = V([*a, 0])
        L = np.linalg.norm(V(b) - a)
        for z in (3.153, 6.304):
            for j in range(11):
                p = k + v * ((j + 0.5) * 0.168 - 0.048) + Z * (z - 0.037)
                s.beam(p, p + u * L, 0.168, 0.074, "board", 0.004)
            s.beam(k + Z * (z - 0.167), k + u * L + Z * (z - 0.167), 0.213, 0.192, "dark")
            for t in (
                np.array([0, 2.74, 5.53, 8.285, 11.0, 12.2, 13.82]) if u[0] else np.linspace(0, L, 6)
            ):
                p = k + t * u + Z * (z - 3.153)
                s.beam(p, p + 2.901 * Z, 0.19, 0.194, "oak")
                for sign in [-1, 1]:
                    if 0 <= t + sign * 0.51 <= L:
                        s.beam(p + Z * 2.38, p + Z * 2.89 + sign * 0.52 * u, 0.122, 0.12, "board")
        length = 11.028 if u[0] else L
        for h in [3.395, 4.132]:
            s.beam(k + Z * h, k + u * length + Z * h, 0.079, 0.096, "oak")
            if u[0]:
                s.beam(k + Z * h + u * 12.148, k + u * L + Z * h, 0.079, 0.096, "oak")
        for t in np.arange(0.102, L, 0.174):
            if not (u[0] and 11.02 < t < 12.16):
                s.beam(k + t * u + Z * 3.374, k + t * u + Z * 4.129, 0.037, 0.068, "board", 0)
    s.lid(-7.361, 7.361, 3.783, 8.311, 6.542)
    for z in [0, 3.153]:
        for x in [-5.55, -2.66, 2.87, 5.46]:
            s.node = "Room.Shutters"
            for j in range(6):
                s.block([x - 0.46 + j * 0.184, 6.443, z + 1.08], [0.177, 0.056, 2.16], "oak", 0.009)
            for h in [0.27, 1.78]:
                s.block([x, 6.384, z + h], [1.08, 0.069, 0.081], "board", 0.007)
    for a in [-7.35, 5.112]:
        s.lid(a, a + 2.252, -6.58, 3.783, 6.542)
    s.node = "Stair"
    for j in range(17):
        s.block([4.672, -1.354 + j * 0.324, 0.093 + j * 0.18547], [1.024, 0.324, 0.18547], "oak", 0.012)
    for x in [4.27, 5.03]:
        s.beam([x, -1.542, 0.013], [x, 3.982, 3.044], 0.121, 0.19, "dark")
    cart(s, -2.492, 1.131)
    pack_animal(s, 1.37, 2.59, 1.07, -1)
    pack_animal(s, 2.663, 1.23, 0.83, -1)
    for j in range(4):
        s.jug(-4.115, -0.979 + j * 0.793, 0, s.v(0.524, 0.84))
    s.basket(-3.57, -0.412, 0, 0.41, 0.372)
    if s.late:
        s.prop(32, [-3.52, 0.364, 0])
    for x, y, z in [
        (-3.96, -0.417, 0),
        (3.63, -0.463, 0),
        (0, 4.512, 0),
        (-3.614, 4.851, 3.153),
        (3.58, 4.711, 3.153),
    ]:
        s.lamp(x, y, z, True)
    s.hour = 1
    s.crowd = [0, -3.603, 0]
    s.camera = [
        ([-0.62, -8.323, 2.37], [0, 2.657, 2.46], 78),
        ([-4.948, -4.883, 4.842], [0.137, 1.776, 1.138], 76),
    ]
    s.detail = [([-1.341, -0.671, 0.865], [-2.43, 1, 0.682], 59)]


def shelf(s, x, y, h=1.56, w=2.1):
    s.node = "Cupboard"
    for i in (-1, 1):
        s.block([x + i * w * 0.5, y, h * 0.5], [0.065, 0.475, h], "cedar")
    for j in range(3):
        z = 0.268 + j * (h - 0.282) * 0.5
        s.block([x, y, z - 0.022], [w - 0.063, 0.47, 0.044], "board", 0.006)
        for i in range(4):
            px = x + (i - 1.5) * w * 0.224
            if j == 2 and i > 1:
                continue
            if j == 0 or i % 2:
                s.jug(px, y, z, s.v(0.249, 0.462), "chalkbrick" if j else "terracotta", i % 3)
            elif s.late:
                s.prop(22, [px, y, z])
            else:
                s.prop(7, [px, y, z], pi * 0.28)


def mat(s, x, y, z, w, d, c="flax", trim="madder"):
    s.block([x, y, z + 0.012], [w, d, 0.024], c, 0.003)
    for side in [-1, 1]:
        for u in [0.049, 0.091]:
            s.box([x + side * (w * 0.5 - u), y, z + 0.025], [0.016, d, 0.002], trim)
            s.box([x, y + side * (d * 0.5 - u), z + 0.025], [w, 0.016, 0.002], trim)
        for a in np.arange(-w * 0.5 + 0.027, w * 0.5, 0.055):
            p = V([x + a, y + side * d * 0.5, z + 0.016])
            s.rod(p, p + [s.v(-0.024, 0.024), side * s.v(0.037, 0.078), -0.012], 0.005, c, 4, caps=False)


def canopy(s, x, y, w, d, h, c):
    s.node = "House.FlatRoof"
    s.lid(x - w * 0.5, x + w * 0.5, y - d * 0.5, y + d * 0.5, h)
    for xx in [-1, 1]:
        s.block([x + xx * (w * 0.5 - 0.084), y, h + 0.336], [0.169, d, 0.29], c)


def room(s, closed=True):
    s.floor(-4.9, 4.9, -4.28, 4.19, 0, "pave" if not s.city else "chalk", 0.82)
    windows = [(-2.66, 0.9, 0.852, 2.381), (-0.115, 1.438, 0.881, 2.369), (2.327, 1.481, 0.881, 2.369)]
    doors = [(-2.29, 1.411, 0, 2.412), (1.124, 1.112, 1.17, 2.312)]
    s.wall(-4.83, 4.83, 3.903, 0, 3.47, windows if closed else doors)
    for side in (-1, 1):
        s.wall(
            -4.281,
            3.693,
            4.612 * side,
            0,
            3.47,
            [(-0.214, 1.584, 0.936, 2.586), (2.231, 1.25, 1.126, 2.523)]
            if side == -1
            else [(1.536, 0.996, 0, 2.113)],
            along=True,
            role="Side",
        )
    s.wall(-4.407, 4.407, -4.163, 0, 3.47, [(0.403, 1.621, 0, 2.642)], role="Entrance")
    canopy(s, 0, -0.142, 9.779, 8.81, 3.453, "pave")
    s.node = "Timber"
    s.block([4.99, 1.536, 1.09], [0.197, 1.42, 2.23], "cedar")
    for x, w, z, h in windows if closed else doors:
        if not z:
            continue
        for j in [-1, 1]:
            a = x + j * w * 0.749
            for k in range(3):
                s.block(
                    [a + (k - 1) * w / 6, 3.611, (z + h) * 0.5],
                    [w / 6 - 0.003, 0.037, h - z],
                    "board",
                    0.006,
                )
            for b in [z + 0.22, h - 0.211]:
                s.block([a, 3.583, b], [w * 0.473, 0.034, 0.074], "oak", 0.005)
    if not closed:
        s.flagstones(-6, 6, 4.191, 9.6, 0, 5)
        s.wall(-6, 6, 9.45, 0, 3.27, [(0, 1.21, 0.991, 2.333)], role="Garden")
        s.trees(-3.342, 7.613, 0, 1.12)
        s.awning(-2.29, 4.98, 2.911, 2.21, 1.66, "undyed", -0.221)
    else:
        s.skyline(-2.68)
    s.hour = 4
    s.node = "Neighbour"
    s.box([-8.279, 0, 1.056 if not closed else -0.59], [0.462, 17.895, 5.4], "honey")
    s.block([-6.41, 0, -0.068], [3.496, 9.45, 0.116], "stone")
    s.box([3.68, 10.694, 1.573], [6.644, 0.318, 3.793], "chalk")


def meal(s):
    room(s)
    s.node = "Table"
    t = s.table(0, 0.562, 0.006, 3.704, 1.139, 0.388)
    for j in range(6):
        x = (j - 2.5) * 0.565
        for i in (-1, 1):
            s.lowcup(x, 0.562 + i * 0.371, t)
            if s.late:
                s.prop(9, [x + 0.166, 0.57 + 0.313 * i, t], 0.33 * i)
            else:
                s.prop(7, [x + 0.185, 0.562 + i * 0.241, t], pi * 0.33)
        if j % 3 == 0:
            s.jug(x, 0.562, t, 0.317, "pot")
        else:
            s.loaf(x, 0.562, t, 0.126)
    s.node = "Couches"
    for i in [-1, 1]:
        y = 0.56 + i * 1.235
        top = s.table(0, y, 0.002, 4.023, 1.029, 0.228, "oak") if s.city else 0.005
        mat(s, 0, y, top, 4.085, 1.063, "wine" if s.late else "rust" if s.city else "flax", "undyed")
        for j in [-1, 1]:
            s.oval(
                [j * 1.002, y, top + 0.115],
                [1.005, 0.511, 0.119],
                "undyed" if s.city else "flax",
                n=34,
                b=10,
                power=0.349,
            )
            s.oval(
                [j * 1.522, y + i * 0.114, top + 0.32],
                [0.315, 0.345, 0.117],
                "madder" if j > 0 else "indigo",
                rz(0.193 * j) @ ry(-j * 0.137),
                24,
                11,
                0.543,
            )
        for j in range(2):
            s.rod(
                [-1.986, y - i * 0.511, top + 0.082 + 0.035 * j],
                [1.986, y - i * 0.511, top + 0.082 + 0.035 * j],
                0.011,
                "undyed",
                6,
            )
    s.jug(2.91, 1.74, 0, 0.665)
    s.jug(3.475, 2.023, 0, 0.929)
    shelf(s, -2.993, 3.278, 1.18, 1.746)
    s.lamp(0, 0.586, t)
    s.lamp(-2.409, -0.12, 0.006, True)
    s.lamp(2.383, 1.124, 0.006, True)
    s.lamp(2.413, 3.812, 0.887)
    s.camera = [
        ([2.897, -3.491, 1.627], [-0.213, 0.763, 0.933], 76),
        ([-3.601, -2.209, 1.191], [0.04, 0.91, 1.023], 72),
    ]
    s.detail = [([1.53, -0.809, 0.963], [0.655, 0.412, 0.499], 47)]


def house(s):
    room(s, False)
    shelf(s, 2.912, 3.174, 1.747, 2.08)
    s.node = "Listener.Mats"
    for j in range(4):
        y = -1.638 + j * 0.918
        mat(s, 0, y, 0.0, 5.312, 0.844, "flax" if j % 2 else "undyed", "indigo" if j % 2 else "madder")
        for x in np.arange(-2, 2.01, 1.0):
            s.points.append((float(x), y, 0.029))
            s.oval(
                [x, y, 0.075],
                [0.398, 0.318, 0.058],
                ["stripe", "flax", "rust", "flax", "undyed"][(int(x) + j) % 5],
                rz(s.v(-0.174, 0.174)),
                16,
                8,
                0.524,
            )
    s.node = "Reader"
    s.table(-0.38, 2.694, 0, 1.421, 0.731, 0.57)
    s.block([-0.36, 2.672, 0.584], [0.606, 0.343, 0.021], "paper", 0.003)
    for i in [-1, 1]:
        s.rod([-0.36 + i * 0.31, 2.472, 0.607], [-0.36 + i * 0.31, 2.872, 0.607], 0.032, "paper", 17)
    if s.late:
        s.prop(22, [-0.981, 2.69, 0.571])
    else:
        s.prop(8, [-0.908, 2.601, 0.571])
    s.lamp(0.091, 2.646, 0.571)
    s.lamp(-3.047, -1.241, 0.003, True)
    s.lamp(3.179, 0.061, 0, True)
    s.jug(-3.844, 2.442, 0, 0.826)
    s.basket(-3.111, 2.632, 0)
    s.camera = [
        ([1.56, -3.877, 1.632], [-0.541, 1.901, 0.933], 81),
        ([-3.797, -2.428, 1.3], [0.287, 1.776, 0.92], 80),
    ]
    s.detail = [([0.157, 1.51, 1.267], [-0.327, 2.677, 0.621], 44)]


def roof(s):
    s.floor(-5.286, 5.286, -4.59, 3.61, 0, "plaster", 1.122)
    s.wall(-5.262, 5.262, 3.51, 0, 0.647, role="Parapet")
    for side in [-1, 1]:
        s.wall(-4.575, 3.296, side * 5.088, 0, 0.653, along=True, role="Parapet")
    s.node = "Parapet"
    s.block([0, 3.51, 0.681], [10.575, 0.455, 0.072], "chalk")
    for i in (-1, 1):
        s.block([i * 5.088, -0.528, 0.681], [0.462, 8.334, 0.072], "chalk")
    s.block([0, -4.453, 0.284], [10, 0.18, 0.568], "plaster")
    s.block([0, 0, -1.62], [10.321, 7.116, 2.88], "honey")
    s.skyline(-3.796)
    s.node = "Flax"
    for x in [-4.622, 4.661]:
        s.rod([x, 1.985, 0], [x, 1.985, 2.536], 0.055, "board")
        s.rod([x, 1.985, 1.066], [x, 0.913, 0], 0.041, "oak")
    s.line([[x, 1.985, 2.14 + 0.013 * x * x] for x in np.linspace(-4.6, 4.67, 43)], 0.009, "fibre", 6)
    for x, w, c in [
        (-3.714, 1.506, "undyed"),
        (-2.43, 0.786, "flax"),
        (-1.45, 0.965, "linen"),
        (2.318, 0.643, "undyed"),
        (3.525, 1.534, "linen"),
    ]:
        s.curtain(x, 1.985, 2.14 + 0.013 * x * x, w, s.v(1.05, 1.832), c)
    s.basket(2.783, -0.115, 0, 0.365, 0.328)
    s.jug(3.45, -0.356, 0, 0.566)
    s.lamp(-2.179, 0.854, 0.005, True)
    s.lamp(2.79, 3.51, 0.717)
    s.camera = [
        ([-3.137, -4.118, 1.546], [0.414, 2.681, 1.633], 78),
        ([3.031, -2.901, 1.342], [0.21, 2.731, 1.273], 83),
    ]
    s.detail = [([-2.811, 0.724, 1.782], [-2.92, 2, 1.61], 56)]
    s.hour = 2
