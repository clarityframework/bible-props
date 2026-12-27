"""Roadside grass, orchard and ridges in east-north-up metres."""

from craft import *


def leaf_cloud(s, name, centres):
    r = s.r
    p = np.repeat(centres, 39, axis=0)
    p += r.normal(0, [0.050, 0.043, 0.026], p.shape)
    n = len(p)
    a = r.uniform(-pi, pi, n)
    b = r.uniform(-0.84, 0.89, n)
    d = xyz(cos(a), sin(a), b) * r.uniform(0.022, 0.053, (n, 1))
    w = xyz(-sin(a), cos(a), sin(3 * a)) * 0.009
    pts = np.stack([p - d, p + w + 0.005 * Z, p + d, p - w], axis=1)
    norm = unit(np.cross(d, w))[:, None, :]
    color = r.uniform(0.53, 1.72, (n, 1, 1)) * [0.165, 0.231, 0.087]
    v = np.concatenate((pts, norm + np.zeros_like(pts), pts[:, :, :2], color + np.zeros_like(pts)), axis=2)
    f = np.arange(n)[:, None, None] * 4 + V([[0, 1, 2], [2, 3, 0]])
    s.add(name, LEAF, (v.reshape(-1, 11), f.reshape(-1, 3)))


def tree(s, o, size, i):
    r = s.r
    label = "Orchard" + str(i % 3)
    if (label, LEAF) not in s.parts:
        a = V([0.018, 0.034, 0.324])
        tips = []
        for start, end, d, w in [(-0.03 * Z, 0.153 * Z, 0.057, 0.043), (0.146 * Z, a, 0.044, 0.038)]:
            s.bar(label, start, end, d, cedar * 0.39, WOOD, 10, w)
        for j, t in enumerate(lin(0, 2 * pi, 7)[:-1]):
            p = a + [0.156 * cos(t), 0.164 * sin(t), r.uniform(0.104, 0.32)]
            s.bar(label, a - 0.026 * Z, p, 0.024, cedar * 0.45, WOOD, 7, 0.014)
            for b in np.arange(-1.08, 1.16, 0.55) + t:
                q = p + [0.14 * cos(b), 0.133 * sin(b), r.uniform(0.06, 0.206)]
                s.bar(label, p, q, 0.014, cedar * 0.51, WOOD, 6, 0.005)
                for k in range(6):
                    end = q + r.uniform(-0.13, 0.13, 3) + 0.052 * Z
                    s.bar(label, q, end, 0.005, cedar * 0.52, WOOD, 4, 0.001)
                    tips.append(end)
        leaf_cloud(s, label, tips)
    s.at(label, o, i * 1.586, size)


def grass(s, o, size, i, wet=False):
    r = s.r
    name = ("Wet" if wet else "Straw") + str(i % 4)
    if (name, LEAF) not in s.parts:
        for k in range(34):
            a = r.uniform(-pi, pi)
            h = r.uniform(0.36, 1.24)
            e = V([cos(a), sin(a), 0])
            d = r.uniform(0.12, 0.72)
            base = e * r.uniform(0.024, 0.38)
            w = r.uniform(0.011, 0.034)

            def stem(t):
                return base + e * (d * t**1.43) + Z * (h * t - 0.591 * d * t**3)

            u, v = np.meshgrid([-1, 0, 1], lin(0, 1, 6))
            p = (
                stem(v[..., None])
                + np.cross(Z, e) * (u * w * (1.02 - v**2))[..., None]
                + e * (abs(u) * w * 0.5)[..., None]
            )
            c = V([0.19, 0.324, 0.058] if wet else [0.514, 0.362, 0.106]) * r.uniform(0.63, 1.32)
            s.grid(name, LEAF, p, u, v, (0.42 + 0.728 * v + 0.12 * u)[..., None] * c)
            if wet and k % 3 == 1:
                s.ball(name, stem(0.86) + 0.013 * Z, [0.014, 0.013, 0.019], [0.83, 0.95, 0.99], 14, 11)
    s.at(name, o, r.uniform(-pi, pi), size)


