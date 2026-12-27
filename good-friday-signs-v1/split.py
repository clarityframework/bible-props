"""Broken limestone escarpment. Paired cut faces, falling spalls and wind-driven dust."""

from functools import lru_cache

import numpy as np

from mesh import V, smooth, unit
from scene import Set, group, xyz

POWER = (0.665, 1.0, 1.241)
SHOT = ([2.31, -6.74, 1.31], [0.14, 0.14, 1.207], 37.0)
CLOSE = ([0.67, -2.79, 1.58], [0.114, 0.1, 1.204], 51.0)


def front(z):
    return 0.55 + 0.715 * (2.88 - z) + 0.042 * np.sin(z * 4.8)


def crack(z):
    return (
        0.23 * np.sin(z * 3.41 + 0.6)
        + 0.079 * np.cos(z * 7.31)
        + 0.052 * np.sin(21.33 * z)
        + 0.023 * np.sin(54.621 * z)
        + 0.013 * np.sin(93.271 * z)
    )


from scipy.ndimage import map_coordinates


@lru_cache(10)
def noisebox(seed):
    return np.random.default_rng(seed).uniform(-1, 1, (64, 64, 64))


def noise(p, seed=37):
    return map_coordinates(
        noisebox(seed),
        np.moveaxis(p, -1, 0),
        order=1,
        mode="grid-wrap",
        prefilter=False,
    )


def fb(p, n=5, seed=37, g=0.51):
    s = 0.0
    a = 1.0
    for j in range(n):
        s += a * noise(p, seed)
        p = p @ V(
            [[1.702, 0.83, -0.81], [-1.095, 1.713, -0.42], [0.491, 0.846, 1.793]]
        ) + [5.4, 14, 2.3]
        a *= g
    return s


def face(x, z, seed):
    p = xyz(x, seed * 0.37, z)
    large = fb(p * [1.21, 1, 2.4], 4)
    chips = fb(p * [6.8, 1, 9.4], 4, 31)
    band = (
        z
        + 0.131 * x
        + 0.086 * large
        + 0.021 * chips
        + 0.091 * np.sin(x * 1.321 + z * 1.514)
        + 0.068 * np.sin(z * 3.14)
    )
    slant = x + 0.367 * z + 0.091 * large + 0.027 * chips
    dike = x - 0.44 * z + 0.045 * large + 0.013 * chips
    visible = np.clip(large * 0.766 + 0.427, 0.105, 1.0)
    return (
        0.14 * np.sin(z * 2.6 + x * 1.646)
        + 0.095 * large
        + 0.021 * chips
        + 0.011 * fb(p * 21.213, 3)
        + 0.077 * np.tanh(np.sin(5.28 * band) * 1.84)
        + 0.092
        * (0.269 + 0.843 * visible)
        * np.exp(-np.abs(np.sin(6.246 * band + 0.662)) / 0.177)
        + 0.177 * visible * np.exp(-np.abs(np.sin(slant * 2.231)) / 0.093)
        + 0.176 * (1.11 - visible) * np.exp(-np.abs(np.sin(dike * 2.48)) / 0.156)
        + 0.012 * np.sin(band * 24.773)
        + 0.073 * (x - 0.4)
    )


@lru_cache(12)
def rest(side, seed):
    z, u = np.meshgrid(
        np.linspace(-0.251, 2.88, 181), np.linspace(0, 1, 171), indexing="ij"
    )
    top = (
        2.622
        + 0.082 * np.cos(6.46 * u + 0.41)
        + 0.076 * np.sin(14.38 * u)
        + 0.037 * np.sin(43.51 * u)
        + side * 0.28 * u
        + 0.105 * fb(xyz(u * 8, seed * 0.39, z * 0.456), 5)
        - 1.34 * smooth(0.64, 1, u)
    )
    z = z + smooth(1.4, 2.88, z) * (top - 2.88)
    x = crack(z) * (1 - u) ** 4 + side * (2.825 * u + 0.141 * np.sin(3.66 * z) * u**4)
    y = face(x, z, seed) + 0.786 * u**5 + 0.191 * smooth(2.11, 2.86, z) + 0.238 * u**2
    return xyz(x, y, z)


