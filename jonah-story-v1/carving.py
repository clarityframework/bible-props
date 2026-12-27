"""Original carved surfaces on limestone. All incisions are in geometry."""

import numpy as np

from mesh import Form
from works import A, add, grid, tau


# The head of a horizontal wedge is on the left. Coordinates count down from the top.
def signs(u, v):
    z = 0 * u

    def wedge(x, y, dx, dy, w=0.071):
        nonlocal z
        a = u - x
        b = v - y
        t = (a * dx + b * dy) / (dx * dx + dy * dy)
        d = abs(a * dy - b * dx) / np.hypot(dx, dy)
        cut = np.where(
            t < 0.26, w * (1 - 0.779 * t / 0.26), 0.025 * (1 - t) / 0.74 + 0.007
        )
        z = np.maximum(
            z,
            np.minimum(t * 56 + 1, (cut - d) / 0.022).clip(0, 1)
            * (0.016 + 0.013 * np.maximum(0, 1 - t * 3.4)),
        )

    for x in [0.353, 0.559, 0.765, 0.971]:
        wedge(x, 0.106, 0, 0.797, 0.116)
    for y in [0.301, 0.707]:
        wedge(0.035, y, 0.348, 0, 0.137)
    wedge(1.347, 0.25, 0.743, 0, 0.124)
    wedge(1.443, 0.486, 1.038, 0, 0.119)
    wedge(1.347, 0.766, 0.757, 0, 0.11)
    wedge(2.104, 0.138, 0, 0.823, 0.126)
    wedge(1.303, 0.489, 0.109, -0.124, 0.059)
    return z


def tablet(s, x, y, z):
    v, u = np.mgrid[-0.109:1.141:137j, -0.16:2.651:302j]
    depth = signs(u, v)
    f = Form("lime", 0.77)
    grid(
        f,
        np.stack([x + (u - 1.249) * 0.459, y + depth, z + (0.5 - v) * 0.459], 2),
        [0.786, 0.577, 0.321],
        True,
    )
    left = x + (-0.16 - 1.249) * 0.459
    right = x + (2.651 - 1.249) * 0.459
    low = z + (0.5 - 1.141) * 0.459
    high = z + (0.5 + 0.109) * 0.459
    profile = np.array(
        [[left, low], [right, low], [right, high], [left, high], [left, low]]
    )
    for a, b in zip(profile, profile[1:]):
        f.add(
            [
                [point[0], yy, point[1]]
                for point, yy in [(a, y), (b, y), (b, y + 0.033), (a, y + 0.033)]
            ],
            [[0, 2, 1], [2, 0, 3]],
            [0.786, 0.577, 0.321],
        )
    add(s, "Palace-logogram", f, True, 0.327)


