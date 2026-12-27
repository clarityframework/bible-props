from land import *
from tomb import exterior, textile
import sys


def setting(key):
    if key == "opening":
        s = exterior()
        x, y = np.meshgrid(lin(0.36, 40, 52), lin(-16, 16, 85))
        s.grid("Soil", SOIL, xyz(x, y, -0.026), x, y, 0.84)
        ridge(s)
        for j in range(4):
            tree(s, [j * 1.98 + 1.4, (-1) ** j * (6.01 if j % 2 == 1 else 4.23), -0.051], 2.62, j)
        for j in range(236):
            x = s.r.uniform(0.92, 6)
            y = s.r.uniform(2.48, 4.64) * (-1) ** j
            grass(s, [x, y, -0.035], s.r.uniform(0.16, 0.47), j, True)
        return s
    if key == "unfolded":
        return textile(Model())
    if key in ["garden", "road"]:
        return travellers(orchard(Model(49 if key == "garden" else 803), key == "garden"), key == "garden")
    from shore import meal, shore

    if key == "meal":
        return meal()
    if key == "shore":
        return shore()
    raise KeyError(key)


if __name__ == "__main__":
    for key in sys.argv[1:] or ["opening", "garden", "road", "shore", "meal", "unfolded"]:
        setting(key).save(key)
