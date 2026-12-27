"""A folded single sheet. Narrow panels turn back on themselves around rounded creases."""

from builders import *


def folded(m):
    paper = V([0.932, 0.813, 0.603])
    # Trace the folded strip from the left return under the packet to the sealing edge.
    # Pairs are local x and height in metres. Cumulative distance is derived below.
    bends = []

    def line(x, z):
        if bends:
            a, b = bends[-1]
            n = max(1, int(abs(x - a) / 0.0035))
            bends.extend(
                (a + (x - a) * i / n, b + (z - b) * i / n) for i in range(1, n + 1)
            )
        else:
            bends.append((x, z))

    def fold(x, z, rad, side):
        bends.extend(
            (x + side * rad * cos(t), z + rad * sin(t))
            for t in lin(-pi / 2, pi / 2, 10)[1:]
        )

    line(-0.009, 0.0)
    line(0.059, 0.0)
    fold(0.059, 0.000435, 0.000435, 1)
    line(-0.059, 0.00087)
    fold(-0.059, 0.00127, 0.00040, -1)
    line(0.029, 0.00167)
    line(0.0582, 0.00167)
    fold(0.0582, 0.00199, 0.00032, 1)
    line(-0.006, 0.00231)
    x, h = V(bends).T
    distance = np.r_[0, np.cumsum(np.linalg.norm(np.diff(bends, axis=0), axis=1))]
    a, b = np.meshgrid(np.arange(len(x)), lin(-1, 1, 28))
    xx = x[a]
    hh = h[a]
    yy = 0.03975 * b
    curve = (hh / 0.00231) * (
        0.00015 * sin(66 * xx + 2 * b) + 0.00021 * b * b + 0.000035 * cos(411 * xx - b)
    )
    p = xyz(
        xx + 0.00027 * b * b, yy + 0.00056 * xx + 0.00014 * sin(88 * xx), hh + curve
    )
    lip = (a >= len(x) - 18) * np.maximum(0, 1 - (len(x) - 1 - a) / 17)
    p[..., 2] += 0.00082 * lip**4 * (0.24 + 0.76 * b**2)
    p[..., 1] -= 0.00167 * lip * (0.3 + b)
    p[..., 0] += 0.0016 * lip * b
    m.grid("fold", LAID, p, distance[a], yy, paper)
    for j, z in enumerate((0.00024, 0.00051)):
        # The doubled edges at head and tail show the transverse folds inside the outer return.
        u, t = np.meshgrid(lin(-1, 1, 42), lin(-1, 1, 20))
        y = 0.03986 * t + 0.00017 * sin(2 * u + j)
        s = xyz(0.05879 * u, y, z + 0.00011 * u * u + 0.000061 * sin(3 * t + u))
        m.grid("turn-in", LAID, s, u * 0.059, y, paper * (0.88 + 0.056 * j))
        for k in (0, -1):
            low = s[k].copy()
            low[:, 2] = 0.0
            m.grid(
                "rolled-edge",
                LAID,
                V([s[k], low]),
                s[k, :, 0][None, :] + np.zeros((2, 1)),
                V([[0.0], [0.00057]]),
                paper * 0.79,
            )
    # Marginal fold lines, parallel to the edges, disappear below the two overlapping panels.
    for j in (-1, 1):
        m.bar(
            "lap",
            [-0.059, j * 0.0397, 0.00054],
            [0.059, j * 0.0397, 0.00054],
            0.00039,
            paper * 0.84,
            LAID,
            10,
        )
    # A compressed wax pool, recessed face and raised device.
    center = V([-0.006, 0.0023, 0.0])
    rho = [
        0.00001,
        0.0109,
        0.0148,
        0.0152,
        0.0148,
        0.0136,
        0.0121,
        0.0118,
        0.0107,
        0.0102,
        0.00001,
    ]
    levels = [
        0.0015,
        0.00151,
        0.0022,
        0.0032,
        0.0042,
        0.0049,
        0.0053,
        0.0062,
        0.0065,
        0.00452,
        0.00459,
    ]
    u, v = np.meshgrid(lin(0, 2 * pi, 120), levels)
    g = np.clip((V(rho)[:, None] - 0.011) / 0.004, 0, 1)
    r = V(rho)[:, None] * (
        1
        + g
        * (
            0.057 * sin(3 * u + 0.45)
            + 0.052 * cos(5 * u + 2.3)
            + 0.027 * sin(11 * u + 2)
            + 0.025 * sin(14 * u + 0.72)
        )
    )
    z = v + 0.00038 * g * sin(4 * u + 0.65) + 0.00018 * g * cos(9 * u)
    wax = V([0.417, 0.019, 0.009])
    m.grid(
        "wax",
        FLAT,
        xyz(r * cos(u), r * sin(u), z) + center,
        u,
        v,
        wax * (0.81 + 0.181 * sin(3 * u + v * 550))[..., None],
    )
    m.loop(
        "stamp",
        center + Z * 0.00481,
        X * 0.00879,
        Y * 0.00879,
        0.00043,
        red * 1.27,
        FLAT,
        60,
    )
    m.loop(
        "stamp",
        center + Z * 0.00477,
        X * 0.00786,
        Y * 0.00786,
        0.00032,
        red * 0.85,
        FLAT,
        58,
    )
    for t in np.arange(8) * pi / 4:
        R = X * cos(t) + Y * sin(t)
        T = np.cross(Z, R)
        m.loop(
            "flower",
            center + Z * 0.00472 + R * 0.00448,
            R * 0.0026,
            T * 0.00126,
            0.00048,
            wax * 1.24,
            FLAT,
            19,
        )
    m.ball("flower", center + Z * 0.00465, [0.00176, 0.00176, 0.00074], red * 1.44, 20)


