"""Northern prospect. Selective compressed geography with full-sized siege towers."""

from math import pi, sin, cos
import numpy as np
from mesh import V, X, Y, Z, rx, ry, rz, smooth
from procession import pennant


def hill(x, y):
    return (
        smooth(-33, -151, y) * 37
        + smooth(17, 139, y)
        * (
            23
            + 7 * np.sin(0.054 * x)
            + 4 * np.cos(0.042 * y)
            - 13 * np.exp(-(((x + 6) * 0.063) ** 2))
        )
        - smooth(78, 145, abs(x)) * 15
        + 2.1 * np.sin(x * 0.063) * np.cos(y * 0.092) * smooth(7, 88, abs(x))
    )


def store(s):
    for i in range(7):
        s.node = "house-" + str(i)
        wall = ["chalk", "lime", "sandstone", "stone", "cream", "joint", "sandy"][i]
        w, d, h = s.r(3.4, 5.62), s.r(3.7, 6.15), s.r(2.63, 5.79)
        s.box([0, 0, h * 0.5 - 1.86], [w, d, h + 3.72], wall)
        s.box([0, 0, h + 0.035], [w + 0.275, d + 0.31, 0.192], "joint")
        for k in range(2 + i % 2):
            s.box(
                [k * w * 0.249 - 0.254 * w, -d * 0.5, h - 1.14],
                [0.46, 0.176, 0.817],
                "oak",
            )
        if i % 3 == 1:
            s.box([-0.47, 0.41, h + 0.997], [w * 0.579, d * 0.56, 1.974], wall)
    s.node = "tower"
    for i in (-1, 1):
        for j in (-1, 1):
            p = V([i * 2.09, j * 2.24, 0])
            s.rod(p, p + Z * 22.5, 0.239, "oak", 7, 0.198)
            s.rod(p - X * 0.35 + Z * 0.61, p + X * 0.35 + Z * 0.61, 0.632, "pine", 14)
        for k in range(6):
            for sign in (-1, 1):
                z = k * 3.54 + 0.7
                for a, b in [
                    ([2.1 * i, -2.25 * sign, z], [2.1 * i, 2.25 * sign, z + 3.54]),
                    ([2.1 * sign, 2.25 * i, z], [-2.1 * sign, 2.25 * i, z + 3.54]),
                ]:
                    s.rod(a, b, 0.115, "cedar", 5)
            s.box([0, 0, k * 3.54 + 0.745], [4.53, 4.83, 0.197], "oak")
    for i in [-1, 1]:
        for k in range(10):
            s.box([i * 2.153, 0, 21.1 + 0.162 * k], [0.17, 4.9, 0.157], "pine")
            s.box([0, i * 2.369, 21.1 + 0.162 * k], [4.182, 0.174, 0.153], "pine")
    s.rod([0, 0, 18.4], [0, 0, 25.2], 0.074, "oak")
    pennant(s, [0, 0, 25.06], 0)
    s.node = "tent"
    for i in [-1, 1]:
        s.quad(
            [-1.73 * i, -2.19, 0],
            [-1.73 * i, 2.19, 0],
            [0, 2.19, 2.44],
            [0, -2.19, 2.44],
            "hide",
        )
        s.quad(
            [0.08 * i, -2.19, 2.39],
            [1.73 * i, -2.19, 0],
            [0.52 * i, -2.18, 0],
            [0.014 * i, -2.19, 2.38],
            "dry",
        )
        s.rod([0, 2.19 * i, 0], [0, 2.19 * i, 2.64], 0.058, "pine")
        for j in (-1, 1):
            s.rod([0, i * 2.19, 2.38], [2.18 * j, i * 2.83, 0], 0.018, "flax", 5)


