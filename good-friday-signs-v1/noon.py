"""Three continuous stages in sky irradiance. Lamps stay at constant power."""

from functools import lru_cache

import numpy as np

from mesh import V, X, Y, Z
from scene import Set, render, xyz


def light(t, level=2):
    if level not in (1, 2, 3) or not 0 <= t <= 120:
        raise ValueError("time / level")

    # Integral of a raised-cosine ramp / plateau / ramp in log exposure.
    def amount(u):
        u = min(40.0, max(0.0, u))
        if u > 38:
            return 38 - amount(40 - u)
        if u < 2:
            return 0.5 * u - np.sin(np.pi * u / 2) / np.pi
        return u - 1.0

    a = sum(amount(t - i * 40) * speed for i, speed in enumerate([0.019, 0.023, 0.026]))
    return float(np.exp(-a * (0.69, 0.918, 1.0)[level - 1]))


def flame(s, c, scale=1.0):
    a, z = np.meshgrid(np.linspace(0, 2 * np.pi, 21), np.linspace(0, 1, 18))
    r = 0.0158 * (np.sin(np.pi * z**0.591) ** 0.68) * (0.77 + 0.413 * (1 - z))
    local = xyz(r * np.cos(a) - 0.012 * z**2 + 0.004 * np.sin(5 * z), r * np.sin(a), z)
    s.grid(c + local * V([scale, scale, 0.091 * scale]), "flame", local)


def lamp(s, c):
    s.spin(
        c,
        Z,
        [
            (0, 0),
            (0, 0.064),
            (0.014, 0.091),
            (0.064, 0.133),
            (0.079, 0.138),
            (0.09, 0.121),
            (0.082, 0.07),
            (0.087, 0.063),
            (0.065, 0.053),
            (0.063, 0),
        ],
        "jar",
        34,
    )
    s.oval(c - X * 0.114 + Z * 0.063, [0.105, 0.051, 0.038], "clay")
    s.rod(c - X * 0.176 + Z * 0.086, c - X * 0.188 + Z * 0.119, 0.007, "pitch")
    s.ring(c + X * 0.132 + 0.079 * Z, Y, 0.056, 0.014, "jar", 18)
    s.ring(c + Z * 0.086, Z, 0.062, 0.005, "rim", 38)
    s.ring(c + Z * 0.061, Z, 0.13, 0.004, "rim", 38)
    fire = c - X * 0.188 + Z * 0.111
    flame(s, fire)
    return fire + 0.048 * Z


SHOT = ([1.31, -4.9, 1.195], [0.425, 2.5, 1.165], 32.0)
CLOSE = ([1.24, -3.37, 1.32], [1.887, -1.979, 1.1], 48.0)


