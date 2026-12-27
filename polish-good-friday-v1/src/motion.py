"""Suspended cloth swings in a breeze. All anchors use metres and Z up."""

from math import sin, pi, cos
import numpy as np


def lean(name, t):
    if name.startswith("Drape"):
        s = 1 if name.endswith("East") else -1
        return s * 0.0094 * (sin(2 * pi * 0.43 * t + s * 0.31) - sin(s * 0.31)) * (
            0.52 + 0.48 * cos(0.529 * t)
        ) + 0.0012 * sin(5.812 * t)
    return 0.087 * sin(t * 3.7) + 0.035 * sin(t * 6.174)


def x_axis(theta):
    c, s = cos(theta), sin(theta)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def keyframes(name):
    return np.array(
        [
            [sin(lean(name, i / 24) / 2), 0, 0, cos(lean(name, i / 24) / 2)]
            for i in range(121)
        ],
        "f",
    )
