"""A shared office, desks, book stacks and a city bus."""

from care import *
from street import tree, house


def computer(p):
    with at(p):
        gbox("Base", (0, 0.162, 0.013), (0.265, 0.176, 0.024), grey, "Steel")
        pole("Mount", "Steel", (0, 0.161, 0.013), (0, 0.161, 0.291), 0.029, grey, 9)
        box(
            "Monitor",
            (0, 0.125, 0.312),
            (0.645, 0.064, 0.413),
            blueblack,
            "Ink",
            0.024,
            axis(-0.083),
        )
        gbox(
            "Display",
            (0, 0.087, 0.326),
            (0.621, 0.017, 0.366),
            (0.027, 0.053, 0.069),
            "Enamel",
            0.004,
            axis(-0.083),
        )
        box(
            "Keyboard",
            (-0.038, -0.139, 0.022),
            (0.44, 0.163, 0.026),
            0.61,
            "White",
            0.006,
            axis(-0.044),
        )
        for j in range(5):
            for i in range(16):
                if not j and 4 < i < 11:
                    continue
                gbox(
                    "Key",
                    (-0.223 + 0.025 * i, -0.193 + 0.025 * j, 0.037 - 0.0011 * j),
                    (0.021, 0.021, 0.009),
                    ivory,
                    "White",
                    0.001,
                )
        gbox("Space", (-0.037, -0.193, 0.037), (0.143, 0.021, 0.009), ivory, "White")
        lathe(
            "Mouse",
            "Enamel",
            (0.267, -0.137, 0),
            [(0.027, 0), (0.031, 0.008), (0.026, 0.031), (0.006, 0.041)],
            ink,
            16,
            stretch=(1, 1.918),
        )
        tube(
            "Wire",
            "Ink",
            [
                (0.271, -0.087, 0.015),
                (0.288, 0, 0.013),
                (0.265, 0.117, 0.018),
                (0.099, 0.244, 0.03),
                (0.047, 0.224, 0.173),
            ],
            0.003,
            ink,
            6,
        )


def make_office():
    shell(7.816, 7.161, 2.843, lightblue)
    for x in [-1.533, 1.443]:
        for y in [-0.882, 1.716]:
            desk((x, y, 0.753), 2.193, 0.86, True)
            seat((x, y - 0.792), pi, tint=blueblack)
            computer((x, y, 0.753))
            mug((x + 0.707, y - 0.176, 0.753), 0.114)
            book((x - 0.73, y, 0.753), -0.228)
            pen((x - 0.716, y - 0.017, 0.792), 0.169)
            tissue((x + 0.7, y + 0.144, 0.753), -0.091)
            keys((x - 0.549, y - 0.137, 0.753), 1.169)
            for j in range(4):
                gbox(
                    "Slip",
                    (x - 0.278 + j * 0.173, y + 0.431, 1.202 + R(-0.039, 0.087)),
                    (0.11, 0.003, 0.093),
                    pal[(j + int(4 * x)) % 9],
                    "Cotton",
                    0.001,
                    roll(0.092 * j),
                )
            pole(
                "PencilCup",
                "Steel",
                (x - 0.481, y + 0.217, 0.753),
                (x - 0.481, y + 0.217, 0.864),
                0.044,
                teal,
                14,
            )
            for j in range(9):
                pole(
                    "Pencil",
                    "Oak",
                    (x - 0.481, y + 0.217, 0.823),
                    (
                        x - 0.481 + R(-0.063, 0.061),
                        y + 0.219 + R(-0.044, 0.047),
                        R(0.911, 1.003),
                    ),
                    0.006,
                    pal[j],
                    6,
                )
            tube(
                "Cord",
                "Ink",
                [
                    (x + 0.13, y + 0.287, 0.951),
                    (x + 0.1, y + 0.306, 0.764),
                    (x - 0.056, y + 0.428, 0.763),
                    (x + 0.031, y + 0.436, 0.047),
                ],
                0.006,
                ink,
            )
            fluorescent(x, y, 2.843)
            gbox("Divider", (x, y + 0.484, 0.686), (2.389, 0.088, 1.37), teal, "Coat")
            gbox("Cap", (x, y + 0.484, 1.384), (2.394, 0.097, 0.032), grey, "Steel")
    for x in [-2.631, 0.887]:
        print_art((x, 3.462, 1.948))
    bag((-2.533, -1.567, 0.002), 0.16)
    blooms((2.179, -0.783, 0.753), 0.813)
    bottle((-1.959, -1.131, 0.753))
    details.extend(
        ["Mug", "Reader", "Pen", "Tissue", "Keys", "Tote", "Mouse", "Posy", "Bottle"]
    )
    stands.extend([[0.007, -1.396, 0], [-0.018, 0.613, 180]])


