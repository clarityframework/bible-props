"""Layered refinements applied before export, no treatment of rendered images."""

from person import *
from scenes import LAYOUT, light, lights


def corridor():
    for side in D:
        x = 1.462 * side
        for i in range(-2, 3):
            y = i * 1.911
            with at((x, y, 0)):
                for d in D:
                    gbox(
                        "Window channel",
                        [-0.033 * side, 0.836 * d, 1.324],
                        [0.054, 0.052, 1.082],
                        ink,
                        "Ink",
                    )
                    gbox(
                        "Window channel",
                        [-0.034 * side, 0, 1.314 + 0.482 * d],
                        [0.054, 1.661, 0.065],
                        ink,
                        "Ink",
                    )
                gbox("Clear window", [-0.013 * side, 0, 1.307], [0.008, 1.63, 0.916], lightblue, "Glass")
                gbox("Rest", [-0.082 * side, 0, 0.805], [0.113, 1.75, 0.067], TUFA, "Steel")
        gbox("Trackside earth", [side * 16, 0, -0.258], [27.0, 125, 0.38], olive, "Earth")
        for j in range(17):
            y = -24 + j * 3.32
            x0 = side * (14.0 + 0.61 * cos(j))
            h = R(1.4, 4.65) if j % 4 else R(4.7, 6.1)
            gbox("Flats", [x0, y, h * 0.5], [4.9, 3.28, h + 0.1], V(blue) * R(0.44, 1.19), "Wall")
            for u in range(int(h / 1.96)):
                for v in D:
                    gbox(
                        "Distant glazing",
                        [x0 - side * 2.459, y + v * 0.745, 1.05 + 1.91 * u],
                        [0.055, 0.872, 0.874],
                        grey if j % 5 else honey,
                        "Pane" if (j + u) % 3 else "Ink",
                    )
            pole("Mast", "Steel", [side * 5.177, y, -0.112], [side * 5.177, y, 4.142], 0.048, iron)
        for h in [0.461, 0.881, 1.062, 2.839, 3.651]:
            pole(
                "Cable",
                "Steel",
                [side * 5.177, -22, h],
                [side * 5.177, 26, h],
                0.013 if h > 2 else 0.04,
                ink,
                8,
            )
        for d in D:
            pole(
                "Stanchion",
                "Steel",
                [side * 0.317, d * 1.235, 0],
                [side * 0.317, d * 1.235, 2.39],
                0.022,
                iron,
                15,
            )


def shade(k, key, fac):
    for arrays in parts.get(key, {}).values():
        for a in arrays:
            a[3].setflags(write=True)
            a[3][:] = np.array(a[3]) * fac


TUFA = (0.394, 0.376, 0.318)


