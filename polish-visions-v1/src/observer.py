"""A fully clothed witness, +Y forward. Landmarks are emitted in the same frame."""

from forms import *
from layout import *

SKIN = V([0.415, 0.214, 0.122])
INK = V([0.048, 0.024, 0.016])


def witness(s, k, level):
    p, deg = desc(k)["person"]
    coat = V(
        [
            [0.304, 0.056, 0.018],
            [0.33, 0.112, 0.052],
            [0.295, 0.18, 0.127],
            [0.242, 0.034, 0.019],
            [0.298, 0.074, 0.031],
            [0.238, 0.028, 0.007],
        ][KEYS.index(k)]
    )
    cloth = V([0.536, 0.431, 0.262])
    J = {}

    def fabric(name, rows, shade, thick=1):
        z, w, d, b = V(rows).T
        a, h = np.meshgrid(lin(0, 2 * pi, 54), z)
        phase = s.r.uniform(-1.65, 1.65)
        g = 0.014 * np.cos(10 * a + phase + 1.16 * h) + 0.007 * np.cos(14 * a + 2 * phase - 1.47 * h)
        g *= thick * (0.66 + 0.54 * (1 - h / 1.64))
        if level > 1:
            g += 0.008 * np.cos(5 * a + 11 * h) * np.exp(-32 * (h - 0.877) ** 2)
            h = h + 0.018 * np.sin(4 * a + phase) * np.exp(-11 * (h - z[0]) ** 2)
        if level >= 3:
            g += 0.005 * np.sin(21 * a + phase + 0.38 * np.sin(12 * h + 3 * a))
            g += 0.024 * np.cos(4 * a + 6 * h) * np.maximum(0.899 - h, 0)
        xyz1 = xyz((w[:, None] + g) * cos(a), (d[:, None] + g) * sin(a) + b[:, None], h)
        color = shade * (0.962 + g[..., None] * 4)
        if level > 1:
            color[1] *= 0.67
            color[-3] *= 0.713
        s.grid(name, CLOTH, xyz1, a, h, color)

    fabric(
        "Long coat",
        [
            [0.066, 0.214, 0.196, 0],
            [0.081, 0.214, 0.19, 0],
            [0.099, 0.217, 0.194, 0],
            [0.182, 0.216, 0.19, 0],
            [0.375, 0.198, 0.169, 0],
            [0.515, 0.184, 0.15, 0],
            [0.714, 0.185, 0.135, 0],
            [0.865, 0.173, 0.13, 0],
            [0.934, 0.16, 0.121, 0],
            [0.99, 0.173, 0.122, 0.008],
            [1.12, 0.182, 0.145, 0.009],
            [1.319, 0.196, 0.146, 0.021],
            [1.387, 0.175, 0.121, 0.022],
            [1.427, 0.065, 0.082, 0.025],
        ],
        cloth,
    )
    fabric(
        "Mantle cloak",
        [
            [0.387, 0.219, 0.213, -0.033],
            [0.409, 0.219, 0.212, -0.033],
            [0.434, 0.217, 0.206, -0.033],
            [0.599, 0.199, 0.186, -0.025],
            [0.831, 0.199, 0.174, -0.017],
            [1.037, 0.194, 0.159, -0.005],
            [1.192, 0.211, 0.175, 0.002],
            [1.294, 0.257, 0.175, 0.006],
            [1.342, 0.248, 0.161, 0.009],
            [1.385, 0.206, 0.141, 0.012],
            [1.441, 0.116, 0.109, 0.02],
            [1.46, 0.079, 0.069, 0.021],
        ],
        coat,
    )
    J["Hips"] = V([0.0, 0, 0.927])
    s.bar("Neck", [0, 0.022, 1.358], [0, 0.043, 1.532], 0.068, SKIN)
    s.ball("Head", [0, 0.045, 1.559], [0.093, 0.113, 0.124], SKIN, 22)
    s.ball("Head", [0, 0.142, 1.555], [0.024, 0.034, 0.032], SKIN, 12)
    s.ball("Head hair", [0, 0.016, 1.594], [0.106, 0.122, 0.106], INK, 20)
    if level >= 2:
        for i in range(18):
            u = i * 0.35
            s.ball(
                "Head hair",
                [0.076 * cos(u), 0.008 + 0.089 * sin(u), 1.555 + 0.025 * sin(u)],
                [0.031, 0.032, 0.053],
                INK * s.r.uniform(0.69, 1.45),
                9,
            )
        s.ball("Scarf", [0, 0.007, 1.418], [0.165, 0.129, 0.06], coat * 0.731, 21, CLOTH)
    for d, side in [(-1, "Left"), (1, "Right")]:
        for n, a in (
            ("Thigh", [0.088, 0, 0.927]),
            ("Knee", [0.09, d * 0.039, 0.513]),
            ("Foot", [0.097, d * 0.054, 0.089]),
            ("Toe", [0.097, 0.174 + d * 0.054, 0.031]),
        ):
            J[side + n] = V(a) * [d, 1, 1]
        s.ball("Sandals", [d * 0.097, 0.052 + d * 0.054, 0.038], [0.061, 0.142, 0.038], INK, 20)
        s.bar("Ankle skin", [d * 0.096, d * 0.054, 0.042], [d * 0.096, d * 0.046, 0.197], 0.049, SKIN)
        shoulder = V([d * 0.179, 0, 1.324])
        e = V([d * 0.225, -0.018, 0.989])
        w = V([d * 0.226, 0.054, 0.79])
        J[side + "UpperArm"], J[side + "Elbow"], J[side + "Hand"] = shoulder, e, w
        s.ball("Sleeve", shoulder, [0.072, 0.083, 0.07], coat, 14, CLOTH)
        s.bar("Sleeve", shoulder, e, 0.09, coat, CLOTH, 14, 0.064)
        s.ball("Sleeve", e, [0.068, 0.062, 0.067], coat, 14, CLOTH)
        s.bar("Sleeve", e, w, 0.064, coat * 0.757, CLOTH, 14, 0.043)
        u = unit(w - e)
        s.ball("Hand", w + u * 0.035, [0.023, 0.042, 0.06], SKIN, 16)
        for j, tag in enumerate(("Index", "Middle", "Ring", "Pinky")):
            pt = w + u * 0.077 + (j - 1.5) * Y * 0.016
            for f in range(4):
                J[side + tag + str(f + 1)] = pt
                if f == 3:
                    break
                end = pt + (0.025 - 0.003 * f) * unit(u - d * X * (0.119 + f * 0.134))
                s.bar("Hand", pt, end, 0.008, SKIN, FLAT, 8)
                pt = end
        s.ball("Hand", w + [d * 0.009, 0.051, -0.041], [0.014, 0.018, 0.036], SKIN, 10)
    a = np.radians(deg)
    for n in dict.fromkeys(name for name, _ in s.parts):
        s.at(n, p, a)
    s.joints = {name: v @ yaw(a) + p for name, v in J.items()}
