"""Joinery trial in metres, read 2026-12-27. Ex 26.15–21 and 36.20–26.
Each standing plank is 10 by 1.5 cubits with two tongues in paired silver
bases. Thickness, seat height and the rectangular joints are assumptions.
"""

KNOBS = dict(cubit=0.4572, thickness=0.20)
WIDEST = dict(cubit=(0.40, 0.56), thickness=(0.14, 0.27))
TRY = [dict(cubit=0.445), dict(cubit=0.50, thickness=0.24), dict(cubit=0.525)]
STUFF = {"silver": ("metal", None), "gilt": ("wood", None)}
BIG = 5.6


def form(**params):
    from work import Work, block, within

    k = {**KNOBS, **params}
    within(k, WIDEST)
    u = k["cubit"]
    d = k["thickness"] / 2

    def piece(x0, x1, y0, y1, z0, z1):
        return block(*(u * v for v in (x0, x1, y0, y1, z0, z1)))

    out = Work()
    plank = piece(-0.75, 0.75, -d, d, 0.38, 10)
    for i, x in enumerate((-0.40, 0.40)):
        plank += piece(x - 0.135, x + 0.135, -d * 0.68, d * 0.68, 0, 0.39)
        base = piece(x - 0.265, x + 0.265, -d - 0.045, d + 0.045, 0, 0.38)
        base -= piece(x - 0.139, x + 0.139, -d * 0.71, d * 0.71, -0.01, 0.40)
        out.solid("socket_" + str(i), base, role="silver", fine=0.024)
    out.solid("plank", plank, (0, 0, 1), role="gilt", fine=0.07)
    return out.done()
