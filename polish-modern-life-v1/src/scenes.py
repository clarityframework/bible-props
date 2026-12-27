from kit import *
from person import actor, X, Y, Z, D, oval
from care import make_recovery, fluorescent
from sanctuary import pew, cross
from rain import make_sedan
from kitchen import kitchen

LAYOUT = {
    "ward": ([1.88, -0.32, 0], 90, [0.644, -2.242, 1.246], [1.217, 0.16, 0.924], 31, "night"),
    "tea": ([3.08, -1.941, 0], 0, [3.427, -2.392, 1.39], [3.05, -1.276, 0.816], 39, "day"),
    "wake": ([2.488, 2.714, 0], -1, [-2.63, -3.621, 1.232], [0, 1.811, 1.162], 26, "dusk"),
    "rail": ([-0.737, 0.143, 0], 0, [0.551, -1.548, 1.381], [-0.958, 0.236, 1.358], 31, "day"),
    "chapel": ([0.201, 0.497, 0], 68, [-2.501, -2.13, 1.244], [0.21, 1.67, 1.28], 30, "dusk"),
    "sedan": ([-0.383, 0.001, 0], 0, [-1.08, 2.432, 1.397], [-0.315, 0.18, 1.011], 54, "night"),
}


def ward(l):
    make_recovery()
    for g in lights:
        g[3] *= 0.164
    light((1.919, 0.952, 1.457), 0.225, warm, 0.372, 0.196)


def bible(x, y, z, l):
    with at([x, y, z], 0.079):
        box("Binding", (0, 0, 0.005), (0.384, 0.254, 0.009), blueblack, "Canvas", 0.003)
        box("Spine", (0, 0, 0.019), (0.038, 0.243, 0.024), blueblack, "Canvas", 0.006)
        for d in D:
            box("Leaves", (d * 0.098, 0, 0.0215), (0.168, 0.244, 0.026), MILK, "Cotton", 0.005)
            u, v = np.meshgrid(np.linspace(0, 1, 41), np.linspace(-0.5, 0.5, 41))

            def arch(u):
                return 0.035 + 0.0087 * np.sin(pi * u) + 0.004 * np.sin(pi * 2 * u)

            p = np.stack([d * (0.003 + u * 0.181), 0.246 * v, arch(u) + v * 0.0008], 2)
            if l >= 3:
                fabric("Reading", p, "Text", MILK)
                parts["Reading"]["Text"][-1][2][:] = np.stack(
                    [0.5 + d * (0.493 * u + 0.003), 0.5 - 0.989 * v], 2
                ).reshape(-1, 2)
                continue
            fabric("Reading", p, "Cotton", MILK)
            for j in range(27):
                for i in range(2):
                    a = 0.095 + 0.433 * i
                    t = np.linspace(a, a + R(0.274, 0.364), 9)
                    coords = np.stack(
                        [d * (0.003 + t * 0.181), np.full_like(t, 0.074 - 0.0064 * j), arch(t) + 0.00052],
                        1,
                    )
                    tube("Columns", "Ink", coords, 0.000646, V(ink) * 1.16, 4)
            if d < 0:
                for w, h in [(0.002, 0.021), (0.014, 0.002)]:
                    box(
                        "Page cross",
                        [-0.092, 0.096 + (0 if h > 0.01 else 0.004), 0.0448],
                        [w, h, 0.0012],
                        wine,
                        "Ink",
                        0.00017,
                    )
        box("Ribbon", [0.001, -0.058, 0.037], [0.006, 0.172, 0.0014], wine, "Knit", 0.0004)


MILK = V([1, 0.972, 0.887])


def tea(l):
    rooms()
    for key in list(parts):
        if not key.startswith(("Kitchen", "FrostWindow", "EastPartition")):
            del parts[key]
    kitchen()
    door((1.467, 0.663, 0), pi / 2, lightblue)
    desk((3.086, -1.263, 0.759), 1.53, 0.862)
    seat((3.08, -1.941), pi, mark=False)
    bible(3.086, -1.289, 0.759, l)
    mug((3.377, -1.263, 0.759), 0.427, teal)
    light((3.65, -0.641, 2.324), 1.067, warm, 0.24, 0.228)
    light((4.25, 0.082, 1.519), 1.472, cool, 0.61, 0.148)
    stands.extend([[2.01, -1.074, 0], [3.007, -0.351, 180]])


def wake(l):
    shell(7.32, 8.82, 3.16, tone=(0.712, 0.681, 0.604), tile=False)
    for y in (-2.146, -1.247, -0.348, 0.551, 1.45):
        for d in D:
            for i in range(4):
                seat(
                    (d * (0.828 + i * 0.617), y), pi, w=0.493, tint=V([0.267, 0.172, 0.136]), mark=i == 1
                )
    for d in D:
        for y in (-1.57, 1.732):
            dome([d * 1.704, y, 3.141], 1.783, warm, 0.432)
    desk((0, 3.519, 0.801), 2.861, 0.58)
    blooms((0.537, 3.48, 0.801), 1.34, "Lilies")
    for i in range(2):
        box(
            "Picture",
            [0.089 + 0.014 * i, 3.479 - 0.038 * i, 1.036],
            [0.322 - i * 0.047, 0.044, 0.471 - 0.059 * i],
            umber if not i else ivory,
            "Oak",
            0.009,
            axis(-0.117),
        )
    stands.extend([[0, 0, 180], [-1.163, 2.673, 90]])


