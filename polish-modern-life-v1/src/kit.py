"""Common furniture, contact points and portable props. +Z up. Yaw zero faces -Y."""

from rooms import *
from contextlib import contextmanager

wine = (0.415, 0.093, 0.066)
teal = (0.082, 0.224, 0.231)
blueblack = (0.048, 0.076, 0.105)
honey = (0.905, 0.501, 0.161)
sea = (0.323, 0.532, 0.555)
lightblue = (0.633, 0.747, 0.762)
cream = (0.941, 0.876, 0.728)
forest = (0.107, 0.238, 0.116)
warm = (1, 0.694, 0.349)
cool = (0.726, 0.86, 1.0)
pal = [blue, wine, honey, olive, teal, blueblack, ivory, sea, umber]
lights = []
stands = []
seats = []
details = []


def pose(names, o=(0, 0, 0), a=0, q=(0, 0, 0)):
    m = spin(a) if np.isscalar(a) else a
    for name in names:
        for data in parts[name].values():
            for p, n, _, _, _ in data:
                p[:] = (p - o) @ m.T + q
                n[:] = n @ m.T


@contextmanager
def at(p, yaw=0):
    orig = parts.copy()
    parts.clear()
    yield
    pose(list(parts), a=yaw, q=p)
    for k, d in orig.items():
        for mat, arr in d.items():
            parts[k][mat].extend(arr)


def gbox(n, p, d, c=ivory, mat="Oak", b=0.003, r=0):
    box(n, p, d, c, mat, b, r, 0.119, 0)


def light(p, power=1.741, tint=warm, r=0.294, indirect=0.247):
    lights.append([*p, power, *tint, r, indirect])


def dome(p, power=1.741, tint=warm, drop=0.08):
    x, y, z = p
    pole("Cap", "Steel", p, (x, y, z - drop), 0.018, ink, 10)
    lathe(
        "Shade",
        "Enamel",
        (x, y, z - drop),
        [
            (0.019, 0),
            (0.049, -0.01),
            (0.108, -0.063),
            (0.164, -0.134),
            (0.17, -0.151),
            (0.164, -0.153),
        ],
        teal,
        24,
    )
    pole(
        "Glow",
        "Lamp",
        (x, y, z - drop - 0.154),
        (x, y, z - drop - 0.162),
        0.158,
        tint,
        24,
    )
    light((x, y, z - drop - 0.201), power, tint)


def outlet(p, a=0):
    with at(p, a):
        box("Duplex", (0, 0, 0), (0.06985, 0.009, 0.1143), ivory, "Enamel", 0.003)
        for z in [-0.019, 0.019]:
            box("Duplex", (0, -0.005, z), (0.034, 0.004, 0.03), cream)
            for x in [-0.00635, 0.00635]:
                gbox(
                    "Duplex",
                    (x, -0.0075, z + 0.005),
                    (0.0021, 0.002, 0.008 if x < 0 else 0.0065),
                    ink,
                    "Ink",
                )
            pole(
                "Duplex",
                "Ink",
                (0, -0.007, z - 0.007),
                (0, -0.009, z - 0.007),
                0.0027,
                ink,
            )
        pole("Duplex", "Steel", (0, -0.005, 0), (0, -0.006, 0), 0.0025, iron)


def door(p, a=0, paint=ivory, n="Door"):
    with at(p, a):
        for s in [-1, 1]:
            gbox(n, (s * 0.493, 0, 1.045), (0.071, 0.215, 2.091), cream, "White")
        gbox(n, (0, 0, 2.071), (1.067, 0.216, 0.078), cream, "White")
        box(n, (0, 0, 1.016), (0.9144, 0.044, 2.032), paint, "White", 0.005)
        for s in [-1, 1]:
            for z, h in [(0.539, 0.697), (1.482, 0.844)]:
                for x in [-0.201, 0.201]:
                    gbox(
                        n,
                        (x, 0.024 * s, z),
                        (0.341, 0.009, h),
                        V(paint) * 0.744,
                        "White",
                    )
                    gbox(
                        n, (x, 0.032 * s, z), (0.311, 0.011, h - 0.033), paint, "White"
                    )
            pole(
                n,
                "Steel",
                (-0.373, 0.021 * s, 0.96),
                (-0.373, 0.056 * s, 0.96),
                0.034,
                iron,
                16,
            )
            pole(
                n,
                "Steel",
                (-0.373, 0.062 * s, 0.96),
                (-0.26, 0.062 * s, 0.96),
                0.014,
                brass,
            )


