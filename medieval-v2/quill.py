"""Two broad-nib book hands. Own skeletons on a 6-unit x-height.
Coordinates run down the page. A fixed oblique nib gives hairlines and stems.
"""

from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw
from math import sin, cos, pi
import numpy as np

# y=0 ascender, y=4..10 body, b..e descenders. A slash lifts the quill.
STEMS = {
    "a": (6, "1524445568697a/5756261709293a5968"),
    "b": (6, "0011192a49586765452415"),
    "c": (5, "5634140508193a59"),
    "d": (6, "5464493a190805143455/5059"),
    "e": (5, "0827475544241508092a49"),
    "f": (4, "1d1913244051/052545"),
    "g": (6, "54140407183849565434/5464/2819295a6b5d3e1e0c1b"),
    "h": (6, "001119/16244455596a"),
    "i": (2, "0415192a/1201"),
    "l": (3, "0011192a"),
    "m": (9, "041519/1624344559/5664849599"),
    "n": (6, "041519/16244455596a"),
    "o": (6, "341405081a3a59665534"),
    "p": (6, "04151e/16244465583a19"),
    "q": (6, "64240508193a5966/555e"),
    "r": (4, "041519/162444"),
    "s": (5, "452414051637493a1909"),
    "t": (4, "12182a49/0444"),
    "u": (6, "0415192a4958/54596a"),
    "v": (6, "04152a475564"),
    "x": (6, "0425486a/540a"),
    "y": (6, "041539/64582c0d"),
    "D": (7, "0011190a/0020507177492a0a"),
}
# Avoid conventional computer type spacing. Distinct gothic broken bows
# and diamonds, a long s inside words, tapered entry and exit strokes.
GOTHIC = {
    "o": "15082a5967564315",
    "d": "506159/551415182a59",
    "a": "152455596a/582a08162555",
    "e": "1827553415082a49",
    "b": "11192a59654415/0011",
    "v": "0415283a595544",
    "g": "551415183a58555b3e1d",
    "s": "453415163747492a09",
    "c": "552415082a49",
    "u": "0415182a59/54586a",
}
STEMS["d"] = (6, "55140508193a5950")
STEMS["a"] = (6, "14244455596a/55261608193a59")
STEMS["t"] = (4, "12182a49/0444")
STEMS["o"] = (6, "34140508193a59665534")
STEMS["s"] = (5, "452414051647493a1909")
STEMS["S"] = (3, "1a15122031")
STEMS["g"] = (6, "541415182a495654/5464/28192a5b5d3e1e0c1b")
INK = (49, 32, 22)
AZ = (38, 69, 118)
LAKE = (149, 37, 27)
OCHRE = (214, 157, 59)
GILT = (248, 205, 102)
PAPER = (242, 226, 190)
GREEN = (56, 111, 94)
W, H = 1280, 1856


@lru_cache(None)
def verses():
    return Path(__file__).with_name("genesis.txt").read_text().splitlines()


def text_for(side):
    return " ".join(verses()[:7] if side == 0 else verses()[7:])


def advance(c):
    return 4.3 if c == " " else STEMS[c][0] + 2.94


@lru_cache(None)
def lines(side):
    txt = text_for(side)[1:].split()
    target = sum(map(advance, " ".join(txt))) / (20 - 0.66)
    # Least ragged line breaks, reserving the first four lines for a versal.
    opts = {0: (0.0, [])}
    for i in range(20):
        new = {}
        for a, (e, seq) in opts.items():
            for b in range(a + 1, min(len(txt), a + 12) + 1):
                line = " ".join(txt[a:b])
                w = sum(map(advance, line))
                d = w - target * (0.819 if i < 4 else 1.0)
                score = e + d * d
                if b not in new or score < new[b][0]:
                    new[b] = (score, seq + [line])
        opts = new
    seq = opts[len(txt)][1]
    assert text_for(side)[0] + " ".join(seq) == text_for(side) and len(seq) == 20
    return seq


