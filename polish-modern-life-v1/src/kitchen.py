from rooms import *


def counter():
    # One continuous low worktop with a real cut-out for the bowl.
    id = "Counter"
    for a, b in [(1.59, 2.514), (3.361, 4.591)]:
        box(
            id,
            ((a + b) / 2, 1.971, 0.889),
            (b - a, 0.672, 0.048),
            (0.591, 0.54, 0.448),
            "White",
            0.006,
            0,
            0.529,
        )
    for y, d in [(1.684, 0.098), (2.253, 0.117)]:
        box(
            id,
            (2.937, y, 0.889),
            (0.863, d, 0.048),
            (0.591, 0.54, 0.448),
            "White",
            0.006,
        )
    box(id, (3.076, 1.992, 0.351), (2.997, 0.584, 0.696), 0.531, "Oak")
    for i in range(6):
        x = 1.838 + i * 0.496
        box(
            id,
            (x, 1.679, 0.478),
            (0.491, 0.059, 0.764),
            (0.409, 0.546, 0.495),
            "White",
            0.005,
            0,
            0.519,
        )
        for s in [-1, 1]:
            box(
                id,
                (x + s * 0.19, 1.64, 0.482),
                (0.06, 0.022, 0.682),
                (0.407, 0.553, 0.507),
                "White",
            )
        for z in [0.155, 0.793]:
            box(id, (x, 1.64, z), (0.377, 0.022, 0.06), (0.407, 0.553, 0.507), "White")
        pole(id, "Steel", (x, 1.655, 0.715), (x, 1.608, 0.715), 0.013, brass)
        pole(id, "Oak", (x, 1.607, 0.715), (x, 1.59, 0.715), 0.027, 0.83, 16)
    id = "Sink"
    x, y = 2.937, 1.962
    box(id, (x, y, 0.72), (0.841, 0.463, 0.042), 0.49, "Steel", 0.018)
    for s in [-1, 1]:
        for z, w in [(0.82, 0.022), (0.907, 0.064)]:
            h = 0.184 if w < 0.03 else 0.023
            box(id, (x + s * 0.417, y, z), (w, 0.489, h), iron, "Steel", 0.009)
            box(id, (x, y + s * 0.227, z), (0.862, w, h), iron, "Steel", 0.009)
    pole(id, "Steel", (x, 2.161, 0.917), (x, 2.161, 1.178), 0.019, 0.81, 24)
    tube(
        id,
        "Steel",
        [
            (x, 2.044 + 0.117 * cos(t), 1.175 + 0.117 * sin(t))
            for t in np.linspace(0, pi, 28)
        ],
        0.018,
        0.718,
        16,
    )
    pole(id, "Steel", (x, 1.927, 1.133), (x, 1.927, 1.177), 0.022, 0.351, 24)
    for dx in [-0.139, 0.139]:
        pole(id, "Steel", (x + dx, 2.152, 0.911), (x + dx, 2.152, 0.974), 0.018, iron)
        pole(
            id,
            "Steel",
            (x + dx, 2.152, 0.964),
            (x + dx * 1.531, 2.152, 1.019),
            0.014,
            iron,
        )
    pole(id, "Steel", (x, 1.962, 0.744), (x, 1.962, 0.745), 0.047, 0.177, 32)
    for i in range(5):
        m = spin(i * 0.21) @ axis(0.022 + 0.004 * i)
        pos = V([2.805 + R(-0.004, 0.004), 1.96 + R(-0.004, 0.004), 0.751 + 0.022 * i])
        lathe(
            "Plates",
            "Enamel",
            pos,
            [
                (0.001, 0),
                (0.084, 0),
                (0.101, 0.006),
                (0.121, 0.015),
                (0.144, 0.041),
                (0.14, 0.046),
                (0.117, 0.024),
                (0.087, 0.011),
                (0.001, 0.01),
            ],
            ivory if i != 3 else blue,
            52,
            m,
        )
        ring("Plates", "Enamel", pos + m @ [0, 0, 0.04], 0.137, blue, 0.002, m)
        if i == 4:
            for j in range(21):
                a, r = R(0, 6.28), R(0.022, 0.096)
                p = pos + m @ [cos(a) * r, sin(a) * r, 0.0116]
                pole(
                    "Crumbs",
                    "Cotton",
                    p,
                    p + 0.002 * m[:, 2],
                    R(0.001, 0.007),
                    umber,
                    5,
                )
    glass("Rinse", 3.209, 2.049, 0.746, 0.043, 0.163)
    pos = V([3.139, 1.86, 0.75])
    lathe(
        "Cup",
        "Enamel",
        pos,
        [
            (0.001, 0),
            (0.039, 0),
            (0.058, 0.129),
            (0.052, 0.131),
            (0.034, 0.011),
            (0.001, 0.011),
        ],
        blue,
        37,
    )
    tube(
        "Cup",
        "Enamel",
        [
            pos + [0.039 + 0.048 * cos(t), 0, 0.069 + 0.046 * sin(t)]
            for t in np.linspace(-1.61, 1.537, 19)
        ],
        0.009,
        blue,
        8,
    )
    pole("Cup", "Enamel", pos + [0, 0, 0.012], pos + [0, 0, 0.027], 0.034, umber, 28)
    for x in [2.587, 2.973]:
        tube(
            "Spoons",
            "Steel",
            [(x, 1.843, 0.807), (x + 0.031, 1.953, 0.796), (x + 0.026, 2.063, 0.788)],
            0.005,
            iron,
            9,
        )
        lathe(
            "Spoons",
            "Steel",
            (x + 0.026, 2.066, 0.788),
            [(0.001, -0.013), (0.021, 0)],
            iron,
            24,
            stretch=(1, 1.494),
        )


