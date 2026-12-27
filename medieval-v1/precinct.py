"""Cloister, earth beds and treadwheel construction yard."""

from churches import *
from countryside import tree, blades


def well(s, x, y, z):
    s.piece("well")
    c = V([x, y, z])
    s.rod(c - Z * 0.04, c + Z * 0.015, 0.682, "water", 24)
    for j in range(4):
        r = 0.881 if j != 3 else 0.954
        for i in range(14):
            a = 2 * pi * (i + 0.5 * (j % 2)) / 14
            s.block(
                c + V([r * cos(a), r * sin(a), 0.124 + j * 0.246]),
                [0.323 if j == 3 else 0.275, 0.393, 0.239],
                "chalk" if j == 3 else "stone",
                0.021,
                rz(a),
            )
    for i in (-1, 1):
        s.block(c + [i * 1.149, 0, 1.458], [0.178, 0.224, 2.916], "oak")
        for sign in [-1, 1]:
            s.beam(c + [i * 1.149, 0, 1.976], c + [i * 1.149, sign * 0.711, 2.715], 0.087)
    s.rod(c + [-1.389, 0, 1.654], c + [1.493, 0, 1.654], 0.107, "cedar")
    s.beam(c + [1.454, 0, 1.652], c + [1.454, 0.227, 1.284], 0.068, 0.073, "iron")
    s.rod(c + [1.454, 0.227, 1.284], c + [1.688, 0.227, 1.284], 0.059, "cedar")
    for i in range(17):
        s.ring(c + [0.021 * i - 0.168, 0, 1.654], X, 0.117, 0.013, "reed", 21, 5)
    s.rod(c + [0, -0.118, 1.666], c + [0, -0.118, 0.695], 0.014, "reed")
    s.spin(
        c + [0, -0.118, 0.278],
        Z,
        [(0, 0), (0, 0.157), (0.38, 0.207), (0.394, 0.189), (0.025, 0.141), (0.025, 0)],
        "cedar",
        14,
    )
    for dz in [0.057, 0.318]:
        s.ring(c + [0, -0.118, 0.278 + dz], Z, 0.168 + dz * 0.133, 0.014, "iron")
    for side in (-1, 1):
        s.beam(c + [0, 0, 2.762], c + [side * 1.472, 0, 2.762], 0.151, 0.163, "oak")
        s.block(c + [0, 0.573 * side, 2.992], [3.047, 1.307, 0.182], "tile", 0.012, rx(-side * 0.479))
        for j in range(14):
            s.rod(
                c + [j * 0.218 - 1.433, 0, 3.382],
                c + [j * 0.218 - 1.433, 1.149 * side, 2.784],
                0.046,
                "terracotta",
                8,
            )


def crop(s, x, y, z, level):
    # Paired leaves with central ridge, from one reproducible stream.
    h = s.vary(0.153, 0.373)
    n = 9
    a = np.arange(n) * 2.397 + level
    radial = np.stack([np.sin(a), np.cos(a), np.zeros(n)], 1)
    lateral = np.cross(Z, radial)
    p = V([x, y, z])
    root = p + Z * 0.015 + radial * 0.014
    mid = p + Z * h * 0.576 + radial * 0.096
    tip = p + Z * h * s.vary(0.15, 1.25, (n, 1)) + radial * s.vary(0.082, 0.192, (n, 1))
    pts = np.stack([root, mid + lateral * 0.043, mid + Z * 0.023, mid - lateral * 0.043, tip], 1)
    tri = V([[0, 1, 2], [2, 1, 4], [0, 2, 3], [2, 4, 3]])[None] + 5 * np.arange(n)[:, None, None]
    s.add(pts, tri.reshape(-1, 3), ["sage", "leaf", "green", "olive"][level % 4])
    if level % 2:
        s.rod(p, p + Z * (h + 0.067), 0.005, "green", 4)
        s.oval(p + Z * (h + 0.059), [0.027, 0.022, 0.084], "blue" if level % 3 else "saffron", n=6, b=4)


