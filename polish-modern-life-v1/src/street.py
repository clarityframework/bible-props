"""Residential block. The sidewalk and finished floors share z=0."""

from kit import *


def tree(p, H=5.3, leaves=58, autumn=False):
    def limb(a, b, r, k):
        pole("Bough", "Oak", a, b, r, 0.227, 6 if k else 5, r * 0.548)
        angle = R(0, 2 * pi)
        if k:
            for j in range(3):
                z = angle + 2.27 * j
                limb(
                    b,
                    b
                    + (b - a) * 0.41
                    + H
                    * V([cos(z), sin(z), R(-0.227, 0.769)])
                    * R(0.077, 0.135)
                    * (1 + 0.227 * k),
                    r * 0.554,
                    k - 1,
                )
            return
        pts = []
        faces = []
        cols = []
        for j in range(leaves):
            q = V(b) + R(-0.119, 0.119, 3) * H
            v = unit(R(-1, 1, 3)) * 0.057 * H
            f = unit(np.cross(v, [0.172, 0.36, 1])) * R(0.023, 0.045) * H
            k1 = len(pts)
            pts.extend([q - v, q - f, q + [0, 0, 0.045], q + f, q + v])
            faces.extend(
                [
                    [k1 + j for j in t]
                    for t in [[0, 1, 2], [0, 2, 3], [1, 4, 2], [2, 4, 3]]
                ]
            )
            c = (V([0.58, 0.273, 0.051]) if autumn else V([0.132, 0.211, 0.072])) * R(
                0.39, 1.57, 3
            )
            cols.extend([c] * 5)
        add("Leaf", "Leaf", pts, faces, V(pts)[:, :2], cols)

    root = V(p)
    knee = root + [0.023 * H, 0.019 * H, 0.34 * H]
    pole("Bough", "Oak", root, knee, H * 0.033, 0.265, 8, H * 0.022)
    for i in range(3):
        a = i * 2.12
        limb(
            knee,
            knee + V([0.141 * cos(a), 0.165 * sin(a), R(0.212, 0.358)]) * H,
            H * 0.019,
            2,
        )


def house(p, a=0, tone=ivory):
    with at(p, a):
        gbox("House", (0, 2.951, 1.53), (7.912, 5.812, 3.064), tone, "White")
        for z in np.arange(0.167, 3, 0.168):
            gbox("Clap", (0, 0.044, z), (7.866, 0.022, 0.045), V(tone) * 0.805, "White")
        for s in [-1, 1]:
            gbox(
                "Roof",
                (s * 2.063, 2.92, 3.877),
                (4.497, 6.418, 0.155),
                blueblack,
                "Earth",
                0.008,
                roll(s * 0.413),
            )
            sash((s * 2.379, -0.061, 0.946))
            pole(
                "Corner",
                "White",
                (s * 1.187, -0.967, 0),
                (s * 1.187, -0.967, 2.509),
                0.061,
                cream,
                8,
            )
        add(
            "Gable",
            "Wall",
            [[-4, 0.023, 3], [4, 0.023, 3], [0, 0.023, 4.772]],
            [[0, 1, 2]],
            [[-4, 0], [4, 0], [0, 1.772]],
            tone,
        )
        door((0, -0.037, 0), paint=blue)
        gbox(
            "Porch",
            (0, -0.481, 2.581),
            (3.314, 1.362, 0.181),
            grey,
            "Earth",
            0.012,
            axis(0.146),
        )
        gbox("Porch", (0, -1.315, -0.027), (3.012, 2.673, 0.056), ivory, "Earth")
        gbox("Chimney", (2.167, 4.21, 3.911), (0.634, 0.812, 2.24), wine, "Earth")


def post(p):
    x, y, z = p
    pole("StreetPole", "Steel", p, (x, y, z + 4.21), 0.068, ink, 9, 0.052)
    tube(
        "Bracket",
        "Steel",
        [
            (x, y, z + 3.99),
            (x, y, z + 4.328),
            (x, y - 0.214, z + 4.511),
            (x, y - 1.149, z + 4.516),
        ],
        0.043,
        grey,
        7,
    )
    gbox("StreetLight", (x, y - 1.11, z + 4.47), (0.29, 0.674, 0.179), grey, "Steel")
    gbox("StreetLight", (x, y - 1.11, z + 4.382), (0.211, 0.54, 0.09), cream, "Lamp")
    light((x, y - 1.11, z + 4.241), 7.553, (1, 0.689, 0.367), 0.3, 0.107)


def street():
    # 10 ft lanes, 6 inch curbs, unlettered double yellow centre.
    gbox("Lots", (0, 2.748, -0.133), (94, 24, 0.26), (0.291, 0.396, 0.152), "Earth")
    for i in range(-21, 21):
        gbox(
            "Walk",
            (1.496 * i + 0.748, -8.378, -0.074),
            (1.486, 1.67, 0.147),
            0.666,
            "Wall",
        )
    for y in [-9.286, -15.582]:
        gbox("Curb", (0, y, -0.101), (92, 0.207, 0.202), 0.676, "Earth")
    for s in [-1, 1]:
        gbox(
            "Lane",
            (0, -12.434 + s * 1.524, -0.268),
            (92, 3.048, 0.214),
            (0.155, 0.174, 0.2),
            "Earth",
        )
        gbox(
            "Line", (0, -12.434 + s * 0.125, -0.156), (92, 0.104, 0.009), honey, "White"
        )
    gbox("Walk", (0, -20, -0.133), (92, 9.016, 0.259), 0.476, "Earth")
    for x in [-21.743, -5.47, 8.54, 24.799]:
        post((x, -8.93, 0))
    for s in [-1, 1]:
        for j in range(3):
            house(
                (s * (11.744 + 10 * j), R(-5.37, -3.441), 0),
                0,
                [lightblue, ivory, sea][j],
            )
        for x, y, h in [
            (7.449, -6.233, 6.132),
            (15.04, -6.54, 4.679),
            (7.66, 4.592, 6.884),
        ]:
            tree((x * s, y, -0.05), h, 22, s == 1)
        for i in range(13):
            p = V([s * R(2.161, 6.67), R(-8.918, -7.562), 0.001])
            add(
                "Litter",
                "Leaf",
                [
                    p,
                    p + [0.071, 0.017, 0.008],
                    p + [0.119, 0.04, 0],
                    p + [0.028, 0.037, 0.016],
                ],
                [[0, 1, 2], [2, 3, 0]],
                [[0, 0], [1, 0], [1, 1], [0, 1]],
                pal[i % 4],
            )
