"""An 18 m textile in two pieces with independent sewn borders and frayed ends."""

from walls import *


def drape(tag, side, v):
    top = 18.26
    drop = 18.0
    u, d = np.meshgrid(np.linspace(0, 1, 66), np.linspace(0, drop, 139))
    curl = 0.119 * np.sin(1.056 * d) + 0.037 * np.cos(4.063 * d) + 0.024 * np.sin(9 * d)
    split = (
        0.209 + 0.988 * (d / drop) ** 0.63
        if v == 1
        else 0.374 + 1.322 * (d / drop) ** 0.879 + 0.052 * np.sin(d * 1.24 + side)
    )
    if v >= 3:
        split += (
            0.127 * np.sin(2 * d + 0.63 * side)
            + 0.057 * np.sin(7.87 * d + side)
            + side * 0.228 * np.sin(0.65 * d)
        )
    x = side * (split + (4.65 - split) * u) + curl * (1 - u) ** 2
    phase = 7.62 * pi * u + 0.322 * np.sin(0.19 * d + 5.13 * u) + side * 0.417
    y = 0.265 * np.sin(phase) + 0.051 * np.sin(2 * phase - 1.6) + 0.02 * np.cos(d + u)
    if v > 1:
        y += (
            0.053 * np.sin((u + 0.072) * pi * 14 + 0.807 * d)
            + 0.013 * np.cos(51 * u - 1.31 * d)
            + side * 0.049
        )
    z = top - d + 0.064 * np.sin(u * 19.7) * ((d / drop) ** 7)
    P = np.stack([x, y, z], axis=2)
    base = V([0.284, 0.041, 0.063] if v == 1 else [0.247, 0.027, 0.055])
    C = np.broadcast_to(base, P.shape).copy()
    if v > 1:
        # Staggered stepped lozenges, woven with four colours. No lettering.
        C[:, 3:6] = [0.054, 0.084, 0.179]
        C[:, -8:-3] = [0.053, 0.073, 0.169]
        stripe = np.abs(np.mod(u * 10, 1) - 0.5) + np.abs(np.mod(d * 1.6, 1) - 0.5)
        C[(stripe < 0.491) & (stripe > 0.369)] = [0.398, 0.061, 0.059]
        C[(d > 17.16) & (d < 17.89)] = [0.062, 0.098, 0.173]
        C[((d > 17.324) & (d < 17.569)) & ((np.arange(66) % 4) < 2)] = [
            0.684,
            0.46,
            0.11,
        ]
        C[(d > 0.246) & (d < 0.674)] = [0.066, 0.046, 0.141]
    hull(tag, "Wool", P, C.reshape(-1, 3))
    for i in [0, -1]:
        tube(tag, "Wool", P[i], 0.03, YARN if v > 1 else base, 7)
    tube(tag, "Wool", P[:, -1], 0.026, YARN)
    if v > 1:
        for j in (2, 6, 57, 63):
            tube(tag, "Wool", P[:, j], 0.013, YARN)
        for j in [6, -9, -5]:
            tube(tag, "Wool", P[j, :], 0.014, YARN)
        for j in range(126):
            p = P[j, 0]
            q = p + [-side * R(0.032, 0.191), R(-0.039, 0.031), -R(0.049, 0.367)]
            tube(
                tag,
                "Wool",
                [p, (p + q) * 0.5 + [-side * 0.053, 0, 0.018], q],
                R(0.003, 0.012),
                YARN if j % 7 == 1 else base,
                4,
            )
        if v >= 3:
            for j in [4, 12, 17, 36, 59, 77, 81, 104, 125, 132]:
                p = P[j, 0]
                for i in range(4):
                    path = p + V(
                        [
                            [0, 0, 0],
                            [-side * 0.132, 0.012 * i, -0.066],
                            [-side * 0.171, 0.013 * i, -0.114 - i * 0.04],
                            [-side * (0.194 + i * 0.029), 0.027 * i, -0.341 - 0.12 * i],
                        ]
                    )
                    tube(tag, "Wool", path, 0.0091, base if i % 2 else YARN, 5)
        for a, b in zip(P[-1, :-1], P[-1, 1:]):
            for j in range(3):
                p = a + (b - a) * j * 0.333
                pole(
                    tag,
                    "Wool",
                    p,
                    p + [R(-0.018, 0.018), 0.019, R(-0.142, -0.077)],
                    0.008,
                    CREAM if j % 3 == 0 else base,
                    5,
                )
    for p in P[0, ::3]:
        tube(tag, "Wool", [p, p + [0, 0, 0.096], [p[0], 0, top + 0.151]], 0.022, YARN)
    pivots[tag] = ([0, 0, top + 0.151], 0, 1)