def kettle():
    x, y, z = 3.971, 1.929, 0.914
    id = "Kettle"
    box(
        "Hob",
        (x, y, 0.927),
        (0.614, 0.507, 0.026),
        (0.084, 0.087, 0.082),
        "Steel",
        0.006,
    )
    for k in [0.156, 0.183]:
        ring("Hob", "Steel", (x, y, 0.946), k, 0.354, 0.004)
    lathe(
        id,
        "Enamel",
        (x, y, 0.951),
        [
            (0.001, 0),
            (0.114, 0),
            (0.137, 0.011),
            (0.153, 0.056),
            (0.149, 0.118),
            (0.127, 0.175),
            (0.083, 0.202),
            (0.081, 0.219),
            (0.063, 0.219),
            (0.001, 0.212),
        ],
        (0.628, 0.709, 0.676),
        56,
    )
    ring(id, "Steel", (x, y, 1.166), 0.082, 0.467, 0.005)
    lathe(
        id,
        "Steel",
        (x, y, 1.173),
        [(0.084, 0), (0.061, 0.014), (0.01, 0.023)],
        0.719,
        46,
    )
    pole(id, "Oak", (x, y, 1.186), (x, y, 1.222), 0.026, 0.285, 18)
    tube(
        id,
        "Steel",
        [
            (x + 0.136 * cos(t), y, 1.061 + 0.283 * sin(t))
            for t in np.linspace(0, pi, 36)
        ],
        0.011,
        iron,
        10,
    )
    tube(
        id,
        "Oak",
        [
            (x + 0.138 * cos(t), y, 1.061 + 0.283 * sin(t))
            for t in np.linspace(0.86, pi - 0.86, 28)
        ],
        0.021,
        0.332,
        13,
    )
    base = V([x - 0.111, y, 1.012])
    m = frame([-0.78, 0, 0.86])
    lathe(
        id,
        "Enamel",
        base,
        [
            (0.048, 0),
            (0.045, 0.058),
            (0.024, 0.173),
            (0.028, 0.184),
            (0.023, 0.187),
            (0.02, 0.149),
        ],
        (0.675, 0.746, 0.712),
        28,
        m,
    )
    pole(
        id, "Steel", base + m @ [0, 0, 0.176], base + m @ [0, 0, 0.179], 0.0215, ink, 20
    )


