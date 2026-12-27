"""Three eras, public and private places. All fictional layouts."""

from life import market, inn, meal, house, roof, coins, shelf
from streets import Block
from objects import PERIODS as PERIODS
from mesh import Y, Z, V, ry, rz
from math import sin, cos, pi
import numpy as np


def tesserae(s, x, y, z, r):
    s.node = "Mosaic"
    a = V([x, y, z])
    s.rod(a, a + 0.013 * Z, r, "milk", 80)
    step = 0.038
    for j in range(1, round(r / step)):
        R = j * step
        n = max(8, round(2 * pi * R / (step * 0.986) / 8) * 8)
        for k in range(n):
            u = (k + 0.5) * 2 * pi / n
            edge = r - R
            star = R / r - 0.091 * cos(u * 8)
            c = (
                "wine"
                if edge < 0.091 or 0.211 < edge < 0.25 or j < 3
                else "sienna"
                if star < 0.24 or 0.412 < star < 0.514
                else "teal"
                if star < 0.33 or (edge < 0.173 and cos(16 * u) > 0.0)
                else "bronze"
                if edge < 0.169
                else "cream"
                if j % 3
                else "chalk"
            )
            # A mortar base carries thousands of separately coloured stone chips.
            q = a + R * V([cos(u), sin(u), 0]) + Z * s.v(0.014, 0.016)
            s.box(q, [step * 0.937, (2 * pi * R / n) * 0.94, 0.006], c, rz(u))


