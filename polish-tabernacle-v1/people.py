"""Draped figures. The shoulder line, palm, knuckles and soles share the same guides."""

import numpy as np
from atelier import V, X, Y, Z, rx, ry, rz, unit, pi, cos, sin


def sleeve(s, pts, width, mat, tuck=0):
    pts = V(pts)
    axis = unit(np.gradient(pts, axis=0))
    u = unit(np.cross(Y if abs(axis[0, 1]) < 0.84 else X, axis))
    v = np.cross(axis, u)
    a = np.linspace(0, 2 * pi, 29)[None, :, None]
    b = np.arange(len(pts))[:, None, None]
    w = V(width)[:, None, None] * (1 + tuck * np.cos(7 * a + 0.41 * b))
    s.panel(
        pts[:, None, :] + w * (u[:, None, :] * np.cos(a) + v[:, None, :] * np.sin(a)),
        mat,
        True,
    )


def folds(s, guide, mat, phase, start=0, end=2 * pi, k=0.015):
    from scipy.interpolate import PchipInterpolator

    # height, centre, half width, half depth, strength of folds, swept hem
    g = V(guide)
    t = np.linspace(0, len(g) - 1, (len(g) - 1) * 4 + 1)
    z, y, w, d, f, h = PchipInterpolator(np.arange(len(g)), g)(t).T[:, :, None]
    a = np.linspace(start, end, 81)[None, :]
    p = phase + z * 1.32 + 2 * np.sin(a + 0.58 * z) + h * 4
    depth = (
        f
        * k
        * (
            np.cos(14 * a + p)
            + 0.57 * np.cos(21 * a - p * 0.6)
            + 0.31 * np.sin(34 * a + p)
        )
    )
    s.panel(
        np.stack(
            [
                (w + depth) * np.cos(a),
                (d + depth) * np.sin(a) + y,
                z + h * np.sin(a) + 0.004 * f * np.sin(a * 6 + p),
            ],
            2,
        ),
        mat,
        end - start >= 2 * pi - 1e-6,
    )


def arm(s, sign, top, elbow, wrist, cloth):
    side = "right" if sign > 0 else "left"

    def joint(k, p):
        s.points.append((side + "_" + k, p))

    joint("arm", top)
    joint("elbow", elbow)
    joint("hand", wrist)
    u = unit(wrist - elbow)
    v = unit(np.cross(X, u))
    w = unit(np.cross(u, v)) * sign
    for a, b, r, t in [(top, elbow, 0.082, 0.07), (elbow, wrist, 0.057, 0.029)]:
        s.rod(a, b, r, "skin", 16, end=t)
    s.oval(elbow, [0.06] * 3, "skin")
    sleeve(
        s,
        [
            top + Z * 0.029,
            top,
            (2 * top + elbow) / 3,
            (top + elbow * 2) / 3,
            elbow,
            elbow + 0.34 * (wrist - elbow),
        ],
        [0.068, 0.087, 0.084, 0.099, 0.086, 0.073],
        cloth,
        0.09,
    )
    s.oval(top, [0.078, 0.074, 0.069], cloth)
    s.oval(wrist + 0.035 * u, [0.024, 0.043, 0.061], "skin", V([w, v, u]).T)
    for n, key in enumerate(("index", "middle", "ring", "pinky")):
        p = wrist + 0.075 * u + v * (1.5 - n) * 0.0195
        pts = [p]
        for i, length in enumerate([0.035, 0.024, 0.018]):
            a = 0.12 + 0.32 * i
            pts.append(
                pts[-1]
                + length * [0.96, 1.0, 0.97, 0.82][n] * (cos(a) * u - sin(a) * w)
            )
        for i, p in enumerate(pts):
            joint(key + "_" + str(i + 1), p)
        s.line(pts, 0.0092, "skin", 8)
        s.oval(pts[-1], [0.0093] * 3, "skin", n=8, b=5)
    s.line(
        [
            wrist + v * 0.027,
            wrist + v * 0.048 + u * 0.036,
            wrist + v * 0.046 + u * 0.071 - w * 0.021,
        ],
        0.013,
        "skin",
        9,
    )


