"""Parking area lighting pole."""

from kit import *


def post(p):
    x, y, z = p
    pole("StreetPole", "Steel", p, (x, y, z + 4.21), 0.068, ink, 9, 0.052)
    tube(
        "Bracket",
        "Steel",
        [
            (x, y, z + 3.99),
            (x, y, z + 4.328),
            (x, y - 0.214, z + 4.511),
            (x, y - 1.149, z + 4.516),
        ],
        0.043,
        grey,
        7,
    )
    gbox("StreetLight", (x, y - 1.11, z + 4.47), (0.29, 0.674, 0.179), grey, "Steel")
    gbox("StreetLight", (x, y - 1.11, z + 4.382), (0.211, 0.54, 0.09), cream, "Lamp")
    light((x, y - 1.11, z + 4.241), 7.553, (1, 0.689, 0.367), 0.3, 0.107)