def separation(t, z, level):
    age = t - front(z)
    draw = smooth(0, 0.57, age)
    return (
        POWER[level - 1]
        * draw
        * (
            0.083
            + 0.043 * z
            + 0.02 * np.cos(4 * z)
            + 0.014 * np.sin(age * 8) * np.exp(-np.maximum(0, age) * 2)
        )
    )


def plate(p, t, side, level):
    _x, _y, z = p.transpose(2, 0, 1)
    delta = separation(t, z, level)
    return p + xyz(
        side * delta, -0.172 * delta * (side + 0.46), -delta * (0.194 + 0.104 * side)
    )


def fracture(s, t, level, seed, side):
    raw = rest(side, seed)
    p = plate(raw, t, side, level)
    s.grid(p, "buff", raw)
    # Faces inside the fissure carry relief, even as the fracture passes.
    q = np.linspace(0, 1, 16)[None, :]
    z = raw[:, 0:1, 2]
    cut = raw[:, 0, None] + xyz(
        0.083 * np.sin(q * 16 + 11.34 * z) * q,
        q * 0.918,
        0.025 * q * np.sin(22 * q + 3 * z),
    )
    s.grid(plate(cut, t, side, level), "crack", cut)
    for edge, mat in [(raw[:, -1], "stone"), (raw[-1], "chalk")]:
        u = np.linspace(0, 1, 44)[None, :]
        upper = edge[:, None] + xyz(
            0.097 * np.sin(u * 3.2) * u,
            2.064 * u,
            -0.318 * u + u * 0.074 * np.sin(28 * u + edge[:, None, 0] * 6.023),
        )
        s.grid(plate(upper, t, side, level), mat, upper)


@lru_cache(4)
def pebble(seed, count, vertical=0):
    rng = np.random.default_rng(seed + vertical)
    dirs = unit(rng.normal(size=(count, 17, 3)))
    from scipy.spatial import ConvexHull

    f = []
    for j, q in enumerate(dirs):
        tri = ConvexHull(q).simplices
        a, b, c = q[tri].transpose(1, 0, 2)
        change = (np.cross(b - a, c - a) * a).sum(-1) < 0
        tri[change] = tri[change, ::-1]
        f.append(tri + j * 17)
    return dirs * np.array([1, 0.86, 0.763]) * rng.uniform(
        0.801, 1.122, (count, 17, 1)
    ), V(f, "i").reshape(-1, 3)


@lru_cache(6)
def initial(seed):
    rng = np.random.default_rng(seed + 888)
    z = rng.uniform(0.451, 2.71, 47)
    x = crack(z) + rng.uniform(-0.114, 0.115, len(z))
    r = rng.uniform(0.016, 0.074, len(z))
    y = face(x, z, seed) + 0.191 * smooth(2.11, 2.86, z) - 0.037
    start = front(z) + rng.uniform(0.031, 0.368, len(z))
    return (
        xyz(x, y, z),
        r,
        start,
        rng.uniform(-0.932, 1.091, len(z)),
        rng.uniform(0.896, 1.664, len(z)),
    )


def fall(t, level, seed=87):
    p, r, start, v, w = initial(seed)
    u = np.maximum(0.0, t - start)
    z = p[:, 2] - 0.736 * r
    s = np.sqrt(2 * z / 9.81)
    flight = np.minimum(u, s)
    rebound = np.maximum(0, u - s)
    vy = w * (0.71 + 0.29 * POWER[level - 1])
    # Vertical ballistic arc with three inelastic returns.
    h = z - 4.905 * flight**2
    tx = flight.copy()
    for k in range(3):
        h0 = 0.25 ** (k + 1) * s
        e = np.minimum(2 * h0, rebound)
        h += 4.905 * e * (2 * h0 - e)
        tx += e * 0.59 ** (k + 1)
        rebound -= e
    x = p[:, 0] + tx * v * 0.54
    y = p[:, 1] - tx * vy
    return xyz(x, y, 0.736 * r + h), r, tx * 11 * v


def debris(s, t, level, seed):
    x, r, rot = fall(t, level, seed)
    pts, f = pebble(seed, len(r), 4)
    a, b, c = (pts * r[:, None, None]).transpose(2, 0, 1)
    co = np.cos(rot[:, None])
    si = np.sin(rot[:, None])
    pebbles = xyz(co * a + si * c, b, -si * a + co * c)
    s.add(x[:, None] + pebbles, f, "stone")
    s.parts[-1].local = (pts * r[:, None, None] + initial(seed)[0][:, None]).reshape(
        -1, 3
    )


