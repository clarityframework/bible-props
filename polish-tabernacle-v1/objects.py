"""Small-scale surface, landscape and flame patterns."""

from atelier import *


def floor(s, w, d, y=0, m="road"):
    with s.item("floor", (0, y, 0), role="ground"):
        s.box([0, 0, -0.135], [w, d, 0.27], m)


def distant(s, y, width=160):
    with s.item("ridge", (0, y, 0), role="terrain"):
        x = np.linspace(-width, width, 331)
        z = (
            5.7
            + 2.31 * np.cos(0.117 * x)
            + 1.9 * np.sin(0.173 * x)
            + 0.321 * np.sin(0.53 * x)
            + 0.27 * np.sin(0.73 * x)
            + s.rng.random(len(x)) * 0.36
        )
        a = np.linspace(0, 1, 24)[:, None]
        s.panel(
            np.stack(
                [
                    x + 0 * a,
                    12 * a + 0.1 * z + s.rng.random((24, len(x))) * 0.44,
                    a * (z + 0.32 * np.sin(a * 26 + x * 0.12)) + 0.0002,
                ],
                2,
            ),
            "farbank",
        )


def slab(s, name, at, size, mat="stone", yaw=0, edge=0.018):
    with s.item(name, at, yaw):
        s.block([0, 0, size[2] * 0.5], size, mat, edge)


def flame(s, name, p, h, w):
    with s.item(name, p, role="fire"):
        t = np.linspace(0, 1, 14)[:, None]
        a = np.linspace(0, 2 * pi, 18)[None, :]
        r = w * np.sin(pi * t) ** 0.64 * (1.49 - 1.26 * t)
        s.panel(
            np.stack(
                [
                    r * np.cos(a) + w * t * np.cos(7 * t),
                    r * np.sin(a) - w * 0.42 * t * t,
                    h * t + 0 * a,
                ],
                2,
            ),
            "lamp",
            True,
        )
    s.wave.append(name)
    s.lamps.append(V(p) + Z * h * 0.67)


def chips(s, name, origin, count, xextent, yextent, radius):
    with s.item(name, origin, role="gravel"):
        for i in range(count):
            r = radius * s.rng.uniform(0.12, 1) ** 2
            x = s.rng.uniform(-xextent, xextent)
            y = s.rng.uniform(-yextent, yextent)
            h = r * s.rng.uniform(0.22, 0.54)
            s.oval(
                [x, y, h],
                [r, r * 0.71, h],
                ["cobble", "stone", "basalt", "chalk"][i % 4],
                rz(2.46 * i),
                n=9,
                b=6,
                power=0.77,
            )


CUBIT = 0.4572
SURF.update(enamel=("c59455", 0.61, 1.22), throat=("ab632f", 0.64, 1.4))
SURF.update(
    fired=("185189", 0.39, 1.04),
    turquoise=("237c81", 0.436, 1.2),
    teal=("2e635f", 0.78, 1.3),
    deepblue=("183760", 0.81, 1.24),
    ochre=("bc7f3b", 0.9, 1.1),
    mortar=("163544", 0.96, 1.3),
    goat=("51392c", 0.93, 1.8),
    scarlet=("97352c", 0.81, 0.72),
    brasswork=("ca872c", 0.45, 1.05),
)
METAL["brasswork"] = 0.79


def valance(s, w, h, colour, depth=0.08, base=0.03):
    x = np.linspace(-w / 2, w / 2, 77)[None, :]
    v = np.linspace(0, 1, 12)[:, None]
    crease = np.sin(x * 11 + v * 0.5) + 0.38 * np.sin(x * 21 - 0.4 * v)
    s.panel(
        np.stack(
            [
                x + 0 * v,
                depth * crease * (1 - 0.3 * v),
                base + (h - base) * v + 0.016 * np.sin(7 * x) * (1 - v),
            ],
            2,
        ),
        colour,
    )


