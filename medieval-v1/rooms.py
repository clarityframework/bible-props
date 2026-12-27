"""One-bay halls and domestic interiors. All dimensions are metres."""

from colour import *
from countryside import meadow


def turn(s, start, p, R):
    for part in s.parts[start:]:
        part.p[:] = V(p) + part.p @ R.T
        part.n[:] = part.n @ R.T


def furniture(s, x, y, w, d, z=0.769):
    if d > 2.8:
        start = len(s.parts)
        furniture(s, 0, 0, d, w, z)
        turn(s, start, [x, y, 0], rz(pi / 2))
        return
    # pegged pair of trestles and running stretcher
    n = max(1, round(d / 0.238))
    for j in range(n):
        s.block(
            [x, y + ((j + 0.5) / n - 0.5) * d, z - 0.032],
            [w, d / n - 0.003, 0.064],
            "pine" if j % 3 else "cedar",
            0.006,
        )
    for a in [-1, 1]:
        u = x + a * (w / 2 - 0.115)
        s.block([u, y, z - 0.104], [0.092, d * 0.953, 0.083], "oak")
        for b in [-1, 1]:
            s.beam([u, y + b * d * 0.42, 0], [u, y + b * d * 0.262, z - 0.108], 0.074, 0.071, "oak")
        s.beam([u, y - d * 0.409, 0.187], [u, y + d * 0.409, 0.187], 0.064, 0.072)
        s.rod([u, y - 0.011, z - 0.128], [u, y + 0.011, z - 0.128], 0.025, "dark", 8)
    s.beam([x - w / 2 + 0.018, y, 0.218], [x + w / 2 - 0.018, y, 0.218], 0.081, 0.096, "cedar")


def jug(s, x, y, z, m="terracotta", r=1):
    c = V([x, y, z])
    profile = [
        (0, 0.049),
        (0.01, 0.053),
        (0.068, 0.093),
        (0.107, 0.097),
        (0.141, 0.083),
        (0.18, 0.045),
        (0.223, 0.042),
        (0.231, 0.051),
        (0.244, 0.05),
        (0.244, 0.039),
        (0.225, 0.035),
        (0.183, 0.036),
        (0.128, 0.076),
        (0.09, 0.083),
        (0.015, 0.033),
        (0.015, 0),
    ]
    s.spin(c, Z, V(profile) * r, m, 24)
    a = np.linspace(0, pi, 16)
    s.line(
        c
        + r
        * np.stack([0.06 + 0.075 * np.sin(a) - 0.019 * np.cos(a), a * 0, 0.162 + 0.058 * np.cos(a)], 1),
        0.011 * r,
        m,
        9,
    )
    s.ring(c + Z * 0.188 * r, Z, 0.044 * r, 0.003 * r, "reed")


def loaf(s, p, r=1):
    c = V(p)
    s.oval(c + Z * 0.049 * r, V([0.147, 0.099, 0.068]) * r, "reed", n=22, b=13, power=0.873)
    for u in [-0.48, 0, 0.48]:
        a = np.linspace(-0.72, 0.91, 10)
        s.line(
            c
            + np.stack([u * 0.139 + a * 0.024, a * 0.085, 0.059 + (0.06 - 0.043 * u * u) * np.cos(a)], 1)
            * r,
            0.004 * r,
            "parchment",
        )


def bowl(s, p, r=0.129, m="cedar"):
    s.spin(
        p,
        Z,
        V(
            [
                (0, 0.38),
                (0.06, 0.53),
                (0.37, 0.907),
                (0.591, 1),
                (0.616, 0.92),
                (0.402, 0.817),
                (0.178, 0.56),
                (0.148, 0),
            ]
        )
        * r,
        m,
        24,
    )


