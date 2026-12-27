"""A lane and market made of different timber frames, and the river crossing."""

from rooms import *
from countryside import tree, blades


def frame(s, origin, a, width, index):
    start = len(s.parts)
    s.piece("house_%02d" % index)
    w = width * 0.5
    depth = s.vary(4.738, 6.724)
    floors = 3 if index % 5 in (0, 2) else 2
    ht = s.vary(2.507, 2.924)
    y = 0
    tone = s.rng.choice(["lime", "plaster", "pale", "mud", "cream"])
    timber = s.rng.choice(["dark", "oak", "binding"])
    roof = s.rng.choice(["tile", "shingles", "thatch", "slate"])
    flip = 1 if index % 2 else -1
    entrance = flip * w * 0.505
    s.block([0, depth * 0.5 - 0.072, -0.112], [width, depth + 0.144, 0.228], "stone")
    for i in range(floors):
        z = ht * i
        if i:
            length = s.vary(0.241, 0.467)
            y -= length
            for u in np.linspace(-w + 0.148, w - 0.148, 10):
                s.beam([u, y - 0.127, z - 0.104], [u, y + 1.13, z - 0.104], 0.127, 0.162, timber)
                s.beam([u, y + length + 0.017, z - 0.696], [u, y + 0.011, z - 0.142], 0.081, 0.117, timber)
            s.block([0, (depth + y) * 0.5, z], [width, depth - y, 0.143], "pine")
        s.block([0, depth, z + ht * 0.5], [width, 0.147, ht], tone)
        for d in [-1, 1]:
            s.block([d * (w - 0.095), (depth + y) * 0.5, z + ht * 0.5], [0.173, depth - y, ht], tone)
            s.block([d * (w - 0.112), y, z + ht * 0.5], [0.194, 0.268, ht], timber)
            for j in range(4):
                yy = y + j * (depth - y) * 0.25
                s.block([d * (w - 0.1), yy, z + ht * 0.5], [0.198, 0.157, ht], timber)
                s.beam(
                    [d * (w - 0.1), yy, z + ht * 0.413],
                    [d * (w - 0.1), yy + (depth - y) / 4, z + ht - 0.11],
                    0.168,
                    0.202,
                    timber,
                )
        s.block([0, y, z + ht - 0.081], [width, 0.294, 0.186], timber)
        bays = 2 if i == 0 or width < 4.984 else 3
        for j in range(bays):
            bw = width / bays
            c = (j + 0.5 - bays * 0.5) * bw
            door = i == 0 and c * flip > 0
            r = 0.523 if door else min(bw * 0.301, s.vary(0.456, 0.71))
            sill = z if door else z + s.vary(0.83, 1.173)
            head = z + (2.038 if door else ht - 0.518)
            lo, hi = c - bw / 2, c + bw / 2
            for u, v in [(lo, c - r), (c + r, hi)]:
                s.span(False, u, v, y, z, z + ht, 0.171, tone)
                s.block([u, y, z + 0.5 * ht], [0.106, 0.203, ht], timber)
            s.span(False, c - r, c + r, y, z, sill, 0.174, tone)
            s.span(False, c - r, c + r, y, head, z + ht, 0.174, tone)
            s.block([c, y, head], [2 * r + 0.338, 0.263, 0.145], timber)
            for sign in [-1, 1]:
                s.block([c + sign * (r + 0.048), y, (sill + head) / 2], [0.115, 0.247, head - sill], timber)
            if door:
                entrance = c
                for j in range(6):
                    s.block(
                        [c + flip * (r - 0.071), y + 0.138 + j * 0.169, 0.953],
                        [0.052, 0.166, 1.904],
                        "cedar",
                    )
                for h in [0.219, 1.706]:
                    s.block([c + flip * (r - 0.105), y + 0.534, h], [0.043, 1.038, 0.106], "dark")
                continue
            s.block([c, y - 0.084, sill], [2 * r + 0.309, 0.316, 0.119], timber)
            if i:
                s.block([c, y, (head + sill) / 2], [0.087, 0.133, head - sill], timber)
                for sign in [-1, 1]:
                    s.beam(
                        [c + sign * bw * 0.47, y, z + 0.089],
                        [c - sign * bw * 0.022, y, sill - 0.061],
                        0.168,
                        0.11,
                        timber,
                    )
                if (i + index) % 3:
                    for u in [-1, 1]:
                        for j in range(3):
                            s.block(
                                [c + u * (r + 0.07 + r * 0.219 * j), y - 0.151, (head + sill) * 0.5],
                                [r * 0.209, 0.064, head - sill - 0.087],
                                "cedar",
                            )
                    for b in [sill + 0.207, head - 0.19]:
                        for u in [-1, 1]:
                            s.block([c + u * r * 1.29, y - 0.187, b], [r * 0.655, 0.034, 0.071], "oak")
                else:
                    s.block([c, y + 0.057, (head + sill) * 0.5], [2 * r, 0.051, head - sill], "pine")
                    for u in range(8):
                        s.block(
                            [c + r * (u - 4) * 0.25, y + 0.024, (head + sill) * 0.5],
                            [0.013, 0.019, head - sill],
                            "dark",
                            0.002,
                        )
            else:
                s.block([c, y - 0.36, sill], [bw * 0.897, 0.721, 0.117], "pine")
                for sign in [-1, 1]:
                    s.beam(
                        [c + sign * 0.608, y - 0.543, sill],
                        [c + sign * 0.608, y - 0.068, 0.149],
                        0.085,
                        0.087,
                    )
                if index % 3 != 1:
                    for j in range(3):
                        jug(
                            s,
                            c - 0.514 + 0.372 * j,
                            -0.431,
                            sill + 0.06,
                            "terracotta" if j % 2 else "verdigris",
                            s.vary(0.891, 1.431),
                        )
                else:
                    # Seat along paved and unpaved streets, including the far houses.
                    p = V(origin) + rz(a) @ V([c, -1.076, 0])
                    edge = 3.467 if s.root == "lane" else 10.233
                    if s.root == "bridge":
                        base = -0.063
                    elif abs(p[0]) < edge and -4 <= p[1] <= (20.49 if s.root == "lane" else 22.93):
                        base = 0.0
                    elif abs(p[0]) < 15.5 and (
                        -14 < p[1] < -4
                        or (20 if s.root == "lane" else 22.44) < p[1] < (30 if s.root == "lane" else 32.44)
                    ):
                        base = -0.012
                    else:
                        base = -0.096
                    barrel(s, c, -1.076, base - origin[2] - 0.002, r=0.273)
                if index % 3 == 2:
                    s.beam([c, -0.117, head], [c, -1.027, head], 0.082, 0.085, "oak")
                    s.beam([c, -0.15, head + 0.37], [c, -0.647, head], 0.066, 0.065)
                    s.block([c, -0.787, head - 0.268], [0.066, 0.458, 0.506], "pine")
                    for a1 in [-1, 1]:
                        s.ring(
                            [c + a1 * 0.041, -0.787, head - 0.287],
                            X,
                            0.149,
                            0.021,
                            "gold",
                            4 if index % 2 else 18,
                            6,
                        )
    rise = s.vary(1.879, 2.756)
    z = ht * floors
    s.roofline(0, y - 0.333, depth + 0.266, z, w + 0.154, rise, roof, True, True)
    for sign in [-1, 1]:
        s.beam([0, y - 0.318, z + rise], [sign * (w + 0.113), y - 0.318, z], 0.156, 0.174, timber)
        s.beam(
            [0, y - 0.286, z + 0.157],
            [sign * w * 0.505, y - 0.286, z + rise * 0.495],
            0.093,
            0.148,
            timber,
        )
    s.block([0, y - 0.286, z + rise * 0.48], [0.131, 0.144, rise], timber)
    for j in range(1 if width < 4.3 else 3):
        s.block(
            [0, y - 0.284, z + (0.046 + 0.173 * j) * rise],
            [width * (0.974 - 0.172 * j), 0.163, 0.114],
            timber,
        )
    if index % 3 == 1:
        s.block([0.862, depth * 0.631, z + rise - 0.911], [0.456, 0.617, 3.072], "flint")
        s.block([0.862, depth * 0.631, z + rise + 0.631], [0.561, 0.721, 0.166], "tile")
    r = rz(a)
    turn(s, start, origin, r)
    p = V(origin) + r @ V([entrance, 0, 0])
    along = abs(sin(a)) > 0.8
    s.opening(along, p[int(along)], p[int(not along)], 0, 1.046, 1.959)
    s.support(s.node, 0, ht * floors, ht * floors)


