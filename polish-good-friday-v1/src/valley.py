"""Distant quarry profile, city terraces and a path to a cut stone entrance."""

from walls import *


def plain():
    box(
        "Earth",
        [0, 0, -0.294],
        [193, 194, 0.588],
        "Road",
        (0.514, 0.391, 0.307),
        0.005,
        wear=0,
    )


def scrub(n, x, y, z, w):
    for j in range(9):
        a = 2.39996 * j
        d = V([cos(a), sin(a), 0])
        p = V([x, y, z - 0.015])
        q = p + d * w * R(0.33, 0.88) + [0, 0, w * R(0.476, 1.214)]
        pole(n, "Reed", p, q, w * 0.032, 0.442, 4, 0.004)
        for k in range(6):
            r = p + (q - p) * (k + 1) / 6
            leaf = d * w * 0.234 + V([-sin(a), cos(a), 0.633]) * w * 0.29 * (-1) ** k
            b = V([-sin(a), cos(a), 0.665]) * w * 0.061
            add(
                n,
                "Leaf",
                [r, r + b + 0.47 * leaf, r + leaf, r - b + 0.38 * leaf],
                [[0, 1, 2], [0, 2, 3]],
                [[0, 0], [0, 0.027], [0.17, 0.028], [0.105, 0.001]],
                V([0.251, 0.266, 0.067]) * R(0.384, 1.417),
            )


def orchard(n, x, y, h, v=1):
    lathe(
        n,
        "Timber",
        [x, y, -0.04],
        [(0.251, 0), (0.187, h * 0.361), (0.11, h * 0.576)],
        0.36,
        9,
        rough=0.19,
    )
    for j in range(10):
        a = j * 2.399
        d = V([cos(a), sin(a), 0])
        p = V([x, y, 0]) + d * h * R(0.153, 0.496) + [0, 0, h * R(0.61, 0.954)]
        pole(n, "Timber", [x, y, h * 0.33], p, 0.066, 0.483, 8, 0.023)
        for _ in range(6):
            q = p + R(-0.115, 0.115, 3) * h
            pole(n, "Timber", p, q, 0.023, 0.418, 5, 0.005)
            if v >= 3:
                for l in range(7):
                    r = q + R(-0.285, 0.285, 3)
                    pole(n, "Timber", q, r, 0.017, 0.366, 5, 0.004)
                    lathe(
                        n,
                        "Leaf",
                        r,
                        [
                            (0.011, -0.159),
                            (0.146, -0.099),
                            (0.197, 0.013),
                            (0.162, 0.097),
                            (0.012, 0.159),
                        ],
                        V([0.212, 0.277, 0.094]) * R(0.411, 1.392),
                        7,
                        a,
                        0.388,
                        stretch=(h * 0.371, h * 0.247),
                    )
                continue
            lathe(
                n,
                "Leaf",
                q,
                [
                    (0.047, -0.256),
                    (0.326, -0.213),
                    (0.416, 0.013),
                    (0.293, 0.183),
                    (0.031, 0.271),
                ],
                V([0.198, 0.258, 0.069]) * R(0.413, 0.964),
                8,
                a,
                0.273,
                stretch=(h * 0.394, h * 0.318),
            )


