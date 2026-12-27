"""A pull, return and release cycle. Tracks and attachment points share one clock."""

from builders import *
from scipy.spatial.transform import Rotation
from scipy.interpolate import CubicSpline
import csv

t = np.arange(193) / 24


def curve(a, b):
    v = np.clip((t - a) / (b - a), 0, 1)
    return v * v * (3 - 2 * v)


slide = -0.96 * (1 - curve(2, 2.93) + curve(5, 5.94))
turn = 1.84 * (curve(3, 3.91) - curve(4.11, 4.95))
stroke = turn * 0.14 / (2 * pi)
hinge = np.deg2rad(110) * (1 - curve(1.03, 1.96) + curve(6, 6.84))
peel = curve(7.542, 7.99)
wet = curve(3.81, 4.1)
deck = xyz(0, slide, 0)
pivot = xyz(0.22, slide, 0.971)
rot = Rotation.from_rotvec(hinge[:, None] * Y)
handle = Rotation.from_rotvec(-turn[:, None] * Z)
down = -stroke[:, None] * Z
attack = V([cos(-0.651), sin(-0.651), 0])


def track(m, n, d, r=None, w=None):
    a = dict(translation=gl(d))
    if r is not None:
        q = r.as_quat()
        a["rotation"] = q[:, [0, 2, 1, 3]] * [1, 1, -1, 1]
    if w is not None:
        a["weights"] = w
    m.tracks[n] = a


