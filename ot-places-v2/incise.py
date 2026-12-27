"""Negative relief on the wall itself. Each inscription is a pair of separate words."""

from functools import lru_cache
from PIL import Image
from scipy.ndimage import distance_transform_edt, map_coordinates
import numpy as np
from pattern import Pattern
from mesh import V
from stone import TEXTURES, SURF

# Reading, meaning, sign string and codes. Consult inscriptions.csv for the key.
LEX = {
    "life": ("ꜥnḫ", "命", "𓋹", "S34"),
    "power": ("wꜣs", "支配力", "𓌀", "S40"),
    "good": ("nfr", "美しい", "𓄤", "F35"),
    "heart": ("jb", "心臓・心", "𓄣𓏤", "F34 Z1"),
    "house": ("pr", "家", "𓉐𓏤", "O1 Z1"),
    "sun": ("rꜥ", "太陽", "𓇳𓏤", "N5 Z1"),
    "sky": ("pt", "空", "𓊪𓏏𓇯", "Q3 X1 N1"),
    "table": ("ḥtp", "供物台", "𓊵𓏤", "R4 Z1"),
    "water": ("mw", "水", "𓈗", "N35A"),
    "god": ("nṯr", "神", "𓊹", "R8"),
    "lord": ("nb", "主", "𓎟𓏤", "V30 Z1"),
    "stable": ("ḏd", "安定", "𓊽", "R11"),
}
PAIRS = {
    -12.63: ("sky", "sun"),
    -8.44: ("house", "table"),
    -4.19: ("heart", "good"),
    4.19: ("life", "power"),
    8.44: ("god", "water"),
    12.63: ("lord", "life"),
    0.0: ("stable", "power"),
}


def draw(word):
    g = Pattern("#000000", 500, 500)
    white = "#ffffff"

    def marks(*v, w=29):
        g.line(white, w, *v, smooth=False)

    def area(*p):
        g.area(white, *p, smooth=False)

    def circle(x, y, a, b):
        g.dot(white, x, y, a, b)

    def stroke():
        marks(250, 341, 250, 439, w=33)

    if word == "life":
        g.line(
            white, 35, 250, 234, 183, 143, 200, 61, 250, 40, 300, 61, 317, 143, 250, 234
        )
        area(235, 208, 265, 208, 276, 452, 224, 452)
        area(128, 194, 250, 205, 372, 194, 372, 237, 250, 227, 128, 237)
    elif word == "power":
        marks(259, 108, 259, 378, w=34)
        area(205, 442, 244, 366, 274, 366, 310, 442, 277, 442, 258, 405, 240, 442)
        area(
            126,
            67,
            205,
            74,
            263,
            65,
            299,
            32,
            292,
            72,
            372,
            104,
            302,
            123,
            258,
            109,
            216,
            144,
            186,
            116,
        )
        circle(250, 99, 30, 28)
    elif word == "sky":
        area(105, 44, 222, 44, 222, 205, 105, 205)
        g.pen.rectangle((133, 67, 195, 121), "black")
        g.pen.rectangle((133, 150, 195, 179), "black")
        g.area(white, 263, 194, 275, 140, 325, 109, 375, 140, 387, 194, 325, 200)
        area(
            54, 286, 446, 286, 462, 417, 428, 417, 397, 346, 103, 346, 72, 417, 38, 417
        )
    elif word == "sun":
        circle(250, 169, 139, 139)
        g.dot("black", 250, 169, 102, 102)
        circle(250, 169, 19, 19)
        stroke()
    elif word == "house":
        marks(193, 286, 83, 286, 83, 71, 417, 71, 417, 286, 307, 286, w=40)
        stroke()
    elif word == "table":
        area(
            55,
            236,
            93,
            216,
            213,
            216,
            225,
            58,
            275,
            58,
            287,
            216,
            407,
            216,
            445,
            236,
            445,
            294,
            55,
            294,
        )
        circle(250, 58, 25, 21)
        stroke()
    elif word == "good":
        marks(250, 51, 250, 315, w=31)
        marks(172, 103, 328, 103, w=26)
        marks(172, 172, 328, 172, w=26)
        g.area(
            white,
            250,
            237,
            316,
            263,
            344,
            346,
            309,
            427,
            250,
            453,
            191,
            427,
            156,
            346,
            184,
            263,
        )
        g.dot("black", 250, 353, 57, 66)
    elif word == "heart":
        g.area(
            white,
            177,
            101,
            252,
            93,
            323,
            101,
            361,
            147,
            333,
            238,
            284,
            292,
            214,
            292,
            166,
            238,
            139,
            147,
        )
        area(180, 42, 320, 42, 320, 79, 293, 79, 293, 112, 207, 112, 207, 79, 180, 79)
        marks(101, 91, 158, 176, 342, 176, 399, 91, w=34)
        g.dot("black", 250, 184, 63, 78)
        marks(175, 176, 325, 176, w=20)
        stroke()
    elif word == "water":
        for y in (128, 227, 326):
            marks(
                *[v for j in range(13) for v in (58 + j * 32, y + 41 * (j % 2))], w=25
            )
    elif word == "god":
        area(134, 52, 166, 52, 166, 455, 134, 455)
        g.area(
            white,
            145,
            56,
            225,
            65,
            339,
            66,
            360,
            90,
            357,
            244,
            303,
            225,
            292,
            155,
            143,
            134,
        )
        for i in range(3):
            g.line("black", 12, 180 + 45 * i, 57, 197 + 45 * i, 149, smooth=False)
    elif word == "lord":
        area(57, 89, 443, 89, 410, 198, 362, 251, 308, 276, 185, 276, 127, 250, 87, 195)
        g.line("black", 17, 70, 136, 429, 136)
        for i in range(5):
            g.line("black", 12, 130 + i * 50, 151, 180 + i * 50, 275)
        stroke()
    elif word == "stable":
        area(
            199,
            409,
            230,
            202,
            230,
            56,
            270,
            56,
            270,
            202,
            301,
            409,
            345,
            412,
            345,
            448,
            155,
            448,
            155,
            412,
        )
        for i in range(4):
            y = 62 + i * 58
            marks(93 + 16 * i, y, 407 - 16 * i, y, w=36)
        marks(185, 305, 315, 305, w=24)
    else:
        raise KeyError(word)
    return np.asarray(g.img)[:, :, 0] > 0