def city(v):
    # Distant district, sampled on a 4.43 to 9.1 m plot module.
    with group("Terraces"):
        for layer in range(3):
            y = 28 + layer * 18
            a, x = np.meshgrid(np.linspace(0, 1, 13), np.linspace(-83, 83, 125))
            z = (
                1.141
                + 1.317 * layer
                + 1.658 * np.cos(x * 0.105 + layer)
                + 1.126 * np.sin(1.53 + 2.68 * layer + x * 0.217)
                + R(-0.827, 0.827, x.shape)
            )
            z *= 1 + 0.93 * layer if v == 1 else 0.753 + 0.093 * layer
            z = np.maximum(0, z) * (np.sin(pi * a) ** 0.58)
            z[:, 0] = z[:, -1] = -0.12
            hull(
                "Terrace" + str(layer),
                "Crag",
                np.stack([x, y + 0.18 * x + 18 * a, z], 2),
                (0.417, 0.396, 0.351),
            )
        if v >= 2:
            for j in range(12):
                x = -46 + 8.113 * j
                z = 2.241 + 0.484 * sin(x * 0.233)
                box("CityWall", [x, 33.4, z * 0.49], [8.211, 1.413, z], "Lime", 0.618)
                box(
                    "WatchTower",
                    [x - 3.606, 32.416, z * 0.64],
                    [2.619, 3.081, z * 1.29],
                    "Lime",
                    0.612,
                )
            for i in range(72):
                x = R(-57, 54)
                y = R(38, 69)
                z = R(2.665, 5.191)
                box(
                    "Roofs",
                    [x, y, z * 0.489],
                    [R(4.43, 9.103), R(4.46, 7.527), z],
                    "Lime",
                    R(0.491, 0.893),
                )
            if v >= 3:
                box(
                    "Enclosure",
                    [-19.391, 44, 3.033],
                    [19.38, 11.423, 6.14],
                    "Lime",
                    0.761,
                )
                for x in np.linspace(-28, -11, 17):
                    box(
                        "Porch", [x, 38.512, 6.438], [0.581, 0.66, 1.493], "Lime", 0.671
                    )
                box(
                    "Coping",
                    [-19.562, 38.316, 7.35],
                    [18.41, 1.415, 0.386],
                    "Lime",
                    0.771,
                )
                box(
                    "Temple",
                    [-20.824, 42.134, 5.677],
                    [8.31, 7.311, 11.471],
                    "Lime",
                    0.891,
                )
                box(
                    "Cornice",
                    [-20.824, 42.134, 11.467],
                    [8.739, 7.594, 0.719],
                    "Lime",
                    0.791,
                )
                box(
                    "Portal",
                    [-20.824, 38.282, 8.893],
                    [2.671, 0.566, 4.947],
                    "Timber",
                    0.418,
                )
            else:
                for i in range(4):
                    box(
                        "Sanctuary",
                        [-18.122, 41.731, 4.615 + 1.103 * i],
                        [11 - 1.114 * i, 8.86 - 0.868 * i, 9.307 + 2.206 * i],
                        "Lime",
                        0.89,
                    )
        else:
            for j in range(14):
                box(
                    "Village",
                    [j * 5.36 - 37, 42, R(1.022, 1.55)],
                    [5.2, 4.653, 3.11],
                    "Lime",
                    0.719,
                )


def outcrop(n, x, y, z, r, h, a=0):
    lathe(
        n,
        "Crag",
        [x, y, z],
        V(
            [
                [0.829, -0.207],
                [1, 0.233],
                [0.921, 0.541],
                [0.675, 0.851],
                [0.327, 0.952],
                [0.001, 1],
            ]
        )
        * [r, h],
        R(0.442, 0.817),
        9,
        a,
        0.235,
        stretch=(1, 0.821),
    )


