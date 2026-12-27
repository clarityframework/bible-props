"""Modelled brick beds, using the same parametric surface across each joint."""

from functools import lru_cache
import numpy as np
from scipy.ndimage import map_coordinates
from carve import Mould, place
from stone import SURF, TEXTURES
from pattern import Pattern
from mesh import V, rz, unit

umber = "#704729"
earth = "#a97039"
sand = "#e1aa54"
honey = "#f0bd65"
cream = "#fff0bf"
light = "#fff8db"
cream2 = "#e4c383"
blue = "#16456a"
slate = "#234256"
fired = "#ad5c30"


def profile(g, kind):
    lion = kind == "lion"
    bull = kind == "bull"
    dragon = kind == "dragon"
    b = cream if lion else honey if bull else "#eac789"
    ed = umber if not dragon else "#664627"

    def shape(m, *xy, z=0.048, r=44, l=4):
        g.area(m, *xy, depth=z, r=r, edge=ed, l=l)

    def mark(*s, w=4, m=umber):
        g.line(m, w, *s, engrave=True)

    def toe(x, y, back=False, far=False):
        if bull:
            shape(
                earth if far else blue,
                x - 23,
                y - 13,
                x + 9,
                y - 13,
                x + 32,
                y - 1,
                x + 36,
                y + 10,
                x - 24,
                y + 10,
                z=0.038,
                r=10,
            )
            mark(x + 5, y - 12, x + 13, y - 3, x + 14, y + 9, m=cream2)
        else:
            col = cream2 if far else b
            for t in range(3):
                u = x + t * 14 - 9
                shape(
                    col,
                    u - 13,
                    y - 25,
                    u + 6,
                    y - 22,
                    u + 18,
                    y - 6,
                    u + 16,
                    y + 7,
                    u - 9,
                    y + 8,
                    u - 15,
                    y - 4,
                    z=0.041 + 0.002 * t,
                    r=10,
                    l=3,
                )
                if dragon:
                    shape(
                        light,
                        u + 9,
                        y - 11,
                        u + 18,
                        y - 7,
                        u + 25,
                        y + 7,
                        u + 22,
                        y + 14,
                        u + 10,
                        y + 3,
                        z=0.036,
                        r=7,
                        l=2,
                    )
            if dragon and back:
                mark(x + 4, y - 56, x - 18, y - 42, x - 38, y - 27, w=8)

    # Tail, two distal legs, trunk, then the nearer stride.
    if dragon:
        shape(
            sand,
            376,
            334,
            276,
            378,
            201,
            430,
            132,
            437,
            70,
            395,
            53,
            331,
            69,
            261,
            96,
            229,
            85,
            279,
            84,
            337,
            107,
            376,
            161,
            396,
            235,
            349,
            309,
            285,
            377,
            288,
            z=0.039,
            r=26,
        )
        for i in range(8):
            mark(175 + i * 16, 394 - i * 8, 194 + i * 16, 410 - i * 8, w=3)
    elif lion:
        shape(
            b,
            365,
            303,
            295,
            301,
            237,
            326,
            178,
            359,
            118,
            410,
            72,
            415,
            41,
            390,
            68,
            385,
            118,
            376,
            185,
            327,
            251,
            291,
            324,
            277,
            z=0.038,
            r=18,
        )
        shape(earth, 94, 414, 56, 415, 31, 397, 33, 351, 54, 370, 83, 386, z=0.04, r=19)
    else:
        shape(
            b,
            342,
            289,
            297,
            310,
            256,
            367,
            199,
            454,
            137,
            489,
            110,
            513,
            115,
            484,
            170,
            447,
            244,
            335,
            305,
            277,
            z=0.036,
            r=12,
        )
        shape(
            earth,
            149,
            456,
            143,
            492,
            108,
            547,
            66,
            563,
            85,
            523,
            91,
            493,
            z=0.039,
            r=17,
        )
    shape(
        cream2 if lion else sand,
        355,
        351,
        407,
        413,
        427,
        484,
        403,
        542,
        417,
        589,
        440,
        629,
        430,
        641,
        387,
        637,
        366,
        589,
        338,
        527,
        334,
        481,
        292,
        397,
        303,
        353,
        z=0.039,
        r=33,
    )
    toe(417, 634, True, True)
    shape(
        cream2 if lion else sand,
        629,
        362,
        659,
        392,
        642,
        459,
        615,
        500,
        580,
        588,
        606,
        619,
        599,
        637,
        554,
        636,
        531,
        606,
        544,
        556,
        559,
        476,
        569,
        411,
        z=0.04,
        r=31,
    )
    toe(586, 633, False, True)
    mark(563, 569, 562, 521, 598, 463, m=earth)
    shape(
        b,
        281,
        316,
        363,
        274,
        528,
        278,
        627,
        245,
        711,
        248,
        769,
        289,
        785,
        362,
        751,
        425,
        685,
        449,
        511,
        429,
        379,
        418,
        304,
        436,
        275,
        401,
        z=0.053,
        r=101,
    )
    shape(
        b,
        378,
        321,
        390,
        367,
        360,
        438,
        324,
        483,
        315,
        521,
        270,
        551,
        222,
        609,
        220,
        627,
        192,
        637,
        151,
        629,
        169,
        592,
        227,
        524,
        251,
        481,
        274,
        450,
        264,
        392,
        268,
        330,
        318,
        293,
        z=0.054,
        r=56,
    )
    toe(187, 635, True)
    mark(336, 321, 304, 347, 301, 394, 324, 424, 315, 455, w=5, m=earth)
    mark(251, 535, 264, 524, 289, 524, m=earth)
    mark(343, 373, 332, 442, 280, 490, w=3)
    shape(
        b,
        677,
        322,
        719,
        361,
        731,
        414,
        756,
        473,
        783,
        519,
        837,
        589,
        880,
        616,
        888,
        634,
        834,
        637,
        803,
        607,
        751,
        560,
        707,
        505,
        670,
        464,
        640,
        407,
        z=0.052,
        r=54,
    )
    toe(863, 634)
    mark(683, 430, 711, 481, 721, 509, 740, 524, m=earth)
    mark(755, 506, 777, 555, 825, 604, m=earth)
    mark(376, 390, 467, 386, 534, 403, 578, 400, m=earth, w=3)
    if lion:
        # Wind-swept mane, recessed ear and open muzzle.
        shape(
            sand,
            399,
            303,
            480,
            293,
            548,
            249,
            626,
            199,
            716,
            176,
            784,
            217,
            798,
            366,
            745,
            429,
            679,
            471,
            618,
            445,
            529,
            430,
            481,
            409,
            421,
            403,
            472,
            364,
            426,
            355,
            472,
            329,
            z=0.053,
            r=74,
        )
        for j in range(4):
            for i in range(5):
                x = 490 + 47 * i + 17 * j
                y = 294 - 13 * i + j * 37
                g.area(
                    "#bb7a37" if (j + i) % 3 else "#996031",
                    x + 10,
                    y + 3,
                    x + 50,
                    y - 2,
                    x + 32,
                    y + 21,
                    x - 18,
                    y + 26,
                    x - 47,
                    y + 21,
                )
                mark(x - 43, y + 22, x + 16, y + 21, x + 51, y - 2, m=cream2, w=4)
                mark(x - 31, y + 18, x + 13, y + 13, x + 33, y + 6, w=2)
        shape(
            b,
            686,
            212,
            729,
            174,
            791,
            176,
            827,
            211,
            841,
            240,
            897,
            252,
            922,
            269,
            918,
            312,
            883,
            323,
            814,
            309,
            779,
            330,
            730,
            320,
            z=0.059,
            r=71,
        )
        shape(
            fired,
            772,
            303,
            831,
            297,
            882,
            309,
            849,
            340,
            872,
            372,
            823,
            387,
            788,
            369,
            z=0.046,
            r=34,
        )
        shape(
            b,
            769,
            322,
            799,
            338,
            844,
            360,
            902,
            347,
            902,
            369,
            855,
            397,
            805,
            395,
            778,
            375,
            z=0.055,
            r=20,
        )
        shape(
            cream2,
            734,
            247,
            703,
            241,
            690,
            204,
            697,
            179,
            730,
            190,
            751,
            213,
            z=0.052,
            r=24,
        )
        mark(734, 224, 711, 194, 708, 213, 715, 229, m=earth, w=7)
        shape(
            slate, 891, 251, 921, 261, 935, 273, 918, 291, 905, 279, z=0.054, r=11, l=3
        )
        for x, y in [(863, 315), (821, 309), (845, 316), (878, 359)]:
            d = 1 if y < 350 else -1
            g.area(
                light,
                x - 6,
                y - 4 * d,
                x + 7,
                y - 4 * d,
                x - 1,
                y + (25 if x == 863 else 14) * d,
                edge=umber,
                l=2,
                smooth=False,
            )
        mark(791, 230, 809, 235, 842, 254, m=earth)
        mark(817, 303, 857, 296, 893, 302, 917, 289, w=4)
        for x, y in [(871, 280), (849, 274), (855, 287), (875, 295), (892, 288)]:
            g.dot(umber, x, y, 3, 3)
        eye(g, 803, 248)
    if bull:
        # Hump, dewlap, long forehead and bifurcated horn.
        shape(
            b,
            524,
            279,
            608,
            218,
            654,
            193,
            711,
            222,
            745,
            245,
            780,
            253,
            802,
            292,
            766,
            381,
            745,
            431,
            708,
            447,
            698,
            430,
            669,
            445,
            658,
            424,
            623,
            398,
            632,
            347,
            579,
            319,
            z=0.056,
            r=82,
        )
        for i in range(4):
            x = 646 + i * 21
            mark(x + 44, 271, x - 8, 339, x - 13, 374, x + 8, 412, w=6, m=earth)
        shape(
            cream2,
            785,
            243,
            847,
            219,
            887,
            170,
            901,
            110,
            907,
            151,
            892,
            208,
            837,
            263,
            z=0.044,
            r=18,
        )
        shape(
            b,
            744,
            237,
            818,
            221,
            852,
            253,
            889,
            299,
            930,
            328,
            934,
            367,
            905,
            387,
            862,
            378,
            795,
            340,
            756,
            337,
            728,
            298,
            z=0.059,
            r=69,
        )
        shape(cream, 747, 252, 725, 219, 667, 208, 688, 243, 727, 268, z=0.044, r=20)
        mark(683, 219, 710, 232, 731, 247, m=earth, w=6)
        shape(
            cream,
            757,
            241,
            758,
            196,
            810,
            166,
            856,
            135,
            878,
            86,
            874,
            139,
            837,
            180,
            805,
            220,
            801,
            248,
            z=0.056,
            r=23,
        )
        mark(858, 140, 816, 175, 791, 210, 785, 243, m=sand, w=5)
        g.area(
            "#975a35",
            875,
            325,
            910,
            323,
            935,
            345,
            932,
            370,
            907,
            383,
            875,
            364,
            866,
            345,
        )
        g.dot(blue, 908, 343, 10, 7)
        mark(844, 351, 880, 367, 925, 368)
        mark(821, 285, 850, 302, 865, 329, m=cream, w=8)
        eye(g, 809, 275)
        for t in range(2):
            for j in range(4):
                x = 423 + 44 * j + 12 * t
                y = 310 + 41 * t
                mark(
                    x - 7,
                    y + 5,
                    x - 12,
                    y - 5,
                    x + 7,
                    y - 11,
                    x + 16,
                    y + 1,
                    x + 9,
                    y + 12,
                    x - 9,
                    y + 13,
                    m=earth,
                    w=4,
                )
    if dragon:
        shape(
            b,
            524,
            278,
            598,
            248,
            631,
            186,
            676,
            137,
            744,
            116,
            815,
            123,
            859,
            146,
            907,
            141,
            936,
            160,
            912,
            197,
            834,
            205,
            773,
            222,
            723,
            221,
            705,
            248,
            732,
            323,
            708,
            389,
            673,
            419,
            613,
            404,
            598,
            348,
            z=0.054,
            r=58,
        )
        shape(
            sand,
            734,
            141,
            754,
            92,
            803,
            70,
            836,
            38,
            823,
            84,
            781,
            125,
            777,
            151,
            z=0.049,
            r=21,
        )
        for i in range(6):
            x = 683 + i * 12
            y = 255 - i * 20
            mark(
                x - 6,
                y - 9,
                x - 57,
                y - 17,
                x - 53,
                y - 42,
                x - 79,
                y - 49,
                w=6,
                m=earth,
            )
        mark(838, 178, 893, 182, 927, 174, w=7)
        g.dot(blue, 916, 159, 7, 5)
        eye(g, 792, 159)
        shape(
            fired, 900, 179, 940, 198, 964, 191, 942, 210, 901, 187, z=0.032, r=4, l=1
        )
        g.line(fired, 4, 940, 204, 966, 213)
        for j in range(4):
            for i in range(10):
                x = 379 + 29 * i + 14 * (j % 2)
                y = 298 + 30 * j - 9 * np.sin(i * 0.7)
                mark(x - 13, y, x - 4, y + 11, x + 5, y + 11, x + 13, y, m=earth, w=4)
        for j in range(4):
            mark(
                704 - j * 4,
                230 + j * 20,
                687 - j * 4,
                231 + j * 20,
                653 - j * 5,
                209 + j * 22,
                m=earth,
                w=5,
            )
        mark(696, 338, 658, 352, 653, 398, w=7)
        shape(
            sand, 782, 206, 779, 264, 741, 303, 760, 266, 766, 199, z=0.036, r=11, l=2
        )
        shape(
            cream2, 760, 213, 752, 262, 714, 290, 738, 253, 741, 210, z=0.035, r=12, l=2
        )