def figure():
    y, x = np.mgrid[0:1:239j, 0:1:245j]
    h = 0 * x

    def oval(cx, cy, w, r, amp, base=0, angle=0):
        nonlocal h
        a = np.cos(angle)
        b = np.sin(angle)
        z = (
            1
            - (((x - cx) * a + (y - cy) * b) / w) ** 2
            - (((y - cy) * a - (x - cx) * b) / r) ** 2
        )
        h = np.maximum(h, np.where(z > 0, np.sqrt(z.clip(0)) * amp + base, 0))

    def rod(a, b, w, d, base=0):
        nonlocal h
        x0, y0 = a
        dx, dy = A(b) - a
        u = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        q = 1 - ((x - x0 - u * dx) ** 2 + (y - y0 - u * dy) ** 2) / w**2
        h = np.maximum(h, np.where(q > 0, base + d * np.sqrt(q.clip(0)), 0))

    # Body, far and near legs, hocks and feet.
    oval(0.486, 0.431, 0.311, 0.147, 0.128, 0.009)
    oval(0.238, 0.421, 0.123, 0.139, 0.121, 0.032)
    oval(0.696, 0.457, 0.132, 0.185, 0.14, 0.035, 0.291)
    for i, (x0, x1, x2) in enumerate(
        [
            (0.273, 0.341, 0.396),
            (0.196, 0.165, 0.091),
            (0.64, 0.564, 0.526),
            (0.748, 0.76, 0.752),
        ]
    ):
        d = 0.028 + 0.016 * (i % 2)
        rod((x0, 0.393), (x1, 0.218), 0.038, 0.064, d)
        oval(x1, 0.22, 0.041, 0.037, 0.078, d)
        rod((x1, 0.2), (x2, 0.084), 0.022, 0.067, d)
        rod((x2 - 0.021, 0.062), (x2 + 0.033, 0.062), 0.023, 0.042, d)
        rod((x2 - 0.019, 0.103), (x2 + 0.014, 0.087), 0.009, 0.079, d)
    rod((0.165, 0.431), (0.086, 0.344), 0.01, 0.043, 0.017)
    rod((0.088, 0.343), (0.068, 0.161), 0.012, 0.047, 0.014)
    oval(0.065, 0.154, 0.019, 0.061, 0.052, 0.024)
    # Sweep the wing across a single curved field so feather ridges remain continuous.
    along = np.clip((x - 0.095) / 0.557, 0, 1)
    top = 0.877 - 0.273 * along**1.36
    bottom = 0.601 - 0.267 * along**0.79
    span = (top - y) / (top - bottom)
    u = along + 0.126 * np.sin(span * 1.57)
    boundary = along - 0.034 - 0.228 * span**2
    margin = np.minimum(np.minimum(span, 1 - span), np.minimum(boundary, 1 - along))
    plumes = np.sin(np.pi * (10 * span + 0.39 * np.sin(u * 4.3))) ** 2
    distance = np.minimum(abs(u - 0.652), abs(u - 0.828))
    ridges = 0.023 * plumes - 0.025 * np.exp(-(distance**2) * 6000)
    texture = (
        0.009 * np.sin(51 * np.pi * u) ** 2 + 0.011 * np.cos(11 * np.pi * span) ** 2
    )
    height = (
        0.164 + 0.038 * np.sin(np.pi * span) + np.where(u < 0.655, ridges, texture)
    ) * np.clip(margin * 24, 0, 1) ** 0.44
    h = np.maximum(h, height)
    for j in range(11):
        oval(0.638 - 0.018 * j, 0.571 + 0.0127 * j, 0.023, 0.02, 0.043, 0.169)
    # Profile, stepped headdress and tiered curls.
    oval(0.725, 0.662, 0.087, 0.155, 0.131, 0.051, -0.19)
    oval(0.782, 0.772, 0.085, 0.099, 0.155, 0.071)
    oval(0.799, 0.643, 0.069, 0.118, 0.09, 0.119)
    for j in range(6):
        rod((0.748, 0.568 + 0.019 * j), (0.85, 0.553 + 0.019 * j), 0.008, 0.039, 0.182)
    oval(0.806, 0.675, 0.043, 0.015, 0.026, 0.202)
    oval(0.855, 0.737, 0.03, 0.048, 0.059, 0.183, 0.353)
    rod((0.757, 0.795), (0.851, 0.786), 0.011, 0.022, 0.216)
    oval(0.803, 0.768, 0.027, 0.013, 0.021, 0.203)
    oval(0.814, 0.767, 0.009, 0.011, 0.021, 0.213)
    oval(0.714, 0.745, 0.022, 0.042, 0.082, 0.115, 0.44)
    for j in range(3):
        oval(0.769, 0.845 + j * 0.033, 0.113 - 0.013 * j, 0.037, 0.098, 0.122, -0.041)
    oval(0.761, 0.928, 0.052, 0.031, 0.129, 0.068)
    roi = ((x - 0.792) / 0.084) ** 2 + ((y - 0.749) / 0.092) ** 2 < 1
    h -= np.where(
        roi,
        0.023 * np.exp(-(((y - 0.76) / 0.009) ** 2) - ((x - 0.808) / 0.026) ** 2),
        0,
    )
    rolls = np.sin(51 * np.pi * x) ** 2 + np.cos(47 * np.pi * y) ** 2
    h += np.where(
        (h > 0.129) & (y < 0.546) & (y > 0.341) & (x > 0.655), 0.0082 * rolls, 0
    )
    h += np.where(
        (x > 0.761) & (x < 0.847) & (y > 0.55) & (y < 0.662), 0.0091 * rolls, 0
    )
    return x, y, h


def guards(s, centers, y0, z0=0):
    x, y, h = figure()
    f = Form("chalk", 0.791)
    for i, c in enumerate(centers):
        t = (-1) ** i
        p = np.stack([c + t * (x - 0.5) * 3.092, y0 - h, z0 + y * 3.137], 2)
        grid(f, p, [0.55, 0.437, 0.344], t < 0)
    add(s, "Winged-guardians", f, True, 0.612)


def rosette(f, x, y, z, r, c):
    for j in range(8):
        a = j * tau / 8
        f.oval(
            [x + r * 0.652 * np.cos(a), y, z + r * 0.652 * np.sin(a)],
            [r * 0.208, r * 0.137, r * 0.205],
            c,
            8,
            5,
        )
    f.oval([x, y - 0.006, z], [r * 0.269, r * 0.22, r * 0.27], c, 9, 5)
