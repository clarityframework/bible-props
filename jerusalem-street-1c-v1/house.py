"""A street front is modelled in a local frame with the street at negative Y."""

from district import *


def vessel(s, x, y, z, h, m):
    c = V([x, y, z])
    s.spin(
        c,
        Z,
        [
            (h * a, h * b)
            for a, b in [
                (0, 0.123),
                (0.097, 0.174),
                (0.338, 0.283),
                (0.54, 0.301),
                (0.673, 0.263),
                (0.784, 0.162),
                (0.826, 0.117),
                (0.926, 0.118),
                (0.956, 0.148),
                (1, 0.149),
                (1, 0.11),
                (0.75, 0.081),
            ]
        ],
        m,
        16,
    )
    for a in (-1, 1):
        s.line(
            [
                c + h * V([a * t, 0, w])
                for t, w in [
                    (0.12, 0.88),
                    (0.219, 0.912),
                    (0.302, 0.788),
                    (0.254, 0.632),
                ]
            ],
            0.032 * h,
            m,
            7,
        )
    s.post(x, y, z + h * 0.733, h * 0.013, h * 0.103, "void", 12)
    for w, r in ((0.609, 0.289), (0.241, 0.249)):
        s.ring(c + h * Z * w, Z, r * h, h * 0.009, "red", 16, 4)


def basket(s, x, y, z, w):
    s.spin(
        [x, y, z],
        Z,
        [
            (0, 0.68 * w),
            (0.068, 0.784 * w),
            (0.229, w),
            (0.245, 0.981 * w),
            (0.245, 0.899 * w),
            (0.052, 0.648 * w),
            (0.052, 0),
        ],
        "reed",
        14,
    )
    for j in range(6):
        a = j * 0.043
        s.ring([x, y, z + 0.026 + a], Z, (0.744 + 1.21 * a) * w, 0.012, "wicker", 16, 4)
    for j in range(10):
        a = j * tau / 10
        s.rod(
            [x + 0.67 * w * cos(a), y + 0.67 * w * sin(a), z + 0.015],
            [x + w * cos(a), y + w * sin(a), z + 0.239],
            0.008,
            "oak",
            5,
            caps=False,
        )


def bench(s, x):
    s.B(x, -0.275, 0.317, 1.18, 0.473, 0.151, "ashlar", 0.037)
    for side in [-1, 1]:
        s.B(x + 0.436 * side, -0.265, 0, 0.206, 0.417, 0.324, "fieldstone", 0.032)


def logs(s, x):
    for j in range(4):
        for k in range(5 - j):
            p = V([x, -0.262 + (k - (4 - j) * 0.5) * 0.085, 0.043 + j * 0.076])
            d = X * s.rng.uniform(0.302, 0.543) + Y * s.rng.uniform(-0.027, 0.027)
            s.rod(
                p - d,
                p + d,
                s.rng.uniform(0.038, 0.055),
                ("oak", "pine", "cedar")[k % 3],
                7,
            )


def cloth(s, p, q, drop, m):
    # Small transverse folds follow the sagging top cord.
    v = q - p
    w = unit(np.cross(Z, v))
    u, t = np.meshgrid(np.linspace(0, 1, 21), np.linspace(0, 1, 6))
    f = u[..., None]
    g = t[..., None]
    p0 = p + v * f - Z * (g * drop + 0.127 * np.sin(f * pi))
    pts = p0 + w * (0.053 * np.sin(f * 31.4) + 0.061 * np.sin(g * pi) + 0.16 * g**2)
    s.panel(pts, m)
    for j in (2, 4):
        a = pts[j] + 0.009 * w
        s.panel([a, a - 0.047 * Z], "linen" if m != "linen" else "dye")


def laundry(s, x, y, z, w):
    h = 1.819
    p = V([x - w / 2, y, z + h])
    q = p + X * w
    for d in (p, q):
        s.rod(d - h * Z, d, 0.031, "oak", 7)
    s.line([p, 0.5 * (p + q) - 0.144 * Z, q], 0.014, "wicker", 5)
    cloth(s, p + X * 0.065, p + 0.509 * X * w, 1.203, "linen")
    cloth(
        s,
        p + X * 0.55 * w - 0.127 * Z,
        q - X * 0.135,
        1.451,
        s.rng.choice(["flax", "teal", "dye"]),
    )