@lru_cache(None)
def column(pair):
    field = np.vstack([draw(k) for k in pair])
    # Two narrow vertical ruling lines incised between columns.
    field[14:986, 8:19] = True
    field[14:986, -19:-8] = True
    dist = distance_transform_edt(field)
    depth = 0.042 * np.minimum(1, dist / 19) ** 0.73
    clay = V([240, 223, 188])
    paint = V([[29, 112, 122], [153, 57, 37]])[(np.arange(1000) // 500)[:, None]]
    m = np.minimum(1, dist / 6)[..., None]
    dye = (1 - m) * clay + m * paint
    dye[(dist > 0) & (dist < 3)] *= 0.62
    return dye.astype("u1"), depth


def inscribe(s, old, t, h):
    # Keep the original side, rear and bevel triangles. Replace exactly the
    # two forward triangles with a parametrized surface pinned to their corners.
    (q,) = old
    use = (q.n[q.f, 1] < -0.91).all(1)
    if use.sum() != 2:
        raise ValueError("wall front")
    points = q.p[np.unique(q.f[use])]
    lo, hi = points.min(0), points.max(0)
    l, r = np.split(points[np.argsort(points[:, 0])], 2)
    l, r = [w[np.argsort(w[:, 2])] for w in (l, r)]
    q.f = q.f[~use]
    s.parts.append(q)
    centers = [x for x in PAIRS if np.sign(x) == t]
    N = len(centers)
    width = 1.172 if t else 1.756
    mid = 3.83 if t else 5.73
    key = "incisions-" + str(t)
    SURF[key] = ("ffffff", 0.84, 1)
    fields = [column(PAIRS[c]) for c in centers]
    tex = np.hstack([item[0] for item in fields])
    depth = np.hstack([item[1] for item in fields])
    TEXTURES[key] = tex

    # Allocate samples only at cuts. In the gaps, UVs interpolate across
    # unused stone-coloured gutters at the edges of the motifs.
    def samples(centers, span, lo, hi, k):
        axis = [lo]
        uv = [0.0]
        for j, c in enumerate(centers):
            axis.extend(c + np.linspace(-0.5, 0.5, k + 1) * span)
            uv.extend((j + np.linspace(0.001, 0.999, k + 1)) / len(centers))
        return V([*axis, hi]), V([*uv, 1.0])

    x, u = samples(centers, width, lo[0], hi[0], 116)
    z, v = samples([mid], 2 * width, lo[2], hi[2], 224)
    a, b = np.meshgrid((x - lo[0]) / (hi[0] - lo[0]), (z - lo[2]) / (hi[2] - lo[2]))
    a = a[..., None]
    b = b[..., None]
    xyz = (1 - a) * ((1 - b) * l[0] + b * l[1]) + a * ((1 - b) * r[0] + b * r[1])
    u, v = np.meshgrid(u, 1 - v)
    cut = map_coordinates(depth, [v * 999, u * (500 * N - 1)], order=1)
    xyz[:, :, 1] += cut
    with s.group("hypostyle"):
        s.panel(xyz, key)
        face = s.parts[-1]
        face.uv = np.stack([u, v], -1).reshape(-1, 2)
        face.tint = q.tint
        face.cut = cut
        face.centers = centers
