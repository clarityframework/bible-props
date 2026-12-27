"""Courtyard paving, worn joints and courtyard groups, measured in metres."""

import numpy as np
from form import ROOT
from PIL import Image

PERIOD = 17.28
PITCH = (PERIOD / 10, PERIOD / 12)
PEOPLE = 432


def maps():
    # Continuous UV in real coordinates across both triangles of the podium.
    # Stones are offset by half a course, mortar and worn margins have relief.
    rng = np.random.default_rng(189)
    n = 1440
    y, x = np.mgrid[:n, :n].astype("f") * (PERIOD / n)
    grain = rng.standard_normal((n, n), dtype="f")
    row = np.floor(y / PITCH[1]).astype(int)
    u = x / PITCH[0] + row % 2 * 0.5
    col = np.floor(u).astype(int) % 10
    wave = 0.0026 * np.cos(x * 17.7 + y * 5.25) + grain * 0.0026
    a = np.abs((u + 0.5) % 1 - 0.5) * PITCH[0]
    b = np.abs((y / PITCH[1] + 0.5) % 1 - 0.5) * PITCH[1]
    edge = np.minimum(a, b) + wave
    joint = np.clip((0.035 - edge) / 0.018, 0, 1)
    ochre = rng.uniform(0.918, 1.086, (12, 10))[row, col]
    streak = np.sin(x * 6.91 + y * 3.8 + np.sin(y * 6.91))
    surface = (1 - 0.412 * joint) * ochre + 0.022 * grain + 0.014 * streak - 0.067 * np.exp(-edge * 17)
    albedo = surface[:, :, None] * np.array([229.0, 221.0, 210.0])
    h = -0.006 * joint + 0.00037 * grain + 0.0007 * streak
    normal = np.stack(
        [*((np.roll(h, 1, k) - np.roll(h, -1, k)) * (0.5 * n / PERIOD) for k in [1, 0]), np.ones_like(h)],
        -1,
    )
    normal = 127.5 + 127.5 * normal / np.linalg.norm(normal, axis=2, keepdims=True)
    for label, arr in [("base", albedo), ("normal", normal)]:
        Image.fromarray(np.clip(arr, 0, 255).astype("B")).save(
            ROOT / "textures" / f"slabs_{label}.jpg", quality=94, subsampling=0
        )


def pilgrims(s):
    from forms import V, stone, cedar, figure, FLAT, pi

    rng = np.random.default_rng(458)
    palette = [
        stone * 0.45,
        cedar,
        V([0.168, 0.099, 0.037]),
        V([0.29, 0.087, 0.04]),
        V([0.07, 0.149, 0.136]),
        stone * 0.727,
        V([0.158, 0.141, 0.12]),
        V([0.405, 0.266, 0.094]),
    ]
    for j, color in enumerate(palette):
        tag = f"Courtyard visitor {j}"
        figure(s, tag, color, True)
        for side in [-1, 1]:
            s.ball(
                tag,
                [side * 0.081 - 0.056, side * 0.092, 0.049],
                [0.123, 0.063, 0.051],
                cedar * 0.467,
                n=6,
                k=FLAT,
            )
    people = []
    while len(people) < PEOPLE:
        x, y = rng.uniform([-123, -198], [117, 198])
        if rng.random() < 0.39:
            x = rng.choice([-81, -45, -17, 22, 56, 88]) + rng.normal(0, 2)
        theta = rng.uniform(-pi, pi)
        for m in range(rng.integers(2, 10)):
            u = x + np.cos(theta) * m * 1.2 + rng.normal(0, 0.89)
            v = y + np.sin(theta) * m * 1.2 + rng.normal(0, 0.86)
            if len(people) == PEOPLE:
                break
            if -115 < u < 89 and -51 < v < 51 or v < -201 or v > 198 or u > 118 or u < -123:
                continue
            if any((a - u) ** 2 + (b - v) ** 2 < 0.94**2 for a, b in people):
                continue
            people.append((u, v))
            scale = rng.uniform(0.779, 1.072)
            s.at(
                "Courtyard visitor " + str(rng.integers(len(palette))),
                [u, v, 0],
                theta + pi + rng.normal(0, 0.42),
                scale,
            )


if __name__ == "__main__":
    maps()