def parts2(k, l, eye, look, lens):
    if l < 2:
        return eye, look, lens
    if k == "rail":
        parts.pop("Window reveal")
        parts.pop("Window")
        corridor()
        for p in lights:
            p[3] *= 1.343
        eye, look, lens = [0.429, -1.238, 1.496], [-1.004, 0.235, 1.374], 32
    if k == "ward":
        eye, look, lens = [0.592, -1.629, 1.186], [1.482, 0.037, 0.958], 36
        for p in lights[:-1]:
            p[3] *= 0.484
        # A service light below the bed rail grazes the blanket.
        light((0.691, 0.411, 0.971), 0.102, [0.459, 0.748, 1], 0.176, 0.116)
        for s in D:
            pole(
                "Bed grab bar",
                "Enamel",
                [s * 0.578, 0.047, 0.615],
                [s * 0.578, 0.047, 0.949],
                0.027,
                cream,
                12,
            )
            pole(
                "Bed grab bar",
                "Enamel",
                [s * 0.578, 0.047, 0.936],
                [s * 0.578, 0.638, 0.936],
                0.029,
                cream,
                12,
            )
            pole(
                "Bed grab bar",
                "Enamel",
                [s * 0.578, 0.631, 0.615],
                [s * 0.578, 0.631, 0.949],
                0.027,
                cream,
                12,
            )
    if k == "tea":
        eye, look, lens = [3.811, -2.156, 1.384], [3.103, -1.241, 0.815], 45
        ring("Tannin", "Enamel", [3.377, -1.263, 0.084 + 0.759], 0.0433, umber, 0.0012)
        ring("Drip", "Enamel", [3.462, -1.421, 0.7598], 0.0439, V(umber) * 1.55, 0.00084)
        tube("Spoon", "Steel", [[3.409, -1.381, 0.767], [3.462, -1.191, 0.766]], 0.004, iron, 10)
        oval("Spoon", "Steel", [3.467, -1.166, 0.767], [0.017, 0.034, 0.006], iron, 21, spin(-0.269))
    if k == "wake":
        eye, look, lens = [-2.84, -3.941, 1.416], [0.024, 0.864, 1.181], 29
        for i, p in enumerate(lights):
            p[3] *= 0.466 if i > 4 else 1.422
        for j in range(4):
            for d in D:
                x = d * 3.481
                y = -3.2 + j * 2.067
                box("Framed light", [x, y, 1.585], [0.094, 1.421, 1.873], umber, "Pine", 0.013)
                box("Opal", [x - d * 0.06, y, 1.578], [0.067, 1.298, 1.741], MILK, "Pane", 0.011)
                for h in range(9):
                    gbox(
                        "Blinds",
                        [x - d * 0.094, y, 0.854 + 0.181 * h],
                        [0.061, 1.312, 0.029],
                        ivory,
                        "White",
                    )
        ring("Wreath", "Knit", [-0.754, 3.53, 1.233], 0.321, forest, 0.044, axis(pi / 2))
        for a in np.linspace(0, 2 * pi, 45, endpoint=False):
            t = V([-0.754 + 0.312 * cos(a), 3.472, 1.233 + 0.313 * sin(a)])
            for i in range(6):
                oval(
                    "Daisies",
                    "Cotton",
                    t + V([cos(i * 1.047), 0, sin(i * 1.047)]) * 0.032,
                    [0.022, 0.026, 0.022],
                    MILK * R(0.641, 0.949),
                    7,
                )
            oval("Daisies", "Cotton", t - Y * 0.018, [0.022, 0.013, 0.022], honey, 8)
        for d in D:
            pole(
                "Easel",
                "Oak",
                [-0.754 + d * 0.173, 3.51, 0.81],
                [-0.754 + d * 0.148, 3.51, 1.014],
                0.018,
                umber,
            )
        for x in [1.121, 1.306]:
            pole("Memorial", "Cotton", [x, 3.531, 0.799], [x, 3.531, 1.143], 0.042, cream)
            oval("Flame", "Lamp", [x, 3.531, 1.159], [0.008, 0.009, 0.022], honey)
            light((x, 3.399, 1.167), 0.031, warm, 0.069, 0.053)
    if k == "chapel":
        eye, look, lens = [-1.691, -1.941, 1.293], [-0.139, 0.785, 1.151], 35
        for h in (2.227, 3.135):
            pole("Fastener", "Steel", [0, 5.351, h], [0, 5.598, h], 0.018, iron)
        for x in (-2.04, 2.04):
            gbox("Recess", [x, 5.464, 2.139], [1.224, 0.148, 2.687], umber, "Oak")
            for i in range(3):
                for j in range(6):
                    gbox(
                        "Glass panel",
                        [x + (i - 1) * 0.374, 5.363, 1.119 + j * 0.417],
                        [0.354, 0.063, 0.401],
                        [blue, honey, cream, teal, wine][(i + j * 3) % 5],
                        "Pane",
                    )
            light((x, 4.981, 2.337), 2.434, [1, 0.708, 0.518], 0.814, 0.165)
    if k == "sedan":
        eye, look, lens = [-0.142, 2.679, 1.456], [-0.318, 0.124, 1.011], 49
        for p in lights:
            if p[3] > 40:
                p[3] *= 0.25
        lights[-1][3] = 0.284
        # A cooler, low light stays below the driver's eyes.
        light((-0.281, 0.365, 0.913), 0.074, [0.676, 0.856, 1], 0.083, 0.064)
    return eye, look, lens