@lru_cache(None)
def ducts(letter, late):
    seq = GOTHIC.get(letter, STEMS[letter][1]) if late else STEMS[letter][1]
    runs = []
    for r in seq.split("/"):
        a = np.array([int(v, 16) for v in r], float).reshape(-1, 2)
        for _ in range(2 if not late else 0):
            b = a[:-1] * 0.75 + a[1:] * 0.25
            c = a[:-1] * 0.25 + a[1:] * 0.75
            a = np.vstack([a[0], np.stack([b, c], 1).reshape(-1, 2), a[-1]])
        runs.append(a)
    return runs


def initial(p, x, y, w, h, side, late):
    def xy(u, v):
        return x + u * w, y + v * h

    def line(coords, col, th):
        p.line([xy(*pt) for pt in coords], col, th, joint="curve")

    def box(u, v, a, b, col, outline=None):
        p.rectangle([xy(u, v), xy(a, b)], col, outline, 3)

    bg, fg = (LAKE, AZ) if side == 0 else (AZ, LAKE)
    box(0, 0, 1, 1, bg, INK)
    box(0.03, 0.025, 0.97, 0.975, fg, OCHRE)
    box(0.085, 0.058, 0.915, 0.942, bg, INK)
    for k in range(2):
        for j in range(6):
            t = 0.097 + j * 0.159
            x0 = 0.12 if k == 0 else 0.88
            p.ellipse([xy(x0 - 0.023, t - 0.016), xy(x0 + 0.023, t + 0.016)], GILT)
    for k in [-1, 1]:
        for dir in [-1, 1]:
            t = np.linspace(0, pi * 2.38, 44)
            a = 0.5 + k * (0.26 + 0.158 * np.sin(t) * (1 - t / 9))
            b = 0.5 + dir * (0.273 - 0.126 * np.cos(t) * (1 - t / 8))
            pts = list(zip(a, b))
            line(pts, OCHRE, 6)
            line(pts, PAPER, 2)
            for i in [10, 23, 33]:
                u, v = pts[i]
                p.polygon([xy(u - 0.052, v), xy(u, v - 0.047), xy(u + 0.052, v), xy(u, v + 0.047)], GREEN)
    shape = (
        [[(0.23, 0.12), (0.77, 0.12)], [(0.5, 0.12), (0.5, 0.88)], [(0.23, 0.88), (0.77, 0.88)]]
        if not side
        else [
            [(0.16, 0.18), (0.47, 0.857), (0.82, 0.18)],
            [(0.116, 0.156), (0.369, 0.156)],
            [(0.682, 0.156), (0.901, 0.156)],
        ]
    )
    for j, run in enumerate(shape):
        for col, width in [(INK, 29), (OCHRE, 24), (GILT, 13), (PAPER, 3)]:
            line(run, col, width)
    for xx, sy in [(0.09, -1), (0.91, 1)]:
        for v in [0, 1]:
            d = 2 * v - 1
            line(
                [
                    (xx, v),
                    (xx + 0.063 * sy, v + 0.058 * d),
                    (xx + 0.17 * sy, v + 0.091 * d),
                    (xx + 0.203 * sy, v + 0.048 * d),
                ],
                fg,
                5,
            )
            line([(xx, v), (xx - 0.046 * sy, v + 0.072 * d), (xx + 0.11 * sy, v + 0.17 * d)], OCHRE, 4)