def roof(s, x, y, angle, index):
    with s.item(
        "goat-hair-" + str(index),
        [x, y, 0],
        angle,
        0.959 + 0.146 * sin(index * 2.91),
        "tent",
    ):
        for i in [-1, 1]:
            s.rod([0, i * 1.098, 0], [0, i * 1.098, 2.1], 0.044, "acacia")
            for j in [-1, 1]:
                s.rod(
                    [i * 1.527, j * 1.1, 0], [i * 1.527, j * 1.1, 1.29], 0.031, "acacia"
                )
                s.rod(
                    [i * 1.52, j * 1.1, 1.26],
                    [i * 2.018, j * 1.431, 0.019],
                    0.009,
                    "rope",
                    6,
                )
        for j in [-1, 1]:
            a, t = np.meshgrid(np.linspace(0, 1, 9), np.linspace(-1, 1, 13))
            surface = np.stack(
                [
                    j * a * 1.57,
                    t * 1.157,
                    2.1
                    - 0.826 * a
                    - 0.16 * np.sin(pi * a)
                    - 0.092 * (1 - t * t)
                    + 0.026 * np.sin(t * 13 + j * a),
                ],
                2,
            )
            s.panel(surface, "goat" if index % 3 else "kersey")
            line = surface[:, -1]
            s.panel([line, line * [1, 1, 0] + Z * 0.087], "umber")
            s.panel([surface[-1], surface[-1] * [1, 1, 0] + Z * 0.031], "goat")
            s.panel([surface[0, 3:], surface[0, 3:] * [1, 1, 0] + Z * 0.064], "goat")


def encampment(s):
    with s.item("enclosure", role="screen"):
        for x, y, dx, dy, n in [
            (-25, 0, 0, 5, 20),
            (25, 0, 0, 5, 20),
            (-25, 100, 5, 0, 10),
            (-25, 0, 5, 0, 10),
        ]:
            for j in range(n):
                p = V([(x + j * dx) * CUBIT, (y + j * dy) * CUBIT, 0])
                s.rod(p + Z * 0.167, p + Z * 5 * CUBIT, 0.064, "acacia")
                s.rod(p, p + Z * 0.167, 0.089, "bronze")
                s.oval(p + Z * 5 * CUBIT, [0.092, 0.092, 0.069], "silver")
                u, v = np.meshgrid(np.linspace(0, 1, 16), np.linspace(0, 1, 8))
                f = (
                    np.stack(
                        [
                            u * dx * CUBIT,
                            u * dy * CUBIT,
                            v * (5 * CUBIT - 0.062 * np.sin(pi * u)) + 0.079 * (1 - v),
                        ],
                        2,
                    )
                    + p
                )
                f += np.sin(u * pi * 6 + v * 0.26)[:, :, None] * V([dy, -dx, 0]) * 0.008
                s.panel(f, "purple" if y == 0 and dx and 3 <= j < 7 else "linen")
    with s.item("dwelling", [0, CUBIT * 52, 0], role="tent"):
        for sign in [-1, 1]:
            s.block(
                [sign * 5 * CUBIT, 15 * CUBIT, 5 * CUBIT],
                [0.08, 30 * CUBIT, 10 * CUBIT],
                "acacia",
            )
            for j in range(7):
                s.rod(
                    [sign * 3.56, j * 2.193, 0.018],
                    [sign * 5.1 * CUBIT, j * 2.193, 4.58],
                    0.016,
                    "rope",
                )
        s.block([0, 15 * CUBIT, CUBIT * 10 + 0.064], [4.739, 30 * CUBIT, 0.128], "goat")
        valance(s, CUBIT * 10, CUBIT * 10, "madder")
        for j in range(5):
            s.rod(
                [(j - 2) * 1.109, -0.175, 0],
                [(j - 2) * 1.109, -0.175, 10 * CUBIT],
                0.066,
                "gold",
                14,
            )
    with s.item("copper-altar", [0, CUBIT * 21, 0]):
        s.block([0, 0, 1.5 * CUBIT], [5 * CUBIT, 5 * CUBIT, 3 * CUBIT], "bronze")
        for i in [-1, 1]:
            for j in [-1, 1]:
                s.block(
                    [i * 2.27 * CUBIT, j * 2.27 * CUBIT, 3.11 * CUBIT],
                    [0.166, 0.166, 0.14],
                    "bronze",
                )


