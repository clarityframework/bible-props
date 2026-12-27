from forms import *
from mesh import pivots

gold = (0.97, 0.62, 0.21)
purple = (0.297, 0.029, 0.236)


def hinge(x, y, z, w, h, degrees=0, hand=1, name="Door", bars=False, brass=False):
    # x,y is the pin. The inside face swings towards +Y, even for paired leaves.
    assert 0 <= degrees <= 110
    name = "Leaf_" + name
    assert name not in pivots
    pivots[name] = ((x, y, z), hand * np.deg2rad(degrees), hand)

    def at(u, v, t):
        return x + hand * u, y + v, z + t

    steel = "Bronze" if brass else "Iron"
    tint = gold if brass else (0.22, 0.23, 0.25)
    for u, s in pieces(0.024, w - 0.022, 0.163, 0.16):

        def board(b, t):
            block(
                name,
                "Timber",
                at(u, 0, (b + t) / 2),
                (s - 0.002, 0.073, t - b),
                R(0.38, 0.74),
                0,
                0.0045,
                0.58,
                1,
            )

        if bars and 0.23 * w < u < 0.77 * w:
            board(0.021, h * 0.59)
            board(h * 0.79, h - 0.017)
            pole(name, "Iron", at(u, 0, h * 0.58), at(u, 0, h * 0.8), 0.016, tint, 9)
        else:
            board(0.021, h - 0.017)
    for t in (0.168 * h, 0.55 * h, 0.832 * h):
        block(name, "Timber", at(0.5 * w, -0.06, t), (w - 0.048, 0.057, 0.135), 0.59, 0, 0.004, 0.57, 1)
        block(name, steel, at(0.396 * w, 0.044, t), (0.79 * w, 0.017, 0.07), tint, 0, 0.004)
        for a in np.arange(0.11, w - 0.05, 0.163):
            pole(name, steel, at(a, -0.092, t), at(a, 0.06, t), 0.016, tint, 10, 0.012)
        pole("Hinge", steel, at(0, 0, t - 0.131), at(0, 0, t + 0.119), 0.023, tint, 16)
        block("Hinge", steel, at(-0.069, -0.018, t - 0.07), (0.166, 0.027, 0.056), tint)
        pole(name, steel, at(0, 0, t - 0.042), at(0, 0, t + 0.042), 0.035, tint, 20)
    for sign in (-1, 1):
        u = 0.8 * w
        t = min(h * 0.46, 1.1)
        pole(name, steel, at(u, 0.028 * sign, t), at(u, 0.081 * sign, t), 0.055, tint, 20, 0.02)
        tube(
            name,
            steel,
            [
                at(u + 0.063 * cos(a), 0.081 * sign, t - 0.059 + 0.063 * sin(a))
                for a in np.linspace(0, 2 * pi, 31)
            ],
            0.009,
            tint,
            8,
        )


def jamb(x, y, w, h, degrees, z=0, d=0.4, bars=False, brass=False):
    for side in [-1, 1]:
        slab(
            "Jamb",
            x + side * (0.5 * w + 0.084),
            y,
            z,
            0.152,
            d + 0.194,
            h,
            "Paving" if brass else "Timber",
            0.61,
        )
    slab("Lintel", x, y, z + h, w + 0.67, d + 0.202, 0.201, "Paving" if brass else "Timber", 0.72)
    hinge(x - w * 0.5 + 0.019, y + 0.5 * d + 0.124, z, w - 0.023, h, degrees, bars=bars, brass=brass)


def bench(x, y, z, places=1, side=0, name="Bench", yaw=0):
    w = 0.686 * places
    theta = np.deg2rad(yaw) + side

    def at(u, v, h):
        return spin(theta) @ [u, v, h] + [x, y, z]

    for i in (-1, 1):
        for j in (-1, 1):
            pole(
                name,
                "Timber",
                at(i * (w * 0.5 - 0.078), j * 0.147, 0),
                at(i * (w * 0.5 - 0.086), j * 0.134, 0.415),
                0.046,
                0.7,
                10,
                0.039,
            )
        block(name, "Timber", at(0, i * 0.123, 0.34), (w - 0.138, 0.056, 0.089), 0.59, theta, 0.004)
    block(name, "Timber", at(0, 0, 0.409), (w, 0.42, 0.062), 0.76, theta, 0.005, 0.35, 1)
    return [
        [*at((i - (places - 1) * 0.5) * 0.686, 0, 0.44).round(4).tolist(), round(theta * 180 / pi, 4)]
        for i in range(places)
    ]


