"""Four hinged doors, continuous shoulder line, loaded tyres and a furnished cabin."""

from math import cos, pi, sin

import numpy as np
from scipy.interpolate import PchipInterpolator

from cabmesh import (
    Mat,
    Model,
    V,
    X,
    Y,
    Z,
    alloy,
    black,
    chrome,
    cloth,
    mirror,
    mix,
    paint,
    rubber,
    rx,
    rz,
    screen,
    shield,
    smooth,
    trim,
    window,
)

body = paint("93a7ab")
seam = Mat("171d20", 0.37)
red = Mat("952022", 0.23, 0.38, 1)
clear = Mat("d8d4c2", 0.23, 0.52, 1)
lining = cloth("5c6366")
lighttrim = cloth("8b8982")
hub = alloy("b9b8b2", 0.33)
metal = alloy("434648", 0.48)
# Longitudinal stations. Rear bumper to front fascia.
L = -2.12
F = 2.14
A = -1.065
B = -0.205
C = 0.972
wys = [L, -2.06, -1.88, -1.52, -1.1, -0.28, 0.52, 1.22, 1.66, 1.98, 2.1, F]
width = PchipInterpolator(
    wys,
    [0.679, 0.753, 0.817, 0.864, 0.876, 0.882, 0.88, 0.868, 0.85, 0.786, 0.739, 0.688],
)
waist = PchipInterpolator(
    wys,
    [
        0.784,
        0.808,
        0.838,
        0.872,
        0.873,
        0.842,
        0.821,
        0.799,
        0.758,
        0.703,
        0.653,
        0.632,
    ],
)


def edge(y):
    y = V(y)
    d = np.minimum(abs(y + 1.315), abs(y - 1.34))
    return (
        0.176
        + 0.16 * smooth(0.407, 0.355, d)
        + np.sqrt(np.maximum(0.0, 0.363**2 - d * d))
        + 0.049 * smooth(1.81, 2.11, abs(y))
    )


def side(s, y, z):
    return s * (
        width(y)
        - 0.038 * ((z - 0.54) / 0.36) ** 2
        - 0.009 * smooth(0.705, 0.797, z)
        + 0.009 * np.exp(-(((z - 0.68) / 0.042) ** 2))
    )


def tyre(v, s, y, light):
    org = V([s * 0.754, y, 0.298])

    def at(z):
        return org + s * X * z

    v.spin(
        org,
        X,
        [
            (-0.1, 0.208),
            (-0.112, 0.24),
            (-0.108, 0.278),
            (-0.092, 0.307),
            (-0.08, 0.316),
            (-0.05, 0.317),
            (0.05, 0.317),
            (0.08, 0.316),
            (0.092, 0.307),
            (0.108, 0.278),
            (0.112, 0.24),
            (0.1, 0.208),
        ],
        rubber,
        52,
        0.001,
    )
    v.spin(org, X, [(-0.1, 0.21), (0.1, 0.21)], black, 40)
    v.spin(
        org,
        s * X,
        [
            (0.035, 0),
            (0.04, 0.179),
            (0.062, 0.21),
            (0.107, 0.218),
            (0.111, 0.209),
            (0.105, 0.198),
            (0.06, 0.17),
        ],
        metal,
        36,
    )
    v.ring(at(0.108), s * X, 0.207, 0.006, hub, 40, 5)
    v.spin(
        org,
        s * X,
        [(0.055, 0), (0.064, 0.137), (0.069, 0.145), (0.076, 0.133)],
        alloy("6e6c64", 0.62),
        32,
    )
    v.spin(
        org, s * X, [(0.068, 0.066), (0.1, 0.063), (0.113, 0.046), (0.114, 0)], hub, 22
    )
    for k in range(5):
        a = k * 2 * pi / 5 + 0.19
        d = Y * cos(a) + Z * sin(a)
        v.rod(at(0.104) + d * 0.039, at(0.117) + d * 0.039, 0.009, metal, 7)
        for spin in (-1, 1):
            u = Y * cos(a + 0.14 * spin) + Z * sin(a + 0.14 * spin)
            v.box(at(0.093) + u * 0.122, [0.026, 0.15, 0.026], hub, rx(a + 0.14 * spin))
    if light:
        return
    for r in (0.227, 0.249, 0.276):
        v.ring(at(0.109), X, r, 0.00155, Mat("363432"), 42, 4)
    for j in [-0.056, -0.019, 0.019, 0.056]:
        v.spin(at(j), X, [(-0.004, 0.3175), (0.004, 0.3175)], black, 48, 0.0024)
    for sign in (-1, 1):
        a = (
            np.linspace(0, 2 * pi, 67)[:-1, None, None]
            + sign * np.array([0.0, 0.09])[None, :, None]
        )
        d = Y * np.cos(a) + Z * np.sin(a)
        t = -Y * np.sin(a) + Z * np.cos(a)
        p = org + 0.3178 * d + np.array([0.016, 0.09])[None, :, None] * X * sign
        q = np.stack((p - 0.0028 * t, p + 0.0028 * t), 2)
        q[:, :, :, 2] = np.maximum(q[:, :, :, 2], 0.0027)
        v.add(
            q,
            np.concatenate(
                [np.array([[0, 1, 2], [1, 3, 2]]) + 4 * i for i in range(len(q))]
            ),
            black,
        )