def crest(v, empty=False):
    with group("Ridge"):
        plain()
        # Worn ledges converge to a weathered, flat limestone shelf.
        a, t = np.meshgrid(np.linspace(0, tau, 104), np.linspace(0, 1, 29))
        r = (
            4.16
            + (1 - t) * 8.08
            + 0.526 * np.sin(3 * a + 0.716 * t)
            + 0.423 * np.sin(a * 7)
            + 0.04 * np.sin(a * 19)
        )
        r += 0.262 * np.sin(t * 19.9 + 3 * a) + R(-0.181, 0.188, t.shape)
        z = (
            -0.18
            + 3.68 * t
            + 0.258 * np.sin(pi * t) * np.cos(7 * a - 1.57 * t)
            + R(-0.067, 0.079, t.shape) * np.sin(pi * t)
        )
        P = np.stack([1.151 * r * np.cos(a), 2.022 + 0.82 * r * np.sin(a), z], 2)
        P[:, -1] = P[:, 0]
        hull("RockShelf", "Crag", P, (0.586, 0.481, 0.359))
        rim = P[-1, :-1]
        k = len(rim)
        cap = np.vstack([rim, [0, 2.022, 3.5]])
        add(
            "Crest",
            "Road",
            cap,
            [[k, j, (j + 1) % k] for j in range(k)],
            cap[:, :2],
            (0.429, 0.342, 0.249),
        )
        for j in range(57 if v > 1 else 11):
            t = R(0.09, 0.986)
            a = R(3.122, 6.426)
            r = 3.908 + (1 - t) * 8.081
            x = 1.154 * r * cos(a)
            y = 2.021 + 0.821 * r * sin(a)
            q = R(0.412, 1.271)
            # Contact with a stepped bed, never suspended stones.
            outcrop("Ledges", x, y, 0, q, 3.365 * t + R(0.04, 0.289), a)
        for x, h in [(-2.847, 3.384), (-0.307, 3.949), (2.522, 3.486)]:
            box(
                "DarkTimber",
                [x, 2.132, 3.462 + 0.5 * h],
                [0.151, 0.181, h + 0.079],
                c=0.071,
                b=0.012,
            )
            box(
                "DarkTimber",
                [x, 2.028, 3.526 + h * 0.77],
                [1.746, 0.102, 0.141],
                c=0.067,
            )
        if v >= 3:
            for j in (-1, 1):
                q = V([x, 2.079, 3.526 + h * 0.77])
                tube(
                    "Lashing",
                    "Reed",
                    q
                    + V(
                        [
                            [-0.112, -0.115, j * 0.11],
                            [0.104, -0.119, -j * 0.098],
                            [0.107, 0.138, -j * 0.098],
                            [-0.103, 0.148, j * 0.11],
                            [-0.112, -0.115, j * 0.11],
                        ]
                    ),
                    0.023,
                    0.11,
                    6,
                )
        for j in range(67):
            x = R(-12, 13)
            y = R(-16, -9)
            if -5.8 < x < -2 and -13 < y < -9:
                continue
            w = R(0.042, 0.493)
            outcrop("Talus", x, y, 0, w, w * 0.559)
        if v > 1:
            for j in range(41):
                x = R(-12, 12)
                y = R(-14, -7.6)
                if abs(x + 4) < 1.81:
                    continue
                scrub("Thorn", x, y, 0, R(0.109, 0.557))
            orchard("Olive", -9.061, -8.451, 3.675, v)
            orchard("Olive", 9.284, -4.633, 3.927, v)
        if v >= 3:
            for j in range(83):
                x = R(-8.8, 8.8)
                y = R(-6.16, -1.537)
                q = 1 - np.hypot(x / 1.151, (y - 2.022) / 0.82) / 12.131
                outcrop(
                    "Detached",
                    x,
                    y,
                    0,
                    R(0.27, 0.76),
                    max(0.294, min(3.566, 5.287 * q + R(-0.191, 0.52))),
                )
            for j in range(38):
                x = R(-8.531, 8.531)
                scrub("Sage", x, -9.0 + R(-0.261, 0.646), 0, R(0.297, 0.816))
    city(v)
    if not empty:
        person(
            "Witness",
            [-4.63, -10.683, 0],
            168,
            1.674,
            IVORY,
            AZURE,
            IVORY,
            wind=True,
            edition=v,
        )
        person(
            "Companion",
            [-3.679, -10.257, 0],
            201,
            1.571,
            YARN,
            (0.166, 0.046, 0.03),
            DARK,
            edition=v,
        )


