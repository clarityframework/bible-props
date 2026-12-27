"""Courtyard rooms, long halls and civic works. Z is height. The street is at -Y."""

from math import ceil, cos, pi, sin

import numpy as np

from mesh import X, Z, rx, ry, rz
from stone import Site

PLACES = (
    "jerusalem",
    "galilee",
    "bethlehem",
    "egypt",
    "rome",
    "babylon",
    "persia",
    "byzantium",
)
KINDS = (
    "house",
    "insula",
    "synagogue",
    "palace",
    "temple",
    "church",
    "cloister",
    "prison",
    "market",
    "inn",
    "fold",
    "wall",
    "gate",
    "tower",
    "aqueduct",
    "well",
    "cistern",
    "steps",
)


def setting(s, where, when):
    s.where = where
    s.when = when
    s.thick, s.wallmat, s.stone_size = {
        "jerusalem": (0.56, "stone", 0.69),
        "galilee": (0.54, "basalt", 0.52),
        "bethlehem": (0.55, "stone", 0.58),
        "egypt": (0.4064, "mud", 0.42),
        "rome": (0.49, "clay" if when > 0 else "stone", 0.51),
        "babylon": (0.66, "clay", 0.33),
        "persia": (0.62, "sandy", 0.69),
        "byzantium": (0.61, "stone", 0.68),
    }[where]
    if s.rich > 0.62 or where in ("rome", "egypt", "byzantium"):
        s.finish = "lime" if s.rich > 0.48 else "chalk"
    if where == "babylon" and s.rich > 0.65:
        s.finish = "indigo"
    if when < 0:
        s.stone_size *= 0.912
    if when >= 400:
        s.stone_size *= 0.871


def opening(x, width=1.08, head=2.04):
    return (x, width, 0, head)


def vent(x, high=1.46, upper=False):
    # A street vent occupies half the width and height of the upper window.
    w = 0.762 if upper else 0.381
    return x, w, high, high + 1.6 * w


def shutter(s, x, y, w, h, z, side=1):
    # Open leaf against the outside of the reveal.
    if s.lod == 2:
        return
    s.node = "Shutter"
    for i in range(5):
        s.block(
            [x + side * w * (0.523 + (i + 0.5) / 5), y, z + h * 0.5],
            [w * 0.196, 0.049, h - 0.035],
            "pine",
            0.006,
        )
    for q in (0.18, 0.83):
        s.block(
            [x + side * 1.02 * w, y - 0.042, z + q * h],
            [w * 0.94, 0.041, 0.087],
            "cedar",
            0.006,
        )
        if s.lod == 0:
            for dx in (0.65, 1.32):
                s.rod(
                    [x + side * w * dx, y - 0.058, z + q * h],
                    [x + side * w * dx, y - 0.077, z + q * h],
                    0.013,
                    "iron",
                )


def stair(s, x, y, z, width, count, rise, going):
    s.node = "Stairs"
    for j in range(count):
        top = rise * (j + 1)
        if z > 0.01:
            s.block(
                [x, y + (j + 0.5) * going, z + top - 0.122],
                [width, going, 0.244],
                "pine",
                0.009,
            )
        else:
            s.block(
                [x, y + (j + 0.5) * going, z + top / 2],
                [width, going, top],
                "stone",
                0.021,
            )
    if z > 0.01:
        for dx in (-0.385, 0.385):
            s.block(
                [x + dx, y + going * count / 2, z + rise * count / 2 - 0.208],
                [0.135, np.hypot(rise, going) * count, 0.19],
                "cedar",
                0.013,
                rx(np.arctan2(rise, going)),
            )
    s.walks.append(("stairs", x, y, z, count, rise, going, width))


def parapet(s, x0, x1, y, z, depth=0.32, h=0.33, along=False):
    s.node = "Coping"
    s.span(along, x0, x1, y, z, z + h, depth, s.finish or s.wallmat)
    if s.lod == 2:
        return
    n = max(1, round((x1 - x0) / 0.86))
    u = np.linspace(x0, x1, n + 1)
    for a, b in zip(u, u[1:]):
        s.span(
            along, a + 0.004, b - 0.004, y, z + h, z + h + 0.083, depth + 0.067, "chalk"
        )


def frieze(s, a, b, y, z, paint="red", along=False):
    if s.lod == 2:
        return
    s.span(along, a, b, y, z, z + 0.192, 0.042, paint)
    s.span(along, a, b, y, z + 0.205, z + 0.246, 0.06, "cream", 0.008)
    for x in np.arange(a + 0.17, b - 0.09, 0.315):
        p = [y, x, z + 0.093] if along else [x, y, z + 0.093]
        s.box(
            p,
            [0.074, 0.077, 0.077],
            "gold" if paint == "indigo" else "chalk",
            rx(pi * 0.25) if along else ry(pi * 0.25),
        )


