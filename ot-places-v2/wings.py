"""Paired castings, pleated dyed screens and continuous linen UVs."""

from functools import lru_cache
import numpy as np
from math import pi
from mesh import V, X, Y, Z, ry, rz
from carve import Mould, place
from pattern import Pattern
from stone import SURF, TEXTURES


@lru_cache(None)
def kneeling():
    a = Mould("kneeling")

    def draw(*rows, axis=Y):
        a.detail(rows, "gold", n=12, k=4, aim=axis)

    # Build from the knees upwards. The head has a blank inclined face.
    a.shape(
        2,
        [
            (0.112, 0.836, 0, 0.094, 0.097),
            (0.181, 0.91, 0, 0.19, 0.159),
            (0.29, 0.937, 0, 0.154, 0.167),
            (0.391, 0.89, 0, 0.129, 0.121),
            (0.544, 0.823, 0, 0.132, 0.173),
            (0.631, 0.765, 0, 0.118, 0.186),
            (0.69, 0.745, 0, 0.085, 0.1),
            (0.726, 0.726, 0, 0.042, 0.065),
        ],
        "gold",
        32,
        3,
    )
    a.oval([0.737, 0, 0.721], [0.071, 0.067, 0.115], "gold", ry(-0.532))
    face = V([0.643, 0, 0.807])
    tilt = ry(-0.641)
    i = len(a.parts)
    a.shape(
        2,
        [
            (-0.134, -0.04, 0, 0.023, 0.039),
            (-0.098, -0.02, 0, 0.079, 0.073),
            (-0.028, 0, 0, 0.104, 0.095),
            (0.04, 0.009, 0, 0.105, 0.099),
            (0.097, 0.014, 0, 0.084, 0.082),
            (0.12, 0.014, 0, 0.056, 0.058),
            (0.135, 0.014, 0, 0.016, 0.023),
        ],
        "gold",
        26,
        3,
        power=0.794,
    )
    for p in a.parts[i:]:
        p.p[:] = p.p @ tilt.T + face
        p.n[:] = p.n @ tilt.T
    a.shape(
        2,
        [
            (0.693, 0.771, 0, 0.049, 0.093),
            (0.749, 0.74, 0, 0.096, 0.119),
            (0.83, 0.684, 0, 0.117, 0.126),
            (0.916, 0.617, 0, 0.112, 0.113),
            (0.969, 0.619, 0, 0.063, 0.06),
            (0.981, 0.622, 0, 0.018, 0.024),
        ],
        "gold",
        30,
        3,
        power=0.946,
    )
    a.ring(face + tilt @ V([0, 0, 0.056]), tilt @ Z, 0.104, 0.012, "gold", 32, 8)
    a.ring([0.88, 0, 0.418], ry(-0.361) @ Z, 0.134, 0.016, "gold", 32, 8)
    a.ring([0.877, 0, 0.438], ry(-0.361) @ Z, 0.135, 0.008, "gold", 32, 8)
    i = len(a.parts)
    # Folded under-leg, instep and the fluted robe over the thigh.
    a.shape(
        0,
        [
            (0.476, 0.091, 0.097, 0.038, 0.063),
            (0.537, 0.1, 0.103, 0.086, 0.103),
            (0.711, 0.096, 0.102, 0.09, 0.102),
            (0.946, 0.091, 0.08, 0.095, 0.08),
            (1.117, 0.097, 0.06, 0.061, 0.059),
            (1.201, 0.109, 0.041, 0.072, 0.04),
            (1.23, 0.112, 0.036, 0.03, 0.026),
        ],
        "gold",
        24,
        3,
        0.831,
    )
    draw(
        (0.521, 0.103, 0.108, 0.081, 0.087),
        (0.597, 0.097, 0.164, 0.115, 0.109),
        (0.803, 0.093, 0.25, 0.116, 0.125),
        (0.963, 0.07, 0.266, 0.11, 0.114),
        (1.059, 0.056, 0.247, 0.075, 0.063),
    )
    for j in range(5):
        u = j / 4
        draw(
            (0.496 + 0.079 * u, 0.157, 0.08 + 0.143 * u, 0.003),
            (0.625, 0.194, 0.109 + 0.14 * u, 0.014),
            (0.793 + 0.093 * u, 0.19, 0.155 + 0.141 * u, 0.012),
            (0.987 + 0.062 * u, 0.126, 0.191 + 0.116 * u, 0.004),
        )
    draw(
        (0.672, 0.095, 0.394, 0.006),
        (0.775, 0.126, 0.424, 0.013),
        (0.795, 0.143, 0.544, 0.018),
        (0.714, 0.177, 0.676, 0.014),
        (0.679, 0.062, 0.693, 0.007),
    )
    # Sleeves, bent elbow, forearm and hands resting on the knees.
    draw(
        (0.812, 0.089, 0.593, 0.09, 0.094),
        (0.761, 0.17, 0.601, 0.082, 0.09),
        (0.751, 0.205, 0.547, 0.081, 0.079),
        (0.719, 0.208, 0.457, 0.072, 0.073),
        (0.689, 0.199, 0.394, 0.059, 0.054),
    )
    draw(
        (0.703, 0.201, 0.423, 0.052, 0.052),
        (0.665, 0.198, 0.385, 0.052, 0.054),
        (0.587, 0.165, 0.331, 0.043, 0.046),
        (0.512, 0.115, 0.271, 0.031, 0.029),
    )
    draw(
        (0.542, 0.129, 0.291, 0.025, 0.026),
        (0.508, 0.115, 0.26, 0.045, 0.032),
        (0.473, 0.107, 0.201, 0.042, 0.024),
        (0.464, 0.105, 0.172, 0.026, 0.009),
    )
    draw(
        (0.526, 0.096, 0.275, 0.012),
        (0.496, 0.073, 0.259, 0.016),
        (0.464, 0.063, 0.231, 0.009),
    )
    for j in range(3):
        draw(
            (0.601, 0.087 + 0.021 * j, 0.936, 0.002),
            (0.681, 0.105 + 0.009 * j, 0.864 - 0.013 * j, 0.008),
            (0.727, 0.113, 0.796 - 0.023 * j, 0.008),
            (0.81, 0.108, 0.727 - 0.019 * j, 0.004),
        )
    # The arch carries two tiers of overlapping flights. Outermost tip at X=0.
    draw(
        (0.951, 0.127, 0.481, 0.053, 0.032),
        (1.092, 0.192, 0.733, 0.088, 0.091),
        (1.16, 0.202, 0.992, 0.052, 0.123),
        (1.035, 0.191, 1.184, 0.052, 0.108),
        (0.736, 0.174, 1.336, 0.038, 0.054),
        (0.397, 0.155, 1.387, 0.027, 0.029),
        (0, 0.146, 1.394, 0.009, 0.004),
    )
    for j in range(8):
        u = j / 7
        tip = 0.622 * (u**1.327)
        v = 0.15 + 0.107 * u
        draw(
            (1.144, 0.19 + 0.042 * u, 0.902, 0.03, 0.045),
            (1.097 - 0.079 * u, 0.21 + 0.063 * u, 1.161 - 0.161 * u, 0.033, 0.082),
            (0.858 - 0.083 * u, v + 0.091, 1.308 - 0.236 * u, 0.028, 0.065),
            (0.412 + 0.239 * u, v + 0.051, 1.393 - 0.44 * u, 0.024, 0.056 - 0.017 * u),
            (tip, v, 1.394 - 0.522 * u, 0.008, 0.006),
        )
        draw(
            (1.204, 0.227, 0.937, 0.014),
            (1.087 - 0.033 * u, 0.252 + 0.056 * u, 1.185 - 0.256 * u, 0.013),
            (0.882 - 0.03 * u, v + 0.119, 1.3 - 0.211 * u, 0.009),
            (0.523 + 0.207 * u, v + 0.092, 1.37 - 0.391 * u, 0.002),
        )
    for j in range(7):
        u = j / 6
        draw(
            (0.96, 0.142, 0.485, 0.029, 0.015),
            (1.137, 0.207 + 0.061 * u, 0.736 + 0.132 * u, 0.052, 0.082),
            (1.221 - 0.157 * u, 0.254 + 0.046 * u, 1.029 - 0.087 * u, 0.031, 0.079),
            (1.108 - 0.184 * u, 0.258 + 0.062 * u, 1.199 - 0.209 * u, 0.026, 0.068),
            (0.89 - 0.141 * u, 0.26 + 0.062 * u, 1.306 - 0.26 * u, 0.005, 0.008),
        )
    for j in range(5):
        u = j / 4
        draw(
            (0.897, 0.134, 0.506, 0.027, 0.047),
            (1.044, 0.216 + 0.068 * u, 0.676 + 0.145 * u, 0.049, 0.067),
            (1.149 - 0.115 * u, 0.256 + 0.068 * u, 0.889 + 0.113 * u, 0.027, 0.052),
            (1.209 - 0.211 * u, 0.269 + 0.066 * u, 1.062 + 0.036 * u, 0.007, 0.005),
        )
    a.mirror(i, 1)
    for p in a.parts:
        p.p[:, 0] = np.maximum(0, p.p[:, 0])
    return a.combine()


