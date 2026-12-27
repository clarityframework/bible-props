"""From stone barrel vaults to pointed bays and external buttressing."""

from colour import *


def tower(s, x, y, w, h, spire, base=0, bell=True):
    if base == 0:
        base = -0.465
    d = w / 2
    for along in [False, True]:
        for side in [-1, 1]:
            c, axis = (y, x + side * (d - 0.215)) if along else (x, y + side * (d - 0.215))
            span = w - 0.432 * 2 if along else w
            s.courses(
                along,
                c - span / 2,
                c + span / 2,
                axis,
                base,
                h - 3.56,
                0.43,
                "stone",
                height=0.487,
                unit=1.14,
            )
            s.bay(
                along,
                c,
                axis,
                span,
                h - 3.56,
                h,
                0.43,
                h - 3.15,
                h - 1.56,
                min(0.61, span * 0.289),
                role="belfry",
            )
    for z in [h - 0.104, h - 3.46]:
        s.block([x, y, z], [w + 0.22, w + 0.22, 0.205], "chalk", 0.036)
    if bell:
        s.spin(
            [x, y, h - 2.71],
            Z,
            [(0, 0.46), (0.05, 0.44), (0.28, 0.316), (0.64, 0.287), (0.72, 0.16), (0.85, 0.063)],
            "brass",
        )
        s.rod([x, y, h - 2.03], [x, y, h - 1.2], 0.054, "iron")
        s.beam([x - d - .24, y, h - 1.2], [x + d + .24, y, h - 1.2], 0.18)
    if spire:
        for j in range(4):
            a = V([x, y, h]) + rz(j * pi / 2) @ [d + 0.11, -d - 0.11, 0]
            b = V([x, y, h]) + rz(j * pi / 2) @ [d + 0.11, d + 0.11, 0]
            c = V([x, y, h + spire])
            s.quad(a, b, 0.013 * b + 0.987 * c, 0.013 * a + 0.987 * c, "slate")
            s.beam(a, c, 0.053, 0.053, "lead")
        s.cross(x, y, h + spire + 0.297, 0.732)
    else:
        for j in range(4):
            for u in np.linspace(-0.39, 0.39, 4):
                s.block(
                    V([x, y, h + 0.46]) + rz(j * pi / 2) @ [w * u, d - 0.21, 0],
                    [0.558, 0.558, 0.92],
                    "stone",
                )


def rose_wall(s, y, z, r, half, d, top, facing):
    s.courses(False, -half, -r, y, z - r, z + r, d)
    s.courses(False, r, half, y, z - r, z + r, d)
    for side in range(4):

        def pt(a, outer):
            a += side * pi / 2
            radius = r / max(abs(cos(a)), abs(sin(a))) if outer else r
            return (radius * cos(a), z + radius * sin(a))

        for j in range(14):
            a, b = -pi / 4 + j * pi / 28, -pi / 4 + (j + 1) * pi / 28
            s.prism(False, [pt(a, False), pt(a, True), pt(b, True), pt(b, False)], y, d, "chalk")
    for sign in (-1, 1):
        for offset, rim in ((0.02, 0.113), (0.209, 0.148), (0.407, 0.064)):
            s.ring([0, y + sign * d / 2, z], Y, r + offset, rim, "ivory", 64, 10)
    rose(s, 0, y, z, r, facing)
    s.courses(False, -half, half, y, z + r, top, d)