def arcade(
    s,
    a,
    b,
    y,
    h,
    n,
    along=False,
    style="plain",
    arches=False,
    material="chalk",
    z=0,
    r=0.182,
):
    step = (b - a) / n

    def at(x):
        return (y, x) if along else (x, y)

    for u in np.linspace(a, b, n + 1):
        s.column(*at(u), z, h, r, material, style)
    if arches:
        for i in range(n):
            s.arch(
                *at(a + (i + 0.5) * step),
                z + h,
                step * 0.5 - r,
                r,
                0.408,
                material,
                13,
                along,
            )
        h += step * 0.5
    s.node = "Entablature"
    for j in range(n):
        left = a + j * step - (r if j == 0 else 0)
        right = a + (j + 1) * step + (r if j + 1 == n else 0)
        s.span(
            along,
            left,
            right,
            y,
            z + h,
            z + h + 0.24,
            2 * r + 0.065,
            material if material != "pine" else "cedar",
        )
    s.span(
        along,
        a - 1.26 * r,
        b + 1.26 * r,
        y,
        z + h + 0.24,
        z + h + 0.34,
        2 * r + 0.208,
        material,
    )
    return h + 0.34


def cave(s, x, y, z, w):
    s.node = "Grotto"
    a, t = np.meshgrid(np.linspace(-0.119, pi + 0.119, 39), np.linspace(0, 1, 22))
    radius = (
        w * 0.5
        + 0.074 * np.sin(9 * a + 11 * t)
        + 0.113 * np.cos(4 * a - 12 * t)
        + 0.042 * np.sin(19 * a - 13 * t)
    )
    p = np.stack(
        [
            x + radius * np.cos(a),
            y + 4.69 * t,
            z + 1.08 + 2.21 * np.sin(a) + 0.094 * np.sin(7 * t + 6 * a),
        ],
        -1,
    )
    p[:, 0, 2] = p[:, -1, 2] = z - 0.076
    s.panel(p, "sandy")
    s.block([x, y + 4.555, z + 1.646], [w + 0.65, 0.27, 3.65], "stone", 0.089)
    s.floor(x - w * 0.5, x + w * 0.5, y, y + 4.46, z, "soil")
    if s.lod != 2:
        for i in range(26):
            angle = s.rng.uniform(0.024, pi - 0.024)
            dx = cos(angle) * (w * 0.5 + 0.74)
            s.oval(
                [x + dx, y + 0.15 + sin(angle) * 4.48, z + 1.21],
                [0.78, 0.697, 1.3 + 1.69 * sin(angle)],
                "stone",
                n=12,
                b=8,
                power=0.61,
            )
        s.oval(
            [x, y + 2.63, z + 3.745],
            [w * 0.73, 2.39, 0.69],
            "sandy",
            n=19,
            b=9,
            power=0.64,
        )


