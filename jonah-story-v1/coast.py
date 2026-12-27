"""A roadstead with the supplied square-rigger, and a separate cutaway of the hold."""

import numpy as np
from scipy.spatial.transform import Rotation

from mesh import Form
from parts import ROOT, load_glb
from works import (
    add,
    basalt,
    box,
    bundle,
    cedar,
    chalk,
    clay,
    coil,
    earth,
    flax,
    grid,
    jar,
    path,
    scene,
    shot,
    tau,
    wall,
)


def crate(q, f, p, sz):
    x, y, z = p
    w, d, h = sz
    box(q, [x, y, z + h / 2], [w, d, h], cedar, 0.013)
    for j in (-1, 1):
        for k in (-1, 1):
            box(
                q,
                [x + j * (w * 0.5 - 0.035), y + k * d * 0.5, z + h / 2],
                [0.067, 0.055, h],
                flax * 0.741,
                0.008,
            )
            box(
                q,
                [x + j * w * 0.5, y, z + 0.046 + (0.5 + 0.5 * k) * (h - 0.092)],
                [0.055, d, 0.088],
                earth,
                0.011,
            )
        for i in range(4):
            box(
                q,
                [x, y + j * (d * 0.5 + 0.005), z + (i + 0.5) * h / 4],
                [w - 0.139, 0.024, h / 4 - 0.007],
                earth * (0.57 + 0.063 * i),
                0.004,
            )
        path(
            f,
            [
                [x + 0.27 * w * j, cy, cz]
                for cy, cz in [
                    (y - d * 0.5 - 0.02, z + 0.032),
                    (y - d * 0.5 - 0.02, z + h),
                    (y - d * 0.5, z + h + 0.013),
                    (y + d * 0.5, z + h + 0.013),
                    (y + d * 0.5 + 0.02, z + h),
                    (y + d * 0.5 + 0.02, z + 0.032),
                ]
            ],
            0.014,
            flax,
        )


