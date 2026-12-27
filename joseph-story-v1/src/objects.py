"""Detachable equipment. Pos is a floor mark unless otherwise specified."""

from craft import *

MALT = [
    [0.609, 0.307, 0.063],
    [0.883, 0.573, 0.196],
    [0.819, 0.423, 0.098],
    [0.987, 0.652, 0.224],
]
BLEND = [[0.524, 0.183, 0.097], [0.238, 0.069, 0.04], [0.917, 0.494, 0.231]]
OLIBANUM = [[0.978, 0.83, 0.52], [0.934, 0.711, 0.341], [0.997, 0.953, 0.714]]
MYRRH = [[0.393, 0.137, 0.028], [0.67, 0.189, 0.062], [0.958, 0.342, 0.113]]


def sack(n, p, fill="grain", tied=False):
    p = V(p)
    h = 0.682 if tied else 0.557
    width = 0.246
    a, t = np.meshgrid(np.linspace(0, tau, 45), np.linspace(0, 1, 32))
    r = width * np.interp(
        t,
        [0, 0.048, 0.134, 0.376, 0.648, 0.778, 0.88, 1],
        [
            0.676,
            0.882,
            0.934,
            1,
            0.947,
            0.806,
            0.215 if tied else 0.751,
            0.451 if tied else 0.811,
        ],
    )
    r *= (
        1
        + 0.048 * np.sin(7 * a + 6 * t)
        + 0.031 * np.cos(4 * a - 6 * t)
        + 0.069 * t**3 * np.cos(13 * a + 0.764 * t)
    )
    z = t * h + 0.0193 * t * t * np.sin(4 * a + 1.5 * t) + 0.012 * t * np.sin(7 * a)
    if tied:
        r = np.where(abs(t - 0.88) < 0.024, 0.049 + 0.005 * np.sin(a * 12), r)
        z = np.where(abs(t - 0.88) < 0.024, t * h, z)
    X = p + np.stack([r * np.cos(a) + 0.044 * t**2, r * np.sin(a) * 0.957, z], 2)
    tint = {
        "grain": (0.892, 0.719, 0.452),
        "spice": (0.958, 0.428, 0.196),
        "incense": (0.851, 0.724, 0.568),
        "myrrh": (0.448, 0.385, 0.252),
        "empty": (0.658, 0.477, 0.258),
    }[fill]
    C = np.broadcast_to(tint, X.shape).copy()
    C[8:10] = BLUE
    C[6] = RED
    C[11] = RED
    hull(n, "Wool", X, C.reshape(-1, 3))
    disk(n, p, 0.171, 0.017, "Wool", tint)
    for i in [9, 31]:
        tube(n, "Wool", X[:, i], 0.0058, tint, 5)
    tube(n, "Wool", X[-1, :], 0.0067, CREAM)
    if tied:
        for dz in (-0.009, 0, 0.009):
            loop(n, p + [0.034, 0, h * 0.88 + dz], 0.062, 0.0075, "Reed", 0.679)
        tube(
            n,
            "Reed",
            p
            + V(
                [
                    [0.032, -0.061, 0.601],
                    [0.143, -0.071, 0.62],
                    [0.199, -0.067, 0.571],
                    [0.232, -0.064, 0.424],
                ]
            ),
            0.0065,
            0.682,
        )
    elif fill != "empty":
        palette = dict(grain=MALT, incense=OLIBANUM, myrrh=MYRRH, spice=BLEND)[fill]
        o = p + [0.039, 0, h - 0.061]
        lathe(
            n,
            "Wool",
            o,
            [
                (0.183, -0.04),
                (0.179, 0.0),
                (0.138, 0.034),
                (0.09, 0.062),
                (0.025, 0.071),
                (0.001, 0.071),
            ],
            palette[1],
        )
        grains(
            n,
            o,
            0.0068 if fill == "grain" else 0.0145,
            0.177,
            630 if fill == "grain" else 354,
            palette,
        )
        if fill == "spice":
            for j in range(17):
                x, y = R(-0.079, 0.089, 2)
                pole(
                    n,
                    "Reed",
                    o + [x, y, 0.063],
                    o + [x * 1.3 + 0.048, y * 1.12, R(0.133, 0.241)],
                    R(0.004, 0.011),
                    RED,
                    8,
                )