def villa(s):
    s.flagstones(-7, 7, -7, 7, 0, 14, 1.29)
    s.wall(
        -7.34,
        7.34,
        6.86,
        0,
        4.153,
        [(-4.11, 1.359, 0, 2.55), (-1.51, 1.188, 0.861, 2.74), (2.864, 2.256, 0, 2.842)],
        role="House",
    )
    for k in [-1, 1]:
        s.wall(
            -7.0,
            6.65,
            7.13 * k,
            0,
            4.153,
            [(-3.28, 1.594, 0, 2.317), (1.641, 1.433, 0, 2.438), (4.21, 1.184, 0.96, 2.542)],
            along=True,
            role="Gallery",
        )
        s.lid(k * 5.551 - 1.644, k * 5.551 + 1.644, -7.13, 6.921, 3.706)
        s.lid(-3.917, 3.917, k * 5.31 - 1.709, k * 5.31 + 1.709, 3.699)
    for i in [-1, 1]:
        for j in [-3.936, -1.312, 1.312, 3.936]:
            for x, y in [(i * 3.936, j)] + ([] if abs(j) > 3 else [(j, i * 3.936)]):
                s.column(x, y, 0, 3.267, 0.201, "marble" if not s.city else "cream", "plain")
        s.node = "Gallery.Head"
        s.block([3.936 * i, 0, 3.411], [0.49, 8.373, 0.288], "honey")
        s.block([0, 3.936 * i, 3.411], [7.384, 0.49, 0.288], "honey")
        s.block([3.936 * i, 0, 3.578], [0.609, 8.421, 0.057], "sienna")
        s.block([0, 3.936 * i, 3.578], [7.23, 0.612, 0.057], "sienna")
    s.node = "Pool"
    for i in [-1, 1]:
        s.block([i * 1.512, 0.231, 0.142], [0.179, 2.527, 0.284], "marble")
        s.block([0, 0.231 + i * 1.172, 0.142], [2.856, 0.18, 0.284], "marble")
        s.block([i * 1.512, 0.231, 0.297], [0.229, 2.576, 0.031], "sienna")
        s.block([0, 0.231 + i * 1.172, 0.297], [2.799, 0.219, 0.031], "sienna")
    u, v = np.meshgrid(np.linspace(-1.418, 1.418, 56), np.linspace(-0.85, 1.312, 44))
    s.panel(
        np.stack([u, v, 0.217 + 0.004 * np.sin(u * 17 + 5 * v) + 0.003 * np.cos(34 * v - 3 * u)], -1),
        "water",
    )
    tesserae(s, 0, -2.626, 0.006, 1.227)
    tesserae(s, 0, 2.683, 0.006, 1.09)
    s.node = "Study"
    # A recessed writing room opens on the right side of the peristyle.
    s.floor(1.132, 6.21, 7.0, 10.97, 0, "chalk")
    s.wall(1.132, 6.21, 10.845, 0, 3.63, [(2.542, 0.923, 0.978, 2.37)], role="Study.Wall")
    for x in [1.278, 6.057]:
        s.wall(7.064, 10.628, x, 0, 3.63, along=True, role="Study.Wall")
    s.lid(1.08, 6.254, 6.91, 11.118, 3.66)
    s.node = "Study.Desk"
    top = s.table(2.971, 8.519, 0, 2.301, 0.869, 0.769, "oak")
    s.table(2.333, 9.447, 0, 0.452, 0.39, 0.435, "oak")
    s.node = "Writing"
    if s.late:
        for i in [-1, 1]:
            s.block([2.657 + i * 0.139, 8.41, top + 0.025], [0.28, 0.381, 0.047], "sienna")
            s.block(
                [2.657 + i * 0.126, 8.41, top + 0.061],
                [0.257, 0.353, 0.033],
                "paper",
                0.006,
                ry(-i * 0.071),
            )
    else:
        s.block([2.635, 8.411, top + 0.019], [0.514, 0.341, 0.037], "dark")
        s.block([2.635, 8.411, top + 0.041], [0.46, 0.299, 0.009], "wax")
    s.rod([2.951, 8.36, top + 0.005], [2.969, 8.479, top + 0.006], 0.0031, "reed", 8)
    s.node = "Gold.Coffer"
    if s.late:
        s.prop(22, [3.789, 8.704, top], 0.18)
    for k in [-1, 1]:
        s.block([3.452 + 0.177 * k, 8.273, top + 0.064], [0.018, 0.23, 0.128], "board")
        s.block([3.452, 8.273 + 0.108 * k, top + 0.064], [0.339, 0.017, 0.128], "board")
    s.block([3.452, 8.273, top + 0.046], [0.343, 0.201, 0.092], "oak")
    coins(s, 3.452, 8.273, top + 0.093, 53, 0.128)
    coins(s, 3.238, 8.274, top + 0.001, 13, 0.067)
    shelf(s, 4.78, 10.28)
    for x, y in [(-4.641, -1.311), (-3.21, 3.46), (3.231, 3.773), (3.69, -1.781)]:
        s.lamp(x, y, 0.006, True)
    s.lamp(2.213, 8.692, top)
    for side in [-1, 1]:
        s.trees(5.842 * side, 4.438, 0, 1.015)
        s.jug(side * 2.946, 2.061, 0.004, 0.817)
        s.jug(side * 3.609, -2.117, 0.004, 0.681)
        s.awning(5.259 * side, 0.622, 3.216, 1.882, 2.39, "wine" if s.late else "flax", 0.056)
    s.node = "Passage"
    for side in [-1, 1]:
        s.block([8.544 * side, 0, -0.072], [2.812, 14.4, 0.116], "stone")
        s.block([9.816 * side, 0, 1.85], [0.23, 14.4, 3.742], "honey")
        s.block([8.65 * side, 0, 3.796], [2.953, 14.4, 0.21], "oak")
    s.block([-2.991, 9.245, 1.73], [8.161, 0.318, 3.56], "honey")
    s.block([-2.991, 8.245, -0.111], [8.161, 2.781, 0.196], "pave")
    s.block([2.61, 14.811, 0.87], [13.661, 0.28, 4.92], "rose")
    s.hour = 1
    s.camera = [
        ([0.162, -6.522, 2.304], [0.036, 0.11, 0.823], 79),
        ([4.654, 7.351, 1.422], [2.817, 8.826, 1.021], 73),
    ]
    s.detail = [
        ([3.718, 7.475, 1.304], [3.31, 8.281, 0.838], 47),
        ([0.496, -3.874, 1.225], [-0.071, -2.52, 0.018], 66),
    ]
    s.crowd = []


