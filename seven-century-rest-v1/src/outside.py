from kit import *


def merlons(n, x, y, length, h, along=0, clr=0.88, k=1):
    for t in np.linspace(-0.5 * length + 0.5, 0.5 * length - 0.5, round(length / (1.65 * k))):
        for u in range(2):
            a, b, z = spin(along) @ [t, 0, 0.45 * u * k] + [x, y, h]
            block(
                n,
                "Lime",
                (a, b, z + 0.236 * k),
                (0.901 * k, 0.711 * k, 0.469 * k),
                V(clr) * R(0.692, 0.957),
                along,
                0.047,
                0.82,
                1,
            )


def band_wall(n, a, b, y, h, d=1.122, side=False):
    z = 0
    for end in [h * 0.277, h * 0.655, h]:
        wall(n, a, b, y, z, end - 0.428, d, side, 0.478)
        x, t = ((a + b) * 0.5, y) if not side else (y, (a + b) * 0.5)
        slab(
            n,
            x,
            t,
            end - 0.428,
            b - a,
            d + 0.098,
            0.432,
            "Brick",
            (0.929, 0.764, 0.653),
            side * pi / 2,
            0.005,
        )
        z = end
    merlons(n, x, t, b - a, h, side * pi / 2)


def guard(n, x, y, w, h):
    for j in [-1, 1]:
        band_wall(n, y - w / 2 + 0.64, y + w / 2 - 0.64, x + j * (w / 2 - 0.334), h, 0.74, True)
    slab(n, x, y + w / 2 - 0.31, 0, w, 0.64, h, "Brick", 0.85)
    band_wall(n, x - w / 2, x + w / 2, y - w / 2 + 0.31, h - 0.373, 0.723)
    slab(n, x, y, h - 0.32, w + 0.287, w + 0.287, 0.166, "Paving", 0.76)
    slab(n, x, y, h - 0.149, w + 0.141, w + 0.141, 0.24, "Paving", 0.731)
    for z in (h * 0.484, h * 0.807):
        for i in [-1, 1]:
            a = x + i * w * 0.194
            t = y - w / 2 - 0.09
            slab("Slits", a, t, z, 0.232, 0.052, 0.907, "Carbon", 0.21)
            for sign in (-1, 1):
                slab("Slits", a + sign * 0.19, t - 0.033, z - 0.062, 0.147, 0.159, 1.023, "Paving", 0.89)
            for v in [z - 0.063, z + 0.875]:
                slab("Slits", a, t - 0.059, v, 0.591, 0.193, 0.121, "Lime", 0.834)


def portal(w, y, h, angle):
    # Clear opening +/-w. Outer relief order, shoulders and recessed stone tunnel.
    d = 1.22
    for sign in (-1, 1):
        for i in range(2):
            for z, s in pieces(0.018, h, 0.57, 0.06):
                block(
                    "Portal",
                    "Chalk",
                    ((w + 0.239 + i * 0.47) * sign, y, z),
                    (0.47, d - i * 0.213, s - 0.011),
                    R(0.77, 1.0),
                    0,
                    0.026,
                    0.68,
                    1,
                )
        for z in [0.015, h - 0.16]:
            slab("Portal", sign * (w + 0.46), y, z, 1.133, d + 0.21, 0.174, "Paving", 1.0)
        hinge(
            -sign * (w - 0.018),
            y + 0.716,
            0,
            w - 0.021,
            h - 0.016,
            angle,
            hand=sign,
            name="Gate" + str(sign),
        )
    arch("Portal", 0, y, h, w, d, 0.476, 0, "Chalk", 1.0, 27)
    arch("Portal", 0, y, h, w + 0.475, d - 0.179, 0.48, 0, "Lime", 0.84, 29, True)
    slab("GrilleBeam", 0, y + 0.049, h - 0.03, w * 2, 0.092, 0.16, "Timber", 0.53)
    for t in np.linspace(-w + 0.1, w - 0.1, 21):
        pole("Grille", "Iron", (t, y, h), (t, y, h + np.sqrt(w * w - t * t) + 0.014), 0.026, 0.172)
    z = h + w + 1.056
    slab("Portal", 0, y, z, 2 * w + 1.901, 0.879, 0.88, "Brick", 0.818)
    slab("Portal", 0, y, z + 0.84, 2 * w + 2.011, 1.028, 0.222, "Paving", 0.828)
    merlons("Portal", 0, y, 2 * w + 1.91, z + 1.041)


