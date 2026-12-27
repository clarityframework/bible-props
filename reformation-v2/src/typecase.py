"""Draw the sorts with a broad nib on a square UV chart. No font files."""

import math, re
import numpy as np
from PIL import Image, ImageDraw
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EN = [
    "In the begynnynge was",
    "that worde / and that",
    "worde was with god :",
    "and god was thatt worde.",
    "The same was in the",
    "begynnynge wyth god.",
    "All thynges were made",
    "by it / and with out it /",
    "was made noo thinge :",
    "that made was.",
]
DE = [
    "VND Gott sprach /",
    "Es werde Liecht /",
    "Vnd es ward Liecht.",
    "Vnd Gott sahe / das",
    "das Liecht gut war /",
    "Da scheidet Gott",
    "das Liecht vom",
    "Finsternis /",
]
# Width, then chains of x,y coordinates in nib-space. A is ten, etc.
sorts = {
    "a": (7, "15 34 56 5A 69;55 18 19 2A 58"),
    "b": (7, "10 1A 3A 58 55 44 16"),
    "c": (6, "55 44 15 19 3A 59"),
    "d": (7, "20 53 59 3A 18 15 34 55"),
    "e": (6, "18 55 34 15 19 3A 59"),
    "f": (5, "1C 12 30 41;04 44"),
    "g": (7, "54 35 24 15 19 3A 59 55;59 5B 3D 1D 0C"),
    "h": (7, "10 1A;16 44 55 59 4B"),
    "i": (3, "14 19 2A;11 12"),
    "k": (7, "10 1A;55 44 17 37 59 6A"),
    "l": (4, "20 2A 39"),
    "m": (11, "05 14 1A;16 44 55 5A;56 84 95 99 AA"),
    "n": (7, "05 14 1A;16 44 55 59 6A"),
    "o": (7, "34 15 19 3A 59 55 34"),
    "p": (7, "14 1D;16 44 55 59 3A 19"),
    "r": (6, "05 14 1A;16 44 55"),
    "s": (6, "54 45 34 15 16 57 58 3A 19 0A"),
    "ſ": (4, "2B 22 30 41"),
    "t": (5, "21 29 3A 49;04 44"),
    "u": (7, "14 19 2A 58;54 59 6A"),
    "v": (7, "03 15 19 2A 58 55 44"),
    "w": (11, "04 15 19 2A 58;54 59 6A 98 95 84"),
    "y": (7, "14 19 3A 58;54 5B 3D 1C"),
    "A": (10, "0A 42 50 79 8A 99;27 77;11 22 42"),
    "D": (10, "11 40 71 84 88 5A 29 1A;31 39;16 54"),
    "E": (9, "81 50 21 14 16 38 5A 79 88;51 58;15 74"),
    "F": (9, "1A 39 32;21 41 60 82 81;15 75"),
    "G": (10, "82 60 31 13 17 39 6A 89 85 65;34 51;37 55"),
    "I": (6, "01 30 42 48 2A 19;36 14"),
    "L": (8, "11 30 21 27 19 0A 39 6A 78;24 54"),
    "N": (11, "19 11 20 89 9A 91 80"),
    "T": (10, "12 21 50 81 91;51 58;22 14 18 3A 79 88"),
    "V": (10, "02 11 20 38 4A 88 92 81"),
    ".": (3, "19 1A"),
    ":": (4, "25 26;29 2A"),
    "/": (6, "51 0C"),
    " ": (3, ""),
}


