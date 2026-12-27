"""Chipped flags, jointed masonry and the road beyond the gate."""

from district import *


def grade(x, y):
    drift = 0.036 * np.sin(y * 0.61)
    r = (abs(x - drift) - 0.721) / 0.101
    return 0.031 - 0.033 * np.exp(-r * r) - 0.0047 * abs(x)


def pave(s, width, start, end, narrow=False):
    w = width / 2
    with s.group("roadbed"):
        s.B(0, (start + end) / 2, -0.195, width + 1, end - start, 0.159, "bond", 0)
    with s.group("flags"):
        band = 0.352 if narrow else 0.486
        count = round((end - start) / band)
        for j in range(count):
            y = start + (end - start) * (j + 0.5) / count
            dy = (end - start) / count
            n = s.rng.integers(3, 6) if narrow else s.rng.integers(5, 9)
            d = np.r_[0, np.cumsum(s.rng.uniform(0.574, 1.446, n))]
            margin = 0.176
            d = (w - margin) * (2 * d / d[-1] - 1)
            for a, b in zip(d, d[1:]):
                # Keep the break lines of both ruts inside each individual flag.
                a += 0.005
                b -= 0.005
                points = [
                    u
                    for u in (
                        -0.935,
                        -0.829,
                        -0.723,
                        -0.616,
                        -0.505,
                        0.505,
                        0.616,
                        0.723,
                        0.829,
                        0.935,
                    )
                    if a + 0.033 < u < b - 0.033
                ]
                xs = np.array([a, a + 0.026, *points, b - 0.026, b])
                ns = 4 if narrow else 5
                yy = np.linspace(-0.5, 0.5, ns)
                yy[[1, -2]] = [-0.412, 0.412]
                x, t = np.meshgrid(xs, yy)
                v = y + (dy - 0.012) * t
                e = grade(x, v) + s.rng.uniform(-0.0043, 0.0043)
                e += s.rng.uniform(-0.0058, 0.0058, e.shape)
                e[:, [0, -1]] -= 0.023
                e[[0, -1]] -= 0.026
                x = x + s.rng.uniform(-0.004, 0.004, x.shape)
                v = v + s.rng.uniform(-0.003, 0.003, x.shape)
                top = np.stack((x, v, e), -1)
                m = s.rng.choice(
                    ["worn", "road", "cobble", "ashlar"], p=[0.27, 0.46, 0.087, 0.183]
                )
                s.panel(top, m)
                edge = np.vstack(
                    (
                        top[0, :-1],
                        top[:-1, -1],
                        top[-1, :0:-1],
                        top[:0:-1, 0],
                        top[0, 0],
                    )
                )
                lower = edge.copy()
                lower[:, 2] = -0.055
                s.panel([lower, edge], m)
                s.count("flags")
    with s.group("rain-channel"):
        for k in (-1, 1):
            s.B(
                (w - 0.083) * k,
                (start + end) / 2,
                -0.123,
                0.17,
                end - start,
                0.091,
                "silt",
                0,
            )
            for j, y in enumerate(np.linspace(start, end, count + 1)[:-1]):
                s.B(
                    (w + 0.217) * k,
                    y + dy / 2,
                    -0.091,
                    0.58,
                    dy - 0.012,
                    s.rng.uniform(0.142, 0.197),
                    "fieldstone",
                    0.028,
                )
                if j % 5 == 0:
                    s.B(
                        k * (w - 0.071),
                        y + 0.367 * dy,
                        -0.004,
                        0.283,
                        0.228,
                        0.044,
                        "cobble",
                        0.017,
                    )
            for j in range(175):
                x = k * (w - s.rng.uniform(0.129, 0.657))
                y = s.rng.uniform(start, end)
                r = s.rng.uniform(0.012, 0.043)
                s.oval(
                    [x, y, grade(x, y) + 0.004],
                    [r, 1.3 * r, 0.63 * r],
                    "cobble",
                    n=5,
                    b=3,
                )
    return width