def beds(s):
    s.piece("herbs")
    for j, x in enumerate([-4.23, -2.204, 2.204, 4.23]):
        for k, y in enumerate([-3.507, 3.507]):
            s.block([x, y, 0.06], [1.452, 3.674, 0.182], "soil")
            for sign in (-1, 1):
                s.block([x + sign * 0.754, y, 0.102], [0.066, 3.837, 0.252], "oak")
                s.block([x, y + sign * 1.872, 0.102], [1.459, 0.081, 0.252], "cedar")
            for i in range(48):
                crop(
                    s,
                    x + (i % 4 - 1.5) * 0.326 + s.vary(-0.062, 0.062),
                    y + (i // 4 - 5.5) * 0.291 + s.vary(-0.048, 0.048),
                    0.135,
                    j + k * 2,
                )
    for i in range(417):
        x, y = s.vary(-5.976, 5.976, 2)
        if abs(x) < 0.781 or abs(y) < 0.852 or abs(x) > 1.551 and abs(y) > 1.654:
            continue
        blades(s, x, y, -0.008, h=s.vary(0.088, 0.242), m="green")


def cloister(s):
    r = 6.0
    a = 9.416
    s.earth(-0.311)
    s.block([0, 0, -0.159], [12.221, 12.221, 0.299], "grass")
    s.floor(-0.788, 0.788, -6, -1.07)
    s.floor(-0.788, 0.788, 1.07, 6)
    for i in [-1, 1]:
        s.floor(min(i * 1.05, i * 6), max(i * 1.05, i * 6), -0.967, 0.967)
    for along in [False, True]:
        for side in [-1, 1]:
            axis = side * r
            p0 = r if along else a
            coord = sorted([axis, side * a])
            s.floor(*(coord + [-p0, p0] if along else [-p0, p0] + coord), size=0.819)
            s.piece("garth")
            for t in np.arange(-6, 6.01, 3):
                if along and abs(t) == 6:
                    continue
                x, y, z = pos(along, t, axis, 0)
                if abs(t) < 6:
                    for j in (-1, 1):
                        dx, dy, _ = pos(along, 0, j * 0.149, 0)
                        s.pier(x + dx, y + dy, 0, 2.211, 0.118, False, "ivory")
                    s.block([x, y, 2.184], pos(along, 0.441, 0.702, 0.123), "stone")
                else:
                    s.pier(x, y, 0, 2.211, 0.285)
            for j in range(4):
                u = -4.5 + 3 * j
                s.archway(along, u, axis, 2.211, 1.311, 0.527, 0.197, 1, 3.823)
                s.support("round_arch", 0, 2.211, 2.211)
            s.span(along, -6.293, 6.293, axis, 3.806, 4.078, 0.711, "chalk")
            s.piece("boundary")
            if not along and side == -1:
                s.bay(
                    False, 0, -a, 2 * a, -0.311, 5.317, 0.661, 0, 2.312, 1.173, 1, None, "ashlar", "door"
                )
                s.stairs_to(False, 0, -a - 0.332, 3.339, 2)
                for i in [-1, 1]:
                    s.pier(i * 1.446, -a - 0.371, 0, 2.312, 0.189)
                s.archway(False, 0, -a - 0.398, 2.312, 1.281, 0.398, 0.291, 1)
                inscription(s, "PAX VOBIS", 0, -a - 0.397, 4.287, 2.571)
                s.cross(0, -a, 5.786, 0.968, "stone")
                for x in (-6.659, 6.659):
                    tower(s, x, -a, 2.952, 6.482, 2.038, base=-0.311)
            else:
                for j in range(4):
                    u = -0.75 * p0 + j * p0 * 0.5
                    s.bay(
                        along,
                        u,
                        side * a,
                        0.5 * p0,
                        -0.31,
                        5.351,
                        0.611,
                        1.327,
                        2.42,
                        0.493,
                        1,
                        "plain",
                        "stone",
                    )
            s.piece("ambulatory")
            for u in np.arange(-p0 + 0.146, p0, 0.827):
                s.beam(pos(along, u, side * 5.79, 3.916), pos(along, u, side * a, 5.014), 0.153, 0.187)
            for j in range(14):
                t = (j + 0.5) / 14
                C = pos(along, 0, side * (5.704 + t * 3.755), 4.071 + t * 1.193)
                sz = pos(along, 2 * p0, 0.298, 0.108)
                R = ry(-side * 0.306) if along else rx(side * 0.306)
                s.block(C, sz, "slate", 0.013, R)
    beds(s)
    well(s, 0, 0, 0)
    for i in (-1, 1):
        tree(s, i * 11.356, -4.651, -0.312, 9.83)
        tree(s, i * 6.19, 11.05, -0.312, 8.252)
    s.camera("walk", [-7.862, -5.246, 1.627], [-6.773, 5.64, 1.814], 80)
    s.camera("herbs", [4.498, -5.853, 1.33], [2.057, -1.465, 0.697], 75)
    s.camera("well", [4.964, 1.981, 1.491], [0, 0, 1.609], 72)
    s.camera("gate", [-6.632, -21.187, 1.565], [0, -9.46, 3.472], 81)


def wheel(s, p):
    s.piece("treadwheel")
    c = V(p) + Z * 2.123
    r = 1.744
    for side in [-1, 1]:
        y = 0.718 * side
        for j in [-1, 1]:
            s.beam(c + [j * 0.897, y, -2.086], c + [0, y, 0.115], 0.214, 0.176)
        s.beam(c + [-1.18, y, -2.032], c + [1.18, y, -2.032], 0.241, 0.182, "dark")
        s.block(c + [0, y, 0], [0.458, 0.233, 0.453], "dark")
        axis = c + Y * 0.491 * side
        for i in range(36):
            a = 2 * pi * i / 36
            b = 2 * pi * (i + 1) / 36
            pt = lambda t: V([cos(t), 0, sin(t)])
            s.beam(axis + r * pt(a), axis + r * pt(b), 0.113, 0.161, "oak")
            s.beam(axis + (r - 0.187) * pt(a), axis + (r - 0.187) * pt(b), 0.11, 0.128, "cedar")
            s.rod(axis + pt(a) * r, axis + pt(a) * (r - 0.199), 0.026, "iron", 5)
            if i % 6 == 0:
                s.beam(axis, axis + (r - 0.126) * pt(a), 0.14, 0.138, "cedar")
                s.rod(
                    axis + (r - 0.177) * pt(a),
                    axis + (r - 0.177) * pt(a) + Y * side * 0.094,
                    0.029,
                    "iron",
                    7,
                )
            if side == 1:
                center = c + (r - 0.048) * pt(a)
                s.block(center, [0.192, 0.911, 0.287], "pine", 0.011, ry(-a))
                s.block(center - pt(a) * 0.118, [0.058, 0.872, 0.051], "dark", 0.007, ry(-a))
    s.rod(c - Y * 1.18, c + Y * 1.264, 0.142, "oak", 18)
    for j in range(17):
        s.ring(c + Y * (0.846 + j * 0.022), Y, 0.154, 0.013, "reed", 20, 5)
    s.piece("hoist")
    q = c + Y * 1.087
    foot = q + V([1.044, 0.178, -2.124])
    joint = q + V([1.044, 0.178, 4.794])
    end = joint + X * 3.17
    s.beam(foot, joint, 0.329, 0.371)
    s.beam(joint - X * 1.59, end, 0.218, 0.224)
    s.beam(joint - 2.079 * Z, end - 0.271 * X, 0.232, 0.211, "cedar")
    for side in (-1, 1):
        s.beam(foot + Y * side * 0.967, foot + 1.781 * Z, 0.173, 0.19)
    for point in (joint - X * 1.062, end - X * 0.147):
        s.rod(point - 0.165 * Y, point + 0.148 * Y, 0.181, "iron", 16)
    s.line(
        [
            q - X * 0.164,
            q - X * 0.164 + Z * 4.804,
            joint - 1.058 * X + 0.224 * Z,
            end + 0.199 * Z,
            end + 0.096 * X,
            end + 0.096 * X - 4.181 * Z,
        ],
        0.027,
        "reed",
    )
    stone = end + 0.096 * X - Z * 4.972
    s.block(stone, [1.297, 0.881, 0.629], "chalk", 0.044)
    for i in (-1, 1):
        s.line(
            [
                stone + Z * 0.813,
                stone + [i * 0.448, 0.471, 0.296],
                stone + [i * 0.448, 0.471, -0.346],
                stone + [i * 0.448, -0.469, -0.346],
                stone + [i * 0.448, -0.469, 0.303],
                stone + Z * 0.813,
            ],
            0.027,
            "reed",
        )


def works(s):
    nave(s, True)
    s.piece("scaffolding")
    for side in [-1, 1]:
        for row in [1.338, 2.452]:
            x = side * (7.391 + row)
            for j in range(10):
                y = -0.831 + 2.534 * j
                s.rod([x, y, -0.465], [x, y, 8.968 + s.vary(-0.31, 0.45)], 0.104, "oak", 9, 0.071)
                for h in [2.093, 4.786, 7.538]:
                    if j % 2 and j < 9:
                        s.beam([x, y, h - 2.423], [x, y + 2.536, h], 0.117, 0.103, "cedar")
                    s.ring([x, y, h - 0.127], Z, 0.117, 0.038, "reed", 9, 5)
                    if row < 2:
                        s.beam(
                            [x - 0.16 * side, y, h - 0.118],
                            [x + 1.218 * side, y, h - 0.118],
                            0.14,
                            0.171,
                        )
            for h in [2.093, 4.786, 7.538]:
                s.beam([x, -1.46, h + 0.907], [x, 22.68, h + 0.907], 0.089, 0.104, "dark")
                if row < 2:
                    for i in range(4):
                        s.block([x + 0.317 * side * i, 10.357, h], [0.307, 24.19, 0.091], "pine")
        for i in range(2):
            x = side * 9.76
            y = 3.4 + i * 7.082
            for u in (-1, 1):
                s.beam(
                    [x + side * 1.851, y + u * 0.366, -0.465],
                    [x, y + u * 0.366, 3.032],
                    0.079,
                    0.083,
                    "cedar",
                )
            for j in range(11):
                s.beam(
                    [x + side * (1.76 - 0.161 * j), y - 0.359, -0.284 + j * 0.304],
                    [x + side * (1.76 - 0.161 * j), y + 0.359, -0.284 + j * 0.304],
                    0.062,
                    0.068,
                )
    wheel(s, [-4.922, -6.241, -0.465])
    s.piece("lodge")
    for x in (2.71, 7.803):
        for y in (-8.043, -4.033):
            s.beam([x, y, -0.465], [x, y, 2.483], 0.176, 0.193)
    s.roofline(5.25, -8.376, -3.738, 2.487, 2.918, 1.423, "shingles")
    for x in np.arange(2.784, 7.879, 0.222):
        s.block([x, -4.119, 0.954], [0.215, 0.075, 2.814], "pine")
    for i in range(12):
        s.block(
            [s.vary(3.0, 7.26), s.vary(-4.619, -4.411), -0.264],
            [0.516, 0.46, 0.398],
            "stone",
            0.027,
            rz(s.vary(-0.47, 0.47)),
        )
    s.block([4.68, -6.869, -0.049], [2.731, 1.014, 0.825], "stone", 0.056)
    s.block([4.59, -6.741, 0.483], [1.828, 0.732, 0.24], "chalk")
    for i in range(7):
        s.block([4.59, -6.738, 0.633 + i * 0.051], [1.782, 0.606 - 0.037 * i, 0.05], "ivory", 0.012)
    s.rod([4.31, -7.199, 0.946], [4.941, -6.861, 0.946], 0.037, "oak")
    s.rod([4.831, -6.643, 0.985], [5.02, -7.028, 0.985], 0.123, "cedar", 9)
    for j in range(5):
        s.rod(
            [3.842 + 0.133 * j, -6.976, 0.978],
            [3.794 + 0.133 * j, -6.712, 0.981],
            0.021,
            "iron",
            6,
            0.012,
        )
    s.camera("outside", [-15.3, -24.79, 4.273], [0, 1.01, 6.36], 77)
    s.camera("crane", [-7.811, -12.269, 1.497], [-3.172, -5.123, 2.398], 75)
    s.camera("gear", [-7.348, -8.399, 1.538], [-4.854, -6.071, 1.382], 63)
    s.camera("lodge", [3.274, -9.553, 1.542], [4.993, -6.446, 0.731], 78)
    s.camera("scaffold", [-13.74, -6.219, 2.048], [-8.068, 5.074, 4.74], 72)


def precinct(s):
    if s.root == "cloister":
        cloister(s)
    else:
        works(s)