@lru_cache(6)
def smoke(seed):
    r = np.random.default_rng(seed + 9021)
    return r.uniform(-1, 1, (7, 68))


def cloud(t, level, seed):
    a, b, c, d, e, f, g = smoke(seed)
    h = np.maximum(0, 0.62 + a * 1.33)
    t0 = front(h) + 0.283 + 0.22 * b
    dt = np.maximum(0, t - t0)
    v = POWER[level - 1]
    size = 0.071 + (0.245 + 0.071 * f) * np.sqrt(dt)
    x = crack(h) + b * 0.165 + (0.373 + 0.314 * c + 0.166 * b) * dt * v
    y = -0.395 - (0.064 + 0.199 * (1 + e)) * dt
    z = h + (0.72 + 0.336 * d) * (1 - np.exp(-dt)) + 0.034 * dt * np.sin(dt * 2 + f)
    density = (0.165 + 0.117 * g) * smooth(0, 0.4, dt) * np.exp(-0.51 * dt) * v
    return np.stack(
        [xyz(x, y, z), xyz(size, size * (0.922 + 0.271 * a), density)], 1
    ).reshape(-1, 3)


@lru_cache(4)
def land(seed):
    s = Set(seed)
    rng = s.rng
    x, y = np.meshgrid(np.linspace(-18, 18, 168), np.linspace(-11, 9, 80))
    z = (
        0.14 * np.sin(x * 1.472 + y * 0.43)
        + 0.085 * np.cos(y * 1.94)
        + 0.052 * rng.normal(size=x.shape)
    )
    z = z * smooth(1.33, 3.99, abs(x)) + smooth(0.542, 5.98, y) * (
        1.63 + np.sin(x * 1.23)
    )
    s.grid(xyz(x, y, z), "sandy")
    n = 463
    x = rng.uniform(-7.5, 7.5, n)
    y = rng.uniform(-4.0, 5.4, n)
    v = pebble(seed, n, 7)
    r = (
        0.018
        + 0.155 * rng.random(n) ** 4
        + 0.523 * smooth(1.73, 4.4, abs(x)) * rng.random(n)
        + 0.742 * smooth(0, 3, y)
    )
    h = smooth(0.5, 5.0, y) * (1.487 + 0.67 * np.sin(x * 1.23))
    q = v[0] * r[:, None, None] * V([1.0, 0.81, 0.62]) + xyz(x, y, h)[:, None]
    q += 0.23 * r[:, None, None] * fb(q * 9.11, 4)[..., None]
    tri = q.reshape(-1, 3)[v[1]].reshape(-1, 3)
    s.add(tri, np.arange(len(tri)).reshape(-1, 3), "sandy")
    for j in range(4):
        x0 = rng.uniform(-5, 5, n)
        y0 = rng.uniform(-3.38, -0.32, n)
        rr = rng.uniform(0.007, 0.041, n)
        s.add(
            v[0] * rr[:, None, None] + xyz(x0, y0, 0.003)[:, None],
            v[1],
            ["stone", "ash", "slate", "lime"][j],
        )
    for j in range(3):
        x, z = np.meshgrid(np.linspace(-35, 35, 162), np.linspace(-1.0, 1, 42))
        q = z * (
            5.3
            + j * 1.22
            + 2.62 * np.sin(x * 0.37 + j * 2.61)
            + 1.07 * np.cos(x * 0.94 + j)
            + 0.071 * rng.normal(size=x.shape)
        )
        y = (
            12
            + 6 * j
            + 0.74 * np.sin(0.8 * x)
            + q * 0.51
            + 0.23 * np.cos(q * 2.46 + x * 0.717)
            + 0.187 * fb(xyz(x * 0.96, seed * 0.33, q * 1.4))
        )
        s.grid(xyz(x, y, q), "buff")
    return s.pack()


def geometry(t, level=2, seed=87):
    s = Set(seed)
    for side in [-1, 1]:
        fracture(s, t, level, seed, side)
    debris(s, t, level, seed)
    return group(land(seed), s.pack()), SHOT, 4, [], cloud(t, level, seed)