def shutter(s, x, z, w, h, m, shop=False):
    n = max(4, round(w / 0.171))
    for i in range(n):
        s.B(
            x + w * ((i + 0.5) / n - 0.5),
            0.028,
            z + 0.012,
            w / n - 0.008,
            0.074,
            h - 0.023,
            m,
            0.01,
        )
    for k in (0.15, 0.785):
        s.B(x, -0.026, z + h * k, w - 0.033, 0.054, 0.099, "oak", 0.012)
        for a in (-1, 1):
            s.rod(
                [x + a * w * 0.414, -0.087, z + h * k + 0.052],
                [x + a * w * 0.414, -0.043, z + h * k + 0.052],
                0.019,
                "iron",
                6,
            )
    if shop:
        s.B(x, -0.045, z - 0.112, w + 0.294, 0.326, 0.119, "coping", 0.02)
    else:
        s.ring([x + w * 0.281, -0.113, z + h * 0.46], Y, 0.074, 0.012, "iron", 10, 4)
        s.B(x + w * 0.281, -0.073, z + h * 0.49, 0.033, 0.085, 0.051, "iron", 0)


def opening(s, x, z, w, h, index, door=False):
    for a in (-1, 1):
        n = 4 if door else 2
        for j in range(n):
            s.B(
                x + a * (w / 2 + 0.105),
                0.067,
                z + j * h / n,
                0.212,
                0.364,
                h / n - 0.011,
                s.rng.choice(["ashlar", "arch", "wallrock"]),
                0.022,
            )
    if not door:
        s.B(x, 0.02, z - 0.101, w + 0.511, 0.403, 0.107, "coping", 0.018)
    s.B(x, 0.066, z + h, w + 0.634, 0.461, 0.207, "arch" if index % 3 else "oak", 0.022)
    if door:
        s.B(x, 0.246, z, w, 0.052, h, "void", 0)
        shutter(s, x, z, w, h, ["pine", "cedar", "oak", "pine"][index % 4])
        s.B(x, -0.143, -0.081, w + 0.425, 0.444, 0.125, "coping", 0.019)
        return
    s.B(x, 0.227, z, w, 0.079, h, "void", 0)
    for j in (-1, 1):
        s.post(x + j * w / 6, 0.008, z, h, 0.016, "oak", 6)
    number = len(s.wicks) + 1
    with s.group("Window-%03d" % number):
        s.spin(
            [x, -0.076, z + 0.014],
            Z,
            [(0, 0.059), (0.022, 0.083), (0.063, 0.094), (0.083, 0.04)],
            "clay",
            9,
        )
    p = V([x, -0.092, z + 0.126])
    with s.group("Wick-%03d" % number):
        s.oval(p, (0.028, 0.025, 0.056), "lamp", n=8, b=6)
        s.rod(p + 0.016 * Z, p + 0.114 * Z, 0.025, "lamp", 6, 0.001)
    s.wicks.append(p - 0.079 * Y + 0.046 * Z)


def shade(s, x, z, w, depth, m):
    for t in (-1, 1):
        a = V([x + t * 0.464 * w, 0, z])
        b = a - V([0, depth, 0.291])
        s.rod(a, b, 0.045, "cedar", 7)
        s.rod(a - 0.617 * Z, b, 0.037, "oak", 6)
    for j in range(6):
        u, t = np.meshgrid(np.linspace(j / 6, (j + 1) / 6, 5), np.linspace(0, 1, 6))
        p = np.stack(
            [
                x + w * (u - 0.5),
                -depth * t,
                z
                - 0.308 * t
                - 0.115 * np.sin(t * pi)
                - 0.052 * np.sin(u * 6 * pi) ** 2,
            ],
            -1,
        )
        clr = m if j % 2 else "flax"
        s.panel(p, clr)
        s.panel([p[-1], p[-1] - 0.125 * Z], clr)


def ladder(s, x, y, z, h):
    run = min(0.82, s.width * 0.5 - 0.416) if s.root == "lane" else 0.82
    reach = 0.908 if run == 0.82 else run + 0.088
    for a in (-1, 1):
        s.rod(
            [x + a * 0.242, y - run, z],
            [x + a * 0.242, y + 0.088, z + h + 0.59],
            0.038,
            "oak",
            8,
        )
    for i in range(1, round((h + 0.289) / 0.302)):
        u = 0.30 * i
        a = V([x, y - run + reach * u / (h + 0.59), z + u])
        s.rod(a - X * 0.287, a + X * 0.287, 0.032, "pine", 7)