def house(s, rooms, mode):
    # The court is a circulation space. Doors lead directly into rooms.
    rng = s.rng
    d = s.thick
    apartment = mode == "insula"
    inn = mode == "inn"
    floors = min(rooms, 3 if apartment else (2 if inn else 1))
    rear = ceil(rooms / floors)
    span = rng.uniform(3.27, 3.95) + 0.68 * s.rich
    w = max(4.53, span * rear + d)
    l = rng.uniform(3.64, 4.33) + 0.78 * s.rich
    front = -(
        7.465
        if inn
        else 5.83
        if floors > 1
        else rng.uniform(3.03, 3.81) + s.rich * 1.65
    )
    half = w / 2
    h = 2.72 + s.rich * 0.52 + rng.uniform(-0.145, 0.12)
    centers = np.linspace(-half + d * 0.5, half - d * 0.5, rear + 1)
    cells = (centers[:-1] + centers[1:]) / 2
    rock = mode == "house" and s.where == "bethlehem"
    outer = mode != "insula"
    court = 0 if not outer else rng.uniform(-0.25, 0.25)
    entry = 1.24 + 0.47 * s.rich
    s.view = (0.82 * w, -max(13.0, 1.36 * w) - 3.8, 4.15 + floors * 1.13)
    s.centre = (0, (l + front) * 0.5, floors * h * 0.4)
    s.inside = (cells[0] - 0.43, l - 0.84, 1.57)
    s.target = (cells[0] + 0.18, -1.82, 1.28)
    s.bound = (-half, half, front - 0.3, l + 0.22 + (5.3 if rock else 0))
    s.floor(
        -half,
        half,
        front - 0.35,
        l + d / 2,
        0,
        "chalk" if s.rich > 0.42 or inn else "soil",
    )
    if outer:
        ch = 2.32 + 0.43 * s.rich
        extra = (
            ()
            if w < 6.1 or s.where == "babylon"
            else (vent(-0.358 * w, 1.36), vent(0.364 * w, 1.39))
        )
        s.wall(-half, half, front, 0, ch, [opening(court, entry, 2.018), *extra])
        s.walks.append(("court", court, front, front + 1.36, entry))
        shutter(s, court, front - d * 0.5 - 0.041, entry * 0.72, 2.0, 0)
        for sign in (-1, 1):
            s.wall(
                front + d / 2, -d / 2, sign * (half - d / 2), 0, ch - 0.3, along=True
            )
            parapet(
                s, front + d / 2, -d / 2, sign * (half - d / 2), ch - 0.3, d, 0.14, True
            )
        parapet(s, -half, half, front, ch, d, 0.18)
        if s.rich > 0.62 and not inn and w > 5.3:
            cy = front + 0.58 * (abs(front) - d)
            top = arcade(
                s,
                -half + d + 0.41,
                half - d - 0.41,
                cy,
                2.31,
                max(2, 2 * rear - 1),
                material="marble" if s.where == "rome" else "chalk",
                style="ionic",
                r=0.151,
            )
            s.roof(
                -half + d,
                half - d,
                cy,
                -0.15,
                top,
                mat="tile" if s.where == "rome" else "lime",
            )
            if s.where == "rome":
                s.node = "Catchment"
                s.block([0, front * 0.69, 0.027], [1.58, 0.797, 0.054], "marble", 0.013)
                s.block([0, front * 0.69, 0.062], [1.42, 0.656, 0.016], "aqua", 0.003)
    level = 0.0
    for floor in range(floors):
        count = rooms // floors + int(floor < rooms % floors)
        centers = np.linspace(-half + d * 0.5, half - d * 0.5, count + 1)
        cells = (centers[:-1] + centers[1:]) / 2
        doors = []
        windows = []
        for i, c in enumerate(cells):
            if i < count or not floor:
                doors.append(opening(c, 1.075 + 0.196 * s.rich))
            else:
                doors.append(vent(c, 1.0, True))
            if i == 0 and rock:
                windows.append(opening(c, 1.44, 2.19))
            elif s.where != "babylon":
                windows.append(vent(c, 1.04 if floor else 1.431, floor > 0))
            s.places.append(
                (
                    "bed" if mode != "inn" else "mat",
                    c + 0.671,
                    l - 1.57,
                    level,
                    0.763,
                    1.86,
                    0,
                )
            )
            s.places.append(("lamp", c - 0.81, 1.3, level, 0.26, 0.26, 0))
        s.wall(-half, half, 0, level, h, doors)
        s.wall(-half, half, l, level, h, windows)
        for i, x in enumerate(centers):
            s.wall(
                d * 0.5,
                l - d * 0.5,
                x,
                level,
                h,
                [vent(l * 0.56, 1.51)]
                if (i == 0 or i == count) and s.where != "babylon"
                else (),
                True,
            )
        if s.lod != 2:
            for c, wd, b, top in doors:
                if b == 0:
                    shutter(s, c, -d / 2 - 0.03, wd * 0.91, top, level)
        if floor == 0 and rock:
            cave(s, cells[0], l + d / 2, 0, min(span - 0.32, 3.69))
            s.inside = (cells[0] - 0.575, l + 2.741, 1.48)
            s.target = (cells[0] + 0.111, l - 2, 1.24)
        if floor + 1 == floors:
            top = s.roof(
                -half,
                half,
                -0.22,
                l + 0.22,
                level + h,
                mat="tile" if s.where == "rome" else "chalk",
            )
            parapet(s, -half, half, l, top - 0.017, 0.33, 0.26)
            for x in (-half + 0.133, half - 0.133):
                if s.lod != 2:
                    s.node = "Gutter"
                    slope = 0.024 * (l + 0.44)
                    s.block(
                        [x, l * 0.5, top + 0.112 - slope * 0.5],
                        [0.26, l + 0.27, 0.258],
                        s.finish or s.wallmat,
                        0.018,
                        rx(0.024),
                    )
        else:
            nz = s.roof(-half, half, -0.24, l + 0.24, level + h, 0, mat="chalk")
            s.node = "Gallery"
            # An exterior stair rises to the landing from the court.
            left = -half + d + 0.62 if floor == 0 else half - d - 0.62
            going = 0.254
            steps = ceil((nz - level) / 0.197)
            stair(
                s,
                left,
                -1.47 - going * steps,
                level,
                1.02,
                steps,
                (nz - level) / steps,
                going,
            )
            if floor > 0:
                length = going * steps
                s.block(
                    [left, -1.47 - length - 0.638, level - 0.087],
                    [1.34, 1.33, 0.174],
                    "cedar",
                )
                s.block(
                    [0, -1.47 - length - 0.63, level - 0.09],
                    [2 * abs(left), 1.167, 0.18],
                    "cedar",
                )
                for x in [-left, 0, left]:
                    for y in [-1.47 - length - 0.92, -1.47 - length * 0.5]:
                        if x >= 0 or y < -1.47 - length:
                            s.column(x, y, 0, level - 0.174, 0.14, "cedar", "wood")
                for dx in (-0.421, 0.421):
                    s.block(
                        [left + dx, -1.47 - length * 0.5, level - 0.089],
                        [0.143, length, 0.178],
                        "cedar",
                    )
                s.block(
                    [0, -1.47 - length / 2, level - 0.092],
                    [1.04, length, 0.184],
                    "cedar",
                )
            s.block([0, -0.858, nz - 0.109], [w - 0.033, 1.22, 0.218], "cedar")
            for x in np.linspace(-half + 0.061, half - 0.061, 9):
                if abs(x - left) > 0.58:
                    s.block([x, -1.399, nz + 0.386], [0.053, 0.053, 0.772], "oak")
            for x1, x2 in [(-half, left - 0.55), (left + 0.55, half)]:
                if x2 - x1 > 0.25:
                    s.span(False, x1, x2, -1.399, nz + 0.746, nz + 0.804, 0.068, "pine")
            for x in np.linspace(-half + 0.286, half - 0.286, max(3, rear + 1)):
                s.column(x, -1.14, level, nz - level - 0.218, 0.119, "pine", "wood")
            level = nz
    if s.where == "rome" and s.rich > 0.61 and s.lod != 2:
        frieze(s, -half, half, -d * 0.5 - 0.024, h - 0.27)
    if apartment:
        s.view = (w * 1.55, -24.67, 5.6)
        s.centre = (0, -0.55, 4.6)
    if mode == "house" and s.rich < 0.53 and s.lod != 2:
        x = half - d - 0.62
        for q in (-0.214, 0.214):
            s.rod(
                [x + q, -1.198, 0], [x + q, -d * 0.5 - 0.08, h + 0.75], 0.044, "cedar"
            )
        for a in np.linspace(0.1, 0.943, 11):
            y = -1.198 + (1.118 - d * 0.5) * a
            s.rod(
                [x - 0.221, y - 0.046, (h + 0.75) * a],
                [x + 0.221, y - 0.046, (h + 0.75) * a],
                0.027,
                "pine",
            )


