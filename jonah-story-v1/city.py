"""A conjectural late eighth-century Assyrian gateway, roadway and an enclosed court."""

import numpy as np

from carving import guards, rosette, tablet
from mesh import Form
from works import (
    A,
    add,
    basalt,
    box,
    cedar,
    chalk,
    clay,
    earth,
    grid,
    scene,
    shot,
    wall,
)


def gateway(g, q, st, rng):
    u = rng.uniform
    plaster = Form("lime")
    brick = Form("brick")
    arch = Form("stone")

    def ashlar(f, p, c):
        for a, b, d, e in [
            (0, 1, 2, 3),
            (4, 7, 6, 5),
            (0, 4, 5, 1),
            (1, 5, 6, 2),
            (2, 6, 7, 3),
            (3, 7, 4, 0),
        ]:
            f.add(A(p)[[a, b, d, e]], [[0, 1, 2], [0, 2, 3]], c)

    for i in range(37):
        t = (i + 0.017) * np.pi / 37
        end = t + 0.968 * np.pi / 37

        def sector(k, w, y):
            return [w * np.cos(k), y, 4.271 + w * np.sin(k)]

        ashlar(
            arch,
            [
                sector(a, r, b)
                for b in [0.036, 6.917]
                for a, r in [(t, 2.601), (t, 3.277), (end, 3.277), (end, 2.601)]
            ],
            chalk * u(0.769, 1),
        )
        v = [sector(t, 3.28, 0.1), sector(end + 0.034 * np.pi / 37, 3.28, 0.1)]
        ashlar(
            plaster,
            [
                [x, y, h]
                for y in [0.103, 6.889]
                for x, h in [
                    (v[0][0], v[0][2]),
                    (v[1][0], v[1][2]),
                    (v[1][0], 8.92),
                    (v[0][0], 8.92),
                ]
            ],
            chalk * 0.872,
        )
    box(st, [0, 3.516, 9.341], [7.145, 6.956, 0.859], chalk, 0.039)
    box(st, [0, 3.5, 9.82], [7.142, 7.31, 0.174], earth, 0.025)
    for j in range(9):
        box(st, [(j - 4) * 0.811, 0.419, 10.259], [0.502, 0.739, 0.819], chalk, 0.029)
    for j in (-1, 1):
        box(st, [j * 2.94, 3.458, 2.135], [0.674, 6.854, 4.27], chalk * 0.83, 0.024)
        for k in range(7):
            box(
                q,
                [j * 2.502, 0.482 + k * 0.994, 1.262],
                [0.172, 0.979, 2.524],
                chalk * u(0.782, 0.991),
                0.023,
            )
        # Twin projecting towers and recessed stone shoe.
        x = j * 5.708
        box(st, [x, 2.758, 6.21], [4.871, 9.289, 12.42], earth * 0.866, 0.044)
        box(st, [x, -2.128, 4.087], [4.682, 0.621, 0.709], chalk * 0.89, 0.032)
        box(q, [x, -2.237, 3.811], [4.853, 0.642, 0.179], earth, 0.016)
        box(q, [x, -2.237, 4.372], [4.853, 0.777, 0.161], earth, 0.016)
        for k in range(9):
            box(
                st,
                [j * (3.477 + k * 0.512), -2.012, 8.36],
                [0.469, 0.517, 7.837],
                chalk * u(0.836, 0.952),
                0.026,
            )
        for k in range(5):
            box(
                q,
                [x + (k - 2) * 0.965, -2.119, 1.866],
                [0.954, 0.576, 3.734],
                chalk * u(0.676, 0.9),
                0.045,
            )
        box(q, [x, -2.319, 0.238], [4.98, 0.682, 0.476], basalt * 1.53, 0.031)
        for k in range(3):
            box(
                st,
                [x, -1.983, 11.859 + 0.268 * k],
                [5 + 0.16 * k, 0.932 + 0.096 * k, 0.25],
                earth if k == 1 else chalk,
                0.024,
            )
        for k in range(7):
            for a in range(3):
                box(
                    st,
                    [x + 0.749 * (k - 3), -1.86, 12.596 + 0.265 * a],
                    [0.667 - 0.149 * a, 1.31, 0.268],
                    chalk,
                    0.034,
                )
        for i in range(6):
            y = i * 0.996 - 1.485
            box(q, [j * 3.186, y, 1.378], [0.123, 0.972, 2.747], chalk * 0.81, 0.036)
        for k in range(22):
            for b in [-1, 1]:
                z = 3.798 + k * 0.322
                c = 0.342 + u(-0.045, 0.043)
                box(
                    st,
                    [x + b * 2.31, -2.214, z],
                    [c, 0.499, 0.307],
                    earth * u(0.866, 1.127),
                    0.017,
                )
        # Mud brick revealed beyond the limewashed portal.
        box(st, [j * 15.4, 2.162, 4.564], [14.511, 4.226, 9.129], earth * 0.657, 0.042)
        for k in range(34):
            for i in range(15):
                xx = 8.52 + 0.796 * i + 0.398 * (k % 2)
                z = 0.135 + 0.268 * k
                # staggered courses, individually varied tint
                h = 0.252
                x1 = j * xx - 0.391
                x2 = j * xx + 0.391
                y = u(-0.068, -0.031)
                ashlar(
                    brick,
                    [
                        [a, b, d]
                        for b in [y, 0.063]
                        for a, d in [
                            (x1, z - h / 2),
                            (x2, z - h / 2),
                            (x2, z + h / 2),
                            (x1, z + h / 2),
                        ]
                    ],
                    earth * u(0.714, 1.101),
                )
        for i in range(15):
            box(
                st,
                [j * (8.672 + i * 0.981), 0.325, 9.516],
                [0.571, 0.792, 0.811],
                earth,
                0.036,
            )
        for i in [10.541, 14.097, 17.719, 21.272]:
            box(st, [j * i, 0.153, 4.007], [0.767, 0.958, 8.021], earth, 0.044)
        for i in range(14):
            box(
                q,
                [j * (8.612 + 1.012 * i), -0.261, 0.819],
                [1.002, 0.431, 1.638],
                chalk * u(0.507, 0.866),
                0.031,
            )
    add(g, "Deep-arch", arch)
    add(g, "Spandrel", plaster)
    add(g, "Earth-brick", brick)
    for j in (-1, 1):
        box(q, [j * 5.708, -2.398, 2.0585], [3.116, 0.062, 3.148], chalk * 0.695, 0.009)
    guards(g, [-5.708, 5.708], -2.43, 0.49)


