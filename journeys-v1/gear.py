"""Travel gear. Lengths in metres. +Y points into the scene."""

import numpy as np
from math import pi, cos, sin
from mesh import V, X, Y, Z, rz, rx, ry, unit


def bag(s, p, r=0.189, tone="hide", fine=True):
    r = float(r)
    s.spin(
        p,
        Z,
        r
        * V(
            [
                (0, 0),
                (0, 0.611),
                (0.142, 0.909),
                (0.81, 1.0),
                (1.286, 0.82),
                (1.391, 0.55),
                (1.493, 0.41),
                (1.543, 0.5),
                (1.866, 0.76),
                (1.789, 0),
            ]
        ),
        tone,
        13 if fine else 7,
    )
    if fine:
        for z in [1.448, 1.501, 1.557]:
            s.ring(p + Z * z * r, Z, 0.5 * r, 0.006, "line", 16, 5)
        for a in (-1, 1):
            s.line(
                [
                    p + Z * 1.53 * r + Y * 0.46 * r,
                    p + Y * r * 0.94 + Z * r * 1.188 + X * a * 0.034,
                    p + Y * r * 0.989 + Z * r * 0.68 + X * a * 0.057,
                ],
                0.005,
                "line",
                4,
            )


def bundle(s, p, a=0, l=0.672):
    R = rz(a)
    x, y = R[:, 0], R[:, 1]
    s.bulb(p + 0.157 * Z, [0.5 * l, 0.213, 0.154], "flax", R, 0.43, 13)
    for offset in (-0.288, 0.288):
        b = p + x * (l * offset)
        s.B(b + 0.31 * Z, 0.024, 0.393, 0.01, "straps", 0.002, R)
        for side in (-1, 1):
            s.B(
                b + y * 0.211 * side + 0.156 * Z,
                0.025,
                0.014,
                0.274,
                "straps",
                0.002,
                R,
            )
    for t in [0.0, 0.19]:
        start = p + Z * (0.125 + t * 0.1) + x * (0.148 - t) - y * 0.224
        s.rope(start, start + 0.14 * Z, 0.008, 0.015, "reed")


def water(s, p, d=1.0):
    # The spout, tied tips and shoulder loop stay attached to the skin.
    def q(x, y, z):
        return p + V([x, y, z]) * d

    s.bulb(
        q(0, 0, 0.199), V([0.16, 0.095, 0.209]) * d, "waterskin", rz(0.29), 0.806, 14
    )
    s.rod(
        q(-0.052, 0, 0.314),
        q(-0.085, 0, 0.476),
        0.067 * d,
        "waterskin",
        10,
        end=0.029 * d,
    )
    s.rod(q(-0.085, 0, 0.466), q(-0.086, 0, 0.50), 0.031 * d, "pine", 9)
    for z in (0.433, 0.441, 0.452):
        s.ring(q(-0.079, 0, z), Z, 0.037 * d, 0.005 * d, "line", 11, 4)
    for a in [-1, 1]:
        u = q(a * 0.143, 0.002, 0.14)
        s.rod(
            u,
            u + X * a * 0.059 * d - Z * 0.054 * d,
            0.038 * d,
            "waterskin",
            9,
            end=0.017 * d,
        )
    s.rod(
        q(0.092, 0, 0.311), q(0.16, 0, 0.392), 0.044 * d, "waterskin", 9, end=0.018 * d
    )
    s.line(
        [
            q(-0.089, 0, 0.449),
            q(-0.195, 0.011, 0.614),
            q(-0.136, 0.019, 0.708),
            q(0.044, 0.015, 0.721),
            q(0.191, 0, 0.586),
            q(0.16, 0, 0.39),
        ],
        0.009 * d,
        "straps",
        6,
    )
    s.line(
        [
            q(0.145 * cos(t), -0.067, 0.211 + 0.174 * sin(t))
            for t in np.linspace(0, 2 * pi, 19)
        ],
        0.003,
        "hide",
        5,
    )


def staff(s, p):
    s.line(
        [
            p,
            p + V([0.042, -0.037, 0.415]),
            p + V([0.068, 0.003, 1.02]),
            p + V([0.071, 0, 1.438]),
            p + V([0.064, 0.01, 1.616]),
            p + V([0.033, 0, 1.687]),
            p + V([-0.027, 0, 1.704]),
            p + V([-0.084, 0.02, 1.67]),
        ],
        0.021,
        "pine",
        10,
    )
    for i in range(7):
        s.ring(p + V([0.07, 0, 1.207 + i * 0.018]), Z, 0.023, 0.009, "straps", 9, 4)


