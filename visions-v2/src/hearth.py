"""Fire rising from separate fuel pockets, following each step and the water."""

from plumes import *
from functools import lru_cache

CINDERS = 25
CORE = 26
AIR = 20
LIGHT = 21


def plumage(s, name, center, radii, tint=IVORY, k=AIR):
    # A translucent volume proxy for generic GLB readers. The ray integrator
    # evaluates the actual continuous radial density independently of view.
    for r in (0.13, 0.29, 0.53, 0.81, 1.18, 1.68, 2.27):
        a, b = np.meshgrid(lin(0, 2 * pi, 34), lin(-1.5707, 1.5707, 21))
        p = xyz(cos(a) * cos(b), sin(a) * cos(b), sin(b))
        p *= r * V(radii)
        s.grid(
            name,
            k,
            p + center,
            b * 0 + 0.79 * np.exp(-r * r * 1.33),
            a,
            tint,
            phase=False,
        )


def tongue(s, rng, name, pos, h, width, drift, fire=FLOW):
    a, t = np.meshgrid(lin(0, 2 * pi, 7), lin(0, 1, 10))
    phase = rng.uniform(0, 2 * pi)
    t2 = t * t
    w = (0.847 + 0.36 * sin(2 * a + 0.8 * t + phase)) * (
        0.49 + 0.94 * sin(pi * t) ** 0.7
    ) * (1 - t) ** 0.814 + 0.018
    x = width * (
        w * cos(a) + t * 0.619 * sin(9.21 * t + phase) + t2 * 0.879 * cos(phase)
    )
    y = width * (0.765 * w * sin(a) + 0.51 * sin(7.311 * t + phase) * t) - drift * (
        t**1.273
    )
    z = t * h
    # Height in the red channel, fuel value in the second. Both remain
    # meaningful warm colours in a standard viewer with no custom shader.
    v = 0.042 + rng.uniform(0, 0.162)
    color = xyz(1 - 0.684 * t, 0.035 + v * (1 - t), 0.004 + (1 - t) * 0.012)
    s.grid(name, fire, xyz(x, y, z) + pos, a, t, color)


def root(y):
    j = np.clip(np.floor((y - 0.565) / 0.2075), 0, 7)
    return -0.062 if y < 0.565 else 0.35 + j * 0.291


def channel(y):
    mid = (0.183 - 0.066 * min(0, y)) * sin(0.671 * y)
    w = (0.612 - 0.055 * min(0, y)) * (0.932 + 0.175 * cos(y * 1.107))
    return mid, w


def torrent(s):
    rng = np.random.default_rng(4143)
    lengths = []
    # Five low plaits weave through one another. They leave channels of water.
    for j in range(5):
        a, y = np.meshgrid(lin(0, 2 * pi, 9), lin(-22, 2.147, 466))
        mid = (0.183 - 0.066 * np.minimum(0, y)) * sin(0.671 * y)
        w = (0.612 - 0.055 * np.minimum(0, y)) * (0.932 + 0.175 * cos(y * 1.107))
        h = 3.916 * y + 3.788 * j
        lo = np.maximum(0.0, np.minimum(8.0, (y - 0.444) / 0.2075))
        z = np.maximum(-0.063, 0.045 + 0.296 * lo)
        z = np.where(y < 0.35, -0.063, z)
        width = w * (0.043 + 0.019 * cos(y * 4.93 + j) + 0.016 * sin(y * 13 + j))
        x = (
            mid
            + w * ((j - 2) * 0.366 + 0.156 * sin(2 * y + j) + 0.068 * cos(h))
            + width * cos(a)
        )
        p = xyz(
            x,
            y,
            z
            - 0.043
            + 0.031 * sin(a)
            + 0.046 * sin(h + 0.724 * cos(x * 4.23))
            + 0.027 * cos(y * 10.0 + j * 1.431),
        )
        c = 0.36 + 0.129 * sin(3 * y + j * 4.254) + 0.107 * cos(h + a)
        s.grid("Rivulets", CORE, p, a, y, xyz(c, 0.119 * c, 0.009 * c))
    # Distinct curved tongues, denser at each lip, all measured from their own base.
    for j in range(875):
        y = rng.uniform(-19.86, 0.549) if j < 702 else rng.uniform(0.565, 2.178)
        mid, w = channel(y)
        lane = rng.integers(0, 5)
        x = mid + w * (
            (lane - 2) * 0.366
            + 0.156 * sin(2 * y + lane)
            + 0.068 * cos(3.916 * y + 3.788 * lane)
            + rng.normal(0, 0.072)
        )
        z = root(y)
        h = np.clip(
            0.215
            + 0.486 * rng.random() ** 2.2
            + 0.073 * (1 + sin(2.76 * y + x * 3.11)),
            0.2,
            0.797,
        )
        width = rng.uniform(0.031, 0.117) * (0.51 + 1.34 * h)
        tongue(s, rng, "Torrent", [x, y, z], h, width, rng.uniform(0.013, 0.325) * h)
        lengths.append(h)
    # Combustion rolls over each vertical step.
    for j in range(8):
        edge = 0.565 + j * 0.2075
        for i in range(23):
            x = rng.uniform(-0.486, 0.517)
            y = edge - rng.uniform(0.042, 0.122)
            h = rng.uniform(0.392, 0.62)
            tongue(
                s,
                rng,
                "Cascade",
                [x, y, root(edge + 0.02) - 0.365],
                h,
                rng.uniform(0.038, 0.086),
                -0.066,
            )
    # Disconnected arcs with rising licks. No hub and no metal spokes.
    for sign in (-1, 1):
        base = V([sign * 1.618, 1.793, 2.675])
        for j in range(7):
            th, t = np.meshgrid(lin(0, 2 * pi, 6), lin(0.011, 2 * pi, 103))
            phase = j * 2.576
            rad = (
                0.668
                + (0.033 + 0.026 * cos(t * 6 + phase)) * sin(th)
                + 0.051 * sin(phase + t * 4)
                + 0.042 * cos(8 * t + phase)
            )
            p = base + xyz(
                rad * cos(t), 0.043 * cos(th) + 0.051 * sin(phase + t * 3), rad * sin(t)
            )
            s.grid(
                "Wheel fire",
                CORE,
                p,
                th,
                t,
                xyz(0.82 + 0.21 * sin(6 * t + phase), 0.181, 0.008),
            )
        for t in lin(0, 2 * pi, 132)[:-1]:
            p = base + V([0.672 * cos(t), rng.uniform(-0.076, 0.076), 0.672 * sin(t)])
            tongue(
                s,
                rng,
                "Burning wheel",
                p,
                rng.uniform(0.208, 0.482),
                rng.uniform(0.032, 0.066),
                0.043,
            )
    for j in range(371):
        y = rng.uniform(-16.3, 2.1)
        mid, w = channel(y)
        x = mid + rng.uniform(-1.26, 1.26) * w
        z = root(y) + rng.uniform(0.353, 1.436)
        r = rng.uniform(0.005, 0.015)
        s.ball(
            "Sparks", [x, y, z], [r, r, r * rng.uniform(1.36, 3.4)], BRASS, 6, CINDERS
        )
    plumage(s, "Light shafts", V([0, 3.117, 6.24]), [1.2, 0.791, 1.574], IVORY, LIGHT)
    return lengths