def codex(s, x, y, z, opened=False, full=False, m="rouge"):
    if not opened:
        s.block([x, y, z + 0.041], [0.241, 0.32, 0.071], "parchment", 0.007)
        for h in (0.007, 0.079):
            s.block([x, y, z + h], [0.265, 0.339, 0.014], m, 0.005)
        s.block([x - 0.124, y, z + 0.041], [0.021, 0.341, 0.078], m, 0.01)
        for v in (-0.115, 0.116):
            s.block([x, y + v, z + 0.088], [0.266, 0.021, 0.006], "brass", 0.001)
        return
    for side in [-1, 1]:
        p = V([x, y, z])
        s.block(p + [side * 0.137, 0, 0.012], [0.279, 0.403, 0.024], m, 0.009)
        start = len(s.parts)
        for j in range(10):
            s.block(
                [0.127 * side, 0, 0.029 + j * 0.0054],
                [0.254 + s.vary(-0.003, 0.006), 0.378 + s.vary(-0.003, 0.005), 0.006],
                "parchment" if j % 3 else "pale",
                0.001,
            )
        s.block([0.13 * side, 0, 0.082], [0.259, 0.379, 0.003], "linen", 0.0008)
        for a in [-0.103, 0.103]:
            s.box([side * 0.13 + a, 0, 0.08355], [0.001, 0.317, 0.0001], "saffron")
        for b in [-0.158, 0.158]:
            s.box([side * 0.13, b, 0.08368], [0.209, 0.0015, 0.00015], "rouge")
        # Left is a continuous verse fragment, right collects three excerpts.
        lines = (
            ["IN", "PRINCIPIO", "ERAT", "VERBVM", "ET", "VERBVM", "ERAT", "APVD", "DEVM"]
            if side < 0
            else ["EGO", "SVM", "LVX", "MVNDI", "PAX", "VOBIS", "FIAT", "LVX"]
        )
        if not full:
            lines = lines[:4]
        for j, t in enumerate(lines):
            v = 0.122 - j * 0.031
            s.box([side * 0.13, v - 0.012, 0.08361], [0.181, 0.00034, 0.0001], "reed")
            ii = len(s.parts)
            lettering(s, t, side * 0.13, 0, 0, len(t) * 0.0157, "ink" if j % 4 else "rouge")
            turn(s, ii, [0, v, 0.08427], rx(-pi / 2))
        for a in [-1, 1]:
            s.oval([0.13 * side + a * 0.104, 0.158, 0.08375], [0.005, 0.005, 0.0002], "gold", n=8, b=4)
        turn(s, start, p + Z * 0.002, ry(0.027 * side))
    s.block([x, y - 0.062, z + 0.091], [0.009, 0.487, 0.004], "rouge", 0.001)


def study(s, x, y, full=False):
    furniture(s, x, y, 1.586, 0.776)
    furniture(s, x, y - 0.721, 0.452, 0.377, 0.44)
    start = len(s.parts)
    s.block([0, 0, 0], [0.78, 0.55, 0.043], "oak")
    s.block([0, -0.253, 0.037], [0.781, 0.037, 0.048], "cedar")
    codex(s, 0, 0, 0.022, True, full)
    turn(s, start, [x, y, 0.853], rx(0.229))
    for side in [-1, 1]:
        s.prism(
            True,
            [(y - 0.237, 0.769), (y + 0.257, 0.769), (y + 0.257, 0.896)],
            x + side * 0.311,
            0.053,
            "oak",
        )
    for i in range(2):
        codex(s, x - 0.571, y + 0.132, 0.769 + i * 0.086, m=("blue", "rouge")[i])
    s.spin(
        [x + 0.507, y - 0.149, 0.769],
        Z,
        [
            (0, 0.046),
            (0.01, 0.054),
            (0.047, 0.054),
            (0.072, 0.028),
            (0.091, 0.034),
            (0.096, 0.023),
            (0.064, 0.021),
        ],
        "iron",
    )
    s.rod([x + 0.507, y - 0.149, 0.831], [x + 0.507, y - 0.149, 0.849], 0.022, "ink")
    c = V([x + 0.507, y - 0.149, 0.842])
    tip = c + V([0.086, 0.069, 0.306])
    s.rod(c, tip, 0.0027, "wax")
    for side in [-1, 1]:
        for i in range(21):
            u = i / 21
            a = c + (tip - c) * (0.386 + 0.614 * u)
            b = a + V([0.005 + side * 0.034 * sin(pi * u) ** 0.62, 0.011, 0.029])
            s.beam(a, b, 0.006, 0.003, "linen", 0)
    s.candle(x + 0.628, y + 0.152, 0.769, 0.251)


