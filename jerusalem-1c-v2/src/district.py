"""Terraced settlement and orchard instances. Masonry works entirely in metres."""

from relief import *

RUSSET = V([0.557, 0.27, 0.094])
TEAL = V([0.054, 0.188, 0.185])
LIME = V([0.78, 0.657, 0.481])


def turret(s, x, y, top, w, h):
    p = V([x, y, top])
    s.brick("Battered tower", p + Z * (h / 2 - 9), [w, w, h + 18], stone * 0.898)
    for dz in (h * 0.48, h - 0.6):
        s.brick("Strings", p + Z * dz, [w + 0.854, w + 0.854, 0.85], marble * 0.88)
    for d, e in [(X, Y), (-X, Y), (Y, X), (-Y, X)]:
        for j in range(3):
            s.brick(
                "Tower crown",
                p + d * (w - 0.94) * 0.5 + e * ((j - 1) * w * 0.344) + Z * (h + 0.76),
                [1.32, 1.32, 1.73],
                stone,
            )
            s.brick(
                "Tower port",
                p + d * w * 0.5 + e * ((j - 1) * w * 0.235) + Z * (h - 2.83),
                [0.41, 0.83, 1.46] if d[0] else [0.83, 0.41, 1.46],
                dark * 0.4,
            )


def curtain(s, route, label):
    for a, b in zip(route, route[1:]):
        dx, dy = b - a
        length = hypot(dx, dy)
        theta = atan2(dy, dx)
        n = ceil(length / 9)
        d = length / n
        pts = a + np.arange(n)[:, None] * (b - a) / n + (b - a) / n * 0.5
        heights = hill(*pts.T)
        for j, ((x, y), level) in enumerate(zip(pts, heights)):
            if label == "Second" and abs(x - GATE[0]) < 33 and abs(y - GATE[1]) < 5:
                continue
            z = level + 10.125 + 0.26 * sin(j * 0.21)
            s.brick(label, [x, y, z - 12], [d + 0.14, 3.42, 24], s.mat(), FLAT, theta)
            for dz, c, h in [(0.07, marble, 0.49), (-2.77, stone, 0.25)]:
                s.brick(label + " capping", [x, y, z + dz], [d + 0.127, 3.71, h], c * 0.89, FLAT, theta)
            if j % 10 == 3 and j + 2 < n:
                turret(s, x, y, level, 7.45, 14.32)
            else:
                for q in (-1, 0, 1):
                    v = V([x, y, z + 0.69]) + xyz(*(b - a), 0) * q / (3 * n)
                    s.brick(label + " top", v, [1.31, 2.9, 1.52], stone * 0.88, FLAT, theta)


def landmark(s):
    for line, label in [(FIRST, "Inner"), (WALL, "Circuit"), (SECOND, "Second")]:
        curtain(s, line, label)
    # Three towers close the wall above the palace compound.
    x, y = CITADEL
    base = hill(x, y)
    for dx, dy, w, h in [(0, 0, 19.0, 36), (30, -7, 20, 42), (62, -9, 16, 29)]:
        turret(s, x + dx, y + dy, base, w, h)
    for dx, dy, w, d in [(44, -48, 79, 23), (28, -102, 32, 68), (81, -113, 27, 73), (55, -149, 84, 20)]:
        s.brick("Royal court", [x + dx, y + dy, base], [w, d, 24], stone)
        s.brick("Court parapet", [x + dx, y + dy, base + 12], [w + 0.4, d + 0.4, 0.76], marble)
        for u in range(0, int(w) - 3, 3):
            s.brick(
                "Court arcade", [x + dx - w / 2 + 2 + u, y + dy - d / 2, base + 7], [1.49, 0.31, 6.72], dark
            )
    s.brick("Citadel court", [x + 54, y - 101, base - 3], [88, 115, 15], stone)
    s.brick("Northwest rock", [-194, 239, 3], [84, 56, 29], LIME)
    s.brick("Rampart", [-194, 239, 18], [86, 58, 1.6], stone)
    for a in (-1, 1):
        for b in (-1, 1):
            turret(s, -194 + 35 * a, 239 + 22 * b, -1, 14, 36 if (a, b) == (1, -1) else 26.0)
    for j in range(25):
        for sign in (-1, 1):
            s.brick("Fort slits", [-233 + 3.3 * j, 239 + sign * 28, 12], [1, 0.24, 2.43], dark * 0.42)
    # The overpass spans the valley road 12 m north of the retaining corner.
    s.arch("West span", [-148.12, -243, -9.79], X, 7.5, 1.22, 15.2, stone, FLAT, 18)
    s.brick("Overpass", [-151, -243, -0.94], [21, 15.2, 1.96], stone)
    s.brick("West spring", [-158.61, -243, -12.19], [5.73, 15.2, 24.3], stone)
    for k in range(7):
        z = -1.0 - 2.67 * k
        q = V([-163.35 - 5.24 * k, -243, z])
        s.brick("West staircase", q - Z * 11, [5.33, 14.8, 22], s.mat())
        s.brick("West staircase", q + X * 1.3 + Z * 0.61, [2.67, 14.8, 1.31], stone)
    # Give the three palace wings their own pilastered faces and shaded cornices.
    for dx, dy, w, d in [(44, -48, 79, 23), (28, -102, 32, 68), (81, -113, 27, 73), (55, -149, 84, 20)]:
        xp, yp = CITADEL
        xp += dx
        yp += dy
        for sign in [-1, 1]:
            for i in range(ceil(d / 4)):
                yy = yp - d * 0.5 + (i + 0.5) * d / ceil(d / 4)
                s.brick(
                    "West colonnade", [xp + sign * w * 0.5, yy, base + 5], [0.3, 2.86, 8.21], dark * 0.63
                )
                s.brick(
                    "West pilaster", [xp + sign * w * 0.5, yy + 1.652, base + 5], [0.682, 0.49, 9.4], marble
                )
        s.brick("West roof", [xp, yp, base + 12.53], [w + 1.34, d + 1.17, 0.674], roof * 0.662)
        s.brick("West sill", [xp, yp, base + 0.66], [w + 0.72, d + 0.72, 0.642], marble)
    for j in range(7):
        x = -152.41 - 18 * j
        s.brick("Valley crossing", [x, -65, -0.94], [18.5, 11, 1.98], stone)
        s.brick("Viaduct leg", [x - 8, -65, -17], [2.6, 10.53, 32], stone * 0.86)
        s.arch("Viaduct span", [x + 1, -65, -10], X, 7.75, 1.24, 10.53, stone, FLAT, 11)