def court(g, q, st, wood, rng):
    x0 = 1.441
    for j in [-1, 1]:
        box(st, [j * 7.07, 18.141, 3.702], [1.156, 17.272, 7.404], earth, 0.038)
        box(st, [j * 5.808, 16.125, 3.108], [1.149, 1.12, 6.216], chalk, 0.048)
        for z in [0.201, 5.648]:
            box(q, [j * 5.808, 16.125, z], [1.432, 1.432, 0.367], earth, 0.037)
    box(st, [0.07, 23.625, 4.35], [14.031, 0.845, 8.7], chalk * 0.87, 0.041)
    for j in range(-5, 6):
        box(
            q,
            [j * 1.27, 23.105, 1.165],
            [1.256, 0.209, 2.321],
            chalk * rng.uniform(0.648, 0.838),
            0.017,
        )
        box(q, [j * 1.27, 23.114, 2.423], [1.267, 0.287, 0.161], earth, 0.009)
    # Recess the sign panel into a limestone backing.
    box(q, [x0, 22.961, 2.911], [1.482, 0.247, 0.742], basalt * 1.7, 0.033)
    tablet(g, x0, 22.805, 2.911)
    for j in (-1, 1):
        for i in range(3):
            box(
                st,
                [j * 4.371 + (i - 1) * 0.487, 22.894, 4.116],
                [0.449, 0.51, 8.232],
                earth,
                0.033,
            )
    box(st, [0, 22.456, 6.412], [14.08, 1.855, 0.279], cedar, 0.04)
    # A low stone platform, empty seat and textile hanging to one side.
    for j in range(3):
        box(
            q,
            [x0, 21.88 + j * 0.166, 0.085 + j * 0.173],
            [3.186 - 0.274 * j, 2.151 - 0.32 * j, 0.171],
            chalk * (0.702 + 0.112 * j),
            0.027,
        )
    z = 0.516
    y0 = 22.138
    metal = Form("bronze", 0.381)
    metal.mat.metal = 0.589
    for a in (-1, 1):
        for b in (-1, 1):
            x = x0 + a * 0.473
            y = y0 + b * 0.361
            box(wood, [x, y, z + 0.398], [0.102, 0.107, 0.797], cedar, 0.019)
            for h in [0.064, 0.376, 0.661]:
                metal.rod(
                    [x, y, z + h],
                    [x, y, z + h + 0.041],
                    0.085,
                    [0.657, 0.403, 0.096],
                    15,
                )
        box(wood, [x0 + 0.472 * a, y0, z + 0.781], [0.124, 0.924, 0.091], cedar, 0.025)
    box(wood, [x0, y0, z + 0.424], [1.094, 0.888, 0.146], cedar, 0.027)
    box(wood, [x0, y0 + 0.379, z + 1.083], [1.042, 0.111, 1.354], cedar * 0.941, 0.037)
    box(wood, [x0, y0 + 0.379, z + 1.792], [1.251, 0.168, 0.125], earth, 0.025)
    for j in (-1, 1):
        box(
            wood,
            [x0 + 0.47 * j, y0 + 0.371, z + 1.179],
            [0.102, 0.174, 1.334],
            cedar,
            0.019,
        )
    for j in range(-1, 2):
        rosette(
            metal, x0 + j * 0.312, y0 + 0.317, z + 1.534, 0.117, [0.791, 0.472, 0.096]
        )
    add(g, "Bronze", metal, False)
    drape = Form("linen")
    a, b = np.mgrid[0:1:48j, -1:1:35j]
    x = x0 + 0.433 + 0.216 * b + 0.038 * np.cos(4 * a)
    y = y0 + 0.492 - 0.988 * np.minimum(a * 2.192, 1) + 0.036 * np.sin(b * 10 + a * 4)
    z = (
        1.379
        - 0.819 * np.maximum(0, (a - 0.425) / 0.575)
        + 0.035 * np.sin(b * 11 + a * 4)
        - 0.133 * np.abs(b) ** 1.86 * (1 - a) ** 2
    )
    grid(drape, np.stack([x, y, z], 2), [0.347, 0.053, 0.029])
    add(g, "Discarded-mantle", drape)
    # Fine grey ash, level at the sitting mark.
    ash = Form("stone", 0.94)
    r, v = np.mgrid[0:1:52j, 0:6.283185307179586:158j]
    x = -0.794 + r * (1.526 + 0.1 * np.cos(v * 7)) * np.cos(v)
    y = 19.711 + r * (1.064 + 0.158 * np.sin(v * 4)) * np.sin(v)
    a = np.clip((r - 0.309) / 0.69, 0, 1)
    z = 0.107 * (1 - a**1.47) + np.sin(a * np.pi) * rng.uniform(-0.022, 0.027, x.shape)
    z *= np.maximum(
        np.clip((abs(x + 0.794) - 0.221) * 3.9, 0, 1),
        np.clip((y - 18.911) * 4.74, 0, 1),
    )
    grid(ash, np.stack([x, y, z], 2), [0.243, 0.259, 0.264], True)
    for i in range(391):
        t = rng.uniform(0, 6.283)
        r = rng.uniform(0.45, 1.264)
        h = rng.uniform(0.004, 0.042)
        if abs(r * 1.438 * np.cos(t)) < 0.306 and r * np.sin(t) < -0.558:
            continue
        ash.oval(
            [
                -0.794 + r * 1.438 * np.cos(t),
                19.711 + r * np.sin(t),
                h * 0.57 + 0.106 * max(0.0, 1 - ((r - 0.309) / 0.69) ** 1.47),
            ],
            [h * 1.517, h, h * 0.684],
            basalt * rng.uniform(0.12, 0.399),
            6,
            4,
        )
    add(g, "Ash-and-coals", ash)
    g.seats = [[-0.794, 19.711, 0.107, -90]]