def sash(p, a=0, dim=(0.8128, 1.2192), pane="Pane"):
    w, h = dim
    with at(p, a):
        for x in [-w / 2, w / 2]:
            gbox("Trim", (x, 0, h / 2), (0.066, 0.203, h + 0.06), cream, "White")
        for z in [0, h / 2, h]:
            gbox("Trim", (0, 0, z), (w, 0.177, 0.041), cream, "White")
        gbox("Sill", (0, -0.063, -0.032), (w + 0.156, 0.303, 0.052), ivory, "White")
        if pane:
            gbox("Window frame", (0, 0.012, h / 2), (w, 0.009, h), lightblue, pane)


def shell(w, d, h=3.04, tone=(0.74, 0.777, 0.718), tile=True, win=True):
    a, b = w / 2, d / 2
    if tile:
        gbox("Floor", (0, 0, -0.05), (w, d, 0.1), (0.482, 0.518, 0.5), "Enamel")
        for x in np.arange(-a, a, 0.608):
            gbox("Joint", (x, 0, 0.00072), (0.003, d, 0.0013), grey, "Wall", 0.0002)
        for y in np.arange(-b, b, 0.608):
            gbox("Joint", (0, y, 0.00072), (w, 0.003, 0.0013), grey, "Wall", 0.0002)
    else:
        planked("Floor", -a, a, -b, b)
    gbox("Ceiling", (0, 0, h + 0.05), (w, d, 0.1), 0.916, "Wall")
    for s in [-1, 1]:
        wall("Room", -a, a, b * s, z1=h, tint=tone)
        wall("Room", -b, b, a * s, True, z1=h, tint=tone)
    door((a - 1, -b + 0.04, 0), pi, lightblue)
    outlet((-a + 0.08, 1, 0.356), pi / 2)
    outlet((a - 1.431, b - 0.079, 0.356))
    if win:
        for y in np.arange(-b + 1.34, b - 0.49, 1.53):
            sash((-a + 0.173, y, 0.939), pi / 2)
            light((-a + 0.318, y, 1.61), 0.752, cool, 0.574, 0.117)


def desk(p, w=1.42, d=0.744, metal=False, a=0):
    with at(p, a):
        box("Desk", (0, 0, -0.024), (w, d, 0.048), 0.872, "Pine", 0.009)
        gbox("Desk", (0, 0, -0.062), (w - 0.117, d - 0.152, 0.061), 0.42, "Oak")
        for x in [-w / 2 + 0.079, w / 2 - 0.079]:
            for y in [-d / 2 + 0.071, d / 2 - 0.071]:
                pole(
                    "Table supports",
                    "Steel" if metal else "Oak",
                    (x, y, -p[2]),
                    (x, y, -0.087),
                    0.021,
                    grey if metal else 0.627,
                    9,
                    0.032,
                )


def seat(p, a=0, w=0.49, tint=teal, mark=True, school=False):
    x, y = p
    if mark:
        seats.append([x, y, 0.452, round(a * 180 / pi, 4)])
    with at((x, y, 0), a):
        for s in [-1, 1]:
            for t in [-1, 1]:
                pole(
                    "Chair posts",
                    "Steel" if school else "Oak",
                    (s * (w / 2 - 0.045), t * 0.191, 0),
                    (s * (w / 2 - 0.064), t * 0.167, 0.424),
                    0.016,
                    ink if school else 0.721,
                    8,
                    0.023,
                )
            pole(
                "Chair posts",
                "Steel" if school else "Oak",
                (s * (w / 2 - 0.053), 0.18, 0.413),
                (s * (w / 2 - 0.053), 0.227, 0.878),
                0.022,
                grey if school else 0.631,
                8,
            )
        box(
            "Seat",
            (0, 0, 0.425),
            (w, 0.425, 0.054),
            tint,
            "Enamel" if school else "Canvas",
            0.021,
            0,
            0.12,
        )
        box(
            "Seat",
            (0, 0.23, 0.741),
            (w, 0.06, 0.281),
            tint,
            "Enamel" if school else "Canvas",
            0.027,
            axis(-0.097),
            0.074,
        )
        if not school:
            for x1 in [-w / 2 + 0.033, w / 2 - 0.033]:
                gbox("Armrest", (x1, 0, 0.649), (0.043, 0.406, 0.045), 0.579, "Pine")
                pole(
                    "Armrest",
                    "Steel",
                    (x1, -0.15, 0.429),
                    (x1, -0.15, 0.647),
                    0.013,
                    grey,
                    7,
                )