def barrier(s):
    # X across. Y = 0 at the exterior face of the original opening.
    with s.group("Gate-substitute"):
        for k in (-1, 1):
            for j in range(13):
                left = 2.1 if j < 9 else 0
                n = 7 if j % 2 else 6
                step = (12.66 - left) / n
                for i in range(n):
                    x = (left + step * (i + 0.5)) * k
                    s.B(
                        x,
                        -1.815,
                        j * 0.684,
                        step - 0.012,
                        5.231 if abs(x) > 6 else 4.49,
                        0.673,
                        s.rng.choice(["ashlar", "curtain", "arch"]),
                        0.05,
                    )
            for j in range(5):
                s.B(2.512 * k, -1.842, j * 0.712, 0.813, 4.897, 0.707, "arch", 0.048)
        memory = s.rng.bit_generator.state
        # Recesses and sunlit bands break the long curtain into piers.
        for a in (-1, 1):
            for j in range(12):
                for k in range(2):
                    x = a * (7.44 + 1.511 * k)
                    s.B(x, 1.002, j * 0.73, 1.487, 0.891, 0.715, "curtain", 0.05)
                    s.B(
                        x, 1.438, j * 0.73 + 0.064, 1.268, 0.102, 0.593, "ashlar", 0.027
                    )
            for h in (3.402, 7.63, 8.672):
                s.B(a * 8.184, 1.128, h, 3.322, 0.917, 0.218, "arch", 0.024)
        s.rng.bit_generator.state = memory
        # Arch soffit at 3.56 + 2.10. Independent proxy removed for assembly.
        for i in range(25):
            a, b = (pi * i + 0.006) / 25, (pi * (i + 1) - 0.006) / 25

            def p(t, r, y):
                return V([r * cos(t), y, 3.56 + r * sin(t)])

            for y in (-4.85, 0.566):
                s.quad(
                    p(a, 2.1, y), p(a, 2.876, y), p(b, 2.876, y), p(b, 2.1, y), "arch"
                )
                s.quad(
                    p(a, 2.875, y * 0.748),
                    [p(a, 2.875, 0)[0], y * 0.748, 6.794],
                    [p(b, 2.875, 0)[0], y * 0.748, 6.794],
                    p(b, 2.875, y * 0.748),
                    "ashlar",
                )
            s.quad(
                p(a, 2.1, -4.85),
                p(a, 2.1, 0.566),
                p(b, 2.1, 0.566),
                p(b, 2.1, -4.85),
                "arch",
            )
        for y in (-4.617, 0.483):
            s.B(0, y, 7.668, 25.32, 0.51, 0.35, "coping", 0.029)
            for j in range(15):
                s.B((j - 7) * 1.674, y, 8.892, 0.94, 0.88, 1.238, "ashlar", 0.052)
        s.B(0, -2.097, -0.125, 4.19, 6, 0.13, "road", 0.006)
        for k in (-1, 1):
            s.B(k * 1.974, -1.798, 0, 0.212, 2.684, 3.665, "cedar", 0.026)
            for z in (0.406, 1.456, 3.109):
                s.B(k * 1.974, -1.798, z, 0.236, 2.695, 0.169, "iron", 0.014)
            s.B(k * 41.513, -2.031, 0, 57.71, 4.32, 8.89, "curtain", 0.108)
            for j in range(24):
                s.B(k * (13.43 + j * 2.113), 0, 8.89, 1.177, 1.0, 1.04, "arch", 0.033)

        # A dressed top face keeps the reference elevation even though the
        # edge chipping shaves several millimetres from the bounding box.
        crenels = [
            p
            for p in s.parts
            if p.node == "Gate-substitute" and p.p[:, 2].max() > 10.11
        ]
        for p in crenels:
            cap = p.p[:, 2] > 10
            p.p[cap, 2] += 10.13 - p.p[:, 2].max()


def hills(s, flat=99):
    x, y = np.meshgrid(np.linspace(-244, 244, 113), np.linspace(-234, 246, 121))
    gap = np.clip((np.hypot(x, y) - flat) / 41, 0, 1)
    r = (
        0.54
        + 0.469 * np.cos(0.019 * x + 0.033 * y)
        + 0.28 * np.cos(0.055 * x - 0.084 * y)
    )
    n = 2.79 * np.sin(0.172 * x + 0.053 * y) + 1.238 * np.cos(0.147 * y - 0.177 * x)
    z = (9.14 + 15.69 * r + n + s.rng.normal(0, 0.603, r.shape)) * gap - 0.19
    with s.group("hills"):
        s.panel(np.stack([x, y, z], 2), "sandy")


def olive(s, x, y, z, h):
    p = V([x, y, z])
    q = p + h * V([0.069, -0.053, 0.387])
    knee = p + h * V([-0.029, -0.017, 0.185])
    s.rod(p, knee, 0.064 * h, "oak", 8, 0.037 * h)
    s.rod(knee, q, 0.041 * h, "oak", 8, 0.032 * h)
    for i in range(6):
        a = i * 2.4
        r = q + h * V([0.252 * cos(a), 0.245 * sin(a), s.rng.uniform(0.125, 0.469)])
        j0 = q if i != 3 else knee
        s.rod(j0, r, 0.027 * h, "oak", 7, 0.014 * h)
        for j in range(4):
            c = r + s.rng.uniform(-0.177, 0.177, 3) * h
            s.rod(r, c, 0.014 * h, "oak", 6, 0.005 * h)
            # Irregular woody crown with clusters extending beyond its boundary.
            s.oval(
                c,
                V([0.179, 0.155, 0.121]) * h,
                s.rng.choice(["olive", "fresh", "leaf"]),
                rz(a),
                8,
                5,
            )
            blob = s.parts[-1]
            blob.p += h * s.rng.normal(0, 0.025, blob.p.shape)
            for p1 in range(15):
                b = c + h * unit(s.rng.normal(size=3)) * V([0.18, 0.18, 0.12])
                v = h * 0.062
                d = V([cos(p1), sin(p1), 0.36]) * v
                s.quad(
                    b - d,
                    b + Z * v * 0.832,
                    b + d,
                    b - Z * 0.665 * v,
                    s.rng.choice(["olive", "fresh", "leaf"]),
                )


