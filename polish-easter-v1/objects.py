"""Small-scale surface, landscape and flame patterns."""

from atelier import *


def floor(s, w, d, y=0, m="road"):
    with s.item("floor", (0, y, 0), role="ground"):
        s.box([0, 0, -0.135], [w, d, 0.27], m)


def distant(s, y, width=160):
    with s.item("ridge", (0, y, 0), role="terrain"):
        x = np.linspace(-width, width, 331)
        z = (
            5.7
            + 2.31 * np.cos(0.117 * x)
            + 1.9 * np.sin(0.173 * x)
            + 0.321 * np.sin(0.53 * x)
            + 0.27 * np.sin(0.73 * x)
            + s.rng.random(len(x)) * 0.36
        )
        a = np.linspace(0, 1, 24)[:, None]
        s.panel(
            np.stack(
                [
                    x + 0 * a,
                    12 * a + 0.1 * z + s.rng.random((24, len(x))) * 0.44,
                    a * (z + 0.32 * np.sin(a * 26 + x * 0.12)) - 0.27,
                ],
                2,
            ),
            "farbank",
        )


def olive(s, name, p, scale=1):
    with s.item(name, p, scale=scale, role="tree"):
        r = s.rng
        q = V([0.19, 0, 1.27])
        s.line(
            [
                [0, 0, 0],
                [0, 0, 0.145],
                [-0.032, 0.032, 0.312],
                [0.074, 0.01, 0.528],
                [0.103, 0.08, 0.652],
                [0.157, 0.081, 0.729],
                [0.122, 0.075, 1.02],
                q,
            ],
            0.145,
            "cedar",
            18,
        )
        for i in range(7):
            a = i * 2.4
            s.line(
                [
                    [0.052 * cos(a), 0.052 * sin(a), 0.039],
                    [0.111 * cos(a), 0.111 * sin(a), 0.34],
                    [0.126 + 0.109 * cos(a), 0.058 + 0.104 * sin(a), 0.771],
                    q,
                ],
                0.039,
                "oak",
                7,
            )
        for j in range(6):
            a = j * 2.4
            end = q + [0.816 * cos(a), 0.91 * sin(a), r.uniform(0.26, 1.22)]
            mid = (q + end) * 0.5 + [0.032, -0.07, 0.15]
            s.rod(q, mid, 0.118, "cedar", 9, 0.065)
            s.rod(mid, end, 0.067, "cedar", 8, 0.028)
            for k in range(11):
                t = r.uniform(0.25, 1.0)
                b = mid + (end - mid) * t
                c = b + r.uniform([-0.516, -0.572, -0.26], [0.583, 0.516, 0.655])
                s.rod(b, c, 0.012, "cedar", 6, end=0.006)
                for h in range(5):
                    v = b + (c - b) * r.uniform(0.26, 1)
                    w = v + r.uniform([-0.26, -0.24, -0.218], [0.23, 0.29, 0.337])
                    s.rod(v, w, 0.004, "olive", 4, end=0.001)
                    for i in range(12):
                        a = i * 2.31 + k
                        p = v + (w - v) * (i + 1) / 12
                        d = (
                            unit(V([cos(a), sin(a), r.uniform(-0.39, 1.21)]))
                            * r.uniform(0.066, 0.104)
                            / max(scale, 1.0)
                        )
                        n = unit(np.cross(Z, d)) * 0.011
                        s.add(
                            [p, p + d * 0.46 + n, p + d, p + d * 0.46 - n],
                            [[0, 1, 2], [2, 3, 0]],
                            "sage" if h % 3 == 0 else "leaf",
                        )