def herbs(x, y, size, wet=False):
    p, f = [], []
    color = []
    for i in range(12):
        a = R(-pi, pi)
        h = R(0.48, 1.1) * size
        r = R(0.01, 0.068)
        w = R(0.012, 0.034)
        n = len(p)
        p.extend(
            V(
                [
                    [-0.5 * w, r, 0],
                    [0.5 * w, r, 0],
                    [w * 0.18, r + 0.28 * h, h * 0.61],
                    [0, r + 0.655 * h, h],
                ]
            )
            @ spin(a).T
            + [x, y, -0.012]
        )
        f.extend([[n, n + 1, n + 2], [n, n + 2, n + 3]])
        base = V([0.22, 0.54, 0.117] if wet else [0.496, 0.537, 0.173])
        color.extend(base * V([0.38, 0.51, 0.78, 0.98])[:, None] * R(0.64, 1.0))
    add("Grass", "Leaf", p, f, V(p)[:, :2], color)


def gate(door):
    slab("Roadbed", 0, 0, -0.246, 48, 57, 0.236, "Road", 0.63)
    for side in (-1, 1):
        a, b = sorted([side * 3.019, side * 23.66])
        band_wall("Curtain", a, b, 2.047, 7.61, 1.073)
        guard("LandTower", side * 6.23, 0.357, 5.942, 11.57)
        guard("FarTower", side * 18.62, 0.558, 4.29, 8.636)
        for i in range(120):
            x, y = R(3.327, 12.316) * side, R(-17.2, -2.91)
            herbs(x, y, R(0.09, 0.412))
        for i in range(152):
            a, b = R(2.089, 8.25) * side, R(-15.0, -2.981)
            w = R(0.03, 0.203)
            block(
                "Loose",
                "Lime",
                (a, b, -0.027),
                (w, w * 0.631, w * 0.44),
                stone(),
                R(0, pi),
                w * 0.191,
                0.96,
                0,
            )
    portal(2.073, 2.0, 3.517, door)
    pave("Path", -2.003, 2.003, -18, 15, 0, 1.451)
    section("Inner", -18, 18, 14.38, 6.143, [(-1.729, 1.729, 0, 3.792)], mat="Brick")
    arch("Inner", 0, 14.062, 2.371, 1.512, 0.54, 0.299, fill=True)
    for i in (-1, 1):
        guard("InnerTower", i * 4.9, 14.36, 3.581, 8.72)
    section("InnerHouses", -15, 15, 26, 6, [(0.41, 2.4, 1.94, 3.31)], mat="Stucco")
    seats = bench(-3.081, -4.57, 0, 2, yaw=90)
    return [[-0.576, -4.188, 0], [0.593, -4.019, 0], [0.006, -6.877, 180], [-1.036, -8.274, 180]], seats


def line(a, b, sag=0.088, r=0.012):
    a, b = V(a), V(b)
    tube(
        "Hemp",
        "Reed",
        [a * (1 - t) + b * t - [0, 0, 4 * sag * t * (1 - t)] for t in np.linspace(0, 1, 20)],
        r,
        (0.826, 0.839, 0.589),
        6,
    )


