"""Low hills, grass clumps, coppice and irregular approaches."""

from mason import *


def tree(s, x, y, z, h=6):
    s.piece("grove")
    p = V([x, y, z])
    a = s.vary(-0.31, 0.31)
    start = p + [a, 0.05, h * 0.421]
    s.rod(p, start, 0.034 * h, "dark", 9, 0.019 * h)
    for j in range(9):
        phi = j * 2.399 + a
        v = V([cos(phi), sin(phi), 0])
        tip = start + v * (h * s.vary(0.112, 0.246)) + h * Z * (0.097 + 0.351 * j / 9)
        mid = start + (tip - start) * 0.651 - v * 0.129
        s.rod(start, mid, h * 0.013, "oak", 7, h * 0.007)
        s.rod(mid, tip, h * 0.008, "oak", 6, h * 0.004)
        for l in range(4):
            cluster = tip + unit(s.rng.normal(size=3)) * h * 0.091
            s.rod(tip, cluster, h * 0.0054, "dark", 5, h * 0.002)
            mat = ["olive", "foliage", "sage", "green"][(l + j) % 4]
            r = s.vary(0.061, 0.103) * h
            s.oval(cluster, [r * 0.984, r * 0.853, r * 0.971], mat, rz(phi), 8, 5, 1.22)
            # Whorls of lanceolate leaves on a layered canopy, in a single batch.
            n = 67
            radial = unit(s.rng.normal(size=(n, 3)))
            center = cluster + radial * r * s.vary(0.92, 1.391, (n, 1))
            long = unit(radial + s.rng.normal(size=(n, 3)) * 0.61) * r * s.vary(0.21, 0.48, (n, 1))
            short = unit(np.cross(long, Y)) * r * s.vary(0.104, 0.232, (n, 1))
            anchor = cluster + radial * r * 0.59
            tips = center + long
            # Fold the blade about the midrib. The two flanks stay on
            # different sides even when the wind bends the tip back.
            mid = anchor + 0.667 * (tips - anchor)
            points = np.stack([anchor, mid - short, tips, mid + short], 1)
            faces = V([[0, 1, 2], [0, 2, 3]])[None] + np.arange(n)[:, None, None] * 4
            s.add(
                points,
                faces.reshape(-1, 3),
                mat,
                unit(np.broadcast_to((radial + Z * 0.73)[:, None, :], points.shape)),
            )


def blades(s, x, y, z, n=12, h=0.203, m="grass"):
    a = s.vary(0, 6.28, n)
    dx = np.stack([np.cos(a), np.sin(a), np.zeros(n)], 1)
    root = V([x, y, z]) + dx * s.vary(0.012, 0.082, (n, 1))
    w = np.cross(dx, Z) * s.vary(0.003, 0.021, (n, 1))
    tip = root + (dx * s.vary(0.09, 0.99, (n, 1)) + Z) * h * s.vary(0.29, 1.18, (n, 1))
    s.add(np.stack([root - w, root + w, tip], 1), np.arange(3 * n).reshape(-1, 3), m)


def meadow(s, w, L, z):
    s.piece("path")
    u, t = np.meshgrid(np.linspace(-1, 1, 17), np.linspace(0, 1, 46))
    x = u * (1.221 + 0.287 * np.sin(t * 16) + t) + t * t * 6.956 + 0.072 * np.sin(u * 8 + t * 57)
    s.panel(
        np.stack([x, -t * 39.52, z + 0.005 + 0.0018 * np.cos(u * pi * 2.5) - 0.010 * abs(u) ** 6], 2),
        "soil",
    )
    for j in range(1822):
        x, y = s.vary(-w - 6, w + 5), s.vary(-14, L + 5)
        if (abs(x) < w + 0.03 and y >= 0 and y < L) or (y < 0 and abs(x) < 1.75):
            continue
        blades(s, x, y, z, 8, s.vary(0.067, 0.376), s.rng.choice(["leaf", "green", "sage", "grass"]))
    for side in (-1, 1):
        for j in range(3):
            tree(s, side * s.vary(w + 3.56, w + 10), s.vary(0.268, L + 7), z, s.vary(4.136, 9.28))
        for j in range(8):
            s.oval(
                [side * s.vary(13, 48), s.vary(L + 18, L + 29), z - 1.451],
                s.vary(8.2, 16.4, 3) * [1.74, 1, 0.47],
                "olive",
                n=18,
                b=8,
            )
    if s.root == "construction":
        s.piece("stock")
        for i in range(7):
            for j in range(3):
                for layer in range(s.rng.integers(1, 4)):
                    s.block(
                        [8.358 + 0.942 * j, -8.12 + i * 0.674, z + 0.191 + 0.386 * layer],
                        [0.894, 0.632, 0.388],
                        s.rng.choice(["stone", "chalk", "ashlar"]),
                        0.039,
                        rz(s.vary(-0.031, 0.03)),
                    )
        for i in range(36):
            s.oval(
                [s.vary(8.52, 11.1), s.vary(-8.97, -8.57), z + 0.029],
                [s.vary(0.057, 0.195), 0.116, 0.084],
                "chalk",
                ry(s.vary(-1, 1)),
                6,
                3,
            )
        return
    if s.root not in ("romanesque", "gothic", "parish"):
        return
    for j in range(16):
        x = s.vary(-w - 6, -w - 2.076)
        y = s.vary(-3.26, L)
        size = s.vary(0.421, 0.98)
        s.cross(x, y, z + size * 0.6, size, "stone")

    s.piece("boundary")
    for side in (-1, 1):
        s.courses(
            True, -4, L + 4, side * (w + 1.77), z, z + 0.557, 0.459, "flint", unit=0.536, height=0.197
        )
        s.courses(
            False,
            2.4 if side > 0 else -w - 1.74,
            w + 1.74 if side > 0 else -2.4,
            -4,
            z,
            z + 0.55,
            0.46,
            "stone",
            unit=0.564,
            height=0.237,
        )
        s.courses(False, side * 2.3 - 0.31, side * 2.3 + 0.31, -4, z, z + 1.149, 0.653, "stone")
        s.block([side * 2.3, -4, z + 1.184], [0.772, 0.744, 0.12], "slate")