def bench(s, x, y, z):
    s.node = "Carpenter"
    s.table(x, y, z, 3.315, 1.203, 0.802)
    for k in range(5):
        s.block(
            [x - 0.12, y + 0.229, z + 0.837 + k * 0.074],
            [2.713, 0.239, 0.074],
            "pine",
            0.006,
            rz(s.v(-0.037, 0.037)),
        )
    s.block([x, y - 0.204, z + 0.85], [2.851, 0.374, 0.094], "oak", 0.007)
    s.rod([x + 0.39, y - 0.152, z + 0.947], [x - 0.013, y - 0.297, z + 0.947], 0.027, "dark")
    s.rod([x - 0.047, y - 0.42, z + 0.99], [x, y - 0.14, z + 0.99], 0.077, "board", 13)
    for i in range(4):
        q = V([x - 1.177 + i * 0.152, y - 0.02, z + 0.932])
        s.rod(q, q - 0.17 * Y, 0.026, "board")
        s.beam(q - 0.17 * Y, q - 0.344 * Y, 0.019, 0.009, "iron")
    for j in range(4):
        s.block([x + 0.14, y + 1.533 + j * 0.189, z + 0.091], [3.954, 0.186, 0.179], "pine", 0.009)
    for j in range(143):
        q = [x - 0.92 + s.v(-1.0, 1.0), y + s.v(-1.73, -0.65), z + 0.014]
        s.block(q, [s.v(0.046, 0.126), 0.011, 0.008], "pine", 0.001, rz(j * 2.4))
    # Narrow iron blade and offset wooden back.
    s.block([x + 1.152, y - 0.267, z + 1.004], [0.481, 0.011, 0.11], "iron")
    s.block([x + 1.441, y - 0.267, z + 1.03], [0.272, 0.043, 0.059], "cedar")
    for i in range(23):
        s.box([x + 0.921 + 0.02 * i, y - 0.267, z + 0.949], [0.014, 0.011, 0.014], "iron", ry(pi / 4))


def weaver(s, x, y, z):
    s.node = "Tent.Cloth"
    s.table(x, y, z, 3.648, 1.34, 0.741)
    s.awning(x - 0.276, y + 1.334, z + 2.243, 3.334, 2.507, "flax", -0.18)
    for j in [-1, 1]:
        for sy in [-1, 1]:
            s.rod(
                [x - 0.276 + j * 1.635, y + 1.334 + 1.231 * sy, z + (0.741 if sy < 0 and j == 1 else 0)],
                [x - 0.276 + j * 1.635, y + 1.334 + 1.231 * sy, z + 2.229 - 0.09 * sy],
                0.049,
                "oak",
            )
    for j in range(5):
        p = V([x + j * 0.451 - 0.962, y + 0.504, z + 0.741])
        r = 0.162
        s.rod(p + r * Z - Y * 1.01, p + r * Z, r, ["wine", "undyed", "stripe", "flax", "indigo"][j], 24)
        for t in [0.048, 0.101, 0.15]:
            s.ring(p + r * Z - Y * 1.014, Y, t, 0.008, "reed", 24, 5)
        for t in [0.211, 0.637]:
            s.ring(p + r * Z - Y * t, Y, 0.161, 0.008, "fibre", 24, 5)
    for i, c in enumerate(["rust", "undyed", "flax"]):
        s.curtain(x - 1.38 + i * 0.889, y + 2.543, z + 2.16, 0.878, 1.979, c)
    s.basket(x + 2.202, y, 0.002, 0.322, 0.37)
    if s.late:
        s.prop(23, [x + 1.401, y - 0.364, 0.743])
    else:
        s.prop(8, [x + 1.401, y - 0.364, 0.743])
    for j in range(7):
        s.ring([x - 1.39, y + 0.124, 0.756 + j * 0.026], Z, 0.161, 0.015, "fibre", 27, 6)