def bodywork(v, s, start, end, door=False):
    ys = np.linspace(
        start if start == L else start + 0.0021,
        end if end == F else end - 0.0021,
        max(9, int(58 * (end - start))),
    )
    y, k = np.meshgrid(ys, [0, 0.06, 0.23, 0.46, 0.63, 0.76, 0.83, 0.87, 0.91, 0.96, 1])
    z = mix(edge(y), waist(y), k)
    p = np.stack((side(s, y, z), y, z), 2)
    v.panel(p, body)
    if door:
        v.panel([p[0], p[0] - s * 0.094 * X], body)
        v.panel([p[-1], p[-1] - s * 0.083 * X + Z * 0.004], trim)
        for i in (0, -1):
            v.panel([p[:, i], p[:, i] - s * 0.078 * X], body)
    else:
        v.panel([p[0], p[0] - s * 0.17 * X], black)
    h = np.maximum(edge(ys) + 0.007, 0.335)
    x = side(s, ys, h)
    j = (edge(ys) > 0.206) & (abs(ys) < 1.79)
    if sum(j) > 1:
        v.line(np.stack([x[j], ys[j], h[j]], 1), 0.009, trim, 6)
    for dz, rad, m in [(-0.016, 0.008, chrome), (-0.032, 0.005, trim)]:
        z = waist(ys) + dz
        v.line(np.stack([side(s, ys, z) + s * 0.002, ys, z], 1), rad, m, 6)
    if not door:
        return
    # Inner panel, soft armrest, release and map pocket.
    y = (start + end) * 0.5
    length = end - start
    v.soft([s * 0.758, y, 0.611], [0.103, length - 0.047, 0.434], trim, 0.038, n=2)
    v.soft([s * 0.706, y, 0.653], [0.042, length * 0.84, 0.15], lining, 0.019, n=2)
    v.soft(
        [s * 0.678, y - 0.036, 0.566], [0.094, length * 0.58, 0.068], trim, 0.024, n=2
    )
    v.soft([s * 0.684, y + 0.16, 0.693], [0.026, 0.132, 0.044], black, 0.011, n=2)
    v.rod([s * 0.666, y + 0.105, 0.702], [s * 0.668, y + 0.206, 0.683], 0.009, chrome)
    v.soft([s * 0.674, y, 0.329], [0.051, length * 0.61, 0.15], trim, 0.025, n=2)
    v.box([s * 0.722, y, 0.279], [0.115, length * 0.6, 0.066], trim)
    if start == B and s == -1:
        # Ribbed translucent bottle above the lip of the pocket.
        c = V([s * 0.696, y - 0.137, 0.322])
        v.spin(
            c,
            Z,
            [
                (0, 0),
                (0.004, 0.03),
                (0.03, 0.034),
                (0.121, 0.033),
                (0.147, 0.036),
                (0.184, 0.024),
                (0.194, 0.015),
            ],
            Mat("7ba9b9", 0.16, 0.28, 1),
            18,
        )
        v.spin(c, Z, [(0.066, 0.034), (0.115, 0.034)], Mat("cedddc"), 16)
        for height in [0.125, 0.132, 0.139, 0.146, 0.153]:
            v.ring(c + Z * height, Z, 0.035, 0.0016, clear, 16, 4)
        v.rod(c + 0.191 * Z, c + 0.212 * Z, 0.016, Mat("225282"), 14)
    # Recessed exterior pull.
    y = start + 0.188
    z = waist(y) - 0.104
    x = side(s, y, z)
    v.oval([x, y, z], [0.012, 0.104, 0.034], paint("637679"), n=14, b=6)
    v.soft([x + 0.021 * s, y, z + 0.006], [0.031, 0.16, 0.027], body, 0.012, n=3)


