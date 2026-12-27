from forms import *

TEAL = V([0.024, 0.12, 0.144])


def visitor(s, label, color, k):
    r = s.r
    skin = V([0.37, 0.166, 0.085]) * r.uniform(0.781, 1.156)
    mat = [stone * 0.67, cedar, TEAL, verd, roof, red][(k + 1) % 6]
    # A separate, asymmetric wrap and trailing edge break the tubular outline.
    z, rad = V(
        [
            [0.114, 0.245],
            [0.21, 0.239],
            [0.517, 0.187],
            [0.88, 0.139],
            [0.921, 0.154],
            [0.97, 0.143],
            [1.18, 0.194],
            [1.34, 0.209],
            [1.399, 0.135],
            [1.413, 0.087],
        ]
    ).T
    a, zs = np.meshgrid(lin(0, pi * 2, 54), z)
    R = rad[:, None] * (1 + 0.062 * cos(9 * a + 1.48 * zs) + 0.045 * sin(4 * a + 3.77 * zs))
    s.grid(
        label, CLOTH, xyz(0.75 * R * cos(a), R * sin(a), zs + 0.013 * cos(a * 7 + zs)), a * 0.166, zs, color
    )
    s.profile(label, [0, 0, 0], [(0.154, 0.874), (0.158, 0.951), (0.156, 0.962)], cedar * 0.621, WOOD, 14)
    s.ball(label, [0, 0, 1.548], [0.116, 0.1, 0.148], skin, 12)
    s.bar(label, [0, 0, 1.3], [0, 0, 1.49], 0.07, skin, CLAY, 9)
    s.ball(label, [-0.108, 0, 1.552], [0.024, 0.024, 0.033], skin, 7)
    for side in (-1, 1):
        P = V([0.0, 0.174 * side, 1.29])
        q = V([-0.059, 0.226 * side, 1.062])
        s.bar(label, P, q, 0.088, color * 0.929, CLOTH, 9, 0.068)
        tip = (
            V([-0.257, 0.135 * side, 1.07 + 0.116 * sin(k + side)])
            if (k + side) % 3 == 0
            else V([-0.103, 0.231 * side, 0.841])
        )
        s.bar(label, q, tip, 0.062, skin, CLAY, 7, 0.041)
        s.ball(label, tip, [0.043, 0.045, 0.081], skin, 7)
        s.ball(label, [-0.103, 0.045 * side, 1.566], [0.011, 0.013, 0.006], dark, 6)
        s.ball(label, [0.192 * side - 0.051, 0.089 * side, 0.054], [0.132, 0.059, 0.053], cedar * 0.42, 8)
        s.bar(
            label, [0.192 * side, 0.089 * side, 0.048], [0, 0.087 * side, 0.32], 0.054, skin, CLAY, 8, 0.063
        )
    s.profile(
        label,
        [0.007, 0, 1.538],
        [(0.108, 0.029), (0.119, 0.087), (0.093, 0.141), (0.037, 0.169), (0.003, 0.171)],
        mat,
        FLAX,
        12,
        0.043,
    )
    a, b = np.meshgrid(lin(-2.14, 1.89 + k * 0.093, 21), lin(0, 1, 12))
    h = 1.395 + 0.09 * cos(a) - b * (0.68 + 0.225 * cos(a * 2.53 + 0.76 * k))
    R = 0.15 + 0.083 * sin(pi * b) ** 0.49 + 0.041 * b + 0.02 * cos(a * 8 + 4 * b)
    s.grid(
        label,
        CLOTH,
        xyz(0.78 * R * cos(a), 1.093 * R * sin(a), h),
        a * 0.19,
        h,
        mat * (0.836 + 0.115 * cos(7 * a + 2 * b))[..., None],
    )
    if k % 2 and k > 2:
        s.ball(label, [-0.074, 0, 1.47], [0.079, 0.091, 0.106], cedar * 0.48, 9)