def gable(s, w, depth, z, high):
    s.node = "Truss"
    for k in (-1, 1):
        slope = -k * np.arctan2(high, w / 2)
        R = ry(-slope)
        length = np.hypot(w / 2, high)
        s.block(
            [k * w / 4, 0, z + high * 0.5 + 0.086],
            [length + 0.22, depth + 0.62, 0.167],
            "cedar",
            0.023,
            R,
        )
        rows = max(4, int(length / 0.376))
        for j in range(rows):
            t = (j + 0.5) / rows
            c = [k * w * 0.5 * t, 0, z + high * (1 - t) + 0.24]
            s.block(c, [length / rows + 0.022, depth + 0.745, 0.116], "tile", 0.013, R)
        if s.lod == 0:
            for y in np.linspace(-depth / 2 - 0.3, depth / 2 + 0.3, int(depth / 0.39)):
                s.rod(
                    [0, y, z + high + 0.298], [k * w * 0.5, y, z + 0.304], 0.051, "clay"
                )
    for k in (-1, 1):
        for j in range(7):
            width = w * (1 - (j + 0.4) / 7)
            s.block(
                [0, k * depth * 0.5, z + high * (j + 0.5) / 7],
                [width, 0.345, high / 7],
                s.finish or "chalk",
            )
    s.rod(
        [0, -depth / 2 - 0.38, z + high + 0.338],
        [0, depth / 2 + 0.38, z + high + 0.338],
        0.128,
        "clay",
    )


