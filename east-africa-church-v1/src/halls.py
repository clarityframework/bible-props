"""Basilicas, a colonnaded shrine and two desert enclosures."""

from setting import *


def altar(s, p):
    x, y, z = p
    for a in [-1, 1]:
        for b in [-1, 1]:
            s.bar(
                "Small table",
                [x + 0.612 * a, y + 0.35 * b, z],
                [x + 0.612 * a, y + 0.35 * b, z + 0.92],
                0.081,
                MILK,
                CUT,
                10,
            )
    s.brick("Slab", [x, y, z + 0.96], [1.61, 1.04, 0.11], marble, CUT)
    s.flame([x - 0.59, y, z + 1.02], 0)


def carved_door(s, x, y, w, h, c):
    for j in [-1, 1]:
        for i in range(3):
            s.brick(
                "Portal",
                [x + j * (w / 2 + 0.057 + 0.127 * i), y - 0.018 * i, h / 2],
                [0.109, 0.127, h + 0.21],
                c * (1.0 - i * 0.141),
                CUT,
            )
    for i in range(3):
        s.brick(
            "Lintel trim",
            [x, y - 0.035, h + 0.09 + 0.129 * i],
            [w + 0.74 + i * 0.153, 0.186, 0.123],
            c * (1 - 0.123 * i),
            CUT,
        )
    for j in [-1, 1]:
        s.bar(
            "Roundel",
            [x + j * 0.536, y - 0.128, h + 0.246],
            [x + j * 0.536, y - 0.179, h + 0.246],
            0.162,
            c * 0.873,
            CUT,
            24,
        )
    if s.key == "field":
        return
    s.brick("Stone sign", [x, y - 0.169, h + 0.221], [0.242, 0.065, 0.066], c)
    if s.key == "field":
        return
    s.brick("Stone sign", [x, y - 0.177, h + 0.221], [0.063, 0.065, 0.266], c)


