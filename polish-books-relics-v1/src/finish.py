"""Local wear and tooling in the UV coordinates of the inherited relief."""

import numpy as np
from scipy.interpolate import LinearNDInterpolator
from mesh import unit


def patina(v):
    size = 512
    y, x = np.mgrid[:size, :size]
    x = (x + 0.5) / size * 2.12 - 1.06
    y = 1.06 - (y + 0.5) / size * 2.12
    top = v[: 208 * 101]
    assert top[:, 2].min() > 0.0022
    z = LinearNDInterpolator(top[:, :2], top[:, 2], fill_value=0.00244)(
        x * 0.0125, y * 0.0125
    )

    def line(*points, width=0.008):
        d = np.ones_like(x)
        for (a, b), (c, e) in zip(points, points[1:]):
            u, v = c - a, e - b
            t = np.clip(((x - a) * u + (y - b) * v) / (u * u + v * v), 0, 1)
            d = np.minimum(d, (x - a - t * u) ** 2 + (y - b - t * v) ** 2)
        return np.exp(-d / (width**2))

    cuts = line((0.085, 0.130), (0.154, 0.151), (0.235, 0.151), (0.312, 0.130))
    cuts += line(
        (0.143, 0.114),
        (0.191, 0.082),
        (0.236, 0.080),
        (0.298, 0.118),
        (0.238, 0.133),
        (0.186, 0.137),
        (0.143, 0.114),
    )
    cuts += np.exp(-(((x - 0.245) / 0.019) ** 2 + ((y - 0.11) / 0.025) ** 2))
    cuts += line((0.313, 0.120), (0.362, 0.063), (0.425, 0.023))
    cuts += line((0.329, -0.016), (0.300, -0.044), (0.351, -0.040))
    cuts += line((0.256, -0.147), (0.313, -0.154), (0.375, -0.145))
    cuts += line((0.215, -0.239), (0.305, -0.215))
    cuts += line(
        (-0.123, 0.096),
        (-0.117, 0.135),
        (-0.062, 0.132),
        (-0.015, 0.081),
        (-0.004, -0.015),
        (-0.037, -0.061),
        (-0.064, -0.044),
        (-0.104, 0.012),
        width=0.01,
    )
    cuts += line((-0.098, 0.081), (-0.077, 0.072), (-0.064, 0.017), (-0.051, 0.047))
    cuts += line(
        (-0.344, -0.169),
        (-0.223, -0.227),
        (-0.171, -0.196),
        (-0.112, -0.240),
        (0.038, -0.302),
        (0.218, -0.323),
        width=0.012,
    )
    cuts += line(
        (-0.30, -0.447), (-0.19, -0.492), (0.024, -0.406), (0.107, -0.45), width=0.014
    )
    for a in np.linspace(0.53, 3.45, 14):
        points = []
        for b in np.linspace(
            0.35 + 0.33 * np.cos(a * 24), 4.2 + 0.71 * np.sin(a * 9), 14
        ):
            radius = (0.021 + 0.0055 * b) * (1 + 0.12 * np.sin(a * 19))
            u = (
                (0.464 + 0.013 * np.sin(a * 8)) * np.cos(a)
                - 0.065
                + radius * np.cos(a + b)
            )
            w = (
                (0.464 + 0.012 * np.cos(a * 26)) * np.sin(a)
                + 0.144
                + 1.4 * radius * np.sin(a + b)
            )
            points.append((u, w))
        cuts += line(*points, width=0.012 + 0.003 * np.sin(11 * a))
    cuts += 0.42 * line(
        (-0.34, -0.37), (-0.197, -0.407), (-0.024, -0.362), (0.075, -0.402), width=0.014
    )
    cuts += 0.49 * line(
        (0.328, 0.255),
        (0.11, 0.333),
        (-0.098, 0.304),
        (-0.221, 0.221),
        (-0.286, 0.118),
        width=0.018,
    )
    cuts += 0.41 * line(
        (0.274, 0.265),
        (0.178, 0.283),
        (0.048, 0.292),
        (-0.105, 0.236),
        (-0.192, 0.118),
        width=0.016,
    )
    cuts = np.minimum(1, cuts)
    noise = np.random.default_rng(518).standard_normal(z.shape)
    relief = z - cuts * 0.000084 + noise * 0.0000021
    slope = np.gradient(relief, 0.0265 / size)
    a, b = slope[0], slope[1]
    n = unit(np.stack([-1.07 * b, 1.07 * a, np.ones_like(a)], axis=2))
    n[x * x + y * y > 1.016] = [0, 0, 1]
    light = np.clip(
        0.89
        - 0.22 * cuts
        - 0.09 * np.hypot(a, b)
        + noise * 0.059
        + 0.234 * np.clip(b, -1, 1)
        - 0.114 * np.clip(a, -1, 1),
        0.315,
        0.99,
    )
    return np.stack((light, light * 0.985, light * 0.95), axis=2) * 255, 127.5 * (1 + n)