def figures(s, old, p, side, h):
    place(
        s,
        kneeling(),
        old[0].node,
        [0, p[1] * s.cubit, p[2] * s.cubit],
        rz(0 if side > 0 else pi),
        s.cubit,
    )


def motif(g):
    # Values encode stitches. Keep robe, head, hands and feather silhouettes legible.
    dark = "#0e0e0e"
    mid = "#787878"
    high = "#e5e5e5"
    white = "#ffffff"
    for sign in (-1, 1):

        def pts(*xy):
            a = V(xy, float).reshape(-1, 2)
            a[:, 0] = 500.0 + sign * a[:, 0]
            return a.ravel()

        g.area(
            mid,
            *pts(
                32,
                447,
                121,
                342,
                243,
                316,
                438,
                221,
                391,
                371,
                318,
                463,
                122,
                551,
                41,
                519,
            ),
            edge=dark,
            l=7,
        )
        for j in reversed(range(8)):
            x = 444 - 19 * j - 1.07 * j * j
            y = 202 + 65 * j - 1.9 * j * j
            a = 139 - 8 * j
            b = 372 + 19 * j
            g.area(
                high if j % 2 else white,
                *pts(
                    a - 5,
                    b + 33,
                    (x + a) * 0.5,
                    b - 32,
                    x,
                    y,
                    x - 18,
                    y + 54,
                    (x + a) * 0.5,
                    b + 36,
                ),
                edge=dark,
                l=7,
            )
            g.line(mid, 4, *pts(a, b + 16, (x + a) * 0.5, b + 2, x - 28, y + 52))
        for i in range(5):
            x = 257 - 28 * i
            y = 351 + 49 * i
            g.area(
                mid,
                *pts(
                    38,
                    428 + i * 15,
                    121 - i * 14,
                    370 + i * 29,
                    x,
                    y,
                    x - 27,
                    y + 53,
                    103 - i * 4,
                    476 + 22 * i,
                ),
                edge=dark,
                l=8,
            )
            g.line(
                white,
                8,
                *pts(75, 444 + i * 16, 129 - i * 9, 408 + i * 28, x - 30, y + 29),
            )
        g.line(high, 18, *pts(54, 414, 132, 343, 268, 308, 369, 253))
        g.line(mid, 12, *pts(53, 393, 142, 318, 270, 288, 376, 230))
        g.line(high, 20, *pts(50, 461, 94, 519, 176, 536))
    g.area(
        high,
        437,
        638,
        468,
        507,
        448,
        416,
        464,
        383,
        500,
        372,
        537,
        383,
        553,
        417,
        532,
        507,
        564,
        638,
        576,
        689,
        500,
        702,
        424,
        689,
        edge=dark,
        l=8,
    )
    g.line(mid, 18, 454, 416, 500, 454, 547, 416)
    g.line(mid, 19, 465, 509, 500, 519, 536, 509)
    for j in range(-2, 3):
        g.line(mid, 8, 500 + 11 * j, 538, 500 + 27 * j, 676)
    g.dot(high, 500, 326, 54, 57, dark, 9)
    g.line(mid, 11, 464, 325, 481, 293, 523, 295, 536, 324)
    g.line(high, 15, 424, 706, 500, 717, 577, 706)
    g.line(mid, 9, 416, 728, 500, 739, 584, 728)