def bed(s, x, y, m, ward):
    s.block([x, y, 0.316], [1.039, 2.087, 0.156], "oak")
    for u in [-0.496, 0.496]:
        for v in [-1, 1]:
            s.block([x + u, y + v, 0.342], [0.097, 0.097, 0.684], "cedar")
            s.oval([x + u, y + v, 0.715], [0.062] * 3, "oak", n=12, b=6)
    s.block([x, y + 1, 0.618], [0.997, 0.074, 0.411], "cedar")
    s.oval([x, y, 0.459], [0.51, 0.959, 0.123], "linen", power=0.45)
    s.oval([x, y + 0.741, 0.626], [0.421, 0.206, 0.094], "cream", rz(s.vary(-0.079, 0.087)), power=0.637)
    a, b = np.meshgrid(np.linspace(-1.41, 1.411, 34), np.linspace(-1, 0.457, 40))
    edge = np.maximum(0, abs(a) - 0.96)
    h = (
        0.599
        + 0.012 * np.sin(12 * b + 4 * a)
        + 0.016 * np.sin(21 * b + a * 6)
        + 0.009 * np.sin(34 * a + b * 5)
        - 0.694 * edge
    )
    p = np.stack(
        [
            x + np.clip(a, -0.96, 0.96) * 0.548 + np.sign(a) * np.sqrt(edge) * 0.061,
            y + b + 0.019 * np.sin(5 * a + b),
            h,
        ],
        2,
    )
    s.panel(p, m)
    s.panel(p[34:37] + [0, 0, 0.002], "linen" if not ward else "blue")
    if ward:
        furniture(s, x + 0.895, y + 0.49, 0.513, 0.473, 0.57)
        jug(s, x + 0.897, y + 0.53, 0.57, "verdigris", 0.86)
        bowl(s, [x + 0.871, y + 0.339, 0.57], 0.074)


def barrel(s, x, y, z, r=0.337, h=0.878):
    for i in range(20):
        a = pi * i * 0.1
        q = np.linspace(-1, 1, 11)[:, None]
        t = V([a, a + 0.309])[None, :]
        radius = r * (1 - 0.166 * q * q)
        s.panel(
            np.stack([x + np.cos(t) * radius, y + np.sin(t) * radius, z + (q + 1) * 0.5 * h + t * 0], 2),
            "pine" if i % 3 else "cedar",
        )
    for u in [0.08, 0.211, 0.754, 0.937]:
        s.rod(
            [x, y, z + (u - 0.021) * h],
            [x, y, z + (u + 0.021) * h],
            r * (1 - 0.166 * (u * 2 - 1) ** 2) + 0.006,
            "iron",
            20,
        )
    s.rod([x, y, z + h - 0.044], [x, y, z + h - 0.014], r * 0.846, "oak", 20)


def light(s, along, c, y, w, H, r, sill, head):
    for sign in [-1, 1]:
        u, v = sorted([c + sign * w * 0.5, c + sign * r])
        s.span(along, u, v, y, -0.308, H, 0.441, "plaster")
        s.block(
            pos(along, c + sign * r, y, (sill + head) * 0.5),
            pos(along, 0.116, 0.502, head - sill),
            "oak",
        )
    s.span(along, c - r, c + r, y, -0.308, sill, 0.441, "plaster")
    s.span(along, c - r, c + r, y, head, H, 0.441, "plaster")
    for z in (sill, head):
        s.block(pos(along, c, y, z), pos(along, 2 * r + 0.313, 0.586, 0.147), "oak")
    s.block(pos(along, c, y, (sill + head) * 0.5), pos(along, 0.056, 0.094, head - sill), "oak")
    s.opening(along, c, y, sill, 2 * r, head - sill, "window")