def canopy(v):
    # Compound transverse curvature and a wider roof at the B pillar.
    def band(y0, y1, z0, z1, w0, w1, bow, m, back=False):
        x, t = np.meshgrid(np.linspace(-1, 1, 31), np.linspace(0, 1, 14))
        y = mix(y0, y1, t) + bow * (1 - x * x) * np.sin(pi * t)
        z = mix(z0, z1, t) + (1 - x * x) * (0.043 + 0.028 * np.sin(pi * t))
        w = mix(w0, w1, t) + 0.019 * np.sin(pi * t)
        panel = np.stack((w * x, y, z), 2)
        v.panel(panel, m)
        for a in [panel[0], panel[-1]]:
            v.line(a, 0.021, trim)
        for a in [panel[:, 0], panel[:, -1]]:
            v.line(a, 0.053, body, 12)
            v.line(a - Z * 0.021, 0.047, lighttrim, 9)
        if back:
            for a in panel[2:-1:2]:
                v.line(a + Z * 0.002, 0.00085, "6d4931", 4)

    band(0.526, 1.187, 1.337, 0.809, 0.666, 0.811, 0.038, shield)
    band(-0.918, -1.72, 1.332, 0.872, 0.662, 0.813, -0.048, window, True)
    x, t = np.meshgrid(np.linspace(-1, 1, 29), np.linspace(0, 1, 23))
    y = mix(-0.936, 0.548, t)
    z = 1.345 + 0.066 * (1 - x * x) + 0.054 * np.sin(pi * t)
    p = np.stack([x * (0.678 + 0.031 * np.sin(pi * t)), y, z], 2)
    v.panel(p, body)
    v.panel(p - 0.036 * Z, lighttrim)
    for i in [0, -1]:
        v.line(p[:, i], 0.038, body, 12)
        v.line(p[:, i] - Z * 0.026, 0.016, black)
        v.line(p[:, i] * V([0.9, 1, 1]) + Z * 0.023, 0.007, trim, 6)
    for i in [0, -1]:
        v.panel([p[i], p[i] - Z * 0.036], body)
    for s in [-1, 1]:
        v.line(
            [[s * 0.79, B, 0.799], [s * 0.758, B, 1.12], [s * 0.705, B, 1.356]],
            0.055,
            trim,
            8,
        )
        v.line(
            [
                [s * 0.741, -1.589, 0.817],
                [s * 0.706, -1.289, 1.103],
                [s * 0.643, -0.921, 1.314],
            ],
            0.071,
            body,
            10,
        )
        v.quad(
            [s * 0.83, -1.717, 0.856],
            [s * 0.819, A, 0.835],
            [s * 0.683, -0.839, 1.362],
            [s * 0.669, -0.944, 1.342],
            body,
        )
        v.quad(
            [s * 0.847, -1.716, 0.861],
            [s * 0.841, A, 0.87],
            [s * 0.774, A, 0.823],
            [s * 0.783, -1.716, 0.835],
            body,
        )
        v.quad(
            [s * 0.829, C, 0.799],
            [s * 0.819, 1.19, 0.808],
            [s * 0.669, 0.52, 1.338],
            [s * 0.68, 0.461, 1.337],
            body,
        )
        y = np.linspace(-0.88, 0.47, 14)
        v.line(
            np.stack((0.611 * s + 0 * y, y, 1.374 + 0.048 * np.cos(y * 2.4)), 1),
            0.008,
            trim,
        )
    v.rod([0,-1.524,.921],[0,-1.524,.58],.012,black)
    v.soft([0, -1.524, 0.921], [0.348, 0.051, 0.034], red, 0.016, n=2)
    # Wipers seated above the cowl.
    for lo in (-0.61, 0.045):

        def wiper(x, t):
            u = x / (0.666 + 0.145 * t + 0.019 * sin(pi * t))
            y = 0.526 + 0.661 * t + 0.038 * (1 - u * u) * sin(pi * t)
            z = 1.337 - 0.528 * t + (1 - u * u) * (0.043 + 0.028 * sin(pi * t))
            return np.stack((x, y + 0.017, z + 0.015), -1)

        blade = wiper(np.linspace(lo, lo + 0.567, 21), 0.909)
        v.line(blade, 0.009, trim)
        v.rod(wiper(lo, 0.988), blade[10], 0.009, black)
        v.rod(wiper(lo, 0.988), wiper(lo, 0.988) - Z * 0.042, 0.013, trim)