def buttress(s, x, y, h, sign, goth, fly=True):
    # Pier steps carry the foot of a detached curved prop into the ground.
    for z0, z1, w in [(0, 0.81, 1.46), (0.81, h * 0.593, 1.146), (h * 0.593, h, 0.88)]:
        s.courses(False, x - w / 2, x + w / 2, y, z0, z1, w * 0.73, "stone", height=0.45)
        s.block([x, y, z1], [w + 0.12, w * 0.73 + 0.12, 0.158], "chalk")
    if goth:
        s.spin(
            [x, y, h + 0.04],
            Z,
            [(0, 0.471), (0.26, 0.481), (0.35, 0.293), (1.872, 0.068), (2.16, 0.132), (2.44, 0.003)],
            "ivory",
            6,
        )
    if fly:
        points = []
        for u in np.linspace(0, 1, 18):
            points.append([x - sign * 3.89 * u, y, h - 0.91 + 3.58 * u + 1.069 * sin(u * pi)])
        for a, b in zip(points, points[1:]):
            s.beam(a, b, 0.522, 0.63, "chalk", 0.022)
            s.beam(V(a) + Z * 0.361, V(b) + Z * 0.361, 0.619, 0.123, "slate")
        s.support(s.node, 0, h, h)


def vault(s, y, half, bay, z, rise, goth):
    if goth:
        # Four triangular webs rising from the same spring. Main ribs span pier to pier.
        diag = sqrt(half**2 + (bay * 0.5) ** 2)

        def curve(u):
            return z + profile(diag, rise / diag, u * diag)

        for u in (-1, 1):
            for v in (-1, 1):
                a, b = np.meshgrid(np.linspace(0.001, 1, 21), np.linspace(0, 1, 14))
                for m, n in [(a, a * b), (a * b, a)]:
                    p = np.stack([half * m * u, y + 0.5 * bay * n * v, curve(a * b)], 2)
                    s.panel(p, "plaster")
                ts = np.linspace(0, 1, 25)
                s.line(
                    np.stack([half * ts * u, y + 0.5 * bay * ts * v, curve(ts) - 0.059], 1),
                    0.123,
                    "chalk",
                    10,
                )
                if v == -1:
                    s.line(
                        np.stack([half * ts * u, np.full_like(ts, y - 0.5 * bay), curve(ts) - 0.05], 1),
                        0.182,
                        "ashlar",
                        10,
                    )
                if u == 1:
                    s.line(
                        np.stack([np.full_like(ts, half * v), y + 0.5 * bay * ts * v, curve(ts)], 1),
                        0.116,
                        "ashlar",
                        9,
                    )
        s.oval([0, y, z + rise - 0.098], [0.248, 0.248, 0.24], "gold", n=12, b=6)
    else:
        t = np.linspace(0, pi, 41)
        x = half * np.cos(t)
        cap = z + half * np.sin(t)
        s.panel(
            [np.stack([x, np.full_like(x, y + side * bay / 2), cap], 1) for side in (-1, 1)], "plaster"
        )
        s.archway(False, 0, y - bay / 2, z, half - 0.287, 0.449, 0.295, 1.0, None, "stone", False)


def altar(s, y, hall):
    s.piece("sanctuary")
    for i in range(3):
        s.block(
            [0, y + i * 0.21, 0.08 + i * 0.16],
            [(5.4 if hall else 4.3) - i * 0.48, 3.26 - i * 0.46, 0.16],
            "chalk",
            0.016,
        )
    y += 0.43
    s.block([0, y, 0.981], [2.14, 0.871, 1.002], "ashlar")
    s.block([0, y, 1.542], [2.421, 1.12, 0.132], "ivory")
    s.block([0, y, 1.621], [2.511, 1.209, 0.033], "linen", 0.004)
    s.block([0, y - 0.593, 1.161], [1.809, 0.031, 0.953], "rouge")
    for sign in (-1, 1):
        s.block([sign * 0.745, y - 0.614, 1.154], [0.079, 0.012, 0.937], "gold")
        s.candelabrum(sign * 0.929, y - 0.053, 1.637, 0.39)
        s.candelabrum(sign * (2.862 if hall else 2.249), y - 1.187, 0, 1.51)
    s.cross(0, y - 0.629, 1.128, 0.504)
    s.spin(
        [0, y, 1.637],
        Z,
        [
            (0, 0.097),
            (0.04, 0.106),
            (0.105, 0.034),
            (0.213, 0.035),
            (0.297, 0.127),
            (0.399, 0.172),
            (0.428, 0.154),
            (0.318, 0.036),
        ],
        "gold",
    )


