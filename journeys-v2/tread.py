"""Continuous relief and pigment for paths in the parent soil. Distances in metres."""

import numpy as np
from mesh import V, smooth, normals, faces, Z
from stone import SURF

ROAD = ("wild", "passage", "camp", "assembly", "post", "ferry", "spring", "snow")
SURF.update(
    {
        "mineral": ("c5b59e", 0.932, 2.31),
        "winter-bed": ("eaeff6", 0.785, 2.17),
        "shorewater": ("498582", 0.195, 4.13),
        "riverwater": ("52837f", 0.156, 3.66),
        "chert": ("746a5b", 0.93, 1.21),
        "shale": ("897d6f", 0.91, 3.23),
        "calcarenite": ("c1aa89", 0.917, 2.81),
        "flint": ("6d645d", 0.909, 1.583),
        "scarp": ("baa98f", 0.924, 3.42),
    }
)


def profile(s, y):
    """Path dimensions measured perpendicular to the axis."""
    y = V(y)
    phase = ROAD.index(s.key) * 2.351 + s.seed * 0.072
    line = 0.18 * y + phase
    w = (
        1.601
        + 0.689 * np.sin(line)
        + 0.311 * np.cos(0.592 * y + phase * 0.31)
        + 0.142 * np.sin(1.759 * y - 0.42)
    )
    # Preserve accessible space around the ten standing positions.
    end = 1 - smooth(9.95, 14.6, abs(y - 10.62))
    w = np.clip(w + end * np.maximum(0, 1.517 + 0.11 * np.cos(0.662 * y + phase) - w), 0.6, 2.5)
    margin = 0.536 + 0.171 * np.cos(0.39 * y + phase) + 0.072 * np.sin(2.7 * y + 0.14)
    drop = 0.029 + 0.012 * np.cos(0.208 * y + phase) + 0.003 * np.sin(0.957 * y)
    return w, np.clip(margin, 0.30, 0.80), drop


def perpendicular(s, y):
    return np.hypot(1, (s.axis(y + 0.025) - s.axis(y - 0.025)) * 20)


def grids(s):
    """Allocate smaller faces only along the travel corridor and shore."""
    x = np.r_[
        np.arange(0, 0.438, 0.028),
        np.arange(0.448, 1.05, 0.046),
        np.arange(1.08, 1.98, 0.093),
        np.arange(2, 3.98, 0.192),
        np.arange(4, 16, 0.694),
        np.geomspace(16, 132, 19),
        np.geomspace(144, 2900, 38),
    ]
    y = np.r_[
        -670,
        -270,
        -119,
        -61,
        -40,
        -31,
        -25,
        np.arange(-21, -4, 0.644),
        np.arange(-4, 6, 0.049),
        np.arange(6, 22, 0.101),
        np.arange(22, 46, 0.322),
        np.arange(46, 102, 1.88),
        np.geomspace(102, 2750, 62),
    ]
    if s.key == "wild":
        # Resolve a worn sandal and its raised rim in the foreground.
        x = np.r_[np.arange(0, 0.434, 0.012), x[x >= 0.448]]
        y = np.r_[y[(y < -0.61) | (y > 4.64)], np.arange(-0.61, 4.638, 0.015)]
    if s.key == "spring":
        x = np.r_[x, np.arange(2.97, 4.76, 0.079), np.arange(4.87, 13.7, 0.267)]
        y = np.r_[y, np.arange(6.77, 8.53, 0.082)]
    if s.key == "ferry":
        x = np.r_[x, np.arange(4.07, 17, 0.412)]
        y = np.r_[y, np.arange(22.153, 43, 0.191)]
    if s.key == "assembly":
        x = np.r_[x, np.arange(16.45, 62, 0.68)]
        y = np.r_[y, np.arange(-24.1, -4, 0.54), np.arange(46.38, 60, 0.56)]
    return np.unique(np.round(np.r_[x, -x], 5)), np.unique(np.round(y, 5))