def rail(l):
    # A saloon car. Closed sliding doors, longitudinal rails and transverse seats.
    gbox("Floor", [0, 0, -0.061], [2.974, 10, 0.122], grey, "Enamel")
    gbox("Headlining", [0, 0, 2.43], [2.97, 10, 0.16], MILK, "White")
    gbox("End", [0, 4.926, 1.19], [2.97, 0.154, 2.38], lightblue, "White")
    for d in D:
        x = 1.462 * d
        for z, h in [(0.412, 0.826), (2.109, 0.563)]:
            gbox("Side panel", [x, 0, z], [0.11, 10, h], ivory, "White")
        for j in range(-2, 3):
            y = j * 1.911
            gbox("Window post", [x, y - 1, 1.34], [0.128, 0.244, 1.152], ivory, "Enamel")
            gbox("Window reveal", [x, y, 1.317], [0.097, 1.823, 1.163], ink, "Ink")
            gbox("Window", [x - d * 0.064, y, 1.303], [0.05, 1.619, 0.972], lightblue, "Pane")
            for e in D:
                gbox("Frame", [x - d * 0.09, y + e * 0.806, 1.308], [0.051, 0.047, 1.001], iron, "Steel")
        pole("Grip rail", "Steel", [d * 0.362, -4.982, 2.167], [d * 0.362, 4.92, 2.167], 0.021, iron, 16)
        for i in range(-8, 9):
            y = i * 0.559
            pole("Grips", "Ink", [d * 0.362, y, 2.17], [d * 0.362, y, 2.017], 0.014, umber, 9)
            ring("Grips", "Enamel", [d * 0.362, y, 1.951], 0.071, MILK, 0.013, axis(pi / 2))
        for j in range(-2, 3):
            gbox("Display strip", [d * 0.859, j * 1.958, 2.33], [0.185, 1.696, 0.042], ivory, "Lamp")
        for y in [-2.712, -1.733, 0.143, 1.123, 2.105, 3.171]:
            x = d * 0.737
            gbox("Plinth", [x, y, 0.197], [0.499, 0.401, 0.412], ink, "Steel")
            box("Upholstery", [x, y, 0.401], [0.541, 0.487, 0.103], blue, "Canvas", 0.033)
            box(
                "Upholstery",
                [x, y - 0.251, 0.781],
                [0.545, 0.115, 0.782],
                blue,
                "Knit",
                0.048,
                axis(0.058),
            )
            box("Linen", [x, y - 0.275, 1.078], [0.471, 0.136, 0.208], MILK, "Cotton", 0.032)
    for j in range(-2, 3):
        light([-1.292, j * 1.93, 1.476], 1.013, [1, 0.839, 0.632], 0.89, 0.102)
    stands.extend([[0.0, 1.0, 0], [0.0, -2.0, 0]])
    seats.extend([[0.737, 1.123, 0.452, 180], [-0.737, 2.105, 0.452, 180]])


def chapel(l):
    shell(7.62, 11.2, 4.21, tone=(0.943, 0.837, 0.674), tile=False)
    for d in D:
        for y in [-3.883, -2.752, -1.621, -0.49, 1.663, 2.794]:
            pew(1.898 * d, y, 2.321, True)
        for y in [-3.241, -0.062, 3.198]:
            dome((d * 1.868, y, 4.217), 1.842, warm, 0.811)
        for i in range(7 if d == 1 else 0):
            y = -4.713 + i * 1.572
            gbox("Truss", [0, y, 4.029], [7.53, 0.118, 0.208], 0.477, "Oak")
    cross((0, 5.361, 2.607), 2.015, 0.512)
    desk((0, 4.391, 0.892), 1.892, 0.706)
    blooms([0.64, 4.38, 0.892], 1.013)
    desk((-0.828, 0.496, 0.814), 1.204, 0.873)
    for i in range(3):
        book([-0.351, 0.572, 0.814 + i * 0.039], i * 0.045, "Hymn book", wine)
    stands.extend([[0.141, -1.773, 180], [-0.037, 2.706, 90]])


def sedan(l):
    make_sedan()
    seats.clear()
    for p in lights[-3:]:
        p[3] *= 0.45
    light((-0.884, 0.308, 1.351), 0.817, [0.579, 0.779, 1.0], 0.318, 0.021)


BUILD = dict(ward=ward, tea=tea, wake=wake, rail=rail, chapel=chapel, sedan=sedan)
