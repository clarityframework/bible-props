"""Site in metres, including a detached five-storey building."""

from math import cos, pi, sin

import numpy as np

from mesh import (
    Mat,
    Model,
    V,
    X,
    Y,
    Z,
    alloy,
    black,
    cement,
    chalk,
    chrome,
    cloth,
    lamp,
    leaf,
    lit,
    paint,
    paving,
    rz,
    screen,
    trim,
    unit,
    window,
)
from vehicle import body, car

ENTRY = 2.65
LIGHTS = [(-3.42, 3.89, 7.55), (10.8, 6.4, 7.55), (-19.8, 10.3, 7.55), (13.6, -9, 7.55)]
WARM = [
    (-1.6, 19.85, 3.36),
    (2.65, 19.85, 3.36),
    (6.85, 19.85, 3.36),
    (2.65, 24.4, 3.06),
]
cream = cement("c4c1b3")
stone = cement("9f9c92")
pale = alloy("a6aeb2", 0.51)
steel = alloy("536069", 0.46)
blue = Mat("47656c", 0.59, 0.25)
porcelain = Mat("ced4ce", 0.34)
asphalt = Mat("333339", 0.91, 0, 9, 0, "grit", 2.7)
floor = Mat("bdb8a6", 0.38, 0, 5, 0, "cast", 1.65)


def bed(v, c):
    for i in [-1, 1]:
        for j in [-1, 1]:
            p = c + X * 0.323 * i + Y * 0.793 * j
            v.rod(p + 0.081 * Z, p + 0.748 * Z, 0.017, chrome)
            v.ring(p + 0.091 * Z, X, 0.082, 0.018, black, 16, 5)
        v.soft(
            c + Y * 0.883 * i + 0.923 * Z, [0.774, 0.075, 0.377], porcelain, 0.032, n=2
        )
        v.box(c + Y * 0.924 * i + 0.95 * Z, [0.395, 0.012, 0.083], blue)
        v.rod(
            c + X * 0.409 * i - Y * 0.741 + 0.958 * Z,
            c + X * 0.409 * i + Y * 0.741 + 0.958 * Z,
            0.018,
            chrome,
        )
        for j in range(-2, 3):
            k = c + X * 0.409 * i + Y * 0.326 * j
            v.rod(k + 0.688 * Z, k + 0.956 * Z, 0.011, chrome)
    v.soft(c + 0.786 * Z, [0.8, 1.82, 0.163], cloth("b5cccd"), 0.077, n=2)
    v.oval(
        c + 0.715 * Y + 0.877 * Z,
        [0.311, 0.166, 0.069],
        cloth("eeeeea"),
        n=11,
        b=6,
        power=0.61,
    )
    v.box(c + 0.65 * Z, [0.811, 1.82, 0.109], steel)
    k = c + 0.336 * X + 0.741 * Y
    v.rod(k + 0.662 * Z, k + 1.976 * Z, 0.012, chrome)
    v.rod(k + 1.942 * Z - 0.156 * X, k + 1.942 * Z + 0.156 * X, 0.007, chrome)