def door_glass(v, s, front):
    y0, y1, t0, t1 = (B, C, B, 0.507) if front else (A, B, -0.883, B)
    u, k = np.meshgrid(np.linspace(0, 1, 17), np.linspace(0, 1, 11))
    y = mix(mix(y0 + 0.015, y1 - 0.015, u), mix(t0 + 0.014, t1 - 0.014, u), k)
    z = mix(waist(y) - 0.003, 1.331 + 0.048 * np.cos((y + 0.19) * 2.09), k)
    x = mix(
        side(s, y, waist(y)) - 0.028 * s,
        s * (0.68 + 0.019 * np.cos((y + 0.19) * 2.09)),
        k,
    ) + s * 0.025 * np.sin(pi * k)
    p = np.stack((x, y, z), 2)
    v.panel(p, window)
    for arr in [p[:, 0], p[:, -1], p[-1], p[0]]:
        v.line(arr, 0.026, black, 7)
    v.line(p[-1] + Z * 0.013, 0.013, body)
    if not front:
        v.line(p[:, 3], 0.014, trim)
        return
    c = V([s * 0.96, 0.814, 0.904])
    v.rod(c - V([s * 0.151, 0.008, 0.051]), c, 0.038, trim)
    v.oval(c, [0.136, 0.091, 0.067], body, rz(s * 0.14), n=18, power=0.72)
    v.oval(c - 0.073 * Y, [0.123, 0.023, 0.062], trim, rz(s * 0.14), n=14, power=0.71)
    v.oval(c - 0.088 * Y, [0.113, 0.016, 0.052], mirror, rz(s * 0.14), n=16, power=0.72)