def curtain(s, width, height):
    with s.item("woven-screen", [0, 20 * CUBIT, 0], role="screen"):
        woven(s, width - 0.261, height - 0.031)
        for i in (-1.5, -0.5, 0.5, 1.5):
            x = i * (width - 0.595) / 3
            s.rod([x, -0.225, 0.134], [x, -0.225, height - 0.018], 0.072, "gold", 21)
            s.rod([x, -0.225, 0], [x, -0.225, 0.134], 0.102, "silver", 15)
            s.ring([x, -0.225, height - 0.112], Z, 0.077, 0.027, "gold")


def chamber(s):
    w, h = 10 * CUBIT, 10 * CUBIT
    floor(s, w + 0.6, 30 * CUBIT, 15 * CUBIT, "dust")
    with s.item("sides", role="structure"):
        for sign in [-1, 1]:
            for j in range(20):
                s.block(
                    [sign * (5 * CUBIT + 0.07), 1.5 * CUBIT * (j + 0.5), 5 * CUBIT],
                    [0.14, 1.5 * CUBIT - 0.002, 10 * CUBIT],
                    "brasswork",
                    0.008,
                )
                for z in [0.23, 2.845, 4.21]:
                    s.rod(
                        [sign * (5 * CUBIT - 0.084), 1.5 * CUBIT * (j + 0.5), z],
                        [sign * 5 * CUBIT, 1.5 * CUBIT * (j + 0.5), z],
                        0.043,
                        "gold",
                    )
            for j in range(5):
                z = 0.42 + j * 0.941
                s.rod(
                    [sign * (5 * CUBIT - 0.051), 0, z],
                    [sign * (5 * CUBIT - 0.051), 30 * CUBIT, z],
                    0.05,
                    "gold",
                )
        s.block([0, 15 * CUBIT, h + 0.029], [w, 30 * CUBIT, 0.058], "headcloth")
    curtain(s, w, h)


def lampstand(s, key, p, angle=0, moving=True):
    # Horizontal line through seven oil bowls, in a vertical plane.
    H = 1.526
    with s.item(key, p, angle):
        s.spin(
            [0, 0, 0],
            Z,
            [
                (0, 0),
                (0, 0.205),
                (0.038, 0.205),
                (0.057, 0.164),
                (0.122, 0.118),
                (0.135, 0.085),
                (0.221, 0.049),
                (0.305, 0.026),
                (H - 0.082, 0.026),
                (H - 0.082, 0),
            ],
            "gold",
            22,
        )
        for z in (0.33, 0.55, 0.79, 1.03, 1.228):
            s.spin(
                [0, 0, z],
                Z,
                [
                    (-0.052, 0.024),
                    (-0.01, 0.049),
                    (0.016, 0.046),
                    (0.025, 0.036),
                    (0.069, 0.028),
                ],
                "gold",
                16,
            )
        for i in range(-3, 4):
            x = i * 0.183
            if i:
                z = 1.29 - 0.24 * abs(i)
                ts = np.linspace(0, pi * 0.5, 20)
                s.line(
                    [[x * sin(t), 0, z + (H - 0.078 - z) * (1 - cos(t))] for t in ts],
                    0.019,
                    "gold",
                    10,
                )
            s.spin(
                [x, 0, H],
                Z,
                [
                    (-0.106, 0),
                    (-0.106, 0.031),
                    (-0.09, 0.026),
                    (-0.067, 0.026),
                    (-0.044, 0.059),
                    (-0.021, 0.067),
                    (-0.017, 0),
                ],
                "gold",
                20,
            )
            for k in range(6):
                a = k * 2 * pi / 6
                s.oval(
                    [x + 0.04 * cos(a), 0.04 * sin(a), H - 0.063],
                    [0.012, 0.018, 0.037],
                    "gold",
                    rz(a) @ ry(0.603),
                    n=9,
                    b=6,
                )
            s.rod([x, 0, H - 0.018], [x, 0, H], 0.006, "char", 8)
            if not moving:
                s.oval([x, 0, H + 0.024], [0.013, 0.013, 0.026], "lamp", n=10, b=6)
    for j in range(7):
        at = V(p) + rz(np.deg2rad(angle)) @ V([(j - 3) * 0.183, 0, H])
        if moving:
            flame(s, key + "-light" + str(j), at, 0.059, 0.011)
        elif j == 3:
            s.lamps.append(at + Z * 0.056)


