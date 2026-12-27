"""Courtyard, bins, inventory and balance of grain. A single architecture in both states."""

from river import *

BINS = [(-3.642, 2.856), (0, 2.856), (3.642, 2.856), (-4.08, -0.771), (4.08, -0.771)]


def silo(i, x, y):
    s = str(i)
    p = V([x, y, 0.0])
    c = V(MUD) * R(0.692, 0.916)
    disk("Foot" + s, p, 1.459, 0.221, "Brick", 0.888, 71)
    box(
        "Floor" + s,
        p + [0, 0, 0.212],
        (1.91, 1.91, 0.027),
        "Stucco",
        (0.681, 0.518, 0.361),
        0.004,
        wear=0,
    )
    disk(
        "Floor" + s,
        p + [0, 0, 0.212],
        1.229,
        0.012,
        "Stucco",
        (0.681, 0.518, 0.361),
        71,
    )
    # Two skins with an outlet between the jambs; hollow all the way down.
    contour = [
        (1.337, 0.187),
        (1.363, 0.26),
        (1.365, 0.919),
        (1.319, 1.672),
        (1.239, 2.059),
        (1.123, 2.318),
        (0.927, 2.589),
        (0.671, 2.792),
        (0.458, 2.914),
        (0.468, 3.047),
        (0.441, 3.087),
        (0.354, 3.087),
        (0.336, 3.033),
        (0.335, 2.818),
        (0.624, 2.649),
        (0.824, 2.456),
        (1.013, 2.166),
        (1.162, 1.812),
        (1.211, 0.919),
        (1.208, 0.203),
    ]
    theta, z = np.meshgrid(np.linspace(0.199, tau - 0.199, 95), np.arange(len(contour)))
    r = V(contour)[z, 0]
    rr = r * (1 + 0.008 * np.sin(7 * theta) + 0.005 * np.cos(17 * theta))
    heights = V(contour)[z, 1]
    P = p + np.stack([rr * np.sin(theta), -rr * np.cos(theta), heights], 2)
    hull("Dome" + s, "Stucco", P, c)
    theta, z = np.meshgrid(
        np.linspace(-0.199, 0.199, 8), np.arange(2, len(contour) - 1)
    )
    r = V(contour)[z, 0]
    rr = r * (1 + 0.008 * np.sin(7 * theta) + 0.005 * np.cos(17 * theta))
    heights = V(contour)[z, 1]
    hull(
        "Dome" + s,
        "Stucco",
        p + np.stack([rr * np.sin(theta), -rr * np.cos(theta), heights], 2),
        c,
    )
    for j in (-1, 1):
        box(
            "Frame" + s,
            p + [j * 0.278, -1.299, 0.539],
            (0.117, 0.338, 0.731),
            "Timber",
            0.642,
        )
    box("Frame" + s, p + [0, -1.287, 0.922], (0.734, 0.375, 0.136), "Timber", 0.72)
    for z, a in [(0.987, 1.362), (1.084, 1.357), (2.964, 0.465)]:
        loop(
            "Courses" + s,
            p + [0, 0, z],
            a,
            0.024,
            "Stucco",
            RED if z == 1.084 else CREAM,
            k=90,
        )
    if i in (0, 2, 3):
        for side in (-1, 1):
            pole(
                "Ladder" + s,
                "Timber",
                p + [0.601 + side * 0.284, -2.197, 0.007],
                p + [0.172 + side * 0.284, -0.413, 3.536],
                0.038,
                0.813,
            )
        for j in range(11):
            a = (j + 1) * 0.086
            q = p + [0.601 - 0.429 * a, -2.197 + 1.784 * a, 3.536 * a]
            pole(
                "Ladder" + s,
                "Timber",
                q + [-0.371, 0, 0],
                q + [0.371, 0, 0],
                0.032,
                0.777,
            )


def counter(n, p, full):
    p = V(p)
    lathe(
        n,
        "Timber",
        p,
        [
            (0.0001, 0),
            (0.121, 0),
            (0.147, 0.019),
            (0.155, 0.246),
            (0.148, 0.255),
            (0.138, 0.254),
            (0.127, 0.028),
            (0.0001, 0.022),
        ],
        0.837,
        47,
    )
    for z, r in [(0.044, 0.149), (0.211, 0.155), (0.232, 0.156)]:
        loop(n, p + [0, 0, z], r, 0.007, "Reed", 0.729)
    for j in range(18):
        a = tau * j / 18
        pole(
            n,
            "Timber",
            p + [0.145 * cos(a), 0.145 * sin(a), 0.024],
            p + [0.154 * cos(a), 0.154 * sin(a), 0.241],
            0.0037,
            0.489,
            6,
        )
    if full:
        q = p + [0, 0, 0.242]
        lathe(
            n,
            "Seed",
            q,
            [(0.135, -0.027), (0.138, 0.001), (0.085, 0.028), (0.002, 0.047)],
            MALT[1],
            36,
        )
        grains(n, q, 0.0063, 0.141, 1801, MALT, peak=0.046)