def front(s, w, h, doors, kind, close):
    # Split courses around each aperture. Mortar sits behind the face.
    n = max(5, int(h / s.rng.uniform(0.283, 0.43)))
    stone = s.rng.uniform(0.547, 0.923)
    marks = np.linspace(0, h, n + 1)
    marks = np.r_[marks, *[[z, z + b] for x, z, a, b in doors]]
    marks = sorted(set(marks))
    # Unite only spare joints near aperture heights.
    fixed = {0, h} | {e for x, z, a, b in doors for e in [z, z + b]}
    marks = [m for m in marks if m in fixed or min(abs(m - t) for t in fixed) > 0.113]
    for z, e in zip(marks, marks[1:]):
        cuts = [(-w / 2, w / 2)]
        for x, b, a, k in doors:
            if z >= b - 0.0001 and e <= b + k + 0.0001:
                cuts = [
                    (l, r)
                    for u, v in cuts
                    for l, r in [(u, min(v, x - a / 2)), (max(u, x + a / 2), v)]
                    if r - l > 0.007
                ]
        for l, r in cuts:
            length = r - l
            s.B((l + r) * 0.5, 0.246, z, length, 0.213, e - z, "bond", 0)
            if kind in (2, 4) and z > h * (0.31 if kind == 2 else 0.54):
                s.B(
                    (l + r) * 0.5,
                    0.081,
                    z,
                    length,
                    0.161,
                    e - z,
                    "lime" if kind == 2 else "chalk",
                    0,
                )
                continue
            k = max(1, round(length / stone + s.rng.uniform(-0.61, 0.61)))
            ends = np.cumsum(np.r_[0, s.rng.uniform(0.655, 1.357, k)])
            ends = l + length * ends / ends[-1]
            for a, b in zip(ends, ends[1:]):
                m = s.rng.choice(
                    ["wallrock", "ashlar", "curtain", "coping", "stone"],
                    p=[0.38, 0.26, 0.221, 0.081, 0.058],
                )
                s.B(
                    (a + b) / 2,
                    0.063 + s.rng.uniform(-0.041, 0.014),
                    z + 0.004,
                    b - a - min(0.008, (b - a) * 0.08),
                    0.198,
                    e - z - min(0.009, (e - z) * 0.08),
                    m,
                    s.rng.uniform(0.017, 0.042) if close else 0.017,
                )
    return stone, n