def ridge(s, lake=False):
    r = s.r
    for j in range(3):
        a, t = np.meshgrid(lin(0, 2 * pi, 489), lin(0, 1, 10))
        d = (310 if lake else 86) + j * 81 + 45 * t
        h = (
            d * 0.014
            + 1.6
            + j * 2.63
            + 0.95 * sin(a * 19 + j)
            + 2.19 * cos(a * 8 - j)
            + 0.46 * sin(a * 51)
            + r.uniform(-0.15, 0.15, a.shape)
        )
        s.grid("Ridge", LEDGE, xyz(d * cos(a), d * sin(a), -1 + t * h), a * 33, d, [0.57, 0.572, 0.517])


def lights(s):
    r = s.r
    for j in range(124):
        x, y = r.uniform([51, -53], [82, 53])
        h = (x - 51) * 0.138 + 2.25 + 0.96 * cos(y * 0.314) + r.uniform(0.1, 1.74)
        s.brick("Town", [x, y, h / 2 - 1], [5.7, 4.89, h + 2], stone * r.uniform(0.64, 0.97))
        if j % 2 == 1:
            s.brick("Distant lights", [x - 2.865, y, h - 1.029], [0.07, 0.24, 0.294], ochre, WICK)


def height(x, y):
    e = np.clip((abs(y) - 2.1) * 0.88, 0, 1)
    return e * (
        0.27 + 0.176 * cos(x * 0.86 + y * 0.13) + 0.08 * sin(y * 3 - x * 1.95) + 0.03 * sin(y * 7 + x * 3.6)
    ) + 0.027 * np.maximum(0.0, abs(y) - 6)


def scatter(s, points):
    for j, (x, y, z, d) in enumerate(points):
        name = "Shingle" + str(j % 16)
        if (name, LEDGE) not in s.parts:
            s.solid(name, LEDGE, [0, 0, 0], [1, 0.85, 0.53], 0, s.r.uniform(0.53, 0.96), 0.57, 0.15, 2)
        s.at(name, (x, y, z), j * 2.4, d)