def tray(s):
    with s.item("gold-table", [1.368, 5.09, 0], -90):
        for i in [-1, 1]:
            for j in [-1, 1]:
                x = i * (CUBIT - 0.049)
                y = j * (0.5 * CUBIT - 0.049)
                s.rod([x, y, 0], [x, y, 1.5 * CUBIT - 0.048], 0.037, "gold", 18)
                s.ring([x, y, 0.487], Z, 0.037, 0.007, "gold")
        s.block([0, 0, 1.5 * CUBIT - 0.024], [CUBIT * 2, CUBIT, 0.048], "gold", 0.006)
        for i in [-1, 1]:
            for j in range(6):
                s.oval(
                    [
                        i * 0.217 + 0.007 * sin(j * 2),
                        0.008 * cos(1.4 * j),
                        1.5 * CUBIT + 0.022 + 0.044 * j,
                    ],
                    [0.147, 0.158, 0.022],
                    "loaf",
                    rz(0.31 * j),
                    n=26,
                    b=10,
                    power=0.67,
                )
            s.spin(
                [0, i * 0.112, 1.5 * CUBIT],
                Z,
                [
                    (0, 0),
                    (0, 0.052),
                    (0.037, 0.037),
                    (0.081, 0.064),
                    (0.088, 0.062),
                    (0.047, 0.03),
                    (0.047, 0),
                ],
                "gold",
                21,
            )
    with s.item("incense", [0, 7.451, 0]):
        s.block([0, 0, CUBIT], [CUBIT, CUBIT, 2 * CUBIT], "gold")
        s.spin(
            [0, 0, 2 * CUBIT],
            Z,
            [
                (0, 0),
                (0, 0.07),
                (0.11, 0.146),
                (0.12, 0.137),
                (0.019, 0.062),
                (0.019, 0),
            ],
            "gold",
            24,
        )


def sanctuary(s):
    floor(s, 20 * CUBIT + 0.5, 60 * CUBIT, 30 * CUBIT, "brasswork")
    with s.item("inner-walls", role="structure"):
        for sign in [-1, 1]:
            for j in range(20):
                s.block(
                    [sign * (10 * CUBIT + 0.119), CUBIT * 3 * (j + 0.5), 15 * CUBIT],
                    [0.238, 3 * CUBIT - 0.004, 30 * CUBIT],
                    "brasswork",
                    0.012,
                )
                s.block(
                    [sign * (10 * CUBIT - 0.104), CUBIT * 3 * j, 15 * CUBIT],
                    [0.217, 0.143, 30 * CUBIT],
                    "gold",
                    0.021,
                )
            s.block(
                [sign * 5 * CUBIT, 40 * CUBIT, 15 * CUBIT],
                [10 * CUBIT - 0.011, 0.143, 30 * CUBIT],
                "gold",
            )
            for edge in (0, 1):
                x = sign * (0.85 + edge * 2.28)
                y = 40 * CUBIT - 0.137
                s.block([x, y, 2.787], [1.66, 0.122, 5.574], "brasswork")
                for z in [0.366, 2.716, 5.195]:
                    s.block([x, y - 0.087, z], [1.614, 0.079, 0.143], "gold")
                for i in [-1, 1]:
                    s.block(
                        [x + i * 0.739, y - 0.085, 2.787], [0.084, 0.053, 5.314], "gold"
                    )
                for z in (0.7, 3.079):
                    s.rod([x, y - 0.102, z], [x, y - 0.102, z + 1.368], 0.048, "gold")
                    for k in range(-3, 4):
                        a = k * 0.491
                        s.oval(
                            [x + 0.317 * sin(a), y - 0.134, z + 1.26 + 0.327 * cos(a)],
                            [0.088, 0.061, 0.345],
                            "gold",
                            ry(a),
                            n=12,
                            b=8,
                        )
            for j in range(13):
                x = sign * (10 * CUBIT - 0.042)
                y = (j + 0.5) * 3 * CUBIT
                for z in [1.11, 3.257, 5.014]:
                    s.oval([x, y, z], [0.08, 0.096, 0.096], "gold", n=10, b=5)
                    for k in range(8):
                        a = k * pi / 4
                        s.oval(
                            [x, y + 0.244 * sin(a), z + 0.244 * cos(a)],
                            [0.046, 0.073, 0.172],
                            "gold",
                            rx(-a),
                            n=8,
                            b=6,
                        )
        s.block(
            [0, 30 * CUBIT, 30 * CUBIT + 0.1], [20 * CUBIT, 60 * CUBIT, 0.2], "cedar"
        )
    for j in range(5):
        for i in [-1, 1]:
            lampstand(
                s,
                "row-" + str(2 * j + (1 if i > 0 else 0)),
                [i * 2.434, 4.897 + j * 2.809, 0],
                i * 26,
                False,
            )