def patch(s, x, y, index):
    s.piece("stall_%d" % index)
    for a in [-1, 1]:
        for b in [-1, 1]:
            s.beam(
                [x + a * 1.505, y + b * 1.018, 0],
                [x + a * 1.505, y + b * 1.018, 2.59 + b * 0.309],
                0.084,
                0.081,
                "pine",
            )
        s.beam([x + a * 1.505, y - 1.198, 2.192], [x + a * 1.505, y + 1.187, 2.884], 0.088, 0.084, "oak")
        s.beam(
            [x - 1.611, y + a * 1.018, 2.552 + 0.31 * a],
            [x + 1.611, y + a * 1.018, 2.552 + 0.31 * a],
            0.092,
            0.118,
        )
    for j in range(9):
        a, b = np.meshgrid(np.linspace(j, j + 1, 10), np.linspace(-1.354, 1.23, 17))
        cloth = (
            ["rouge", "sage", "saffron", "blue", "wool", "green"][index]
            if (j % 2 == 0 if index in [0, 3] else (j not in [1, 7] if index % 2 else j in [1, 7]))
            else "linen"
        )
        p = np.stack(
            [
                x + (a - 4.5) * 0.397,
                y + b,
                2.539 + 0.293 * b + 0.102 * b * b + 0.012 * np.cos(a * 5 + b * 4),
            ],
            2,
        )
        s.panel(p, cloth)
        edge = p[0].copy()
        edge[:, 2] -= 0.203 + 0.055 * np.sin(a[0] * pi) ** 2
        s.panel(V([edge, p[0]]), cloth)
    furniture(s, x, y - 0.597, 2.798, 0.806)
    for i in range(3):
        u, v = x + (i - 1) * 0.872, y - 0.59
        if index in [0, 1, 5]:
            for a in [-1, 1]:
                s.block([u, v + a * 0.363, 0.827], [0.829, 0.024, 0.119], "pine")
                s.block([u + a * 0.402, v, 0.827], [0.024, 0.698, 0.119], "cedar")
            from harvest import produce

            produce(s, u, v, index, i)
        elif index == 2:
            for j in range(2):
                for k in range(3):
                    loaf(s, [u + (j - 0.5) * 0.373, v + (k - 1) * 0.218, 0.769])
        elif index == 3:
            for j in [-1, 1]:
                for k in [-1, 1]:
                    jug(
                        s,
                        u + 0.189 * j,
                        v + 0.184 * k,
                        0.769,
                        "terracotta" if j > 0 else "verdigris",
                        s.vary(0.9, 1.54),
                    )
        else:
            for j in range(3):
                s.rod(
                    [u - 0.396, v - 0.262 + 0.262 * j, 0.885],
                    [u + 0.396, v - 0.262 + 0.262 * j, 0.885],
                    0.117,
                    ["wool", "blue", "rouge"][j],
                    15,
                )
    barrel(s, x - 1.023, y + 0.667, 0)