def hall(s, mode):
    church = mode == "church"
    palace = mode == "palace"
    prison = mode == "prison"
    w, depth, h = {
        "prison": (6.38, 7.47, 3.14),
        "palace": (12.46, 14.57, 5.68),
        "synagogue": (9.95, 11.61, 3.97),
        "church": (10.52, 16.69, 4.65),
    }[mode]
    d = s.thick
    if palace or church:
        s.finish = "lime"
    a = w / 2
    b = depth / 2
    opening_width = 1.03 if prison else (2.48 if palace else 1.675)
    opening_h = 1.975 if prison else (3.56 if palace else 2.51)
    top = h - 1.26
    s.centre = (0, 0, h * 0.56)
    s.view = (w * 1.09, -depth * 1.74, h * 0.737)
    s.inside = (-0.96, -b + 1.19, 1.65)
    s.target = (0.62, b - 0.45, 1.93)
    s.bound = (-a - d, a + d, -b - 2.68, b + 2.48)
    s.floor(
        -a - d,
        a + d,
        -b - d - 0.68,
        b + d,
        0,
        "slate" if prison else "marble" if palace else "chalk",
    )
    entry = [opening(0, opening_width, opening_h)]
    if not prison:
        entry += [vent(x, top) for x in (-0.64 * a, 0.64 * a)]
    if church:
        entry += [vent(-1.892, top), vent(1.892, top)]
    s.wall(-a - d / 2, a + d / 2, -b, 0, h, entry)
    for k in (-1, 1):
        sideholes = [
            vent(t, top, False)
            for t in np.linspace(-b + 1.45, b - 1.45, 2 if prison else 5)
        ]
        s.wall(-b + d / 2, b - d / 2, k * a, 0, h, sideholes, True)
    if church:
        # A half-round apse with radial voussoirs and shell.
        apse = 2.09
        for k in (-1, 1):
            s.wall(
                min(apse * k, (a + d / 2) * k), max(apse * k, (a + d / 2) * k), b, 0, h
            )
        s.node = "Apse"
        s.rod([0, b, -0.19], [0, b, 0], apse + 0.26, "chalk", 32)
        for i in range(22):
            angle = (i + 0.5) * pi / 22
            rad = apse + 0.22
            s.block(
                [rad * cos(angle), b + rad * sin(angle), h * 0.5],
                [0.416, rad * pi / 22 + 0.019, h],
                "lime",
                0.02,
                rz(angle),
            )
        s.spin(
            [0, b, h],
            Z,
            [
                (0, 0),
                (0, 2.58),
                (0.16, 2.59),
                (0.54, 2.34),
                (1.01, 1.91),
                (1.31, 1.26),
                (1.49, 0.6),
                (1.53, 0),
            ],
            "tile",
            30,
        )
    else:
        s.wall(
            -a - d / 2,
            a + d / 2,
            b,
            0,
            h,
            [] if prison else [vent(x, top) for x in (-0.46 * a, 0.46 * a)],
        )
    if prison:
        s.node = "Grille"
        for x in np.arange(-a + d / 2, a - d / 2, 0.122):
            if abs(x) > 0.58:
                s.rod([x, 1.64, 0], [x, 1.64, h], 0.029, "iron")
        for x in (-1, 1):
            for z in (0.41, 1.68, 2.48):
                s.block([x * 1.744, 1.64, z], [2.294, 0.12, 0.089], "cedar")
        s.block([0, 1.64, 2.384], [1.33, 0.145, 0.177], "cedar")
        s.places.append(("mat", -1.54, 2.55, 0, 0.82, 1.67, 0))
    else:
        style = (
            "royal"
            if palace and s.where == "persia"
            else "ionic"
            if church or palace
            else "plain"
        )
        cm = "marble" if palace or church else "stone"
        for x in (-a * 0.511, a * 0.511):
            n = 5 if church else 4
            y = b - 1.31
            rise = y / n if church else 0
            arcade(
                s,
                -y,
                y,
                x,
                h - 0.34 - rise,
                n,
                True,
                style,
                church,
                cm,
                0,
                0.22 if not palace else 0.279,
            )
        if mode == "synagogue":
            s.node = "Wall_bench"
            for side in (-1, 1):
                for i in range(2):
                    off = a - d / 2 - 0.245 - i * 0.49
                    high = 0.78 - 0.381 * i
                    s.block(
                        [side * off, 0, high / 2], [0.49, depth - d, high], "basalt"
                    )
                    s.block(
                        [side * off, 0, high + 0.032],
                        [0.517, depth - d, 0.064],
                        "stone",
                    )
                    s.block(
                        [side * (a * 0.49), b - d / 2 - 0.245 - i * 0.49, high / 2],
                        [a - 0.15, 0.49, high],
                        "stone",
                    )
            s.places.append(("reading", 0, 1.05, 0, 0.66, 0.51, 0))
        if palace:
            for k in (-1, 1):
                for z in (0.74, 1.05, h - 0.39):
                    frieze(
                        s,
                        -b + d / 2,
                        b - d / 2,
                        k * (a - d / 2 - 0.025),
                        z,
                        "indigo" if s.where != "rome" else "red",
                        True,
                    )
            s.places.append(("seat", 0, b - 1.34, 0, 1.22, 1.41, 180))
        if church:
            s.places.append(("altar", 0, b - 0.5, 0, 1.91, 0.95, 0))
            for x in (-2.69, 2.69):
                s.block([x, b - 1.44, 0.48], [3.31, 0.177, 0.96], "marble")
    if church or (palace and s.where == "rome"):
        gable(s, w + d, depth + d, h, 2.17)
        for y in np.arange(-b + 0.42, b, 0.91):
            s.block([0, y, h + 0.078], [w, 0.177, 0.21], "cedar")
        s.drains.extend([[-a, 0, h], [a, 0, h]])
    else:
        z = s.roof(
            -a - d / 2,
            a + d / 2,
            -b - d / 2,
            b + d / 2,
            h,
            0.013,
            mat="lime" if not prison else "chalk",
        )
        parapet(s, -a - d / 2, a + d / 2, b, z - 0.016, d, 0.26)
        frieze(
            s,
            -a - d / 2,
            a + d / 2,
            -b - d / 2 - 0.037,
            h - 0.291,
            "indigo" if palace else "red",
        )
    if palace or church:
        s.floor(-a - 0.36, a + 0.36, -b - 2.58, -b - d - 0.68)
        ch = arcade(
            s,
            -a + 0.31,
            a - 0.31,
            -b - 1.99,
            3.65 if palace else 2.97,
            5,
            False,
            style,
            False,
            cm,
            0,
            0.188,
        )
        s.roof(-a, a, -b - 2.18, -b - d * 0.465, ch, mat="tile" if church else "lime")
    if not prison:
        for k in (-1, 1):
            shutter(s, 0, -b - d / 2 - 0.063, opening_width * 0.63, opening_h, 0, k)
    if church:
        for k in (-1, 1):
            s.wall(
                -b + d * 0.5,
                b - d * 0.5,
                k * a,
                h,
                0.72,
                along=True,
                mat="clay",
                finish=None,
            )
        # Clerestory cornice and upper pitched roof are raised as one.
        for part in s.parts:
            if part.node == "Truss":
                part.p[:, 2] += 0.72
        for k in (-1, 1):
            s.wall(-a - d * 0.5, a + d * 0.5, k * b, h, 0.72, mat="clay", finish=None)
            frieze(s, -a - d * 0.5, a + d * 0.5, k * (b + d * 0.5 + 0.023), h + 0.26)
        for y in np.arange(-b + 0.42, b, 0.91):
            s.block([0, y, h + 0.178], [w, 0.185, 0.371], "cedar")