def geometry(seed=87):
    s = Set(seed)
    rng = s.rng
    s.node = "terrace"
    for j in range(11):
        for i in range(-6, 7):
            s.block(
                [i * 0.96 + 0.32 * (j % 3), -5.9 + j * 0.947, -0.093],
                [0.96, 0.947, 0.186],
                rng.choice(["stone", "buff", "lime"]),
                0.017,
            )
    for j in range(2):
        for i in range(-6, 6):
            s.block(
                [i * 0.948 - 0.32 * (j % 2), 3.27, 0.143 + j * 0.286],
                [0.948, 0.533, 0.286],
                "stone",
                0.024,
            )
    for j in range(-8, 6):
        for side in [-1, 1]:
            for b in range(3):
                s.block(
                    [side * 4.316, j * 0.87, 0.16 + 0.32 * b],
                    [0.54, 0.87, 0.32],
                    "lime",
                    0.025,
                )
    s.node = "oil_light"
    for i in range(3):
        s.block([1.87, -1.83, 0.168 + 0.336 * i], [0.811, 0.82, 0.336], "stone", 0.031)
    s.block([1.87, -1.83, 1.055], [0.882, 0.889, 0.094], "pearl", 0.012)
    lights = [lamp(s, V([1.78, -2.0, 1.102]))]
    for i in range(3):
        x = -2.11 + 0.22 * i
        z = [0.91, 0.64, 0.877][i]
        c = V([x, 0.78 + 0.85 * i, 0])
        s.spin(
            c,
            Z,
            [
                (0, 0),
                (0, 0.154),
                (0.076, 0.199),
                (0.283, 0.291),
                (z * 0.72, 0.324),
                (z - 0.177, 0.235),
                (z - 0.09, 0.141),
                (z - 0.041, 0.136),
                (z - 0.026, 0.163),
                (z, 0.16),
                (z, 0.121),
                (0.37, 0.06),
            ],
            "jar",
            24,
        )
        for side in [-1, 1]:
            s.ring(c + X * 0.21 * side + (z - 0.149) * Z, Y, 0.093, 0.017, "clay", 20)
    s.node = "roofs"
    for x, y in [(-3.55, -2.54), (-3.55, 2.46), (3.67, 2.46)]:
        s.spin(
            V([x, y, 0]),
            Z,
            [
                (0, 0.37),
                (0.18, 0.373),
                (0.211, 0.347),
                (0.241, 0.301),
                (0.41, 0.243),
                (0.5, 0.235),
                (4.21, 0.202),
                (4.31, 0.31),
                (4.43, 0.31),
            ],
            "lime",
            28,
        )
    for side in [-1, 1]:
        s.block([side * 3.65, 0.26, 4.53], [0.356, 8.61, 0.416], "cedar", 0.02)
    for j in range(16):
        s.rod(
            [-4.36, -3.28 + j * 0.475, 4.86],
            [-2.4, -3.28 + j * 0.475, 4.86],
            0.093,
            "oak",
        )
    for j in range(6):
        for i in range(22):
            x = i * 5.29 - 55.6 + rng.uniform(-0.619, 0.619)
            y = 7.3 + j * 5.08 + rng.uniform(-1.0, 1.0)
            z0 = -5.47
            z = rng.uniform(0.06, 2.215) + j * 0.196 + 0.56 * np.sin(x / 6.419)
            w = rng.uniform(3.71, 5.03)
            h = rng.uniform(2.5, 4.07)
            mat = rng.choice(["pearl", "buff", "stone", "sandy"])
            s.block([x, y, (z + z0) * 0.5], [w, h, z - z0], mat, 0.04)
            s.block([x, y, z + 0.08], [w + 0.141, h + 0.171, 0.16], mat, 0.022)
            for k in [-1, 1]:
                s.block(
                    [x + k * w * 0.23, y - h * 0.5 - 0.006, z - 0.62],
                    [0.393, 0.023, 0.66],
                    "shade",
                    0.003,
                )
                s.block(
                    [x + k * w * 0.23, y - h * 0.5 - 0.071, z - 0.272],
                    [0.624, 0.162, 0.093],
                    "cedar",
                    0.012,
                )
                for a in [-0.078, 0, 0.078]:
                    s.block(
                        [x + k * w * 0.23 + a, y - h * 0.5 - 0.036, z - 0.62],
                        [0.023, 0.043, 0.666],
                        "pine",
                        0.003,
                    )
            if rng.random() < 0.21:
                s.block([x - 0.21, y, z + 0.66], [w * 0.706, h * 0.74, 1.32], "stone")
    for i in range(2):
        x = V([2.1 + 4 * i, 16 + 4 * i, -4])
        for j in range(16):
            for u in range(3):
                s.block(
                    x + X * 1.07 * (u - 1) + Z * ((j + 0.5) * 9.14 / 16),
                    [1.07, 3.38, 9.14 / 16],
                    "stone",
                    0.027,
                )
        for side in [-1, 1]:
            s.block(
                x + Z * 7.69 + X * side * 0.611 - Y * 1.704,
                [0.183, 0.039, 0.593],
                "shade",
            )
        s.block(x + Z * 8.57, [3.52, 3.682, 0.149], "sandy")
        s.block(x + Z * 9.225, [3.39, 3.56, 0.17], "lime")
        for j in range(5):
            for side in [-1, 1]:
                s.block(
                    x + X * (j - 2) * 0.69 + Y * side * 1.43 + Z * 9.6,
                    [0.461, 0.521, 0.58],
                    "stone",
                )
    for j in range(3):
        x, q = np.meshgrid(np.linspace(-276, 276, 204), np.linspace(0, 1, 13))
        y = 48 + j * 37 + q * 31
        top = (
            4.6
            + j * 7.7
            + np.sin(x * 0.063 + 0.2 * j) * (4.8 + j * 4)
            + np.sin(x * 0.23 + j) * 1.434
            + rng.uniform(-0.7, 0.7, x.shape)
        )
        s.grid(xyz(x, y, top * q - 1.17), "buff" if j == 0 else "slate")
    return s.pack(), SHOT, 8, lights, []


@lru_cache(1)
def layers(width=768, aa=2, ns=2, seed=87, close=False):
    geo, shot, _, lights, _ = geometry(seed)
    return tuple(
        render(
            geo,
            CLOSE if close else shot,
            hour,
            lights,
            width=width,
            aa=aa,
            ns=max(5, ns),
        )
        for hour in [8, 9]
    )
