"""Staggered files, planted contact phase and two-link legs. Local forward +X."""

from math import pi, cos, sin, sqrt
import numpy as np
from mesh import V, X, Y, Z, rx, ry, rz, unit
from ground import Set

SASH = ["rust", "dye", "flax", "taupe", "red", "indigo", "linen", "dyed", "teal", "old"]


def pennant(s, top, time, reverse=False):
    c = V(top)
    s.rod(c - Y * 0.39, c + Y * 0.39, 0.027, "brass", 7)
    for j in [-1, 1]:
        s.bulb(c + Y * (0.411 * j), [0.048] * 3, "brass", n=6)

    def patch(a, b, m):
        u, v = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(a, b, 6))
        nx = (
            -0.038
            - 0.239 * v
            + 0.077 * np.sin(6.46 * u - 2.94 * v + time * 4.5) * (0.172 + 0.917 * v)
        )
        p = np.stack(
            [nx, 0.357 * u, -0.815 * v + 0.057 * v * np.sin(3 * u + time * 4.5)], 2
        )
        s.panel(c + p, m)

    for a, b, m in [
        (0, 0.062, "gold"),
        (0.062, 0.81, "cloak"),
        (0.81, 0.89, "tallow"),
        (0.89, 1, "red"),
    ]:
        patch(a, b, m)
    for j in range(-6, 7):
        a = c + V([-0.274, 0.056 * j, -0.796 + 0.052 * sin(0.43 * j + time * 4.5)])
        s.rod(a, a - Z * 0.094 - X * 0.02, 0.011, "tallow", 4)


def apparel(s, hip, top, width, lower, upper, cloth, phase, drape=False):
    rings = []
    for j, (l, w) in enumerate(
        [
            (lower, width * 1.26),
            (0.31, width * 1.08),
            (0.62, width * 0.85),
            (0.93, width * 1.17),
            (1, width * 0.72),
        ]
    ):
        c = hip * (1 - l) + top * l
        a = np.linspace(0, 2 * pi, 19)
        frill = (1 + 0.075 * np.sin(a * 7 + phase * 0.38 + l * 3)) * (
            1 + 0.1 * (j == 0)
        )
        ring = c + np.stack(
            [
                np.cos(a) * frill * w * 0.746,
                np.sin(a) * frill * w,
                0.014 * np.sin(a * 3 + 2 * phase) * (1 - l),
            ],
            1,
        )
        if j == 0:
            ring[:, 0] += 0.071 * np.cos(phase) * np.sin(a)
            if drape:
                ring[:, 0] -= 0.039
        rings.append(ring)
    s.panel(rings, cloth, True)
    if drape:
        lo = V(rings[0])
        lo[:, 2] += 0.065
        s.panel(
            [
                rings[0],
                lo + np.column_stack([0.009 * np.cos(a), 0.012 * np.sin(a), a * 0]),
            ],
            upper,
            True,
        )