def court(s, kind):
    is_temple = kind == "temple"
    w = 14.8 if is_temple else 11.4
    h = 4.95 if is_temple else 2.66
    n = 6 if is_temple else 5
    r = 0.256 if is_temple else 0.172
    m = "marble" if is_temple else "chalk"
    a = w / 2
    b = a + 2.42
    rise = 0.222 if is_temple else 0.148
    z = rise * 3
    s.centre = (0, 0, h * 0.55)
    s.view = (a * 1.981, -a * 3.22, 1.79 * h + 4.82)
    s.inside = (-a - 1.12, -a + 1, 1.67 + z)
    s.target = (-a - 0.36, a, 1.66 + z)
    s.bound = (-b, b, -b - 1.6, b)
    s.block([0, 0, z * 0.5 - 0.128], [2 * b, 2 * b, z - 0.118], "stone")
    s.floor(-b, b, -b, b, z, "chalk")
    stair(s, 0, -b - 1.35, 0, 4.48, 3, rise, 0.45)
    for side in (-1, 1):
        top = arcade(
            s,
            -a,
            a,
            side * a,
            h,
            n,
            False,
            "ionic" if is_temple else "plain",
            not is_temple,
            m,
            z,
            r,
        )
        s.wall(
            -b,
            b,
            side * b,
            z,
            top,
            [opening(0, 3.91, 3.611 if is_temple else 2.51)]
            if side < 0
            else [vent(x, 2.2) for x in (-a * 0.61, 0, a * 0.61)],
        )
        s.roof(
            -b,
            b,
            min(side * a, side * b),
            max(side * a, side * b),
            z + top,
            mat="cream" if is_temple else "tile",
        )
        for u in np.linspace(-a, a, n + 1)[1:-1]:
            s.column(side * a, u, z, h, r, m)
        if not is_temple:
            for i in range(n):
                s.arch(
                    side * a,
                    -a + (i + 0.5) * w / n,
                    z + h,
                    w / n * 0.5 - r,
                    r,
                    0.39,
                    m,
                    13,
                    True,
                )
        s.block([side * a, 0, z + top - 0.167], [0.476, 2 * a - 0.4, 0.334], m)
        s.wall(
            -b + s.thick / 2,
            b - s.thick / 2,
            side * b,
            z,
            top,
            [vent(q, 2.12) for q in (-a * 0.61, 0, a * 0.61)],
            True,
        )
        s.roof(
            min(side * a, side * b),
            max(side * a, side * b),
            -a + 0.09,
            a - 0.09,
            z + top,
        )
    s.places.append(("basin", 0, 0, z, 2, 2, 0))