def coaster(x, y, z, l=6.384, w=1.954):
    def hull(side, s, t):
        return [
            x + 0.5 * l * t * (0.837 + 0.18 * s),
            y + w * 0.5 * side * (1 - t * t) ** 0.712 * (0.39 + 0.61 * np.sqrt(s)),
            z - 0.281 + 0.848 * s + 0.584 * t**4,
        ]

    for side in [-1, 1]:
        for u in range(8):
            ts = np.linspace(-0.999, 0.999, 54)
            p = V([[hull(side, s, t) for t in ts] for s in (u / 8, (u + 1) / 8)])
            add("Boat", "Timber", p, grid(2, len(ts)), p[:, :, [0, 2]], R(0.394, 0.807))
            if u in (0, 5, 7):
                tube(
                    "Boat",
                    "Timber",
                    p[1],
                    0.042 if u == 7 else 0.02,
                    (0.753, 0.269, 0.138) if u == 5 else 0.67,
                    8,
                )
        pole(
            "Boat",
            "Timber",
            hull(side, 0.002, side * 0.994),
            V(hull(side, 1, side * 0.999)) + [side * 0.146, 0, 0.289],
            0.069,
            0.495,
        )
        for i in range(3):
            t = side * (0.119 + i * 0.255)
            d = (1 - t * t) ** 0.71 * w * 0.93
            slab("BenchBoat", x + 0.461 * l * t, y, z + 0.396, d, 0.211, 0.058, "Timber", 0.74, pi / 2)
    pole("Mast", "Timber", (x, y, z - 0.18), (x, y, z + 5.949), 0.096, 0.572, 15, 0.052)
    a = V([x - 2.349, y - 0.307, z + 4.389])
    b = V([x + 2.14, y + 0.174, z + 5.025])
    pole("Yard", "Timber", a, b, 0.065, 0.678, 12, 0.041)
    for side in [-1, 1]:
        line([x, y, z + 5.754], hull(1, 1, 0.834 * side))
        line([x, y, z + 5.709], hull(side, 1, 0.079))
    for k in range(7):
        path = [
            a * (1 - t)
            + b * t
            + [0, 0.054 * cos(0.89 * k), -0.101 + 0.068 * sin(0.89 * k) - 0.052 * abs(sin(6 * pi * t))]
            for t in np.linspace(0.044, 0.956, 80)
        ]
        tube("Sail", "Wool", path, 0.037, 0.879, 8)
    for t in np.linspace(0.069, 0.94, 6):
        tube(
            "Hemp",
            "Reed",
            [
                a * (1 - t) + b * t + [0, 0.129 * cos(u), -0.084 + 0.173 * sin(u)]
                for u in np.linspace(0, 2 * pi, 25)
            ],
            0.016,
            0.596,
        )
    for u in (a, b):
        line(u, [x, y, z + 5.837])
        line(u, [x + 0.95 * (u[0] - x), y - 0.582, z + 0.596], 0.19)


