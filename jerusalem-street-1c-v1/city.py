"""Four districts in a common metre scale. Positive Y points out of the gate."""

from ground import *
from house import house, ladder, cloth, laundry, vessel

NAMES = ("street", "lane", "roofs", "outside")


def skyline(s):
    with s.group("platform"):
        for j in range(9):
            s.B(
                38,
                88,
                -0.121 + 1.813 * j,
                72.231 - j * 0.394,
                54.102 - j * 0.321,
                1.822,
                "ashlar",
                0.148,
            )
        for j in range(25):
            s.B(6.312 + j * 2.619, 62.181, 16.197, 0.424, 0.42, 2.258, "coping", 0.033)
        s.B(37.742, 62.169, 18.431, 63.618, 0.62, 0.453, "cream")
    with s.group("distance"):
        for t in (-1, 1):
            for k in range(-9, 9):
                for j in range(5):
                    x = t * (16.19 + j * 8.623) + s.rng.uniform(-0.8, 0.8)
                    y = k * 8.61
                    w = s.rng.uniform(5.248, 7.906)
                    d = s.rng.uniform(4.621, 7.914)
                    h = s.rng.uniform(3.21, 10.673)
                    s.B(
                        x,
                        y,
                        0,
                        w,
                        d,
                        h,
                        s.rng.choice(["wallrock", "lime", "chalk", "stone"]),
                        0.055,
                    )
                    s.B(x, y, h - 0.24, w + 0.131, d + 0.104, 0.44, "coping", 0.019)
                    if j < 3:
                        for a in (-1, 1):
                            s.B(
                                x + a * w * 0.307,
                                y - d / 2,
                                1.884,
                                0.661,
                                0.092,
                                0.731,
                                "oak",
                                0,
                            )
                            s.B(
                                x - t * w / 2,
                                y + a * d * 0.329,
                                h - 2.104,
                                0.082,
                                0.737,
                                0.801,
                                "burnt",
                                0,
                            )
                    if j < 2 and k % 2 == 0:
                        s.B(x - 1.028, y, h, 3.428, 3.942, 1.91, "lime")


def route(s, key, a, b):
    s.routes[key] = [V(a), V(b)]
    for j, x in enumerate(np.linspace(a, b, 11)):
        s.slots.append((key + "-%02d" % j, *x, 0.0, 1.70))


def street(s, lane, span):
    hills(s)
    skyline(s)
    pave(s, span, -94, -4.85, lane)
    if not lane:
        # Skyline beyond the track can be hidden when the two scenes join.
        barrier(s)
        state = s.rng.bit_generator.state
        with s.group("Approach-placeholder"):
            s.B(0, 31, -0.216, 31, 62, 0.205, "soil", 0)
            s.B(0, 22, -0.036, 4.222, 44, 0.038, "road", 0)
            olive(s, -3.217, 14.628, 0, 4.431)
            olive(s, 4.056, 22.318, 0, 5.386)
        s.rng.bit_generator.state = state
    else:
        with s.group("turn"):
            s.B(0, -4.31, -0.074, 19.196, 0.671, 6.88, "curtain", 0.086)
            s.B(0.392, -4.727, 0, 1.143, 0.312, 2.007, "oak", 0.03)
            s.B(0.392, -4.727, 1.961, 1.702, 0.403, 0.218, "coping", 0.03)
    with s.group("underfoot"):
        s.B(0, -48, -0.24, 116, 94, 0.168, "soil", 0)
    for k, t in enumerate((-1, 1)):
        y = -5.193 if not lane else -4.953
        for j in range(14):
            w = s.rng.uniform(4.99, 6.073)
            mid = y - w / 2
            inset = s.rng.uniform(
                0.0, min(0.146 if lane else 0.463, ((3 if lane else 8) - span) * 0.5)
            )
            x = t * (span / 2 + inset)
            pos = V([x, mid, 0.0])
            i = 14 * k + j
            house(s, i, pos, t, w - 0.033, s.rng.uniform(4.727, 8.038))
            y -= w
    # Small chips, herbs and shoots gather where the gutter meets the wall.
    state = s.rng.bit_generator.state
    with s.group("verge"):
        for j in range(138):
            k = (-1) ** j
            x = k * (span * 0.5 - 0.036)
            y = s.rng.uniform(-72, -6)
            p = V([x, y, 0.032])
            for a in range(6):
                q = p + s.rng.uniform(-0.11, 0.11, 3) * V([1, 1, 0])
                v = V([cos(a), sin(a), s.rng.uniform(0.926, 2.717)]) * s.rng.uniform(
                    0.042, 0.13
                )
                d = 0.016 * unit(np.cross(v, Z))
                s.quad(
                    q - d * 0.11,
                    q + v * 0.545 + d,
                    q + v,
                    q + v * 0.39 - d,
                    "fresh" if a % 2 else "straw",
                )
    s.rng.bit_generator.state = state
    # Backdrop in the reverse direction, separated by an open junction.
    for j in range(-2, 3):
        house(s, 30 + j, V([j * 5.9, -91, 0]), 0, 5.82, 6.4, 0)
    with s.group("ties"):
        if lane:
            for i, y in enumerate([-20.21, -33.459, -53.156, -66.411]):
                a = V([-1.432, y, 2.923 + i * 0.139])
                b = V([1.493, y + 0.347, 3.113 + i * 0.181])
                s.rod(a, b, 0.019, "wicker", 6)
                cloth(
                    s, a + 0.287 * X, b - 1.573 * X, 0.769, "flax" if i % 2 else "teal"
                )
    s.figure(-(span * 0.5 - 0.723), -24.532, 0.029)
    route(s, "toward-gate", (0, -45, 0.032), (0, -25, 0.032))
    s.at(
        "walk",
        (-0.173 if lane else 1.28, -45, 1.68),
        (-0.12, -25, 2.34),
        76 if lane else 68,
    )
    s.at("return", (-0.39, -24.5, 1.728), (0.111, -46, 2.522), 71)
    s.at("gate", (0.41, -17, 1.64), (0, -3.32, 3.604), 68)
    if not lane:
        s.at("rut", (-2.252, -36.07, 0.421), (-0.76, -33.42, 0.083), 64)
    for i, loc, R, x, h in s.stops:
        if i in (0, 1, 2, 3, 4, 5, 6, 7, 14, 18, 20, 21):
            eye = loc + R @ V([-x * 0.458, -(1.879 if lane else 2.691), 1.409])
            s.at(
                "door" + str(i),
                eye,
                loc + R @ V([-0.243 * x, -0.058, 1.119]),
                84 if lane else 73,
            )
    for i, loc, R, x, h in s.stops[:6]:
        s.at(
            "prop" + str(i),
            loc + R @ V([-x + 0.781, -1.713, 1.074]),
            loc + R @ V([-x, -0.201, 0.516]),
            61,
        )
    c = s.wicks[0]
    s.at("lamp", c + V([1.16, -0.673, 0.173]), c + Z * 0.19, 54)