def traveller(s, style, seconds, soldier):
    # Role, body width and bundles are independent of personal scale.
    child = not soldier and style in (1, 8, 11)
    elder = not soldier and style in (3, 10, 14)
    h = 1 if soldier else 0.658 if child else 0.937 if elder else 1.0
    speed = 1.17 if soldier else 0.935
    cycle = 1.063 if soldier else 0.834 if child else 1.258
    turn = (seconds / cycle + (style * 0.381 if not soldier else style * 0.067)) % 1
    phase = turn * 2 * pi
    step = cycle * speed * 0.25
    breadth = h * (0.17 + 0.018 * (style % 4))
    base = h * (0.806 + 0.018 * (style % 3))
    gait = 0.041 * (1 - cos(2 * phase))
    hip = V([0, 0.022 * sin(phase), base + gait * h])
    tilt = 0.064 if soldier else 0.224 if elder else 0.122 if style % 2 else 0.062
    top = hip + h * V([tilt, 0.019 * cos(phase), 0.526 - 0.21 * tilt])
    wrap = SASH[style % len(SASH)]
    tunic = (
        ["rust", "cloth", "dyed", "dye", "flax", "cloak", "smalt"][style % 7]
        if soldier
        else wrap
    )
    skin = ["skin", "hide", "baked"][style % 3]
    shade = "old" if elder else "ebony" if style % 3 else "oak"
    # Feet are locked in world coordinates on the first half of the gait.
    for i in (-1, 1):
        t = (turn + (0.5 if i == 1 else 0)) % 1
        u = max(0, t * 2 - 1)
        x = step * (1 - 4 * t + 4 * u * u * (3 - 2 * u))
        z = 0.128 * h * (sin(pi * u) ** 2)
        foot = V([x, i * 0.11 * h, z])
        ankle = foot + Z * 0.074 * h
        root = hip + Y * (i * 0.091 * h)
        d = ankle - root
        L = 0.438 * h
        bend = unit(np.cross(Y, d) * -1)
        knee = (root + ankle) * 0.5 + bend * sqrt(max(0, L * L - np.dot(d, d) * 0.25))
        s.rod(root, knee, 0.086 * h, tunic, 6, 0.069 * h)
        s.rod(knee, ankle, 0.066 * h, skin, 6, 0.041 * h)
        s.bulb(
            foot + V([0.036, 0, 0.052]) * h,
            V([0.135, 0.058, 0.052]) * h,
            "oak",
            n=6,
            q=0.82,
        )
        if soldier or elder:
            s.rod(ankle, ankle + 0.29 * (knee - ankle), 0.055 * h, "hide", 7, 0.064 * h)
    apparel(
        s,
        hip,
        top,
        breadth,
        -0.418 if soldier else -0.733 if child else -0.975,
        "flax",
        tunic,
        phase,
        not soldier,
    )
    neck = top + V([0.027, 0, 0.103]) * h
    head = neck + V([0.022, 0, 0.113]) * h
    s.rod(top - Z * 0.058 * h, neck, 0.068 * h, skin, 8)
    s.bulb(head, V([0.111, 0.092, 0.137]) * h, skin, n=9)
    s.bulb(head + V([0.101, 0, -0.004]) * h, V([0.032, 0.026, 0.042]) * h, skin, n=6)
    s.bulb(head + V([-0.031, 0, 0.052]) * h, V([0.115, 0.108, 0.095]) * h, shade, n=8)
    if soldier:
        metal = "pewter" if style % 4 else "brass"
        s.bulb(head + Z * 0.089, [0.139, 0.132, 0.119], metal, n=9)
        s.rod(head + Z * 0.035, head + Z * 0.054, 0.154, metal, 10, 0.148)
        s.box(head - X * 0.108 - Z * 0.018, [0.051, 0.219, 0.151], metal)
        s.rod(hip + Z * 0.092, top - Z * 0.021, 0.164, "iron", 9, 0.218)
        for j in range(3):
            c = hip + Z * (0.134 + 0.076 * j) + X * (0.014 * j)
            s.rod(c, c + Z * 0.061, 0.183 + j * 0.009, metal, 10, 0.18 + j * 0.009)
        if style % 4 == 2:
            s.rod(head + Z * 0.198, head + Z * 0.28, 0.042, tunic, 7, 0.093)
    elif elder or style % 4:
        scarf = "linen" if style % 2 else SASH[(style + 4) % 10]
        s.bulb(
            head + V([-0.014, 0, 0.07]) * h, V([0.146, 0.135, 0.103]) * h, scarf, n=10
        )
        s.bulb(
            head + V([-0.114, 0, -0.059]) * h, V([0.081, 0.128, 0.194]) * h, scarf, n=8
        )
    belt = 0.73 * hip + 0.27 * top
    s.bulb(belt, V([0.192, breadth * 1.27, 0.034]) * h, "cedar", n=8)
    carry = not soldier and not child and not elder
    if carry:
        c = top + V([-0.279, 0, -0.019])
        shape = V([0.202, 0.229, 0.154 + 0.061 * (style % 3)])
        s.bulb(c, shape, SASH[(style + 5) % 10], ry(-0.36), 14, 0.78)
        if style % 3 == 1:
            s.ring(c + Z * shape[2], Z, 0.077, 0.017, "pine", 12, 5)
            s.bulb(
                c + Z * (shape[2] + 0.038), [0.156, 0.163, 0.11], "linen", n=9, q=0.8
            )
        for k in [-1, 1]:
            p = c + Y * 0.125 * k
            s.line(
                [
                    p - X * 0.18 - Z * 0.16,
                    p - X * 0.203,
                    p + Z * shape[2],
                    top + Y * 0.153 * k + Z * 0.033,
                    hip + Y * 0.122 * k + X * 0.183,
                ],
                0.021,
                "hide",
                6,
            )
        if style % 3 != 1:
            s.bulb(c - X * 0.163 + Z * 0.12, [0.077, 0.278, 0.085], "pale", n=10)
    for i in [-1, 1]:
        shoulder = top + h * V([0, i * breadth, -0.047])
        s.bulb(shoulder, V([0.116, 0.082, 0.098]) * h, metal if soldier else tunic, n=7)
        if soldier:
            grip = hip + V([0.23, 0.302 * i, 0.22 if i < 0 else 0.079])
        elif elder and i == 1:
            grip = hip + V([0.38, 0.246, 0.204])
            swing = max(0, turn * 2 - 1)
            pivot = step * (1 - 4 * turn + 4 * swing * swing * (3 - 2 * swing))
            tip = V([0.44 + pivot, 0.252, 0.063 * sin(pi * swing) ** 2])
            grip[0] += 0.29 * pivot
            s.rod(tip, grip + unit(grip - tip) * 0.244, 0.02, "oak", 6, 0.024)
        elif carry and i == 1:
            grip = top + V([0.16, i * 0.164, -0.11])
        else:
            grip = hip + h * V(
                [0.116 + 0.237 * i * cos(phase), i * 0.263, -0.073 + 0.075 * cos(phase)]
            )
        elbow = shoulder + (grip - shoulder) * 0.61 + V([-0.115, i * 0.046, -0.105]) * h
        s.rod(shoulder, elbow, 0.092 * h, tunic, 7, 0.069 * h)
        s.rod(elbow, grip, 0.058 * h, skin, 6, 0.037 * h)
        s.bulb(grip, V([0.058, 0.047, 0.067]) * h, skin, n=6)
        if not soldier:
            continue
        if i > 0:
            # Curved rectangular shield with raised rim and umbo.
            centre = grip + Y * 0.075 - X * 0.141 + Z * 0.023
            a, z = np.meshgrid(np.linspace(-1, 1, 7), [-0.476, -0.426, 0.426, 0.476])
            p = np.stack([0.328 * a, -0.132 * a * a, z], 2)
            s.panel(centre + p, ["dye", "storm", "cloak", "rust"][style % 4])
            for j in (0, -1):
                s.line(p[j] + centre, 0.017, "brass", 5)
                s.line(p[:, j] + centre, 0.017, "brass", 5)
            s.bulb(centre + Y * 0.018, [0.109, 0.071, 0.105], "brass", n=7)
        else:
            axis = unit(
                V([-0.136 + 0.081 * (style % 4) + 0.065 * sin(phase), -0.035, 1])
            )
            peak = grip + axis * (2.18 if style == 0 else 1.39 + 0.078 * (style % 6))
            s.rod(grip - axis * 0.849, peak, 0.021, "pine", 6, 0.014)
            s.rod(peak, peak + axis * 0.261, 0.048, "silver", 5, 0.001)
            if style == 0:
                pennant(s, peak, seconds)