def trail_x(t):
    return (np.sin(0.197 * t) - np.sin(0.071 * t)) * 0.112 * t


def approach(s):
    hills(s, 83)
    barrier(s)
    with s.group("cultivation"):
        s.B(0, 40, -0.211, 157, 84, 0.185, "soil", 0)
        for k in (-1, 1):
            for t in range(8):
                s.B(
                    k * (9.364 + t * 2.045),
                    37,
                    -0.064,
                    1.611,
                    55,
                    0.068,
                    s.rng.choice(["meadow", "straw", "green", "dry"]),
                    0,
                )
            for i in range(4):
                x = k * s.rng.uniform(5.161, 13.91)
                y = 9.81 + 12.81 * i + s.rng.uniform(-5, 5)
                olive(s, x, y, 0, s.rng.uniform(3.69, 5.822))
            for i in range(243):
                y = s.rng.uniform(5, 54)
                x = trail_x(y) + k * s.rng.uniform(2.161, 9.5)
                p = V([x, y, -0.035])
                h = s.rng.uniform(0.136, 0.641)
                for j in range(8):
                    d = h * V([cos(j * 2.4), sin(j * 2.4), 0])
                    top = p + d * 0.43 + Z * h * s.rng.uniform(0.454, 1.001)
                    w = np.cross(Z, d) * 0.043
                    s.quad(
                        p - w,
                        top - w * 0.491,
                        top + w * 0.491,
                        p + w,
                        s.rng.choice(["green", "straw", "fresh"]),
                    )
    with s.group("track"):
        u, t = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(-0.47, 78, 198))
        a = 2.16 + 0.199 * np.sin(t * 0.34)
        z = (
            0.076 * (1 - u * u)
            - 0.052 * np.exp(-(((abs(u) - 0.37) / 0.083) ** 2))
            + s.rng.uniform(-0.007, 0.007, t.shape)
        )
        s.panel(np.stack((trail_x(t) + u * a, t, z), -1), "road")
        for i in range(1174):
            y = s.rng.uniform(0.39, 55)
            d = s.rng.uniform(-2.54, 2.54)
            x = trail_x(y) + d
            r = s.rng.uniform(0.03, 0.21) * (0.42 if abs(d) < 1.602 else 1)
            s.oval(
                [x, y, 0.044 if abs(d) < 1.71 else 0.01],
                (r, r * 0.639, r * 0.502),
                "fieldstone",
                rz(i),
                6,
                4,
                0.686,
            )
    with s.group("field-walls"):
        for k in (-1, 1):
            for j in range(3):
                y = 3.92 + j * 0.17
                while y < 53:
                    l = s.rng.uniform(0.326, 0.892)
                    x = trail_x(y) + k * (3.91 + 0.73 * cos(y * 0.36))
                    if not 11 < y < 14 and not 26 < y < 31:
                        s.B(
                            x,
                            y + l * 0.5,
                            -0.078 + 0.231 * j,
                            0.491 - j * 0.056,
                            l - 0.006,
                            s.rng.uniform(0.231, 0.302),
                            s.rng.choice(["ashlar", "wallrock", "stone", "fieldstone"]),
                            0.052,
                            rz(0.083 * sin(y * 0.45)),
                        )
                    y += l
    with s.group("village"):
        for i in range(-3, 4):
            h = s.rng.uniform(2.671, 6.81)
            s.B(i * 4.71, -29.158, 0, 4.694, 5.176, h, "ashlar")
            s.B(i * 4.71 + 0.567, -26.538, 0, 1.192, 0.125, 1.923, "cedar")
            s.B(i * 4.71 - 1.168, -26.561, h - 1.23, 0.621, 0.181, 0.591, "void")
        s.B(0, -14.5, -0.21, 53, 31, 0.211, "road", 0)
    with s.group("waystone"):
        s.B(-2.76, 9.7, -0.05, 0.59, 0.474, 0.462, "fieldstone", 0.064)
        s.spin(
            [-2.76, 9.7, 0.365],
            Z,
            [(0, 0.209), (0.132, 0.228), (1.046, 0.173), (1.163, 0.132), (1.198, 0)],
            "ashlar",
            11,
        )