def board(m):
    # Genesis 1:3, Latin Vulgate. Hand-cut Roman capitals with angled terminals.
    strokes = {
        "F": [[[0, 0], [0, 1], [0.66, 1]], [[0, 0.55], [0.5, 0.55]]],
        "I": [[[0.14, 0], [0.14, 1]], [[0, 1], [0.28, 1]], [[0, 0], [0.28, 0]]],
        "A": [[[0, 0], [0.33, 1], [0.698, 0]], [[0.132, 0.378], [0.562, 0.378]]],
        "T": [[[0, 1], [0.728, 1]], [[0.364, 1], [0.364, 0]]],
        "L": [[[0, 1], [0, 0], [0.627, 0]]],
        "V": [[[0, 1], [0.361, 0], [0.709, 1]]],
        "X": [[[0, 0], [0.7, 1]], [[0.695, 0], [0, 1]]],
    }
    line = "FIAT LVX"
    widths = [
        0.407 if ch == " " else max(x for st in strokes[ch] for x, _ in st) + 0.174
        for ch in line
    ]
    height = 2.013 / sum(widths)
    origin = -0.994
    chalk = V([0.943, 0.807, 0.542])
    # The backing and frame have their rear faces in contact with the original panel.
    m.brick(
        "board-field",
        [0, 2.737, 2.193],
        [2.264, 0.014, 1.005],
        V([0.122, 0.065, 0.032]),
        OAK,
    )
    for s in [-1, 1]:
        m.brick(
            "board-trim",
            [0, 2.706, 2.193 + s * 0.482],
            [2.346, 0.056, 0.05],
            walnut,
            OAK,
        )
        m.brick(
            "board-trim", [s * 1.141, 2.706, 2.193], [0.054, 0.056, 0.931], walnut, OAK
        )
        m.brick(
            "rule",
            [0, 2.728, 2.193 + s * 0.265],
            [2.048, 0.004, 0.006],
            chalk * 0.65,
            FLAT,
        )
    for ch, w in zip(line, widths, strict=True):

        def at(p, origin=origin):
            return V([origin + p[0] * height, 2.729, 2.195 + (p[1] - 0.5) * height])

        for stroke in strokes.get(ch, []):
            for a, b in zip(stroke[:-1], stroke[1:], strict=True):
                p, q = at(a), at(b)
                tangent = unit(q - p)
                normal = np.cross(Y, tangent)

                def dash(u, v, width):
                    m.brick(
                        "lettering",
                        (u + v) * 0.5,
                        [np.linalg.norm(v - u) + 0.003, width, 0.0035],
                        chalk,
                        FLAT,
                        axes=V([unit(v - u), np.cross(Y, unit(v - u)), Y]),
                    )

                thick = (
                    0.018
                    if abs(tangent[2]) < 0.8
                    else (0.017 if tangent[0] * tangent[2] > 0 else 0.029)
                )
                dash(p, q, thick)
                for end in (p, q):
                    dash(
                        end - normal * thick * 0.97, end + normal * thick * 0.97, 0.009
                    )
        origin += w * height
