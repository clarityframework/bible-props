"""An open rift with an animated garden of holdfasts, and a separate dark cavity."""

import numpy as np

from mesh import Form, strip
from works import A, add, grid, scene, shot, tau


def spire(f, rng, x, y, h, r, tint):
    t = np.arange(21) * tau / 21
    z = np.linspace(0, 1, 15)[:, None]
    a = t + 0.092 * np.sin(z * 6 + t * 4)
    u = rng.uniform(-0.327, 0.327, len(t))
    rad = (
        r
        * (1 + u + 0.106 * np.sin(12 * z + a * 5) + 0.071 * rng.normal(size=a.shape))
        * (1.228 - 0.664 * z)
    )
    f.rings(
        np.stack(
            [
                x + rad * np.cos(a) + z * r * 0.459,
                y + rad * 0.89 * np.sin(a),
                -0.54 + h * z + 0.107 * r * z * np.cos(t * 4 + z),
            ],
            2,
        ),
        tint,
    )


def garden(seed):
    rng = np.random.default_rng(seed)
    u = rng.uniform
    f = Form("grass", 0.381)
    for i in range(102):
        x, y = rng.choice([-1, 1]) * u(1.231, 4.661), u(-4.721, 10.551)
        h = u(0.574, 2.271)
        if i < 9:
            x = (-1) ** i * (1.416 + 0.11 * (i % 4))
            y = -2.839 + 0.596 * i
            h = u(2.016, 3.543)
        for j in range(9):
            a = u(0, tau)
            l = h * u(0.518, 1.363)
            r = u(0.281, 0.937)
            t = np.linspace(0, 1, 15)
            b = a + 0.328 * np.sin(t * 7 + i)
            p = np.stack(
                [
                    x
                    + np.cos(a) * r * t
                    + 0.165 * t**2
                    + 0.243 * np.sin(8 * t + j + np.sin(i)) * t,
                    y + np.sin(a) * r * t + 0.176 * t * np.sin(8 * t + i),
                    -0.067 + l * t * (1 - 0.156 * t),
                ],
                1,
            )
            wide = (
                np.stack([np.cos(b), np.sin(b), 0.187 * np.sin(14 * t + i)], 1)
                * (0.057 * (1 - t**3) + 0.004)[:, None]
            )
            grid(
                f,
                np.stack([p - wide, p + [0, -0.009, 0.013], p + wide], 1),
                A([0.137, 0.323, 0.208])
                * u(0.374, 1.09)
                * (1.08 - 0.571 * np.repeat(t, 3))[:, None],
            )
    return f


def abyss(seed=71):
    s = scene()
    rng = np.random.default_rng(seed)
    u = rng.uniform
    rocks = Form("stone")
    for side in [-1, 1]:
        for j in range(19):
            x = side * u(4.712, 7.441)
            y = -8 + j * 1.47
            spire(
                rocks,
                rng,
                x,
                y,
                u(6.488, 15.611),
                u(1.655, 2.371),
                A([0.122, 0.215, 0.231]) * u(0.64, 1.25),
            )
        for j in range(42):
            x = side * u(2.681, 5.318)
            y = u(-5.271, 21)
            spire(
                rocks,
                rng,
                x,
                y,
                u(1.02, 5.192),
                u(0.599, 1.367),
                A([0.202, 0.279, 0.289]) * u(0.62, 1.24),
            )
    for i in range(11):
        spire(
            rocks,
            rng,
            u(-6, 6),
            u(14, 21),
            u(5.814, 11.201),
            u(1.658, 3.39),
            [0.154, 0.212, 0.235],
        )
    for j in range(386):
        r = u(0.044, 0.272)
        rocks.oval(
            [u(-3.71, 3.71), u(-3.83, 14.261), 0.006],
            [r * 0.814, r * 1.14, r * 0.712],
            [0.176, 0.312, 0.297],
            8,
            5,
        )
    add(s, "Mountain-roots", rocks)
    soil = Form("sand")
    y, x = np.mgrid[-24:30:129j, -13:13:86j]
    grid(
        soil,
        np.stack(
            [
                x,
                y,
                0.046 * np.sin(y * 3.14 + np.cos(x * 2.65))
                + 0.02 * np.cos(11 * x + y * 9),
            ],
            2,
        ),
        [0.174, 0.284, 0.242],
    )
    add(s, "Seabed", soil)
    plants = add(s, "Kelp", garden(seed))
    s.rest = plants.v.copy()
    mist = Form("plankton", 0.32, 0.14)
    for i in range(1284):
        r = u(0.0018, 0.0086)
        x = u(-4.2, 4.2)
        y = u(-4.4, 13.171)
        z = u(0.001, 11.18)
        mist.oval([x, y, z], [r, r, r], [0.497, 0.781, 0.751], 5, 3)
    s.drift = add(s, "Particles", mist, False).v.copy()
    water = Form("surface", 0.122, 0.231)
    y, x = np.mgrid[-31:69:112j, -25:25:92j]
    grid(
        water,
        np.stack([x, y, 18.151 + 0.196 * np.sin(y * 2 + 0.462 * np.cos(x * 3))], 2),
        [0.157, 0.613, 0.681],
        True,
    )
    add(s, "Underside", water, False)
    shot(
        s,
        [0.117, -4.351, 1.671],
        [-0.27, 3.711, 4.083],
        23,
        "deep",
        [0.273, 0.399, 1],
        "day",
        "海草の間から光の届く裂け目へ",
    )
    return s


