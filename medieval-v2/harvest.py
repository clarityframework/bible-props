"""Heaped fruit and kitchen crops. All surfaces generated at build time."""

from mason import V, X, Y, Z, np, pi, sin, cos, ry, rz, SURF

COLOURS = {
    "pippin": "b6ac49",
    "russet": "be803e",
    "orchard": "909642",
    "quince": "d7b751",
    "butter": "ceb25e",
    "copper": "b77139",
    "husk": "dca565",
    "root": "ebe0bf",
    "shoulder": "a76c80",
    "wilt": "9d9845",
    "heart": "acb861",
    "rib": "bbca86",
    "cabbage": "618044",
    "broad": "76934b",
    "outer": "416747",
    "flax": "be9960",
    "fava": "aea057",
    "bean": "baa560",
    "lavender": "7c69a2",
    "lilac": "a283c6",
    "down": "93a481",
    "glaucous": "58816a",
    "tuft": "97a444",
    "umbel": "bbba59",
    "white": "c5cd94",
}
for m, c in COLOURS.items():
    SURF[m] = (c, 0.79, 1.6)
MARKET = (
    ("apple", "pear", "onion"),
    ("turnip", "cabbage", "beans"),
    (),
    (),
    (),
    ("cabbage", "onion", "apple"),
)
HERBS = ("sage", "lavender", "fennel", "leek")


def axis(a):
    return V([cos(a), sin(a), 0])


def leaf(s, a, b, span, width, m, arch=0.008):
    mid = 0.5 * (a + b) + Z * arch
    ridge = mid + 0.27 * width * Z
    s.add(
        [a, mid - span * width, ridge, mid + span * width, b],
        [[0, 1, 2], [0, 2, 3], [1, 4, 2], [2, 4, 3]],
        m,
    )


def drops(rng, n, radius):
    # Release one at a time. Estimate the support height on an irregular
    # ellipsoid packing. Prefer sites with a low landing over the rim.
    heap = []
    for j in range(n):
        r = radius * rng.uniform(0.86, 1.06)
        proposals = rng.normal(0, 0.27 if j < n * 0.67 else 0.14, (40, 2))
        proposals = proposals[(abs(proposals) < [0.378 - r, 0.337 - r]).all(1)]
        if not len(proposals):
            continue
        z = np.full(len(proposals), r)
        if heap:
            q = V(heap)
            d2 = np.sum((q[None, :, :2] - proposals[:, None]) ** 2, axis=2)
            contact = (q[None, :, 3] + r) ** 2 - d2
            z = np.maximum(
                z, (np.where(contact > 0, q[:, 2] + np.sqrt(np.maximum(contact, 0)) * 0.954, 0)).max(1)
            )
        idx = np.argmin(z + 0.57 * np.linalg.norm(proposals, axis=1) + rng.uniform(0, r * 0.54, len(z)))
        heap.append([*proposals[idx], z[idx], r])
    return heap


def cabbage(s, c, r, g):
    s.oval(c, [r * 0.926, r * 0.95, r * 0.931], "heart", n=13, b=8)
    phase = g.uniform(0, pi)
    for k in range(9):
        az = k * 2.4 + phase
        a, t = np.meshgrid(np.linspace(-1, 1, 8), np.linspace(0, 1, 7))
        u = az + a * (0.19 + 0.92 * np.sin(2.51 * t) ** 0.61)
        arc = t * (2.63 - 0.083 * k + 0.24 * np.cos(a * 2)) - 0.96
        rho = r * (0.863 + k * 0.034 + 0.046 * np.cos(a * 10) * t + 0.032 * np.sin(a * 24) * t * t)
        p = np.stack(
            [
                np.cos(u) * np.cos(arc) * rho,
                np.sin(u) * np.cos(arc) * rho,
                np.sin(arc) * rho + 0.028 * r * np.cos(a * 17 + az) * t,
            ],
            2,
        )
        s.panel(
            c + p, ["heart", "rib", "broad", "broad", "cabbage", "broad", "cabbage", "outer", "outer"][k]
        )
        s.line(c + 0.5 * (p[:5, 3] + p[:5, 4]), 0.0027, "rib", 4)


