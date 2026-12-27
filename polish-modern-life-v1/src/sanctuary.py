"""Cross and benches for a small chapel."""

from kit import *


def cross(p, h, c=0.593, mat="Oak"):
    x, y, z = p
    gbox("Cross", (x, y, z), (0.103 * h, 0.086 * h, h), c, mat)
    gbox(
        "Cross",
        (x, y - 0.009 * h, z + 0.171 * h),
        (0.647 * h, 0.094 * h, 0.102 * h),
        c,
        mat,
    )


def pew(x, y, w, register=False, modern=False):
    gbox("Pew", (x, y, 0.417), (w, 0.458, 0.07), 0.733, "Pine", 0.012)
    gbox(
        "Pew",
        (x, y - 0.201, 0.687),
        (w, 0.073, 0.531),
        0.632,
        "Pine",
        0.013,
        axis(0.137),
    )
    gbox("Crown", (x, y - 0.237, 0.944), (w + 0.021, 0.096, 0.055), 0.756, "Pine", 0.015)
    gbox("Rack", (x, y - 0.291, 0.631), (w - 0.11, 0.091, 0.04), 0.465, "Oak")
    gbox("Rack", (x, y - 0.345, 0.664), (w - 0.11, 0.026, 0.096), 0.536, "Oak")
    for j in range(2):
        gbox(
            "Hymnal",
            (x + (-0.41 if j else 0.27), y - 0.289, 0.746),
            (0.139, 0.046, 0.216),
            wine if j else teal,
            "Knit",
            0.004,
            axis(0.097),
        )
    for s in [-1, 1]:
        gbox(
            "End",
            (x + s * (w / 2 - 0.049), y - 0.032, 0.391),
            (0.093, 0.502, 0.779),
            0.687,
            "Oak",
            0.008,
        )
    if modern:
        gbox("Inset", (x, y - 0.152, 0.712), (w - 0.204, 0.047, 0.29), blueblack, "Canvas")
    if register:
        seats.append([x, y + 0.012, 0.452, 180])