def town(s):
    lane = s.root == "lane"
    s.earth(-0.096, "soil")
    W = 2.467 if lane else 9.233
    end = 20 if lane else 22.44
    s.floor(-W - 1, W + 1, -4, end + 0.49, 0, "flint", 0.426 if lane else 0.766)
    for y in (-9, end + 4.99):
        s.block([0, y, -0.06], [31, 10, 0.096], "soil")
    for side in [-1, 1]:
        y = -3.952
        for j in range(5):
            w = s.vary(4.571, 5.263)
            frame(
                s,
                [side * (W + s.vary(-0.229, 0.236)), y + w / 2, 0],
                -side * pi / 2,
                w,
                10 + side * 5 + j,
            )
            y += w + 0.161
    if lane:
        for i in range(-1, 2):
            frame(s, [5.574 * i + 1.598, -10.078, 0], pi, 5.443, i + 41)
    for j in range(-4, 5):
        frame(s, [4.91 * j - 0.481, end + 16.135, 0], 0, 4.85, 55 + j)
    for i in range(-1, 2):
        frame(s, [5.48 * i, end + (6.249 if lane else 2.896), 0], 0, 5.122, 21 + i)
    if lane:
        for i in range(21):
            s.block([0, i + 0.476, 0.005], [0.303, 0.981, 0.036], "basalt", 0.013)
        for j in range(5):
            x, y = (-1) ** j * 1.679, 1.412 + j * 4.781
            s.piece("roadside")
            for a in [-1, 1]:
                barrel(s, x, y + a * 0.293, 0, 0.256, 0.662)
            blades(s, x, y + 0.621, -0.018, 21, 0.229)
        s.camera("street", [-0.322, -1.667, 1.563], [0.24, 9.651, 3.041], 84)
        s.camera("alley", [0.694, 16.42, 1.327], [-1.479, 7.111, 2.782], 87)
    else:
        for i in range(6):
            r = len(s.parts)
            patch(s, 0, 0, i)
            turn(
                s,
                r,
                [
                    (-1) ** (i + 1) * (3.331 if i == 0 else s.vary(2.714, 4.924)),
                    4.511 + (i // 2) * 6.046,
                    0,
                ],
                rz([0.08, -0.686, 0.481, -0.918, 0.947, -0.461][i]),
            )
        s.camera("square", [-1.048, -2.995, 3.788], [0.014, 9.782, 2.557], 87)
        s.camera("stalls", [0.314, 0.022, 1.468], [-3.534, 4.027, 1.398], 83)
        s.camera("produce", [-3.581, 2.364, 1.695], [-3.241, 3.776, 0.849], 69)
        s.shots["produce"] = (*s.shots["produce"][:3], -0.318)


def segment(stone, x, y, z, a, radius, height, n):
    """Flat facets share angular divisions across alternating courses."""
    # Four equal sectors per block. Split at the same global meridians
    # in every course and trim the two ends for the head joints.
    span = pi / n
    theta = np.linspace(a - span, a + span, 5)
    theta[0] += 0.0026 / (radius + 0.506)
    theta[-1] -= 0.0026 / (radius + 0.506)
    normal = np.stack([np.cos(theta), np.sin(theta), np.zeros(5)], axis=-1)
    center = V([x, y, z])
    half = 0.5 * height - 0.0026
    outside = center + normal * (radius + 0.506)
    back = center + normal * (radius - 0.506)
    strips = []

    def strip(lo, hi, d):
        strips.append((lo, hi, np.broadcast_to(d, lo.shape)))

    strip(outside - half * Z, outside + half * Z, normal)
    strip(back + half * Z, back - half * Z, -normal)
    strip(outside + half * Z, back + half * Z, Z)
    strip(back - half * Z, outside - half * Z, -Z)
    for i, d in [(0, -1), (-1, 1)]:
        q = V([outside[i], back[i]])[::d]
        strip(q - half * Z, q + half * Z, d * np.cross(Z, normal[i]))
    vp = []
    vn = []
    ff = []
    offset = 0
    for lo, hi, d in strips:
        m = len(lo)
        vp.extend((lo, hi))
        vn.extend((d, d))
        for j in range(offset, offset + m - 1):
            ff.extend([[j, j + 1, j + m], [j + m, j + 1, j + m + 1]])
        offset += 2 * m
    stone.p = np.concatenate(vp).astype("f")
    stone.n = np.concatenate(vn).astype("f")
    stone.f = V(ff, "i")


def fortified(s, y):
    s.piece("gatehouse")
    s.bay(False, 0, y, 8.49, -6.16, 10.77, 3.484, 0, 3.027, 1.891, 1.253, role="door")
    for j in range(16):
        x = -1.836 + j * 0.244
        s.beam([x, y - 1.818, 5.648 - 0.219 * (j % 2)], [x, y - 1.818, 8.422], 0.128, 0.168)
    for z in [5.886, 6.714, 7.541, 8.321]:
        s.beam([-1.914, y - 1.789, z], [1.914, y - 1.789, z], 0.146, 0.167, "iron")
    for j in range(3):
        s.bay(False, (j - 1) * 2.83, y - 1.817, 2.83, 8.411, 10.622, 0.356, 8.639, 9.438, 0.477, 1.28)
    for sign in (-1, 1):
        x = sign * 5.347
        s.piece("curtain")
        s.courses(
            False,
            min(x, sign * 27.22),
            max(x, sign * 27.22),
            y,
            -5.543,
            7.311,
            1.942,
            "ashlar",
            1.127,
            0.54,
        )
        for j in range(11):
            u = x + sign * (j * 1.908 + 1.944)
            s.block([u, y - 0.465, 7.883], [1.193, 0.969, 1.229], "ashlar")
        s.piece("drum_tower")
        r = 3.142
        # Vary courses without moving either end of the tower. Cut the side
        # faces to radii, so the head joints remain narrow around the curve.
        weights = np.random.default_rng([s.seed, 212, sign + 1]).uniform(0.74, 1.25, 36)
        z0 = -5.623
        n = 23
        tangent = np.tan(pi / n)
        for j, height in enumerate(weights * (36 * 0.539 / weights.sum())):
            z = z0 + 0.5 * height
            z0 += height
            radius = r + 0.365 * max(0, min(1, (0.776 - z) * 0.48))
            width = 2 * radius * tangent - 0.0052
            for i in range(n):
                a = 2 * pi * (i + 0.5 * (j % 2)) / n
                m = s.rng.choice(["ashlar", "ashlar", "stone", "chalk", "ashlar"])
                # Re-use block's tint stream before dressing the circular faces.
                s.block(V([0.0, 0.0, 0.0]), [1.012, width, height - 0.0052], m, 0.0016)
                segment(s.parts[-1], x, y, z, a, radius, height, n)
                s.joints.append((s.node, height, width, 0.0052))
        # Recessed lime core. Keep the random stream of the adjoining spans.
        state = s.rng.bit_generator.state
        s.spin(
            [x, y, 0],
            Z,
            [(-5.613, r + 0.802), (-1.304, r + 0.802), (0.776, r + 0.437), (13.732, r + 0.437)],
            "grout",
            92,
        )
        s.rng.bit_generator.state = state
        s.rod([x, y, 13.686], [x, y, 14.182], r + 0.721, "chalk", 32)
        for j in range(16):
            a = j * pi / 8
            c = V([x, y, 14.503]) + 3.263 * V([cos(a), sin(a), 0])
            s.block(c, [0.887, 0.807, 0.899], "ashlar", 0.032, rz(a))
        s.spin([x, y, 14.179], Z, [(0, 3.216), (0.249, 3.194), (5.771, 0.041)], "slate", 28)
        s.rod([x, y, 19.66], [x, y, 20.915], 0.052, "oak")
        a, b = np.meshgrid(np.linspace(0, 1, 22), np.linspace(-0.309, 0.309, 9))
        s.panel(
            np.stack(
                [
                    x + 2.213 * a,
                    y + 0.139 * a * np.sin(a * 8 + b),
                    20.468 + b + 0.13 * a * np.cos(a * 6),
                ],
                2,
            ),
            "rouge",
        )
    s.floor(-4.06, 4.06, 25.795, y + 5, 0, "stone", 0.651)


def bridge(s):
    s.piece("river")
    a, b = np.meshgrid(np.linspace(-39, 42, 269), np.linspace(-7, 36, 137))
    z = (
        -4.309
        + 0.039 * np.sin(a * 1.481 - b * 4) * np.cos(a * 0.526 + b * 3)
        + 0.014 * np.sin(b * 14 - a * 3)
    )
    s.panel(np.stack([a, b, z], 2), "river")
    for i in range(2):
        y = -6 if i == 0 else 32.356
        s.block([0, y, -2.231], [79, 14.542, 4.337], "grass")
        s.courses(False, -39, 39, 1.141 if not i else 25.194, -4.714, -0.056, 0.684, "flint", 1.238, 0.549)
    for j in range(12):
        x = (-1) ** j * s.vary(9.214, 24.523)
        tree(s, x, s.vary(-5, -1.66) if j < 5 else s.vary(31.374, 37.7), -0.143, s.vary(4.577, 8.34))
    s.piece("spans")
    for j in range(3):
        y = 5.321 + j * 7.748
        s.archway(True, y, 0, -3.614, 2.869, 5.837, 0.539, 1, -0.147)
    for j in range(4):
        y = 1.447 + j * 7.748
        s.courses(True, y - 1.005, y + 1.005, 0, -5.972, -3.61, 5.972, "stone", 1.114, 0.432)
        s.courses(True, y - 0.466, y + 0.466, 0, -3.617, -0.147, 5.773, "stone", 1.012, 0.421)
        for a in [-1, 1]:
            s.rod([2.862 * a, y, -5.239], [2.862 * a, y, -3.394], 1.014, "flint", 5)
            s.rod([2.862 * a, y, -3.394], [2.862 * a, y, -2.112], 1.014, "ashlar", 5, 0.051)
    s.floor(-2.948, 2.948, -4, 25.791, 0, "stone", 0.586)
    for side in [-1, 1]:
        x = side * 2.811
        s.courses(True, -1.486, 25.89, x, -0.188, 0.863, 0.456, "stone", 0.848, 0.327)
        for y in np.arange(-1.021, 25.873, 0.885):
            s.block([x, y, 0.904], [0.559, 0.882, 0.155], "chalk", 0.026)
    fortified(s, 27.61)
    for i in range(3):
        frame(s, [(i - 1) * 5.921, 38.53, -0.06], 0, 5.629, 81 + i)
    s.camera("river", [-31.224, 2.751, 1.723], [0.011, 16.813, 6.663], 78)
    s.camera("passage", [-1.611, 0.862, 1.603], [0.014, 28.949, 8.383], 81)
    s.camera("gate", [0.273, 18.687, 1.562], [0.036, 27.369, 3.267], 89)


def borough(s):
    s.crops = []
    if s.root == "bridge":
        bridge(s)
    else:
        town(s)