def quay(door):
    for side in [-1, 1]:
        a, b = sorted([side * 2.339, side * 19.1])
        band_wall("SeaWall", a, b, 4.47, 5.974, 0.98)
        guard("SeaTower", side * 6.376, 3.68, 4.771, 8.546)
        for x in [2.29, 3.19, 4.1]:
            urn(
                "Cargo",
                (x * side, 0.406 + R(-0.371, 0.32), 0),
                R(0.522, 0.961),
                "Terracotta",
                (0.79, 0.421, 0.253),
            )
    portal(1.391, 4.421, 2.514, door)
    wall("ApronEdge", -18.9, 18.9, -0.782, -2.08, -0.138, 0.67)
    pave("Apron", -19, 19, -1.138, 9.427, 0, 1.445)
    for y, d in pieces(-10.474, -1.079, 0.276, 0.18):
        block(
            "Planks",
            "Timber",
            (0, y, -0.075),
            (2.238 + R(-0.079, 0.066), d - 0.009, 0.15),
            R(0.52, 0.783),
            0,
            0.013,
            0.45,
            1,
        )
    for x in (-1.248, 1.248):
        slab("Stringer", 0.72 * x, -5.585, -0.365, 9.774, 0.244, 0.216, "Timber", 0.41, pi / 2)
        for y in [-1.516, -3.781, -6.142, -8.245, -10.184]:
            pole("Piles", "Timber", (x, y, -2.144), (x, y, R(0.397, 0.613)), 0.149, 0.472, 14, 0.118)
            pole("Piles", "Timber", (-1.288, y, -0.25), (1.288, y, -0.25), 0.124, 0.55)
            tube(
                "Hemp",
                "Reed",
                [
                    (x + 0.126 * cos(t), y + 0.126 * sin(t), 0.144 + t * 0.005)
                    for t in np.linspace(0, pi * 8, 62)
                ],
                0.017,
                0.926,
            )
    coaster(0, 0, -0.756)
    for n in ["Boat", "BenchBoat", "Mast", "Yard", "Sail", "Hemp"]:
        for mat, rows in parts[n].items():
            for p, normal, uv, col, f in rows:
                if n == "Hemp" and not (p[:, 2].max() > 0.75):
                    continue
                p[:] = p @ spin(pi / 2).T + [3.128, -5.581, 0]
                normal[:] = normal @ spin(pi / 2).T
    line([1.248, -3.781, 0.266], [2.36, -4.119, -0.163], 0.116, 0.027)
    line([1.248, -6.142, 0.215], [2.19, -6.164, -0.152], 0.08, 0.018)
    gy = np.r_[-np.geomspace(215, 18.13, 61), np.linspace(-18, 1, 136)]
    gx = np.r_[-np.geomspace(222, 17.2, 57), np.linspace(-17, 17, 181), np.geomspace(17.2, 222, 57)]
    y, x = np.meshgrid(gy, gx, indexing="ij")
    z = (
        -0.734
        + 0.031 * np.sin(y * 5.273 + x * 0.88)
        + 0.017 * np.cos(x * 5.0 + 3 * y)
        + 0.007 * R(-1, 1, x.shape)
    )
    p = np.stack((x, y, z), 2)
    add("Water", "Water", p, grid(*x.shape), p[:, :, :2], (0.025, 0.129, 0.194))
    for k in range(2):
        x = np.linspace(-150, 150, 103)
        peaks = (
            0.271 + np.sin(x * 0.041 + k) ** 2 + 0.19 * np.sin(0.34 * x + 0.31 * k) + R(0, 0.451, len(x))
        )
        t = 88 + 38 * k
        p = np.array(
            [
                np.stack((x, -t + np.sin(x * 0.11) * 5, h), 1)
                for h in [0 * peaks - 5, peaks * (3.4 + 3 * k)]
            ]
        )
        add("Isles", "Crag", p, grid(2, len(x)), p[:, :, [0, 2]], (0.126, 0.32, 0.31))
    for j in range(24):
        t = R(-10, 10)
        w = R(1.621, 4.467)
        slab("FarCity", t, R(15, 24), -0.2, w, w, R(2.236, 8.414), "Stucco", 0.717)
    seats = bench(-2.96, -0.453, 0, 2)
    return [[-0.438, -1.933, 0], [0.471, -3.194, 180], [0.005, -9.649, 180], [0.389, 0.488, 0]], seats