MILK = V([0.95, 0.908, 0.842])


def third(k, eye, look, lens):
    if k == "rail":
        # Tie the underframe and rails to the embankment under the passenger floor.
        gbox("Ballast", [0, 0, -0.633], [6.0, 45.0, 0.408], grey, "Earth")
        gbox("Carriage underframe", [0, 0, -0.197], [2.733, 9.774, 0.167], ink, "Steel")
        for d in D:
            pole("Track", "Steel", [d * 0.71, -22, -0.413], [d * 0.71, 22, -0.413], 0.055, iron, 10)
            for y in [-3.998, -3.624, 3.577, 3.954]:
                pole("Wheel", "Steel", [d * 0.653, y, -0.229], [d * 0.769, y, -0.229], 0.138, ink, 30)
        for y in [-3.619, 1.137, 3.554]:
            for d in D:
                gbox("Grab lug", [d * 0.363, y, 2.272], [0.044, 0.074, 0.236], iron, "Steel")
        for s in D:
            for i in range(7):
                y = -1.65 + i * 0.32
                box(
                    "Route stripe",
                    [s * 1.383, y, 1.996],
                    [0.02, 0.319, 0.089],
                    blueblack,
                    "Enamel",
                    0.004,
                )
                oval(
                    "Stop dot",
                    "White",
                    [s * 1.366, y, 1.997],
                    [0.018, 0.025, 0.024],
                    honey if i == 5 else ivory,
                    12,
                )
            pole("Vertical", "Steel", [s * 0.31, 1.683, 0.041], [s * 0.31, 1.683, 2.377], 0.018, iron, 16)
        for y in [-1.199, 2.884]:
            gbox("Barrier", [-1.375, y, 1.212], [0.125, 0.312, 2.317], MILK, "White")
            gbox("Rubber trim", [-1.303, y, 1.209], [0.028, 0.019, 2.293], ink, "Ink")
        light((-1.318, 1.312, 1.872), 1.123, [1, 0.751, 0.396], 0.144, 0.039)
        eye, look, lens = [0.397, -1.197, 1.492], [-1.036, 0.227, 1.508], 29
    if k == "chapel":
        eye, look, lens = [-1.723, -2.366, 1.19], [-0.121, 0.881, 1.241], 32
        for d in D:
            for y in [-3.883, -2.752, -1.621, -0.49, 1.663, 2.794]:
                pole(
                    "Finial",
                    "Oak",
                    [d * 0.781, y - 0.23, 0.934],
                    [d * 0.781, y - 0.23, 1.005],
                    0.043,
                    0.68,
                    16,
                )
                oval("Finial", "Oak", [d * 0.781, y - 0.23, 1.019], [0.048, 0.049, 0.048], 0.861, 16)
        light((-0.372, 0.108, 2.917), 0.799, [1, 0.747, 0.511], 0.148, 0.063)
    if k == "ward":
        # A drip chamber supported on a wheeled stand.
        for s in D:
            pole(
                "Drip stand",
                "Steel",
                [0.692, 0.474, 0.058],
                [0.692 + 0.138 * s, 0.485, 0.009],
                0.014,
                ink,
                9,
            )
        pole("Drip stand", "Steel", [0.692, 0.474, 0.05], [0.692, 0.474, 1.836], 0.014, iron, 13)
        pole("Hanger", "Steel", [0.69, 0.474, 1.824], [0.851, 0.474, 1.824], 0.009, iron, 10)
        box("Saline", [0.817, 0.474, 1.677], [0.127, 0.043, 0.249], lightblue, "Glass", 0.016)
        box("Label", [0.819, 0.449, 1.681], [0.095, 0.004, 0.119], MILK, "White", 0.001)
        pole("Valve", "White", [0.817, 0.474, 1.566], [0.817, 0.474, 1.503], 0.016, blue, 12)
        tube(
            "Line",
            "Glass",
            [
                [0.817, 0.474, 1.508],
                [0.815, 0.468, 1.246],
                [0.796, 0.439, 0.986],
                [0.722, 0.452, 0.869],
                [0.621, 0.486, 0.892],
                [0.553, 0.544, 0.922],
            ],
            0.0039,
            ivory,
            7,
        )
        eye, look, lens = [0.316, -1.842, 1.296], [1.297, 0.037, 0.947], 35
    if k == "wake":
        # Reverse side of the framed remembrance and black mourning ribbon.
        parts.pop("Picture")
        box(
            "Memorial frame",
            [0.084, 3.457, 1.057],
            [0.398, 0.051, 0.509],
            0.581,
            "Pine",
            0.011,
            axis(-0.104),
        )
        box("Mount", [0.084, 3.418, 1.057], [0.342, 0.014, 0.445], ivory, "White", 0.003, axis(-0.104))
        box("Motif", [0.084, 3.393, 1.092], [0.044, 0.019, 0.24], ink, "Oak", 0.002, axis(-0.104))
        box("Motif", [0.084, 3.388, 1.129], [0.156, 0.016, 0.042], ink, "Oak", 0.003)
        for s in D:
            tube(
                "Mourning ribbon",
                "Cotton",
                [
                    [0.095, 3.375, 1.292],
                    [0.095 + s * 0.182, 3.366, 1.156],
                    [0.095 + s * 0.162, 3.357, 0.941],
                ],
                0.014,
                ink,
                6,
            )
        for j in range(37):
            a = j * 2 * pi / 37 + 0.048 * cos(37 * j)
            t = V([-0.754 + 0.346 * cos(a), 3.468, 1.233 + 0.346 * sin(a)])
            for d in D:
                oval(
                    "Leaves",
                    "Leaf",
                    t + V([cos(a + 0.24 * d), -0.018, sin(a + 0.24 * d)]) * 0.034,
                    [0.065 + 0.027 * sin(a * 5), 0.021, 0.027],
                    forest * V([1.0, 1.0, 0.75]) * (0.68 + 0.327 * sin(j * 1.51)),
                    10,
                    roll(-a + 0.322 * d),
                )
        light((-0.419, 2.379, 1.984), 1.256, warm, 0.361, 0.028)
        eye, look, lens = [-2.27, -3.626, 1.409], [-0.024, 1.207, 1.123], 31
    if k == "tea":
        eye, look, lens = [3.792, -2.131, 1.489], [3.132, -1.273, 0.796], 48
        light((3.043, -0.808, 1.636), 0.481, [1, 0.815, 0.611], 0.27, 0.049)
        for i in range(12):
            oval(
                "Crumbs",
                "Cotton",
                [R(3.373, 3.51), R(-1.477, -1.408), 0.762],
                [0.003, 0.004, 0.0028],
                honey,
                8,
            )
    if k == "sedan":
        lights[-1][3] = 0.024
        light((-0.78, -0.316, 1.125), 0.069, [0.374, 0.58, 0.98], 0.221, 0.04)
        for s in D:
            x = s * 3.03
            pole("Bollard", "Steel", [x, -4.169, 0], [x, -4.169, 3.841], 0.068, iron)
            box("Canopy lamp", [x, -4.169, 3.751], [0.31, 0.276, 0.133], ivory, "Lamp", 0.027)
            light((x, -4.125, 3.631), 12, cool, 0.52, 0.021)
            gbox("Garage wall", [x * 2.05, -7.164, 1.741], [11.937, 0.571, 3.493], blueblack, "Wall")
            for i in range(6):
                gbox(
                    "Garage pane",
                    [x * s * 0.026 + s * (0.56 + i * 1.194), -6.862, 1.45],
                    [0.961, 0.163, 1.621],
                    [0.046 + 0.052 * (i % 4), 0.081 + 0.034 * (i % 3), 0.137] if i % 3 else blueblack,
                    "Lamp" if i % 3 else "Ink",
                )
        eye, look, lens = [-0.18, 2.759, 1.278], [-0.325, 0.182, 1.018], 45
    return eye, look, lens
