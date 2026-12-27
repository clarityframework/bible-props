"""Bearing test piece for the masonry bench. Metres. Consulted 2026-12-27.
One low earthen wall of 16 inches in the survey at gutenberg.org/ebooks/14400.
The 255 mm bearing and 140 mm lintel are ours, as are the other example sizes.
"""

KNOBS = dict(width=1.08, clear=2.04, depth=0.56)
WIDEST = dict(width=(0.81, 2.49), clear=(1.84, 3.58), depth=(0.391, 0.812))
TRY = [
    dict(width=0.965, clear=1.88, depth=0.4064),
    dict(width=1.675, clear=2.51),
    dict(width=2.48, clear=3.56, depth=0.62),
]
STUFF = {"masonry": ("stone", None), "head": ("wood", None)}
BIG = 8.0
BEARING = 0.255
LINTEL = 0.14


def form(**params):
    from work import Work, block, soft, within

    k = {**KNOBS, **params}
    within(k, WIDEST)
    w = k["width"] / 2
    d = k["depth"] / 2
    z = k["clear"]
    parts = Work()
    for side in (-1, 1):
        a, b = sorted((w * side, (w + BEARING) * side))
        for j in range(5):
            lo, hi = z * j / 5, z * (j + 1) / 5
            parts.solid(
                "jamb_" + str(side) + "_" + str(j),
                soft(block(a, b, -d, d, lo, hi), 0.009),
                fine=0.076,
                role="masonry",
            )
    parts.solid(
        "lintel",
        soft(block(-w - BEARING, w + BEARING, -d, d, z, z + LINTEL), 0.008),
        (1, 0, 0),
        fine=0.057,
        role="head",
    )
    return parts.done()