def orchards(s):
    r = s.r
    for j in range(4):
        n = "Olive" + str(j)
        s.bar(n, [0, 0, -2], [0.178, 0, 2.361], 0.365, cedar * 0.392, FLAT, 6, 0.183)
        for i in range(4):
            a = (i + j / 6) * 2.38
            p = V([1.453 * cos(a), 1.43 * sin(a), r.uniform(2.52, 4.3)])
            s.bar(n, [0, 0, 1.277], p, 0.177, cedar * 0.53, FLAT, 5, 0.082)
            s.ball(
                n,
                p,
                r.uniform([1.32, 1.38, 0.908], [2.21, 2.09, 1.729]),
                verd * r.uniform(0.376, 0.816),
                6,
                LEAF,
            )
    s.bar("Cypress", [0, 0, -1.3], [0, 0, 3.87], 0.246, cedar, FLAT, 6, 0.123)
    s.profile(
        "Cypress",
        [0, 0, 0],
        [(0.34, 0.51), (0.984, 2.911), (0.693, 7.513), (0.022, 10.21)],
        verd * 0.27,
        LEAF,
        6,
        0.063,
    )
    x, y = r.uniform([-1340, -1170], [970, 1124], (6750, 2)).T
    exclude = inside(x, y, np.vstack((WALL, [140, 215], [-175, 232], SECOND[::-1], FIRST[:3][::-1])))
    exclude |= (x > -272) & (x < 178) & (y > -352) & (y < 288)
    for o, w, d in PADS.values():
        exclude |= (abs(x - o[0]) < w + 7) & (abs(y - o[1]) < d + 6)
    exclude |= (x > -417) & (x < -386) & (y > 476) & (y < 700)
    # Break up the east bank into separate olive groves.
    for h0 in range(8):
        j = np.arange(52)
        y0 = -345 + j * 14.838 + 7.4 * sin(h0 * 1.15) + r.normal(0, 2.72, len(j))
        x0 = (
            167
            + 15.33 * h0
            + 0.222 * y0
            + 47 * sin(y0 * 0.0036 + 0.4)
            + 10.4 * cos(0.014 * y0 + h0 * 0.165)
            + 5.0
        )
        z0 = land(x0, y0)
        for u, v, w in zip(x0, y0, z0):
            if u < 157 or abs(v) < 15 or r.random() < 0.31 or (v > -132 and v < 61 and h0 in (2, 4)):
                continue
            s.at("Olive" + str(r.integers(4)), [u, v, w], r.uniform(0, pi), r.uniform(0.96, 1.77))
    z = land(x, y)
    for i in np.where(~exclude)[0]:
        if -270 < x[i] < 47 and y[i] < -270:
            continue
        if x[i] > 210 and r.random() < 0.368:
            continue
        s.at(
            "Cypress" if r.random() < 0.12 else "Olive" + str(i % 4),
            [x[i], y[i], z[i]],
            r.uniform(0, pi * 2),
            r.uniform(0.69, 1.683),
        )


def build():
    s = Model(766)
    terrain(s)
    landmark(s)
    orchards(s)
    from parcels import populate

    s.stats = populate(s)
    return s
