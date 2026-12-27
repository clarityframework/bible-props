"""Masonry bench, 2026-12-27. Local jamb and timber head in metres.
All dimensions are design choices. The opening covers the same clear
range as the working houses. Each end bears on 212 mm of limestone.
"""

KNOBS = dict(width=1.036, height=1.91, thick=0.364)
WIDEST = dict(width=(0.89, 1.19), height=(1.80, 2.00), thick=(0.31, 0.469))
TRY = [
    dict(width=0.891, height=1.81),
    dict(width=1.18, height=1.952),
    dict(height=2.0, thick=0.464),
]
STUFF = {"ashlar": ("stone", None), "head": ("wood", None)}
BIG = 2.6


def form(**params):
    from work import block, Work, soft, within

    k = {**KNOBS, **params}
    within(k, WIDEST)
    s = Work()
    w = k["width"] * 0.5
    h = k["height"]
    r = k["thick"] * 0.5
    for side in (-1, 1):
        lo, hi = sorted((side * w, side * (w + 0.212)))
        for j in range(4):
            a = block(lo, hi, -r, r, h * j / 4, h * (j + 1) / 4)
            s.solid(
                "stone_" + str(side) + "_" + str(j),
                soft(a, 0.009),
                role="ashlar",
                fine=0.041,
            )
    s.solid(
        "lintel",
        soft(block(-w - 0.317, w + 0.317, -0.229, 0.229, h, h + 0.207), 0.007),
        (1, 0, 0),
        role="head",
        fine=0.058,
    )
    return s.done()
