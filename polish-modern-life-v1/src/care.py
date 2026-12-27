"""Family waiting, clinical circulation and a quiet recovery room."""

from kit import *


def fluorescent(x, y, z):
    gbox("Panel", (x, y, z - 0.016), (0.493, 1.183, 0.036), ivory, "White")
    gbox("Panel", (x, y, z - 0.038), (0.461, 1.138, 0.016), lightblue, "Lamp")
    for dy in [-0.56, -0.402, -0.218, 0, 0.218, 0.402, 0.56]:
        gbox("Diffuser", (x, y + dy, z - 0.054), (0.469, 0.008, 0.021), grey, "Steel")
    light((x, y, z - 0.13), 1.78, (0.916, 0.948, 1), 0.451, 0.154)


def rollfeet(x, y, z=0.104):
    for off in [-0.037, 0.037]:
        ring("Caster", "Ink", (x + off, y, z), z * 0.69, ink, z * 0.28, roll(pi / 2))
    pole("Caster", "Steel", (x - 0.054, y, z), (x + 0.054, y, z), z * 0.48, iron)
    pole("Caster", "Steel", (x, y, z), (x, y, z * 2.134), 0.021, grey)


def wheelchair(p, a=0):
    with at(p, a):
        gbox("Sling", (0, 0, 0.46), (0.489, 0.411, 0.041), blueblack, "Canvas")
        box(
            "Sling",
            (0, 0.189, 0.699),
            (0.481, 0.047, 0.446),
            blueblack,
            "Canvas",
            0.019,
            axis(-0.14),
        )
        for s in [-1, 1]:
            x = s * 0.25
            ring(
                "Wheel",
                "Ink",
                (x * 1.183, 0.054, 0.299),
                0.275,
                ink,
                0.024,
                roll(pi / 2),
            )
            ring(
                "Wheel",
                "Steel",
                (x * 1.29, 0.054, 0.299),
                0.236,
                iron,
                0.011,
                roll(pi / 2),
            )
            for r in np.linspace(0, 2 * pi, 21):
                pole(
                    "Spokes",
                    "Steel",
                    (x * 1.156, 0.054, 0.299),
                    (x * 1.179, 0.054 + 0.265 * cos(r), 0.299 + 0.265 * sin(r)),
                    0.0026,
                    grey,
                    4,
                )
            rollfeet(x, -0.194, 0.071)
            tube(
                "Back",
                "Steel",
                [
                    (x, 0.381, 0.97),
                    (x, 0.218, 0.969),
                    (x, 0.139, 0.319),
                    (x, -0.167, 0.191),
                    (x, -0.354, 0.17),
                ],
                0.023,
                iron,
                8,
            )
            pole("Grip", "Ink", (x, 0.279, 0.969), (x, 0.394, 0.969), 0.027, ink)
            gbox("Rest", (x * 0.744, -0.421, 0.155), (0.164, 0.196, 0.028), ink, "Ink")
            gbox("Arm", (x, 0, 0.672), (0.059, 0.461, 0.037), blueblack, "Ink")
            pole("Arm", "Steel", (x, -0.129, 0.341), (x, -0.129, 0.66), 0.018, iron)


def rails(a, y0, y1):
    y = (y0 + y1) / 2
    for z, h, mat, c in [
        (0.514, 0.168, "White", sea),
        (0.904, 0.091, "Pine", 0.911),
        (0.829, 0.029, "White", teal),
    ]:
        gbox("Rail", (a, y, z), (0.093, y1 - y0, h), c, mat)


def make_corridor():
    shell(3.716, 16, 2.964, win=False)
    for y in np.arange(-6.744, 7.4, 2.516):
        fluorescent(0, y, 2.964)
    for s in [-1, 1]:
        for y in [-6.289, -2.379, 1.531, 5.441]:
            x = s * 1.72
            door((x, y, 0), -s * pi / 2, sea)
            for z, d, h, c in [
                (1.511, 0.219, 0.389, grey),
                (1.512, 0.197, 0.356, blueblack),
            ]:
                gbox(
                    "SafetyGlass",
                    (x - s * (0.029 if c == grey else 0.037), y, z),
                    (0.015, d, h),
                    c,
                    "Enamel",
                )
            gbox(
                "Call",
                (x - s * 0.031, y + 0.732, 2.119),
                (0.174, 0.126, 0.062),
                cream,
                "Lamp",
            )
            rails(x, y + 0.59, min(7.843, y + 3.328))
            if s == -1:
                print_art((x - 0.017, y + 1.819, 1.574), pi / 2)
    wheelchair((-1.106, 2.696, 0), 0.302)
    still_life((1.192, 0.122, 0.905))
    for z in [0, 1]:
        with at((0, 7.902 if z else -7.902, 1.973), 0 if z else pi):
            pole("Clock", "Steel", (0, 0, 0), (0, -0.062, 0), 0.202, grey, 32)
            pole("Clock", "White", (0, -0.061, 0), (0, -0.067, 0), 0.187, cream, 32)
            for i in range(12):
                a = i * pi / 6
                pole(
                    "Tick",
                    "Ink",
                    (0.158 * cos(a), -0.069, 0.158 * sin(a)),
                    (0.178 * cos(a), -0.069, 0.178 * sin(a)),
                    0.004,
                    ink,
                    5,
                )
            for x, h in [(-0.081, 0.038), (0.134, 0.053)]:
                pole("Hand", "Ink", (0, -0.07, 0), (x, -0.07, h), 0.006, ink)
    for s in [-1, 1]:
        gbox("Stripe", (s * 0.912, 0, 0.0013), (0.068, 15.81, 0.0016), teal, "White")
    stands.extend([[0.129, 0.623, 0], [-0.711, -2.12, 180]])


