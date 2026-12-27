"""Basketry, figs, dates, pomegranates, onions and hearth breads."""

from forms import *

KINDS = ["Fig", "Date", "Pomegranate", "Onion", "Bread"]
GOLDEN = V([0.793, 0.402, 0.113])


def trays(s):
    old = s.r
    r = s.r = np.random.default_rng(9091)
    for kind, name in enumerate(KINDS):
        c = V([0.483, 0.256, 0.094])
        s.profile(
            name,
            [0, 0, 0],
            [
                (0.002, 0.002),
                (0.177, -0.001),
                (0.201, 0.037),
                (0.233, 0.124),
                (0.223, 0.139),
                (0.214, 0.116),
                (0.173, 0.087),
                (0.004, 0.092),
            ],
            c,
            FLAT,
            38,
        )
        for band in range(9):
            z = band * 0.013 + 0.014
            a = lin(0, 2 * pi, 92)
            u = lin(0, 2 * pi, 5)
            v, q = np.meshgrid(a, u)
            rr = 0.193 + z * 0.327 + (-1) ** band * 0.00381 * cos(23 * v) + 0.0061 * cos(q)
            s.grid(
                name,
                FLAT,
                xyz(rr * cos(v), rr * sin(v), z + 0.006 * sin(q)),
                v,
                q,
                c * (0.811 + 0.231 * (band % 3)),
            )
        for a in lin(0, 2 * pi, 23)[:-1]:
            e = V([cos(a), sin(a), 0])
            s.bar(name, 0.183 * e + 0.002 * Z, e * 0.232 + 0.122 * Z, 0.0054, c * 0.712, FLAT, 5)
        for j in range(2):
            s.band(name, [0, 0, 0], 0.233 + 0.005 * j, 0.117 + 0.01 * j, 0.012, c * 1.338, FLAT, 42)
        if kind == 4:
            for i in range(5):
                a, b = np.meshgrid(lin(0, 2 * pi, 33), lin(-pi / 2 + 0.004, pi / 2 - 0.004, 9))
                radius = (
                    r.uniform(0.139, 0.202)
                    * np.sign(cos(b))
                    * abs(cos(b)) ** 0.42
                    * (1 + 0.035 * sin(4 * a + i) + 0.018 * cos(9 * a))
                )
                z = 0.103 + i * 0.023 + 0.014 * sin(b) + 0.0021 * sin(a * 8 + 0.68 * i) * cos(b)
                xy = xyz(radius * cos(a), radius * sin(a) * 0.831, z) + [
                    0.012 * cos(i * 3),
                    0.014 * sin(i),
                    0,
                ]
                s.grid(
                    name,
                    FLAT,
                    xy,
                    a,
                    b,
                    GOLDEN * (0.77 + 0.20 * sin(5 * a) * cos(b * 8) + 0.123 * r.random(a.shape))[..., None],
                )
                if i == 4:
                    for j in range(48):
                        theta = 2.4 * j
                        radius = 0.022 * np.sqrt(j)
                        s.ball(
                            name,
                            [
                                radius * cos(theta) + 0.01,
                                radius * 0.81 * sin(theta) - 0.011,
                                z.max() - 0.002,
                            ],
                            [0.009, 0.006, 0.0017],
                            cedar * 1.23,
                            6,
                        )
            continue
        layers = [
            [(14, 0.168), (9, 0.100), (2, 0.028), (10, 0.133), (4, 0.054), (1, 0)],
            [
                (20, 0.172),
                (13, 0.105),
                (5, 0.04),
                (15, 0.145),
                (9, 0.078),
                (2, 0.012),
                (8, 0.10),
                (3, 0.03),
            ],
            [(10, 0.159), (4, 0.064), (6, 0.105), (1, 0)],
            [(13, 0.166), (7, 0.093), (1, 0), (9, 0.119), (3, 0.044), (1, 0)],
        ][kind]
        for level, (count, radius) in enumerate(layers):
            for j in range(count):
                th = j * 2 * pi / count + level * 1.67 + r.uniform(-0.033, 0.033)
                size = r.uniform(0.863, 1.085)
                width = [0.036, 0.024, 0.052, 0.039][kind] * size
                h = [0.039, 0.032, 0.051, 0.044][kind] * size
                cz = [0.124, 0.118, 0.134, 0.126][kind] + [0.054, 0.036, 0.071, 0.057][kind] * (
                    level // 3 if kind != 2 else level // 2
                )
                p = V([radius * cos(th), radius * sin(th), cz + r.uniform(-0.004, 0.005)])
                a, t = np.meshgrid(lin(0, 2 * pi, 15 if kind != 1 else 12), lin(-1.566, 1.566, 11))
                rib = sin(9 * a + sin(t))
                rad = width * cos(t) * (1 + 0.033 * rib)
                shape = sin(t)
                if kind == 0:
                    rad *= 1 - 0.36 * shape
                if kind == 3:
                    rad *= 1 - 0.202 * shape
                if kind == 1:
                    rad *= 1 + 0.147 * shape**2
                q = xyz(rad * cos(a), rad * sin(a) * (0.797 if kind == 1 else 0.963), h * shape)
                phi = r.uniform(-0.364, 0.386) if kind != 1 else r.uniform(0.82, 1.67)
                R = V([[cos(phi), 0, -sin(phi)], [0, 1, 0], [sin(phi), 0, cos(phi)]]) @ yaw(th + 0.7)
                tone = [
                    V([0.171, 0.061, 0.143]) if j % 3 else V([0.281, 0.344, 0.066]),
                    V([0.302, 0.075, 0.012]),
                    V([0.584, 0.042, 0.017]),
                    V([0.931, 0.629, 0.268]),
                ][kind]
                color = tone * r.uniform(0.731, 1.36) * (0.914 + 0.118 * rib + 0.229 * shape)[..., None]
                s.grid(name, FLAT, p + q @ R, a, t, color)
                tip = V([0, 0, h]) @ R
                if kind == 2:
                    v, w = np.meshgrid(lin(0, 2 * pi, 20), lin(0, 1, 3))
                    crown = xyz(
                        0.014 * cos(v) * (0.61 + 0.51 * w),
                        0.014 * sin(v) * (0.61 + 0.51 * w),
                        -0.006 + (0.017 + 0.006 * sin(v * 5)) * w,
                    )
                    s.grid(name, FLAT, p + tip + crown @ R, v, w, V([0.49, 0.131, 0.032]))
                if kind in (0, 3):
                    s.bar(
                        name,
                        p + tip * 0.81,
                        p + tip * (1.14 if kind == 0 else 1.44),
                        width * 0.212,
                        verd if kind == 0 else GOLDEN,
                        FLAT,
                        7,
                        0.0028,
                    )
    s.r = old
    # Keep the original sequence for unaffected stalls and street geometry.
    for j in range(3):
        old.random(10)
        for i in range(51):
            old.normal()
            old.random(3)