def gate(seed=98):
    g = scene()
    q = []
    st = []
    wood = []
    rng = np.random.default_rng(seed)
    u = rng.uniform
    gateway(g, q, st, rng)
    court(g, q, st, wood, rng)
    wall(g, "Limestone", q, "stone")
    wall(g, "Towers", st, "lime")
    wall(g, "Vacant-seat", wood, "wood")
    road = []
    side = []
    box(side, [0, 3, -0.331], [78, 68, 0.632], earth, 0.018)
    for j in range(-20, 20):
        x = -5.632
        while x < 5.631:
            w = min(5.632 - x, u(0.947, 2.271))
            if 0 < 5.632 - x - w < 0.312:
                w = 5.632 - x
            box(
                road,
                [x + w / 2, 1.231 * j, -0.121],
                [w - 0.016, 1.219, 0.242],
                chalk * u(0.609, 0.907),
                u(0.012, 0.025),
            )
            x += w
    for j in range(-22, 12):
        for d in (-1, 1):
            box(
                side,
                [d * 5.921, 1.031 * j, 0.021],
                [0.486, 1.023, 0.143],
                basalt * 1.456,
                0.028,
            )
    wall(g, "Avenue", road, "stone")
    wall(g, "Margins", side, "loam")
    accent = Form("ochre")
    for j in range(-4, 5):
        rosette(accent, j * 0.692, 0.083, 8.356, 0.243, clay * 0.937)
    add(g, "Nine-rosettes", accent, False)
    g.stands = [
        [-1.612, -6.011, 66],
        [0.317, -3.831, 90],
        [0.014, 3.497, 90],
        [1.412, 18.261, 116],
    ]
    shot(
        g,
        [-4.218, -22.117, 1.702],
        [0.116, 1.36, 5.786],
        23,
        "day",
        [-0.823, -0.465, 0.362],
        "day",
        "大路から石の腰壁、浮彫と二つの塔",
    )
    shot(
        g,
        [-3.24, 14.124, 1.783],
        [0.083, 20.678, 1.048],
        35,
        "dawn",
        [-0.389, -0.621, 0.731],
        "dusk",
        "灰と脱いだ衣、奥の空席",
    )
    return g
