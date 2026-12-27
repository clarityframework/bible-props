"""An encampment laid out around clearings with paths between entrances."""

import numpy as np
from mesh import V, rz, Z, smooth
from stone import SURF
from camp import shelter, fire, ties
from gear import cart, bag

SURF.update(
    {
        "weathered": ("4b3d34", 0.955, 0.736),
        "walnut": ("392c26", 0.932, 0.719),
        "darn": ("715440", 0.97, 0.563),
        "carbon": ("282120", 0.96, 0.74),
        "ashbed": ("73655a", 0.947, 0.57),
    }
)
SIZES = (0.756, 0.945, 1.146)


def overlaps(a, b):
    x, y, s, alpha = a
    u, v, r, beta = b
    if (x - u) ** 2 + (y - v) ** 2 > (6.12 * (s + r)) ** 2:
        return False
    for angle, w, q in ((alpha, s, r), (beta, r, s)):
        c, d = np.cos(angle), np.sin(angle)
        C, D = abs(np.cos(alpha - beta)), abs(np.sin(alpha - beta))
        if abs((x - u) * c + (y - v) * d) > 4.52 * w + q * (4.52 * C + 3.99 * D) + 0.23:
            return False
        if abs((x - u) * d - (y - v) * c) > 3.99 * w + q * (3.99 * C + 4.52 * D) + 0.23:
            return False
    return True


def layout(s):
    rnd = np.random.default_rng(s.seed + 614)
    # Reserve space for guylines, the approach to every door and the central corridor.
    tents = []
    for side in [-1.0, 1.0]:
        half = []
        for i in range(25):
            scale = SIZES[2 if i < 7 else 1 if i < 17 else 0]
            for attempt in range(11000):
                x = side * rnd.uniform(6.7, 54.27)
                y = rnd.uniform(-11.0, 60.2)
                theta = np.radians(rnd.uniform(-19.83, 19.83))
                if i == 0:
                    x, y, theta = side * 8.25, side * 2.68 - 3.1, -side * 0.156
                if i == 1:
                    x, y = side * 17.92, side * 3.75 + 20.0
                if abs(x) < 5.39 * scale + 1.875:
                    continue
                if (x + 11.97) ** 2 + (y + 12.4) ** 2 < (0.58 + 5.3 * scale) ** 2:
                    continue
                if (x - 16.7) ** 2 + (y + 12.2) ** 2 < (2.36 + 5.36 * scale) ** 2:
                    continue
                if any(overlaps((x, y, scale, theta), other) for other in half):
                    continue
                half.append((x, y, scale, theta))
                break
            else:
                raise ValueError("No free tent pitch")
        tents.extend(half)
    return tents


def footpaths(s, a, b):
    s.plan = layout(s)
    mask = np.zeros(a.shape)
    entr = []
    for x, y, scale, t in s.plan:
        p = [x + 3.631 * scale * np.sin(t), y - 3.631 * scale * np.cos(t)]
        entr.append(p)
        mask = np.maximum(mask, 1 - smooth(0.62, 2.62, np.hypot(a - p[0], b - p[1])))
    entr = V(entr)
    routes = set()
    for i, p in enumerate(entr):
        for j in np.argsort(np.linalg.norm(entr - p, axis=1))[1:4]:
            if abs(entr[j, 1] - p[1]) < 6.1 or abs(entr[j, 0] - p[0]) < 5.1:
                routes.add(tuple(sorted((i, int(j)))))
    # Several independent lanes cross the central track and break up around the fires.
    for row in (-7.91, 9.88, 28.16, 44.13):
        d = abs(b - row - 1.74 * np.sin(a * 0.257 + row * 0.141) - 0.214 * s.land.n(a, b, 0.82, 12))
        mask = np.maximum(mask, (1 - smooth(0.397, 1.548, d)) * (1 - smooth(37.0, 54.0, abs(a))))
    for index, (i, j) in enumerate(sorted(routes)):
        x, y = entr[i]
        u, v = entr[j] - entr[i]
        # Work only in the bounding rectangle of a path.
        cols = np.where((a[0] > min(x, x + u) - 2) & (a[0] < max(x, x + u) + 2))[0]
        rows = np.where((b[:, 0] > min(y, y + v) - 2) & (b[:, 0] < max(y, y + v) + 2))[0]
        if not len(cols) or not len(rows):
            continue
        crop = np.ix_(rows, cols)
        dx = a[crop] - x
        dy = b[crop] - y
        t = np.clip((dx * u + dy * v) / (u * u + v * v), 0, 1)
        f = np.sin(t * np.pi) * np.sin(t * 5 + index) * 0.731
        norm = np.hypot(u, v)
        dist = np.hypot(dx - t * u + f * v / norm, dy - t * v - f * u / norm)
        mask[crop] = np.maximum(mask[crop], 1 - smooth(0.28, 1.041, dist))
    return 1 - mask * (0.28 + 0.052 * s.land.n(a, b, 0.36, 10)) * smooth(1.61, 3.0, abs(a))


