"""A continuous bed below a separate removable water mesh."""

import numpy as np
from mesh import V, Z, smooth, unit, faces
from crags import stone_block

LEVEL = {"spring": -0.319, "ferry": -0.309}
NODE = {"spring": "spring-fed", "ferry": "river"}


def survey(key, x, y):
    """Signed distance to the nominal edge and wet width for each profile."""
    if key == "spring":
        u = (x + 6.58) / 4.062
        v = (y - 10.16) / 5.94
        a = np.arctan2(v, u)
        r = (
            1
            + 0.049 * np.cos(4 * a + 0.32)
            + 0.033 * np.sin(7 * a - 0.58)
            + 0.018 * np.sin(12 * a + 0.94)
        )
        delta = (np.hypot(u, v) - r) * np.hypot(4.062 * np.cos(a), 5.94 * np.sin(a))
        width = 1.176 + 0.27 * np.sin(3 * a) + 0.181 * np.cos(8 * a)
    else:
        center = 32 + 1.58 * np.sin(0.161 * x)
        sign = np.sign(y - center)
        change = (
            0.38 * np.sin(0.712 * x + sign * 0.714)
            + 0.188 * np.cos(1.426 * x + 0.68)
            + 0.118 * np.sin(2.71 * x + sign)
        )
        delta = abs(y - center) - (6.351 + change)
        width = 1.39 + 0.259 * np.sin(0.873 * x) + 0.249 * np.cos(0.328 * x + sign)
    return delta, width


def bed(s, x, y, z):
    d, wet = survey(s.key, x, y)
    level = LEVEL[s.key]
    # A shallow submerged shelf. Depth then increases into the current.
    rough = s.land.n(x, y, 0.331, 128) * 0.012 + s.land.n(x, y, 0.093, 67) * 0.007
    basin = level + 0.126 * np.minimum(0, d) - 0.522 * smooth(0.803, 3.415, -d) + rough
    # On the river, the crossing abuts a flat approach.
    shore = level + (0.0 - level) * smooth(-0.195, wet + 0.39, d) + rough
    near = np.where(d < 0, basin, shore)
    if s.key == "spring":
        use = (1 - smooth(0.944, 1.786, d)) * (1 - smooth(-1.477, -0.731, x))
    else:
        use = 1 - smooth(1.66, 5, d)
    return z * (1 - use) + near * use


def soil(s, x, y, z, rgb):
    d, w = survey(s.key, x, y)
    fringe = s.land.n(x, y, 0.121, 169)
    moisture = (1 - smooth(0.0, w, d + 0.092 * fringe)) * (1 - smooth(0.35, 0.73, z))
    if s.key == "spring":
        moisture *= 1 - smooth(-1.682, -0.734, x)
    wet = V([0.531, 0.488, 0.533]) if s.key == "spring" else V([0.634, 0.528, 0.59])
    return rgb - (1 - wet) * moisture[:, :, None]


def surface(s):
    rng = np.random.default_rng(s.seed + 822)
    pool = s.key == "spring"
    key = s.key
    h = LEVEL[key]
    s.node = NODE[key]
    if pool:
        x, y = np.meshgrid(np.linspace(-11.61, -1.68, 77), np.linspace(3.06, 17.363, 93))
    else:
        x, u = np.meshgrid(
            np.r_[
                -144,
                -112,
                -81,
                -64,
                -54,
                -41,
                -33,
                np.linspace(-29, 29, 241),
                33,
                41,
                54,
                64,
                81,
                112,
                144,
            ],
            np.linspace(-7.649, 7.649, 73),
        )
        y = 32 + 1.58 * np.sin(0.161 * x) + u
    d, w = survey(key, x, y)
    pts = np.stack([x, y, np.full_like(x, h)], axis=-1)

    # Small slopes in the normals preserve an unambiguous replacement plane.
    def wave(k):
        n = s.land.n
        return (
            0.028 * n(x * 0.62, y, 0.198, k)
            + 0.022 * n(x, y, 0.089, k + 9)
            + 0.011 * n(x * 0.44, y, 0.75, k + 91)
        )

    n = unit(np.stack([wave(3), wave(8), np.ones_like(x)], axis=-1))
    s.add(pts, faces(*x.shape), "shorewater" if pool else "riverwater", n)
    item = s.parts[-1]
    depth = np.maximum(0, h - bed(s, x, y, np.zeros_like(x)))
    item.alpha = (0.084 + 0.88 * (1 - np.exp(-depth * 2.542))).ravel()
    item.rgb = np.stack(
        [1 + 0.072 * s.land.n(x, y, 1.218, 8), 1 + 0.031 * s.land.n(x, y, 0.938, 9), np.ones_like(x)],
        axis=-1,
    ).reshape(-1, 3)


def scatter_bank(s):
    pool = s.key == "spring"
    rng = np.random.default_rng(s.seed + 371)
    s.node = "shore-stones"

    def along(t, offset):
        if pool:
            x = -6.58 + 4.062 * np.cos(t)
            y = 10.16 + 5.94 * np.sin(t)
            d, w = survey(s.key, x, y)
            factor = (offset - d) / np.hypot(4.062 * np.cos(t), 5.94 * np.sin(t))
            return (x + (x + 6.58) * factor, y + (y - 10.16) * factor)
        side = np.sign(t)
        x = (abs(t) - np.pi / 2) * 12.16
        y = 32 + 1.58 * np.sin(0.161 * x) + side * 6.351
        d, w = survey(s.key, x, y)
        return x, y + side * (offset - d)

    for j in range(451 if pool else 634):
        x, y = along(rng.uniform(-np.pi, np.pi), rng.uniform(-0.661, 1.378))
        if not pool and abs(x) < 1.85:
            continue
        if pool and x > -1.58:
            continue
        size = 0.025 + 0.281 * rng.random() ** 4
        mat = rng.choice(("tuff", "slate", "chert", "calcarenite", "basalt"))
        stone_block(s, x, y, size, mat, rng)
    for t in rng.uniform(-np.pi, np.pi, 19 if pool else 42):
        for j in range(int(rng.integers(3, 7))):
            x, y = along(t + rng.normal(0, 0.054), rng.uniform(-0.227, 0.526))
            if not pool and abs(x) < 2.02:
                continue
            if pool and x > -1.81:
                continue
            s.plant("reed", x, y, rng.uniform(0.287, 1.266))