def basilica(s):
    c = V([0.857, 0.726, 0.539])
    s.hue = c
    s.base("Plan", 18, 32)
    # Three broad bays on only two freestanding piers per side.
    for side in [-1, 1]:
        x = side * 8.64
        s.wall(
            "Aisle",
            -12,
            16,
            x,
            0,
            7.28,
            0.72,
            c,
            [(-6.0, 1.56, 0, 2.74), (7.61, 1.56, 0, 2.74)],
            True,
            0.61,
        )
        s.brick("Aisle roof", [side * 6.72, 2, 7.25], [4.83, 28.25, 0.23], roof, CLAY)
        for j in range(3):
            y = -11.58 + 4.55 + 9.1 * j
            s.archway([side * 4.51, y, 3.71], 3.91, 0.59, 0.98, c, True)
        for y in lin(-11.58, 15.72, 3):
            s.brick("Pier", [side * 4.51, y, 1.953], [1.14, 1.275, 3.906], c, CUT)
            for z, d in [(0.164, 0.361), (3.59, 0.27)]:
                s.brick("Pier cap", [side * 4.51, y, z], [1.58, 1.59, d], c, CUT)
        s.wall(
            "Upper light",
            -11.95,
            15.94,
            side * 4.51,
            8.122,
            3.06,
            0.72,
            c,
            [(y, 0.924, 0.59, 2.38) for y in lin(-10, 14, 9)],
            True,
            0.51,
        )
        for j in range(3):
            y = -7.03 + 9.1 * j
            t, v = np.meshgrid(lin(0, pi, 42), [0.0, 1.0])
            s.grid(
                "Arch infill",
                CUT,
                xyz(side * 4.51, y + 4.47 * cos(t), 3.71 + 4.47 * sin(t) * (1 - v) + 4.48 * v),
                t * 4.47,
                v * 3,
                c * 0.86,
            )
        # West stair towers, open upper gallery, deep central arch.
        cx = side * 6.165
        for y in [-15.71, -12.08]:
            s.wall(
                "Tower",
                cx - 2.83,
                cx + 2.83,
                y,
                0,
                13.772,
                0.58,
                c,
                [(cx, 1.443, 7.62, 10.31)],
                False,
                0.601,
            )
        for x in [cx - 2.56, cx + 2.56]:
            s.wall(
                "Tower", -15.474, -12.34, x, 0, 13.773, 0.54, c, [(-13.92, 0.918, 7.91, 10.11)], True, 0.62
            )
        for z in [0.175, 5.554, 7.365, 11.51, 13.612]:
            s.brick("Tower moulding", [cx, -13.89, z], [5.92, 4.539, 0.24], c, CUT)
        for y in [-15.99, -11.86]:
            s.archway([cx, y, 10.318], 0.773, 0.188, 0.248, c)
            s.column([cx, y, 7.62], 2.692, 0.122, c)
        for j in [-1, 1]:
            s.brick("Stringcourse", [cx + 1.007 * j, -16.084, 8.993], [0.184, 0.126, 2.735], c, CUT)
        truss(s, cx, -13.902, 13.838, 5.772, 4.263, 1.304)
    truss(s, 0, 2.02, 11.19, 9.95, 28.03, 2.54)
    s.wall("Narthex", -4.15, 4.15, -11.648, 0, 11.19, 0.581, c, [opening(0, 2.468, 3.97)], course=0.574)
    carved_door(s, 0, -11.987, 2.45, 3.97, marble)
    s.archway([0, -15.65, 5.487], 3.39, 0.551, 0.729, c)
    s.archway([0, -16.013, 5.487], 3.96, 0.17, 0.194, marble)
    s.wall("Choir wall", -8.96, 8.96, 15.651, 0, 11.154, 0.674, c, [opening(0, 7.246, 8.97)], course=0.537)
    apse(s, 0, 15.906, 0, 3.708, 5.72, c)
    u, v = np.meshgrid(lin(0, pi, 45), [0, 1])
    s.grid(
        "Choir infill",
        CUT,
        xyz(3.71 * cos(u), np.full_like(v, 15.327), 5.718 + 3.71 * sin(u) * (1 - v) + 4 * v),
        3.71 * u,
        4 * v,
        c * 0.866,
    )
    for j in range(7):
        a = (0.5 + j) * pi / 7
        s.column([3.995 * cos(a), 15.88 + 3.995 * sin(a), 0], 5.72, 0.204, c)
    altar(s, [0, 15.115, 0])
    for j in [-1, 1]:
        for y in [-9.0, -1.9, 6.2, 13.0]:
            s.flame([3.43 * j, y, 0], 1.43)
    s.people = [-1.71, -17.32, -0.006]
    s.stands = [[1, -18, 0], [1.6, -7, 90], [-1.62, 9, 90]]
    s.cams = [
        ([25, -51, 8.9], [0, -4, 6.07], 34, 2),
        ([0.581, -10.04, 2.17], [0, 9, 4.56], 22, 3),
        ([-44, -72, 25], [0, 0, 5.91], 43, 0),
        ([4, -24, 4.65], [0, -14.8, 5.86], 30, 2),
    ]


def column(s):
    s.base("Stone footing", 3.74, 3.74)
    s.column([0, 0, 0], 17.64, 0.802, marble)
    s.brick("Platform", [0, 0, 17.82], [2.284, 2.284, 0.36], stone, CUT)
    for i in [-1, 1]:
        for j in [-1, 1]:
            s.bar("Low rail", [i, j, 18], [i, j, 18.68], 0.046, cedar, WOOD)
        s.bar("Low rail", [-1, i, 18.67], [1, i, 18.67], 0.047, cedar, WOOD)
        s.bar("Low rail", [i, -1, 18.67], [i, 1, 18.67], 0.047, cedar, WOOD)
    # An early cell, before the later four-armed church.
    for x in [-2.19, 2.19]:
        s.wall("Cell", -12.2, -7.51, x, 0, 2.942, 0.369, stone, side=True)
    s.wall("Cell", -2.38, 2.38, -12.22, 0, 2.94, 0.41, stone)
    s.wall("Cell", -2.38, 2.38, -7.571, 0, 2.94, 0.41, stone, [opening(0, 1.45, 2.24)])
    s.base("Cell floor", 4.76, 5.212, 0, 0, -9.904)
    s.brick("Roof", [0, -9.95, 3.064], [5.121, 5.377, 0.254], cedar, WOOD)
    for j in range(21):
        a = (j + 0.5) * pi / 10.5
        if sin(a) < -0.912:
            continue
        s.brick(
            "Enclosure",
            [8.87 * cos(a), 8.87 * sin(a), 0.618],
            [2.68, 0.454, 1.24],
            stone * 0.771,
            CUT,
            a + pi / 2,
        )
    s.flame([0.664, -9.04, 0])
    s.people = [2.814, -1.249, -0.006]
    s.stands = [[1, -10, 90], [2.86, 1, 180], [0, 4, -90]]
    s.cams = [
        ([15, -38, 9], [0, 0, 9.13], 31, 0),
        ([-0.27, -11.5, 1.44], [0.19, -7.4, 1.31], 24, 3),
        ([-52, 44, 17], [0, 0, 8.55], 43, 2),
        ([2.612, -6, 19.71], [0, 0, 18.715], 50, 2),
    ]