@lru_cache(None)
def page(late, side):
    im = Image.new("RGB", (W, H), PAPER)
    p = ImageDraw.Draw(im)
    rule = (193, 160, 118)
    x0 = 130 if side == 0 else 155
    width = 995
    for x in [x0 - 16, x0 - 6, x0 + width + 8, x0 + width + 19]:
        p.line([(x, 85), (x, 1750)], rule, 1)
    for j in range(20):
        y = 210 + 75 * j
        p.line([(x0 - 29, y), (x0 + width + 27, y)], rule, 1)
        p.ellipse([x0 + width + 34, y, x0 + width + 37, y + 3], (157, 110, 78))
    initial(p, x0 + 2, 144, 158, 275, side, late)
    rng = np.random.default_rng(187 + side + 2 * late)
    for j, txt in enumerate(lines(side)):
        xx = x0 + (188 if j < 4 else 0)
        yy = 210 + j * 75
        pad = 0 if j < 4 else 13 * rng.random()
        sx = (width + x0 - xx - pad) / sum(map(advance, txt))
        for k, letter in enumerate(txt):
            if letter != " ":
                c = "S" if letter == "s" and k + 1 < len(txt) and txt[k + 1] != " " else letter
                sy = rng.uniform(5.14, 5.56) if late else rng.uniform(4.51, 4.94)
                thick = 5.65 if late else 4.86
                color = AZ if c == "D" and j % 3 == 2 else LAKE if c == "D" or (j == 0 and k < 2) else INK
                shear = rng.uniform(0.077, 0.129) if not late else rng.uniform(0.01, 0.045)
                y = yy + rng.uniform(-1.2, 1.2) + 1.43 * sin(xx / 133 + j * 2.11)
                for run in ducts(c, late):
                    pts = run.copy()
                    pts[:, 0] = xx + sx * (pts[:, 0] + (10 - pts[:, 1]) * shear)
                    pts[:, 1] = y + sy * (pts[:, 1] - 10)
                    if late:
                        for a, b in [pts[0], pts[-1]]:
                            p.polygon([(a - 6, b), (a, b - 5), (a + 6, b), (a, b + 5)], color)
                    for i, ((a, b), (u, v)) in enumerate(zip(pts, pts[1:])):
                        t = thick * (0.72 if i == 0 and not late else 1)
                        p.polygon(
                            [
                                (a - t, b + t * 0.51),
                                (a + t, b - t * 0.51),
                                (u + t, v - t * 0.51),
                                (u - t, v + t * 0.51),
                            ],
                            color,
                        )
                        p.line((a, b, u, v), color, 3)
            xx += sx * advance(letter)
    return np.array(im)


def spread(s, x, y, z, cover):
    from mesh import Z, ry, V
    from rooms import turn

    late = int(s.when >= 1170)
    for side in (-1, 1):
        origin = V([x, y, z])
        s.block(origin + [side * 0.137, 0, 0.0113], [0.279, 0.403, 0.024], cover, 0.006)
        first = len(s.parts)
        for j in range(10):
            s.block(
                [0.127 * side, 0, 0.028 + j * 0.0054],
                [0.254 + s.vary(-0.003, 0.006), 0.378 + s.vary(-0.003, 0.005), 0.0064],
                "parchment" if j % 3 else "pale",
                0.0007,
            )
        s.block([0.13 * side, 0, 0.080], [0.259, 0.379, 0.0037], "linen", 0.0008)
        # Slight crown. UV follows the bend. Same ink for ray tracing and GLB.
        u, v = np.meshgrid(np.linspace(0, 1, 18), np.linspace(1, 0, 12))
        h = 0.08161 + 0.0038 * np.sin(pi * u) ** 0.64 + 0.00056 * np.sin(pi * v * 2 + u)
        xyz = np.stack([0.13 * side + (u - 0.5) * 0.259, (0.5 - v) * 0.379, h], 2)
        s.panel(xyz, "leaf" + str(2 * late + int(side > 0)))
        s.parts[-1].uv = np.stack([u, v], 2).reshape(-1, 2)
        s.parts[-1].tint = 1.0
        turn(s, first, origin + Z * 0.001, ry(0.027 * side))
    s.block([x, y - 0.062, z + 0.0865], [0.0075, 0.487, 0.004], "rouge", 0.001)


if __name__ == "__main__":
    for i in range(4):
        Image.fromarray(page(i // 2, i % 2)).save(f"work/page{i}.png")
        print(i, lines(i % 2))
