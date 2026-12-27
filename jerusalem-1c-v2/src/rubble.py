"""Bonded rubble panels. A worn plaster edge reveals individual hand stones."""

from forms import *


def panel(s, number, n):
    rng = np.random.default_rng(7100 + number)
    label = "Rubble%02d-%d" % (number, n)
    # Panel X is across the wall, Y points inside, local Z up.
    rows = 14
    stones = []
    for j in range(rows):
        x = lin(0, 1, n)
        x[1:-1] += rng.uniform(-0.0068, 0.0068, n - 1) + 0.009 * (-1) ** j
        for l, r in zip(x, x[1:]):
            y = (j + 0.5) / rows
            a = (l + r) / 2
            # Patches of ochre mud have a different size on each wall.
            t = (
                0.35 * sin(7 * a + number * 0.93)
                + 0.26 * sin(13 * y - 6 * a)
                + 0.34 * cos(number * 2.21 + 7 * y)
                + 0.18 * rng.normal()
            )
            if t > (0.41 if number % 4 else -0.06) and j >= 2:
                continue
            stones.append((a, y, r - l - 0.0036, 1 / rows - 0.00256))
    x, y, w, h = V(stones).T
    m = len(x)
    offset = V([[-1, -1], [1, -1], [1, 1], [-1, 1]])[None, :, :]
    half = np.stack((w, h), axis=-1)[:, None, :] * 0.5
    raw = offset * half + rng.uniform(-0.00126, 0.00126, (m, 4, 2))
    lip = raw * rng.uniform(0.694, 0.91, (m, 4, 2))
    uv = V([x, y]).T[:, None, :] + np.concatenate([raw, lip], axis=1)
    depth = np.concatenate(
        [np.full((m, 4), 0.0085), -rng.uniform(0.014, 0.032, (m, 1)) - rng.uniform(-0.007, 0.007, (m, 4))],
        axis=1,
    )
    p = xyz(uv[:, :, 0], depth, uv[:, :, 1])
    normal = unit(
        xyz(
            np.concatenate([raw[:, :, 0] * 14, lip[:, :, 0] * 3.03], axis=1),
            -np.ones_like(depth),
            np.concatenate([raw[:, :, 1] * 25, lip[:, :, 1] * 4.4], axis=1),
        )
    )
    c = (
        V([0.947, 0.932, 0.898])
        * rng.uniform(0.664, 1.137, (m, 1, 1))
        * np.r_[np.full(4, 0.723), np.ones(4)][None, :, None]
    )
    c = c * rng.uniform(0.935, 1.05, (m, 8, 1))
    index = [[4, 5, 6], [4, 6, 7]]
    for i in range(4):
        k = (i + 1) % 4
        index.extend([[i, k, k + 4], [i, k + 4, i + 4]])
    f = (np.arange(m)[:, None, None] * 8 + V(index)[None, :, :]).reshape(-1, 3)
    s.add(label, CUT, (np.concatenate([p, normal, uv * 1.169, c], axis=2).reshape(-1, 11), f))


def wall(s, start, dx, w, h):
    n = round(w / 3.62)
    for i in range(n):
        nstone = int(np.clip(round(w / n / 0.36), 6, 12))
        tag = (s.section * 7 + s.section // 9) % 12
        # Match reference stone pitch by adjusting the number of columns
        # in panels for shorter attic walls.
        if not hasattr(s, "stone_names"):
            s.stone_names = set()
        key = (tag, nstone)
        if key not in s.stone_names:
            panel(s, tag, nstone)
            s.stone_names.add(key)
        label = "Rubble%02d-%d" % key
        s.at(label, start + dx * i * w / n, atan2(dx[1], dx[0]), [w / n, 1, h])
        s.section += 1


def dwelling(s, label, p, w, d, h, shade, stair):
    x, y, z = p
    clay = V([0.443, 0.327, 0.204]) * (0.74 + 0.17 * shade + 0.071 * sin(x + y))
    # Side door leaves meet the slope. A narrow plinth is bonded beneath
    # the courses. Behind the stones the continuous core is earthen plaster.
    foot = 0.035 if label == "Attic" else 0.489
    s.brick(label, [x, y, z + h / 2 - 1.25], [w, d, h + 2.5], clay)
    for a, b in [(X, w), (Y, d), (-X, w), (-Y, d)]:
        along = np.cross(Z, a)
        start = V([x, y, z - foot]) - a * b / 2 - along * (w if a[1] else d) / 2
        wall(s, start, a, b, h + foot)
    s.brick("Roof joists", [x, y, z + h + 0.049], [w + 0.16, d + 0.227, 0.162], cedar * 0.78, WOOD)
    s.brick(
        "Earthen cap",
        [x, y, z + h + 0.163],
        [w + 0.201, d + 0.281, 0.20],
        V([0.666, 0.534, 0.377]) * (0.87 + 0.105 * shade),
    )
    for sign in [-1, 1]:
        t = d - 1.93 if stair and sign > 0 else d
        s.brick(
            "Roof curb",
            [x + sign * (w - 0.20) * 0.5, y - (d - t) / 2, z + h + 0.436],
            [0.207, t, 0.422],
            clay * 1.149,
        )
        s.brick(
            "Roof curb",
            [x, y + sign * (d - 0.196) * 0.5, z + h + 0.45],
            [w - 0.431, 0.199, 0.392],
            clay * 1.281,
        )
        for j in (-1, 1):
            yy = y + j * d * 0.317
            s.brick(
                "Lane opening",
                [x + sign * (w * 0.5 + 0.035), yy, z + h - 0.948],
                [0.066, 0.466, 0.589],
                void,
            )
            s.brick(
                "Lane cill",
                [x + sign * (w * 0.5 + 0.051), yy, z + h - 1.273],
                [0.203, 0.638, 0.103],
                stone,
                LEDGE,
            )
            for dy in (-1, 0, 1):
                s.brick(
                    "Lattice",
                    [x + sign * (w * 0.5 + 0.071), yy + dy * 0.124, z + h - 0.948],
                    [0.043, 0.026, 0.613],
                    cedar * 0.66,
                    WOOD,
                )
    end = y - d / 2
    door = min(w * 0.241, 1.34)
    s.portal("Timber gate", x, end - 0.066, z, door, min(2.07, h * 0.681), -1)
    for sign in (-1, 1):
        shift = max(door / 2 + 0.94, w * 0.321)
        if shift + 0.38 > w / 2:
            continue
        s.brick("Vent", [x + sign * shift, end - 0.035, z + h - 0.797], [0.528, 0.089, 0.643], void)
        s.brick("Cill", [x + sign * shift, end - 0.056, z + h - 1.168], [0.672, 0.221, 0.113], stone, LEDGE)
    for i in range(round(w / 0.761)):
        s.bar(
            "Beam ends",
            [x - w * 0.439 + i * w * 0.878 / (round(w / 0.761) - 1), end + 0.141, z + h - 0.012],
            [x - w * 0.439 + i * w * 0.878 / (round(w / 0.761) - 1), end - 0.311, z + h - 0.012],
            0.066,
            cedar * 0.811,
            WOOD,
        )
