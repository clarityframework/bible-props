"""Three short readings, hand constructed as reliefs. See inscriptions.csv."""

from sitekit import *


def bless(s, x, y, z, u=1):
    # Ankh, drill and folded cloth. Viewed from negative Y.
    first = len(s.parts)
    with s.group("reading-life"):
        s.B(x, y + 0.03, z - 0.13 * u, 2.12 * u, 0.07, 1.29 * u, "pale")
        c = V([x - 0.815 * u, y - 0.026, z])

        def stroke(v, mat="turq", radius=0.03):
            s.line([c + u * V([i, 0, j]) for i, j in v], radius * u, mat, 6)

        stroke(
            [
                (
                    0.205 + 0.153 * sin(t) * (0.77 - 0.23 * cos(t)),
                    0.488 + 0.24 * (1 - cos(t)),
                )
                for t in np.linspace(0, tau, 22)
            ]
        )
        stroke([(0.205, 0.012), (0.205, 0.519)])
        stroke([(0, 0.47), (0.416, 0.47)])
        stroke([(0.554, 0.196), (0.574, 0.049), (0.958, 0.049), (0.971, 0.198)], "red")
        stroke(
            [
                (0.758, 0.953),
                (0.654, 0.235),
                (0.681, 0.164),
                (0.758, 0.148),
                (0.839, 0.172),
                (0.865, 0.238),
                (0.758, 0.953),
            ],
            "red",
            0.025,
        )
        stroke(
            [
                (1.114, 0),
                (1.114, 0.889),
                (1.149, 0.978),
                (1.248, 1.009),
                (1.341, 0.974),
                (1.376, 0.899),
                (1.376, 0.24),
            ],
            "lapis",
        )
        s.count("texts")

    s.replace(first, "plaque")


def tablets(s, x, y, z, persian=False, u=1):
    # A stroke goes from its impressed head to its taper. Angled
    # double impressions are pairs joined at their heads.
    with s.group("reading-title"):
        length = 7.94 if persian else 7.81
        s.B(x, y + 0.037, z - 0.22 * u, (length + 0.444) * u, 0.08, 1.47 * u, "glaze")
        c = V([x - length * 0.5 * u, y - 0.018, z])

        def hit(i, j, k, l, w=0.082):
            start = c + u * V([i, 0, j])
            end = c + u * V([k, 0, l])
            q = unit(np.cross(end - start, Y)) * u * w
            s.add(
                [start - q, start + q, end, start - 0.035 * u * Y],
                [[0, 2, 3], [3, 2, 1], [0, 3, 1]],
                "onyx",
            )

        def bend(i, j, r=0.40):
            hit(i, j, i + r * 0.71, j + r, 0.078)
            hit(i, j, i + r * 0.71, j - r, 0.078)

        def v(i, t=1, b=0, w=0.09):
            hit(i, t, i, b, w)

        def h(i, k, t, w=0.08):
            hit(i, t, k, t, w)

        if persian:
            # XŠ, divider, va, za, ra, ka.
            for t in (0.39, 0.65):
                h(0.04, 0.41, t)
            bend(0.484, 0.5, 0.47)
            v(1)
            bend(1.262, 0.5, 0.47)
            hit(2.064, 0.916, 2.569, 0.116, 0.112)
            h(2.969, 3.268, 0.512)
            v(3.394)
            for t, a in zip((0.227, 0.51, 0.808), (3.54, 3.71, 3.54)):
                h(a, 4.11, t)
            v(4.593)
            h(4.728, 5.053, 0.5)
            h(5.031, 5.37, 0.5)
            v(5.459)
            for t, a in zip((0.227, 0.51, 0.808), (5.96, 6.103, 5.96)):
                h(a, 6.489, t)
            v(6.62)
            v(7.201)
            for t in (0.288, 0.755):
                h(7.342, 7.92, t)
        else:
            # LUGAL, KÁ, DINGIR, RA and the determinative KI.
            for k in range(4):
                h(0.012, 0.51, 0.191 + k * 0.205, 0.068)
            v(0.536)
            h(0.62, 0.93, 0.519)
            v(0.931, 0.84, 0.218, 0.059)
            hit(1.037, 0.73, 1.477, 0.209)
            hit(1.018, 0.498, 1.317, 0.232)
            for a in (1.478, 1.603, 1.714):
                v(a, 0.467, 0.023, 0.047)
            for t in (0.087, 0.908):
                hit(1.152 if t > 0.5 else 0.935, t, 2.452, 0.433, 0.106)
            for k in range(4):
                a = 2.774 + 0.136 * k
                h(a, 3.949, 0.889 - k * 0.15, 0.062)
                v(a - 0.081, 0.846 - 0.148 * k, 0, 0.068)
            v(3.961)
            for j in (0.249, 0.947):
                for a in (3.374, 3.497):
                    bend(a, j, 0.125)
            h(4.325, 5.336, 0.542, 0.115)
            v(4.79)
            for a in (-1, 1):
                hit(4.433, 0.542 + a * 0.373, 5.164, 0.542 - a * 0.373, 0.109)
            v(5.676, 0.598, 0.133, 0.048)
            v(5.868, 0.596, 0.138, 0.064)
            h(5.676, 6.244, 0.345)
            h(5.762, 6.244, 0.714)
            v(6.241, 0.747, 0.016)
            h(5.923, 6.648, 0.906)
            h(6.012, 6.648, 0.14)
            v(6.648)
            # Separate final sign from RA.
            c = c + 0.144 * u * X
            for a in (-1, 1):
                hit(7.085, 0.506 + a * 0.478, 6.731, 0.515)
                hit(7.085, 0.506 + a * 0.478, 7.559, 0.515)
                hit(7.588, 0.506, 7.085, 0.506 + a * 0.478)
                hit(6.697, 0.506, 7.085, 0.506 + a * 0.478)
            for t in (0.367, 0.52, 0.67):
                h(7.015, 7.54 - abs(0.52 - t), t, 0.061)
        s.count("texts")