def muster(s, key, t, count):
    military = key in ("march", "ranks")
    speed = 1.17 if military else 0.935
    sizes = 23 if military else 15
    signatures = set()
    for i in range(count):
        file = i % 5 if key == "march" else 0
        rank = i // 5 if key == "march" else i
        style = (
            (rank * 7 + file * 5 + rank // 7) % sizes
            if military
            else (rank * 4 + rank // 5) % sizes
        )
        if key == "march" and rank % 13 == 1 and file == 2:
            style = 0
        used = {s.actors[-1][1]} if i else set()
        if key == "march" and i >= 5:
            used.add(s.actors[i - 5][1])
        while style in used:
            style = (style + 1) % sizes
        node = ("file-" if military else "road-") + str(style)
        if style not in signatures:
            s.node = node
            traveller(s, style, t, military)
            signatures.add(style)
        if key == "march":
            origin = V(
                [
                    -51.7
                    + 1.251 * rank
                    + 0.133 * file
                    + 0.04 * sin(i * 27.3)
                    - speed * t,
                    (file - 2) * 1.37 + 0.117 * cos(i * 1.317),
                    0,
                ]
            )
        elif key == "flight":
            origin = V(
                [
                    -29 + 1.34 * rank + 0.19 * sin(i * 8.2) - speed * t,
                    1.76 * sin(rank * 0.218) + 0.31 * cos(i * 4.1),
                    0,
                ]
            )
        else:
            origin = V([-12.9 + 1.47 * rank - speed * t, -6.15 + 0.117 * sin(i), 0])
        yaw = pi
        size = 0.959 + 0.082 * ((i * 0.61803) % 1)
        origin[0] -= speed * t * (size - 1)
        s.place(node, origin, yaw, size)
        s.actors.append((i, style, origin.tolist(), yaw, size))
    s.node = key
    return s
