from objects import *


def plain():
    m = Model(34)
    for j in range(-12, 13):
        m.brick(
            "writing-surface",
            [0, j * 0.151, -0.022],
            [4, 0.1496, 0.044],
            oak * m.r.uniform(0.52, 0.83),
            OAK,
        )
    m.brick("wall", [0, 1.83, 1], [4, 0.04, 2], walnut, TAR)
    m.save("desk")
    for i in range(2):
        m.paper("proof", [1.1 * i - 0.14, 0.192, 0.001], 0.28 * X, -0.384 * Y, 15 + i)
    m.save("pages")


if __name__ == "__main__":
    plain()