def eye(g, x, y):
    g.area(
        cream,
        x - 25,
        y - 9,
        x - 11,
        y - 13,
        x + 17,
        y - 6,
        x + 23,
        y + 4,
        x + 2,
        y + 10,
        x - 14,
        y + 8,
        edge=slate,
        l=4,
    )
    g.dot(slate, x + 5, y, 10, 10)
    g.dot(cream, x + 8, y - 4, 2, 2)
    g.line(umber, 6, x - 32, y - 13, x - 8, y - 25, x + 17, y - 16)


@lru_cache(None)
def fired_bricks(kind):
    # One continuous mesh, including joints and background. All copies share local XYZ.
    bg = "#154f98" if kind != "dragon" else "#123d7b"
    g = Pattern(bg)
    if kind != "blank":
        profile(g, kind)
    # Leave a full border at the pilaster and retain a long stride.
    xi = np.rint((np.arange(g.w) - 85) / 0.833).astype(int).clip(0, g.w - 1)
    x = np.arange(g.w)[None, :]
    v = 1 - np.arange(g.h)[:, None] / g.h
    row = np.floor(v * 10).astype(int)
    t = (6 * x / g.w + 0.5 * (row % 2)) % 1
    t = np.minimum(t, 1 - t)
    dist = np.minimum(t * 0.61, np.minimum(v * 10 % 1, 1 - v * 10 % 1) * 0.295)
    tile = np.floor(6 * x / g.w + 0.5 * (row % 2))
    # The mortar has its own fired colour, including where the relief rises.
    rgb = (
        V(g.img, float)[:, xi]
        * (1 + 0.029 * np.sin(tile * 3.241 + row * 5.941))[..., None]
    )
    grout = V([60, 93, 115]) * 0.86
    rgb = np.where((dist < 0.0059)[..., None], grout, rgb)
    key = "brickwork-" + kind
    TEXTURES[key] = np.clip(rgb, 0, 255).astype("u1")
    SURF[key] = ("ffffff", 0.22, 1)
    zfield = (
        g.z - 0.0043 * np.minimum(1, np.asarray(g.groove) / 255) * (g.z > 0.0043)
    )[:, xi]

    def samples(n, b, joint):
        centres = np.arange(b + 1) / b
        allx = np.r_[
            np.linspace(0, 1, n + 1), centres - joint, centres + joint, centres
        ]
        return np.unique(np.round(np.clip(allx, 0, 1), 7))

    u, v = np.meshgrid(
        samples(204 if kind != "blank" else 12, 12, 0.0041),
        samples(150 if kind != "blank" else 10, 10, 0.0056),
    )
    # Use the exact grid coordinates for the crease, not the image resolution.
    row = (v * 10 + 1e-7).astype(int)
    x = np.abs((u * 6 + 0.5 * (row % 2) + 0.5) % 1 - 0.5)
    y = np.abs((v * 10 + 0.5) % 1 - 0.5)
    d = np.minimum(np.minimum(x * 0.61, y * 0.295), np.minimum(u, 1 - u) * 3.79)
    rise = map_coordinates(zfield, [(1 - v) * (g.h - 1), u * (g.w - 1)], order=1)
    face = 0.017 + 0.002 * np.sin(52 * u + 18 * v) * np.sin(v * np.pi) * np.sin(
        np.pi * u
    )
    crest = face + rise - 0.009 * np.maximum(0, 1 - d / 0.015) ** 1.4
    points = np.stack([u - 0.5, -crest, v], -1)
    s = Mould("brick-" + kind)
    s.panel(points, key)
    p = s.parts[0]
    p.uv = np.stack([u, 1 - v], -1).reshape(-1, 2)
    s.crest = rise
    s.bed = crest - rise
    s.layout = u, v, d
    return s