def carry(v):
    with group("Valley"):
        plain()
        for i in range(61):
            x = R(-11, 12)
            y = R(-4, 6)
            if -1.399 < y < 1.47 or (x > 2.2 and y > -3):
                continue
            w = R(0.057, 0.733)
            outcrop("Stone", x, y, 0, w, w * 0.591)
        for i in range(16):
            x = R(-12, 12)
            y = R(-3.2, 4.8)
            if -1.439 < y < 1.47 or (x > 2 and y > -3):
                continue
            scrub("Thorn", x, y, 0, R(0.096, 0.371))
        if v > 1:
            orchard("Olive", -4.821, 1.821, 3.712, v)
            orchard("Olive", -6.176, 4.668, 4.919, v)
    city(v)
    with group("Tomb", [4.21 if v >= 3 else 3.576, 1.583, 0], -18):
        for j in (-1, 1):
            box(
                "Jamb",
                [j * 1.153, 0, 1.216],
                [1.381, 1.207, 2.432],
                "Lime",
                0.693,
                0.143,
                wear=0.636,
            )
        box(
            "Lintel",
            [0, 0, 1.941],
            [1.041, 1.231, 0.961],
            "Lime",
            0.572,
            0.084,
            wear=0.543,
        )
        box("Chamber", [0, 1.348, 0.871], [1.66, 1.242, 1.742], "Crag", 0.032)
        if v > 1:
            for i in range(13):
                x = R(1.615, 4.1)
                h = R(1.453, 3.642)
                outcrop("Quarry", x, 0.836, 0, 1.077, h)
            diskrot = frame([0, 1, 0])
            lathe(
                "StoneDisc",
                "Lime",
                [1.189, -0.912, 0.893],
                [
                    (0.001, 0),
                    (0.838, 0),
                    (0.89, 0.037),
                    (0.894, 0.263),
                    (0.848, 0.303),
                    (0.001, 0.303),
                ],
                0.774,
                44,
                diskrot,
            )
    for j, x in enumerate([-1.169, 1.169]):
        # Adjacent grips follow a common pair of rails.
        person(
            "Bearer" + str(j),
            [x, 0, 0],
            90,
            1.70,
            YARN if j else IVORY,
            None,
            head=IVORY if j else None,
            stride=0.14 if j else -0.142,
            bear=True,
            edition=v,
        )
    with group("Bier"):
        for sign in (-1, 1):
            if v < 2:
                pole(
                    "Rail",
                    "Timber",
                    [-1.53, sign * 0.274, 0.781],
                    [1.53, sign * 0.274, 0.781],
                    0.023,
                    0.476,
                    12,
                )
            else:
                lathe(
                    "Rail",
                    "Timber",
                    [-1.53, sign * 0.34, 0.775],
                    [
                        (0.0000001, 0),
                        (0.0177, 0),
                        (0.02, 0.004),
                        (0.02, 3.056),
                        (0.0177, 3.06),
                        (0.0000001, 3.06),
                    ],
                    0.664,
                    18,
                    frame([1, 0, 0]),
                )
        for j in range(10):
            box(
                "Reeds",
                [(j - 4.5) * 0.18, 0, 0.799 if v == 1 else 0.8],
                [0.166, 0.627 if v == 1 else 0.725, 0.041],
                "Timber",
                0.552,
                0.008,
            )
        t, a = np.meshgrid(np.linspace(-1, 1, 67), np.linspace(0, tau, 34))
        w = np.interp(
            t,
            [-1, -0.94, -0.82, -0.66, -0.487, -0.33, 0, 0.6, 0.89, 1],
            [0.001, 0.137, 0.164, 0.127, 0.264, 0.268, 0.215, 0.162, 0.123, 0.001],
        )
        h = (0.913 if v == 1 else 0.977) + 0.055 * np.exp(-(((t + 0.79) / 0.171) ** 2))
        if v >= 3:
            h = 0.806 + 0.524 * w + 0.013 * np.exp(-(((t + 0.79) / 0.171) ** 2))
        r = w * (1 + 0.044 * np.sin(31 * t - 1.81 * a) + 0.012 * np.sin(73 * t + 7 * a))
        P = np.stack(
            [
                t * 0.93,
                r * np.cos(a),
                np.maximum(
                    (0.8268 + 0.36 * (r * np.cos(a)) ** 2) if v >= 3 else 0.821,
                    h + 0.612 * r * np.sin(a),
                )
                if v > 1
                else h + 0.612 * r * np.sin(a),
            ],
            2,
        )
        hull("Linen", "Wool", P[::-1] if v >= 3 else P, IVORY)
        for j in [9, 15, 23, 39, 53, 60]:
            cord = P[:, j].copy()
            if v >= 3:
                cord[:, 2] = np.maximum(cord[:, 2], 0.8337 + 0.185 * cord[:, 1] ** 2)
                cord[:, 2] += 0.8335 - cord[:, 2].min()
            tube("Linen", "Wool", cord, 0.013, CREAM, 6)
    if v > 1:
        person(
            "Follower",
            [-2.693, 0.652, 0],
            95,
            1.568,
            DYE,
            DARK,
            CREAM,
            0.162,
            edition=v,
        )