def sacks(s, c, g):
    for sign in [-1, 1]:
        p = c + [sign * 0.176, sign * 0.064, 0]
        h = 0.268 + sign * 0.047
        t = np.linspace(0, 2 * pi, 24)
        profile = np.array(
            [
                [0, 0.121],
                [0.044, 0.165],
                [0.161, 0.17],
                [h - 0.045, 0.142],
                [h, 0.149],
                [h + 0.009, 0.138],
                [h - 0.054, 0.135],
                [h - 0.012, 0.052],
                [h, 0.0],
            ]
        )
        z, r = profile.T
        r = r[:, None] * (1 + 0.047 * np.sin(t * 5 + 0.5 * sign))
        q = np.stack([r * np.cos(t), r * np.sin(t), z[:, None] * (1 + 0.057 * np.cos(t * 3))], 2)
        s.panel(p + q, "flax", True)
        s.line(p + q[4], 0.01, "linen", 7)
        for j in range(147):
            a = j * 2.399
            v = 0.136 * np.sqrt(j / 147)
            f = p + v * axis(a) + Z * (h + 0.009 - 2.34 * v * v + h * 0.041 * cos(a * 3))
            s.oval(f, [0.014, 0.010, 0.009], "fava" if j % 4 else "bean", rz(j * 0.89), 6, 4)


def produce(s, u, v, index, num):
    tag = MARKET[index][num]
    s.node = f"market.stall_{index}.{tag}"
    s.crops.append(tag)
    g = np.random.default_rng([s.seed, index, num, 971])
    c = V([u, v, 0.768])
    start = s.rng.bit_generator.state
    if tag == "beans":
        sacks(s, c, g)
    else:
        n, r = {
            "apple": (101, 0.047),
            "pear": (71, 0.053),
            "onion": (96, 0.044),
            "turnip": (48, 0.061),
            "cabbage": (8, 0.116),
        }[tag]
        for j, (x, y, z, r) in enumerate(drops(g, n, r)):
            p = c + [x, y, z]
            if tag == "cabbage":
                cabbage(s, p, r, g)
                continue
            a = g.uniform(-pi, pi)
            d = rz(a) @ ry(g.uniform(-0.96, 0.96))
            pol = d @ Z
            if tag == "apple":
                profile = [
                    (-0.69, 0),
                    (-0.85, 0.48),
                    (-0.61, 0.84),
                    (0.12, 1),
                    (0.69, 0.85),
                    (0.89, 0.46),
                    (0.75, 0.21),
                    (0.61, 0),
                ]
                m = g.choice(["russet", "pippin", "pippin", "orchard", "quince"])
                stem = 0.61
                p[2] -= 0.006
            elif tag == "pear":
                profile = [
                    (-0.93, 0),
                    (-0.87, 0.51),
                    (-0.59, 0.85),
                    (-0.14, 0.919),
                    (0.34, 0.728),
                    (0.95, 0.428),
                    (1.29, 0.32),
                    (1.361, 0),
                ]
                m = g.choice(["butter", "pippin", "orchard"])
                stem = 1.293
            elif tag == "turnip":
                profile = [
                    (-1.5, 0),
                    (-0.897, 0.139),
                    (-0.467, 0.802),
                    (0.134, 0.985),
                    (0.492, 0.746),
                    (0.661, 0),
                ]
                m = "root"
                stem = 0.51
                s.spin(
                    p, pol, V([(0.24, 0.921), (0.422, 0.874), (0.652, 0.56), (0.68, 0)]) * r, "shoulder", 11
                )
            else:
                profile = [
                    (-0.838, 0),
                    (-0.771, 0.566),
                    (-0.318, 0.974),
                    (0.241, 0.946),
                    (0.614, 0.627),
                    (0.864, 0.305),
                    (1.51, 0.101),
                    (1.53, 0),
                ]
                m = g.choice(["husk", "husk", "copper", "butter"])
                stem = 1.41
            s.spin(p, pol, V(profile) * r, m, 11)
            top = p + r * pol * stem
            tip = top + pol * r * g.uniform(0.34, 0.59)
            s.rod(
                top - r * 0.179 * pol, tip, 0.0039, "oak" if tag in ("apple", "pear") else "wilt", 5, 0.0024
            )
            if tag == "turnip" or tag != "onion" and g.random() < 0.41:
                for n in range(4 if tag == "turnip" else 1):
                    vec = axis(a + n * 2.3)
                    leaf(
                        s,
                        top + 0.003 * pol,
                        tip + vec * r * g.uniform(0.78, 1.32),
                        np.cross(Z, vec),
                        0.32 * r,
                        "foliage" if n == 0 else "green",
                        0.021,
                    )
    # Consume the old per-bin allocation. Neither stall positions nor other
    # trades depend on how many apples were put in the box.
    s.rng.bit_generator.state = start
    s.rng.random(158)
    s.piece(f"stall_{index}")