def weeds(s, name, p, n=58, span=0.67):
    with s.item(name, p, role="herbs"):
        for j in range(n):
            local = s.rng.uniform([-span, -0.397, 0], [span, 0.397, 0])
            h = s.rng.uniform(0.036, 0.223)
            for k in range(5):
                a = 2.4 * k + j
                u = V([cos(a), sin(a), 0])
                v = np.cross(Z, u) * 0.005
                m = local + h * (u * 0.2 + Z * 0.68)
                t = local + h * (u * 0.73 + Z * s.rng.uniform(0.51, 1.09))
                s.add(
                    [local - v, local + v, m - v, m + v, t],
                    [[0, 1, 2], [1, 3, 2], [2, 3, 4]],
                    "grass" if j % 3 else "leaf",
                )
            if j % 7 == 0:
                s.oval(
                    local + h * Z,
                    [0.016, 0.014, 0.015],
                    "violet" if j % 2 else "cream",
                    n=8,
                    b=6,
                )
                s.rod(local, local + h * Z, 0.002, "olive", 4)


def slab(s, name, at, size, mat="stone", yaw=0, edge=0.018):
    with s.item(name, at, yaw):
        s.block([0, 0, size[2] * 0.5], size, mat, edge)


def tomb(s, closed):
    with s.item("cutwall", role="structure"):
        for i in [-1, 1]:
            s.block([i * 1.9575, 0, 1.62], [3.285, 0.722, 3.24], "wallrock", 0.058)
            for j in range(28):
                x = i * s.rng.uniform(1.731 if closed else 0.87, 3.09)
                y = s.rng.uniform(0.17, 0.205) if not closed else -0.296
                z = s.rng.uniform(0.18, 3.24)
                s.oval(
                    [x, y, z],
                    [s.rng.uniform(0.27, 0.53), 0.19, min(z, 0.451)],
                    "fieldstone",
                    n=11,
                    b=8,
                    power=0.57,
                )
        s.block([0, 0, 2.27], [0.63, 0.722, 1.94], "wallrock", 0.019)
    x = 0 if closed else -1.124
    with s.item("disk", [x, -0.512, 0.75]):
        s.spin(
            [0, 0, 0],
            Y,
            [
                (-0.15, 0),
                (-0.15, 0.677),
                (-0.141, 0.714),
                (-0.115, 0.745),
                (-0.082, 0.75),
                (0.12, 0.75),
                (0.15, 0.718),
                (0.15, 0),
            ],
            "stone",
            96,
        )
    if closed:
        with s.item("cord", [0, -0.664, 0.711]):
            for slope in [-0.38, 0.38]:
                for i in [-1, 1]:
                    s.line(
                        [
                            [0, -0.009, 0],
                            [i * 0.697, -0.004, slope * 0.697 * i],
                            [i * 0.934, 0.296, slope * 0.934 * i],
                        ],
                        0.006,
                        "rope",
                        10,
                    )
            s.spin(
                [0, -0.009, 0],
                -Y,
                [
                    (0, 0),
                    (0, 0.062),
                    (0.013, 0.079),
                    (0.03, 0.073),
                    (0.035, 0.061),
                    (0.035, 0),
                ],
                "clay",
                48,
            )
            for a in np.arange(8) * pi / 4:
                s.oval(
                    [0.032 * cos(a), -0.045, 0.032 * sin(a)],
                    [0.024, 0.004, 0.007],
                    "earthen",
                    ry(-a),
                    n=11,
                    b=6,
                )
    else:
        with s.item("chamber", role="structure"):
            for d in [-1, 1]:
                s.block([d * 1.52, 2.47, 1.15], [0.39, 4.1, 2.3], "wallrock", 0.041)
            s.block([0, 2.47, 2.423], [3.34, 4.1, 0.246], "wallrock", 0.077)