def cup(n, p):
    # Foot, flared sides, rolled lip and hollow interior.
    profile = [
        (0.0001, 0),
        (0.038, 0),
        (0.042, 0.004),
        (0.041, 0.009),
        (0.025, 0.014),
        (0.019, 0.028),
        (0.024, 0.036),
        (0.043, 0.044),
        (0.056, 0.066),
        (0.061, 0.091),
        (0.068, 0.111),
        (0.073, 0.118),
        (0.072, 0.121),
        (0.069, 0.122),
        (0.066, 0.116),
        (0.058, 0.095),
        (0.052, 0.068),
        (0.041, 0.051),
        (0.021, 0.044),
        (0.0001, 0.043),
    ]
    lathe(n, "Silver", p, profile, SILVER, 96)
    for r, z in [(0.068, 0.11), (0.063, 0.098), (0.041, 0.007)]:
        loop(n, V(p) + [0, 0, z], r, 0.00153, "Silver", SILVER, k=83)
    for j in range(24):
        t = tau * j / 24
        tube(
            n,
            "Silver",
            p
            + V(
                [
                    [cos(t + a) * r, sin(t + a) * r, z]
                    for a, r, z in [
                        (0, 0.039, 0.042),
                        (0.086, 0.0574, 0.069),
                        (0, 0.062, 0.088),
                        (-0.086, 0.0574, 0.069),
                        (0, 0.039, 0.042),
                    ]
                ]
            ),
            0.000971,
            [0.642, 0.688, 0.754],
        )


def bundle(n, p):
    p = V(p)
    pad(n, *p, 0.286, 0.246, BLUE)
    # Weighed bits of silver, no struck coinage.
    for i in range(13):
        a = tau * i / 13
        b = 0.061 + i % 3 * 0.013
        ell(
            n,
            p + [cos(a) * b, sin(a) * b, 0.0271],
            (R(0.014, 0.023), 0.011, 0.009),
            "Silver",
            SILVER,
            a * 2,
            8,
        )
    for j in range(3):
        loop(
            n,
            p + [0, 0, 0.024 + j * 0.0118],
            0.038,
            0.006,
            "Silver",
            SILVER,
            ratio=0.83,
        )
    for i in [-1, 1]:
        tube(
            n,
            "Reed",
            p
            + V(
                [
                    [0.136, i * 0.013, 0.026],
                    [0.152, 0.039 * i, 0.036],
                    [0.202, i * 0.022, 0.018],
                    [0.211, 0.002, 0.004],
                ]
            ),
            0.0025,
            0.718,
        )


def seal(n, p):
    p = V(p) + [0, 0, 0.00184]
    loop(n, p + [0, 0, 0.0115], 0.01145, 0.00189, "Gold", GOLD, (0, 1, 0), 1, 44)
    box(n, p + [0, 0, 0.0236], (0.016, 0.012, 0.0036), "Gold", GOLD, 0.0014)
    ell(n, p + [0, 0, 0.026], (0.0078, 0.0056, 0.0024), "Seed", TURQ, k=24)
    for i in [-1, 1]:
        rod = p + [i * 0.0074, 0, 0.022]
        pole(n, "Gold", rod, p + [i * 0.0111, 0, 0.015], 0.00169, GOLD, 10)


def lid(n, p):
    disk(n, p, 0.426, 0.041, "Timber", 0.794, 46)
    for j in range(-3, 4):
        a = j * 0.106
        box(
            n,
            V(p) + [0, a, 0.048],
            (2 * sqrt(0.416**2 - (abs(a) + 0.045) ** 2), 0.103, 0.018),
            c=0.843,
            b=0.002,
        )
    for x in [-0.163, 0.163]:
        box(n, V(p) + [x, 0, 0.072], (0.044, 0.697, 0.031), b=0.004, c=0.568)
    tube(
        n,
        "Reed",
        p
        + V(
            [
                [-0.051, 0, 0.058],
                [-0.048, 0, 0.121],
                [0, 0, 0.139],
                [0.048, 0, 0.121],
                [0.051, 0, 0.058],
            ]
        ),
        0.012,
        0.638,
    )