def quay(seed=53):
    s = scene()
    rng = np.random.default_rng(seed)
    u = rng.uniform
    # The hull and running rigging stay at their original scale.
    boat = load_glb(ROOT / "inputs/trader.glb", "trader", omit=("sheet",))
    s.parts["Trader"] = boat.place([0, -4.84, 0, 0])
    base = []
    timber = []
    bricks = []
    homes = []
    roof = []
    rope = Form("cord")
    pots = Form("ceramic", 0.52)
    sacks = Form("linen")
    top = 1.587
    box(base, [0, 7, top / 2 - 0.297], [35.93, 13.911, top + 0.152], basalt, 0.033)
    for j in range(7):
        x = -18.7 + 0.67 * (j % 2)
        while x < 17.89:
            w = u(0.664, 1.481)
            box(
                bricks,
                [x + w / 2, 0.55 * j + 0.278, top - 0.133],
                [w - 0.01, 0.55 - u(0.003, 0.019), 0.266],
                chalk * u(0.572, 1),
                u(0.013, 0.033),
            )
            x += w
    for i in range(4):
        x = -18 + 0.45 * (i % 2)
        while x < 17.78:
            w = u(0.72, 1.175)
            box(
                bricks,
                [x + w / 2, 0.112, top - 0.449 - 0.367 * i],
                [w - 0.009, u(0.392, 0.462), 0.36],
                chalk * u(0.36, 0.78),
                u(0.019, 0.042),
            )
            x += w
    box(base, [0, 9.928, top - 0.256], [36, 12.156, 0.512], earth, 0.012)
    for i, x in enumerate([-13.81, -9.333, -4.6, 0.087, 4.965, 10.371, 15.261]):
        w = u(3.347, 4.252)
        h = u(2.78, 4.196)
        d = u(4.171, 5.662)
        y = u(5.872, 7.756)
        tint = chalk * u(0.633, 0.968)
        box(homes, [x, y + d / 2, top + h / 2], [w, d, h], tint, 0.075)
        box(
            homes,
            [x, y + d / 2, top + h + 0.09],
            [w + 0.237, d + 0.358, 0.194],
            earth,
            0.04,
        )
        if i % 3:
            box(
                homes,
                [x + 0.24, y + d / 2 + 0.43, top + h + 1.4],
                [w * 0.794, d * 0.757, 2.57],
                tint * 0.848,
                0.055,
            )
            box(
                homes,
                [x + 0.24, y + d / 2 + 0.43, top + h + 2.733],
                [w * 0.807, d * 0.789, 0.161],
                tint,
                0.035,
            )
            box(
                timber,
                [x + 0.489, y + d * 0.1215 + 0.389, top + h + 1.576],
                [0.597, 0.132, 0.684],
                basalt * 0.37,
                0.02,
            )
        for j in range(7):
            box(
                timber,
                [x - w * 0.457 + j * w * 0.15, y - 0.105, top + h - 0.194],
                [0.12, 0.386, 0.15],
                cedar * 0.72,
                0.028,
            )
        for k in range(4):
            box(
                timber,
                [x - 0.99 + 0.235 * k, y - 0.025, top + 1.023],
                [0.231, 0.101, 2.046],
                cedar * u(0.452, 0.981),
                0.009,
            )
        box(
            timber,
            [x - 0.615, y - 0.05, top + 2.127],
            [1.356, 0.204, 0.169],
            cedar,
            0.022,
        )
        for k in (0.24, 0.55, 0.86):
            box(
                timber,
                [x + k, y - 0.093, top + 1.831],
                [0.193, 0.245, 0.554],
                basalt * 0.165,
                0.005,
            )
        if i % 2:
            for dx in [-1.613, 1.613]:
                box(
                    timber,
                    [x + dx, y - 2.05, top + 1.202],
                    [0.103, 0.103, 2.41],
                    cedar,
                    0.012,
                )
            box(
                roof,
                [x, y - 1.08, top + 2.541],
                [3.447, 2.31, 0.094],
                flax * 0.87,
                0.027,
                Rotation.from_euler("x", 7, degrees=True).as_matrix(),
            )
    for i in range(9):
        x = -18 + 4.32 * i
        h = u(5, 9)
        box(homes, [x, 14.13, h / 2], [4.01, 4.173, h], earth * u(0.867, 1.15), 0.071)
        box(homes, [x, 14.13, h + 0.153], [4.112, 4.303, 0.32], chalk * 0.621, 0.045)
    for x, y in [(-4.92, 1.191), (4.461, 1.817), (-7.15, 3.854), (7.64, 4.13)]:
        crate(timber, rope, (x, y, top), (1.036, 0.801, 0.827))
        crate(timber, rope, (x + 1.017, y + 0.258, top), (0.773, 0.703, 0.625))
        for j in range(3):
            jar(
                pots,
                [x - 0.834 + 0.641 * j, y + 0.94, top],
                u(0.681, 1.033),
                clay * u(0.65, 1.198),
            )
        bundle(sacks, [x + 0.041, y, top + 0.827], 0.564, flax, i)
    for j in range(5):
        jar(
            pots,
            [-2.608 + 0.718 * j, 1.3 + 0.67 * (j % 2), top],
            u(0.722, 1.042),
            clay * u(0.64, 1.18),
        )
    for j in [-1, 1]:
        x = j * 6.313
        box(base, [x, 0.277, top + 0.16], [0.532, 0.501, 0.32], chalk * 0.619, 0.05)
        box(base, [x, 0.277, top + 0.412], [0.418, 0.403, 0.267], basalt, 0.045)
        t = np.linspace(0, 1, 31)
        path(
            rope,
            np.stack(
                [
                    x + 0.658 * j * t,
                    0.28 - 3.186 * t,
                    top + 0.255 + 0.261 * t - 0.231 * np.sin(np.pi * t),
                ],
                1,
            ),
            0.039,
            flax,
        )
    # A low landing on the gunwale and a second step toward the deck.
    gang = []
    for j in (-1, 0, 1):
        box(
            gang,
            [1.512 + j * 0.272, -1.035, top + 0.044],
            [0.268, 3.074, 0.088],
            cedar * (1.27 + 0.158 * j),
            0.007,
        )
    for j in range(7):
        box(
            gang,
            [1.512, 0.222 - 0.409 * j, top + 0.104],
            [0.811, 0.043, 0.032],
            flax * 0.71,
            0.005,
        )
    for i in range(3):
        h = 0.82 + (3 - i) * 0.212
        box(
            gang,
            [1.51, -2.583 - i * 0.313, (0.82 + h) / 2],
            [0.823, 0.312, h - 0.82],
            cedar * (0.97 + 0.13 * i),
            0.014,
        )
    coil(rope, [2.79, 0.626, top], 0.473)
    wall(s, "Pier", base)
    wall(s, "Quay-stones", bricks)
    wall(s, "Hill-quarter", homes, "lime")
    wall(s, "Timber-and-chests", timber, "wood")
    wall(s, "Boarding-planks", gang, "plank")
    wall(s, "Shades", roof, "linen")
    add(s, "Moorings", rope)
    add(s, "Luggage", sacks)
    add(s, "Jars", pots)
    wave = Form("water", 0.109)
    y, x = np.mgrid[-99:52:253j, -131:131:339j]
    z = (
        0.06 * np.sin(x * 1.73 + 2 * y + 0.9 * np.sin(y))
        + 0.03 * np.sin(6.1 * y - 0.8 * x)
        + 0.021 * np.cos(x * 4.6 + y * 2)
    )
    grid(wave, np.stack([x, y, z], 2), [0.022, 0.129, 0.151])
    add(s, "Sea", wave, False)
    s.stands = [[-0.129, 0.688, 0], [1.515, 1.151, 0], [3.02, 2.24, 75]]
    shot(
        s,
        [16.85, -21.78, 6.191],
        [-0.816, 0.525, 5.441],
        25,
        "dawn",
        [0.267, -0.932, 0.241],
        "dusk",
        "高い船首越しの石の町と岸",
    )
    shot(
        s,
        [4.172, 4.618, 3.192],
        [0.1, -3.119, 2.418],
        31,
        "day",
        [-0.764, -0.548, 0.486],
        "day",
        "荷と係留綱のあいだから乗り板へ",
    )
    return s


