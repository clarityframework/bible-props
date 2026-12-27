from setting import *


def leaf_cloud(s, name, centres):
    r = s.r
    p = np.repeat(centres, 10, axis=0)
    p += r.normal(0, [0.050, 0.043, 0.026], p.shape)
    n = len(p)
    a = r.uniform(-pi, pi, n)
    b = r.uniform(-0.84, 0.89, n)
    d = xyz(cos(a), sin(a), b) * r.uniform(0.032, 0.081, (n, 1))
    w = xyz(-sin(a), cos(a), sin(3 * a)) * 0.017
    pts = np.stack([p - d, p + w + 0.005 * Z, p + d, p - w], axis=1)
    norm = unit(np.cross(d, w))[:, None, :]
    color = r.uniform(0.53, 1.72, (n, 1, 1)) * [0.165, 0.231, 0.087]
    v = np.concatenate((pts, norm + np.zeros_like(pts), pts[:, :, :2], color + np.zeros_like(pts)), axis=2)
    f = np.arange(n)[:, None, None] * 4 + V([[0, 1, 2], [2, 3, 0]])
    s.add(name, LEAF, (v.reshape(-1, 11), f.reshape(-1, 3)))


def tree(s, o, size, i):
    r = s.r
    label = "Orchard" + str(i % 2)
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
        for k in range(14):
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


def margin(s):
    # Keeps the central courtyard and cameras clear. Slope positions follow the regional field.
    k = s.key
    herbs = k in ["arc", "column", "cone", "field", "cross", "bank", "tablet", "river"]
    wooded = herbs or k == "oasis"
    near = {
        "arc": 25,
        "column": 14,
        "cone": 11,
        "field": 32,
        "cross": 21,
        "bank": 24,
        "tablet": 16,
        "oasis": 64,
        "river": 22,
        "white": 47,
        "red": 35,
        "gulf": 76,
    }[k]
    count = 75 if wooded else 9
    angle = s.r.uniform(-pi, pi, count)
    d = s.r.uniform(near, near + (133 if wooded else 46), count)
    v = xyz(d * cos(angle), d * sin(angle), s.terrain(d * cos(angle), d * sin(angle)))
    for i, p in enumerate(v):
        if (k in ["bank", "river", "gulf"] and p[0] > ({"bank": 3, "river": 42, "gulf": 68}[k])) or (
            abs(p[0]) < near and p[1] < 0
        ):
            continue
        tree(s, p - 0.042 * Z, s.r.uniform(2.6, 7.713) if wooded else s.r.uniform(0.95, 2.92), i)
    radius = near * (0.96 if k != "bank" else 0.53)
    a = s.r.uniform(-pi, pi, 142)
    t = s.r.uniform(radius, radius + 34, 142)
    x = t * cos(a)
    y = t * sin(a)
    v = xyz(x, y, s.terrain(x, y))
    for i, p in enumerate(v):
        if k == "bank" and p[0] > 5:
            continue
        for j in range(3):
            q = p + s.r.uniform(-0.51, 0.51) * X + s.r.uniform(-0.51, 0.51) * Y
            grass(
                s,
                q - 0.035 * Z,
                s.r.uniform(0.14, 0.51) if herbs else s.r.uniform(0.09, 0.287),
                i,
                herbs and i % 5 != 0,
            )