def streets(s, kind):
    s.centre = (0, 0, 1.41)
    s.view = (9.46, -14.1, 6.11)
    s.inside = (-0.71, -4.32, 1.58)
    s.target = (0.46, 5.4, 1.41)
    s.bound = (-4.4, 4.4, -5.7, 5.7)
    if kind == "market":
        s.floor(-4.2, 4.2, -6.1, 6.1, m="stone")
        for k in (-1, 1):
            s.wall(
                -6,
                6,
                4.1 * k,
                0,
                3.05,
                [opening(c, 1.46) for c in (-4.0, 0.0, 4.0)],
                True,
            )
            top = arcade(
                s,
                -5.7,
                5.7,
                k * 1.87,
                2.71,
                5,
                True,
                material="pine",
                r=0.132,
                style="wood",
            )
            s.roof(
                min(1.87 * k, 4.1 * k), max(1.87 * k, 4.1 * k), -6, 6, top, mat="reed"
            )
            for q in (-4, 0, 4):
                s.places.append(("stall", k * 2.74, q, 0, 0.861, 1.76, 0))
        for i in range(6):
            yy = (i - 2.5) * 1.92
            u, v = np.meshgrid(np.linspace(-1, 1, 24), np.linspace(-1, 1, 15))
            s.panel(
                np.stack(
                    [
                        u * 1.95,
                        yy + v * 0.94,
                        3.03 - 0.695 * (1 - u * u) + 0.085 * np.cos(v * 5 + u),
                    ],
                    2,
                ),
                "cloth" if i % 2 else "pale",
            )
    elif kind == "fold":
        s.floor(-4, 4, -4.92, 4.92, m="soil")
        for k in (-1, 1):
            s.wall(-4.64, 4.64, k * 3.81, 0, 1.33, along=True, d=0.459)
        s.wall(-4.04, 4.04, 4.889, 0, 1.317, d=0.498)
        for k in (-1, 1):
            s.wall(
                min(k * 0.669, k * 4.04),
                max(k * 0.669, k * 4.04),
                -4.884,
                0,
                1.34,
                d=0.488,
            )
            s.rod([k * 0.601, -4.89, 0], [k * 0.601, -4.89, 1.69], 0.066, "cedar")
        s.places.append(("trough", 1.154, 3.651, 0, 1.54, 0.46, 0))
    elif kind == "steps":
        stair(s, 0, -4.5, 0, 3.76, 20, 0.166, 0.45)
        s.view = (6.7, -12, 5)
        s.target = (0.11, 4.4, 4.84)
        for k in (-1, 1):
            for j in range(10):
                s.wall(
                    -4.5 + j * 0.9,
                    -3.6 + j * 0.9,
                    k * 2.23,
                    0,
                    1.07 + j * 0.332,
                    along=True,
                )


def roundwork(s, kind):
    cistern = kind == "cistern"
    r = 2.44 if cistern else 0.816
    z0 = -2.4 if cistern else -3.1
    s.view = (r * 2.82, -r * 4.86, r * 3.1)
    s.centre = (0, 0, 0.55)
    s.bound = (-r - 0.45, r + 0.45, -r - 0.45, r + 0.45)
    s.inside = (0.23, -r * 0.472, 1.64)
    s.target = (0, 0.18, -0.89)
    s.node = "Curb"
    count = 27 if cistern else 16
    height = 0.882 if not cistern else 0.45
    for j in range(4):
        for a in np.arange(count) * 2 * pi / count + j * pi / count:
            s.block(
                [r * cos(a), r * sin(a), height * (j + 0.5) / 4],
                [0.295, r * 2 * pi / count - 0.021, height / 4 - 0.005],
                "stone",
                0.025,
                rz(a),
            )
    s.spin([0, 0, 0], Z, [(z0, 0), (z0, r - 0.149), (0.01, r - 0.149)], "basalt", count)
    s.rod([0, 0, z0 + 0.78], [0, 0, z0 + 0.81], r - 0.154, "aqua", count)
    if not cistern:
        for k in (-1, 1):
            s.rod([k * r, 0, height], [k * r, 0, 2.25], 0.079, "cedar")
        s.rod([-r - 0.171, 0, 2.27], [r + 0.171, 0, 2.27], 0.088, "pine")
        s.ring([0, 0, 2.13], X, 0.185, 0.038, "cedar")
        s.rod([0, 0.174, 2.12], [0, 0.174, z0 + 1.61], 0.021, "reed")
        s.places.append(("bucket", 0, 0.174, z0 + 1.28, 0.29, 0.29, 0))
    else:
        for k in (-1, 1):
            s.rod([k * 0.213, r - 0.27, z0], [k * 0.213, r - 0.27, 1.111], 0.039, "oak")
        for q in np.arange(z0 + 0.195, 1.07, 0.298):
            s.rod([-0.213, r - 0.27, q], [0.213, r - 0.27, q], 0.024, "cedar")