def mountains():
    from scipy.ndimage import map_coordinates

    # A shelf above an eroded valley, with folded ridges receding northward.
    def ridged(x, y):
        def noise(a, b):
            field = R(-1, 1, (96, 96))
            return map_coordinates(field, [y / b + 34, x / a + 40], order=3, mode="wrap")

        f = noise(19, 27)
        m = noise(7, 12)
        small = noise(2.63, 4.6)
        dust = noise(0.84, 1.37)
        r = np.sqrt((x / 9.34) ** 2 + ((y - 1.72) / 6.27) ** 2)
        valley = -26 + 4.6 * f + 2.09 * m + 0.76 * small + 0.37 * dust
        plateau = (
            -0.054
            - 21 * np.maximum(0, r - 1.073) ** 0.697
            + (1.2 * m + 0.37 * small + 0.241 * dust) * np.clip((r - 0.86) * 3, 0, 1)
        )
        shoulder = 31 + 7 * f + 2.13 * m + 0.91 * small + 0.31 * dust
        peaks = (
            np.maximum(0, 1 - np.abs(y - 104 + 8 * f + 21 * np.sin(0.039 * x) - 2 * small) / 90)
            * shoulder
            * 1.68
        )
        gully = abs(x - 23 * np.sin(y * 0.055)) + 7.83 * f + 2.7 * m
        side = np.clip((gully - 18.0) / 71, 0, 1) * (0.92 * shoulder)
        z = np.maximum(plateau, valley + np.maximum(peaks, side))
        return z, small + m * 0.8 + dust * 0.52

    u = np.r_[np.arange(0.44, 15, 0.44), np.arange(15.55, 119, 0.93), np.arange(119, 213, 2.35)]
    gx = np.r_[-u[::-1], 0, u]
    gy = np.r_[
        np.arange(-108, -14.22, 1.7),
        np.arange(-14.2, 16.2, 0.383),
        np.arange(16.32, 153, 0.93),
        np.arange(153.4, 205, 2.25),
    ]
    x, y = np.meshgrid(gx, gy)
    z, q = ridged(x, y)
    p = np.stack((x, y, z), axis=2)
    faces = grid(*z.shape)
    dx, dy = np.gradient(z, gy, gx)
    slope = np.hypot(dx, dy)
    snow = (
        ((z > 7 + q * 4) & (slope < 1.61))
        | ((z < -12 + q * 4) & (slope < 1.79))
        | ((q > 0.26) & (slope < 1.03) & ((y > 4.238) | (y < -2.266) | (abs(x) > 7.176)))
    )
    tint = np.where(
        (slope > 0.91)[..., None], np.array([0.391, 0.436, 0.467]), np.array([0.212, 0.361, 0.227])
    )
    tint *= np.clip((0.942 + 0.173 * q)[..., None], 0.43, 1.18)
    uv = np.stack((x + 0.45 * z, y + z * 0.81), axis=2)
    a, b, c = p.reshape(-1, 3)[faces].transpose(1, 0, 2)
    nz = abs(unit(np.cross(b - a, c - a))[:, 2])
    white = (snow.ravel()[faces].sum(1) >= 2) & (nz > 0.41)
    for label, mask in [("Snow", white), ("Crag", ~white)]:
        idx = faces[mask]
        points, inv = np.unique(idx.ravel(), return_inverse=True)
        add(
            "Ridge",
            label,
            p.reshape(-1, 3)[points],
            inv.reshape(-1, 3),
            uv.reshape(-1, 2)[points],
            0.954 if label == "Snow" else tint.reshape(-1, 3)[points],
        )
    for i in range(347):
        a = rng.integers(92, 181)
        b = rng.integers(27, 206)
        v = p[a, b]
        if v[2] > 1 or v[2] < -30 or slope[a, b] > 1.83 or abs(v[0]) < 12:
            continue
        h = R(1.88, 3.17)
        pole("Firs", "Timber", v - [0, 0, 0.864], v + [0, 0, 0.7 * h], 0.113, 0.35, 6)
        for i in np.arange(0.1, 0.83, 0.131):
            lathe(
                "Firs",
                "Leaf",
                v + V([0, 0, i * h]),
                np.array([(0.01, 0.06), (0.254 - i * 0.214, 0.0), (0.013, 0.319)]) * h,
                V([0.086, 0.228, 0.151]) * R(0.68, 1.26),
                7,
                rough=0.391,
            )


def keep(x, y, w, h, door=None):
    for s in (-1, 1):
        w0 = w * 0.5 - 0.306
        wall(
            "Tower",
            y - w * 0.5 + 0.28,
            y + w * 0.5 - 0.28,
            x + s * w0,
            -0.463,
            h,
            0.662,
            True,
            0.445,
            True,
        )
        if s > 0 or door is None:
            wall("Tower", x - w * 0.5, x + w * 0.5, y + s * w0, -0.445, h, 0.642, False, 0.439, True)
        else:
            for a, b in [(x - w * 0.5, x - 0.828), (x + 0.828, x + w * 0.5)]:
                wall("Tower", a, b, y + s * w0, -0.471, h, 0.642, False, 0.431, True)
            wall("Tower", x - 0.828, x + 0.828, y + s * w0, 2.342, h, 0.642, False, 0.431, True)
            jamb(x, y + s * w0, 1.346, 2.144, door, d=0.642)
        merlons("Crown", x, y + s * w0, w, h + 0.129)
        merlons("Crown", x + s * w0, y, w - 1.561, h + 0.129, pi / 2)
        for t in (0.479 * h, 0.822 * h):
            for u in (-1, 1):
                for r in (False, True):
                    a, b = (
                        (x + u * w * 0.208, y + s * (w / 2 + 0.041))
                        if not r
                        else (x + s * (w / 2 + 0.041), y + u * w * 0.208)
                    )
                    slab("Slit", a, b, t, 0.226, 0.085, 0.851, "Carbon", 0.106, r * pi / 2)
                    slab("Slit", a, b, t + 0.836, 0.687, 0.287, 0.101, "Crag", 0.72, r * pi / 2)
    slab("Top", x, y, h - 0.897, w - 0.58, w - 0.58, 0.357, "Lime", 0.691)
    slab("Inside", x, y, -0.139, w - 0.668, w - 0.661, 0.139, "Road", 0.671)