def back(x, y, h, mat="Timber", col=0.66):
    for side in (-1, 1):
        lathe(
            "Seat",
            mat,
            (x + side * 0.316, y + 0.2, 0),
            [(0.052, 0), (0.049, h - 0.1), (0.058, h - 0.073), (0.056, h), (0.01, h)],
            col,
        )
        for z in [0.44, 0.72, h - 0.12]:
            pole(
                "Seat",
                "Bronze",
                (x + side * 0.316, y + 0.2, z),
                (x + side * 0.316, y + 0.2, z + 0.034),
                0.061,
                gold,
                24,
            )
        pole(
            "Seat",
            "Timber",
            (x + side * 0.303, y - 0.16, 0.402),
            (x + side * 0.303, y - 0.16, 0.69),
            0.047,
            0.67,
        )
        slab("Seat", x + side * 0.303, y, 0.661, 0.52, 0.106, 0.077, "Timber", 0.69, pi / 2)
    slab("Seat", x, y + 0.2, 0.41, 0.594, 0.065, h - 0.48, "Wool", purple)
    for z in [0.453, h - 0.125]:
        slab("Seat", x, y + 0.19, z, 0.69, 0.09, 0.059, "Bronze", gold)
    for w, d in [(0.281, 0.036), (0.036, 0.361)]:
        block("Seat", "Bronze", (x, y + 0.161, h - 0.388), (w, 0.012, d), gold, 0, 0.003)


def barred(x, y, z, w, h, count=5):
    for a in np.linspace(x - w / 2, x + w / 2, count + 2)[1:-1]:
        pole("Grille", "Iron", (a, y, z), (a, y, z + h), 0.014, (0.15, 0.16, 0.17))
    for b in (z + h * 0.18, z + h * 0.82):
        pole("Grille", "Iron", (x - w / 2, y, b), (x + w / 2, y, b), 0.021, (0.13, 0.12, 0.11))


def fabric(x, y, z, w, h, sign=1, angle=0):
    u, v = np.meshgrid(np.linspace(0, 1, 88), np.linspace(0, 1, 111))
    wave = np.sin(8.5 * pi * u + 0.61 * np.cos(v * 4.1 + u * 2))
    taper = np.exp(-(((v - 0.38) * 7.2) ** 2))
    a = w * (u - 0.5) * (1 - 0.53 * taper) + sign * taper * 0.18
    b = 0.061 * wave + 0.014 * np.cos(u * 31.5 * pi + v) - 0.14 * np.sin(v * pi * 2.3) ** 2
    t = h * v + 0.025 * np.cos(2 * u * pi) + 0.015 * wave + 0.08 * (1 - v) * (u - 0.5) ** 2
    p = np.stack((a, b, t), 2)
    add(
        "Drape", "Wool", p, grid(*u.shape), np.stack((u * w, v * h), 2), purple, rot=angle, pos=[x, y, z]
    )
    for row in [3, 5, 41, 43, 105, 107]:
        tube("Drape", "Bronze", (p[row] + [0, -0.007, 0]) @ spin(angle).T + [x, y, z], 0.0074, gold, 6)
    for i in range(8):
        a0 = spin(angle) @ p[41, i * 11 + 4] + [x, y - 0.004, z]
        pole("Drape", "Bronze", a0, a0 + [0, 0, -0.096], 0.0045, gold, 7, 0.013)


def shutters(x, y, z, w, h):
    for side in (-1, 1):
        planks(
            "Shutter", x + side * (w * 0.73 + 0.025), y - 0.274, z, 0.48 * w, h, side * 0.07, 0.88, False
        )
    slab("Sill", x, y, z - 0.062, w + 0.22, 0.61, 0.067, "Paving", 1.0)


def sill_lamp(x, y, z, h=0.795):
    standard(x, y, z, 0.61, h, "Lamp")


def room_box(
    w, d, h, win, door_x, door_width, angle, faceMat="Stucco", z=0, door_h=2.14, backMat=None, shade=0.93
):
    section(
        "WindowWall", -w / 2, w / 2, d / 2 + 0.2, h + z, win, False, 0.4, backMat or faceMat, shade, z
    )
    section(
        "Entrance",
        -w / 2,
        w / 2,
        -d / 2 - 0.2,
        h + z,
        [(door_x - door_width / 2, door_x + door_width / 2, z, z + door_h)],
        False,
        0.4,
        faceMat,
        shade,
        z,
    )
    for s in (-1, 1):
        section(
            "SideWall",
            -d / 2 - 0.39,
            d / 2 + 0.39,
            s * (w / 2 + 0.2),
            h + z,
            (),
            True,
            0.4,
            faceMat,
            shade,
            z,
        )
    jamb(door_x, -d / 2 - 0.2, door_width, door_h, angle, z, brass=faceMat == "Chalk")
    ceiling("Ceiling", -w / 2, w / 2, -d / 2, d / 2, h + z)