def book(p, a=0, n="Reader", col=teal):
    with at(p, a):
        for z in [0.003, 0.036]:
            gbox(n, (0, 0, z), (0.174, 0.237, 0.006), col, "Knit", 0.001)
        gbox(n, (0, 0, 0.019), (0.168, 0.229, 0.031), ivory, "Cotton")
        gbox(n, (-0.086, 0, 0.02), (0.01, 0.237, 0.039), col, "Knit")
        gbox(n, (0.03, -0.063, 0.015), (0.012, 0.156, 0.002), wine, "Cotton")


def pen(p, a=0, n="Pen"):
    with at(p, a):
        pole(n, "Enamel", (-0.07, 0, 0.005), (0.071, 0, 0.005), 0.005, blueblack, 9)
        pole(n, "Steel", (0.069, 0, 0.005), (0.083, 0, 0.005), 0.005, brass, 8, 0.001)
        gbox(n, (-0.045, 0, 0.011), (0.041, 0.002, 0.002), iron, "Steel")


def mug(p, a=0, col=wine, n="Mug"):
    with at(p, a):
        lathe(
            n,
            "Enamel",
            (0, 0, 0),
            [
                (0.001, 0),
                (0.036, 0),
                (0.044, 0.006),
                (0.05, 0.104),
                (0.048, 0.108),
                (0.044, 0.108),
                (0.04, 0.008),
                (0.001, 0.008),
            ],
            col,
            32,
        )
        tube(
            n,
            "Enamel",
            [
                (0.045 + 0.041 * cos(u), 0, 0.054 + 0.036 * sin(u))
                for u in np.linspace(-1.672, 1.682, 14)
            ],
            0.007,
            col,
            8,
        )
        pole(
            n, "Enamel", (0, 0, 0.073), (0, 0, 0.075), 0.043, (0.099, 0.043, 0.012), 32
        )


def bottle(p, n="Bottle"):
    lathe(
        n,
        "Steel",
        p,
        [
            (0.001, 0),
            (0.036, 0),
            (0.041, 0.008),
            (0.041, 0.164),
            (0.023, 0.209),
            (0.022, 0.23),
            (0.001, 0.23),
        ],
        sea,
        23,
    )
    pole(n, "Enamel", V(p) + [0, 0, 0.226], V(p) + [0, 0, 0.252], 0.026, blueblack, 16)


def keys(p, a=0, n="Keys"):
    with at(p, a):
        ring(n, "Steel", (0, 0, 0.003), 0.018, iron, 0.002)
        for i, t in enumerate([-0.283, 0.53]):
            with at((0, 0, 0.002 + 0.003 * i), t):
                gbox(n, (0.027, 0, 0.002), (0.026, 0.021, 0.003), brass, "Steel")
                gbox(n, (0.054, 0, 0.002), (0.046, 0.006, 0.003), brass, "Steel")
                for j in range(5):
                    gbox(
                        n,
                        (0.056 + j * 0.004, -0.003, 0.002),
                        (0.003, R(0.006, 0.014), 0.003),
                        brass,
                        "Steel",
                    )


def bag(p, a=0, n="Tote", col=wine):
    with at(p, a):
        rounded(n, "Canvas", (0, 0, 0.168), (0.386, 0.156, 0.329), col, ex=0.287)
        for s in [-1, 1]:
            tube(
                n,
                "Knit",
                [
                    (0.126 * cos(t), s * 0.061, 0.263 + 0.231 * sin(t))
                    for t in np.linspace(0, pi, 21)
                ],
                0.011,
                umber,
                7,
            )
            gbox(
                n, (0, s * 0.079, 0.135), (0.225, 0.007, 0.172), V(col) * 0.849, "Knit"
            )
            for x in [-0.121, 0.121]:
                pole(
                    n,
                    "Steel",
                    (x, s * 0.059, 0.261),
                    (x, s * 0.084, 0.261),
                    0.01,
                    brass,
                    10,
                )


def tissue(p, a=0, n="Tissue"):
    with at(p, a):
        gbox(n, (0, 0, 0.049), (0.208, 0.124, 0.098), sea, "Cotton")
        gbox(n, (0, 0, 0.099), (0.149, 0.019, 0.001), ink, "Cotton")
        u, v = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(0, 1, 12))
        fabric(
            n,
            np.stack(
                [
                    0.07 * u,
                    v * (0.016 * np.sin(11 * u + 3 * v) - 0.024 * v),
                    0.099 + v * (0.047 + 0.035 * u**2 + 0.013 * np.cos(7 * u)),
                ],
                2,
            ),
            "Cotton",
            cream,
        )