def sanctuary(s, y, r, c):
    # Three curved conches. Two stacked orders of niches on each curve.
    for t in [-pi * 0.5, 0, pi * 0.5]:
        direction = V([sin(t), cos(t), 0])
        centre = V([0, y, 0]) + direction * (r - 0.163)
        for j in range(9):
            a = t + pi * ((j + 0.5) / 9 - 0.5)
            d = V([sin(a), cos(a), 0])
            u = V([cos(a), -sin(a), 0])
            p = centre + d * r
            s.brick("Conch", p + Z * 3.85, [r * pi / 9 + 0.112, 0.38, 7.71], c, CUT, -a)
            for h in [1.183, 3.935]:
                b = p - d * 0.23 + h * Z
                pigment = [TEAL, red, POT, TEAL][(j + int(h)) % 4]
                w = 0.74 * r * pi / 9
                s.brick("Painted niche", b + Z * 0.948, [w, 0.051, 1.906], pigment, CUT, -a)
                for m in [-1, 1]:
                    s.bar(
                        "Slender shaft",
                        b + u * w * 0.47 * m - d * 0.091,
                        b + u * w * 0.47 * m - d * 0.091 + Z * 1.81,
                        0.059,
                        MILK,
                        FLAT,
                        10,
                    )
                    s.bar(
                        "Broken pediment",
                        b + u * w * 0.515 * m + Z * 1.82,
                        b + u * w * 0.092 * m + Z * 2.184,
                        0.051,
                        ochre,
                    )
                for size, col in [(0.256, ochre), (0.213, MILK), (0.164, POT)]:
                    s.bar(
                        "Painted circles",
                        b + Z * 1.24 - d * (0.035 - size * 0.04),
                        b + Z * 1.24 - d * (0.187 - size * 0.24),
                        size,
                        col,
                        FLAT,
                        20,
                    )
                s.brick("Lower stripe", b + 0.221 * Z - 0.068 * d, [w, 0.058, 0.093], ochre, FLAT, -a)
        a, v = np.meshgrid(lin(t - pi * 0.5, t + pi * 0.5, 29), lin(0, pi * 0.499, 12))
        s.grid(
            "Dome",
            CUT,
            centre + xyz(r * sin(a) * cos(v), r * cos(a) * cos(v), 7.71 + 0.88 * r * sin(v)),
            r * a,
            r * v,
            c,
        )
    for i in [-1, 1]:
        s.flame([i * 1.14, y - 0.367, 0], 1.41)
    altar(s, [0, y, 0])