def textile(s):
    slab(s, "bench", [0, 0, 0], [2.11, 0.789, 0.581], "stone", 0, 0.041)
    for index, (x, y, w, d, n, yaw) in enumerate(
        [(-0.321, 0.033, 1.034, 0.531, 7, -4), (0.591, -0.08, 0.356, 0.354, 5, 14)]
    ):
        with s.item(
            "long-fold" if not index else "head-fold", [x, y, 0.581], yaw, role="cloth"
        ):
            # A shared height field keeps folds in the same order at a lifted corner.
            def warp(u, v, q):
                t = q / n
                ridge = 0.024 * np.exp(
                    -110 * (u - 0.48 - 0.22 * v) ** 2
                ) + 0.021 * np.exp(-82 * (u + 0.32 + 0.27 * v) ** 2)
                return 0.0089 * q + t * (
                    0.019
                    + 0.010 * np.sin(6 * u + v) * np.sin(5 * v)
                    + ridge
                    + 0.004 * np.sin(22 * u - 3 * v)
                    + 0.002 * np.sin(29 * v + u)
                    + 0.008 * (1 - v * v)
                )

            for j in range(n):
                # Sample both faces uniformly, rounding only the four edges. A fan
                # converging at the centre would pinch the weave into a star.
                def sheet(u, v, q):
                    x = u * w * 0.5 + 0.012 * np.sin(v * 3.15 + j * 0.61) - 0.0034 * j
                    y = (
                        v * d * 0.5
                        + 0.021 * np.sin(u * 4 + 0.24 * j)
                        + 0.004 * np.sin(16 * u + 0.7 * j)
                        - 0.005 * j
                    )
                    x += 0.0025 * np.sin(v * 14 + u * 4 + j)
                    yy = y / (d * 0.67)
                    xx = x / (w * 0.61)
                    z = warp(xx, yy, q) + 0.0018 * q / n * np.cos(28 * yy + 4 * xx)
                    return np.stack([x, y, z], 2)

                u, v = np.meshgrid(np.linspace(-1, 1, 59), np.linspace(-1, 1, 26))
                sides = []
                for t in [0, 1]:
                    surf = sheet(u, v, j + 0.057 + t * 0.884 if j else t * 0.933)
                    s.panel(surf if t else surf[::-1], "linen")
                    sides.append(
                        np.vstack(
                            [surf[0], surf[1:, -1], surf[-1, -2::-1], surf[-2::-1, 0]]
                        )
                    )
                a, b = sides
                mid = (a + b) * 0.5
                normal = unit(np.cross(np.gradient(mid, axis=0), Z))
                r = (b - a)[:, 2, None] * 0.51
                pts = [
                    mid + normal * r * cos(t) + Z * r * sin(t)
                    for t in np.linspace(-pi / 2, pi / 2, 6)
                ]
                pts[0], pts[-1] = a, b
                s.panel(pts, "flax" if j % 3 == 1 else "linen", True)
                if j == n - 1:
                    for k in [0, 2, 3]:
                        s.line(surf[:, k] + Z * 0.00066, 0.00082, "flax", 6)


def vessel(s, name, p, scale=1):
    with s.item(name, p, scale=scale):
        profile = [
            (0, 0),
            (0, 0.057),
            (0.016, 0.058),
            (0.064, 0.102),
            (0.157, 0.098),
            (0.224, 0.044),
            (0.265, 0.028),
            (0.303, 0.026),
            (0.31, 0.033),
            (0.318, 0.034),
            (0.318, 0.024),
            (0.273, 0.021),
            (0.223, 0.034),
            (0.16, 0.086),
            (0.064, 0.091),
            (0.017, 0),
        ]
        s.spin([0, 0, 0], Z, profile, "glazed", 32)
        s.line(
            [
                [0.026, 0, 0.293],
                [0.077, 0, 0.306],
                [0.117, 0, 0.285],
                [0.111, 0, 0.223],
                [0.084, 0, 0.181],
            ],
            0.009,
            "earthen",
            11,
        )


def flame(s, name, p, h, w):
    with s.item(name, p, role="fire"):
        t = np.linspace(0, 1, 14)[:, None]
        a = np.linspace(0, 2 * pi, 18)[None, :]
        r = w * np.sin(pi * t) ** 0.64 * (1.49 - 1.26 * t)
        s.panel(
            np.stack(
                [
                    r * np.cos(a) + w * t * np.cos(7 * t),
                    r * np.sin(a) - w * 0.42 * t * t,
                    h * t + 0 * a,
                ],
                2,
            ),
            "lamp",
            True,
        )
    s.wave.append(name)
    s.lamps.append(V(p) + Z * h * 0.67)