def rampart(s, route, level):
    s.node = "circuit-" + str(level)
    for a, b in zip(route, route[1:]):
        p, q = V(a), V(b)
        L = np.linalg.norm(q - p)
        R = rz(np.arctan2(*(q - p)[::-1]))
        n = int(L / 2) + 1
        for j in range(n):
            x, y = p + (q - p) * ((j + 0.5) / n)
            z = hill(x, y) + 8.92
            s.box([x, y, z - 6.24], [L / n + 0.022, 3.12, 12.49], "chalk", R)
            s.box([x, y, z], [L / n + 0.03, 3.38, 0.35], "lime", R)
            s.box([x, y, z + 0.698], [1.205, 3.07, 1.188], "sandstone", R)
            if j % (9 - level) != 0:
                continue
            s.box([x, y, z - 3.86], [5.27, 5.44, 15.92], "stone", R)
            s.box([x, y, z + 4.132], [5.78, 5.536, 0.44], "cream", R)
            for side in (-1, 1):
                for m in (-1, 0, 1):
                    s.box(
                        V([x, y, z + 4.94]) + R @ V([1.99 * m, 2.144 * side, 0]),
                        [1.22, 1.14, 1.226],
                        "chalk",
                        R,
                    )
                    s.box(
                        V([x, y, z + 1.98]) + R @ V([1.71 * m, 2.734 * side, 0]),
                        [0.438, 0.205, 1.411],
                        "char",
                        R,
                    )


def temple(s):
    s.node = "platform"
    base = V([-35, 109, 22])
    s.box(base - Z * 13, [47, 59, 26], "chalk")
    for j in range(4):
        s.box(base + Z * (0.47 * j + 0.235), [47 - j, 59 - j, 0.47], "cream")
    for x in [-21, 21]:
        s.box(base + V([x, 0, 5.4]), [2.48, 54, 7.12], "sandstone")
        s.box(base + V([x, 0, 9.24]), [3.47, 55, 0.59], "marble")
        for j in range(22):
            s.rod(
                base + V([x, j * 2.45 - 25.8, 2]),
                base + V([x, j * 2.45 - 25.8, 9]),
                0.242,
                "marble",
                8,
            )
    for j in range(-10, 11):
        s.rod(
            base + V([2 * j, -27, 1.5]), base + V([2 * j, -27, 8.34]), 0.37, "lime", 8
        )
    s.box(base + V([0, -27, 8.51]), [44, 2.4, 1.31], "marble")
    s.box(base + V([0, 0, 12]), [19, 23, 21], "marble")
    s.box(base + V([0, -10, 14.21]), [25.6, 4.35, 25], "marble")
    s.box(base + V([0, -10, 27.38]), [26.1, 4.53, 1.29], "gold")
    s.box(base + V([0, -12.28, 13.74]), [6.4, 0.36, 16.85], "gold")
    s.box(base + V([0, -12.538, 13.74]), [5.1, 0.27, 15.77], "char")
    for i in range(35):
        s.rod(
            base + V([i * 0.737 - 12.6, -10, 27]),
            base + V([i * 0.737 - 12.6, -10, 29]),
            0.14,
            "gold",
            5,
            0.004,
        )
    # Fort touching the north-west of the precinct.
    fort = base + V([26.5, -27, 0])
    s.box(fort - Z * 5, [16, 18, 29], "stone")
    for x in [-6, 6]:
        for y in [-7, 7]:
            s.box(fort + V([x, y, 5]), [5, 5, 20 if x > 0 else 21], "chalk")
            s.box(fort + V([x, y, 15 if x > 0 else 15.5]), [5.9, 5.9, 0.741], "lime")