def lamps(n, x, y, z, v):
    disk(n, [x, y, z], 0.323, 0.131, "Bronze", (0.452, 0.284, 0.116))
    lathe(
        n,
        "Bronze",
        [x, y, z],
        [
            (0.273, 0.131),
            (0.091, 0.254),
            (0.064, 0.47),
            (0.069, 1.37),
            (0.144, 1.464),
            (0.093, 1.603),
            (0.002, 1.606),
        ],
        (0.464, 0.264, 0.081),
        27,
        flute=0.033,
    )
    for h in [0.291, 0.676, 1.232, 1.444]:
        loop(n, [x, y, z + h], 0.15 if h == 1.444 else 0.089, 0.021, "Bronze", GOLD)
    for j in (-1, 0, 1):
        p = V([x + 0.395 * j, y, z + 1.609])
        if j:
            tube(
                n,
                "Bronze",
                [
                    [x, y, z + 0.848],
                    [x + 0.276 * j, y, z + 1.018],
                    [p[0], y, z + 1.312],
                    p,
                ],
                0.027,
                GOLD,
                11,
            )
        lathe(
            n,
            "Bronze",
            p,
            [
                (0.001, -0.021),
                (0.076, -0.018),
                (0.138, 0.048),
                (0.139, 0.067),
                (0.125, 0.063),
                (0.054, 0.01),
                (0.001, 0.002),
            ],
            GOLD,
        )
        pole(n, "Reed", p, p + [0.008, 0, 0.107], 0.009, DARK)
        lathe(
            n + "Flame",
            "WickLight",
            p,
            [(0.012, 0.078), (0.027, 0.111), (0.021, 0.141), (0.002, 0.214)],
            CREAM,
            9,
        )
        LAMPS.append(
            dict(
                part=n + "Flame",
                xyz=(p + [0.011, -0.015, 0.207]).tolist(),
                power=1.989 if j == 0 else 1.056,
            )
        )


def room(v):
    with group("Sanctuary"):
        pavement("Floor", -9.671, 9.671, -24.603, 8.756, 1.317)
        box("Back", [0, 8.299, 10.517], [19, 0.697, 21.034], "Lime", 0.193)
        for s in (-1, 1):
            box("Pier", [s * 7.121, 0.541, 9.6], [4.921, 1.377, 19.2], "Lime", 0.684)
            box(
                "Jamb",
                [s * 4.816, -0.237, 9.317],
                [0.38, 0.442, 18.634],
                "Bronze",
                (0.451, 0.243, 0.038),
                0.039,
            )
            for y in [-2.27, -9.521, -15.775]:
                shaft("Columns", s * 7.971, y, 19.1, 0.869, v)
            box(
                "Sides",
                [s * 9.371, -5.701, 9.606],
                [0.718, 28.04, 19.212],
                "Lime",
                0.622,
            )
            if v >= 2:
                for j in range(14):
                    y = -0.246
                    box(
                        "Panels",
                        [s * 6.196, y, 0.718 + 1.301 * j],
                        [2.1, 0.162, 1.269],
                        "Stucco",
                        0.587,
                    )
                for x in [5.196, 7.211]:
                    box(
                        "Band",
                        [s * x, -0.353, 9.07],
                        [0.142, 0.117, 18.14],
                        "Bronze",
                        0.672,
                    )
        box("Top", [0, 0.076, 18.989], [18.038, 1.209, 0.952], "Lime", 0.695)
        pole("Rod", "Bronze", [-5.081, 0, 18.411], [5.081, 0, 18.411], 0.099, GOLD, 20)
        box("Ceiling", [0, -6.113, 19.304], [19.0, 27.21, 0.408], "Timber", 0.532)
        for y in np.arange(-18.61, 7.201, 1.546):
            box("Rafters", [0, y, 18.994], [18.108, 0.29, 0.612], c=0.686)
        for i in (-1, 1):
            lamps("Lamp" + str(i), 5.913 * i, -2.486, 0.001, v)
    with group("Hanging"):
        drape("DrapeWest", -1, v)
        drape("DrapeEast", 1, v)
    person("Keeper", [5.514, -6.631, 0], 204, 1.671, IVORY, IVORY, CREAM, edition=v)