def tracks(s, x, y, u):
    w, edge, drop = profile(s, y)
    side = u / perpendicular(s, y)
    d = abs(side)
    fine = s.land.n(x, y, 0.144, 151)
    grit = s.land.n(x, y, 0.061, 158)
    high = s.land.n(x, y, 0.451, 18)
    zone = 1 - smooth(35, 189, np.hypot(u, y))
    # A broken outer contour and granular wear. No seam or separate ribbon.
    border = w * 0.5 + np.clip(0.035 * fine + 0.051 * high, -0.126, 0.126)
    worn = zone * (1 - smooth(border - edge * 0.41, border + edge * 0.59, d))
    center = (0.128 * np.sin(1.001 * y + 0.76) + 0.069 * np.sin(2.27 * y + 0.13)) * smooth(
        0.782, 1.64, w
    )
    # Alternating left and right pressure marks, toe wider than heel.
    prints = 0.0
    for j in (0, 1):
        steps = (
            (y - j * 0.391) / (0.657 + 0.032 * j) + 0.119 * np.sin(0.94 * y + j * 6.1) + 0.003 * s.seed
        )
        k = np.rint(steps)
        t = (steps - k) * 0.657
        lateral = (
            side
            - (0.129 * (-1.0) ** k + 0.071 * np.sin(k * 6.27 + 1.798 * y) + j * 0.34 - 0.152)
            - 0.074 * t * np.cos(k)
        )
        heel = np.hypot(lateral / 0.050, (t + 0.073) / 0.062)
        toe = np.hypot((lateral - 0.011 * np.sin(k * 3.24)) / 0.063, (t - 0.044) / 0.098)
        prints = prints + (1 - smooth(0.61, 1.141, np.minimum(heel, toe))) * (
            0.74 + 0.24 * np.sin(k * 7.71 + j)
        )
    prints = np.clip(prints, 0, 1) * worn
    rim = 0.0
    if s.key == "wild":
        count = (y - 0.12) / 0.632 + 0.032 * np.sin(y * 2.59)
        step = np.rint(count)
        toe = (count - step) * 0.632
        sign = (-1.0) ** step
        offset = side - 0.114 * sign - 0.063 * np.sin(step * 1.39) - sign * 0.124 * toe
        # A continuous sole narrows on the inside near the heel.
        width = 0.055 + 0.009 * np.sin(28 * toe) - 0.013 * np.exp(-(((toe + 0.043) / 0.031) ** 2))
        radius = np.hypot(
            (offset - 0.009 * sign * np.sin(toe * 31)) / width,
            (toe - np.clip(toe, -0.078, 0.078)) / 0.061,
        )
        mark = (1 - smooth(0.71, 1.05, radius)) * (0.97 + 0.024 * np.sin(3 * step))
        transition = smooth(-1.27, -0.51, y) * (1 - smooth(4.0, 4.73, y))
        prints = prints * (1.0 - transition) + mark * transition
        rim = np.exp(-(((radius - 1.154) / 0.237) ** 2)) * transition
    # Two wheels follow a displaced centre. The ruts break off where the trail narrows.
    track = abs(side - center * 0.57) - 0.591
    wheels = (1 - smooth(0.019, 0.092, abs(track + 0.011 * high))) * smooth(1.37, 1.95, w) * zone
    wheels *= np.clip(0.731 + 0.23 * np.sin(0.611 * y) + high * 0.13, 0.08, 1.0)
    loose = np.clip(0.0018 * grit + 0.0013 * fine + 0.0018 * high, -0.005, 0.005)
    edgeLift = drop * smooth(np.maximum(0.493, w * 0.34), np.maximum(0.64, w * 0.54 + 0.033), d)
    edgeLift = np.where(w < 1.0, drop * smooth(w * 0.18, w * 0.54, d), edgeLift)
    z = (
        edgeLift * (1 - smooth(w * 0.54 + 0.03, w * 0.5 + edge + 0.346, d))
        + 0.0026 * rim
        + loose * (0.32 + 0.68 * smooth(0.32, 1, d))
        - np.minimum(0.0072 + 0.009 * smooth(0.52, 0.687, d), 0.0074 * prints + 0.0141 * wheels)
    ) * zone
    # A raised shoulder shouldn't lift foundations outside the travelled ground.
    if s.key in ("post", "assembly", "camp", "spring"):
        z *= 1 - smooth(1.415, 1.973, d)
    if s.key == "ferry":
        z *= 1 - smooth(20.66, 23.0, y)
    # Soil grains remain throughout. Snow compacts darker.
    k = -0.184 if s.key == "snow" else 0.088
    pigment = (
        1.0
        + worn * (k + 0.019 * fine)
        + zone * (0.019 * grit + 0.016 * high)
        + 0.108 * rim
        - (0.306 if s.key == "wild" else 0.213) * prints
        - 0.123 * wheels
    )
    return z, pigment, worn