def foyer(v):
    v.node = "Intake"
    q = V([ENTRY, 22.9, 0.145])

    def box(d, size, m):
        v.box(q + d, size, m)

    box([0, 3.02, -0.027], [15.53, 9.7, 0.052], floor)
    box([0, 6.69, 1.921], [15, 0.14, 3.842], cream)
    box([0, 3.23, 3.48], [15.71, 6.92, 0.133], cream)
    # Light from the second set of doors is visible through the first pair.
    for x in (-6.58, -3.62, 0.0, 3.62, 6.58):
        box([x, 6.581, 1.92], [2.71, 0.069, 2.97], lit("ffe1b3", 0.71))
        for i in (-1, 1):
            box([x + 1.246 * i, 6.49, 1.73], [0.047, 0.084, 3.13], steel)
    for y in (1.15, 3.61, 5.92):
        for x in range(-6, 7, 2):
            box([x, y, 3.401], [1.41, 0.572, 0.03], lit("fff2d8", 2.3))
    for x in [-7.49, -5.81, -4.22, -2.72, -1.41, 0, 1.41, 2.72, 4.22, 5.81, 7.49]:
        box([x, -0.031, 1.727], [0.081, 0.153, 3.454], alloy("5d696c", 0.35))
    for z in [0.093, 2.526, 3.37]:
        box([0, -0.046, z], [15.31, 0.146, 0.097], steel)
    box([0, 0.009, 1.73], [15.06, 0.02, 3.414], window)
    for s in (-1, 1):
        box([s * 3.883, -0.094, 1.073], [6.97, 0.008, 0.114], blue)
        box([s * 3.883, -0.095, 1.173], [6.97, 0.008, 0.021], porcelain)
        box([s * 1.325, -0.14, 2.407], [2.67, 0.257, 0.19], pale)
        box([s * 1.325, -0.18, 0.177], [2.67, 0.116, 0.168], pale)
        box([s * 0.142, -0.176, 1.201], [0.038, 0.099, 0.63], chrome)
        for k in range(5):
            a = s * (3.271 + k * 0.757)
            box([a, 2.88, 0.451], [0.655, 0.52, 0.083], blue)
            box([a, 3.112, 0.75], [0.655, 0.08, 0.614], blue)
            for h in (-1, 1):
                box([a + h * 0.27, 2.939, 0.241], [0.032, 0.068, 0.431], steel)
        box([s * 7.66, 2.82, 1.8], [0.34, 6.63, 3.6], cream)
    bed(v, q + V([-4.05, 1.32, 0.018]))
    bed(v, q + V([5.87, 0.96, 0.018]))
    bed(v, q + V([3.81, -4.13, 0.015]))
    # A pair of empty wheelchairs at the outer approach.
    for off in (-3.87, -2.945):
        c = q + V([off, -4.37, 0.01])
        v.soft(c + Z * 0.484, [0.489, 0.473, 0.083], blue, 0.035, n=2)
        v.soft(c + Z * 0.736 + Y * 0.213, [0.48, 0.063, 0.511], blue, 0.03, n=2)
        for sign in [-1, 1]:
            k = c + X * sign * 0.279 + 0.067 * Y + 0.302 * Z
            v.ring(k, X, 0.287, 0.018, black, 27, 5)
            v.ring(k + X * sign * 0.018, X, 0.243, 0.008, chrome, 27, 5)
            for a in np.arange(0, 2 * pi, pi / 5):
                v.rod(k, k + 0.277 * (Y * sin(a) + Z * cos(a)), 0.0036, pale, 4)
            j = k - 0.346 * Y - 0.216 * Z
            v.ring(j, X, 0.074, 0.014, black, 13, 4)
            v.rod(j, k + 0.39 * Z + 0.134 * Y, 0.014, chrome)
            v.rod(k + 0.157 * Y, k + Y * 0.157 + 0.721 * Z, 0.016, chrome)
            v.rod(k + Y * 0.157 + 0.721 * Z, k + Y * 0.349 + 0.721 * Z, 0.019, trim)
            v.rod(k - 0.266 * Y + 0.371 * Z, k + 0.182 * Y + 0.371 * Z, 0.018, steel)
            v.box(
                c + sign * 0.131 * X - 0.461 * Y + 0.117 * Z,
                [0.184, 0.153, 0.026],
                trim,
            )
    box([2.8, 4.44, 0.521], [5, 0.88, 1.042], cement("c2a987"))
    box([2.8, 4.44, 1.06], [5.18, 1.043, 0.068], porcelain)
    for x in (1.38, 3.61):
        box([x, 4.61, 1.397], [0.603, 0.112, 0.4], trim)
        box([x, 4.61, 1.21], [0.05, 0.079, 0.32], black)
    v.node = "Canopy"
    box([0, -2.1, 3.678], [16.911, 6.377, 0.44], blue)
    box([0, -2.1, 3.424], [16.69, 6.243, 0.093], porcelain)
    box([0, -5.288, 3.616], [16.77, 0.042, 0.154], steel)
    box([0, -5.323, 3.531], [16.777, 0.064, 0.035], lit("ffe1b1", 0.785))
    for s in (-1, 1):
        for y in [-4.43, -0.451]:
            box([s * 7.251, y, 1.726], [0.402, 0.402, 3.452], cream)
            box([s * 7.251, y, 0.186], [0.478, 0.478, 0.372], stone)
    for y in (-4.178, -1.061):
        for x in range(-6, 7, 2):
            box([x, y, 3.36], [0.722, 0.339, 0.038], lit("ffefcd", 4.91))
    for x in [-6.55, -4.34, -2.5, 2.5, 4.34, 6.55]:
        k = q + V([x, -5.169, 0])
        v.spin(
            k,
            Z,
            [
                (0, 0.101),
                (0.079, 0.101),
                (0.084, 0.077),
                (0.782, 0.077),
                (0.86, 0.066),
                (0.877, 0),
            ],
            steel,
            12,
        )
        v.rod(k + 0.676 * Z, k + 0.742 * Z, 0.081, porcelain, 12)
    for j in (-1, 1):
        for i in range(2):
            k = q + X * j * (5.21 + i * 0.808) - Y * 3.921
            v.box(k + 0.32 * Z, [0.64, 0.612, 0.62], stone)
            v.oval(k + 0.755 * Z, [0.41, 0.386, 0.357], leaf.tint("3a5538"), n=10, b=5)