def oil(s, p):
    with s.item("oil-dish", p):
        s.spin(
            [0, 0, 0],
            Z,
            [
                (0, 0),
                (0, 0.022),
                (0.01, 0.043),
                (0.021, 0.044),
                (0.028, 0.026),
                (0.028, 0.012),
                (0.017, 0.011),
                (0.017, 0),
            ],
            "glazed",
            42,
        )
        s.oval([0.047, 0, 0.014], [0.034, 0.016, 0.013], "clay")
        s.rod([0.068, 0, 0.022], [0.071, 0, 0.033], 0.003, "black")
    flame(s, "wicklight", V(p) + [0.071, 0, 0.033], 0.041, 0.0068)


def fire(s, p, hot):
    with s.item("embers", p):
        for j in range(69):
            a = j * 2.3999
            r = 0.031 * np.sqrt(j)
            h = s.rng.uniform(0.021, 0.041)
            s.oval(
                [cos(a) * r, sin(a) * r, h],
                [0.046, 0.036, h],
                "ember" if j % 5 == 0 else "char",
                rz(a),
                n=9,
                b=6,
                power=0.74,
            )
        for j in range(16):
            a = j * pi / 8
            h = s.rng.uniform(0.033, 0.044)
            s.oval(
                [0.357 * cos(a), 0.357 * sin(a), h],
                [0.063, 0.077, h],
                "basalt",
                rz(a),
                n=9,
                b=7,
                power=0.65,
            )
    if hot:
        for i in range(4):
            a = 2.4 * i
            x = 0.12 * sin(a)
            y = 0.12 * cos(a)
            flame(s, "tongue" + str(i), V(p) + [x, y, 0.082], 0.18 + 0.041 * i, 0.036)
    else:
        s.lamps.append(V(p) + [0.01, 0.02, 0.142])


def breakfast(s):
    fire(s, [0, 0, 0], False)
    slab(s, "board", [0.656, -0.112, 0], [0.412, 0.356, 0.042], "oak", -9, 0.01)
    with s.item("bread", [0.664, -0.123, 0.042], -13):
        s.oval([0, 0, 0.047], [0.168, 0.143, 0.047], "loaf", n=54, b=22, power=0.681)
        for i in range(3):
            x = i * 0.058 - 0.056
            s.line(
                [
                    [x + 0.27 * y, y, 0.094 - 0.77 * y * y - 0.54 * x * x]
                    for y in np.linspace(-0.092, 0.093, 21)
                ],
                0.0033,
                "crust",
                9,
            )
        for j in range(83):
            x, y = s.rng.uniform([-0.127, -0.077], [0.127, 0.077])
            z = 0.047 + 0.047 * (
                1 - (abs(x / 0.168) ** (2 / 0.681) + abs(y / 0.143) ** (2 / 0.681))
            ) ** (0.681 / 2)
            s.oval(
                [x, y, z],
                [0.0023, 0.0034, 0.0011],
                "oat" if j % 3 else "crust",
                rz(j * 0.97),
                n=6,
                b=4,
            )
    with s.item("fish", [0.016, 0, 0.111], -11):
        a = np.linspace(0, 2 * pi, 45)[None, :]
        t = np.linspace(-1.0, 1.0, 64)[:, None]
        r = np.sqrt(1 - t * t) * (
            0.86 + 0.27 * t - 0.26 * np.exp(-(((t + 0.77) / 0.21) ** 2))
        )
        s.panel(
            np.stack(
                [
                    t * 0.216 + 0 * a,
                    r * 0.071 * np.cos(a) + 0.012 * np.sin(t * 4),
                    0.033 + r * 0.036 * np.sin(a),
                ],
                2,
            ),
            "scale",
            True,
        )
        for k in range(3):
            s.line(
                [
                    [0.126 - k * 0.008, y, 0.06 - 2.41 * y * y]
                    for y in np.linspace(-0.038, 0.039, 14)
                ],
                0.002,
                "char",
            )
        for j in range(12):
            x = -0.179 + j * 0.021
            tr = x / 0.216
            rad = np.sqrt(1 - tr * tr) * (
                0.86 + 0.27 * tr - 0.26 * np.exp(-(((tr + 0.77) / 0.21) ** 2))
            )
            s.line(
                [
                    [
                        x,
                        0.071 * rad * cos(a) + 0.012 * sin(4 * tr),
                        0.033 + 0.036 * rad * sin(a),
                    ]
                    for a in np.linspace(0.41, 2.21, 14)
                ],
                0.0016,
                "burnt",
            )
        s.oval([0.158, -0.009, 0.058], [0.011, 0.011, 0.007], "black")
        for d in [-1, 1]:
            s.oval(
                [-0.222, d * 0.022, 0.035],
                [0.061, 0.023, 0.009],
                "earthen",
                rz(-d * 0.48),
            )
    with s.item("roast-stick", [0, 0, 0], -11):
        s.rod([-0.366, 0, 0.1], [0.366, 0, 0.1], 0.011, "burnt", 12)