def roofs(s):
    hills(s)
    skyline(s)
    for k, t in enumerate([-1, 1]):
        y = -43.52
        for i in range(15):
            w = s.rng.uniform(4.91, 6.614)
            c = V([t * s.rng.uniform(1.293, 1.976), y + w * 0.5, 0])
            n = k * 15 + i
            house(s, n, c, t, w - 0.193, 6.461, 1, force=6.149 if n == 6 else None)
            if n == 6:
                home = c
            y += w
    with s.group("near-roof"):
        x, y, _ = home
        ladder(s, x - 3.147, y + 2.072, 6.151, 1.987)
        s.B(x - 3.132, y + 2.342, 6.151, 1.716, 0.638, 1.997, "wallrock", 0.047)
        s.B(x - 3.132, y + 2.341, 8.099, 1.846, 0.772, 0.121, "coping", 0.026)
        laundry(s, x - 5.012, y + 0.787, 6.151, 2.229)
        vessel(s, x - 0.859, y + 0.131, 6.151, 0.811, "clay")
    s.figure(x - 1.407, y + 0.677, 6.15)
    s.at(
        "walk", (x - 5.844, y - 2.327, 7.858), (x - 2.451, y + 2.348, 7.189), 92, 0.0073
    )
    s.at("overlook", (-8, -27, 13.668), (9.191, 15, 5.191), 78, 0.0097)
    s.at("cloth", (x - 2.716, y - 1.861, 7.583), (x - 4.961, y + 0.746, 7.13), 68)
    s.slots.append(("scale-roof", x - 1.407, y + 0.677, 6.15, 0, 1.7))


def build(name, seed=37, width=None):
    if name not in NAMES:
        raise ValueError(name)
    s = District(name, seed)
    if name == "outside":
        approach(s)
        for t in (-1, 1):
            for j in range(11):
                house(
                    s,
                    11 * (t > 0) + j,
                    V([t * (4.899 + 6.72 * (j % 5)), -10.547 - j // 5 * 8.294, 0]),
                    t,
                    5.716,
                    6.37,
                    0,
                )
        route(s, "depart", (0, 4, 0.075), (0, 24, 0.075))
        s.at("walk", (1.277, 3.92, 1.637), (-1.373, 21.63, 1.127), 73)
        s.at("return", (-2.143, 15.655, 1.63), (0, 0, 3.627), 72)
        s.at("marker", (-0.35, 7.36, 1.31), (-2.773, 9.68, 0.72), 61)
        s.figure(1.836, 12.224, 0.039)
    elif name == "roofs":
        roofs(s)
    else:
        lane = name == "lane"
        if width is None:
            width = 2.474 if lane else 5.733
        a, b = (2, 3) if lane else (4, 8)
        if not a <= width <= b:
            raise ValueError("width outside street range")
        s.width = width
        street(s, lane, width)
    # A deterministic permutation lets lamps wake in different houses.
    seq = s.rng.permutation(len(s.wicks))
    rank = np.argsort(seq)
    s.lights = [s.wicks[i] for i in seq]
    for p in s.parts:
        if p.node.startswith(("Window-", "Wick-")):
            label, k = p.node.split("-")
            p.node = label + "-%03d" % (rank[int(k) - 1] + 1)
    from level import adjust

    adjust(s)
    return s