def building():
    v = Model("Centre")
    rng = np.random.default_rng(613)
    foyer(v)
    # Recessed glazed bays, independent interior lighting and curtains.
    for section, (x0, y, n, floors) in enumerate(
        [(-37.47, 23.8, 7, 5), (-15.77, 25.7, 12, 5), (21.43, 22.6, 7, 5)]
    ):
        w = n * 3.1
        mid = x0 + w * 0.5
        v.node = "Wing_" + str(section)
        v.box(
            [mid, y + 7.961, 9.707],
            [w, 15.35, 19.414],
            stone if section != 1 else cream,
        )
        for level in range(floors):
            z = 0.14 + level * 3.796
            v.box([mid, y + 0.073, z + 0.449], [w, 0.47, 0.867], cream)
            v.box([mid, y + 0.18, z + 3.262], [w, 0.512, 1.012], cream)
            v.box([mid, y + 0.017, z + 3.678], [w, 0.54, 0.083], stone)
            v.box([mid, y - 0.059, z + 3.58], [w, 0.155, 0.055], steel)
            for k in range(n):
                x = x0 + 3.1 * (k + 0.5)
                if level == 0 and abs(x - ENTRY) < 7.4:
                    continue
                for side in [-1, 1]:
                    v.box(
                        [x + side * 1.348, y + 0.09, z + 1.811],
                        [0.408, 0.44, 1.899],
                        cream,
                    )
                on = rng.random() < (0.443 if level else 0.47)
                c = V([x, y + 0.078, z + 1.765])
                tone = rng.choice(
                    [
                        "ffda9f",
                        "f0e5ca",
                        "c7dfe5",
                        "ffc782",
                        "ffe8bf",
                        "bad3cd",
                        "f6d6be",
                    ]
                )
                strength = rng.uniform(0.189, 0.769) if on else 0.0
                m = lit(tone, strength) if on else screen
                v.box(c + 0.074 * Y, [2.284, 0.041, 1.822], m)
                curtain = rng.uniform(0.04, 0.71)
                for j in range(2):
                    sign = 2 * j - 1
                    r = curtain if j else rng.uniform(0.15, 0.69)
                    if r < 0.14:
                        continue
                    u, t = np.meshgrid(np.linspace(0, 1, 18), [0.0, 1.0])
                    f = 2.314 * sign
                    a = c + np.stack(
                        [
                            sign * (1.12 - r * u),
                            0.019 * np.sin(24 * u) + 0.011 * np.sin(4 * u + f),
                            1.756 * (t - 0.5),
                        ],
                        2,
                    )
                    tint = rng.choice(
                        ["b2b2a2", "9eafb5", "c6b29c", "bfa99b", "aeb3a6", "9daba0"]
                    )
                    v.panel(a, lit(tint, strength * 0.71) if on else Mat("39464b"))
                for off in [-1.139, -0.34, 1.139]:
                    v.box(c + X * off - Y * 0.069, [0.044, 0.086, 1.819], steel)
                for off in [-0.88, 0.487, 0.893]:
                    v.box(c + Z * off - Y * 0.081, [2.31, 0.089, 0.046], steel)
                v.box(c - Z * 0.939 - Y * 0.131, [2.367, 0.371, 0.096], stone)
                if on and rng.random() < 0.54:
                    v.box(
                        c + Z * 0.738 - Y * 0.032,
                        [0.812, 0.042, 0.036],
                        lit("fff2cc", 0.92),
                    )
        v.box([mid, y + 7.711, 19.53], [w + 0.29, 16.33, 0.225], pale)
        for k in range(3):
            x = mid + (k - 1) * 5.91
            v.box([x, y + 5, 20.12], [4.39, 4.928, 1.25], cement("737876"))
            for j in range(6):
                v.box([x, y + 2.49, 19.761 + j * 0.142], [3.872, 0.078, 0.05], steel)
    v.node = "Stair_towers"
    for x, y in [(-15.67, 23.11), (21.24, 21.71)]:
        c = V([x, y, 9.931])
        v.box(c + Y * 1.932, [3.41, 3.92, 19.84], blue)
        for i in range(5):
            k = c + [0, -0.067, (i - 2) * 3.796]
            v.box(k, [2.726, 0.08, 3.391], lit("badbea", 0.097 if i % 2 else 0.14))
            for h in (-0.79, 0, 0.79):
                v.box(k + X * h - 0.082 * Y, [0.048, 0.111, 3.43], steel)
            for h in (-0.851, 0.851):
                v.box(k + Z * h - 0.061 * Y, [2.78, 0.096, 0.045], steel)
            v.rod(
                k + V([-1.32, -0.127, -1.04]),
                k + V([1.318, -0.127, 0.948]),
                0.083,
                steel,
                6,
            )
    return v


