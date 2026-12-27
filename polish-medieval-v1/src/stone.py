"""Assembled, true-size ashlar, piers and arched openings."""

from cast import *
from materials import GLASS


def ashlar(
    n, xc, axis, z, w, h, d=0.44, step=0.43, m="Lime", side=False, col=0.88, v=1
):
    count = max(1, round(h / step))
    if v == 1 and h > 2.9:
        step *= 1.48
        count = max(1, round(h / step))
    dh = h / count
    for j in range(count):
        a = xc - w / 2
        b = xc + w / 2
        while a < b - 0.035:
            length = (
                step * R(1.44, 2.56)
                if a > xc - w / 2 + 0.1 or j % 2 == 0
                else step * R(0.68, 1.279)
            )
            if b - a - length < step * 0.65:
                length = b - a
            t = R(-0.012, 0.012) if v > 1 else R(-0.004, 0.004)
            p = [a + length * 0.5, axis + t, z + (j + 0.5) * dh]
            dims = [length - 0.005, d, dh - 0.005]
            if side:
                p[:2] = p[1::-1]
                dims[:2] = dims[1::-1]
            box(
                n,
                p,
                dims,
                m,
                V(col) * R(0.77, 1.072),
                0.009 if v == 1 else 0.013,
                wear=0.41,
            )
            a += length
    p = [xc, axis, z + h * 0.5]
    dims = [w - 0.025, d - 0.084, h - 0.024]
    if side:
        p[:2] = p[1::-1]
        dims[:2] = dims[1::-1]
    box(n, p, dims, "Mortar", V(col) * 0.58, 0.003, wear=0)


def paving(x, y, w, d, v, unit=0.81):
    box(
        "Screed",
        [x, y, -0.146],
        [w + 0.207, d + 0.193, 0.139],
        "Mortar",
        0.338,
        0.002,
        wear=0,
    )
    m = round(d / unit)
    dy = d / m
    for j in range(m):
        a = x - w * 0.5
        b = x + w * 0.5
        while b > a + 0.025:
            length = unit * R(0.832, 1.54) if v >= 2 else unit * 1.156
            if b - a - length < 0.49 * unit:
                length = b - a
            box(
                "Floor",
                [a + length * 0.5, y - d * 0.5 + (j + 0.5) * dy, -0.052],
                [length - 0.005, dy - 0.005, 0.104],
                "Paving",
                R(0.463, 0.767),
                0.006,
                wear=0.323 if v > 1 else 0.149,
            )
            a += length


def pier(n, x, y, z, h, r, v):
    lathe(
        n,
        "Lime",
        [x, y, z],
        [
            (0.000001, 0),
            (r * 1.5, 0),
            (r * 1.5, 0.102),
            (r * 1.31, 0.122),
            (r * 1.361, 0.167),
            (r * 1.32, 0.195),
            (r, 0.228),
            (r * 0.94, h - 0.278),
            (r * 1.18, h - 0.241),
            (r * 1.24, h - 0.212),
            (r * 1.012, h - 0.188),
            (r * 1.417, h - 0.081),
            (0.000001, h - 0.081),
        ],
        0.855,
        22,
    )
    box(n, [x, y, z + h - 0.047], [r * 3.05, r * 3.05, 0.091], "Chalk", 0.85, 0.008)
    if v >= 2:
        for a in np.linspace(0, 2 * pi, 8, endpoint=False):
            p = V([x, y, z + h - 0.213])
            u = V([cos(a), sin(a), 0])
            v1 = V([-sin(a), cos(a), 0])
            hull(
                n,
                "Chalk",
                [
                    [
                        p + u * r * k + [0, 0, t] + v1 * s * r * 0.28 * b
                        for s in [-1.0, 0.0, 1.0]
                    ]
                    for k, t, b in [
                        (1.11, 0.015, 0.34),
                        (1.338, 0.067, 1),
                        (1.58, 0.118, 0.08),
                    ]
                ],
                0.88,
            )


def prism(n, m, a, b, d, c, side=False):
    # Closed voussoir between two cross-sections, extruded by the depth of the ring.
    p = np.float64(a)
    q = np.float64(b)
    if side:
        p = p[:, [1, 0, 2]]
        q = q[:, [1, 0, 2]]
    offset = np.array([d, 0, 0] if side else [0, d, 0]) * 0.5
    r0 = p - offset
    r1 = p + offset
    r2 = q + offset
    r3 = q - offset
    faces = [r0, r1[::-1]]
    for i in range(4):
        j = (i + 1) % 4
        faces.append([r0[i], r1[i], r1[j], r0[j]])
    if not np.allclose(p, q):
        raise ValueError("expected one profile")
    for face in faces:
        a, b, k, g = face
        if np.linalg.norm(np.cross(b - a, g - a)) < 1e-10:
            continue
        u = np.linalg.norm(b - a)
        w = np.linalg.norm(g - a)
        add(n, m, face, [(0, 1, 2), (0, 2, 3)], [[0, 0], [u, 0], [u, w], [0, w]], c)