def papyrus(s, name, p, high):
    h = 8.74 if high else 6.65
    with s.item(name, p, role="column"):
        s.spin(
            [0, 0, 0],
            Z,
            [
                (0, 0),
                (0, 1.021),
                (0.258, 1.021),
                (0.31, 0.941),
                (0.32, 0.66),
                (1.7, 0.691),
                (h - 1.612, 0.561),
                (h - 1.478, 0.59),
                (h - 1.31, 0.63),
                (h - 0.66, 1.012),
                (h - 0.533, 1.048),
                (h - 0.491, 1.036),
                (h - 0.487, 0),
            ],
            "sandstone",
            36,
        )
        for j, z in enumerate([0.483, 0.615, 0.764, h - 1.682, h - 1.53, h - 0.593]):
            r = 0.695 if j < 3 else 0.636 if j < 5 else 1.06
            s.rod(
                [0, 0, z - 0.049],
                [0, 0, z + 0.049],
                r,
                ["teal", "red", "deepblue"][j % 3],
                32,
            )
        for j in range(18):
            a = j * 2 * pi / 18
            u = V([cos(a), sin(a), 0])
            s.oval(
                u * 0.836 + Z * (h - 0.98),
                [0.042, 0.109, 0.372],
                ["teal", "ochre", "deepblue"][j % 3],
                rz(a) @ ry(0.52),
                n=8,
                b=5,
            )
            s.oval(
                u * 0.702 + Z * 1.132,
                [0.019, 0.068, 0.296],
                ["teal", "red", "ochre"][j % 3],
                rz(a),
                n=8,
                b=6,
            )
        s.block([0, 0, h - 0.244], [1.251, 1.251, 0.488], "stone")


def palace(s):
    floor(s, 22, 30, 12, "stone")
    for i, x in enumerate([-7.804, -3.096, 3.096, 7.804]):
        for j in range(5):
            papyrus(s, f"lotus-{i}-{j}", [x, j * 4.742 + 0.41, 0], abs(x) < 5)
    with s.item("clerestory", role="structure"):
        for side in [-1, 1]:
            s.block([10.275 * side, 11.73, 3.324], [0.475, 27.891, 6.648], "sandstone")
            s.block([6.714 * side, 9.911, 6.934], [5.263, 21.52, 0.568], "sandstone")
            for j in range(5):
                s.block(
                    [4.707 * side, 0.41 + j * 4.742, 7.979],
                    [0.841, 1.67, 1.522],
                    "stone",
                )
            s.block([3.718 * side, 9.925, 9.03], [2.51, 22.5, 0.58], "ochre")
        s.block([0, 21, 4.37], [19.984, 0.543, 8.74], "sandstone")
        s.block([0, 10, 9.614], [9.133, 23, 0.588], "stone")
    with s.item("dais", [0, 17.92, 0]):
        for i in range(5):
            s.block(
                [0, 0.155 * i, 0.118 + i * 0.236],
                [3.851 - 0.176 * i, 4.31 - 0.353 * i, 0.236],
                "chalk",
            )
        s.block([0, 1.11, 2.09], [1.377, 0.261, 1.82], "gold")
        s.block([0, 0.654, 1.39], [1.24, 0.629, 0.42], "oak")