def writing():
    trestle("Desk", 1.596, -2.134, 0, 1.405, 0.791, 0.523)
    pad("Kneel", 1.472, -1.184, 0.001, 0.92, 0.876, BLUE)
    p = V([1.488, -2.102, 0.523])
    box(
        "Papyrus", p + [0, 0, 0.0013], (0.449, 0.338, 0.0022), "Stucco", PAPYRUS, 0.0008
    )
    for i in (-1, 1):
        pole(
            "Papyrus",
            "Stucco",
            p + [i * 0.214, -0.174, 0.021],
            p + [i * 0.214, 0.174, 0.021],
            0.021,
            PAPYRUS,
        )
        for a in (0.008, 0.015, 0.018):
            loop(
                "Papyrus",
                p + [i * 0.214, -0.175, 0.021],
                a,
                0.00061,
                "Reed",
                0.622,
                (0, 1, 0),
            )
    q = p + [0.427, 0.021, 0]
    box("Palette", q + [0, 0, 0.014], (0.133, 0.421, 0.028), "Timber", 0.59, 0.006)
    for i, col in enumerate([RED, DARK]):
        disk("Pigment", q + [0, 0.081 + 0.079 * i, 0.027], 0.033, 0.006, "Stucco", col)
        loop(
            "Palette", q + [0, 0.081 + 0.079 * i, 0.029], 0.036, 0.005, "Timber", 0.827
        )
    for i in range(4):
        x = i * 0.019 - 0.023
        pole(
            "Reeds",
            "Reed",
            q + [x, -0.198, 0.034],
            q + [x + 0.021, 0.012, 0.033],
            0.0051,
            0.947,
            7,
            0.002,
        )
    for i in range(3):
        pole(
            "Scroll",
            "Reed",
            p + [-0.421, -0.083 + 0.06 * i, 0.029],
            p + [-0.292, 0.132 + 0.06 * i, 0.029],
            0.029,
            CREAM,
        )
    bundle("Purse", [1.418, -2.378, 0.523])
    vase("WaterPot", [2.151, -1.948, 0.523], 0.253)


def yard(full):
    earth()
    wall("YardBack", -6.633, 6.633, 5.584, 2.437, bare=True)
    for x in (-6.499, 6.499):
        wall("Yard", -6.124, 5.741, x, 2.453, side=True, bare=True)
    for x, y, h in [
        (-5.986, 6.361, 5.11),
        (5.941, 6.883, 4.811),
        (7.943, 3.212, 5.772),
        (-7.428, 1.339, 4.881),
        (-2.679, 9.642, 3.937),
    ]:
        palm("Palms", x, y, h)
    for i, p in enumerate(BINS):
        silo(i, *p)
    writing()
    # Struck measure and spare plank for levelling it.
    trestle("Bench", -0.598, -2.39, 0, 1.832, 0.863, 0.691)
    box("Strike", (-1.01, -2.618, 0.707), (0.658, 0.049, 0.032), b=0.003, a=0.167)
    counter("Measure", [-0.501, -2.367, 0.691], full)
    counter("SmallBin", [-1.114, -2.241, 0.691], full)
    for i, (x, y) in enumerate(BINS):
        p = V([x, y, 0.0])
        if full:
            for j in range(4):
                box(
                    "Shutter" + str(i),
                    p + [0, -1.347, 0.299 + j * 0.159],
                    (0.454, 0.084, 0.158),
                    "Timber",
                    0.666,
                    0.004,
                    wear=0.017,
                )
            box(
                "Shutter" + str(i),
                p + [0, -1.432, 0.528],
                (0.731, 0.089, 0.093),
                "Timber",
                0.617,
            )
            depth = 0.061 if i in (0, 2, 3) else 0.0
            q = p + [0, 0, 2.996 - depth]
            lathe(
                "Wheat" + str(i),
                "Seed",
                p,
                [
                    (1.226, 0.223),
                    (1.226, 1.547),
                    (0.315, 2.92 - depth),
                    (0.335, 2.996 - depth),
                    (0.272, 3.028 - depth),
                    (0.166, 3.069 - depth),
                    (0.001, 3.098 - depth),
                ],
                MALT[0],
                56,
            )
            grains(
                "Wheat" + str(i),
                q,
                0.0072,
                0.332,
                5719 if i == 1 else 518,
                MALT,
                peak=0.106,
            )
        if full and i in (0, 2, 3):
            lid("Lid" + str(i), p + [0, 0, 3.087])
        else:
            lid("Lid" + str(i), p + [-0.786, -1.747, 0])
    piles = [
        (-1.612, -1.434),
        (-0.94, -1.477),
        (-0.298, -1.37),
        (0.437, -1.373),
        (-1.272, -0.754),
        (-0.594, -0.668),
        (0.048, -0.719),
        (0.716, -0.488),
        (-1.257, -0.042),
        (-0.622, 0.062),
        (1.429, 0.082),
        (1.927, 0.753),
        (-1.811, -2.234),
        (-1.891, -2.798),
        (-2.113, -1.468),
        (2.596, -1.291),
    ]
    for i, p in enumerate(piles):
        if full:
            sack("Stock" + str(i), [*p, 0], tied=i not in (0, 2, 4, 8, 13, 14))
        elif i in [0, 11]:
            sack("Left" + str(i), [*p, 0], fill="empty")
    for j in range(3):
        grains(
            "Dust" + str(j),
            [-0.83 - 0.293 * j, -3.198, 0.002],
            0.0058,
            0.446,
            793 if full else 18,
            MALT,
            peak=0.002,
        )