def ends(v, simple):
    for front in [False, True]:
        d = 1 if front else -1
        tip = F if front else L
        y0 = 1.18 if front else -1.716
        y, x = np.meshgrid(np.linspace(y0, tip, 32), np.linspace(-1, 1, 43))
        z = (
            waist(y)
            + 0.045 * (1 - x * x)
            + 0.017 * np.exp(-(((abs(x) - 0.75) / 0.091) ** 2))
        )
        p = np.stack((x * abs(side(1, y, waist(y))), y, z), 2)
        v.panel(p, body)
        for j in [6, -7]:
            v.line(p[j] + Z * 0.0005, 0.002, seam)
        # Join the apron and rollover to the same edge curves as the sides.
        t = np.linspace(-1, 1, 63)
        x, k = np.meshgrid(t, np.linspace(0, 1, 29))
        span = side(1, tip, waist(tip))
        lip = 0.076 * (1 - x * x)
        y = tip + d * lip
        z = mix(edge(tip), waist(tip), k) + k * (1 - x * x) * 0.045
        sx = side(1, tip, mix(edge(tip), waist(tip), k))
        p = np.stack((x * sx, y, z), 2)
        v.panel(p, body)
        upper = np.stack(
            (
                t * span,
                np.zeros_like(t) + tip,
                waist(tip)
                + 0.045 * (1 - t * t)
                + 0.017 * np.exp(-(((abs(t) - 0.75) / 0.091) ** 2)),
            ),
            1,
        )
        v.panel([upper, p[-1]], body)
        v.line(p[4] + Y * d * 0.009, 0.027, trim, 10)
        v.line(p[6] + Y * d * 0.014, 0.004, chrome, 6)
        v.panel([p[0], p[0] - Y * d * 0.126], trim)
        for s in [-1, 1]:
            x, u = np.meshgrid(np.linspace(0.377, span, 21), np.linspace(0, 1, 7))
            z = (
                (0.479 if front else 0.556)
                + 0.111 * u
                + (0.037 if front else 0.039) * ((x - 0.377) / (span - 0.377))
            )
            x = x / float(span) * side(1, tip, z)
            y = tip + d * (0.076 * (1 - (x / side(1, tip, z)) ** 2) + 0.008)
            a = np.stack((s * x, y, z), 2)
            y, u = np.meshgrid(tip - d * np.linspace(0, 0.28, 17), np.linspace(0, 1, 7))
            z = (0.516 if front else 0.595) + 0.111 * u + 0.081 * ((tip - y) * d / 0.28)
            b = np.stack((side(s, y, z) + s * 0.006, y, z), 2)
            a = np.concatenate((a, b), axis=1)
            v.panel(a, clear if front else red)
            for line in [a[0], a[-1], a[:, -1], a[:, 0]]:
                v.line(line, 0.0065, trim)
            for i in [1, 2, 4, 5]:
                v.line(
                    a[i] + Y * d * 0.002,
                    0.0031,
                    hub if front or i == 2 else "cc4330",
                    5,
                )
            if not simple:
                for i in range(1, len(a[0])):
                    v.line(
                        a[:, i] + d * 0.0011 * Y,
                        0.0012,
                        chrome if front else "c04034",
                        4,
                    )
            strip = p[7, 7:16].copy()
            strip[:, 0] *= s
            v.line(strip + Y * d * 0.006, 0.015, red if not front else trim, 7)
        tip = tip + d * 0.073
        if front:
            v.soft([0, tip + 0.046, 0.517], [0.718, 0.039, 0.151], black, 0.019, n=3)
            v.soft([0, tip + 0.047, 0.333], [0.879, 0.03, 0.112], trim, 0.012, n=2)
            for i in range(5):
                v.box([0, tip + 0.067, 0.463 + i * 0.027], [0.68, 0.005, 0.006], metal)
            for i in range(18):
                v.box(
                    [0.045 * (i - 8.5), tip + 0.065, 0.334], [0.01, 0.006, 0.087], black
                )
        else:
            v.soft([0, tip - 0.018, 0.5], [0.574, 0.024, 0.165], trim, 0.01, n=3)
            v.box(
                [0, tip - 0.033, 0.505], [0.461, 0.012, 0.113], Mat("abaea4", 0.6, 0.18)
            )
            v.soft([0, tip - 0.014, 0.628], [0.552, 0.042, 0.023], chrome, 0.009, n=2)
            v.rod(
                [-0.481, tip + 0.096, 0.186],
                [-0.481, tip - 0.027, 0.186],
                0.034,
                black,
                22,
            )
            v.ring([-0.481, tip - 0.028, 0.186], Y, 0.034, 0.0024, chrome, 20, 5)