def portal(s):
    floor(s, 322, 104, 9, "road")
    distant(s, 42)
    for sign in (-1, 1):
        with s.item("edging" + str(sign), [sign * 2.785, -4.996, 0]):
            for j in range(17):
                s.block([0, (j - 8) * 0.62, 0.112], [0.399, 0.617, 0.224], "cobble")
                s.block([0, (j - 8) * 0.62, 0.261], [0.401, 0.61, 0.074], "ochre")
    with s.item("portal", role="structure"):
        for side in [-1, 1]:
            for x, w, y, h in [(6, 6, 0, 10.6), (11.77, 5.54, 1.141, 7.3)]:
                s.block(
                    [x * side, y + 1.71, h / 2], [w - 0.002, 3.42, h], "mortar", 0.027
                )
                tiles(s, x * side, y, w, h, side)
                for j in range(6):
                    s.block(
                        [side * (x + w * ((j + 0.5) / 6 - 0.5)), y + 0.421, h + 0.381],
                        [0.659, 0.84, 0.762],
                        "fired",
                    )
                for z in [0.383, 2.51, 4.77, 6.824, h - 0.251]:
                    s.block(
                        [x * side, y - 0.022, z], [w - 0.006, 0.049, 0.117], "ochre"
                    )
            s.block([side * 3.177, -0.138, 3.1], [0.246, 0.244, 6.2], "turquoise")
        for j in range(48):
            a, b = pi * j / 48, pi * (j + 1) / 48

            def edge(t):
                return V(
                    [
                        [3 * cos(t), -0.012, 6.2 + 3 * sin(t)],
                        [3 * cos(t), -0.012, 10.6],
                        [3 * cos(t), 3.421, 10.6],
                        [3 * cos(t), 3.421, 6.2 + 3 * sin(t)],
                        [3 * cos(t), -0.012, 6.2 + 3 * sin(t)],
                    ]
                )

            s.panel([edge(a), edge(b)], "fired")
        for r in [3.114, 3.433]:
            s.line(
                [
                    [r * cos(a), -0.037, r * sin(a) + 6.2]
                    for a in np.linspace(0, pi, 72)
                ],
                0.074,
                "ochre",
                8,
            )
        for i in range(-2, 3):
            s.block([i * 1.06, 0.422, 10.976], [0.663, 0.846, 0.753], "fired")


def woven(s, w, h):
    # Threads follow a shared folded surface. Each patch has just one material.
    from mesh import faces, normals

    x, v = np.meshgrid(np.linspace(-w * 0.5, w * 0.5, 321), np.linspace(0, 1, 281))
    z = 0.048 + v * (h - 0.048) + 0.019 * np.cos(7 * x) * (1 - v)
    y = (
        0.081 * np.sin(10 * x + 0.61 * v)
        + 0.047 * np.sin(16 * x - 0.56 * v)
        + 0.013 * np.sin(34 * x)
    ) * (1 - 0.24 * v)
    pos = np.stack([x, y, z], 2).reshape(-1, 3)
    f = faces(*x.shape)
    norm = normals(pos, f)
    a, b, c = pos[f].mean(1).T
    k = np.floor((a + w * 0.5) * 11 / w).astype(int)
    mask = np.array([0, 1, 2, 1, 3, 0, 3, 1, 2, 1, 0])[k]
    fx = np.abs(((a + 0.704) % 1.408) - 0.704)
    fz = (c + 0.58) % 1.18 - 0.59
    slope = fz - 0.39 * fx
    wings = (
        (fx < 0.617)
        & (fx > 0.073)
        & (slope < 0.198)
        & (slope > -0.181)
        & (np.cos(slope * 56) > 0.09)
    )
    trim = (abs(fz - 0.401) < 0.019) | (abs(fz + 0.418) < 0.018)
    trunk = (fx < 0.069) & (abs(fz) < 0.228)
    mask[wings | trim | trunk | (fx * fx + (fz - 0.235) ** 2 < 0.0092)] = 4
    for i, mat in enumerate(["deepblue", "scarlet", "purple", "lapis", "flax"]):
        ix = f[mask == i]
        ids, indices = np.unique(ix, return_inverse=True)
        s.add(pos[ids], indices.reshape(-1, 3), mat, norm[ids])


