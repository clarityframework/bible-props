"""Locked 36 mm film gate. Light positions and object positions are in metres."""

from math import sin, cos, pi
from mesh import unit, V

SHOTS = {
    "book": ("book", [0.097, -0.48, 0.793], [-0.010, 0, 0.105], 51, "day"),
    "tablet": ("tablet", [0.019, -0.326, 0.393], [-0.020, -0.004, 0.073], 54, "dusk"),
    "seal": ("seal", [-0.026, -0.132, 0.237], [-0.004, 0.001, 0.071], 65, "dusk"),
}
NAMES = {
    "book": "羊皮紙の頁を返す",
    "tablet": "蝋板に残った三行",
    "seal": "印面と封蝋と銀貨",
}
CAP = {
    "book": "左手のそばで開いた羊皮紙の冊子、葦筆と墨入れ",
    "tablet": "斜めの光で読める蝋板と尖筆",
    "seal": "指輪の花と左右の返った印影、横顔の銀貨",
}
ANGLES = {}


def lamp(job, r, t):
    q = 0.5 - 0.5 * cos(t * pi / 5)
    if job == "tablet":
        return [0.196 - 0.055 * q, -0.183 + 0.340 * q, 0.114 + 0.034 * q]
    if job == "seal":
        return [0.047 - 0.112 * q, -0.044 + 0.068 * q, 0.144 + 0.022 * q]
    return [0, 0, 0]


def lights(hour, r, t, job=None):
    base = [0.58, 0.61, 0.78]
    if hour == "day":
        sun = [-0.6, 0.57, 0.95]
        key = [1.19, 1.02, 0.79]
        base = [0.62, 0.68, 0.86]
        exp = 0.53
    else:
        sun = [-0.8, 0.95, 0.42]
        key = [0.41, 0.49, 0.68]
        exp = 0.74
    if r >= 1 and hour == "day":
        base = [0.86, 0.87, 1.02]
        key = [0.907, 0.8, 0.59]
        sun = [0.60, -0.215, 0.974]
        exp = 0.516
    if r >= 1 and job == "seal":
        sun = [-0.6, 0.2, 0.8]
        key = [0.46, 0.52, 0.69]
    if r >= 2 and job == "seal":
        sun = [-0.7, 0.52, 0.237]
        key = [1.22, 1.45, 1.78]
        base = [0.417, 0.501, 0.654]
        exp = 0.68
    if r >= 2 and job == "tablet":
        sun = [-0.7, 0.23, 0.229]
        key = [0.51, 0.65, 0.94]
        base = [0.45, 0.49, 0.617]
        exp = 0.68
    if r >= 3 and job == "tablet":
        sun = [-0.83, 0.5, 0.416]
        key = [0.62, 0.69, 0.82]
        base = [0.57, 0.61, 0.784]
        exp = 0.716
    if r >= 3 and job == "seal":
        sun = [-0.74, -0.17, 0.46]
        key = [1.04, 1.20, 1.33]
        base = [0.55, 0.61, 0.76]
        exp = 0.76
    return [
        unit(V(sun)),
        key,
        base,
        [0.7, 0.84, 1.0],
        0.007,
        0.033,
        0.70,
        exp,
        0,
        0,
        0,
        t,
        r,
    ]


def lightspec(job, r):
    if job == "book":
        return []
    return [
        dict(
            part="Lamp",
            xyz=lamp(job, r, 0),
            power=(0.22 if r >= 2 else 0.237)
            if job == "tablet"
            else (0.0069 if r >= 2 else 0.0081),
            path=[lamp(job, r, k / 24) for k in range(121)],
        )
    ]
