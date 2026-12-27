"""Drawn capital strokes, cut pieces of pot-metal glass and lead came."""

from mason import *

# Each coordinate pair is a pen path on a 4 by 6 grid. No font dependency.
LETTERS = {
    "A": "0046 4600",
    "B": "0006364554330303 33414000",
    "C": "4536160501103041",
    "D": "00062645312000",
    "E": "46060040 0323",
    "F": "000646 0333",
    "G": "45361605011030414323",
    "H": "0006 4046 0343",
    "I": "062646 260020 0040",
    "L": "060040",
    "M": "0006234640",
    "N": "00064046",
    "O": "163645413010010516",
    "P": "00063645433303",
    "R": "00063645433303 2340",
    "S": "453616050413334241301001",
    "T": "0646 2620",
    "V": "062046",
    "X": "0046 0640",
}
LETTERS.update(
    {"A": "002640 1232", "B": "00063645433303 3342413000", "I": "0646 2620 0040", "D": "00062645412000"}
)


def lettering(s, text, x, y, z, width, m="gold"):
    h = width / len(text)
    for i, letter in enumerate(text):
        if letter == " ":
            continue
        for run in LETTERS[letter].split():
            pts = [
                [x - width / 2 + h * (i + 0.153 + 0.174 * int(a)), y, z + h * (int(b) - 3) * 0.198]
                for a, b in zip(run[::2], run[1::2])
            ]
            for a, b in zip(pts, pts[1:]):
                s.beam(a, b, 0.072 * h, 0.083 * h, m, 0)


