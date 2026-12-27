"""Fittings for the bedside."""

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
                    pole("Rail", "White", (0, y1, 0), (0, y1, 0.36), 0.011, lightblue, 7)
    gbox("Cradle", (0, 0.955, 0.52), (1.143, 2.233, 0.104), 0.863, "White")
    rounded("Mattress", "Cotton", (0, 0.953, 0.631), (1.091, 2.223, 0.157), ivory, ex=0.17)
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
        pole("Connector", "Steel", (x, 2.59, 1.349), (x, 2.536, 1.349), 0.044, brass, 15)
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