def figure(s, key, at, yaw, scale, cloth, wrap, style="walk", step=1):
    sit = style == "sit"
    hood = style in ("walk", "veil")
    bent = style in ("road", "walk")
    lift = -0.42 if sit else 0.0
    with s.item(key, at, yaw, scale, "person"):
        s.points.append(("hips", V([0, 0, 0.91 + lift])))
        for sign in (-1, 1):
            shift = 0.38 if sit else sign * 0.132 * step if bent else sign * 0.064
            side = "right" if sign == 1 else "left"
            heel = V([sign * 0.092, shift, 0.082])
            s.points.extend(
                [(side + "_foot", heel), (side + "_toe", heel + Y * 0.16 - Z * 0.057)]
            )
            s.oval(heel + [0, 0.046, -0.068], [0.054, 0.127, 0.014], "hide", power=0.57)
            s.oval(heel + [0, 0.046, -0.037], [0.048, 0.122, 0.026], "skin", power=0.71)
            knee = V([sign * 0.096, shift * 0.572, 0.48])
            s.rod(heel - Z * 0.032, knee, 0.037, "skin", end=0.07)
            s.rod(knee, V([sign * 0.102, 0, 0.91 + lift]), 0.068, cloth, end=0.092)
            s.line(
                [
                    heel + [-0.047, 0.065, -0.054],
                    heel + [0, 0.043, -0.006],
                    heel + [0.047, 0.065, -0.054],
                ],
                0.009,
                "hide",
            )
        bottom = (
            [
                [0.102, 0.37, 0.201, 0.153, 1, 0.008],
                [0.264, 0.387, 0.187, 0.127, 1, 0],
                [0.411, 0.393, 0.193, 0.172, 0.78, 0.005],
                [0.441, 0.209, 0.205, 0.308, 0.7, 0.025],
                [0.514, 0.128, 0.201, 0.288, 0.44, 0.026],
            ]
            if sit
            else [
                [0.109, 0, 0.228, 0.261 if bent else 0.18, 1, 0.014],
                [0.34, 0.008, 0.21, 0.25 if bent else 0.161, 1, 0.032],
                [0.58, 0.016, 0.203, 0.226 if bent else 0.158, 0.74, 0.006],
                [0.82, 0, 0.185, 0.155, 0.59, 0],
            ]
        )
        back = 0.095 if sit else 0.161 if bent else 0.015
        g = bottom + [
            [z + lift, y, w, d, f, h]
            for z, y, w, d, f, h in [
                (0.996, 0.014, 0.166, 0.121, 0.53, 0),
                (1.052, 0.013, 0.149, 0.117, 0.31, 0.006),
                (1.123, back * 0.427, 0.176, 0.14, 0.55, 0.009),
                (1.308, back, 0.2, 0.138, 0.31, 0.015),
                (1.406, back, 0.207, 0.12, 0.31, 0.011),
                (1.457, back, 0.112, 0.087, 0.11, 0),
            ]
        ]
        folds(s, g, cloth, yaw * 0.1)
        s.oval([0, back, 1.426 + lift], [0.172, 0.097, 0.049], cloth)
        s.rod(
            [0, back, 1.397 + lift], [0, back + 0.043, 1.611 + lift], 0.066, "skin", 22
        )
        head = V([0, back + (0.112 if sit else 0.047), 1.579 + lift])
        R = rx(-0.51 if sit else -0.092)
        s.oval(head, [0.085, 0.106, 0.122], "skin", R, n=30, b=22, power=0.851)
        if style == "priest":
            s.oval(
                head + [0, -0.016, 0.079],
                [0.114, 0.143, 0.109],
                "linen",
                rx(0.1),
                n=36,
                b=17,
                power=0.711,
            )
            for j in range(6):
                s.ring(
                    head + [0, -0.016, 0.013 + j * 0.025],
                    unit(V([0.076 * cos(j), 0.14 * sin(j), 1])),
                    0.124 - 0.0017 * j,
                    0.017,
                    "linen",
                    n=40,
                )
            for j in range(5):
                s.ring(
                    [0, 0.027, 0.979 + j * 0.016],
                    unit(V([0.012, 0.019 * sin(j), 1])),
                    0.20,
                    0.014,
                    "linen",
                    n=44,
                )
            s.line(
                [
                    [0.129, -0.095, 1.054],
                    [0.122, -0.154, 1.008],
                    [0.136, -0.164, 0.863],
                    [0.164, -0.136, 0.649],
                ],
                0.026,
                "linen",
                10,
            )
        if hood:
            folds(
                s,
                [
                    [z + lift, back + y, w, d, f, h]
                    for z, y, w, d, f, h in [
                        (0.972, -0.05, 0.196, 0.219, 1.21, 0.076),
                        (1.309, 0, 0.294, 0.209, 1.16, 0.052),
                        (1.426, 0.014, 0.308, 0.198, 0.77, 0.012),
                        (1.476, 0.028, 0.154, 0.145, 0.44, 0.012),
                        (1.601, 0.04, 0.11, 0.118, 0.18, 0.006),
                        (1.675, 0.04, 0.088, 0.099, 0.12, 0),
                        (1.71, 0.04, 0.048, 0.053, 0.06, 0),
                        (1.717, 0.04, 0.001, 0.001, 0.03, 0),
                    ]
                ],
                wrap,
                step,
                2.07,
                7.374,
            )
            s.oval(head + [0, -0.009, 0.049], [0.092, 0.119, 0.09], wrap, R, n=34)
        else:
            s.oval(
                head + [0, -0.025, 0.039], [0.098, 0.111, 0.113], "hair", R, power=0.84
            )
            for j in range(12):
                a = pi * (j + 0.5) / 12
                s.oval(
                    head
                    + [
                        0.063 * cos(a),
                        0.055 + 0.04 * sin(a),
                        -0.071 + 0.026 * cos(2 * a),
                    ],
                    [0.018, 0.029, 0.045],
                    "hair",
                    R,
                    n=12,
                )
            s.oval(head + [0, 0.065, -0.074], [0.074, 0.057, 0.068], "hair", R)
            s.oval(head + [0, 0.109, -0.023], [0.014, 0.028, 0.028], "skin", R)
            for sign in (-1, 1):
                s.oval(
                    head + [sign * 0.082, 0.013, -0.018], [0.014, 0.021, 0.032], "skin"
                )
            for j in range(21):
                a = j * 2 * pi / 21
                s.oval(
                    head
                    + [
                        0.079 * cos(a),
                        -0.023 + 0.092 * sin(a),
                        0.039 + 0.019 * sin(3 * a),
                    ],
                    [0.023, 0.024, 0.039],
                    "hair",
                    R,
                    n=10,
                    b=6,
                )
            if style == "royal":
                s.oval(
                    head + [0, 0, 0.119], [0.15, 0.141, 0.14], "deepblue", n=24, b=16
                )
                for i in [-1, 1]:
                    s.oval(
                        head + [i * 0.119, 0.013, -0.043],
                        [0.059, 0.104, 0.179],
                        "deepblue",
                        ry(-i * 0.123),
                    )
                for i in range(4):
                    s.ring(
                        head + Z * (0.027 + i * 0.041), Z, 0.149, 0.009, "gold", n=20
                    )
            if style == "guard":
                s.oval(head + [0, -0.029, 0.071], [0.115, 0.134, 0.095], "bronze")
                s.ring(head + [0, -0.021, 0.039], Z, 0.115, 0.013, "bronze", n=36)
                for sign in [-1, 1]:
                    s.oval(
                        head + [sign * 0.095, 0.042, -0.025],
                        [0.012, 0.043, 0.072],
                        "bronze",
                    )
            folds(
                s,
                [
                    [z + lift, y + back, w, d, f, h]
                    for z, y, w, d, f, h in [
                        (0.974, -0.031, 0.186, 0.172, 0.9, 0.039),
                        (1.124, -0.055, 0.274, 0.196, 0.82, 0.044),
                        (1.322, -0.015, 0.293, 0.188, 0.77, 0.031),
                        (1.407, 0.003, 0.249, 0.151, 0.67, 0.013),
                        (1.469, 0, 0.075, 0.066, 0.1, 0),
                    ]
                ],
                wrap,
                0.21,
                2.23,
                6.997,
            )
        for sign in [-1, 1]:
            top = V([sign * 0.185, back, 1.352 + lift])
            elbow = V(
                [
                    sign * 0.236,
                    0.148 if sit else 0.016,
                    (1.064 if sit else 1.073) + lift,
                ]
            )
            wrist = V(
                [
                    sign * (0.082 if sit else 0.305),
                    0.347 if sit else (0.081 if bent else 0.06),
                    0.591 if sit else 0.826,
                ]
            )
            arm(s, sign, top, elbow, wrist, wrap)