def seat(v, s):
    x = s * 0.387
    leather = Mat("33363a", 0.49, 0, 0, 0, "cast", 0.13)
    v.soft([x, -0.063, 0.362], [0.455, 0.46, 0.153], leather, 0.063, n=4)
    v.soft([x, -0.061, 0.445], [0.479, 0.503, 0.126], lining, 0.053, n=3)
    # Bolstered seat back with a curved lumbar insert and top stitching.
    v.soft([x, -0.331, 0.774], [0.495, 0.161, 0.639], leather, 0.071, rx(0.181), 4)
    v.soft([x, -0.255, 0.78], [0.303, 0.097, 0.528], lining, 0.041, rx(0.181))
    for dx in (-1, 1):
        v.soft([x + dx * 0.196, -0.069, 0.491], [0.081, 0.434, 0.099], leather, 0.038)
        v.soft(
            [x + 0.183 * dx, -0.252, 0.764],
            [0.116, 0.16, 0.543],
            leather,
            0.054,
            rx(0.21),
        )
        for y in [-0.088, 0.098]:
            v.rod([x + y, -0.38, 0.998], [x + y, -0.406, 1.186], 0.01, chrome, 10)
        for dz in (0.0, 0.006):
            v.line(
                [
                    [x + dx * 0.188, -0.32, 0.514],
                    [x + dx * 0.216, -0.388, 0.778],
                    [x + dx * 0.19, -0.44, 1.034 - dz],
                ],
                0.0017,
                "97988c",
                5,
            )
    for k in range(6):
        v.rod(
            [x - 0.138, -0.181 - 0.014 * k, 0.644 + 0.07 * k],
            [x + 0.138, -0.181 - 0.014 * k, 0.644 + 0.07 * k],
            0.0024,
            trim,
            5,
        )
    v.soft([x, -0.406, 1.203], [0.265, 0.15, 0.213], leather, 0.064, rx(-0.081), 4)
    v.soft([x, -0.405, 0.711], [0.338, 0.059, 0.24], trim, 0.025, rx(0.19), 2)
    v.rod([x - 0.153, -0.454, 0.813], [x + 0.153, -0.454, 0.813], 0.006, lining)
    v.rod(
        [x + s * 0.328, -0.175, 1.212], [x + s * 0.253, -0.35, 0.379], 0.017, black, 5
    )
    v.box([x - s * 0.239, -0.173, 0.473], [0.035, 0.039, 0.076], "752524")