def saddle(s, p):
    # Freestanding pack saddle on a trestle.
    for j in [-1, 1]:
        for a in (-1, 1):
            s.rod(
                p + V([a * 0.327, j * 0.273, 0]),
                p + V([-a * 0.04, j * 0.273, 0.761]),
                0.034,
                "cedar",
            )
    s.rod(p - 0.407 * Y + 0.704 * Z, p + 0.407 * Y + 0.704 * Z, 0.074, "pine")
    a, b = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(-1, 1, 11))
    t = p + np.stack(
        [0.364 * np.sin(1.213 * a), 0.407 * b, 0.791 - 0.287 * a * a + 0.018 * b * b], 2
    )
    s.panel(t, "dye")
    for i in (1, 3, 8):
        s.panel(t[i : i + 2] + 0.004 * Z, "flax")
    for j in [-1, 1]:
        s.line(
            [
                p + 0.285 * j * Y + V([i, 0, 0.807 - 1.87 * i * i])
                for i in np.linspace(-0.348, 0.348, 9)
            ],
            0.029,
            "oak",
            7,
        )
        s.bulb(p + 0.38 * j * X + 0.476 * Z, [0.132, 0.355, 0.245], "wicker", q=0.34)
        for k in (-0.213, 0.213):
            s.line(
                [
                    p + V([j * 0.028, k, 0.824]),
                    p + V([j * 0.253, k, 0.752]),
                    p + V([j * 0.489, k, 0.71]),
                    p + V([j * 0.516, k, 0.583]),
                    p + V([j * 0.516, k, 0.279]),
                    p + V([j * 0.331, k, 0.22]),
                ],
                0.016,
                "straps",
                6,
            )
    bundle(s, p + Z * 0.815, 0.5 * pi, 0.601)


def wheel(s, p):
    s.rod(p - X * 0.135, p + X * 0.135, 0.083, "cedar", 12)
    s.ring(p, X, 0.495, 0.039, "pine", 32, 7)
    s.ring(p, X, 0.529, 0.012, "iron", 40, 6)
    for a in np.arange(10) * pi / 5:
        ray = Z * cos(a) + Y * sin(a)
        s.rod(p + ray * 0.056, p + ray * 0.496, 0.025, "oak", 6, end=0.017)


def cart(s, p, detail=True):
    s.rod(p - 0.893 * X + 0.541 * Z, p + 0.893 * X + 0.541 * Z, 0.056, "oak")
    for side in (-1, 1):
        wheel(s, p + side * 0.781 * X + 0.541 * Z)
        for y in (-0.812, 0, 0.812):
            s.B(p + V([side * 0.609, y, 0.874]), 0.077, 0.085, 0.628, "oak")
        for z in (0.745, 0.91, 1.083):
            s.B(p + V([side * 0.561, 0, z]), 0.044, 1.796, 0.13, "pine")
        s.B(p + V([side * 0.424, 1.263, 0.604]), 0.076, 4.232, 0.083, "cedar")
        for z in (0.758, 0.921):
            s.B(p + V([0, 0.832 * side, z]), 1.079, 0.047, 0.128, "pine")
    for j in range(7):
        s.B(p + V([(j - 3) * 0.167, 0, 0.669]), 0.165, 1.814, 0.056, "pine")
    for x in [-0.283, 0.111, 0.386]:
        for y in [-0.578, 0.078, 0.51]:
            if x > 0.35 and y < 0:
                continue
            bag(
                s,
                p + V([x, y, 0.697]),
                0.137 if x > 0 else 0.196,
                s.rng.choice(["tow", "flax", "straw", "linen"]),
                detail,
            )
    bundle(s, p + V([0, -0.438, 1.043]), 0.017, 0.813)
    if detail:
        for a in [-1, 1]:
            s.rope(
                p + V([a * 0.61, 0.816, 1.116]),
                p + V([a * 0.61, -0.811, 1.116]),
                0.013,
                0.18,
            )
        for j in range(3):
            s.rod(
                p + V([-0.083, 0.26, 1.081 + 0.071 * j]),
                p + V([0.54, 0.26, 1.081 + 0.071 * j]),
                0.039,
                "reed",
                7,
            )