def tiles(s, x, y, w, h, side):
    n = round(h / 0.273)
    for j in range(n):
        z = (j + 0.5) * h / n
        for i in range(11):
            u0 = max(0, i - 0.5 * (j % 2))
            u1 = min(10, i + 1 - 0.5 * (j % 2))
            if u0 >= u1:
                continue
            thickness = 0.026 + 0.007 * s.rng.random()
            s.block(
                [x + w * ((u0 + u1) / 20 - 0.5), y - 0.5 * thickness, z],
                [(u1 - u0) * w * 0.1 - 0.009, thickness, h / n - 0.009],
                "fired" if (i + 2 * j) % 5 else "lapis",
                0.004,
            )
    for z in [1.44, 3.67, 5.88, 8.071]:
        if z > h - 0.6:
            continue
        for i in [-1.331, 1.331]:
            lion(s, [x + i, y - 0.035, z], side, h > 9 and z > 2)


def lion(s, o, side, horned=False):
    def at(x, z, d=0.014):
        return V(o) + [-side * x, -d, z]

    def bulge(x, z, a, b, m, d=0.014):
        s.oval(at(x, z, d), [a, 0.042, b], m, n=12, b=7, power=0.811)

    bulge(0, 0.062, 0.612, 0.202, "enamel")
    bulge(0.442, 0.108, 0.28, 0.302, "enamel" if horned else "throat", 0.038)
    if horned:
        bulge(0.248, 0.231, 0.188, 0.171, "enamel", 0.038)
        for h in [-1, 1]:
            s.line(
                [
                    at(0.65, 0.36, 0.083),
                    at(0.67 + h * 0.093, 0.506, 0.084),
                    at(0.619 + h * 0.209, 0.623, 0.091),
                    at(0.63 + h * 0.219, 0.751, 0.102),
                ],
                0.031,
                "flax",
                7,
            )
    bulge(0.669, 0.269, 0.198, 0.176, "enamel", 0.051)
    bulge(0.824, 0.236, 0.136, 0.079, "linen", 0.059)
    bulge(0.672, 0.321, 0.04, 0.028, "mortar", 0.101)
    bulge(0.543, 0.407, 0.069, 0.068, "throat", 0.07)
    bulge(0.939, 0.263, 0.041, 0.03, "mortar", 0.08)
    for j in range(0 if horned else 5):
        a = -0.085 + 0.081 * j
        s.line(
            [
                at(0.56, a, 0.081),
                at(0.391, a + 0.052, 0.085),
                at(0.209, a - 0.02, 0.076),
            ],
            0.014,
            "enamel",
            5,
        )
    for i in [-1, 1]:
        a = i * 0.398
        for j in [-1, 1]:
            s.line(
                [
                    at(a, 0.051),
                    at(a + j * 0.114, -0.192, 0.044),
                    at(a + j * 0.269, -0.411),
                ],
                0.061,
                "enamel",
                8,
            )
            bulge(a + j * 0.269 + 0.068, -0.411, 0.117, 0.054, "linen")
    s.line(
        [
            at(-0.455, 0.189),
            at(-0.617, 0.185),
            at(-0.717, 0.014),
            at(-0.92, -0.025),
            at(-1.04, 0.078),
        ],
        0.03,
        "enamel",
    )
