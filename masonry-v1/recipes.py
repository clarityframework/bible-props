from bond import Wall, kinds
from dataclasses import replace

names = kinds + ["lime", "earth"]
specs = [
    Wall(kinds[0], door=1),
    Wall(kinds[1], window=0.83, seed=47),
    Wall(kinds[2], door=1, seed=57),
    Wall(kinds[3], window=0.66, seed=17),
    Wall(kinds[4], door=1, arch=True, seed=73),
    Wall(kinds[5], window=0.91, arch=True, seed=99),
    Wall(kinds[0], door=1, finish="lime", age=0.686, seed=43),
    Wall(kinds[3], window=0.76, finish="earth", age=0.64, seed=55),
]
configs = dict(zip(names, specs))
jp = [
    "ガリラヤの玄武岩",
    "ユダの石灰岩",
    "縁を彫った切り石",
    "日干しれんが",
    "焼きれんが",
    "中世の割石",
    "石としっくい",
    "日干しれんがと土塗り",
]


def views(i):
    x, z = [
        (0.78, 0.96),
        (0.966, 1.15),
        (0.897, 1.29),
        (0.757, 0.57),
        (1.566, 2.218),
        (0.947, 1.21),
        (0.32, 0.468),
        (0.73, 0.377),
    ][i]
    return [
        ([x - 0.075, -0.478, z + 0.024], [x, 0, z], 29),
        ([-0.86, -4.87, 1.84], [1.914, 0, 1.292], 36),
        ([6.45, -9.92, 2.08], [2, 0.21, 1.25], 50),
    ]
