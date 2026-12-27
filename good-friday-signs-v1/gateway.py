"""Joint and size reference for a frame, metres, all sizes ours. 2026-12-27.
The 18 metre drop is a staging choice. No surviving frame is being measured.
"""

KNOBS = {"clear": 18.46, "span": 9.3, "jamb": 1.54}
WIDEST = {"clear": (16.0, 21.0), "span": (7.71, 11.4), "jamb": (1.21, 2.15)}
TRY = [
    {"clear": 16, "span": 7.71},
    {"span": 11.4, "jamb": 2.15},
    {"clear": 21, "jamb": 1.21},
]
STUFF = {"stonework": ("stone", None), "rail": ("wood", None)}
BIG = 24.0


def form(**params):
    from work import Work, block, soft, within

    d = KNOBS | params
    within(d, WIDEST)
    w = d["span"] / 2
    h = d["clear"]
    j = d["jamb"]
    model = Work()
    for side in [-1, 1]:
        a, b = sorted([side * w, side * (w + j)])
        for k in range(12):
            model.solid(
                f"post{side}_{k}",
                soft(block(a, b, -0.88, 0.88, k * h / 12, (k + 1) * h / 12), 0.023),
                (1, 0, 0),
                fine=0.31,
                role="stonework",
            )
    model.solid(
        "rail",
        soft(block(-w - 0.58, w + 0.58, -0.32, 0.32, h, h + 0.72), 0.028),
        (1, 0, 0),
        fine=0.23,
        role="rail",
    )
    return model.done()