def hold(seed=73):
    s = scene()
    rng = np.random.default_rng(seed)
    u = rng.uniform
    pl = []
    sides = []
    deck = []
    chest = []
    rope = Form("cord")
    pots = Form("ceramic")
    sacks = Form("linen")
    for j in range(-8, 9):
        box(
            pl,
            [j * 0.21, 0, -0.054],
            [0.208, 11.3, 0.108],
            cedar * u(0.42, 0.82),
            0.008,
        )
    for side in (-1, 1):
        for j in range(11):
            a = 0.386 / (1 + 0.18 * j)
            box(
                sides,
                [side * (1.827 + 0.076 * j - 0.00281 * j * j), 0, 0.078 + j * 0.204],
                [0.116, 11.21, 0.224],
                cedar * u(0.51, 1.23),
                0.008,
                Rotation.from_euler("y", side * a).as_matrix(),
            )
        for j in range(-5, 6):
            box(deck, [0, j * 1.029, 2.122], [4.564, 0.152, 0.151], cedar * 0.51, 0.022)
            for t in range(3):
                z = 0.364 + 0.715 * t
                box(
                    deck,
                    [
                        side * (1.772 + 0.074 * t * 3.5 - 0.056 * t * t + 0.061),
                        j * 1.029,
                        z,
                    ],
                    [0.164, 0.189, 0.767],
                    cedar * 0.629,
                    0.022,
                    Rotation.from_euler("y", side * (0.373 - 0.097 * t)).as_matrix(),
                )
        box(deck, [0, 5.547 * side, 1.12], [4.6, 0.091, 2.34], basalt * 0.6, 0.01)
        for j in range(18):
            box(
                deck,
                [(j - 8.5) * 0.252, 5.42 * side, 1.12],
                [0.247, 0.172, 2.384],
                cedar * u(0.48, 0.82),
                0.018,
            )
        for j in (-3.26, 2.065, 4.371):
            box(deck, [1.427 * side, j, 1.08], [0.183, 0.212, 2.197], cedar, 0.023)
    for j in range(-12, 13):
        x = j * 0.196
        if -4 <= j <= 3:
            for a, b in [(-5.74, 0.137), (1.931, 5.74)]:
                box(pl, [x, 0.5 * (a + b), 2.25], [0.195, b - a, 0.112], cedar, 0.007)
        else:
            box(pl, [x, 0, 2.25], [0.195, 11.48, 0.112], cedar, 0.009)
    for j in [-1, 1]:
        for i in [-1, 1]:
            x = 1.019 * j
            y = 3.811 * i
            crate(chest, rope, [x, y, 0], [1.064, 0.837, 0.746])
            for a in range(2):
                bundle(
                    sacks,
                    [x - 0.241 + a * 0.492, y, 0.746],
                    0.594,
                    flax * u(0.73, 1),
                    a,
                )
            for a in range(3):
                jar(
                    pots,
                    [x - 0.553 + a * 0.56, y - 0.911 * i, 0],
                    u(0.673, 0.969),
                    clay * u(0.633, 1.12),
                )
    for j in range(3):
        bundle(sacks, [-1.242, -1.24 + 0.844 * j, 0], 0.963, flax * u(0.71, 0.979), j)
    coil(rope, [-0.952, 1.576, 0], 0.641, 8)
    coil(rope, [0.124, -2.072, 0], 0.492, 5)
    mat = []
    box(mat, [0.926, 0.032, 0.029], [0.944, 2.139, 0.058], flax * 0.679, 0.024)
    for t in np.linspace(-0.987, 1.071, 35):
        box(mat, [0.926, t, 0.061], [0.93, 0.042, 0.019], flax * u(0.563, 0.841), 0.007)
    for t in [0.531, 0.611, 1.239, 1.316]:
        path(rope, [[t, -1.02, 0.068], [t, 1.09, 0.068]], 0.007, flax * 0.5)
    pillow = Form("linen")
    pillow.oval([0.987, 0.887, 0.201], [0.406, 0.181, 0.145], flax * 0.74, 25, 13)
    blanket = Form("linen")
    y, x = np.mgrid[-1.033:-0.18:27j, 0.477:1.395:26j]
    z = (
        0.125
        + 0.019 * np.sin(x * 18 + y * 9)
        + 0.028 * np.sin(29 * y + 0.6 * np.cos(x * 12))
        + 0.022 * np.cos(5 * x)
        + 0.015 * np.sin(x * 12 - y * 12)
    )
    z = np.maximum(0.072, z)
    z[[0, -1], :] = 0.07
    z[:, [0, -1]] = 0.072
    grid(blanket, np.stack([x, y, z], 2), [0.306, 0.171, 0.089])
    wet = Form("wet", 0.107)
    for x, y, r in [
        (-0.46, 0.033, 0.316),
        (-0.284, -0.716, 0.139),
        (0.063, 1.361, 0.277),
        (1.533, -1.317, 0.142),
        (-0.139, -0.441, 0.058),
    ]:
        a = np.arange(43) * tau / 43
        b = r * (0.914 + 0.154 * np.sin(a * 5) + 0.092 * np.cos(a * 8))
        q = np.stack(
            [x + 0.6 * b * np.cos(a), y + 1.74 * b * np.sin(a), np.full_like(b, 0.002)],
            1,
        )
        ids = np.arange(43)
        wet.add(
            np.vstack([q, [x, y, 0.002]]),
            np.stack([ids, (ids + 1) % 43, ids * 0 + 43], 1),
            [0.065, 0.032, 0.013],
        )
    wall(s, "Bilge-and-deck", pl, "plank")
    wall(s, "Shell", sides, "plank")
    wall(s, "Oak-frames", deck, "wood")
    wall(s, "Cargo", chest, "wood")
    wall(s, "Sleeping-mat", mat, "mat")
    for name, f in zip(
        ["Lines", "Jars", "Stores", "Pillow", "Folded-cloth", "Damp"],
        [rope, pots, sacks, pillow, blanket, wet],
    ):
        add(s, name, f)
    s.stands = [[0.028, 0.472, 90], [0.027, -0.559, 90]]
    shot(
        s,
        [-0.334, -3.118, 1.213],
        [0.276, 0.618, 0.514],
        26,
        "hold",
        [-0.219, 0.339, 1],
        "day",
        "天窓を横切る梁と寝床、左右の荷",
    )
    shot(
        s,
        [1.264, 2.674, 0.932],
        [-0.185, -0.642, 0.301],
        26,
        "hold",
        [-0.196, 0.498, 1],
        "day",
        "枕元と湿った船板から麻袋の陰へ",
    )
    return s