def hall(s, w, d, H, timber):
    s.earth(-0.308)
    s.floor(-w - 0.242, w + 0.242, 0, d, 0, "soil" if s.root == "farm" else "stone", 0.548)
    s.piece("walls")
    m = "plaster" if timber else "ashlar"
    s.bay(False, 0, 0, 2.421, -0.308, H, 0.444, 0, 1.908, 0.712, arch=1, m=m, role="door")
    s.stairs_to(False, 0, -0.222, 2.392, 2)
    n = round(d / 2.662)
    for sign in [-1, 1]:
        if timber:
            light(s, False, sign * (w + 1.21) * 0.5, 0, w - 1.21, H, 0.428, 1.193, 2.251)
        else:
            s.bay(
                False,
                sign * (w + 1.21) * 0.5,
                0,
                w - 1.21,
                -0.308,
                H,
                0.444,
                1.174,
                2.094,
                0.428,
                arch=s.arch_ratio,
                m=m,
            )
        for j in range(n):
            y = (j + 0.5) * d / n
            if timber:
                light(
                    s,
                    True,
                    y,
                    w * sign,
                    d / n,
                    H,
                    0.539 if s.root == "farm" else 0.643,
                    0.887,
                    H - 0.441,
                )
            else:
                s.bay(
                    True,
                    y,
                    w * sign,
                    d / n,
                    -0.308,
                    H,
                    0.485,
                    0.887,
                    H - (1.271 if s.arch_ratio > 1 else 0.941),
                    0.643,
                    arch=s.arch_ratio,
                    m=m,
                    glass="plain",
                )
            s.beam([0, j * d / n, H + 1.98], [w * sign, j * d / n, H - 0.21], 0.155, 0.194)
            if timber:
                for a in (-1, 1):
                    s.block([sign * w, y + a * (d / n / 2 - 0.139), H * 0.5], [0.561, 0.142, H], "dark")
                s.block([sign * w, y, 0.766], [0.563, d / n, 0.113], "oak")
                if sign > 0:
                    for a in [-1, 1]:
                        s.block(
                            [w, y + a * 0.323, (H - 0.063 + 0.887) * 0.5],
                            [0.054, 0.63, H - 0.956],
                            "cedar",
                            0.01,
                        )
        s.block([sign * w, d * 0.5, H - 0.107], [0.42, d + 0.354, 0.257], "oak")
        for y in np.linspace(0, d, n + 1):
            s.beam([sign * w, y, H - 1.131], [sign * (w - 0.919), y, H - 0.197], 0.13, 0.142)
    for y in np.linspace(0, d, n + 1):
        s.block([0, y, H - 0.219], [2 * w + 0.515, 0.226, 0.239], "oak")
        s.block([0, y, H + 0.79], [0.167, 0.175, 2.058], "dark")
    s.courses(False, -w, w, d, -0.308, H, 0.46, m)
    if timber:
        for y in [0, d]:
            for x in [-w, -1.26, 1.26, w]:
                s.block([x, y, H * 0.5], [0.216, 0.566, H], "dark")
            for a in [-1, 1]:
                s.beam([a * 1.267, y, 0], [a * w, y, 0.995], 0.12, 0.572)
            s.block([0, y, H - 0.124], [2 * w + 0.338, 0.596, 0.215], "oak")
    s.piece("roof")
    s.roofline(
        0,
        -0.461,
        d + 0.461,
        H,
        w + 0.471,
        2.188,
        "thatch" if s.root == "farm" else "tile" if timber else "slate",
    )
    for y in [-0.397, d + 0.397]:
        s.beam([0, y, H - 0.094], [0, y, H + 2.214], 0.187, 0.194)
        for sign in [-1, 1]:
            s.beam([0, y, H + 2.182], [sign * (w + 0.445), y, H - 0.037], 0.154, 0.197, "dark")
    if s.root in ("merchant", "ward", "refectory"):
        s.piece("porch")
        s.roofline(
            0, -2.422, -0.281, 2.514, 1.72, 1.063, "slate" if s.root == "ward" else "tile", True, False
        )
        for a in (-1, 1):
            s.beam([1.42 * a, -2.12, -0.308], [1.42 * a, -2.12, 2.537], 0.227)
            s.beam([1.42 * a, -2.12, 1.729], [0.66 * a, -2.12, 2.432], 0.127)
            if s.root == "merchant":
                s.block([a * 2.149, -0.623, 0.867], [1.717, 0.922, 0.168], "cedar")
                for j in (-1, 1):
                    s.beam(
                        [a * 2.149 + j * 0.603, -0.873, -0.308],
                        [a * 2.149 + j * 0.603, -0.873, 0.86],
                        0.103,
                    )
            elif s.root == "ward":
                s.cross(a * 2.512, -0.327, 3.241, 0.593, "rouge")
        s.block([0, -2.12, 2.474], [3.251, 0.179, 0.182], "oak")
    if s.root == "farm":
        for a in (-1, 1):
            for y in np.arange(-0.436, d + 0.46, 0.076):
                s.rod(
                    [a * (w + 0.21), y, H + 0.248],
                    [a * (w + s.vary(0.541, 0.701)), y, H - s.vary(0.071, 0.209)],
                    0.073,
                    "thatch",
                    7,
                    0.032,
                )
        for j in range(16):
            x = -6.91 + j * 1.341
            if abs(x) < 1.51 or x > 7.05:
                continue
            s.beam([x, -3.903, -0.308], [x, -3.903, s.vary(0.491, 0.839)], 0.103, 0.099, "cedar")
        for sign in [-1, 1]:
            for z in [0.016, 0.42]:
                s.beam([sign * 1.68, -3.903, z], [sign * 6.54, -3.903, z], 0.097, 0.067, "pine")
    if s.root in ("school", "scriptorium"):
        s.cross(0, -0.52, H + 0.898, 0.934, "dark")
    meadow(s, w, d, -0.308)