def nave(s, work=False):
    gothic = s.when >= 1170
    k = s.arch_ratio
    n = 4
    half = 3.86 if gothic else 3.549
    aisle = half + 3.285
    bay = 5.419 if gothic else 4.713
    L = n * bay
    lower = 4.258 if gothic else 3.457
    spring = 12.51 if gothic else 8.115
    rise = 5.773 if gothic else half
    eave = spring + rise + 0.379
    wall = 0.673 if gothic else 0.91
    arch = bay * 0.5 - (0.338 if gothic else 0.511)
    gallery = lower + arc(arch, k, 1, 0.294)[1] + 0.268
    cornice = 6.63 if gothic else 5.531
    s.earth(-0.465)
    s.block([0, L / 2, -0.291], [2 * aisle, L, 0.321], "stone")
    s.floor(-aisle, aisle, 0, L, 0, "stone", 1.034)
    for side in (-1, 1):
        for u, m, w in [(1.71, "ash", 0.176), (1.835, "ivory", 0.065)]:
            s.block([u * side, L / 2, 0.003], [w, L, 0.008], m, 0.001)
    for side in (-1, 1):
        x = half * side
        ax = aisle * side
        for j in range(n + 1):
            y = j * bay
            s.piece("compound_piers" if gothic else "drum_piers")
            if j not in (0, n):
                s.pier(x, y, 0, lower, 0.478 if gothic else 0.633, gothic)
                s.pier(x - side * 0.318, y, lower, spring - lower, 0.278 if gothic else 0.367, gothic)
            s.piece("buttresses")
            buttress(s, ax + side * 0.639, y, 8.917 if gothic else 4.74, side, gothic, gothic)
        for j in range(n):
            y = (j + 0.5) * bay
            s.piece("arcade")
            s.archway(
                True, y, x, lower, arch, 0.939, 0.294, k, gallery, mat="chalk" if gothic else "stone"
            )
            for sign in (-1, 1):
                a, b = sorted((y + sign * (arch + 0.294), y + sign * bay * 0.5))
                s.span(True, a, b, x, lower, gallery, 0.759, "stone")
            s.block([x, y, gallery], [1.015, bay, 0.185], "chalk")
            s.piece("clerestory")
            if gothic:
                s.bay(
                    True,
                    y,
                    x,
                    bay,
                    gallery,
                    eave,
                    0.673,
                    gallery + 0.549,
                    spring + 0.532,
                    1.784,
                    glass=None if work else "jewel",
                )
            else:
                s.bay(
                    True,
                    y,
                    x,
                    bay,
                    gallery,
                    eave,
                    0.881,
                    gallery + 0.403,
                    spring - 0.52,
                    0.665,
                    glass=None if work else "plain",
                )
            s.piece("aisles")
            s.bay(
                True,
                y,
                ax,
                bay,
                -0.463,
                cornice,
                wall,
                1.477 if gothic else 2.144,
                4.167 if gothic else 3.586,
                1.271 if gothic else 0.654,
                glass=None if work else ("jewel" if gothic else "plain"),
            )
            a = V([x, y - bay / 2, cornice + 0.948])
            b = V([ax + side * 0.531, y - bay / 2, cornice - 0.025])
            R = ry(side * atan2(0.973, abs(b[0] - a[0])))
            s.block(
                (a + b + bay * Y) * 0.5,
                [np.linalg.norm(a - b), bay, 0.142],
                "slate" if gothic else "tile",
                0.01,
                R,
            )
            for t in np.linspace(0.11, bay - 0.086, 6):
                s.beam(a + t * Y - 0.119 * Z, b + t * Y - 0.119 * Z, 0.128, 0.164)
    if not work:
        s.piece("vault")
        for j in range(n):
            vault(s, (j + 0.5) * bay, half, bay, spring, rise, gothic)
        s.piece("roof")
        s.roofline(
            0,
            -0.643,
            L + 0.643,
            eave,
            half + 0.594,
            3.49 if gothic else 2.141,
            "slate" if gothic else "tile",
            False,
        )
    for sign, y in [(-1, 0), (1, L)]:
        s.piece("west_front" if sign < 0 else "east_front")
        for side in (-1, 1):
            a, b = sorted([side * half, side * aisle])
            s.courses(False, a, b, y, -0.46, cornice + 0.24, 0.72, unit=0.928)
            if sign == -1 and not work:
                tower(
                    s,
                    (a + b) * 0.5,
                    y - 0.951,
                    b - a + 0.533,
                    16.921 if gothic else 11.815,
                    6.861 if gothic else 2.971,
                )
        if sign < 0:
            s.bay(False, 0, y, 2 * half, -0.462, 6.432, 0.841, 0, 3.172, 1.61, role="door")
            s.stairs_to(False, 0, -0.42, 5.49, 3)
            for j in range(3):
                w = 1.86 + j * 0.23
                s.archway(False, 0, -0.511 - 0.155 * j, 3.172, w, 0.204, 0.231, k, None, "chalk")
                for side in (-1, 1):
                    s.pier((w + 0.112) * side, -0.56 - 0.15 * j, 0, 3.172, 0.104, False)
            if gothic:
                s.courses(False, -half, half, y, 6.432, 9.6, 0.84)
                rose_wall(s, y, 12.1, 2.5, half, 0.842, eave, -1)
            else:
                for j in (-1, 0, 1):
                    s.bay(
                        False,
                        j * half * 0.6667,
                        y,
                        2 * half / 3,
                        6.432,
                        eave,
                        0.84,
                        7.111,
                        9.061,
                        0.597,
                        glass="plain",
                    )
            for side in (-1, 1):
                s.pier(side * 3.257, y - 0.512, 0, eave - 0.219, 0.394, gothic)
        else:
            if gothic:
                for j in (-1, 0, 1):
                    s.bay(
                        False,
                        j * half * 2 / 3,
                        y,
                        2 * half / 3,
                        -0.461,
                        10.181,
                        0.806,
                        3.689,
                        8.143,
                        0.963,
                        glass=None if work else ("jewel" if j else "sun"),
                    )
                rose_wall(s, y, 12.213, 2.032, half, 0.81, eave, 1)
            else:
                s.bay(False, 0, y, 2 * half, -0.46, eave, 0.881, 4.429, 7.315, 1.49, glass="plain")
    if not work:
        s.piece("chancel")
        s.block([0, L - 0.458, 2.416], [0.073, 0.238, 0.811], "oak", 0.008)
        s.cross(0, L - 0.574, 2.416, 1.194)
        inscription(s, "EGO SVM LVX MVNDI", 0, L - 0.484, 3.511, 4.367)
        altar(s, L - 3.324, True)
        for side in (-1, 1):
            for j in range(1, n):
                s.candelabrum(side * 2.895, j * bay + 0.715, 0, 1.482)
            for i in range(3):
                y = L - 7.988 - i * 1.104
                x = side * 2.435
                s.block([x, y, 0.456], [1.397, 0.328, 0.085], "oak")
                for j in (-1, 1):
                    s.block([x + j * 0.514, y, 0.208], [0.086, 0.313, 0.418], "cedar")
        s.piece("finial")
        s.cross(0, -0.196, eave + (3.981 if gothic else 2.73), 1.271, "stone")
    from countryside import meadow

    meadow(s, aisle + 1, L, -0.465)
    if not work:
        s.piece("suspended_lamp")
        for y in [bay * 1.51, bay * 2.69]:
            z = 5.79 if gothic else 4.856
            s.rod([0, y, z + 1.146], [0, y, eave - 0.096], 0.023, "iron", 6)
            s.ring([0, y, z], Z, 0.714, 0.046, "brass", 36)
            for i in range(12):
                p = V([0.714 * cos(i * pi / 6), y + 0.714 * sin(i * pi / 6), z + 0.029])
                if i % 3 == 0:
                    s.rod(p, [0, y, z + 1.18], 0.018, "iron", 6)
                s.candle(*p, 0.186, 0.031)
        for sign in (-1, 1):
            for i in range(1, n):
                x = (half - 0.617) * sign
                y = bay * i
                h = 4.964 if gothic else 4.18
                s.beam([x, y - 0.501, h], [x, y + 0.501, h], 0.053, 0.047, "brass")
                s.block([x, y, h - 0.793], [0.035, 0.722, 1.572], "rouge" if i % 2 else "blue", 0.009)
                s.block([x - 0.02 * sign, y, h - 0.797], [0.016, 0.074, 0.899], "gold", 0)
                s.block([x - 0.02 * sign, y, h - 0.689], [0.016, 0.434, 0.079], "gold", 0)
    s.camera("inside", [1.218, 0.977, 1.54], [-0.32, 14, 5.104 if gothic else 3.895], 89)
    s.camera(
        "outside", [-15.451, -29.81, 3.541], [0, 5, 11.841 if gothic else 6.744], 86 if gothic else 65
    )
    s.camera("glass", [0.334, L - 6.616, 6.365], [0, L, 6.892], 57)
    s.camera("written", [-0.311, L - 6.191, 2.56], [0, L - 0.456, 3.29], 49)
    s.camera("floor", [2.69, 3.411, 0.751], [0.168, 10.431, 0.723], 74)
    s.camera("capitals", [0.583, 4.264, 3.611], [-half, 5.437, 4.32], 51)