def house(s, number, loc, side, w, d, detail=2, force=None):
    # detail=2 walkable view, 1 upper street, 0 distant city.
    first = len(s.parts)
    first_light = len(s.wicks)
    floors = int(s.rng.choice([1, 2, 2, 2, 3]))
    h = s.rng.uniform(2.89, 3.414) * floors if force is None else force
    kind = int(s.rng.integers(5))
    mark = "Home-%03d" % number
    x0 = (-1 if number % 2 else 1) * s.rng.uniform(0.16, 0.26) * w
    dw = s.rng.uniform(0.891, 1.181)
    dh = s.rng.uniform(1.858, 1.996)
    prop = number % 6
    R = rz(-side * pi / 2)
    with s.group(mark):
        # Main volume. Recess in front of the core for joinery.
        m = s.rng.choice(["chalk", "cream", "wallrock", "stone", "lime"])
        s.B(0, d / 2 + 0.159, 0, w - 0.021, d - 0.309, h, m, 0.04)
        apertures = [(x0, 0, dw, dh)]
        if prop == 5:
            apertures.append((-x0, 0.647, 1.283, 1.245))
        else:
            apertures.append(
                (-x0, 1.368, s.rng.uniform(0.45, 0.656), s.rng.uniform(0.469, 0.749))
            )
        for j in range(1, floors):
            if (j + 1) * 2.808 > h:
                continue
            for i in range(2 if kind != 3 else 1):
                x = (i - 0.5) * 0.508 * w if kind != 3 else 0.0
                apertures.append(
                    (
                        x,
                        j * h / floors + 1.217,
                        s.rng.uniform(0.451, 0.791),
                        s.rng.uniform(0.636, 0.924),
                    )
                )
        if detail == 2:
            pitch, n = front(s, w, h, apertures, kind, True)
            opening(s, x0, 0, dw, dh, number, True)
            for j, (x, z, a, b) in enumerate(apertures[1:]):
                if j == 0 and prop == 5:
                    shutter(s, x, z, a, b, "pine", True)
                else:
                    opening(s, x, z, a, b, number)
            if (number % 4 == 1 or prop == 5) and prop != 4:
                shade(
                    s,
                    -x0,
                    2.52,
                    min(w * 0.522, 2.886),
                    0.72 if s.root == "lane" else 1.15,
                    s.rng.choice(["dye", "teal", "flax"]),
                )
            if prop == 0:
                vessel(s, -x0, -0.329, 0, 0.737, "terracotta")
                vessel(s, -x0 + 0.392, -0.268, 0, 0.462, "clay")
            elif prop == 1:
                bench(s, -x0)
            elif prop == 2:
                basket(s, -x0, -0.272, 0, 0.243)
            elif prop == 3:
                logs(s, -x0)
            elif prop == 4:
                laundry(s, -x0, -0.192, 0, 1.594)
            else:
                basket(s, -x0 + 0.426, -0.279, 0, 0.193)
            if number % 5 == 0 and not (s.root == "lane" and number % 2 == 0):
                ladder(s, np.sign(x0) * (w * 0.5 - 0.478), -0.151, 0, h)
            for x in np.arange(-w * 0.41, w * 0.49, 0.681):
                s.B(x, -0.088, h - 0.264, 0.122, 0.59, 0.15, "cedar", 0.008)
            s.B(0, 0.12, h - 0.145, w + 0.11, 0.541, 0.121, "coping", 0.018)
        else:
            pitch = s.rng.uniform(0.66, 0.88)
            n = round(h / 0.388)
            if detail:
                for r in np.arange(0.41, h, 0.41):
                    s.B(0, -0.013, r, w - 0.013, 0.035, 0.014, "joint", 0)
                for a in (-1, 1):
                    for j in range(6):
                        s.B(
                            a * (w * 0.5 - 0.09),
                            -0.028,
                            j * 0.453,
                            0.321 + 0.199 * (j % 2),
                            0.082,
                            0.445,
                            "ashlar",
                        )
            s.B(0, 0.159, 0, w, 0.319, h, m, 0)
            for j, (x, z, a, b) in enumerate(apertures):
                s.B(x, -0.021, z, a, 0.052, b, "void" if j else "oak", 0)
                if detail:
                    s.B(x, -0.053, z + b, a + 0.211, 0.139, 0.101, "cedar", 0)
                    if j and j < 3:
                        opening(s, x, z, a, b, number)
        parapet = s.rng.uniform(0.381, 0.696)
        s.B(0, d / 2, h - 0.073, w, d, 0.074, "dry", 0.018)
        for a in (-1, 1):
            if detail and a == -1:
                steps = round(w / 0.819)
                marks = np.r_[0, np.cumsum(s.rng.uniform(0.74, 1.38, steps))]
                marks = w * (marks / marks[-1] - 0.5)
                for j in range(2):
                    for t0, t1 in zip(marks, marks[1:]):
                        s.B(
                            (t0 + t1) / 2,
                            0.151,
                            h + j * parapet / 2,
                            t1 - t0 - 0.012,
                            0.303,
                            parapet * 0.49,
                            "ashlar",
                            0.033,
                        )
            else:
                s.B(
                    0,
                    d / 2 + a * (d - 0.246) / 2,
                    h,
                    w,
                    0.256,
                    parapet,
                    "coping",
                    0.029,
                )
            s.B(
                a * (w - 0.212) / 2,
                d / 2,
                h,
                0.208,
                d - 0.487,
                parapet,
                "ashlar",
                0.016,
            )
        if (
            detail
            and not (number == 6 and s.root == "roofs")
            and (number % 3 == 0 or number == 1)
        ):
            laundry(s, 0.03, d * 0.384, h, min(3.437, w - 0.791))
        if detail and kind % 2 == 0 and not (number == 6 and s.root == "roofs"):
            s.B(
                w * 0.21,
                d * 0.716,
                h,
                w * 0.415,
                d * 0.376,
                s.rng.uniform(1.04, 2.047),
                "cream",
            )
        if detail and number % 4 == 0:
            vessel(s, -w * 0.37, 0.819, h, 0.655, "clay")
    for p in s.parts[first:]:
        p.p[:] = p.p @ R.T + loc
        p.n[:] = p.n @ R.T
    for i in range(first_light, len(s.wicks)):
        s.wicks[i] = loc + R @ s.wicks[i]
    if detail:
        pos = loc + R @ V([x0, -0.84, 0])
        s.slots.append((mark, *pos, side * 90, 1.7))
        s.parcels.append(
            [
                mark,
                detail,
                *loc,
                side,
                w,
                d,
                h,
                parapet,
                floors,
                kind,
                pitch,
                n,
                dw,
                dh - 0.044,
                prop,
                len(s.wicks) - first_light,
            ]
        )
        if detail == 2:
            s.stops.append((number, loc, R, x0, h))
    return h