def room(s):
    kind = s.root
    small = kind in ("farm", "merchant")
    w = 3.24 if small else 3.792
    d = dict(farm=6.781, merchant=7.45, dormitory=13.632, ward=12.495, refectory=11.712).get(kind, 8.296)
    H = 3.193 if small else 3.814
    hall(s, w, d, H, small or kind == "school")
    s.piece(kind + "_fitments")
    s.camera("inside", [w - 0.673, 0.543, 1.693], [-0.331, d * 0.631, 1.021], 81)
    s.camera("outside", [-9.136, -11.463, 2.125], [0, 2.71, 2.235], 63)
    if not small:
        inscription(
            s,
            "IN PRINCIPIO ERAT VERBVM" if kind == "scriptorium" else "PAX VOBIS",
            0,
            d - 0.273,
            H - 0.848,
            4.58 if kind == "scriptorium" else 2.548,
        )
    if kind == "scriptorium":
        for j in range(3):
            for i in [-1, 1]:
                study(s, i * 2.268, (j + 0.5) * d / 3 + 0.439, i < 0)
        for j in [-1, 1]:
            s.block([j * 0.91, d - 0.592, 1.152], [0.083, 0.564, 2.305], "oak")
        for layer in range(5):
            h = 0.159 + layer * 0.509
            s.block([0, d - 0.592, h], [1.883, 0.579, 0.067], "cedar")
            if layer < 4:
                for a in range(5):
                    for j in range(s.rng.integers(1, 5)):
                        codex(
                            s,
                            (a - 2) * 0.332,
                            d - 0.608,
                            h + 0.034 + 0.086 * j,
                            m=s.rng.choice(["blue", "rouge", "oak"]),
                        )
        s.camera("inside", [-0.915, 0.321, 1.62], [-1.835, 4.487, 1.006], 87)
        s.camera("folio", [-2.125, 0.989, 1.578], [-2.247, 1.871, 0.949], 52)
    if kind == "refectory":
        for side in [-1, 1]:
            for lane in range(2):
                x, y = side * 2.064, 3.296 + 4.127 * lane
                furniture(s, x, y, 0.886, 4.087)
                for a in [-1, 1]:
                    furniture(s, x + a * 0.752, y, 0.363, 4.011, 0.44)
                    for j in range(6):
                        v = y + (j - 2.5) * 0.65
                        bowl(s, [x + a * 0.265, v, 0.769], s.vary(0.112, 0.137))
                        if a < 0 and j % 2:
                            jug(s, x, v - 0.124, 0.769, r=0.866)
                        if a > 0 and j % 2 == 0:
                            loaf(s, [x, v, 0.769])
        furniture(s, 0, d - 1.063, 3.94, 0.694)
        s.cross(0, d - 0.371, 1.754, 0.79)
        s.camera("inside", [0.762, 0.561, 1.546], [-1.049, 6.932, 1.061], 89)
    if kind in ("ward", "dormitory"):
        ward = kind == "ward"
        for side in [-1, 1]:
            for j in range(4):
                y = (j + 0.5) * (d - 1.557) / 4 + 0.57
                bed(
                    s,
                    side * 2.126,
                    y,
                    ("cream" if j % 2 else "linen")
                    if ward
                    else ["wool", "blue", "wool", "sage"][(j + side) % 4],
                    ward,
                )
                if ward:
                    x = side * 2.114
                    s.cross(x, y + 1.139, 1.734, 0.367, "rouge")
                    s.block([x, y + 1.182, 1.502], [1.673, 0.071, 2.216], "linen")
                    for a in [-1, 1]:
                        s.beam([x + a * 0.837, y + 1.185, 0], [x + a * 0.837, y + 1.185, 2.707], 0.083)
                else:
                    s.block([side * 1.259, y - 0.485, 0.219], [0.437, 0.77, 0.438], "cedar")
                    s.block([side * 1.259, y - 0.485, 0.456], [0.458, 0.792, 0.064], "dark")
        s.camera("inside", [-0.516, 0.496, 1.529], [1.531, 6.815, 0.913], 89)
    if kind == "school":
        for j in range(4):
            for i in [-1, 1]:
                x, y = i * 1.418, 1.912 + j * 1.204
                furniture(s, x, y, 2.111, 0.339, 0.44)
                furniture(s, x, y + 0.386, 2.107, 0.371, 0.727)
                for u in [-0.611, 0.083, 0.656]:
                    b = V([x + u, y + 0.365, 0.731])
                    s.block(b, [0.253, 0.184, 0.023], "pine", 0.005)
                    s.box(b + 0.012 * Z, [0.219, 0.145, 0.004], "soot")
                    s.rod(b + [-0.094, -0.057, 0.017], b + [0.096, 0.011, 0.017], 0.006, "reed")
        s.block([0, d - 1.361, 0.123], [4.411, 1.833, 0.246], "oak")
        s.block([0, d - 1.482, 0.712], [0.821, 0.541, 0.937], "cedar")
        s.block([0, d - 1.577, 1.215], [1.035, 0.641, 0.079], "oak")
        codex(s, 0, d - 1.594, 1.263, True, True)
        s.candelabrum(s.vary(1, 1.38), d - 1.715, 0.246, 0.995)
    if kind == "merchant":
        for x in [-2.486, -1.74]:
            for j in range(4):
                barrel(s, x, 1.966 + 1.211 * j, 0)
        furniture(s, 0.497, 3.751, 3.116, 1.043)
        codex(s, 0.021, 3.526, 0.769, True, True, "blue")
        s.rod([1.268, 3.671, 0.769], [1.268, 3.671, 1.498], 0.022, "brass")
        s.spin(
            [1.268, 3.671, 0.769],
            Z,
            [(0, 0.168), (0.028, 0.166), (0.043, 0.043), (0.148, 0.024)],
            "brass",
        )
        s.beam([0.843, 3.671, 1.422], [1.698, 3.671, 1.422], 0.034, 0.022, "gold")
        for x in [0.874, 1.66]:
            for a in [0, 2.094, 4.189]:
                s.rod(
                    [x, 3.671, 1.421], [x + 0.157 * cos(a), 3.671 + 0.157 * sin(a), 0.982], 0.004, "reed"
                )
            bowl(s, [x, 3.671, 0.911], 0.152, "gold")
        for i in range(47):
            v = s.vary(-0.15, 0.148)
            z = 0.769 + (i % 5) * 0.004
            c = V([0.61 + 0.052 * (i // 5 % 4), 3.391 + 0.054 * (i // 20), z])
            s.rod(c, c + Z * 0.004, 0.021, "gold", 16)
        for x in [-1.415, 1.415]:
            s.block([x, d - 0.648, 0.873], [2.54, 0.714, 1.747], "oak")
            for j in range(5):
                for i in range(5):
                    c = V([x + (j - 2) * 0.48, d - 1.069, 0.23 + 0.319 * i])
                    s.block(c, [0.438, 0.136, 0.291], "cedar")
                    s.rod(c - 0.061 * Y, c - 0.127 * Y, 0.035, "brass")
        for a in range(5):
            for i in range(a, 5):
                c = V([2.252, 4.791 + i * 0.382 - a * 0.191, 0.194 + a * 0.33])
                s.rod(
                    c - 0.523 * X,
                    c + 0.523 * X,
                    0.188,
                    ["blue", "rouge", "sage", "wool", "linen"][i - a],
                    24,
                )
                s.rod(c - 0.529 * X, c - 0.519 * X, 0.071, "dark")
        s.camera("inside", [1.876, 0.618, 1.655], [0.106, 4.46, 1.009], 72)
    if kind == "farm":
        bed(s, 2.044, d - 1.383, "wool", False)
        furniture(s, -1.476, 2.977, 2.018, 0.933)
        furniture(s, -1.533, 2.198, 1.766, 0.317, 0.44)
        jug(s, -2.08, 3.048, 0.769)
        loaf(s, [-1.456, 2.838, 0.769])
        bowl(s, [-0.893, 2.918, 0.769])
        x, y = -1.066, d - 1.384
        for j in range(14):
            a = j * pi / 7
            s.block(
                [x + 0.786 * cos(a), y + 0.786 * sin(a), 0.103],
                [0.242, 0.326, s.vary(0.187, 0.258)],
                "flint",
                0.027,
                rz(a),
            )
        s.rod([x, y, 0.004], [x, y, 0.058], 0.694, "soot", 24)
        for j in range(12):
            a = j * pi / 6
            s.beam([x + 0.537 * cos(a), y + 0.537 * sin(a), 0.067], [x, y, 0.184], 0.087, 0.059, "dark")
        for a in [-1, 1]:
            s.beam([x + a * 0.942, y + 0.218, 0], [x, y + 0.218, 2.195], 0.081)
        s.beam([x, y - 0.964, 0], [x, y + 0.218, 2.169], 0.079)
        s.rod([x, y + 0.194, 2.079], [x, y, 0.819], 0.013, "iron")
        s.ring([x, y, 0.493], Y, 0.363, 0.018, "iron")
        s.spin(
            [x, y, 0.217],
            Z,
            [
                (0, 0.159),
                (0.11, 0.317),
                (0.281, 0.354),
                (0.386, 0.298),
                (0.402, 0.32),
                (0.412, 0.287),
                (0.327, 0.277),
            ],
            "iron",
        )
        barrel(s, -2.294, 1.122, 0)
        s.camera("inside", [2.459, 0.954, 1.617], [-1.211, 4.219, 1.007], 75)
    for shot, (eye, aim, fov, _) in s.shots.items():
        if shot != "outside":
            s.shots[shot] = (eye, aim, fov, -0.899 if not small else -0.691)