def sill():
    x, y, z = 3.617, 2.223, 1.061
    lathe(
        "HerbPot",
        "Earth",
        (x, y, z),
        [
            (0.001, 0),
            (0.081, 0),
            (0.109, 0.159),
            (0.123, 0.16),
            (0.122, 0.184),
            (0.103, 0.188),
            (0.1, 0.146),
        ],
        (0.773, 0.294, 0.123),
        48,
    )
    pole("HerbPot", "Earth", (x, y, z + 0.139), (x, y, z + 0.158), 0.102, 0.102, 42)
    for i in range(19):
        a = 2.39996 * i
        m = spin(a)
        length = R(0.11, 0.341)
        base = V([x, y, z + 0.156]) + m @ [R(0.003, 0.079), 0, 0]
        top = base + m @ [R(0.037, 0.104), 0, length]
        pole("Herb", "Leaf", base, top, 0.0028, olive, 7, 0.0015)
        for j in range(6):
            c = base + (top - base) * (0.27 + j * 0.142)
            a, b = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(0, 1, 10))
            p = np.stack(
                [
                    0.068 * b,
                    (1 - a * a) * 0.002 + a * np.sin(b * pi + 0.031) * R(0.012, 0.027),
                    0.028 * np.sin(b * pi) + 0.019 * b - 0.006 * a * a,
                ],
                2,
            )
            fabric(
                "Herb",
                p @ (m @ spin(2.4 * j)).T + c,
                "Leaf",
                V([0.207, 0.37, 0.14]) * R(0.43, 1.31),
            )
    # Round dial, no numerals.
    x, y, z = 4.291, 2.281, 1.883
    pole("Dial", "Oak", (x, y + 0.038, z), (x, y - 0.011, z), 0.145, 0.491, 56)
    pole("Dial", "Enamel", (x, y - 0.012, z), (x, y - 0.019, z), 0.132, ivory, 56)
    for i, a in enumerate(np.linspace(-2.53, 2.53, 31)):
        q = V([sin(a), 0, cos(a)])
        p = V([x, y - 0.023, z])
        pole(
            "Dial",
            "Ink",
            p + q * (0.095 if i % 5 == 0 else 0.112),
            p + q * 0.121,
            0.002,
            ink,
            6,
        )
    pole("Dial", "Enamel", p, p + [-0.101, -0.003, 0.025], 0.005, (0.686, 0.065, 0.028))
    pole("Dial", "Steel", p, p + [0, -0.019, 0], 0.014, 0.441, 12)
    x, y, z = 1.921, 2.29, 1.726
    box("Calendar", (x, y, z), (0.349, 0.019, 0.516), (0.756, 0.709, 0.586), "Cotton")
    box(
        "Calendar",
        (x, y - 0.011, z + 0.177),
        (0.343, 0.004, 0.146),
        (0.26, 0.382, 0.377),
        "Cotton",
    )
    for i in range(7):
        for j in range(5):
            # Abstract marks below reading size.
            box(
                "Calendar",
                (x + (i - 3) * 0.044, y - 0.013, z + 0.037 - 0.054 * j),
                (0.015, 0.004, 0.009),
                umber if i == 0 else grey,
                "Cotton",
                0.001,
            )
    for i in range(14):
        ring(
            "Calendar",
            "Steel",
            (x - 0.15 + i * 0.023, y - 0.004, z + 0.26),
            0.011,
            0.353,
            0.001,
            roll(pi / 2),
        )


def kitchen():
    counter()
    kettle()
    sill()
    # Wrinkled cloth hung over the end of the counter.
    a, b = np.meshgrid(np.linspace(-1, 1, 45), np.linspace(0, 1, 62))
    x = 2.193 + 0.172 * a - 0.035 * b
    y = 1.628 + 0.217 * np.maximum(0, 1 - 3 * b) + 0.016 * np.sin(a * 13 + b * 4)
    z = 0.929 + 0.01 * np.cos(a * 11 + b) - 0.53 * np.maximum(0, b - 0.33)
    fabric(
        "Towel",
        np.stack([x, y, z], 2),
        "Cotton",
        (0.747, 0.73, 0.586),
        1,
        0.002,
        ([-4, -7, 2], blue),
    )
    for y in [0.341, 1.186]:
        box(
            "Pantry",
            (4.396, y, 1.846),
            (0.477, 0.822, 1.089),
            (0.61, 0.632, 0.545),
            "White",
        )
        pole(
            "Pantry",
            "Steel",
            (4.141, y - 0.271, 1.478),
            (4.141, y - 0.271, 1.63),
            0.011,
            0.57,
            12,
        )
    box(
        "Pantry",
        (4.387, 0.723, 0.448),
        (0.492, 1.82, 0.894),
        (0.47, 0.593, 0.533),
        "White",
    )
    box("Pantry", (4.351, 0.723, 0.905), (0.611, 1.845, 0.048), 0.939, "Earth")
