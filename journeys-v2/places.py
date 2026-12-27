"""Default reproducible assemblies; X east, Y north, Z up, metres."""

from land import Land, SPEC
from ways import scatter
from rest import extras
from camp import family
from group import many
import numpy as np


def build(name, seed=19, red=0.0):
    if name not in SPEC:
        raise ValueError(name)
    s = Land(name, seed, red)
    scatter(s)
    extras(s)
    if name == "camp":
        family(s)
    if name == "assembly":
        many(s)
    if name not in ("via", "passage"):
        from tread import chips

        chips(s)
    for y in np.linspace(0.77, 20.57, 10):
        x = s.axis(y)
        slope = (s.axis(y + 0.01) - s.axis(y - 0.01)) / 0.02
        s.stand.append([float(x), float(y), float(-np.degrees(np.arctan(slope)))])
    return s