def make_lounge():
    shell(6.982, 6.374, 2.936, tone=(0.864, 0.843, 0.786))
    for x in [-1.883, 1.772]:
        for y in [-1.48, 1.646]:
            fluorescent(x, y, 2.936)
    for j in range(5):
        for i, y in enumerate([-0.416, 2.619]):
            seat((-2.367 + j * 0.677, y), 0, tint=blue if j % 3 else sea, mark=j == 2)
    for y in [1.406, 0.71, 0.014, -0.682, -1.378]:
        seat((2.898, y), -pi / 2, mark=y == 0.71, tint=olive)
    for x in [-2.117, 0.149]:
        print_art((x, 3.08, 1.587))
    still_life((1.395, 2.474, 0.581))
    wheelchair((2.502, 2.047, 0), -0.967)
    bag((-2.692, -0.827, 0), 0.333)
    book((-0.374, -0.47, 0.452), 0.121)
    gbox("Rack", (3.197, 2.833, 1.283), (0.132, 0.43, 0.727), teal, "White")
    for j in range(4):
        gbox(
            "Magazine",
            (3.134, 2.816, 1.051 + j * 0.158),
            (0.127, 0.282, 0.236),
            pal[j],
            "Cotton",
        )
    blooms((3.011, -2.422, 0), 1.878)
    stands.extend([[1.624, -0.52, 0], [0.439, -1.887, 130]])


def make_recovery():
    shell(5.31, 5.672, 2.941)
    for x in [-1.699, 1.376]:
        fluorescent(x, 0.315, 2.941)
    for x in [-0.423, 0.423]:
        for y in [0.16, 1.761]:
            rollfeet(x, y, 0.089)
            pole("Support", "Steel", (x, y, 0.183), (x, y, 0.567), 0.043, iron)
        for y in [0.582, 1.463]:
            with at((x * 1.33, y, 0.553)):
                tube(
                    "Rail",
                    "White",
                    [
                        (0, -0.347, 0),
                        (0, -0.347, 0.327),
                        (0, -0.305, 0.383),
                        (0, 0.304, 0.383),
                        (0, 0.347, 0.32),
                        (0, 0.347, 0),
                    ],
                    0.027,
                    lightblue,
                    9,
                )
                for y1 in [-0.181, -0.037, 0.111, 0.231]:
                    pole(
                        "Rail", "White", (0, y1, 0), (0, y1, 0.36), 0.011, lightblue, 7
                    )
    gbox("Cradle", (0, 0.955, 0.52), (1.143, 2.233, 0.104), 0.863, "White")
    rounded(
        "Mattress", "Cotton", (0, 0.953, 0.631), (1.091, 2.223, 0.157), ivory, ex=0.17
    )
    rounded(
        "Mattress",
        "Cotton",
        (0, 1.598, 0.856),
        (0.941, 0.671, 0.257),
        cream,
        axis(0.216),
        ex=0.47,
        dimple=0.413,
    )
    for y in [-0.159, 2.032]:
        box("Board", (0, y, 0.692), (1.178, 0.083, 0.467), sea, "White", 0.032)
        box(
            "Board",
            (0, y - 0.051, 0.724),
            (0.815, 0.021, 0.12),
            lightblue,
            "White",
            0.008,
        )
    u, v = np.meshgrid(np.linspace(-1, 1, 59), np.linspace(0, 1, 58))
    z = (
        0.756
        + 0.061 * np.sin(3 * v + u)
        + 0.018 * np.cos(8 * v - 12 * u)
        + 0.009 * np.sin(33 * u + 26 * v)
        - 0.172 * u**12
    )
    fabric(
        "Cover",
        np.stack([u * 0.553, -0.07 + v * 1.432 + 0.029 * np.cos(6 * u), z], 2),
        "Cotton",
        lightblue,
        1,
        0.009,
        ([-5, -7, -9], blue),
    )
    gbox("Service", (0, 2.663, 1.327), (3.47, 0.138, 0.311), lightblue, "White")
    for x in [-1.197, -0.332, 0.596, 1.347]:
        outlet((x, 2.584, 1.332))
    for x in [-1.474, -1.301]:
        pole(
            "Connector", "Steel", (x, 2.59, 1.349), (x, 2.536, 1.349), 0.044, brass, 15
        )
    print_art((0.117, 2.72, 2.104))
    # No readout, alarms or emissive controls.
    pole("Stand", "Steel", (-1.131, 1.137, 0), (-1.131, 1.137, 1.468), 0.037, iron, 13)
    for z in [0.085, 1.121]:
        gbox("Shelf", (-1.131, 1.137, z), (0.509, 0.351, 0.047), teal, "White")
    box(
        "Display",
        (-1.131, 1.095, 1.429),
        (0.617, 0.223, 0.41),
        lightblue,
        "Enamel",
        0.035,
    )
    box(
        "Dark",
        (-1.165, 0.976, 1.45),
        (0.478, 0.017, 0.295),
        (0.018, 0.042, 0.049),
        "Ink",
        0.009,
    )
    for z in [1.35, 1.477]:
        pole("Knob", "Enamel", (-0.882, 0.976, z), (-0.882, 0.938, z), 0.031, grey, 13)
    for i in range(2):
        tube(
            "Wire",
            "Ink",
            [
                (-1.39, 0.941, 1.279),
                (-1.54 - i * 0.041, 1.137, 0.718),
                (-1.31, 1.351, 0.497),
                (-1.13, 1.331, 1.081),
            ],
            0.007,
            ink,
        )
    still_life((1.482, 1.594, 0.828))
    blooms((1.923, 1.398, 0.828), 0.81)
    seat((1.88, -0.32), -pi / 2)
    stands.extend([[-0.795, -0.811, 0], [0.965, 0.29, 117]])