def kitchen(s, x, y, z, level):
    kind = HERBS[level % 4]
    s.node = "cloister.herbs." + kind
    g = s.field
    p = V([x, y, z])
    theta = g.uniform(-pi, pi)
    h = g.uniform(0.775, 1.193)
    if kind == "sage":
        for j in range(4):
            v = axis(theta + j * 2.34)
            t = p + (v * 0.104 + Z * 0.223) * h
            s.rod(p, t, 0.004, "sage", 4)
            for k in range(4):
                a = p + (t - p) * (0.244 + k * 0.241)
                for sign in [-1, 1]:
                    n = axis(theta + j * 2.34 + k * 1.36) * sign
                    leaf(
                        s,
                        a,
                        a + (n * 0.078 + Z * 0.048) * h,
                        np.cross(Z, n),
                        0.031,
                        "down" if k % 2 else "sage",
                        0.017,
                    )
    elif kind == "lavender":
        for j in range(7):
            v = axis(theta + j * 2.4)
            t = p + (v * g.uniform(0.029, 0.17) + Z * g.uniform(0.289, 0.477)) * h
            s.rod(p, t, 0.0039, "down", 4)
            a = t - p
            for sign in (-1, 1):
                leaf(s, p + a * 0.101, p + a * 0.499 + v * 0.083 * sign, np.cross(Z, v), 0.009, "glaucous")
            for n in range(4):
                s.oval(t - a * (0.047 * n), [0.0118, 0.0112, 0.015], "lavender" if n else "lilac", n=5, b=3)
    elif kind == "leek":
        s.rod(p, p + Z * 0.179 * h, 0.025, "white", 8, 0.017)
        for j in range(8):
            v = axis(theta + 0.17 * j + (j % 2) * pi)
            t = np.linspace(0, 1, 7)[:, None]
            q = (
                p
                + v * (0.013 * t + g.uniform(0.064, 0.197) * t * t)
                + Z * (0.093 + 0.383 * h * t - 0.178 * (j % 3) * t**3)
            )
            w = np.cross(v, Z) * (0.022 - 0.016 * t**7)
            s.panel(np.stack([q - w, q + v * 0.008, q + w], 1), "glaucous" if j % 3 else "sage")
    else:
        t = p + (Z * 0.655 + axis(theta) * 0.084) * h
        s.rod(p, t, 0.008, "tuft", 5, 0.0038)
        for j in range(7):
            v = axis(theta + j * 2.4)
            n = np.cross(Z, v)
            o = p + (t - p) * (0.191 + j * 0.096)
            a = v * g.uniform(0.093, 0.175) + Z * 0.149
            s.rod(o, o + a, 0.0031, "green", 4)
            for k in range(4):
                q = o + a * (0.103 + 0.207 * k)
                leaf(s, q, q + a * 0.344 + n * 0.056 * (-1) ** k, v, 0.008, "tuft")
            end = t + v * 0.064 + Z * g.uniform(0.036, 0.054)
            s.rod(t, end, 0.0023, "tuft", 3)
            s.oval(end, [0.015, 0.015, 0.008], "umbel", n=5, b=3)
    s.piece("herbs")