def pottery(s, x, y, z):
    s.node = "Potter.Wheel"
    a = V([x - 0.261, y - 0.016, z])
    s.rod(a, a + 0.885 * Z, 0.083, "oak", 16)
    for h, r in [(0.085, 0.532), (0.775, 0.369)]:
        s.rod(a + Z * h, a + Z * (h + 0.127), r, "cedar", 42)
        s.ring(a + Z * (h + 0.107), Z, r, 0.014, "board", 40, 5)
    s.jug(a[0], a[1], z + 0.902, 0.463, "oldbrick", 0)
    s.table(x + 0.672, y + 0.39, z, 0.433, 0.446, 0.408)
    s.table(x, y + 1.969, z, 4.454, 1.151, 0.764)
    for i in range(8):
        s.jug(
            x - 1.899 + i * 0.533,
            y + 1.89,
            0.764,
            s.v(0.338, 0.569),
            "pot" if i % 2 else "terracotta",
            i % 3,
        )
    for j in range(13):
        s.jug(
            x - 2.45 + j % 3 * 0.675,
            y - 0.49 + 0.588 * (j // 3),
            z,
            s.v(0.459, 0.744),
            "pot" if j % 4 else "sienna",
            j % 3,
        )
    for j in range(6):
        s.spin(
            [x + 1.532, y + 0.223, z + 0.116 * j],
            Z,
            [
                (0, 0),
                (0, 0.152),
                (0.085, 0.249),
                (0.161, 0.273),
                (0.156, 0.252),
                (0.057, 0.163),
                (0.022, 0),
            ],
            "clay",
            24,
        )


def workshop(s):
    s.floor(-5.34, 5.34, -5, 4.6, 0, "stone" if s.city else "soil")
    s.wall(-5.5, 5.5, 4.402, 0, 3.692, [(0.342, 1.58, 1.204, 2.733)], role="Shop.Wall")
    for j in [-1, 1]:
        s.wall(-5, 4.18, j * 5.239, 0, 3.691, [(0.642, 1.683, 0, 2.656)], along=True, role="Side")
    s.lid(-5.46, 5.46, -4.85, 4.531, 3.614)
    s.node = "Shop.Front"
    for i in [-1, 1]:
        s.block([i * 3.927, -4.347, 1.76], [0.211, 0.181, 3.499], "oak")
    func = {"joiner": bench, "tent": weaver, "potter": pottery}[s.root]
    func(s, -0.511, 0.42, 0)
    shelf(s, 3.362, 3.818, 1.771, 2.542)
    s.lamp(-3.032, -0.62, 0, True)
    s.lamp(2.016, -0.52, 0, True)
    s.lamp(0.71, 4.356, 1.209)
    s.jug(3.853, 0.956, 0, 0.934)
    if s.late:
        s.prop(32, [3.011, 0.43, 0])
    s.node = "Outside"
    s.box([0, 1, -0.118], [26, 18, 0.192], "soil")
    s.wall(-7.4, 7.4, 8.31, 0, 2.463, role="Outside")
    for d in [-1, 1]:
        s.wall(-6, 8, d * 9.314, 0, 2.651, along=True, role="Outside")
    s.trees(-7.537, 1.817, 0, 1.17)
    s.hour = 5
    s.camera = [
        ([2.137, -4.863, 1.731], [-0.425, 0.613, 1.203], 71),
        ([-3.611, -2.468, 1.547], [-0.256, 1.11, 0.85], 69),
    ]
    s.detail = [([0.033, -1.037, 1.402], [-0.422, 0.353, 0.941], 57)]
    s.crowd = [0, -2.986, 0]


KEYS = dict(
    market=market,
    inn=inn,
    meal=meal,
    house=house,
    villa=villa,
    roof=roof,
    joiner=workshop,
    tent=workshop,
    potter=workshop,
)


def build(key, era="east", seed=57):
    if era not in PERIODS:
        raise ValueError(era)
    s = Block(key, era, seed)
    KEYS[key](s)
    return s