def belongings(v):
    kraft = Mat("a97742", 0.88, 0, 0, 0, "cast", 0.28)
    # A folded paper carrier with gussets, doubled rim and two rope handles.
    c = V([0.488, 0.022, 0.497])
    z, t = np.meshgrid(np.linspace(0, 1, 10), np.linspace(-1, 1, 30), indexing="ij")
    for s in [-1, 1]:
        p = c + np.stack(
            (
                0.112 * t,
                s
                * (
                    0.068
                    + 0.019 * np.sin(t * 3 + 1.9 * s) * z
                    + 0.004 * np.cos(t * 10) * z
                ),
                0.326 * z + 0.009 * z * np.sin(3 * t + s),
            ),
            2,
        )
        v.panel(p, kraft)
        v.line(p[-1], 0.002, Mat("d9b177"))
        v.line(p[-2], 0.0017, Mat("c79453"))
        v.line(p[1], 0.0017, Mat("855831"))
        a = np.linspace(0, pi, 26)
        v.line(
            c
            + np.stack(
                [
                    0.065 * np.cos(a),
                    s * (0.067 - 0.021 * np.sin(a)),
                    0.303 + 0.094 * np.sin(a),
                ],
                1,
            ),
            0.004,
            Mat("e0c38c"),
        )
        v.panel(
            c
            + np.stack(
                [s * (0.112 - 0.023 * (1 - abs(t)) * z), 0.07 * t, 0.326 * z], 2
            ),
            kraft.tint("865634"),
        )
    v.box(c + [0, 0, 0.01], [0.221, 0.133, 0.018], Mat("75451f"))
    coat = cloth("605347")
    v.oval([0.271, -0.061, 0.548], [0.153, 0.22, 0.116], coat, rz(-0.2), 26, 14, 0.59)
    u, t = np.meshgrid(np.linspace(-1, 1, 19), np.linspace(0, 1, 48))
    p = np.stack(
        [
            0.265 + 0.139 * u + 0.046 * np.sin(5 * t),
            -0.27 + 0.542 * t + 0.011 * np.sin(u * 8),
            0.61
            + 0.085 * np.sin(4.2 * t)
            - 0.013 * u * u
            + 0.017 * np.sin(8 * u + 2 * t)
            + 0.007 * np.sin(24 * u + 9 * t),
        ],
        2,
    )
    v.panel(p, coat)
    v.line(p[:, 4] + Z * 0.0017, 0.0035, "b4a28c")
    v.line(
        [
            [0.195, -0.193, 0.65],
            [0.203, -0.065, 0.677],
            [0.24, 0.158, 0.62],
            [0.31, 0.222, 0.587],
        ],
        0.057,
        coat,
        13,
    )
    for i in range(3):
        v.oval(p[8 + i * 9, 6] + Z * 0.008, [0.011, 0.011, 0.004], metal, n=9, b=4)
    for i in range(3):
        v.ring([0.293, 0.208 + i * 0.006, 0.584], Y, 0.056, 0.0025, "958976", 15, 5)


