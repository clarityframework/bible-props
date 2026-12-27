"""Static tunic and wrap studies, front at -Y. No portrait reference."""

from setting import *

IVORY = V([0.894, 0.746, 0.521])
WINE = V([0.331, 0.038, 0.036])
PLUM = V([0.226, 0.065, 0.147])
JADE = V([0.037, 0.217, 0.183])
BLUE = V([0.052, 0.097, 0.211])
RUSSET = V([0.526, 0.188, 0.062])
LOAM = V([0.242, 0.115, 0.046])
DYE = [
    (IVORY, WINE, JADE),
    (EARTH, IVORY, LOAM),
    (IVORY, PLUM, IVORY),
    (IVORY, BLUE, EARTH),
    (EARTH, JADE, IVORY),
    (IVORY, WINE, IVORY),
    (IVORY, RUSSET, IVORY),
    (RUSSET, BLUE, PLUM),
    (JADE, LOAM, IVORY),
    (RUSSET, JADE, BLUE),
    (PLUM, JADE, RUSSET),
    (IVORY, PLUM, IVORY),
]


def clothes(key, female=False, monk=False):
    j = keys.index(key)
    area = region[j]
    silk = key in ("tablet", "oasis")
    s = Model(778 + j)
    a, b, c = DYE[j]
    if female and area not in (1, 2):
        a, b = b, a
    if monk:
        a, b, c = LOAM, IVORY, LOAM
    skin = V([0.452, 0.214, 0.109]) * [0.91, 0.737, 0.442, 1.16, 1.047, 0.395][area]
    shade = skin * 0.279
    short = (not female and (area in (1, 4) or key == "field")) and not monk
    hem = 0.433 if short else 0.104

    def cloth(t, h):
        r = np.interp(
            h,
            [hem, 0.69, 1.017, 1.12, 1.32, 1.389, 1.438],
            [0.276, 0.207, 0.163, 0.195, 0.222, 0.187, 0.093],
        )
        r += 0.012 * sin(13 * t + 4 * h) + 0.012 * cos(8 * t + 3.8 * h)
        return xyz(r * cos(t), r * 0.708 * sin(t), h + 0.011 * sin(3 * t + h))

    t, h = np.meshgrid(lin(0, 2 * pi, 81), lin(hem, 1.435, 54))
    coat = cloth(t, h)
    stripes = ((h - hem > 0.042) & (h - hem < 0.088)) | ((h - hem > 0.099) & (h - hem < 0.11))
    if area == 1:
        stripes |= (abs(abs(coat[:, :, 0]) - 0.101) < 0.016) & (h > 0.547)
    if area == 4:
        stripes |= (abs(coat[:, :, 0] - 0.312 * (h - 1.164)) < 0.019) & (h > 1.009) & (coat[:, :, 1] < 0)
    if female and silk:
        stripes |= (h > 1.088) & (h < 1.194)
    hue = np.where(stripes[..., None], b, a)
    s.grid("Tunic", FLAX, coat, t * 0.203, h, hue * (0.921 + 0.063 * cos(t * 13 + 4 * h))[..., None])
    s.profile(
        "Belt", [0, 0, 0], [(0.185, 0.942), (0.192, 0.961), (0.184, 1.047), (0.171, 1.054)], b, FLAX, 43
    )
    for sign in [-1, 1]:
        p = V([sign * 0.098, 0, 0])
        s.ball("Footwear", p + [0, -0.031, 0.057], [0.065, 0.134, 0.057], shade, 18)
        s.bar(
            "Leg",
            p + 0.043 * Z,
            p + 0.722 * Z,
            0.051,
            LOAM if silk else skin,
            CLOTH if silk else FLAT,
            13,
            0.082,
        )
        if area == 4:
            s.bar("Boot", p + 0.064 * Z, p + 0.313 * Z, 0.073, shade, WOOD, 14, 0.083)
        shoulder = V([sign * 0.16, 0, 1.342])
        cuff = V([sign * 0.312, -0.029, 0.852])
        u, v = np.meshgrid(lin(0, pi * 2, 27), lin(0, 1, 22))
        w = 0.093 + 0.031 * sin(pi * v) + 0.009 * sin(7 * u + 4 * v) + (0.068 if silk else -0.027) * v
        p = shoulder + v[..., None] * (cuff - shoulder) + xyz(cos(u) * w, sin(u) * w, 0.031 * cos(u) * sign)
        s.grid(
            "Sleeve", FLAX, p, u * 0.088, v * 0.49, np.where(((v > 0.793) & (v < 0.942))[..., None], b, a)
        )
        s.ball("Shoulder", shoulder, [0.096, 0.121, 0.093], a, 18, FLAX)
        s.ball("Hands", cuff - 0.069 * Z, [0.047, 0.059, 0.099], skin, 14)
        s.ball("Thumb", cuff + [-0.019 * sign, -0.039, -0.066], [0.024, 0.046, 0.051], skin, 11)
    s.bar("Neck", [0, 0, 1.374], [0, 0, 1.524], 0.075, skin, FLAT, 16, 0.067)
    s.ball("Head", [0, -0.013, 1.568], [0.109, 0.114, 0.144], skin, 24)
    for sign in [-1, 1]:
        p = V([0.046 * sign, -0.119, 1.583])
        s.ball("Eyes", p, [0.022, 0.008, 0.007], shade * 0.38, 12)
        s.bar("Brow", p + [0.018 * sign, 0, 0.019], p + [-0.019 * sign, 0, 0.025], 0.004, shade, FLAT, 6)
        s.ball("Ear", [sign * 0.109, 0, 1.559], [0.017, 0.021, 0.033], skin, 11)
    s.ball("Nose", [0, -0.123, 1.556], [0.016, 0.026, 0.033], skin, 14)
    s.ball("Mouth", [0, -0.118, 1.511], [0.024, 0.005, 0.004], WINE * 0.59, 11)
    s.ball("Hair", [0, 0.028, 1.618], [0.121, 0.124, 0.113], shade * 0.493, 21)
    if not female and not silk:
        s.ball("Beard", [0, -0.027, 1.459], [0.079, 0.081, 0.079], shade * 0.661, 17, FLAX)
    if silk:
        if female:
            s.ball("Bun", [0, 0.056, 1.733], [0.076, 0.082, 0.099], INK, 17)
        else:
            s.profile(
                "Cap",
                [0, 0.021, 1.596],
                [(0.134, 0.002), (0.127, 0.072), (0.091, 0.139), (0.004, 0.154)],
                INK,
                FLAX,
                23,
            )
    if monk or (female and not silk) or (key in ("white", "river", "gulf", "cone") and not female):
        # Draped crown falls in an open horseshoe, leaving the face clear.
        t, h = np.meshgrid(lin(-0.914, pi + 0.914, 53), lin(0, 1, 39))
        r = (
            0.019
            + 0.129 * np.sqrt(np.clip(8 * h, 0, 1))
            + 0.195 * h**1.88
            + 0.022 * h * sin(11 * t + h * 3)
        )
        z = 1.764 - 0.567 * h**1.311 + 0.056 * h * sin(3 * t)
        s.grid(
            "Headcloth",
            FLAX,
            xyz(r * cos(t), 0.873 * r * sin(t) + 0.006, z),
            0.22 * t,
            h * 0.58,
            np.where((h > 0.889)[..., None], a, c),
        )
        s.ball("Crown", [0, 0.021, 1.663], [0.136, 0.136, 0.107], c, 21, FLAX)
    if area in (0, 2, 3, 5) or monk:
        t, h = np.meshgrid(lin(-1.08, pi + 1.477, 68), lin(0, 1, 32))
        r = 0.136 + 0.192 * sin(h * 2.61) ** 0.54 + 0.021 * sin(11 * t + h * 3) + 0.046 * h
        z = 1.413 - h * (0.729 + 0.168 * cos(t + 1.14)) + 0.036 * sin(t * 3.21)
        s.grid(
            "Wrap",
            FLAX,
            xyz(r * cos(t), 0.78 * r * sin(t), z),
            t * 0.277,
            h * 0.62,
            np.where(((h > 0.833) & (h < 0.97))[..., None], b, c if female or area == 2 else b * 0.72),
        )
        if area == 2:
            for shift in [-0.012, 0.012]:
                s.bar(
                    "Woven trim",
                    [-0.214, -0.167, 1.075 + shift],
                    [0.173, -0.159, 1.385 + shift],
                    0.021,
                    b,
                    FLAX,
                    9,
                )
    return s


def attach(s, actor, p, name, scale):
    for label, k, v, f, places in actor.items():
        s.add(name + " " + label, k, (v, f))
        s.place[name + " " + label] = [(p, 0, scale)]


def pair(s):
    x, y, z = s.people
    for f in [False, True]:
        who = "woman" if f else "man"
        model = clothes(s.key, f)
        factor = 0.925 if f else 0.987
        for _, pieces in model.parts.items():
            for v, _ in pieces:
                v[:, :3] *= factor
        model.save(s.key + "-" + who)
        attach(s, model, [x + 1.218 * f, y, z], who, 1)
    if s.key == "column":
        attach(s, clothes(s.key, False, True), [0, 0, 18], "Ascetic", 0.966)
    if s.key == "cross":
        s.cams.append(([x + 0.78, y - 2.59, z + 1.12], [x + 0.614, y, z + 0.857], 23, 0))
        return
    s.cams.append(
        ([x + 1.09, y - 5.801, z + 1.22], [x + 0.614, y, z + 0.867], 53, 1 if s.key == "oasis" else 0)
    )