def make_classroom():
    shell(7.996, 8.725, 3.144)
    for x in [-2.213, 2.175]:
        for y in [-2.259, 1.193]:
            fluorescent(x, y, 3.144)
    for i, x in enumerate([-2.191, -0.842, 0.661, 2.123]):
        for j, y in enumerate([-2.66, -1.33, -0.016, 1.326]):
            u, v = x + R(-0.054, 0.054), y + R(-0.069, 0.069)
            desk((u, v, 0.741), 0.816, 0.548, True)
            seat(
                (u + 0.012, v - 0.548),
                pi,
                w=0.421,
                tint=[wine, teal, sea][(i + j) % 3],
                mark=False,
                school=True,
            )
            if (i + j) % 3 != 1:
                book(
                    (u - 0.116, v - 0.031, 0.741),
                    R(-0.38, 0.341),
                    col=pal[(i + 2 * j) % 7],
                )
                pen((u + 0.121, v - 0.096, 0.741), R(0.2, 2.85))
            if (i + 2 * j) % 5 == 0:
                bag((u - 0.447, v - 0.701, 0.001), -0.448, col=pal[(i + j) % 7])
    gbox("Board", (0, 4.217, 1.796), (5.642, 0.086, 1.587), 0.409, "Steel")
    gbox(
        "Board",
        (0, 4.161, 1.797),
        (5.534, 0.032, 1.516),
        (0.082, 0.174, 0.143),
        "Enamel",
    )
    gbox("Tray", (0, 4.053, 1.018), (5.517, 0.207, 0.036), ivory, "White")
    for j in range(6):
        pole(
            "Chalk",
            "Wall",
            (-0.833 + j * 0.137, 4.041, 1.047),
            (-0.714 + j * 0.137, 4.034, 1.047),
            0.011,
            cream,
        )
    # Unlabelled compass construction
    for center, r in [(-0.921, 0.473), (-0.342, 0.481)]:
        ring("Chalk", "Cotton", (center, 4.141, 1.837), r, ivory, 0.004, axis(pi / 2))
    tube(
        "Chalk",
        "Cotton",
        [
            (-1.512, 4.14, 1.839),
            (0.431, 4.14, 1.839),
            (-0.639, 4.14, 2.209),
            (-1.512, 4.14, 1.839),
        ],
        0.005,
        ivory,
        6,
    )
    for j in range(8):
        gbox(
            "BoardWork",
            (1.036 + j * 0.151, 4.137, 1.54 + j * 0.044),
            (0.117, 0.005, 0.24 + j * 0.088),
            sea if j % 2 else honey,
            "Cotton",
        )
    gbox("Eraser", (0.82, 4.071, 1.064), (0.176, 0.087, 0.051), 0.775, "Pine")
    desk((-1.717, 2.978, 0.793), 1.929, 0.731)
    scatter(-1.717, 2.978, 0.793)
    blooms((-2.437, 3.116, 0.793))
    for y in [-1.617, 0.913, 2.872]:
        print_art((3.863, y, 1.598), -pi / 2)
    seat((-1.63, 3.669), 0, tint=blueblack)
    details.extend(["Tote", "Chalk", "Eraser", "Posy"])
    stands.extend([[0.217, 2.914, 0], [1.379, -0.346, 180]])


