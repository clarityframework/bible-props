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
    # Only the wrist is uncovered. The forearm terminates inside the cuff.
    s.rod(wrist - 0.023 * u, wrist + 0.017 * u, 0.029, "skin", 16, end=0.026)
    s.oval(elbow, [0.069] * 3, cloth)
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
        [0.075, 0.091, 0.097, 0.111, 0.096, 0.076],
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
    sit = style in ("write", "sit")
    hood = style == "veil"
    bent = style == "walk"
    lift = -0.423 if sit else 0.0
    with s.item(key, at, yaw, scale, "person"):
        s.points.append(("hips", V([0, 0, 0.91 + lift])))
        for sign in (-1, 1):
            shift = 0.38 if sit else sign * 0.132 * step if bent else sign * 0.064
            side = "right" if sign == 1 else "left"
            heel = V([sign * 0.092, shift, 0.082])
            s.points.extend(
                [(side + "_foot", heel), (side + "_toe", heel + Y * 0.16 - Z * 0.057)]
            )
            s.oval(heel + [0, 0.046, -0.068], [0.057, 0.137, 0.014], "hide", power=0.57)
            s.oval(heel + [0, 0.046, -0.037], [0.053, 0.131, 0.032], "oak", power=0.71)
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
                [
                    (
                        0.109
                        if hood
                        else (
                            0.234
                            if key in ("reader1", "listener0", "reader")
                            else 0.547
                        )
                    ),
                    0,
                    0.228,
                    0.261 if bent else 0.18,
                    1,
                    0.014,
                ],
                [
                    0.34 if hood else 0.608,
                    0.008,
                    0.21,
                    0.25 if bent else 0.161,
                    1,
                    0.032,
                ],
                [
                    0.58 if hood else 0.708,
                    0.016,
                    0.203,
                    0.226 if bent else 0.158,
                    0.74,
                    0.006,
                ],
                [0.82, 0, 0.185, 0.155, 0.59, 0],
            ]
        )
        back = 0.104 if sit else 0.061 if style in ("press", "reader") else 0.015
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
        if not sit and style != "veil":
            # Short doublet, joined hose and a gathered lower skirt.
            for sign in (-1, 1):
                ankle = V([0.092 * sign, 0.064 * sign, 0.054])
                knee = V([0.092 * sign, 0.03 * sign, 0.478])
                s.rod(ankle, knee, 0.049, wrap, 18, end=0.073)
                s.oval(knee, [0.089, 0.101, 0.132], wrap, n=16, b=11)
            if style == "press":
                u, v = np.meshgrid(np.linspace(-1, 1, 28), np.linspace(0, 1, 16))
                s.panel(
                    np.stack(
                        [
                            u * (0.224 - 0.052 * v),
                            0.214 + 0.039 * np.cos(u * 6) - 0.048 * v,
                            0.474 + 0.511 * v + 0.012 * np.cos(u * 9),
                        ],
                        2,
                    ),
                    "flax",
                )
        if style != "veil" and not (sit and wrap == "cloak"):
            s.oval(
                head + [0, -0.028, 0.106],
                [0.169 + 0.024 * sin(yaw), 0.174, 0.019],
                wrap,
                R,
                n=28,
                b=12,
            )
            s.oval(
                head + [0, -0.013, 0.138],
                [0.132, 0.135, 0.04 + 0.025 * cos(yaw)],
                wrap,
                R,
                n=28,
                b=12,
                power=0.664,
            )
            for i in range(2):
                s.ring(
                    head + R @ V([0, -0.013, 0.109 + i * 0.009]),
                    R @ Z,
                    0.132,
                    0.005,
                    "oak",
                    n=34,
                )
            if key in ("reader1", "reader3", "printer"):
                s.oval(
                    head + R @ V([0.12, -0.062, 0.141]),
                    [0.019, 0.021, 0.019],
                    "brass",
                    R,
                    n=15,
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
                        (0.939, -0.031, 0.183, 0.163, 0.51, 0.013),
                        (1.124, -0.055, 0.211, 0.156, 0.82, 0.044),
                        (1.334, -0.015, 0.26, 0.176, 0.77, 0.031),
                        (1.437, 0.003, 0.237, 0.147, 0.67, 0.013),
                        (1.488, 0, 0.075, 0.066, 0.1, 0),
                    ]
                ],
                wrap,
                0.21,
                2.23,
                6.997,
            )
        if not hood:
            collar = V([0, back + 0.018, 1.447 + lift])
            for j in range(4):
                s.ring(
                    collar + Z * (j * 0.011),
                    unit(Z + Y * 0.226),
                    0.115 - 0.008 * j,
                    0.012,
                    "flax",
                    n=38,
                )
            if not sit:

                def belt(z, w, d, m):
                    t, v = np.meshgrid(np.linspace(0, 2 * pi, 54), [0, 1])
                    s.panel(
                        np.stack(
                            [
                                0.192 * np.cos(t),
                                -0.014 + 0.197 * np.sin(t),
                                z + w * v + 0.022 * np.sin(t + 0.67),
                            ],
                            2,
                        )
                        * [d, d, 1],
                        m,
                        True,
                    )

                belt(0.951, 0.049, 1.02, "oak")
                for z in [0.957, 0.989]:
                    belt(z, 0.004, 1.023, "hide")
                s.block([0.002, 0.192, 1.0], [0.077, 0.014, 0.048], "brass", 0.004)
                if style == "reader" and key != "packer":
                    s.oval(
                        [-0.173, 0.146, 0.841],
                        [0.099, 0.053, 0.111],
                        "hide",
                        power=0.74,
                    )
                    s.line(
                        [[-0.16, 0.101, 0.98], [-0.181, 0.146, 0.888]],
                        0.024,
                        "hide",
                        10,
                    )
                for i in range(6):
                    s.oval(
                        [0.018, back + 0.151, 1.125 + i * 0.047],
                        [0.011, 0.011, 0.011],
                        "brass",
                        n=9,
                        b=6,
                    )
        for sign in [-1, 1]:
            top = V([sign * 0.185, back, 1.352 + lift])
            elbow = V(
                [
                    sign * 0.236,
                    0.138 if sit else 0.016,
                    (1.064 if sit else 1.073) + lift,
                ]
            )
            wrist = V(
                [
                    sign * (0.118 if sit else 0.305),
                    0.359 if sit else (0.081 if bent else 0.06),
                    0.832 if sit else 0.826,
                ]
            )
            if sit:
                elbow = V([sign * 0.247, 0.137, 0.831])
            if style == "press":
                elbow = V([sign * 0.241, 0.122, 1.112])
                wrist = V([sign * 0.163, 0.361, 1.231])
            if style == "reader" and key not in {"reader0", "reader3", "listener0"}:
                elbow = V([sign * 0.196, 0.123, 1.099])
                wrist = V([sign * 0.193, 0.369, 1.112])
            arm(s, sign, top, elbow, wrist, wrap)
            u = unit(wrist - elbow)
            s.ring(elbow + 0.093 * u, u, 0.068, 0.007, "oak", n=29)
            s.rod(elbow + u * 0.013, wrist - u * 0.034, 0.068, wrap, 20, end=0.043)
            s.rod(wrist - u * 0.047, wrist - u * 0.011, 0.044, "linen", 22)
    if bent:
        # Suspended ceramic flask. The top of its bail meets the underside of the fingers.
        base = V([0.313, 0.119, 0.4215])
        with s.item(
            key + "-flask", at + rz(np.deg2rad(yaw)) @ base * scale, yaw, scale
        ):
            s.spin(
                [0, 0, 0],
                Z,
                [
                    (0, 0),
                    (0, 0.038),
                    (0.018, 0.047),
                    (0.086, 0.064),
                    (0.134, 0.054),
                    (0.161, 0.021),
                    (0.212, 0.019),
                    (0.215, 0.025),
                    (0.226, 0.025),
                    (0.226, 0),
                ],
                "earthen",
                36,
            )
            for z, r in [(0.121, 0.057), (0.13, 0.055), (0.186, 0.022)]:
                s.ring([0, 0, z], Z, r, 0.003, "rope", n=30)
            s.line(
                [
                    [-0.057, 0, 0.121],
                    [-0.042, 0, 0.212],
                    [-0.026, 0, 0.248],
                    [0.001, 0, 0.256],
                    [0.033, 0, 0.246],
                    [0.048, 0, 0.207],
                    [0.057, 0, 0.121],
                ],
                0.004,
                "rope",
                9,
            )