def press(m):
    m.tracks = {}
    hands = {}
    B = m.brick
    # Cheeks, wedged head, diagonal braces, guided platen.
    for i in [-1, 1]:
        x = i * 0.46
        B("sleeper", [x, -0.162, 0.091], [0.217, 1.56, 0.182], walnut, OAK)
        B("cheek", [x, 0, 1.275], [0.19, 0.267, 2.55], oak, OAK)
        for z in [0.26, 0.534, 1.12, 1.82, 2.262, 2.394]:
            B("straps", [x, 0, z], [0.201, 0.278, 0.052], iron * 0.37, BRONZE)
            m.ball("bolts", [x, -0.143, z], [0.017, 0.011, 0.017], iron, 10, BRONZE)
        for s in [-1, 1]:
            m.beam(
                "brace",
                [x, 0.105 * s, 0.588],
                [x, 0.523 * s - 0.06, 0.142],
                0.116,
                0.115,
                cedar,
            )
            B(
                "keys",
                [i * 0.62, s * 0.045, 2.048],
                [0.044, 0.066, 0.39],
                cedar,
                OAK,
                0.08 * s,
            )
        B("followers", [i * 0.323, 0, 1.475], [0.052, 0.125, 0.806], cedar, OAK)
        B(
            "rails",
            [i * 0.251, -0.418, 0.804],
            [0.068, 2.001, 0.091],
            iron * 0.45,
            BRONZE,
        )
        B("feet", [i * 0.31, -1.279, 0.403], [0.125, 0.179, 0.803], cedar, OAK)
        m.beam(
            "truss",
            [i * 0.31, -1.253, 0.27],
            [i * 0.289, -0.68, 0.756],
            0.074,
            0.076,
            oak,
        )
    B("head", [0, 0, 2.055], [1.436, 0.241, 0.356], oak, OAK)
    B("crown", [0, 0, 2.217], [1.464, 0.286, 0.066], cedar, OAK)
    for z in [1.93, 1.99, 2.124, 2.162]:
        B("incision", [0, -0.123, z], [0.704, 0.005, 0.007], walnut)
    for x in np.arange(-0.302, 0.36, 0.075):
        B(
            "carving",
            [x, -0.124, 2.06],
            [0.042, 0.007, 0.042],
            pine,
            OAK,
            axes=V([X + Z, Y * 1.414, Z - X]) * 0.7071,
        )
    B("frame", [0, 0, 0.664], [1.243, 0.215, 0.196], cedar, OAK)
    B("frame", [0, -0.419, 0.729], [0.739, 1.986, 0.102], oak, OAK)
    B("frame", [0, -1.279, 0.32], [0.681, 0.089, 0.104], cedar, OAK)
    m.profile(
        "nut",
        [0, 0, 1.843],
        [(0.153, 0), (0.164, 0.024), (0.17, 0.076)],
        walnut,
        OAK,
        24,
    )
    # Right-handed helix and hardwood spindle. One revolution travels 140 mm.
    m.profile(
        "spindle",
        [0, 0, 0],
        [
            (0.001, 1.181),
            (0.069, 1.186),
            (0.081, 1.235),
            (0.112, 1.287),
            (0.105, 1.338),
            (0.107, 1.552),
            (0.132, 1.58),
            (0.128, 1.613),
            (0.082, 1.65),
            (0.082, 2.421),
            (0.001, 2.421),
        ],
        oak,
        OAK,
        40,
    )
    u, v = np.meshgrid(lin(0, 5.48 * 2 * pi, 290), [-0.051, -0.027, 0.027, 0.051])
    rad = V([0.08, 0.119, 0.119, 0.08])[:, None]
    m.grid(
        "spindle",
        OAK,
        xyz(rad * cos(u), rad * sin(u), 1.665 + 0.14 * u / (2 * pi) + v),
        u * 0.124,
        v,
        pine,
    )
    for z in [1.32, 1.51, 1.552]:
        m.profile(
            "spindle",
            [0, 0, z],
            [(0.103, 0), (0.115, 0.007), (0.113, 0.028), (0.103, 0.031)],
            black,
            BRONZE,
            24,
        )
    a = attack
    m.bar(
        "spindle",
        a * (-0.143) + Z * 1.425,
        a * 0.648 + Z * 1.425,
        0.035,
        iron * 0.51,
        BRONZE,
        16,
        0.021,
    )
    m.bar(
        "spindle",
        a * 0.569 + Z * 1.425,
        a * 1.007 + Z * 1.425,
        0.03,
        pine,
        OAK,
        16,
        0.039,
    )
    for x in [0.564, 1.013]:
        m.ball("spindle", a * x + Z * 1.425, [0.048] * 3, cedar, 16, OAK)
    track(m, "spindle", down, handle)
    hands["bar"] = handle.apply(a * 0.861 + Z * 1.425) + down
    B("platen", [0, 0, 1.086], [0.526, 0.564, 0.094], oak, OAK)
    B("platen", [0, 0, 1.029 + 0.018], [0.471, 0.536, 0.024], walnut, OAK)
    B("platen", [0, 0, 1.162], [0.628, 0.22, 0.092], cedar, OAK)
    for x in [-0.289, 0.289]:
        B("platen", [x, -0.146, 1.16], [0.102, 0.073, 0.062], iron, BRONZE)
        B("platen", [x, 0.146, 1.16], [0.102, 0.073, 0.062], iron, BRONZE)
    track(m, "platen", down)
    # Stone bed, screws and individual lead sorts, image reads in reverse.
    B("bed", [0, 0, 0.884], [0.617, 0.714, 0.07], oak, OAK)
    B("bed", [0, 0, 0.929], [0.541, 0.63, 0.02], stone * 0.43, CUT)
    for i in [-1, 1]:
        B("bed", [i * 0.214, 0, 0.952], [0.025, 0.54, 0.026], iron)
        B("bed", [0, i * 0.258, 0.952], [0.417, 0.023, 0.026], iron)
        B("bed", [i * 0.182, 0, 0.952], [0.035, 0.475, 0.026], pine, OAK)
        m.bar(
            "bed",
            [i * 0.16, -0.316, 0.907],
            [i * 0.16, -0.44, 0.907],
            0.019,
            black,
            BRONZE,
        )
    m.bar("bed", [-0.16, -0.44, 0.907], [0.16, -0.44, 0.907], 0.021, pine, OAK, 12)
    for j in range(10):
        for i in range(24):
            B(
                "bed",
                [(j - 4.5) * 0.028, (i - 11.5) * 0.016, 0.954],
                [0.0276, 0.0154, 0.031],
                lead * m.r.uniform(0.33, 0.67),
            )
    m.paper("bed", [-0.14, 0.192, 0.970], -Y * 0.384, X * 0.28, 17)
    track(m, "bed", deck)
    hands["bed"] = deck + [0, -0.44, 0.907]
    # Keep the hinge along +Y. The thin impression becomes visible on its paper side
    # only when pressure has been applied beneath the opaque tympan.
    for s in [-1, 1]:
        B("tympan", [-0.22, s * 0.222, 0.011], [0.44, 0.022, 0.024], pine, OAK)
        B("tympan", [-0.22 + s * 0.208, 0, 0.011], [0.024, 0.432, 0.024], oak, OAK)
    B("tympan", [-0.22, 0, 0.018], [0.397, 0.424, 0.01], vellum, FLAX)
    B("tympan", [-0.22, 0, 0.0074], [0.37, 0.417, 0.011], vellum * 0.93, FLAX)
    m.bar(
        "tympan",
        [-0.445, -0.082, 0.011],
        [-0.445, 0.082, 0.011],
        0.011,
        iron,
        BRONZE,
        14,
    )
    track(m, "tympan", pivot, rot)
    hands["tympan"] = pivot + rot.apply([-0.445, 0, 0.011])
    # Thin independently hinged frisket, cut around the forme. Open it before peeling.
    for a in [-1, 1]:
        B("frisket", [0.17, 0.201 * a, 0], [0.36, 0.017, 0.0022], black, BRONZE)
        B("frisket", [0.17 + 0.155 * a, 0, 0], [0.021, 0.401, 0.0022], black, BRONZE)
    m.bar("frisket", [0, -0.21, 0], [0, 0.21, 0], 0.004, iron, BRONZE, 10)
    ra = Rotation.from_rotvec(
        (-2.97 * (1 - curve(0.02, 1.01) + curve(6.79, 7.544)))[:, None] * Y
    )
    at = pivot + rot.apply([-0.39, 0, 0.00021])
    track(m, "frisket", at, rot * ra)
    hands["frisket"] = at + (rot * ra).apply([0.328, -0.19, 0])
    u, v = np.meshgrid(lin(0, 1, 12), lin(0, 1, 28))

    def sheet(s):
        # Integrate the changing tangent to keep the length of the leaf fixed.
        h = np.maximum(0, s * 1.36 - 0.33 * v)
        beta = h * (0.62 + 0.25 * cos(v * 3.1) + 0.052 * (u - 0.5))
        tangent = xyz(-cos(beta), 0, -sin(beta))
        q = np.zeros_like(tangent)
        q[:-1] = np.cumsum(((tangent[1:] + tangent[:-1]) * 0.005)[::-1], axis=0)[::-1]
        return q + xyz(-0.08 - 0.10 * s, 0.384 * (0.5 - u), -0.104 * s * s)

    n = 16
    w = CubicSpline(
        lin(0, 1, n), np.vstack([np.zeros(n), np.eye(n)]), bc_type="natural"
    )(peel)
    for label, k in [("impression", 15), ("leaf", FLAT)]:

        def part(s):
            return surface(
                sheet(s),
                np.stack([u, v], -1) * 0.999 + 0.0005,
                1 if k == 15 else vellum,
            )

        m.add(label, k, part(0))
        m.targets[label, k] = [part(j / n)[0] for j in range(1, n + 1)]
        z = (wet - 0.5) * 0.00088 if k == FLAT else wet * 0
        track(m, label, pivot + rot.apply(z[:, None] * Z), rot, w)
    hands["leaf"] = pivot + rot.apply(V([sheet(s)[0, 5] for s in peel]))
    for j in [-1, 1]:
        name = "dauber" + str(j)
        m.profile(
            name,
            [0, 0, 0],
            [
                (0.002, 0),
                (0.067, 0),
                (0.086, 0.025),
                (0.087, 0.054),
                (0.072, 0.074),
                (0.044, 0.084),
                (0.002, 0.084),
            ],
            black,
            FLAT,
            24,
        )
        m.profile(
            name,
            [0, 0, 0],
            [
                (0.084, 0.051),
                (0.088, 0.069),
                (0.062, 0.092),
                (0.026, 0.10),
                (0.015, 0.135),
                (0.019, 0.217),
                (0.027, 0.233),
                (0.026, 0.247),
                (0.002, 0.252),
            ],
            cedar,
            OAK,
            24,
        )
        m.profile(
            name,
            [0, 0, 0],
            [(0.086, 0.056), (0.09, 0.063), (0.087, 0.068)],
            pine,
            FLAX,
            24,
        )
        a = curve(0.58, 1.30)
        d = xyz(
            -0.068 + 0.138 * curve(0, 0.55) - 0.811 * a,
            slide * (1 - a) - 0.96 * a + j * 0.099 + 0.064 * sin(t * 10) * (1 - a),
            0.971
            + 0.016 * sin(t * 10) ** 2 * (1 - a)
            + 0.233 * sin(pi * a)
            - 0.064 * a,
        )
        track(m, name, d)
        hands[name] = d + [0, 0, 0.172]
    # Rounce and barrel. Positive carriage motion winds the strap around the drum.
    m.bar("drum", [-0.641, 0, 0], [0.345, 0, 0], 0.169, walnut, OAK, 24)
    m.bar("drum", [-0.641, 0, 0], [-0.641, 0.164, 0], 0.022, iron, BRONZE, 10)
    m.bar("drum", [-0.641, 0.164, 0], [-0.814, 0.164, 0], 0.024, pine, OAK, 14)
    rd = Rotation.from_rotvec((slide / -0.169)[:, None] * X)
    drum = np.broadcast_to([0.0, -0.465, 0.502], (193, 3))
    track(m, "drum", drum, rd)
    hands["rounce"] = drum + rd.apply([-0.66, 0.164, 0])
    B("ink-table", [-0.741, -0.96, 0.872], [0.444, 0.616, 0.068], black, TAR)
    for x in [-0.91, -0.586]:
        for y in [-1.184, -0.706]:
            B("ink-table", [x, y, 0.423], [0.071, 0.071, 0.847], walnut, OAK)
    with open(ROOT / "grips.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["frame", "seconds", "target", "x", "y", "z"])
        for i, s in enumerate(t):
            for key, pos in hands.items():
                writer.writerow([i, round(s, 6), key, *pos[i].round(6)])


if __name__ == "__main__":
    m = Model(53)
    press(m)
    m.save("press")
