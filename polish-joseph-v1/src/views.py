"""Fixed 36 mm cameras. Light is specified in linear RGB."""

import numpy as np
from math import pi, sin, cos

ANGLES = OIL = {}
NAMES = ("well", "cell", "yard")
CAP = {
    "well": "岩の縁で空の水ためをのぞく人",
    "cell": "高窓の下で木戸に背を向けて座る人",
    "yard": "穀倉前の升と列",
}


def setup(v=1):
    return {
        "well": ("well", [-0.726, -1.101, 3.482], [-0.184, 0.132, -0.526], 31, "well"),
        "cell": ("cell", [1.792, -2.665, 1.613], [-0.952, 0.611, 1.312], 20, "cell"),
        "yard": ("yard", [-4.079, -8.475, 2.681], [-1.283, -1.86, 1.122], 27, "yard"),
    }


def lights(k, v=1, t=0):
    az, alt, e, fog = {
        "well": (125, 77, 0.681, 0.003),
        "cell": (191, 38, 1.103, 0),
        "yard": (221, 38, 0.482, 0.01),
    }[k]
    key, amb, sky = [2.58, 2.12, 1.54], [0.82, 0.99, 1.206], [1.26, 1.62, 2.09]
    if v >= 2 and k == "cell":
        az, alt, e = 192, 30, 0.972
        key, amb = [3.47, 2.335, 1.201], [0.382, 0.471, 0.641]
    if v >= 2 and k == "well":
        az, alt = 103, 68
    if v >= 3:
        if k == "well":
            az, alt = 24, 59
            amb = [0.944, 1.174, 1.521]
            key = [2.957, 2.224, 1.501]
        if k == "yard":
            az, alt, e, fog = 157, 33, 0.616, 0.027
            key = [3.497, 2.481, 1.631]
            amb = [1.211, 1.354, 1.623]
            sky = [1.037, 1.394, 1.789]
        if k == "cell":
            az, alt, e = 187.7, 28.95, 1.074
            key = [4.896, 3.416, 1.924]
            amb = [0.425, 0.571, 0.809]
    if v >= 3 and k in ("well", "cell"):
        # Attenuation through a slowly passing cloud, at a fixed sun direction.
        q = (1 - cos(pi * np.clip(t / 5.0, 0.0, 1.0))) / 2
        shade = 1 - (0.51 if k == "well" else 0.74) * q
        key = [x * shade for x in key]
        amb = [x * (0.84 + 0.16 * shade) for x in amb]
    a, b = np.radians([az, alt])
    return (
        [cos(a) * cos(b), sin(a) * cos(b), sin(b)],
        key,
        amb,
        sky,
        0,
        0,
        0,
        e,
        fog,
        0,
        0,
        t,
        v,
    )


SHOTS = setup()
