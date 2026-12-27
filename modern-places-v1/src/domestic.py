from kit import *
from bed import bed, chair, table
from kitchen import kitchen
from tree import window_tree


def home(zone):
    rooms()
    for key in list(parts):
        if not key.startswith(
            ("Bed", "WestWindow", "WestPartition")
            if zone == "bed"
            else ("Kitchen", "FrostWindow", "EastPartition")
        ):
            del parts[key]
    if zone == "bed":
        door((-1, 0.0615, 0), -pi / 2, lightblue)
        outlet((-2.096, 2.309, 0.364))
        outlet((-2.926, -2.599, 0.364), pi)
        window_tree()
        # The centre is clear. Frost thickness varies over the lower and side edges.
        for left, right in [(-1.89, 0.0775), (0.0775, 2.045)]:
            u, v = np.meshgrid(np.linspace(left, right, 68), np.linspace(0, 1, 19))
            thick = (
                0.138
                + 0.032 * np.sin(44 * u)
                + 0.079 * np.sin(11 * u)
                + 0.04 * np.sin(5 * u)
            )
            thick += 0.628 * np.exp(-13 * np.minimum(u - left, right - u)) + 0.15 * R(
                0.01, 1, u.shape[1]
            )
            z = 0.378 + v * thick
            p = np.stack([-4.78 + u * 0, u, z], 2)
            fabric("Ice", p, "Condensate", (0.91 - v[:, :, None] * 0.516) * lightblue)
            gbox(
                "Cross",
                (-4.785, (left + right) / 2, 1.33),
                (0.133, right - left, 0.042),
                ivory,
                "White",
            )
    else:
        door((1.467, 0.663, 0), pi / 2, lightblue)
        outlet((4.633, 1.391, 1.197), -pi / 2)
        outlet((1.504, -1.63, 0.338), pi / 2)


def bedroom(i):
    home("bed")
    bed()
    chair()
    table()
    table_nodes = ["Bedside", "Phone", "Water", "Book", "Specs"]
    chair_nodes = ["Chair", "Jacket", "Sleeves", "BedShoes"]
    bed_nodes = ["Bedstead", "Sheet", "Pillow", "Quilt", "Turnback", "FootThrow"]
    old = V([-2.96, 0.884, 0])
    new = [old, [-2.725, -1.218, 0], [-3.159, 0.092, 0]][i]
    a = [0, pi, pi / 2][i]
    pose(bed_nodes + table_nodes, old, a, new)
    pose(
        chair_nodes,
        [-4.019, -1.67, 0],
        [0, 3.016, 1.947][i],
        [[-4.019, -1.67, 0], [-1.79, 1.721, 0], [-1.794, 1.664, 0]][i],
    )
    if i == 1:
        pose(["Frame"], [-2.838, 2.272, 0], pi, [-2.829, -2.562, 0])
    if i == 2:
        pose(["Frame"], [-2.838, 2.272, 0], 0, [-3.491, 2.272, 0])
    for x, y, z, p, r, b in [
        (-1.638, 1.328, 0.654, 0.018, 0.067, 0.149),
        (-1.736, 1.415, 0.643, 0.012, 0.049, 0.082),
        (-1.923, 1.424, 0.702, 0.022, 0.247, 0.086),
    ]:
        light(spin(a) @ (V([x, y, z]) - old) + new, p, (0.477, 0.713, 1), r, b)
    light((-4.346, -0.485, 1.656), 0.379, (0.564, 0.813, 1.0), 0.614, 0.18)
    light((-1.692, -1.297, 1.853), 0.239, (0.537, 0.798, 0.939), 0.892, 0.205)
    details.extend(["Phone", "Water", "Book", "Specs", "Jacket", "BedShoes"])
    stands.extend(
        [
            [[-1.677, 0.307, 131], [-3.124, -1.131, 180]],
            [[-2.795, 0.548, 12], [-1.481, -0.588, 0]],
            [[-1.679, -0.795, 0], [-2.814, -1.483, 180]],
        ][i]
    )


def dining():
    home("kitchen")
    m = parts["FrostWindow"]
    m["Mirror"] = m.pop("Pane")
    kitchen()
    desk((3.086, -1.263, 0.759), 1.53, 0.862)
    for x in [2.675, 3.444]:
        seat((x, -1.981), pi, mark=False)
        lathe(
            "Place",
            "Enamel",
            (x, -1.412, 0.76),
            [
                (0.001, 0),
                (0.078, 0),
                (0.133, 0.024),
                (0.132, 0.03),
                (0.059, 0.009),
                (0.001, 0.008),
            ],
            ivory,
            40,
        )
        for j in range(3):
            pole(
                "Crumb",
                "Cotton",
                (x + 0.02 * j, -1.44, 0.77),
                (x + 0.02 * j, -1.432, 0.779),
                0.007,
                honey,
                6,
            )
        pole(
            "Cutlery",
            "Steel",
            (x + 0.172, -1.507, 0.765),
            (x + 0.172, -1.312, 0.765),
            0.005,
            iron,
        )
        for j in range(3):
            pole(
                "Cutlery",
                "Steel",
                (x + 0.166 + 0.006 * j, -1.345, 0.765),
                (x + 0.166 + 0.006 * j, -1.29, 0.765),
                0.002,
                iron,
            )
        mug((x - 0.167, -1.206, 0.76), 0.41, sea)
    blooms((3.123, -1.099, 0.76), 0.911)
    book((2.569, -0.974, 0.76), -0.215)
    dome((3.11, -1.19, 2.63), 1.741, warm, 0.568)
    dome((3.363, 1.15, 2.63), 1.741, warm)
    details.extend(
        [
            "Kettle",
            "HerbPot",
            "Towel",
            "Cup",
            "Rinse",
            "Reader",
            "Posy",
            "Cutlery",
            "Mug",
        ]
    )
    stands.extend([[2.672, 1.156, 180], [3.46, 0.327, 0]])