def fort(s, kind):
    s.view = (14.7, -23.6, 4.17)
    s.centre = (0, 0, 3.45)
    s.inside = (-1.38, 1.335, 1.67)
    s.target = (0.924, -1.51, 3.71)
    s.bound = (-9.8, 9.8, -3.6, 3.6)
    h = 5.946

    def battlements(a, b, y, z, depth):
        n = max(2, round((b - a) / 1.08))
        for j in range(n):
            s.block(
                [a + (j + 0.5) * (b - a) / n, y, z + 0.352],
                [(b - a) / n * 0.66, depth, 0.704],
                s.wallmat,
                0.031,
            )

    def tower(c):
        half = 2.08
        base = c - half
        end = c + half
        d = 0.795
        h = 7.27
        s.wall(base, end, -2.98, 0, h, [vent(c, q) for q in (4.91,)], d=d)
        s.wall(base, end, 2.98, 0, h, [opening(c)], d=d)
        for k in (-1, 1):
            s.wall(
                -2.98 + d * 0.5,
                2.98 - d * 0.5,
                c + k * (half - d / 2),
                0,
                h,
                [vent(-1.14, 3.12), vent(0.87, 5.61)],
                True,
                d,
            )
            battlements(base, end, k * 2.98, h + 0.4, d)
        s.roof(base, end, -3.23, 3.23, h, 0)
        s.floor(base, end, -3.44, 3.44, 0, "stone")
        if s.where == "babylon":
            for q in (1.02, 4.412, 6.53):
                frieze(s, base, end, -3.423, q, "indigo")

    if kind == "tower":
        tower(0)
        s.view = (8.42, 13.53, 6.921)
        s.inside = (0.715, -1.423, 1.62)
        s.target = (0.05, 3.04, 2.16)
    elif kind == "wall":
        s.wall(-8, 8, 0, 0, h, d=1.61)
        battlements(-8, 8, -0.387, h, 0.78)
    else:
        span = 4.2 if s.where == "jerusalem" else 3.69
        r = span / 2
        ring = 0.366
        spring = 2.98
        for k in (-1, 1):
            c = k * (r + ring + 2.08)
            tower(c)
            s.wall(
                min(k * 9.86, c + 2.08 * k),
                max(k * 9.86, c + 2.08 * k),
                0,
                0,
                h,
                d=1.563,
            )
            battlements(
                min(k * 9.86, c + 2.08 * k), max(k * 9.86, c + 2.08 * k), 0, h, 0.78
            )
            s.block(
                [k * (r + ring * 0.5), 0, spring / 2], [ring, 4.26, spring], "stone"
            )
        for y in np.linspace(-1.912, 1.912, 10):
            s.arch(0, y, spring, r, ring, 0.421, "chalk", 19)
        # Stepped spandrels between arch ring and the parapet.
        n = 32
        radius = r + ring
        for j in range(n):
            a = radius * (j * 2 / n - 1)
            b = radius * ((j + 1) * 2 / n - 1)
            above = spring + np.sqrt(radius**2 - min(abs(a), abs(b)) ** 2)
            s.span(False, a, b, 0, above, h, 4.132, s.wallmat, 0.006)
        battlements(-r, r, 0, h, 0.71)
        s.floor(-r, r, -3.622, 3.622, m="stone")
        s.openings.append((False, 0, 0, 0, 0, span, spring, 4.26))


def aqueduct(s):
    r = 2.17
    thick = 0.48
    step = 2 * (r + thick)
    s.view = (11.59, -23.3, 8.76)
    s.centre = (0, 0, 3.06)
    s.bound = (-11.38, 11.38, -0.96, 0.96)
    for j in range(-2, 3):
        x = step * j
        s.wall(x - thick, x + thick, 0, 0, 3.82, d=1.36)
        s.block([x, 0, 3.875], [1.14, 1.57, 0.11], "chalk")
        if j < 2:
            s.arch(x + step * 0.5, 0, 3.93, r, thick, 1.32, "stone", 19)
    for k in (-1, 1):
        s.block([0, k * 0.539, 6.994], [step * 4 + 0.972, 0.292, 0.718], "stone")
    s.block([0, 0, 6.708], [step * 4 + 0.972, 1.383, 0.259], "chalk")
    s.block([0, 0, 6.965], [step * 4 + 0.972, 0.763, 0.212], "aqua", 0.001, ry(0.003))
    s.drains.append([step * 2, 0, 6.79])


def make(
    kind="house",
    where="jerusalem",
    when=30,
    rooms=4,
    rich=0.3,
    age=0.5,
    seed=8,
    lod="normal",
):
    if kind not in KINDS or where not in PLACES:
        raise ValueError("Unknown building or region")
    if not (
        1 <= rooms <= 8
        and 0 <= rich <= 1
        and 0 <= age <= 1
        and seed >= 0
        and -2500 <= when <= 1500
    ):
        raise ValueError("rooms 1..8, rich and age 0..1, seed >=0, when -2500..1500")
    s = Site(kind, seed, age, rich, ("near", "normal", "far").index(lod))
    setting(s, where, when)
    if kind in ("house", "insula", "inn"):
        house(s, rooms, kind)
    elif kind in ("synagogue", "palace", "prison", "church"):
        hall(s, kind)
    elif kind in ("temple", "cloister"):
        court(s, kind)
    elif kind in ("market", "fold", "steps"):
        streets(s, kind)
    elif kind in ("well", "cistern"):
        roundwork(s, kind)
    elif kind == "aqueduct":
        aqueduct(s)
    else:
        fort(s, kind)
    return s


EXAMPLES = {
    "village": ("house", "galilee", 43, 2, 0.123, 0.796, 48),
    "courtyard": ("house", "rome", 62, 3, 0.97, 0.397, 521),
    "cave": ("house", "bethlehem", 2, 1, 0.35, 0.517, 203),
    "tenement": ("insula", "rome", 146, 6, 0.41, 0.425, 68),
    "assembly": ("synagogue", "galilee", 53, 4, 0.43, 0.473, 420),
    "hall": ("palace", "persia", -466, 4, 0.945, 0.25, 25),
    "basilica": ("church", "byzantium", 653, 4, 0.78, 0.36, 472),
    "gateway": ("gate", "babylon", -570, 4, 0.694, 0.55, 77),
}