def pitch(s, i):
    label = "black-tent-" + str(i)
    s.node = label
    start = len(s.parts)
    shelter(s, np.zeros(3), False)
    roof = s.parts[start].p.reshape(13, 19, 3)
    for part in s.parts[start:]:
        if part.mat in ("night", "goat", "fleece"):
            if part.mat != "fleece":
                part.mat = ["night", "weathered", "walnut", "carbon"][i % 4]
            part.tint = (
                0.943
                + 0.112 * np.sin(0.53 * i)
                + 0.116 * np.sin(3.11 * part.p[:, 1] + 0.47 * i)
                + 0.065 * np.cos(1.33 * part.p[:, 0] + i * 0.12)
            )
    rng = np.random.default_rng(752 + i)
    patches = set()
    for j in range(1 + i % 4):
        while True:
            y = int(rng.integers(0, 6))
            x = int(rng.integers(1, 15))
            if all(y != r or abs(x - c) > 3 for c, r in patches):
                break
        patches.add((x, y))
        section = roof[2 * y : 2 * y + 3, x : x + int(rng.integers(3, 5))]
        s.panel(section + 0.012 * Z, "darn" if j % 2 == 0 else "walnut")
        for edge in (section[0], section[-1]):
            s.line(edge + 0.018 * Z, 0.006, "tow", 4)
    s.copies[label] = []


def stores(s):
    s.node = "ceramics"
    s.spin(
        V([0.0, 0.0, 0.0]),
        Z,
        [
            (0, 0),
            (0, 0.139),
            (0.072, 0.184),
            (0.387, 0.279),
            (0.543, 0.239),
            (0.64, 0.102),
            (0.737, 0.107),
            (0.759, 0.13),
            (0.775, 0.121),
            (0.775, 0.093),
            (0.706, 0.083),
            (0.582, 0.089),
            (0.534, 0),
        ],
        "tile",
        15,
    )
    s.ring([0.0, 0.0, 0.72], Z, 0.11, 0.011, "straw", 19, 6)
    for sign in [-1, 1]:
        s.line(
            [
                [sign * 0.104, 0, 0.656],
                [sign * 0.183, 0, 0.681],
                [sign * 0.226, 0, 0.639],
                [sign * 0.237, 0, 0.532],
            ],
            0.018,
            "tile",
        )
    s.copies[s.node] = []
    for color in ["flax", "linen", "hide"]:
        s.node = "packs-" + color
        bag(s, np.zeros(3), 0.274, color, False)
        s.copies[s.node] = []


def many(s):
    rng = np.random.default_rng(s.seed + 82)
    s.ages = []
    for i in range(12):
        pitch(s, i)
    stores(s)
    for i, (x, y, scale, t) in enumerate(s.plan):
        c = V([x, y, 0.0])
        which = (i * 5 + i // 12) % 12
        s.copies["black-tent-" + str(which)].append((c, t, scale))
        s.tents.append(c)
        s.ages.append([i + 1, x, y, scale, np.degrees(t), which, 1 + which % 4])
        R = rz(t)

        def f(a, b):
            return c + R @ V([a * scale, b * scale, 0])

        for j in range(int(rng.integers(1, 4))):
            name = "packs-" + rng.choice(["linen", "flax", "hide"])
            s.copies[name].append(
                (f(-2.4 + j * 0.743, -2.63), rng.random() * 3, scale * rng.uniform(0.741, 1.011))
            )
        for j in range(int(rng.integers(1, 3))):
            s.copies["ceramics"].append(
                (f(1.267 + 0.742 * j, -2.831), t + rng.random(), scale * rng.uniform(0.724, 1.072))
            )
        if i in (0, 3, 8, 13, 21, 25, 30, 35, 37, 47):
            fire(s, f(0.514, -3.903), False)
        elif i % 3 == 1:
            s.node = "extinguished"
            p = f(-0.66, -3.748)
            s.bulb(p, [0.65, 0.571, 0.039], "ashbed", n=12)
            for a in np.arange(0, 6, 0.614):
                s.bulb(
                    p + V([0.57 * np.cos(a), 0.51 * np.sin(a), 0.035]),
                    [0.124, 0.103, 0.083],
                    "slate",
                    n=7,
                )
            for k in range(4):
                d = rz(k * 1.63)[:, 0]
                s.rod(p + d * 0.378 + 0.076 * Z, p - d * 0.161 + Z * 0.11, 0.057, "burnt", 8)
    ties(s, V([16.7, -12.2, 0.0]))
    s.node = "loaded"
    cart(s, V([-11.97, -12.4, 0.0]), False)
