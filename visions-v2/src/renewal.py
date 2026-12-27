"""Regenerate only the selected local meshes after building the reference."""

from plumes import *


def discard(s, *names):
    for n, k in list(s.parts):
        if n.startswith(names):
            del s.parts[n, k]


def streaks(s):
    discard(s, "Falling")
    for j in range(19):
        n = "Falling" + str(j)
        s.ball(n, [0.0, 0.0, 0.0], [0.239] * 3, IVORY, 14, PURE)
        # Trail follows the velocity projected onto the XZ plane.
        a, t = np.meshgrid(lin(0, 2 * pi, 9), lin(0, 1, 11))
        length = 3.97 + 1.33 * sin(j * 3.62)
        radius = 0.099 * (1 - t * 0.997) ** 1.85
        step = xyz(radius * cos(a), radius * sin(a), 0.103 + t * length)
        drift = 0.851 * length / (10.217 + 3.53 * sin(j * 5.47))
        step += t[..., None] * (
            V([drift if j % 2 == 0 else -drift, 0, 0]) @ yaw(-0.52 * j)
        )
        s.grid(n, HALO, step, a, t, IVORY * (1 - 0.81 * t[..., None]))


def revise(s):
    if s.key == "doors":
        streaks(s)
    if s.key == "court":
        from hearth import torrent

        discard(
            s,
            "Bright ground",
            "Glory",
            "Arch of light",
            "Light shafts",
            "Torrent",
            "Tongues",
            "Burning wheel",
        )
        torrent(s)

    s.renew = True
    if s.key in ("court", "six", "four", "visit", "deep"):
        s.bones = []
        s.feathers = []
    if s.key == "court":
        discard(s, "Flank")
        for suffix in ["east", "west"]:
            shrouded(s, "Flank_" + suffix)
    if s.key == "six":
        discard(s, "Seraph", "Roundel")
        shrouded(s, "Seraph")
    if s.key == "deep":
        discard(s, "Wild")
        from pelage import populate

        populate(s)
    if s.key == "four":
        living(s)
    if s.key == "visit":
        discard(s, "Epiphany")
        from hearth import plumage

        n = "Epiphany"
        s.robe(n, [0.0, 0.0, -2.106], 3.587, True)
        for sign in [-1, 1]:
            s.wing(
                n,
                "messenger",
                [sign * 0.357, 0.226, 0.736],
                sign,
                0.116,
                1.119,
                V([*PEARL[:3], IVORY * 0.694]),
                0.134,
            )
        plumage(s, n, V([0, -0.149, 1.184]), [0.317, 0.272, 0.414], IVORY, 20)


def shrouded(s, n):
    # Central robed vertical with two pairs clasped over head and feet.
    from hearth import plumage

    s.cloth(
        n,
        V([0.0, 0.0, -1.358]),
        1.769,
        [
            (0.01, 0.133, 0.097, 0, 0.037),
            (0.134, 0.137, 0.097, 0, 0.024),
            (0.413, 0.111, 0.083, 0.0, 0.012),
            (0.637, 0.096, 0.084, 0, 0.0),
            (0.809, 0.133, 0.067, 0, 0.0),
            (0.97, 0.064, 0.071, 0, 0),
            (1.0, 0.051, 0.041, 0, 0),
        ],
        IVORY,
    )
    s.ball(n, [0.0, 0.0, 0.392], [0.149, 0.146, 0.178], IVORY, 16, CLOTH)
    for sign in [-1, 1]:
        s.ball(
            n, [0.081 * sign, -0.016, -1.289], [0.075, 0.09, 0.098], BRASS, 12, CLOTH
        )
        for label, anchor, angle, scale, sweep in [
            ("flight", [0.14 * sign, 0.084, 0.136], 0.132, 1.101, 0.152),
            (
                "feet",
                [0.126 * sign, -0.361 - 0.064 * sign, -0.026],
                -1.667,
                0.763,
                -0.156,
            ),
            ("veil", [0.198 * sign, -0.252 + 0.041 * sign, 0.09], 1.892, 0.401, -0.112),
        ]:
            pal = V(
                [
                    [0.297, 0.084, 0.028],
                    [0.552, 0.195, 0.056],
                    [0.784, 0.401, 0.138],
                    [0.841, 0.576, 0.227],
                ]
            )
            s.wing(n, label, anchor, sign, angle, scale, pal, sweep)
    plumage(s, n, V([0.0, 0.818, 0.11]), [1.624, 0.346, 1.801], IVORY, 27)