def ground_mesh(s):
    from banks import bed, soil

    x, y = grids(s)
    u, b = np.meshgrid(x, y)
    a = u + s.axis(b)
    z = s.field(a, b, u)
    relief, tint, worn = tracks(s, a, b, u)
    z += relief
    if s.key in ("spring", "ferry"):
        z = bed(s, a, b, z)
    s.xx, s.yy, s.zz = x, y, z
    P = np.stack([a, b, z], axis=2).reshape(-1, 3)
    f = faces(*a.shape)
    N = normals(P, f)
    weather = (
        0.071 * s.land.n(a, b, 12.2, 41)
        + 0.041 * s.land.n(a, b, 2.91, 82)
        + 0.039 * np.sin(z * 0.561)
        + 0.043 * s.land.n(a, b, 0.914, 19)
        + 0.023 * np.cos(z * 5.23)
    )
    tint = (
        tint
        * (0.932 if s.key in ("wild", "spring") else 1.0)
        * (1 + np.clip(weather, -0.27, 0.21) * (0.39 if s.key == "snow" else (1.0 - 0.446 * worn)))
    )
    tint *= 1 - (1 - smooth(0.416, 0.924, N[:, 2].reshape(z.shape))) * (
        0.453 if s.key == "snow" else 0.147
    )
    mat = {"passage": "mineral", "snow": "winter-bed"}.get(s.key, s.base)
    rgb = np.ones((*z.shape, 3))
    if s.key in ("spring", "ferry"):
        rgb = soil(s, a, b, z, rgb)
    elif s.key == "passage":
        rgb *= 1 + s.red * V([-0.016, -0.314, -0.452])
        tint *= 0.948 + 0.044 * np.sin(z * 3.23 + b * 0.194) + 0.036 * s.land.n(a, b, 1.64, 97)
    elif s.key == "assembly":
        from group import footpaths

        tint *= footpaths(s, a, b)
    s.node = "ground"
    s.add(P, f, mat, N)
    s.parts[-1].tint = tint.ravel()
    s.parts[-1].rgb = rgb.reshape(-1, 3)
    # The old ground had two material batches (three at the river).
    # Preserve the random stream for the unrelated objects that follow.
    s.rng.random(2 if s.key == "ferry" else 1)


def chips(s):
    """Loose rock displaced to the winding edge, with open stretches."""
    rng = np.random.default_rng(1271 + s.seed)
    s.node = "trail-margin"
    for i in range(774):
        y = rng.uniform(-5, 42)
        if s.key == "ferry" and y > 23:
            continue
        w, edge, drop = profile(s, y)
        sign = -1 if rng.random() < 0.5 else 1
        u = max(0.57, w / 2 + rng.normal(0.16, 0.215)) * perpendicular(s, y)
        if rng.random() < 0.243 + 0.195 * np.cos(1.7 * y + 0.2):
            continue
        r = 0.008 + 0.067 * rng.random() ** 2
        x = s.axis(y) + sign * u
        p = s.point(x, y)
        g = ("snow", "slate") if s.key == "snow" else ("calcarenite", "shale", "chert", "calcarenite")
        s.bulb(p + Z * (0.098 * r), [r, 0.74 * r, 0.372 * r], rng.choice(g), n=5)
