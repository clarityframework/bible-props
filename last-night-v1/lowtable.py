"""One low table module. Dimensions in metres, all ours, 2026-12-27.
Check the bearing of the 42 mm lid on four 76 mm posts with the local bench.
"""

KNOBS = dict(width=0.88, depth=0.74, height=0.30)
WIDEST = dict(width=(0.81, 0.99), depth=(0.65, 0.85), height=(0.26, 0.37))
TRY = [
    dict(width=0.81, depth=0.65, height=0.26),
    dict(width=0.92),
    dict(width=0.99, depth=0.85, height=0.37),
]
STUFF = {"board": ("wood", None), "post": ("wood", None)}


def form(**params):
    from work import Work, within, block, soft

    k = {**KNOBS, **params}
    within(k, WIDEST)
    s = Work()
    w = k["width"] / 2 - 0.0015
    d = k["depth"] / 2
    h = k["height"] - 0.042
    s.solid(
        "lid", soft(block(-w, w, -d, d, h, h + 0.042), 0.004), (1, 0, 0), role="board"
    )
    for x in (-1, 1):
        for y in (-1, 1):
            a = x * (w - 0.073)
            b = y * (d - 0.071)
            s.solid(
                "post" + str(x) + "_" + str(y),
                soft(block(a - 0.038, a + 0.038, b - 0.038, b + 0.038, 0, h), 0.004),
                role="post",
            )
    return s.done()