def desert(s):
    white = s.key == "white"
    n = 52.4256 if white else 28.0
    width = 23.1648 if white else 20.0
    w, d, c = (36.0, 75.0, MILK) if white else (23.0, 44.0, BRICK)
    depth = 1.02
    s.base("Plan", w, d)
    y0 = -d / 2 + (0.49 * (d - n - 15) if white else 1.396)
    y1 = y0 + n
    for y in [-d / 2 + 0.51, d / 2 - 0.51]:
        s.wall(
            "Enclosure",
            -w / 2,
            w / 2,
            y,
            0,
            10.57,
            depth,
            c,
            [opening(0, 2.174, 3.759)] if y < 0 else [],
            course=0.72,
        )
        for h, e in [(9.472, 0.314), (9.71, 0.44), (10.21, 0.72), (10.61, 1.052)]:
            s.brick("Cavetto", [0, y, h], [w + e, depth + e, 0.36], c * 0.974, CUT)
    carved_door(s, 0, -d / 2 - 0.149, 2.174, 3.76, MILK)
    for side in [-1, 1]:
        x = (w - depth) / 2 * side
        holes = [
            (float(y), 0.873, 5.677, 8.482) for y in lin(-d / 2 + 3.55, d / 2 - 3.55, 17 if white else 11)
        ]
        holes[len(holes) // 2] = opening(0, 1.94, 3.612)
        s.wall(
            "Flank",
            -d / 2 + depth,
            d / 2 - depth,
            x,
            0,
            10.49,
            depth,
            c,
            holes,
            True,
            0.874 if white else 0.636,
        )
        for h, e in [(9.532, 0.353), (9.78, 0.452), (10.21, 0.717), (10.61, 1.052)]:
            s.brick("Cavetto", [x, 0, h], [depth + e, d, 0.37], c, CUT)
        for m in [-1, 1]:
            s.brick(
                "Battered base",
                [x, m * (d + 2.04) * 0.25, 1.122],
                [depth + 0.49, d * 0.5 - 1.02, 2.245],
                c * 0.82,
                CUT,
            )
        jn = 12 if white else 7
        for y in lin(y0 + 0.48, y1 - 0.48, jn):
            s.column([width * 0.25 * side, y, 0], 6.38, 0.367, marble if white else V([0.568, 0.424, 0.31]))
        s.brick("Trabeation", [width * 0.25 * side, (y0 + y1) / 2, 6.71], [0.913, n, 0.71], cedar, WOOD)
        s.brick(
            "Gallery roof",
            [side * (width / 4 + w / 2) * 0.5, 0, 10.091],
            [w / 2 - width / 4, d - 0.61, 0.462],
            cedar,
            WOOD,
        )
        s.wall(
            "Clerestory",
            y0,
            y1,
            side * width * 0.251,
            7.052,
            5.71,
            0.56,
            c,
            [(p, 1.282, 1.588, 4.247) for p in lin(y0 + 2, y1 - 2, jn - 1)],
            True,
            0.64,
            False,
        )
    s.brick("Central cover", [0, 0.015, 12.87], [width * 0.53, d - 0.63, 0.346], cedar, WOOD)
    for j in [-1, 1]:
        s.brick("End roof", [0, j * (d / 2 - 0.735), 11.48], [width * 0.531, 0.543, 2.61], c, CUT)
        for k in [-1, 1]:
            s.flame([k * 2.52, j * n * 0.14, 0])
            s.flame([k * (width * 0.25 - 0.82), j * n * 0.349, 0])
    for y in lin(-d / 2 + 1.0, d / 2 - 1.0, 17):
        s.brick("Timber tie", [0, y, 12.623], [width * 0.51, 0.216, 0.236], cedar, WOOD)
    # Two thin side boundaries of the original nave and aisle footprint.
    for i in [-1, 1]:
        s.brick(
            "Aisle limits", [i * (width / 2 - 0.047), (y0 + y1) / 2, 0.013], [0.094, n, 0.026], POT, CUT
        )
    sanctuary(s, y1 + 5.997, 3.31, MILK if white else EARTH)
    s.palms([[-w * 0.6 - 3, -d * 0.57, 0], [w * 0.5 + 4, -0.3 * d, 0], [-w * 0.67, d * 0.251, 0]])
    s.people = [-2.38, -d * 0.5 - 2.674, -0.006]
    s.stands = [[1.34, -d / 2 - 3.41, 90], [-0.42, y0 + 3, 90], [1.32, y1 - 3.145, 90]]
    s.cams = [
        ([w * 1.06, -d * 0.5 - w * 1.27, 7.551], [0, -d * 0.37, 5.3], 32, 2),
        ([0.65, y1 - 5.5, 2.21], [0, y1 + 6, 3.35], 27, 3),
        ([-w * 2.88, -d * 1.49, 46], [0, 0, 4.14], 36, 0),
        ([0.25, y1 + 6.09, 3.151], [0.21, y1 + 11.15, 3.595], 32, 3),
    ]
    if white:
        s.cams[1] = ([1.64, y0 + 3.45, 1.654], [0, y0 + 20, 4.298], 22, 3)
        s.cams[3] = ([0.457, y0 + 1.52, 2.015], [width * 0.25, y0 + 9, 4.279], 35, 3)
