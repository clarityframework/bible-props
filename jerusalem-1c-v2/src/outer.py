from forms import *

SW = V([-140.0, -255.0, 0])
SE = V([140.0, -255.0, 0])
NE = V([140.0, 215.0, 0])
d = np.linalg.norm(NE - SW)
u = (NE - SW) / d
b = (488**2 - 315**2 + d**2) / (2 * d)
NW = SW + b * u + np.cross(Z, u) * np.sqrt(488**2 - b**2)
corners = [SW, SE, NE, NW]
portals = [(-43.0, 2), (27.0, 3)]


def walls(s, far=False):
    for j, p in enumerate(corners):
        e = corners[(j + 1) % 4] - p
        w = np.linalg.norm(e)
        u = e / w
        v = np.cross(u, Z)
        a = atan2(u[1], u[0])
        if j != 0 or far:
            s.brick("Fill", p + u * w * 0.5 - v * 1.52 - Z * 11, [w + 1, 3.01, 22], stone, FLAT, a)
        else:
            gaps = [
                (x + (i - (n - 1) * 0.5) * 5.25 - 1.997, x + (i - (n - 1) * 0.5) * 5.25 + 1.997)
                for x, n in portals
                for i in range(n)
            ]
            s.brick("Lintels", [0, -253.31, -4.46], [280, 3.32, 8.86], stone, CUT)
            for l, r in zip([-140] + [x[1] for x in gaps], [x[0] for x in gaps] + [140]):
                s.brick("Gate-piers", [(l + r) * 0.5, -253.31, -15.99], [r - l, 3.32, 14.04], stone, CUT)
            for l, r in gaps:
                x = (l + r) * 0.5
                s.brick("Tunnel", [x, -247.7, -11.95], [r - l + 0.421, 0.3, 6.32], void)
                for side in (-1, 1):
                    s.brick("Passage", [x + side * 2.23, -249.8, -11.96], [0.478, 5.2, 6.14], stone, LEDGE)
                s.brick("Passage", [x, -249.33, -8.74], [5.1, 5.2, 0.46], stone)
                s.brick("Passage", [x, -250.3, -15.121], [5.1, 8.6, 0.25], stone)
                s.brick("Lintel", [x, -255.14, -8.57], [5.09, 0.539, 0.843], marble, CUT)
                s.arch("Relieving arch", [x, -255.163, -8.081], X, 2.127, 0.452, 0.44, marble, CUT, 15)
            for z in np.arange(-21.5, 0, 1.0):
                x = -140.0
                while x < 139.99:
                    end = min(140.0, x + s.r.uniform(2.02, 4.35))
                    if 140 - end < 0.44:
                        end = 140.0
                    ranges = [(x, end)]
                    if z < -9 and z > -16:
                        for l, r in gaps:
                            ranges = [
                                (a, b)
                                for P, Q in ranges
                                for a, b in ((P, min(Q, l)), (max(P, r), Q))
                                if b - a > 0.27
                            ]
                    for l, r in ranges:
                        s.ashlar(
                            "South drafted courses",
                            [(l + r) / 2, -255.023 + s.r.uniform(-0.01, 0.005), z],
                            X,
                            r - l,
                            1,
                        )
                    x = end
        if j != 0 and not far:
            # Reuse whole contrasting stretches of drafted rock, not single identical blocks.
            name = "Retaining_%d" % j
            seg = w / round(w / 18.0)
            for type_ in range(3):
                for z in range(-22, 0):
                    x = 0
                    while x < seg:
                        end = min(seg, x + s.r.uniform(2.1, 4.16))
                        if seg - end < 0.91:
                            end = seg
                        s.ashlar(name + str(type_), [(x + end) / 2, 0, z + 0.5], X, end - x, 1)
                        x = end
            for l in range(round(w / seg)):
                s.at(name + str(l % 3), p + u * (seg * l), a)
        if far:
            for z in (-2.0, -5.0, -10.0, -16.0, -20.0):
                s.brick("Course", p + u * w * 0.5 + Z * z, [w, 0.11, 0.14], dark, FLAT, a)
        s.brick("Coping", p + u * w * 0.5 - v * 0.832 + Z * 0.38, [w, 1.71, 0.83], marble, FLAT, a)
        s.brick("Parapet", p + u * w * 0.5 - v * 1.112 + Z * 4.08, [w, 1.02, 7.92], stone, FLAT, a)
    # Eastern gate face, with the passage shut. The relief shares the wall baseline.
    for side in (-1, 1):
        s.brick("Eastern gate", [140.731, 4.615 * side, -3.836], [1.642, 2.932, 18.491], marble)
        s.brick("Eastern doors", [140.168, 1.584 * side, -7.21], [0.207, 3.109, 11.691], cedar, WOOD)
        for dz in (-12.0, -8.0, -3.0):
            s.brick("Door bands", [140.287, 1.584 * side, dz], [0.156, 3.116, 0.247], gold * 0.47, BRONZE)
    s.brick("Eastern lintel", [140.91, 0, -1.0], [1.948, 12.81, 0.857], marble)
    s.brick("Eastern gate", [140.648, 0, 2.493], [1.522, 6.28, 6.156], stone)
    s.brick("Eastern coping", [140.877, 0, 5.757], [2.268, 12.96, 0.626], marble)
    for i in range(24):
        s.brick("Eastern path", [141.87 + i * 0.339, 0, -13.126 - i * 0.32], [0.364, 11.0, 0.468], stone)
    x = V(corners)
    for ix in ([0, 1, 2], [0, 2, 3]):
        pts = x[ix]
        vs = np.column_stack(
            [pts, np.tile(Z, (3, 1)), pts[:, :2] / SPAN[17], np.tile(stone * 0.827, (3, 1))]
        )
        s.add("Plateau", 17, (vs, np.array([[0, 1, 2]])))
    s.brick("Lower terrace", [0, -274, -21.25], [320, 46, 1], stone, SOIL if not far else FLAT)
    for x, n in portals:
        w = 61 if n == 2 else 21
        if far:
            for j in range(n):
                s.brick("South access", [x + (j - (n - 1) * 0.5) * 5.25, -255.24, -12], [4, 0.51, 6], void)
        y = -254.93
        for j in range(30):
            z = -15 - 0.186 * j
            depth = 0.43 if j % 2 else 0.92
            if far:
                s.brick("SouthSteps", [x, y - depth / 2, z - 0.23], [w, depth, 0.46], marble)
            else:
                dx = w / round(w / 2.21)
                l = x - w * 0.5
                for i in range(round(w / dx)):
                    r = (
                        x + w * 0.5
                        if i == round(w / dx) - 1
                        else x - w * 0.5 + dx * (i + 1) + s.r.uniform(-0.52, 0.52)
                    )
                    s.brick(
                        "SouthSteps",
                        [(r + l) * 0.5, y - depth / 2, z - 0.185 + s.r.uniform(-0.003, 0.003)],
                        [r - l - 0.009, depth, 0.37],
                        s.mat(1),
                        CUT,
                    )
                    l = r
            y -= depth
        for dx in (-1, 1):
            s.brick(
                "Bank",
                [x + dx * (w / 2 + 0.416), -265, -18.05],
                [0.89, 22.1, 5.82],
                stone,
                CUT if not far else FLAT,
            )