def parish(s):
    W = 3.265
    s.earth(-0.308)
    s.floor(-W, W, 0, 11)
    for side in [-1, 1]:
        for j in range(3):
            s.bay(
                True,
                (j + 0.5) * 11 / 3,
                side * W,
                11 / 3,
                -0.309,
                4.521,
                0.664,
                1.401,
                2.811,
                0.459,
                1,
                "plain",
                "flint",
            )
    s.bay(False, 0, 0, 2 * W, -0.308, 4.522, 0.64, 0, 2.087, 0.768, 1, None, "flint", "door")
    s.stairs_to(False, 0, -0.321, 2.21, 2)
    s.bay(False, 0, 11, 2 * W, -0.308, 4.522, 0.64, 2.052, 3.26, 0.624, 1, "plain", "flint")
    s.piece("roof")
    s.roofline(0, -0.55, 11.55, 4.527, W + 0.427, 2.744, "slate")
    for y in (1.032, 3.66, 6.33, 8.81):
        s.beam([-W, y, 4.239], [W, y, 4.239], 0.213, 0.228)
        for side in (-1, 1):
            s.beam([side * 3.02, y, 4.25], [0, y, 6.846], 0.192, 0.184)
    s.piece("bellcote")
    s.bay(False, 0, -0.271, 2.103, 6.07, 8.564, 0.491, 6.915, 7.718, 0.44, 1)
    s.spin(
        [0, -0.281, 7.023],
        Z,
        [(0, 0.299), (0.065, 0.285), (0.396, 0.19), (0.47, 0.074), (0.7, 0.065)],
        "brass",
    )
    s.roofline(0, -0.754, 0.211, 8.562, 1.317, 0.837)
    s.cross(0, -0.317, 9.786, 0.718)
    altar(s, 8.931, False)
    inscription(s, "PAX VOBIS", 0, 10.621, 4.179, 2.731)
    from countryside import meadow

    meadow(s, W, 11, -0.308)
    for side in (-1, 1):
        s.pier(side * 0.977, -0.432, 0, 2.087, 0.134)
    s.archway(False, 0, -0.417, 2.087, 0.853, 0.236, 0.23, 1)
    s.camera("outside", [-10.21, -11.751, 1.47], [0, 2.11, 4.01], 77)
    s.camera("inside", [-1.883, 0.978, 1.576], [0.71, 8.655, 2.454], 76)