def chips(s, name, origin, count, xextent, yextent, radius):
    with s.item(name, origin, role="gravel"):
        for i in range(count):
            r = radius * s.rng.uniform(0.12, 1) ** 2
            x = s.rng.uniform(-xextent, xextent)
            y = s.rng.uniform(-yextent, yextent)
            h = r * s.rng.uniform(0.22, 0.54)
            s.oval(
                [x, y, h],
                [r, r * 0.71, h],
                ["cobble", "stone", "basalt", "chalk"][i % 4],
                rz(2.46 * i),
                n=9,
                b=6,
                power=0.77,
            )


def table(s):
    with s.item("low-table", [-0.204, 0.027, 0]):
        for x in [-0.681, 0.681]:
            for y in [-0.32, 0.32]:
                s.spin(
                    [x, y, 0],
                    Z,
                    [
                        (0, 0),
                        (0, 0.053),
                        (0.032, 0.053),
                        (0.049, 0.04),
                        (0.237, 0.032),
                        (0.251, 0.044),
                        (0.315, 0.045),
                        (0.315, 0),
                    ],
                    "oak",
                )
            s.block([x, 0, 0.325], [0.096, 0.773, 0.02], "cedar", 0.005)
        for i in range(5):
            s.block([0, 0.162 * (i - 2), 0.3595], [1.53, 0.1616, 0.049], "pine", 0.003)
        for x in [-0.68, 0.68]:
            for y in [-0.324, 0, 0.324]:
                s.rod([x, y, 0.381], [x, y, 0.384], 0.011, "oak", 15)
    with s.item("cup", [0.034, -0.126, 0.384]):
        s.spin(
            [0, 0, 0],
            Z,
            [
                (0, 0),
                (0, 0.036),
                (0.011, 0.032),
                (0.022, 0.021),
                (0.03, 0.046),
                (0.082, 0.077),
                (0.09, 0.078),
                (0.09, 0.072),
                (0.083, 0.071),
                (0.037, 0.038),
                (0.035, 0),
            ],
            "glazed",
            42,
        )
        for a in [-1, 1]:
            s.line(
                [
                    [a * 0.066, 0, 0.068],
                    [a * 0.096, 0, 0.069],
                    [a * 0.103, 0, 0.086],
                    [a * 0.075, 0, 0.087],
                ],
                0.004,
                "earthen",
            )


def spear(s):
    with s.item("lance", [-1.119, -0.427, 0]):
        s.rod([0, 0, 0], [0, 0, 1.855], 0.018, "oak", 14)
        s.rod([0, 0, 1.79], [0, 0, 1.862], 0.021, "iron", 12)
        s.oval([0, 0, 1.937], [0.04, 0.008, 0.111], "iron", rz(0.184), n=16, power=1.62)