def tree(v, rng, x, y, height, near):
    c = V([x, y, 0.184])
    bark = cement("4a4036")
    v.rod(c, c + Z * height * 0.422, 0.132, bark, 10, 0.063)
    if near:
        # A branch crossing the beam between lamp head and car.
        src = c + 2.564 * Z
        tip = V([-1.317, 1.561, 4.296])
        v.rod(src, tip, 0.06, bark, 8, 0.012)
        for i in range(8):
            a = i * 2.398
            q = tip + V(
                [0.597 * cos(a), 0.735 * sin(a) + 0.615, rng.uniform(-0.27, 0.52)]
            )
            v.rod(tip, q, 0.018, bark, 6, 0.003)
            foliage(v, rng, q, 15, 0.131, 0.165)
    for i in range(11 if near else 7):
        a = i * 2.397
        t = height * (0.644 + 0.293 * rng.random())
        d = V([cos(a), sin(a), 0])
        end = c + Z * t + d * (1.082 + rng.random() * 0.844)
        root = c + Z * height * (0.23 + 0.16 * rng.random())
        mid = (end + root) * 0.5 + d * 0.247
        v.rod(root, mid, 0.059, bark, 7, 0.029)
        v.rod(mid, end, 0.03, bark, 6, 0.009)
        for j in range(4 if near else 3):
            q = end + rng.normal(size=3) * [0.772, 0.634, 0.637]
            v.rod(mid * 0.544 + end * 0.456, q, 0.021, bark, 5, 0.003)
            if near:
                t = (q[2] - 1.37) / (7.55 - 1.37)
                centre = V(LIGHTS[0])[:2] * t
                if np.linalg.norm(q[:2] - centre) < 1.38:
                    continue
            foliage(v, rng, q, 109 if near else 62, 0.155 if near else 0.212, 0.441)
            if not near:
                # Smaller inner crowns behind the outer spray of leaves.
                for offset in [X * 0.2, -Y * 0.193, Z * 0.171]:
                    v.oval(
                        q + offset, [0.391, 0.43, 0.407], leaf.tint("304436"), n=6, b=5
                    )