def siege(s):
    s.node = "ridge"
    x, y = np.meshgrid(np.linspace(-227, 227, 169), np.linspace(-158, 258, 161))
    s.panel(np.stack([x, y, hill(x, y)], 2), "soil")
    s.upland(281, 219)
    store(s)
    for i in range(25):
        for j in range(24):
            x = -76 + j * 6.49 + s.r(-0.73, 0.64)
            y = 28 + 6.68 * i + s.r(-0.63, 0.59)
            if (
                abs(x) > 82 - 0.102 * (y - 26)
                or abs(x + 6) < 4.94
                or x < -3
                and 67 < y < 147
                or s.r() < 0.14
            ):
                continue
            s.place(
                "house-" + str(int(s.r(0, 7))),
                (x, y, hill(x, y)),
                s.r(-0.24, 0.25),
                s.r(0.78, 1.06),
            )
    rampart(
        s,
        [
            (-68, 180),
            (-83, 73),
            (-78, 30),
            (-37, 20),
            (3, 17),
            (69, 23),
            (83, 48),
            (64, 169),
            (-68, 180),
        ],
        0,
    )
    rampart(s, [(-4, 82), (9, 53), (35, 48), (63, 67), (68, 114)], 1)
    rampart(
        s,
        [(-55, 132), (2, 94), (28, 98), (56, 91), (62, 125), (38, 183), (-45, 176)],
        2,
    )
    temple(s)
    s.node = "approach"
    for x, y in [(-56, 25), (-24, 19), (8, 18), (46, 22)]:
        u, v = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(0, 1, 26))
        X0 = x + u * (12 - 5 * v)
        Y0 = y - 27 + 25 * v
        z = (
            hill(X0, Y0)
            + v * 5.2 * (1 - u**4)
            + s.r(-0.356, 0.32, u.shape)
            + 0.384 * np.sin(u * 13.3) * np.sin(v * 8.03)
        )
        s.panel(np.stack([X0, Y0, z], 2), "marl")
        if x != -24:
            s.place("tower", [x, y - 10, hill(x, y - 10) + 2.94], 0)
    s.node = "camp"
    for i in range(7):
        for j in range(14):
            x = j * 9.39 - 64 + s.r(-0.56, 0.56)
            y = -84 + i * 9.3 + s.r(-0.52, 0.56)
            if j in (4, 8) or (i % 3 == 1 and j % 3 == 1):
                continue
            s.place(
                "tent", (x, y, hill(x, y) - 0.19), s.r(-0.49, 0.49), s.r(0.941, 1.21)
            )
    for i in range(23):
        for attempt in range(1000):
            x, y = s.r(-62, 62), s.r(-77, -24)
            if all(
                (x - p[0]) ** 2 + (y - p[1]) ** 2 > 3.94**2
                for p, _, _ in s.copies["tent"]
            ) and all((x - a) ** 2 + (y - b) ** 2 > 36 for a, b, _ in s.lights):
                break
        else:
            raise ValueError("No free fireplace")
        z = hill(x, y)
        p = V([x, y, z + 0.041])
        s.node = "logs"
        for a in [0, 1.34, 2.42]:
            d = V([cos(a), sin(a), 0])
            s.rod(p - d * 0.83, p + d * 0.83, 0.118, "char", 6)
        s.lights.append((x, y, z + 1.72))
        s.node = "fire-" + str(i + 1)
        for j in range(5):
            c = p + s.r(-0.251, 0.251, 3)
            s.rod(
                c,
                c + s.r(-0.23, 0.31, 3) + Z * s.r(0.61, 1.53),
                0.278,
                "lamp",
                7,
                0.013,
            )
    s.node = "scrub"
    for i in range(1630):
        x, y = s.r(-140, 140), s.r(-102, 72)
        z = hill(x, y)
        r = s.r(0.29, 2.012) if abs(x) > 76 else s.r(0.085, 0.579)
        s.pebble(
            [x, y, z],
            [r * 1.17, r, r * 0.854],
            s.pick(["ash", "marl", "chalk", "moss", "sandstone", "lichen"]),
        )
    for i in range(5):
        s.node = "cypress-" + str(i)
        s.rod(-Z * 1, Z * 3, 0.21, "oak", 6, 0.128)
        for j in range(9):
            a = s.r(-0.39, 0.39, 3)
            s.bulb(
                V([0, 0, j * 0.82 + 2.061]) + a,
                [1.02 - j * 0.079, 1.01 - j * 0.077, 1.291],
                s.pick(["moss", "spruce", "olive"]),
                n=7,
                q=1,
            )
    for i in range(267):
        x, y = s.r(-130, 130), s.r(26, 172)
        if -64 < x < 1 and 68 < y < 151:
            continue
        s.place(
            "cypress-" + str(i % 5),
            [x, y, hill(x, y) - 0.3],
            s.r(0, pi),
            s.r(0.47, 1.16),
        )
    s.stand = [[-4, -18, 180], [4, -18, 180]]
    s.shots = [
        (
            [11, -119, 48],
            [0, 20, 11],
            73,
            0.00138,
            "amber",
            "北の丘から見た城壁、土塁と三基の攻城塔",
        ),
        (
            [-21, -111, 42],
            [0, -18, 5],
            74,
            0.00118,
            "moon",
            "城壁の手前に広がる野営の火と煙",
        ),
    ]