def orchard(s, garden):
    r = s.r
    x, y = np.meshgrid(np.r_[lin(-17, 24, 259), 35, 48, 92], np.r_[-88, -32, lin(-9, 9, 153), 32, 88])
    tone = 0.78 + 0.152 * cos(y * 3.5 + 0.42 * sin(x * 1.64)) + 0.072 * sin(x * 0.41 + 4 * y)
    tone += 0.05 * sin(19 * y + x * 1.34)
    s.grid("Track", SOIL, xyz(x, y, height(x, y)), x, y, tone[..., None] * [1, 0.99, 0.97])
    ridge(s)
    if garden:
        lights(s)
        for x, y, h in [
            (48, 3, 3.42),
            (53, 7, 3.21),
            (61, 13, 5.97),
            (57, -9, 4.84),
            (55, -11, 5.32),
            (55, 6, 4.29),
            (51, -6, 3.11),
            (61, -3, 5.42),
            (54, 18, 4.82),
            (54, -18, 4.64),
        ]:
            s.brick("Closer houses", [49.74, y, h * 0.5 - 1], [4.0, 2.46, h + 2], stone * 0.69)
            s.brick("Distant lights", [47.69, y, h - 1.36], [0.041, 0.29, 0.348], ochre, WICK)
        grass(s, [-2.4, -2.13, -0.014], 0.38, 4, True)
    for j in range(18 if garden else 11):
        x = -5 + 3.21 * (j // 2) + 1.65 * (j % 2)
        y = r.uniform(4.61, 6.87) * (-1) ** j
        if garden and j in [2, 3, 4, 5, 6, 7]:
            y *= 1.34
        tree(s, [x, y, height(x, y) - 0.041], r.uniform(2.37, 3.94), j)
    for j in range(737):
        x = r.uniform(-7, 24)
        y = r.uniform(2.69 if x > 3.2 else 2.064, 5.97) * (-1) ** j
        grass(s, [x, y, height(x, y) - 0.018], r.uniform(0.107, 0.57), j, garden or j % 4 == 0)
    scatter(
        s,
        (
            (x, y, height(x, y), r.uniform(0.02, 0.38))
            for x, y in zip(r.uniform(-10, 24, 1100), r.uniform(2.34, 4.11, 1100) * (-1) ** np.arange(1100))
        ),
    )
    scatter(
        s, ((x, y, -0.004, r.uniform(0.009, 0.035)) for x, y in r.uniform([-9, -2], [2.3, 2], (496, 2)))
    )
    return s


def step(t, shift):
    # Feet alternate every half cycle. Distance on the ground during stance is zero.
    a = (t + shift) % 1
    k = np.clip(a * 2 - 1, 0, 1)
    return 0.24 - 0.96 * a + 0.96 * (k**2 * (3 - 2 * k)), 0.106 * sin(pi * k) ** 2


def travellers(s, garden):
    for i, (x, y, h) in enumerate(
        [(0, -1.05, 0.955), (1.072, 0.096, 0.965), (0.226, 1.118, 0.926)]
        if garden
        else [(1.51, -0.69, 0.994), (0.88, 0.135, 1.024), (-0.99, 1.068, 0.971)]
    ):
        k = i if garden else i + 3
        label = "Walker" + str(i + 1)
        f = Model(764 + k)
        col = [V([0.276, 0.122, 0.078]), stone * 0.966, TEAL * 1.31, verd, cedar, stone * 0.83][k]
        visitor(f, label, col, k)
        if garden:
            # One-piece head mantle with the front left open.
            a, b = np.meshgrid(lin(-2.15, 2.15, 47), lin(0, 1, 32))
            w = (
                0.014
                + 0.124 * np.sqrt(np.clip(10 * b, 0, 1))
                + 0.158 * b**1.54
                + 0.026 * sin(8 * a + 4 * b + k) * b
                + 0.022 * sin(a * 4 - 4 * b) * b
            )
            f.grid(
                label,
                FLAX,
                xyz(
                    0.874 * w * cos(a) + b * 0.039,
                    w * sin(a),
                    1.744
                    - (0.618 + 0.117 * cos(k * 2.1)) * (b * 0.702 + b**1.5 * 0.298)
                    + 0.079 * cos(a * 2.18 + 0.462 * k) * b,
                ),
                a * 0.176,
                b * 0.642,
                [stone * 0.82, TEAL * 2.33, roof * 1.427][i],
            )
            # Narrow earthen container held under the arm.
            f.profile(
                label,
                [-0.114, 0.252, 0.722],
                [
                    (0.001, 0),
                    (0.051, 0.012),
                    (0.054, 0.096),
                    (0.023, 0.128),
                    (0.024, 0.144),
                    (0.012, 0.145),
                ],
                roof,
                CLAY,
                16,
            )
        for n, m, v, faces, places in f.items():

            def pose(t):
                w = v.copy()
                z = v[:, 2]
                phase = i * 0.353 + t
                for side in [0, 1]:
                    mask = (v[:, 1] > 0) == side
                    dx, dz = step(phase, 0.5 * side)
                    if m in (CLAY, FLAT) and m != CLOTH:
                        w[mask, 0] += (-dx - (0.192 if side else -0.192)) * np.clip(
                            (0.32 - z[mask]) / 0.197, 0, 1
                        )
                    else:
                        w[mask, 0] -= dx * np.clip((0.62 - z[mask]) / 0.39, 0, 1) * 0.68
                    w[mask, 2] += dz * np.clip((0.279 - z[mask]) / 0.18, 0, 1)
                w[:, 2] += 0.018 * np.clip(z / 0.41, 0, 1) * sin(2 * pi * phase) ** 2
                w[:, 0] -= t * 0.96
                return w

            s.add(label, m, (pose(0), faces))
            s.targets[label, m] = [pose(t) for t in lin(0, 2, 32)[1:]]
        s.at(label, [x, y, 0], pi, h)
    return s