def foliage(v, rng, q, n, size, spread):
    p = q + np.clip(rng.normal(size=(n, 3)), -1.92, 1.92) * spread
    a = rng.random(n) * 6.28
    run = unit(np.column_stack((np.cos(a), np.sin(a), rng.normal(size=n))))
    side = unit(np.cross(run, rng.normal(size=(n, 3))))
    length = rng.uniform(0.38 * size, size, (n, 1))
    u = run * length
    w = side * length * 0.435
    verts = np.stack(
        [p - u, p - w - 0.23 * u, p + u, p + w - 0.23 * u, p + 0.17 * length * Z], 1
    )
    faces = (
        np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
        + np.arange(n)[:, None, None] * 5
    )
    v.add(
        verts,
        faces,
        leaf.tint(str(rng.choice(["46613f", "496341", "707946", "344e3e", "627844"]))),
    )


def trolley(v, pos):
    v.node = "Cart"
    c = V(pos)
    v.soft(c + 0.235 * Z, [0.594, 0.859, 0.047], pale, 0.017, n=2)
    for i in [-1, 1]:
        for j in [-1, 1]:
            p = c + X * i * 0.236 + Y * j * 0.356
            v.ring(p + Z * 0.083, X, 0.064, 0.018, black, 16, 5)
            v.rod(p + 0.09 * Z, p + Z * 0.251, 0.024, chrome)
        v.rod(
            c + Y * 0.38 + X * i * 0.247 + Z * 0.225,
            c + Y * 0.471 + X * i * 0.247 + Z * 1.058,
            0.019,
            chrome,
        )
        for j in range(8):
            q = c + X * i * 0.273 + Y * (j * 0.106 - 0.38)
            v.rod(q + 0.352 * Z, q + 0.739 * Z, 0.006, chrome, 5)
    for i in range(5):
        for j in [-1, 1]:
            v.rod(
                c + X * j * 0.273 - Y * 0.38 + Z * (0.35 + i * 0.098),
                c + X * j * 0.273 + Y * 0.38 + Z * (0.35 + i * 0.098),
                0.008,
                pale,
                5,
            )
            v.rod(
                c + X * 0.273 + Y * j * 0.38 + Z * (0.35 + i * 0.098),
                c - X * 0.273 + Y * j * 0.38 + Z * (0.35 + i * 0.098),
                0.008,
                pale,
                5,
            )
    v.rod(
        c + Y * 0.471 - X * 0.247 + Z * 1.058,
        c + Y * 0.471 + X * 0.247 + Z * 1.058,
        0.024,
        blue,
    )