def stacks(p, yaw, w):
    with at(p, yaw):
        gbox("Stacks", (0, 0.191, 1.086), (w, 0.056, 2.172), 0.473, "Oak")
        for x in [-w / 2, w / 2]:
            gbox("Ends", (x, 0, 1.093), (0.077, 0.432, 2.186), 0.591, "Oak")
        for i in range(7):
            z = 0.113 + i * 0.341
            gbox("Shelf", (0, 0, z), (w, 0.383, 0.051), 0.734, "Pine")
            if i == 6:
                continue
            x = -w / 2 + 0.038
            while x < w / 2 - 0.101:
                thick = R(0.031, 0.086)
                h = R(0.164, 0.279)
                d = R(0.163, 0.29)
                x += thick / 2
                gbox(
                    "Binding",
                    (x, 0.13 - d / 2, z + 0.026 + h / 2),
                    (thick, d, h),
                    V(pal[rng.integers(9)]) * R(0.48, 1.02),
                    "Coat",
                )
                if R() < 0.43:
                    gbox(
                        "Foil",
                        (x, 0.128 - d, z + 0.063),
                        (thick - 0.005, 0.005, 0.018),
                        ivory if R() < 0.57 else brass,
                        "Knit",
                    )
                x += thick / 2 + 0.004 + (0.091 if R() < 0.034 else 0)


def make_library():
    shell(9.331, 8.714, 3.407, tone=ivory, tile=False)
    for x in [-2.053, 1.841]:
        for y in [-2.126, 1.619]:
            fluorescent(x, y, 3.407)
    for x in [-3.067, -0.23, 2.581]:
        stacks((x, 3.973, 0), 0, 2.719)
    for y in [-1.587, 1.151]:
        stacks((3.784, y, 0), -pi / 2, 2.512)
    for x in [-2.248, 0.654]:
        desk((x, 0.216, 0.761), 2.084, 1.04)
        for dx in [-0.526, 0.508]:
            for y in [-0.717, 1.109]:
                seat((x + dx, y), pi if y < 0 else 0, tint=teal, mark=y < 0)
        scatter(x, 0.216, 0.761)
        for j in range(3):
            book(
                (x + 0.604, 0.427, 0.761 + 0.039 * j),
                R(-0.19, 0.224),
                "Returns",
                pal[j],
            )
        for dx in [-0.801, 0.816]:
            pole(
                "LampBase",
                "Steel",
                (x + dx, 0.216, 0.761),
                (x + dx, 0.216, 1.131),
                0.013,
                brass,
            )
            pole(
                "LampBase",
                "Steel",
                (x + dx, 0.216, 0.761),
                (x + dx, 0.216, 0.782),
                0.106,
                brass,
                21,
            )
            box(
                "Green",
                (x + dx, 0.216, 1.147),
                (0.321, 0.126, 0.101),
                forest,
                "Enamel",
                0.038,
            )
            light((x + dx, 0.216, 1.069), 0.094, warm, 0.123)
    bag((-2.328, -0.544, 0), 0.303)
    book((-2.082, 0.013, 0.761), 0.607, "Loan", blueblack)
    details.extend(["Tote", "Loan"])
    stands.extend([[-0.815, -0.814, 180], [1.178, 2.724, 0]])