def citadel(door):
    mountains()
    slab("Plateau", -0.004, 1.263, -0.448, 14.246, 6.684, 0.448, "Road", 0.683)
    keep(2.529, 1.509, 4.651, 10.728, door)
    keep(-5.638, 2.638, 3.097, 6.087)
    wall("Rampart", -4.139, 0.581, 3.346, -0.39, 3.072, 0.71, False, 0.329, True)
    merlons("Rampart", -1.874, 3.341, 4.417, 3.216)
    for i in [-1, 1]:
        wall("Flank", -1.528, 1.91, i * 6.703, -0.45, 1.561, 0.542, True, 0.373, True)
        wall("Approach", -3.046, -1.536, i * 5.047, -1.734, 0.647, 0.578, True, 0.352, True)
    for i in range(146):
        a = R(0, pi * 2)
        k = R(1.046, 1.283)
        u = R(0.226, 1.648)
        x = 8.9 * k * cos(a)
        y = 1.31 + 5.93 * k * sin(a)
        a0 = np.arange(9) * pi / 4
        slices = np.array([-8.0, -3.31, -1.515, -0.72, -0.50, -0.39])
        dist = np.array([1.883, 1.406, 1.063, 0.841, 0.65, 0.11])
        r = dist[:, None] * R(0.586, 1.192, (6, 9))
        rx, ry = u * r * np.cos(a0), u * r * np.sin(a0)
        rz = u * slices[:, None] + u * R(-0.183, 0.194, (6, 9)) - (k - 1.033) * 19.36
        a1 = R(0.1, 0.41)
        p = np.stack([rx - a1 * rz, ry, rz], 2) @ spin(a).T + [x, y, 0]
        p[:, -1] = p[:, 0]
        add(
            "Boulders",
            "Crag",
            p,
            grid(6, 9),
            np.stack([rx + 0.65 * ry, rz], 2),
            V([0.39, 0.448, 0.48]) * R(0.68, 1.04),
        )
    for i in range(15):
        x = R(-6.2, 6.2)
        y = R(-3.71, -2.717)
        w = R(0.428, 1.623)
        a, r = np.meshgrid(np.linspace(0, 2 * pi, 38), np.linspace(0, 1, 7))
        t = r * (1 + 0.14 * np.sin(3 * a) + 0.12 * np.cos(5 * a))
        xy = np.stack(
            [
                x + w * t * np.cos(a),
                y + 0.324 * t * np.sin(a),
                0.064 * (1 - r**2) - 0.083 * r**6 + 0.023 * np.cos(3 * a) * r,
            ],
            2,
        )
        xy[0, :, :] = np.array([x, y, 0.064]) + np.stack(
            [0.001 * np.cos(a[0]), 0.001 * np.sin(a[0]), 0 * a[0]], 1
        )
        add("Drift", "Snow", xy, grid(*t.shape), xy[:, :, :2], 0.891)
    for mat, items in parts["Tower"].items():
        for j, (v, n, uv, color, f) in enumerate(items):
            items[j] = (v, n, uv, color * np.float32([0.657, 0.736, 0.886]), f)
    for i in range(94):
        x, y = R(-6.48, -0.873), R(-1.604, 2.784)
        if x > -4.25:
            continue
        herbs(x, y, R(0.086, 0.319), True)
    seats = bench(-1.649, 2.535, 0, 2)
    return [[-1.288, 0.258, 0], [2.625, -1.621, 180], [0.029, -1.216, 178]], seats