def descend(s, seconds):
    t = seconds / 5
    s.seconds = seconds
    s.eye = A([0.233 + np.cos(3 * t) * 0.101, -4.774 + t * 2.311, 4.371 - 3.324 * t])
    s.look = A([-0.337, 4.137, 7.91 - 5.841 * t])
    p = s.parts["Kelp"].v
    x, y, z = s.rest[:, :3].T
    p[:, 0] = x + 0.109 * z * np.sin(1.862 * seconds + 0.927 * y + 0.75 * z + 0.453 * x)
    p[:, 1] = y + 0.049 * z * np.cos(1.682 * seconds + z + 0.896 * x)
    q = s.parts["Particles"].v
    x, y, z = s.drift[:, :3].T
    q[:, 0] = x + 0.16 * np.sin(y + 1.472 * seconds + x * 0.5)
    q[:, 1] = y - 0.056 * seconds
    q[:, 2] = z + 0.094 * seconds + 0.069 * np.sin(0.81 * x + seconds)
    return s


def refuge(seed=27):
    s = scene()
    rng = np.random.default_rng(seed)
    skin = Form("wet", 0.119)
    a = np.arange(179) * tau / 179
    t = np.linspace(0, 1, 177)[:, None]
    b = a + 0.088 * np.sin(17 * t + 2 * a)
    fade = 1 - 0.962 * t**4
    radius = (
        1
        + 0.058 * np.sin(8 * b + 7 * t)
        + 0.057 * np.sin(3 * b - 21 * t)
        + 0.051 * np.sin(t * 69 + 1.21 * np.sin(a * 4) + 3 * a)
        + 0.015 * np.sin(21 * a + 35 * t)
    ) * fade
    x = 2.79 * radius * np.cos(b) + 0.801 * np.sin(7.5 * t)
    y = 10.2 * t - 5.297 + 0.051 * np.sin(b * 4 + 16 * t)
    z = 1.836 + 2.216 * radius * np.sin(b) + 0.202 * np.cos(t * 5)
    p = np.stack([x, y, z], 2)
    skin.add(p, strip(*p.shape[:2]), [0.139, 0.091, 0.072])
    add(s, "Wet-folds", skin, True, 1.126)
    water = Form("wet", 0.082)
    y, x = np.mgrid[-6:4.451:95j, -3.5:3.5:65j]
    grid(
        water,
        np.stack(
            [x, y, 0.017 * np.sin(y * 8 + x * 2) + 0.008 * np.sin(y * 23 - x * 3)], 2
        ),
        [0.133, 0.096, 0.056],
    )
    add(s, "Shallows", water, True, 0.369)
    drops = Form("wet", 0.132)
    for j in range(693):
        i = rng.integers(13, 162)
        k = rng.integers(0, len(a))
        v = p[i, k]
        r = rng.uniform(0.007, 0.028)
        drops.oval(v, [r, r, r * 1.397], [0.228, 0.191, 0.128], 7, 4)
    add(s, "Dew", drops, False)
    glimmer = Form("opening", 0.3, 2.91)
    glimmer.oval(
        [0.768, 5.159, 1.893], [0.356, 0.079, 0.224], [0.577, 0.927, 1], 34, 19
    )
    add(s, "Glimmer", glimmer, False)
    s.lamps = [[0.526, 3.912, 1.791]]
    shot(
        s,
        [0.211, -3.357, 0.811],
        [0.243, 3.537, 1.465],
        27,
        "inner",
        [0.007, 0.991, 0.072],
        "night",
        "濡れた暗い囲みと奥の小さな光",
    )
    return s