def countenance(s):
    # Four angular profiles on ONE periodic surface. No separate crania.
    n = "Creature"
    origin = V([0.0, 0.0, 3.294])
    u = 160
    v = 66
    a, b = np.meshgrid(lin(-pi, pi, u)[:-1], lin(-pi / 2, pi / 2, v)[1:-1])
    phi = np.floor((a + pi / 4) / (pi / 2)).astype(int)
    l = (a - phi * pi / 2) / (pi / 4)
    z = sin(b)

    def bulge(x, y, w, h):
        return np.exp(-(((np.abs(l) - x) / w) ** 2) - ((z - y) / h) ** 2)

    def choose(a, b, c, d):
        return np.choose(phi % 4, [a, b, c, d])

    # Human brow and nose, bovine forehead, hooked beak and feline muzzle.
    over = choose(
        0.091 * bulge(0, -0.05, 0.188, 0.358) + 0.038 * bulge(0.47, 0.33, 0.29, 0.168),
        0.219 * bulge(0, -0.26, 0.596, 0.377)
        + 0.107 * bulge(0.48, -0.408, 0.234, 0.235)
        + 0.063 * bulge(0.66, 0.334, 0.2, 0.323),
        0.359 * bulge(0, -0.156, 0.29, 0.25) + 0.126 * bulge(0, 0.039, 0.553, 0.271),
        0.159 * bulge(0.22, -0.29, 0.367, 0.267)
        + 0.092 * bulge(0.409, 0.34, 0.28, 0.21)
        + 0.06 * bulge(0.63, 0.024, 0.239, 0.224),
    )
    outline = np.where(
        abs(l) < 0.78,
        1.0,
        np.cos(np.clip((abs(l) - 0.78) / 0.22, 0, 1) * pi * 0.5) ** 2,
    )
    eye = bulge(0.435, 0.15, 0.183, 0.109)
    nose = bulge(0, -0.183, 0.214, 0.101)
    corner = bulge(0.19, -0.439, 0.288, 0.049)
    w = cos(b) ** 0.746 * (0.393 + outline * (over - 0.047 * eye - 0.022 * corner))
    p = xyz(
        w * sin(a),
        -w * cos(a),
        z * 0.496 - 0.132 * (phi % 4 == 2) * outline * bulge(0, -0.358, 0.229, 0.206),
    )
    color = (IVORY * 0.493 + BRASS * 0.22) * (
        1 - 0.84 * eye - 0.686 * corner - 0.754 * nose
    )[..., None]
    p = np.vstack([p.reshape(-1, 3), [0, 0, -0.496], [0, 0, 0.496]]) + origin
    color = np.vstack([color.reshape(-1, 3), IVORY * 0.54, IVORY * 0.54])
    # Wrap the meridian explicitly and weld both poles.
    j = np.arange(u * len(b)).reshape(-1, u)
    i = j[:-1].ravel()
    r = np.roll(j, -1, axis=1)
    f = np.vstack(
        [
            np.column_stack(t)
            for t in (
                (i, r[:-1].ravel(), i + u),
                (i + u, r[:-1].ravel(), r[1:].ravel()),
                (j[0], np.full(u, len(p) - 2), r[0]),
                (j[-1], r[-1], np.full(u, len(p) - 1)),
            )
        ]
    )
    normal = np.zeros_like(p)
    a, b, c = p[f].transpose(1, 0, 2)
    d = np.cross(b - a, c - a)
    for i in range(3):
        np.add.at(normal, f[:, i], d)
    s.add(n, 28, (np.column_stack([p, unit(normal), p[:, :2], color]), f))
    for sign in [-1, 1]:
        s.bar(
            n,
            [0.184, sign * 0.243, 3.566],
            [0.218, sign * 0.361, 3.831],
            0.054,
            BRASS,
            BRONZE,
            13,
            0.002,
        )
        s.bar(
            n,
            [-0.102, sign * 0.257, 3.567],
            [-0.181, sign * 0.299, 3.691],
            0.082,
            IVORY,
            CLOTH,
            13,
            0.018,
        )


def living(s):
    from hearth import plumage

    discard(s, "Creature", "Rims")
    n = "Creature"
    s.cloth(
        n,
        [0, 0, 0.411],
        2.673,
        [
            (0, 0.126, 0.136, 0, 0),
            (0.191, 0.143, 0.125, 0, 0.021),
            (0.56, 0.091, 0.091, 0, 0),
            (0.832, 0.179, 0.155, 0, 0),
            (0.916, 0.138, 0.097, 0, 0),
            (1.0, 0.053, 0.081, 0, 0),
        ],
        AZURE,
    )
    old = {k: len(v) for k, v in s.parts.items()}
    countenance(s)
    for k, parts in s.parts.items():
        for p, f in parts[old.get(k, 0) :]:
            p[:, :3] = (p[:, :3] - [0, 0, 3.294]) * 0.762 + [0, 0, 3.215]
    plumage(s, n, V([0.0, 0.916, 3.235]), [1.526, 0.456, 2.176], IVORY, 27)
    for sign in (-1, 1):
        s.wing(
            n, "raised", [sign * 0.301, 0.115, 2.683], sign, 0.444, 1.107, PEARL, 0.118
        )
        s.wing(
            n,
            "cover",
            [sign * 0.336, -0.311, 2.477],
            sign,
            -1.291,
            0.763,
            NIGHT,
            -0.126,
        )
        s.bar(
            n,
            [sign * 0.171, 0, 0.739],
            [sign * 0.171, -0.037, 0.186],
            0.08,
            BRASS,
            BRONZE,
        )
        s.ball(
            n, [0.171 * sign, -0.089, 0.102], [0.116, 0.196, 0.101], BRASS, 14, BRONZE
        )
        p = V([sign * 2.479, 0.127, 1.225])
        for radius, incline in [(1.122, 0), (0.951, 1.076)]:

            def rim(a, r):
                return p + xyz(
                    cos(a) * r, sin(a) * r * sin(incline), sin(a) * r * cos(incline)
                )

            a, b = np.meshgrid(lin(0, 2 * pi, 142), lin(0, 2 * pi, 12))
            s.grid(
                "Rims",
                GOLD,
                rim(a, radius + 0.072 * cos(b))
                + xyz(0, -0.072 * sin(b) * cos(incline), 0.072 * sin(b) * sin(incline)),
                a,
                b,
                BRASS,
            )
            for t in lin(0, 2 * pi, 26)[:-1]:
                c = rim(t, radius) + V([0, -0.068 * cos(incline), 0.068 * sin(incline)])
                s.ball("Rims", c, [0.092, 0.061, 0.069], IVORY, 10, FLAT)
                s.ball("Rims", c - [0, 0.044, 0], [0.051, 0.029, 0.05], TEAL, 10, FLAT)
                s.ball("Rims", c - [0, 0.065, 0], [0.023, 0.014, 0.032], INK, 10, FLAT)
                s.ball("Rims", c + [-0.008, -0.077, 0.017], [0.008] * 3, IVORY, 6, PURE)