def porticos(s, far=False):
    column(s, "LongColumn", 12.5, 0.731, not far)
    for j in (1, 2, 3):
        p = corners[j]
        e = corners[(j + 1) % 4] - p
        w = np.linalg.norm(e)
        u = e / w
        v = np.cross(Z, u)
        a = atan2(u[1], u[0])
        first = 33 if j == 1 else 14
        last = 33 if j == 3 else 14
        for y in [2.31, 13.57]:
            for x in np.linspace(first, w - last, int((w - first - last) / 5) + 1):
                if j == 2 and y > 10:
                    x = max(x, first + 2.41) if x < w - last - 0.01 else x + 2.41
                s.at("LongColumn", p + x * u + y * v, a)
        center = p + u * (w + first - last) * 0.5
        for y in (2.31, 13.57):
            for z, h, dx, c in [
                (12.749, 0.51, 1.74, stone),
                (13.18, 0.39, 1.96, marble),
                (13.48, 0.225, 2.14, cedar),
            ]:
                s.brick("Outer lintels", center + y * v + Z * z, [w - first - last + 14, dx, h], c, FLAT, a)
        s.brick(
            "Portico roofs", center + v * 7.72 + Z * 13.76, [w - first - last + 14, 15, 0.55], roof, FLAT, a
        )
        if not far:
            for r in np.arange(first - 5, w - last + 5, 1.27):
                s.brick("Outer beams", p + u * r + v * 8 + Z * 13.143, [0.24, 14.7, 0.49], cedar, WOOD, a)
    for name, h in [("Low", 8.05), ("Royal", 12.5)]:
        column(s, name, h, 0.766, not far)
    for j, y in enumerate((2.34, 11.34, 24.84, 33.84)):
        n = 40 if j in (0, 3) else 41
        h = 8.05 if j in (0, 3) else 12.5
        for x in np.linspace(-114, 114, n):
            s.at("Low" if j in (0, 3) else "Royal", [x, -255 + y, 0])
        s.brick("Stoa beams", [0, -255 + y, (h + 14.81) / 2], [233, 1.885, 14.81 - h], stone)
        for z in [h + 0.237, 14.66]:
            s.brick("Stoa cornice", [0, -255 + y, z], [234, 2.32, 0.536], marble)
        if j in (1, 2):
            for x in np.linspace(-114, 114, 41):
                s.brick("Stoa clerestory", [x, -255 + y, 22.36], [2.61, 1.731, 15.24], stone)
            s.brick("Stoa cornice", [0, -255 + y, 29.47], [235, 2.47, 1.396], marble)
    for y in [6.46, 29.82]:
        s.brick("Stoa cedar", [0, -255 + y, 15.121], [238, 11.18, 0.891], roof)
    s.brick("Stoa canopy", [0, -236.91, 30.34], [238, 16.48, 1.09], roof)
    for x in (-126, 126):
        s.brick("Returns", [x, -237, 7.31], [23, 34.81, 14.66], stone)
        s.brick("Returns", [x, -237, 14.94], [24, 35.52, 0.721], roof)
    for x in (-15, 60):
        s.brick("Passage exit", [x, -211, 0.061], [8.31, 14.161, 0.18], dark)
        for side in (-1, 1):
            s.brick("Passage coping", [x + side * 4.12, -211, 0.493], [0.612, 14.19, 1.176], stone)
        for j in range(15):
            s.brick(
                "Passage stair", [x, -204 - j * 0.57, 0.154], [7.689, 0.555, 0.106], stone * (1 - j * 0.055)
            )


def precinct():
    s = Model()
    walls(s)
    porticos(s)
    figure(s)
    for x, z, j in [(-42, -15.0, 0), (-37, -16.86, 10), (25, -15.0, 0), (-46.25, -17.79, 15)]:
        s.at("Scale_170", [x, -255.43 - 0.675 * j, z - 0.002], pi / 2)
    from paving import pilgrims

    pilgrims(s)
    return s