def walls(s):
    def panel(kind, x, y, z, w, h, t, R=None, group="gateway"):
        # Y displacement is in metres. Horizontal and vertical spacings vary by wall.
        basis = np.eye(3) if R is None else R
        place(s, fired_bricks(kind), group, [x, y, z], basis @ np.diag([w * t, 1, h]))

    def returns(group, x, y, z, w, h, R=None):
        # Carry the four perimeter edges into the supporting wall. No duplicate faces
        # between reliefs. The common edge elevation is exactly 17 - 9 = 8 mm.
        with s.group(group):
            a = V(
                [
                    [-w / 2, -0.008, 0],
                    [w / 2, -0.008, 0],
                    [w / 2, -0.008, h],
                    [-w / 2, -0.008, h],
                ]
            )
            b = a + [0, 0.092, 0]
            rot = np.eye(3) if R is None else R
            for i in range(4):
                q = V([a[i - 1], b[i - 1], b[i], a[i]]) @ rot.T + [x, y, z]
                s.quad(*q, "deep")

    for t in (-1, 1):
        returns("gateway", 7.21 * t, -0.089, 0.496, 7.58, 11.8)
        returns("gateway", 14.89 * t, 1.239, 0.425, 7.78, 2.95)
        returns("procession", 6.48 * t, -15.25, 0, 26.5, 2.016, rz(-t * np.pi / 2))
        returns("hall", t * 9.02, 42.465, 0.003, 14.44, 3.223)
        # Spandrels above and below the raised bands are made of blue bricks too.
        for j in range(4):
            for side in (-1, 1):
                x = t * 7.21 + side * 1.895
                panel(
                    "lion" if j % 2 else "bull",
                    x,
                    -0.089,
                    0.496 + j * 2.95,
                    3.79,
                    2.95,
                    -t,
                )
        for side in (-1, 1):
            x = t * 14.89 + side * 1.945
            panel("dragon", x, 1.239, 0.425, 3.89, 2.95, -t)
            s.count("dragons")
        # A continuous raised wainscot on the street and inside the hall.
        for j in range(8):
            panel(
                "lion",
                6.48 * t,
                -28.5 + (j + 0.5) * 26.5 / 8,
                0,
                26.5 / 8,
                2.016,
                t,
                rz(-t * np.pi / 2),
                "procession",
            )
        # The front of the back wall is behind the pilasters. These reliefs sit on a
        # masonry dado, with full returns to the stone, instead of hovering in air.
        shape = Mould("dado-" + str(t))
        shape.box([0, 0, 0], [14.44, 0.728, 3.226], "deep")
        place(s, shape, "hall", [t * 9.02, 42.832, 1.613])
        for j in range(4):
            panel(
                "lion",
                t * (3.605 + j * 3.61),
                42.465,
                0.003,
                3.61,
                3.223,
                -t,
                group="hall",
            )
        for index, (width, x, y, z, h, m) in enumerate(
            [
                (7.58, 7.21 * t, -0.089, 0, 0.496, "lapis"),
                (7.58, 7.21 * t, -0.089, 12.296, 1.814, "lapis"),
                (7.78, 14.89 * t, 1.239, 0, 0.425, "deep"),
                (7.78, 14.89 * t, 1.239, 3.375, 4.885, "deep"),
            ]
        ):
            from rivers import tiles

            with s.group("gateway"):
                tiles(s, x, y, z, width, h, m)