def make(rows, edition):
    n = 2048
    im = Image.new("L", (n, n))
    draw = ImageDraw.Draw(im)
    rng = np.random.default_rng(34)

    def nib(stroke, x, y, size):
        w = size * 1.04
        v = w * 0.53
        for chain in stroke.split(";"):
            pts = [
                (int(a, 16) * size + x, int(b, 16) * size + y)
                for a, b in chain.strip().split()
            ]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                for i in [0, 1]:
                    a, b = [(x0, y0), (x1, y1)][i]
                    draw.polygon(
                        [
                            (a - w, b + v * 0.38),
                            (a + w * 0.54, b - v * 1.34),
                            (a + w, b - v * 0.38),
                            (a - w * 0.54, b + v * 1.34),
                        ],
                        fill=255,
                    )
                draw.polygon(
                    [
                        (x0 - w * 0.87, y0 + v * 0.82),
                        (x0 + w * 0.87, y0 - v * 0.82),
                        (x1 + w * 0.87, y1 - v * 0.82),
                        (x1 - w * 0.87, y1 + v * 0.82),
                    ],
                    fill=255,
                )
                draw.line([(x0, y0), (x1, y1)], 255, width=round(0.64 * size))

    def flower(x, y, r):
        for i in range(8):
            a = math.pi * i / 4
            u, v = x + r * math.cos(a), y + r * math.sin(a)
            d = 0.46 * r
            draw.ellipse((u - d, v - d * 0.74, u + d, v + d * 0.74), fill=255)
            draw.line((x, y, u, v), 255, width=4)
        draw.ellipse(
            (x - r * 0.56, y - r * 0.55, x + r * 0.56, y + r * 0.55),
            fill=245,
            outline=0,
            width=4,
        )

    for m, w in [(73, 4), (84, 12), (106, 3), (161, 6), (169, 2)]:
        draw.rectangle((m, m, n - m, n - m), outline=255, width=w)
    for x0 in [134, n - 134]:
        for y in range(190, 1880, 94):
            flower(x0, y, 15)
            flower(y, x0, 15)
            draw.arc((x0 - 17, y + 18, x0 + 18, y + 81), -90, 90, 255, 4)
            draw.arc((y + 18, x0 - 17, y + 81, x0 + 18), 0, 180, 255, 4)
        for y in [134, n - 134]:
            flower(x0, y, 27)
    for i in range(-7, 8):
        x = n / 2 + 100 * i
        flower(x, 244, 17 + (i == 0) * 14)
        draw.polygon([(x, 1777), (x + 32, 1802), (x, 1827), (x - 32, 1802)], 255)
        flower(x, 1870, 11 + (i == 0) * 8)
    step = 1427 / len(rows)
    for j, r in enumerate(rows):
        r = re.sub("s(?=[a-z])", "ſ", r)
        scale = min(step / 16.6, 1548 / sum(sorts[c][0] + 1.16 for c in r))
        x = (n - scale * sum(sorts[c][0] + 1.16 for c in r)) / 2
        y = 314 + j * step
        for i, c in enumerate(r):
            w, p = sorts[c]
            if i == j == 0:
                initial_end = x + w * scale
            nib(p, x, y + rng.normal(0, 1.36), scale)
            x += (w + 1.16) * scale
    a = np.asarray(im, dtype=np.float32) / 255
    v, u = np.mgrid[:n, :n].astype("f")
    fox = (
        rng.normal(0.0, 3.6, a.shape)
        + 2.1 * np.sin(v * 0.31)
        + 1.5 * np.sin(u * 0.025)
        + 0.6 * np.sin(u * 0.56 + v * 1.91)
    )
    base = [237, 215, 168] + fox[..., None]
    ink = [27, 19, 16] + (fox * 1.8)[..., None]
    ink[np.arange(n) < 280] = [141, 44, 25]
    ink[(v > 301) & (v < 442) & (u < initial_end)] = [146, 29, 15]
    for name, value in [(edition, base + (ink - base) * a[..., None])] + (
        [("types", [49, 48, 45] + a[..., None] * 75 + fox[..., None])]
        if edition == "en"
        else []
    ):
        Image.fromarray(np.clip(value, 0, 255).astype("B")).save(
            ROOT / "textures" / (name + "_base.jpg"), quality=94, subsampling=0
        )
    (ROOT / (edition + ".txt")).write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    make(EN, "en")
    make(DE, "de")