def ring(n, xc, axis, z, r, d, band, v, side=False, point=1.0, top=None, m="Lime"):
    def coord(t, R):
        return V(
            [xc - R * cos(t), axis, z + R * (sin(t) + (point - 1) * (1 - abs(cos(t))))]
        )

    steps = 10 if r > 0.88 else 6
    for i in range(steps * 2):
        a, b = np.array([i + 0.009, i + 0.991]) * pi / (steps * 2)
        P = V([coord(a, r), coord(b, r), coord(b, r + band), coord(a, r + band)])
        prism(n, m, P, P, d, R(0.76, 0.989), side)
        if top:
            base = [coord(a, r + band), coord(b, r + band)]
            A, B = base
            P = V([A, B, [B[0], axis, top], [A[0], axis, top]])
            prism(n, "Lime", P, P, d * 0.739, R(0.679, 0.801), side)
        if v >= 2:
            f = lambda t: coord(t, r + band * 0.226) + [0, -d * 0.504, 0]
            a0 = f(a)
            a1 = f(b)
            if side:
                a0 = a0[[1, 0, 2]]
                a1 = a1[[1, 0, 2]]
            pole(n, "Chalk", a0, a1, band * 0.109, 0.902, 9)


def lace(n, axis, center, bottom, top, half, v, side=True):
    def p(a, z):
        return V([axis, center + a, z] if side else [center + a, axis, z])

    w = 2 * half
    nx = 6 if v == 1 else 12
    ny = round((top - bottom) / w * nx)
    for j in range(ny):
        for i in range(nx):
            x0 = -half + i * w / nx
            x1 = x0 + w / nx
            z0 = bottom + j * (top - bottom) / ny
            z1 = bottom + (j + 1) * (top - bottom) / ny
            k = (
                (4 if (i + j) % 2 else 0)
                if v == 1
                else [0, 6, 0, 2, 1, 0, 3, 1, 4, 0, 0, 1][(i + 3 * j) % 12]
            )
            if v > 1:
                dx = min(i, nx - 1 - i)
                if dx == 0:
                    k = 2 if j % 2 else 5
                elif dx == 1:
                    k = 1
                else:
                    a = i + 0.5 - nx / 2
                    b = (j + 1) % 9 - 4
                    r = np.hypot(a, b)
                    k = (
                        (2 if r < 1 else (1 if r < 2.5 else 0))
                        if r < 3.61
                        else (6 if i % 2 == j % 2 else 4)
                    )
            P = [p(x0, z0), p(x0, z1), p(x1, z1), p(x1, z0)]
            add(
                n,
                "Pane" + str(k),
                P,
                [[0, 1, 2], [2, 3, 0]],
                [[0, 0], [1, 0], [1, 1], [0, 1]],
                V(GLASS[k]) * R(0.543, 1.08),
            )
    for j in range(ny + 1):
        z = bottom + (top - bottom) * j / ny
        pole(
            "Cames",
            "Bronze",
            p(-half, z),
            p(half, z),
            0.014 if j % 4 == 0 else 0.007,
            0.136,
            5,
        )
    for i in range(nx + 1):
        x = -half + i * w / nx
        pole(
            "Cames",
            "Bronze",
            p(x, bottom),
            p(x, top),
            0.014 if i % 6 == 0 else 0.006,
            0.139,
            5,
        )


def wheel(x, y, z, r, v):
    center = V([x, y, z])
    num = 12

    def at(a, h, d=0):
        return center + [h * cos(a), d, h * sin(a)]

    for i in range(num):
        a = i * 2 * pi / num
        b = (i + 1) * 2 * pi / num
        for j, (h, k) in enumerate(
            zip([0, 0.154, 0.256, 0.619, 0.846], [0.154, 0.256, 0.619, 0.846, 1])
        ):
            t = ([2, 4, 0, 1, 0] if i % 2 else [2, 1, 0, 4, 1])[j] if v > 1 else 0
            pts = [at(a, h * r), at(a, k * r), at(b, k * r), at(b, h * r)]
            add(
                "RoseGlass",
                "Pane" + str(t),
                pts if h else pts[:3],
                [[0, 1, 2], [0, 2, 3]] if h else [[0, 1, 2]],
                [[0, 0], [0, 1], [1, 1], [1, 0]][: 4 if h else 3],
                GLASS[t],
            )
        pole("Spokes", "Chalk", at(a, 0.05, -0.088), at(a, r, -0.088), 0.038, 0.841, 10)
        if v >= 3:
            mid = (a + b) * 0.5
            for f, t in [(0.745, 2), (0.43, 1)]:
                p0 = at(mid, r * f, -0.085)
                radius = r * (0.127 if f > 0.7 else 0.086)
                for j in range(8):

                    def petal(k, R):
                        q = k * pi / 4
                        return p0 + V([cos(q), 0, sin(q)]) * radius * R

                    P = [
                        p0,
                        petal(j, 0.904 if j % 2 else 0.536),
                        petal(j + 1, 0.536 if j % 2 else 0.904),
                    ]
                    col = t if f > 0.7 else (2 if i % 2 else 1)
                    add(
                        "Ornaments",
                        "Pane" + str(col),
                        P,
                        [[0, 1, 2]],
                        [[0, 0], [1, 0], [0, 1]],
                        GLASS[col],
                    )
                loop("Tracery", p0, radius, 0.016, "Bronze", 0.146, [0, 1, 0], k=17)
        if v > 1:
            p = at((a + b) * 0.5, r * 0.742, -0.091)
            loop("Tracery", p, r * 0.189, 0.059, "Lime", 0.926, [0, 1, 0])
    for f in [0.24, 1.0, 1.07]:
        loop(
            "Tracery",
            [x, y - 0.089, z],
            r * f,
            0.042 if f < 1 else 0.105,
            "Lime",
            0.941,
            [0, 1, 0],
        )