def inscription(s, text, x, y, z, width):
    # Blank wall. Advance the old colour stream to keep other details in place.
    n=sum(len(run)//2-1 for char in text if char!=" " for run in LETTERS[char].split())
    s.rng.random(n+3*(73 if s.lod==0 else 1))


def lights(s, along, x, y, base, spring, r, k, style):
    azure = "glass_blue"
    red = "glass_wine"
    amber = "glass_amber"
    lily = "glass_lily"
    green = "glass_green"
    clear = "glass_clear"

    def at(u, z, d=0):
        return pos(along, x + u, y + d, z)

    if style == "plain":
        s.quad(at(-r, base), at(r, base), at(r, spring), at(-r, spring), clear)
        for u in np.arange(-r + 0.28, r, 0.28):
            s.rod(at(u, base), at(u, spring + profile(r, k, u)), 0.012, "lead", 5)
        for z in np.arange(base + 0.39, spring, 0.39):
            s.rod(at(-r, z), at(r, z), 0.013, "lead", 5)
    else:
        centre = style == "sun"
        h = spring - base
        n = 10 if centre else 8
        rows = max(4, round(h * n / (r * 2)))
        grid = np.linspace(-r, r, n + 1)
        heights = np.linspace(base, spring, rows + 1)
        pal = [azure, "glass_azure", green, red, amber, "glass_violet"]
        for j, (z0, z1) in enumerate(zip(heights, heights[1:])):
            for i, (a, b) in enumerate(zip(grid, grid[1:])):
                color = pal[(i % 3 + j + s.seed) % len(pal)]
                if i in (0, n - 1):
                    color = red if j % 3 else amber
                if centre:
                    color = azure if 0 < i < n - 1 else red
                if not centre:
                    color = (
                        (red if (j // 3) % 2 else amber)
                        if i in (0, n - 1)
                        else (azure if (i + j) % 4 else "glass_violet")
                    )
                    if i in [1, n - 2]:
                        color = green if j % 2 else "glass_azure"
                s.quad(at(a, z0), at(b, z0), at(b, z1), at(a, z1), color)
        for a in grid:
            s.rod(
                at(a, base),
                at(a, spring + profile(r, k, a)),
                0.024 if abs(a) < 0.01 else 0.014,
                "lead",
                6,
            )
        for j, b in enumerate(heights):
            s.rod(at(-r, b), at(r, b), 0.016 if j % 3 else 0.043, "lead", 7)

        def rosette(zz, R, N):
            # Geometric rays of the first light in Genesis.
            for j in range(N):
                a = j * pi * 2 / N
                b = a + pi * 2 / N

                def p(v, u):
                    return at(R * v * cos(u), zz + R * v * sin(u), -0.039)

                s.quad(
                    p(0.21, a),
                    p(0.947 if j % 2 else 0.65, a),
                    p(0.65 if j % 2 else 0.947, b),
                    p(0.21, b),
                    amber if j % 2 else lily,
                )
                s.rod(p(0.158, a), p(0.947 if j % 2 else 0.65, a), 0.013, "lead", 5)
            axis = X if along else Y
            s.ring(at(0, zz, -0.038), axis, R, 0.033, "lead", N + 4, 6)
            s.rod(at(0, zz, -0.052), at(0, zz, -0.042), R * 0.219, lily, 14)

        if centre:
            rosette(base + h * 0.594, r * 0.837, 24)
            # Two clusters of grapes and leaves ornament the Genesis panel.
            for sign in (-1, 1):
                for j in range(3):
                    for i in range(3 - j):
                        u = sign * r * 0.561 + (i - 1 + 0.5 * j) * 0.109
                        v = spring - 0.448 - 0.103 * j
                        s.rod(at(u, v, -0.055), at(u, v, -0.033), 0.056, "glass_violet", 9)
                s.rod(
                    at(sign * 0.54, spring - 0.44, -0.059),
                    at(sign * 0.41, spring - 0.161, -0.059),
                    0.021,
                    "lead",
                    6,
                )
                for a in [-0.33, 0.42]:
                    s.oval(
                        at(sign * (0.527 + a * 0.26), spring - 0.314, -0.059),
                        [0.129, 0.008, 0.061],
                        green,
                        ry(-a),
                        10,
                        4,
                    )
            z = base + 0.213 * h
            width = r * 1.82
            s.block(at(0, z, -0.061), [width, 0.021, width * 0.276], lily, 0.008)
            # Three smaller rosettes in place of the applied lettering.
            for sign in (-1,0,1):
                s.ring(at(sign*width*.307,z,-.081),Y,width*.095,.017,"lead",18,5)
                s.rod(at(sign*width*.307,z,-.088),at(sign*width*.307,z,-.063),width*.059,amber,13)
            s.rng.random(15)
        else:
            for z in np.arange(base + r * 1.12, spring - 0.51 * r, r * 2.17):
                rosette(z, r * 0.609, 10)
                if not along and z < base + 2.45 * r:
                    # Dove in flight, signed polygonal glass sections.
                    pieces = [
                        (
                            [(-0.46, 0.05), (-0.11, -0.15), (0.27, -0.06), (0.41, 0.14), (0.02, 0.119)],
                            lily,
                        ),
                        ([(-0.33, 0.05), (-0.42, 0.43), (-0.17, 0.36), (0.05, 0.021)], lily),
                        ([(-0.26, -0.04), (-0.15, -0.41), (0.084, -0.295), (0.189, -0.036)], lily),
                        ([(0.331, 0.16), (0.529, 0.136), (0.322, 0.059)], amber),
                    ]
                    for coords, tone in pieces:
                        pts = V(coords)
                        s.prism(False, [(x + a * r, z + b * r) for a, b in pts], y - 0.101, 0.014, tone)
                        edge=[at(a*r,z+b*r,-.114) for a,b in [*coords,coords[0]]]
                        for start,end in zip(edge,edge[1:]):
                            s.rod(start,end,.011,"lead",7,caps=False)
                    s.rod(
                        at(0.27 * r, z + 0.083 * r, -0.134),
                        at(0.27 * r, z + 0.083 * r, -0.111),
                        0.027,
                        "lead",
                        9,
                    )
    for side in (-1, 1):
        pts = arc(r, k, np.linspace(0, 1, 13))
        for j, (a, b) in enumerate(zip(pts, pts[1:])):
            u, v = a
            w, t = b
            s.quad(
                at(side * u, spring + v),
                at(side * w, spring + t),
                at(0, spring + t),
                at(0, spring + v),
                clear if style == "plain" else amber if j % 4 == 0 else azure,
            )
    if style != "plain":
        s.rod(at(0, spring), at(0, spring + k * r), 0.039, "lead", 7)
        s.ring(
            at(0, spring + r * k * 0.376, -0.052), X if along else Y, r * 0.348, 0.043, "chalk", 21, 7
        )


def rose(s, x, y, z, r, side):
    c = V([x, y, z])
    for j in range(18):
        a = 2 * pi * j / 18
        b = a + 2 * pi / 18

        def q(t, h):
            return c + r * V([t * cos(h), 0, t * sin(h)])

        for i, (u, v) in enumerate(((0.033, 0.239), (0.239, 0.73), (0.73, 1.0))):
            pal = ["glass_wine", "glass_amber", "glass_blue", "glass_azure"]
            s.quad(q(u, a), q(v, a), q(v, b), q(u, b), pal[(j % 2 + i) % 4])
        s.rod(q(0.013, a), q(0.99, a), 0.026 * r, "chalk", 9)
        centre = q(0.638, (a + b) * 0.5)
        s.ring(centre + Y * 0.036 * side, Y, r * 0.106, 0.016 * r, "chalk", 16, 6)
    for d in (-1, 1):
        for t, w in ((0.242, 0.044), (0.756, 0.032), (0.962, 0.075)):
            s.ring(c + Y * 0.062 * d, Y, t * r, w * r, "ivory", 54, 9)
    s.rod(c - 0.043 * Y, c + 0.043 * Y, 0.12 * r, "brass", 24)