def grounds():
    rng = np.random.default_rng(412)
    v = Model("Parking")
    v.node = "Pavement"
    v.box([0, 0, -0.087], [170, 142, 0.174], paving)
    for y in [0.04, 12.54, -11.42]:
        for i in range(-12, 13):
            x = i * 2.61
            if y > 10 and abs(x - ENTRY) < 8:
                continue
            if x != 0 or y != 0.04:
                v.box([x + 1.305, y, 0.0014], [0.097, 5.123, 0.002], chalk)
            if x == 0 and y == 0.04:
                v.box([1.305, y, 0.0014], [0.097, 5.123, 0.002], chalk)
            v.box([x, y + 2.5, 0.0014], [2.636, 0.11, 0.002], chalk)
            v.soft([x, y + 1.857, 0.064], [1.498, 0.169, 0.128], stone, 0.031, n=2)
            for s in [-1, 1]:
                v.box(
                    [x + s * 0.516, y + 1.773, 0.074],
                    [0.207, 0.007, 0.031],
                    Mat("dbc183"),
                )
    for y in np.arange(3.54, 17.2, 0.839):
        v.box([ENTRY, y, 0.002], [2.192, 0.409, 0.002], chalk)
    v.box([0, 23.369, 0.067], [90, 12.02, 0.134], cream)
    for x in np.arange(-39, 39, 1.62):
        if abs(x - ENTRY) > 2.4:
            v.box([x, 17.36, 0.077], [1.609, 0.235, 0.154], stone)
    for i in range(27):
        xy = rng.uniform([-27, -12], [29, 16])
        v.box(
            [*xy, 0.0006],
            [rng.uniform(0.749, 2.612), rng.uniform(0.27, 1.57), 0.001],
            asphalt,
            rz(rng.uniform(-0.32, 0.36)),
        )
    for i in range(95):
        p = V([*rng.uniform([-21, -10], [23, 16]), 0.003])
        u = rng.uniform(-pi, pi)
        for k in range(13):
            u += rng.uniform(-0.71, 0.71)
            q = p + rng.uniform(0.089, 0.427) * V([cos(u), sin(u), 0])
            d = rng.uniform(0.003, 0.013) * V([-sin(u), cos(u), 0])
            v.quad(p - d, p + d, q + d, q - d, Mat("252425", 0.9))
            p = q
    for i in range(61):
        c = V([*rng.uniform([-16, -9], [18, 15]), 0.0035])
        m = Mat(rng.choice(["302e2d", "3c3936", "353437"]), rng.uniform(0.29, 0.61))
        a = np.linspace(0, 2 * pi, 17)
        r = rng.uniform(0.08, 0.507) * rng.uniform(0.58, 1.27, len(a))
        p = c + np.stack((np.sin(a) * r, np.cos(a) * r * 0.79, 0 * r), 1)
        v.add(np.vstack((c, p)), [[0, j, j + 1] for j in range(1, len(a))], m)
    # A low, distant horizon with no signs or lettering.
    for i in range(14):
        x = 36 + 6.7 * (i % 4)
        y = -33 + i * 5.3
        h = 3.8 + 3.19 * sin(41 * i)
        v.box([x, y, h * 0.5], [11.3, 14.7, h], cement("5f6668"))
        for j in range(4):
            if (i * 4 + j) % 3 == 0:
                v.box(
                    [x - 5.665, y + j * 2.09, 2.53],
                    [0.06, 0.97, 0.564],
                    lit("b9b1a2", 0.14),
                )
    v.node = "Lights"
    for x, y, z in LIGHTS:
        k = V([x, y + 0.791, 0])
        v.spin(
            k,
            Z,
            [(0.002, 0.282), (0.517, 0.276), (0.6, 0.225), (0.61, 0.09)],
            stone,
            12,
        )
        v.rod(k + 0.51 * Z, k + Z * (z + 0.06), 0.083, steel, 12, 0.053)
        v.rod(k + Z * (z + 0.052), k - 0.81 * Y + Z * (z + 0.052), 0.049, steel)
        v.soft([x, y, z + 0.093], [0.411, 0.952, 0.149], steel, 0.065, n=3)
        v.box([x, y, z + 0.012], [0.342, 0.876, 0.024], lamp)
    v.node = "Planting"
    for i, (x, y, h) in enumerate(
        [
            (-2.95, 2.903, 6.04),
            (-10.6, 2.956, 7.12),
            (11.37, 3.11, 6.14),
            (-17.76, 15.95, 7.69),
            (16.151, 16.22, 6.37),
            (-8.24, 16.841, 5.92),
            (25.36, 16.571, 8.83),
            (-25.04, 4.417, 5.681),
        ]
    ):
        v.box([x, y, 0.073], [3.453, 1.08, 0.146], stone)
        v.box([x, y, 0.148], [3.263, 0.895, 0.041], "423b30")
        tree(v, rng, x, y, h, i == 0)
        for k in range(26):
            p = V(
                [
                    x + rng.uniform(-1.52, 1.51),
                    y + rng.uniform(-0.361, 0.368),
                    0.294 + rng.random() * 0.146,
                ]
            )
            v.oval(
                p,
                rng.uniform(0.18, 0.291, 3),
                leaf.tint(str(rng.choice(["425736", "3b5132", "3d5837"]))),
                n=8,
                b=5,
                power=0.94,
            )
            foliage(v, rng, p + 0.11 * Z, 58 if i == 0 else 18, 0.091, 0.139)
    trolley(v, [-5.89, 6.19, 0.002])
    v.node = "Bin"
    v.spin(
        [8.08, 17.82, 0.143],
        Z,
        [
            (0, 0.257),
            (0.084, 0.294),
            (0.927, 0.298),
            (0.961, 0.317),
            (0.99, 0.268),
            (0.991, 0.179),
            (0.832, 0.156),
        ],
        steel,
        20,
    )
    v.rod([8.08, 17.82, 0.881], [8.08, 17.82, 0.987], 0.166, black, 16)
    v.place(
        car(True), V([15.64, 12.469, 0]), rz(pi), "Distant_car", {body: paint("564f4c")}
    )
    return v