def dashboard(v):
    v.soft([0, 0.794, 0.677], [1.554, 0.385, 0.365], trim, 0.086, n=4)
    v.soft([0, 0.926, 0.803], [1.572, 0.337, 0.12], trim, 0.052, n=4)
    v.line(
        [
            [-0.74, 0.593, 0.75],
            [-0.47, 0.579, 0.748],
            [0, 0.568, 0.739],
            [0.427, 0.59, 0.754],
            [0.717, 0.61, 0.807],
        ],
        0.014,
        alloy("827c71"),
    )
    v.soft([0.456, 0.59, 0.581], [0.443, 0.047, 0.188], trim, 0.021)
    v.box([0.47, 0.561, 0.65], [0.11, 0.01, 0.013], hub)
    for x in [-0.692, 0.688, -0.074, 0.074]:
        v.soft([x, 0.588, 0.79], [0.116, 0.077, 0.064], black, 0.019, n=2)
        for k in range(5):
            v.box([x, 0.549, 0.77 + k * 0.01], [0.11, 0.004, 0.0038], metal)
    v.soft([0, 0.571, 0.588], [0.319, 0.18, 0.284], black, 0.051)
    v.soft([0, 0.481, 0.633], [0.238, 0.031, 0.114], screen, 0.014)
    for i in [-1, 0, 1]:
        v.rod(
            [i * 0.087, 0.49, 0.519],
            [i * 0.087, 0.45, 0.519],
            0.026,
            alloy("61656a"),
            24,
        )
        v.rod([i * 0.087, 0.449, 0.519], [i * 0.087, 0.445, 0.519], 0.022, trim, 24)
        v.box([i * 0.087, 0.442, 0.535], [0.002, 0.003, 0.008], clear)
    v.soft([-0.381, 0.697, 0.827], [0.453, 0.279, 0.173], trim, 0.075, n=4)
    for x in [-0.476, -0.301]:
        v.rod([x, 0.607, 0.804], [x, 0.55, 0.804], 0.078, black, 36)
        v.ring([x, 0.546, 0.804], Y, 0.075, 0.0028, chrome, 36, 5)
        for a in np.linspace(-0.54, 3.65, 33):
            t = X * cos(a) + Z * sin(a)
            v.rod(
                [x, 0.542, 0.804] + t * 0.058,
                [x, 0.542, 0.804] + t * 0.067,
                0.0012,
                clear,
                4,
            )
        v.rod([x, 0.54, 0.804], [x - 0.051, 0.54, 0.784], 0.0016, red, 5)
    # Wheel tilts away at its upper rim.
    hubpos = V([-0.383, 0.37, 0.782])
    axis = unit3([0, 1, -0.375])
    v.rod([-0.38, 0.66, 0.692], hubpos, 0.058, black, 16)
    v.ring(hubpos, axis, 0.169, 0.019, trim, 60, 10)
    v.soft(hubpos, [0.158, 0.091, 0.126], trim, 0.041, rx(-0.27), 4)
    for d in [-X, X, -unit3([0, 0.375, 1])]:
        v.rod(hubpos, hubpos + d * 0.169, 0.019, trim, 11)
        v.rod(hubpos - 0.019 * Y, hubpos + d * 0.152 - 0.012 * Y, 0.005, metal, 9)
    v.rod([-0.436, 0.458, 0.752], [-0.592, 0.418, 0.778], 0.01, black)
    v.soft([0, 0.052, 0.31], [0.24, 0.986, 0.217], trim, 0.043, n=2)
    v.rod([0, 0.256, 0.381], [0, 0.214, 0.542], 0.015, metal)
    v.oval([0, 0.217, 0.547], [0.045, 0.044, 0.061], trim, n=12)
    v.soft([0, -0.186, 0.465], [0.171, 0.294, 0.091], lining, 0.04)
    v.rod([0, 0.558, 1.327], [0, 0.458, 1.224], 0.017, trim)
    v.soft([0, 0.449, 1.213], [0.247, 0.051, 0.079], black, 0.021, rz(0.134))
    v.soft([0.005, 0.424, 1.214], [0.225, 0.014, 0.062], mirror, 0.006, rz(0.134))
    for s in [-1, 1]:
        v.soft([s * 0.361, 0.342, 1.322], [0.473, 0.211, 0.036], lighttrim, 0.016)


def unit3(x):
    return V(x) / np.linalg.norm(x)


def car(simple=False):
    v = Model("Compact")
    v.box([0, 0, 0.194], [1.43, 3.959, 0.101], black)
    v.box([0, -1.474, 0.549], [1.501, 0.934, 0.48], trim)
    v.soft([0, -0.919, 0.493], [1.315, 0.43, 0.198], lining, 0.066, n=2)
    v.soft([0, -1.102, 0.736], [1.454, 0.208, 0.509], lining, 0.065, rx(0.19), 2)
    v.box([0, 1.457, 0.512], [1.591, 0.808, 0.32], trim)
    for s in [-1, 1]:
        for y in (-1.315, 1.34):
            tyre(v, s, y, simple)
        bodywork(v, s, L, A)
        bodywork(v, s, C, F)
        v.soft([s * 0.784, -0.001, 0.187], [0.131, 1.86, 0.079], body, 0.022, n=2)
        v.line(
            [
                [s * 0.827, -0.877, 0.187],
                [s * 0.836, 0.046, 0.171],
                [s * 0.826, 0.917, 0.182],
            ],
            0.009,
            trim,
        )
    ends(v, simple)
    canopy(v)
    v.node = "Cabin"
    if not simple:
        dashboard(v)
        seat(v, -1)
        seat(v, 1)
        v.node = "On_seat"
        belongings(v)
    for s, k in [(-1, "L"), (1, "R")]:
        for front, start, end in [(False, A, B), (True, B, C)]:
            v.node = "Door_" + k + ("_front" if front else "_back")
            v.pivots[v.node] = (V([0.809 * s, end, 0.479]), s)
            bodywork(v, s, start, end, True)
            door_glass(v, s, front)
    return v