def make_bus():
    gbox("Deck", (0, 0, -0.061), (2.547, 10.491, 0.122), (0.213, 0.257, 0.271), "Ink")
    gbox("Roof", (0, 0, 2.327), (2.552, 10.518, 0.217), cream, "White")
    for y in [-4.216, -2.089, 0.151, 2.281, 4.302]:
        fluorescent(0, y, 2.217)
    for s in [-1, 1]:
        for y in [s * 5.111]:
            for z, h in [(0.43, 0.881), (2.009, 0.514)]:
                gbox("Bulkhead", (0, y, z), (2.439, 0.154, h), lightblue, "White")
            gbox("Screen", (0, y, 1.318), (2.44, 0.03, 0.94), lightblue, "Glass")
        for z, h in [(0.412, 0.842), (2.069, 0.459)]:
            gbox("Flank", (1.22 * s, 0, z), (0.119, 10.428, h), sea, "White")
        for y in np.arange(-4.984, 5.086, 1.247):
            gbox("Pillar", (s * 1.216, y, 1.34), (0.151, 0.081, 1.11), blueblack, "Ink")
        gbox("Screen", (1.213 * s, 0, 1.34), (0.018, 10.281, 1.064), lightblue, "Glass")
        for z in [0.817, 1.794, 1.879]:
            gbox(
                "Trim",
                (1.167 * s, 0, z),
                (0.076, 10.372, 0.052),
                grey if z != 0.817 else ink,
                "Steel",
            )
        pole(
            "Rail",
            "Steel",
            (s * 0.411, -4.979, 1.984),
            (s * 0.411, 4.961, 1.984),
            0.021,
            honey,
            9,
        )
        for i, y in enumerate(np.arange(-4.33, 3.28, 0.941)):
            x = 0.777 * s
            seat(
                (x, y),
                pi,
                w=0.704,
                tint=teal if i % 3 else blue,
                mark=(i == 4 or i == 7),
                school=True,
            )
            gbox("Headrest", (x, y - 0.245, 0.922), (0.669, 0.059, 0.158), teal, "Coat")
            tube(
                "Grip",
                "Steel",
                [
                    (x - 0.147, y - 0.241, 0.941),
                    (x - 0.127, y - 0.242, 1.074),
                    (x + 0.127, y - 0.242, 1.074),
                    (x + 0.147, y - 0.241, 0.95),
                ],
                0.014,
                honey,
                8,
            )
            if i % 3 == 0:
                pole(
                    "Rail",
                    "Steel",
                    (s * 0.394, y - 0.34, 0.02),
                    (s * 0.394, y - 0.34, 2.227),
                    0.019,
                    honey,
                )
            else:
                gbox("Strap", (s * 0.404, y, 1.903), (0.02, 0.046, 0.169), ink, "Knit")
                ring(
                    "Loop",
                    "Enamel",
                    (s * 0.404, y, 1.738),
                    0.087,
                    honey,
                    0.016,
                    roll(pi / 2),
                )
        for y in [-5.271, 2.746]:
            tree((s * 4.152, y, -0.231), 4.753, 29)
            house((s * 8.316, y, -0.24), -s * pi / 2)
        gbox("Strip", (s * 0.333, 0, 0.002), (0.032, 10.401, 0.004), honey, "Knit")
    gbox("Ground", (0, 0, -0.41), (31, 65, 0.342), grey, "Earth")
    gbox("Dashboard", (-0.633, 4.659, 0.394), (1.112, 0.711, 0.787), blueblack, "Ink")
    ring("Wheel", "Ink", (-0.691, 4.129, 0.921), 0.226, ink, 0.026, axis(-0.661))
    pole("Wheel", "Steel", (-0.691, 4.569, 0.697), (-0.691, 4.119, 0.92), 0.064, grey)
    for i in range(3):
        pole(
            "Wheel",
            "Ink",
            (-0.691, 4.129, 0.921),
            axis(-0.661) @ [0.217 * cos(i * 2.094), 0.217 * sin(i * 2.094), 0]
            + [-0.691, 4.129, 0.921],
            0.019,
            ink,
        )
    seat((-0.647, 3.779), pi, tint=blueblack, mark=False)
    house((0, 17.447, -0.238), tone=cream)
    tree((-4.271, 12.814, -0.26), 6.321)
    for j, x in enumerate([-1, 1]):
        bag(
            (0.731 * x, -1.481 + j * 2.822, 0.452),
            -0.17 + 1.794 * j,
            col=wine if j else honey,
        )
    book((0.752, -2.447, 0.452), -0.249)
    pen((0.729, -2.447, 0.491), 0.313)
    keys((-0.714, -3.363, 0.452), -0.517)
    bottle((0.668, -3.372, 0.452))
    tissue((-0.191, 4.474, 0.789))
    details.extend(["Tote", "Reader", "Pen", "Keys", "Bottle", "Tissue"])
    stands.extend([[0, -2.767, 180], [0, 1.168, 0]])