def door(n, p, angle=0, barred=False):
    # Left pivot. The wall opening is 1.10 by 2.16.
    pivots[n] = (list(p), -angle * pi / 180, -1)
    for j in range(7):
        x = (j + 0.5) * 0.147
        if barred and j in (2, 3, 4):
            for a, b in ((0, 1.286), (1.709, 2.071)):
                box(n, V(p) + [x, 0, 0.5 * (a + b)], (0.143, 0.074, b - a), c=0.773)
            pole(n, "Timber", V(p) + [x, 0, 1.261], V(p) + [x, 0, 1.756], 0.026, 0.434)
        else:
            box(n, V(p) + [x, 0, 1.0355], (0.143, 0.074, 2.071), c=R(0.732, 1))
    for z in [0.173, 1.217, 1.789]:
        box(n, V(p) + [0.508, -0.066, z], (0.971, 0.061, 0.1), c=0.592)
        for x in [0.074, 0.867]:
            pole(n, "Reed", V(p) + [x, -0.107, z], V(p) + [x, -0.031, z], 0.017, 0.334)
    pole(n, "Timber", V(p) + [0, 0, -0.019], V(p) + [0, 0, 2.134], 0.043, 0.613, 14)
    tube(
        n,
        "Reed",
        p
        + V(
            [
                [0.864, -0.029, 1.064],
                [0.858, -0.102, 1.042],
                [0.852, -0.114, 0.922],
                [0.864, -0.024, 0.889],
            ]
        ),
        0.017,
        0.826,
    )


def coat(n, p):
    p = V(p)

    # Long sleeve. Colours wrap around curved cloth, with a continuous chevron.
    def field(t, a, points, scale):
        coords = np.cos(a * 6)
        lane = np.floor((a / tau * 32) % 4).astype(int)
        C = V([RED, CREAM, BLUE, OCHRE])[lane]
        wave = np.mod(t * scale + 0.36 * abs(np.mod(a * 8 / pi, 2) - 1), 1.0)
        C[wave < 0.162] = CREAM
        C[(wave > 0.83) & (wave < 0.918)] = DARK
        C[t < 0.0733] = RED
        C[(t > 0.014) & (t < 0.044)] = OCHRE
        hull(n, "Wool", points, C.reshape(-1, 3))

    a, t = np.meshgrid(np.linspace(0, tau, 99), np.linspace(0, 1, 134))
    w = np.interp(t, [0, 0.379, 0.74, 0.941, 1], [0.339, 0.273, 0.242, 0.269, 0.117])
    d = np.interp(t, [0, 0.379, 0.67, 0.963, 1], [0.213, 0.178, 0.181, 0.129, 0.114])
    w += 0.016 * np.sin(11 * a - 5 * t)
    X = p + np.stack(
        [
            w * np.cos(a),
            d * np.sin(a) + 0.019 * np.sin(9 * a - 5 * t),
            0.423 + 1.047 * t + 0.014 * np.sin(5 * a),
        ],
        2,
    )
    field(t, a, X, 12)
    for j in [-1, 1]:
        tube(n, "Wool", X[0 if j == 1 else -1], 0.0091, CREAM)
        a, t = np.meshgrid(np.linspace(0, tau, 41), np.linspace(0, 1, 77))
        u = 0.094 + 0.041 * t + 0.012 * np.sin(19 * t + 3 * a)
        v = p + np.stack(
            [
                j * (0.484 - 0.297 * t + u * np.cos(a)),
                u * np.sin(a),
                0.848 + 0.493 * t + 0.539 * u * np.cos(a),
            ],
            2,
        )
        field(t, a, v, 6)
        tube(n, "Wool", v[0], 0.006, RED)
    for q in X[0, ::2]:
        pole(n, "Wool", q, q + [R(-0.01, 0.01), 0, R(-0.056, -0.025)], 0.0043, CREAM, 4)


ITEMS = {
    "silver_cup": cup,
    "seal_ring": seal,
    "weighed_silver": bundle,
    "grain_lid": lid,
    "wood_door": door,
    "prison_door": lambda n, p: door(n, p, 0, True),
    "grain_sack": sack,
    "sleeved_coat": coat,
    "spice": lambda n, p: sack(n, p, "spice"),
    "incense": lambda n, p: sack(n, p, "incense"),
    "myrrh": lambda n, p: sack(n, p, "myrrh"),
    "travel_sack": lambda n, p: sack(n, p, "grain", True),
}