def blooms(p, scale=1, n="Posy", vessel=True, tone=ivory):
    if vessel:
        lathe(
            n,
            "Enamel",
            p,
            V(
                [
                    (0.002, 0),
                    (0.071, 0),
                    (0.091, 0.058),
                    (0.088, 0.148),
                    (0.056, 0.207),
                    (0.052, 0.239),
                    (0.048, 0.243),
                    (0.044, 0.187),
                ]
            )
            * scale,
            teal,
            20,
        )
    for i in range(12):
        a = i * 2.399
        r = R(0.04, 0.161)
        end = V(p) + V([r * cos(a), r * sin(a), R(0.313, 0.49) - r * 0.35]) * scale
        root = V(p) + V([0.014 * cos(a), 0.014 * sin(a), 0.196]) * scale
        if not vessel:
            root = V(p) + [0, 0, 0.001]
        pole(n, "Leaf", root, end, 0.003 * scale, forest, 5)
        for j in range(2):
            base = root + (end - root) * (0.27 + 0.31 * j)
            q = a + j * 2.1
            pts = (
                V(
                    [
                        [0, 0, 0],
                        [0.03, 0.023, 0.041],
                        [0.081, 0, 0.086],
                        [0.04, -0.02, 0.057],
                        [0.026, 0, 0.05],
                    ]
                )
                @ spin(q).T
                * scale
                + base
            )
            add(
                n,
                "Leaf",
                pts,
                [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]],
                pts[:, :2],
                V(olive) * R(0.48, 0.94),
            )
        rot = spin(a) @ roll(R(0.27, 1.361))
        for k in range(6):
            pts = (
                V(
                    [
                        [0, 0, 0],
                        [0.02, 0.013, 0.005],
                        [0.047, 0.009, 0.024],
                        [0.049, -0.008, 0.03],
                        [0.021, -0.016, 0.008],
                        [0.022, 0, 0.004],
                    ]
                )
                @ (rot @ spin(k * pi / 3)).T
                * scale
                + end
            )
            add(
                n,
                "Cotton",
                pts,
                [[0, 1, 5], [1, 2, 5], [2, 3, 5], [3, 4, 5], [4, 0, 5]],
                pts[:, :2],
                tone if i % 4 else honey,
            )
        pole(n, "Knit", end, end + rot @ [0, 0, 0.013 * scale], 0.011 * scale, honey, 6)


def scatter(x, y, z):
    book((x - 0.327, y - 0.063, z), -0.207)
    pen((x - 0.203, y - 0.013, z), 1.791)
    mug((x + 0.354, y - 0.043, z), 0.37)
    keys((x + 0.121, y - 0.174, z), -0.274)
    bottle((x + 0.447, y + 0.103, z))
    tissue((x - 0.034, y + 0.126, z), -0.071)
    details.extend(["Reader", "Pen", "Mug", "Keys", "Bottle", "Tissue"])


def still_life(p):
    x, y, z = p
    desk(p, 1.157, 0.583)
    scatter(*p)
    bag((x - 0.103, y - 0.142, 0.001), 0.277)
    details.append("Tote")


def print_art(p, a=0):
    with at(p, a):
        gbox("Still", (0, 0, 0), (0.818, 0.042, 0.589), 0.41, "Oak")
        gbox("Still", (0, -0.023, 0), (0.773, 0.01, 0.541), cream, "Wall")
        x, z = np.meshgrid(np.linspace(-1, 1, 42), np.linspace(-1, 1, 31))
        phase = (p[0] + p[1]) * 1.541
        y = (
            np.sin(x * 4 + 0.96 + phase) * 0.29
            + 0.15 * np.cos(9 * x)
            + 0.06 * np.sin(x * 17)
        )
        tone = lightblue * (1 - 0.39 * z[:, :, None]) + np.exp(
            -((x - 0.54 * sin(phase)) ** 2 + (z - 0.467) ** 2) * 28
        )[:, :, None] * [0.37, 0.18, -0.14]
        tone[z < y - 0.11] = blue if sin(phase) > -0.13 else umber
        tone[z < -0.613 + 0.21 * np.sin(3 * x + phase)] = (
            olive if cos(phase) < 0.31 else sea
        )
        fabric(
            "Still", np.stack([x * 0.319, 0 * x - 0.03, z * 0.202], 2), "Cotton", tone
        )