@lru_cache(None)
def loom(roof):
    g = Pattern("#202020", 1000, 1000)
    motif(g)
    if not roof:
        for k in (92, 908):
            for b in [-29, -21, 21, 29]:
                g.line("#dddddd", 4, 0, k + b, 1000, k + b)
            for x in range(25, 1000, 50):
                g.line(
                    "#cccccc",
                    6,
                    x - 20,
                    k,
                    x,
                    k + 14,
                    x + 20,
                    k,
                    x,
                    k - 14,
                    x - 20,
                    k,
                    smooth=False,
                )
    stitch = np.array(g.img)[:, :, 0, None] / 255.0
    key = "woven-roof" if roof else "woven-screen"
    if roof:
        # Ivory field, blue-violet wings and madder thread.
        rgb = np.select(
            [stitch < 0.08, stitch > 0.8, stitch > 0.4],
            [V([115, 41, 72]), V([87, 112, 159]), V([144, 57, 77])],
            V([243, 224, 187]),
        )
    else:
        seq = [
            "193e7e",
            "612759",
            "ac2834",
            "ac2834",
            "612759",
            "193e7e",
            "e3d0b7",
            "193e7e",
            "612759",
            "ac2834",
        ]
        col = V([list(bytes.fromhex(c)) for c in seq])
        base = col[np.arange(g.w) // 100][None]
        rgb = base + 0.604 * (stitch - 0.125) * (V([255, 224, 230]) - base)
        ivory = V([184, 158, 166]) + 75 * stitch
        rgb = np.where((base[:, :, 1] > 160)[..., None], ivory, rgb)
    y, x = np.mgrid[: g.h, : g.w]
    light = (
        1
        + 0.047 * np.cos(x * pi / 2)
        + 0.043 * np.sin(y * pi / 2)
        + 0.023 * np.sin(pi * (x + y) / 4)
    )
    TEXTURES[key] = np.clip(rgb * light[..., None], 0, 255).astype("u1")
    SURF[key] = ("ffffff", 0.95, 1)
    return key


def curtain(s, old, y, width, height):
    n = 30 if width > 12 else 20
    a, t = np.meshgrid(np.linspace(0, 1, n * 14 + 1), np.linspace(0, 1, 21))
    p = np.stack(
        [
            (a - 0.5) * width,
            y - (0.086 + 0.035 * t) * np.cos(a * n * 2 * pi),
            height * t,
        ],
        -1,
    )
    with s.group(old[0].node):
        s.panel(p * s.cubit, loom(False))
        q = s.parts[-1]
        q.uv = np.stack([a * n / 10, (1 - t) * (2 if height == 10 else 1)], -1).reshape(
            -1, 2
        )
        q.tint = 1.0


def separate_fold(p, scale):
    # At the rear each gusset turns back along the diagonal t=d. Give its
    # two sides distinct positions, preserving the pin and the centre seam.
    from mesh import normals

    across, down, drop = p.corner
    if not drop.max():
        return
    g = p.p.reshape(p.weave_shape)
    t = down[None, :]
    d = drop[:, None]
    off = 0.004 * (t - d) * np.minimum(1, np.minimum(t, d) * 2) * scale
    g[:, :, 0] += 0.8 * np.sign(across[None, :]) * off
    g[:, :, 1] -= 0.6 * off
    # Ensure edges run along the crease on both left and right gussets.
    f = p.f.copy().reshape(-1, 2, 3)
    w = len(across)
    for j in range(len(drop) - 1):
        for i in range(w - 1):
            if (
                down[i + 1] > down[i]
                and drop[j + 1] > drop[j]
                and down[i + 1] > drop[j]
                and down[i] < drop[j + 1]
            ):
                a = j * w + i
                f[j * (w - 1) + i] = [[a, a + 1, a + w + 1], [a, a + w + 1, a + w]]
    p.f = f.reshape(-1, 3)
    p.n = normals(p.p, p.f).astype("f")


def roof(s):
    for p in s.parts:
        if p.node != "canopy-1":
            continue
        separate_fold(p, s.cubit)
        a = p.p.reshape(p.weave_shape) / s.cubit

        def length(axis):
            d = np.linalg.norm(np.diff(a, axis=axis), axis=-1)
            return np.pad(
                np.cumsum(d, axis=axis), [(int(axis == i), 0) for i in range(2)]
            )

        p.mat = loom(True)
        p.uv = np.stack([(length(1) - 14) / 3 + 0.5, length(0) / 4], -1).reshape(-1, 2)
