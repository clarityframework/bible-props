"""Six independent settings in metres. The entrance and the seal share a threshold."""

from atelier import *
from people import figure
from objects import (
    floor,
    slab,
    weeds,
    olive,
    distant,
    tomb,
    textile,
    oil,
    breakfast,
    fire,
    vessel,
    chips,
    spear,
    table,
)

view.TIMES.update(
    predawn=(3, -9, 3, (0.299, 0.286, 0.38), (0.177, 0.207, 0.33)),
    rise=(7, -8, 1, (2.6, 1.36, 0.686), (0.43, 0.487, 0.553)),
    shaft=(21, -167, 1, (3.64, 1.88, 0.97), (0.37, 0.391, 0.416)),
    quiet=(14, 154, 2, (0.069, 0.126, 0.231), (0.101, 0.133, 0.222)),
    first=(5, -13, 1, (2.26, 1.16, 0.51), (0.309, 0.35, 0.41)),
    watch=(29, 109, 3, (0.105, 0.14, 0.276), (0.083, 0.115, 0.201)),
)


def path(s):
    floor(s, 19, 39, 9, "soil")
    distant(s, 38)
    for i, (x, y, h) in enumerate(
        [(-4.1, 0.76, 1.33), (3.137, 5.4, 1.41), (-4.1, 8.21, 1.717), (5.1, 18, 1.8)]
    ):
        olive(s, "olive" + str(i), [x, y, 0], h)
    for i in range(12):
        weeds(
            s,
            "verge" + str(i),
            [(-1) ** i * (1.986 + 0.4 * sin(i)), i * 1.092 - 2.16, 0],
        )
    for i, (x, y, a, r, c, m) in enumerate(
        [
            (-0.689, 0.273, -4, 0.969, "bluecloth", "headcloth"),
            (0.646, 1.47, 8, 0.928, "madder", "flax"),
            (-0.16, 3.14, -16, 0.978, "oat", "cloak"),
        ]
    ):
        figure(s, "walker" + str(i), [x, y, 0], a, r, c, m, "walk", (-1) ** i)
    for j in range(2):
        chips(
            s, "pebbles" + str(j), [(-1) ** j * 1.222, -0.18, 0], 98, 0.21, 1.622, 0.057
        )
    s.stand = [[0, -1.67, 90]]
    s.shot([0.361, -3.28, 1.022], [0, 1.1, 0.95], 34, "predawn", 0.24, 0.048)


def opening(s):
    floor(s, 23, 37, -11)
    distant(s, -45)
    tomb(s, False)
    olive(s, "young-tree", [-0.702, -4.397, 0], 0.894)
    olive(s, "olive", [2.097, -8.357, 0], 1.342)
    for i in range(5):
        weeds(
            s, "grass" + str(i), [(-1) ** i * (0.755 + i * 0.023), -1.61 - i * 1.97, 0]
        )
    chips(s, "threshold", [0, -0.734, 0], 46, 0.229, 0.172, 0.043)
    s.stand = [[0.831, 2.732, -90]]
    s.shot([-0.522, 2.596, 0.691], [-0.025, 0, 0.645], 43, "shaft", 0.35, 0.055)


def fold(s):
    floor(s, 7.5, 5)
    slab(s, "wall", [0, 0.964, 0], [6.47, 0.65, 2.53], "wallrock", 0, 0.054)
    textile(s)
    s.stand = [[-1.74, -0.822, 60]]
    s.shot([0.41, -1.517, 1.429], [0.069, -0.06, 0.602], 32, "shaft", 0.256, 0.003)


def room(s):
    floor(s, 6.2, 5, 0, "silt")
    with s.item("walls", role="structure"):
        for sign in [-1, 1]:
            s.block([sign * 2.976, 0, 1.42], [0.248, 5, 2.84], "lime")
            s.block([sign * 1.715, 2.364, 0.964], [2.27, 0.272, 1.928], "chalk")
        s.block([0, 2.364, 2.384], [5.7, 0.272, 0.912], "chalk")
        s.block([0, 0, 2.946], [6.2, 5, 0.212], "oak")
        for i in range(6):
            s.block([0, i * 0.86 - 2.04, 2.74], [5.691, 0.14, 0.193], "cedar")
    with s.item("closed-door", [0, 2.26, 0]):
        for i in range(7):
            s.block([(i - 3) * 0.164, 0, 0.964], [0.163, 0.062, 1.928], "cedar", 0.003)
        s.block([0, -0.071, 1.036], [1.473, 0.077, 0.127], "pine", 0.01)
        for i in [-1, 1]:
            s.block([0.662 * i, -0.102, 1.013], [0.09, 0.138, 0.24], "oak")
    for i, (x, y, yaw, c, m) in enumerate(
        [
            (-1.509, 0.61, -94, "oat", "wool"),
            (1.556, 0.92, 81, "kersey", "oat"),
            (1.371, -0.748, 32, "bluecloth", "madder"),
        ]
    ):
        slab(s, "stool" + str(i), [x, y, 0], [0.49, 0.327, 0.398], "oak", yaw)
        figure(s, "seated" + str(i), [x, y, 0], yaw, 1, c, m, "sit")
    table(s)
    oil(s, [-0.508, -0.114, 0.384])
    vessel(s, "pitcher", [0.246, 0.112, 0.384])
    s.stand = [[0.098, 1.456, -90]]
    s.shot([-0.881, -2.41, 1.132], [0.026, 0.53, 0.893], 24, "quiet", 0.791, 0.009)


def lake(s):
    floor(s, 34, 14, -2, "road")
    with s.item("lake", [0, 5, 0.0003], role="water"):
        s.quad([-170, 0, 0], [170, 0, 0], [170, 56, 0], [-170, 56, 0], "sea")
    distant(s, 66)
    breakfast(s)
    for i in range(2):
        figure(
            s,
            "distant" + str(i),
            [4.16 + 1.32 * i, 4.31, 0],
            15 - i * 32,
            0.98,
            "oat",
            "kersey" if i == 0 else "madder",
            "wait",
        )
    chips(s, "shingle", [0, 4.903, 0], 306, 6.941, 0.09, 0.147)
    chips(s, "stones", [0, 1.972, 0], 167, 3.471, 0.567, 0.112)
    weeds(s, "rushes", [-1.771, 3.814, 0], 161)
    weeds(s, "shoregrass", [2.087, 0.82, 0], 78)
    s.stand = [[-1.2, 1.2, 0]]
    s.shot([-0.648, -1.516, 0.877], [0.324, 0.179, 0.479], 27, "first", 0.483, 0.048)


def guard(s):
    floor(s, 14, 12, -3)
    tomb(s, True)
    figure(s, "watchman", [-1.491, -1.319, 0], -82, 1.036, "madder", "kersey", "guard")
    fire(s, [1.188, -1.961, 0], True)
    spear(s)
    chips(s, "debris", [0, -0.84, 0], 48, 0.774, 0.08, 0.065)
    s.stand = [[0.103, -1.59, 90]]
    s.shot([-1.28, -4.731, 1.25], [0.009, -0.846, 0.831], 29, "watch", 0.481, 0.024)


SETTINGS = {f.__name__: f for f in (path, opening, fold, room, lake, guard)}
TITLES = {
    "path": "香料を運ぶ道",
    "opening": "岩室の内から見る朝",
    "fold": "別に置いた小さな布",
    "room": "閉じた戸と油灯",
    "lake": "湖畔の炭と魚とパン",
    "guard": "封と火を守る番兵",
}


def make(name="path"):
    s = Stage(name)
    SETTINGS[name](s)
    return s


def ground(x, y):
    return 0.0


def card(s):
    info = s.layout()
    hour = {
        "predawn": "night",
        "rise": "day",
        "shaft": "day",
        "first": "day",
        "quiet": "night",
        "watch": "night",
    }[s.time]
    return dict(
        name=s.root,
        kind="place",
        ja=TITLES[s.root],
        words=[TITLES[s.root], s.root],
        module="scenes.py",
        call=f"make('{s.root}')",
        world="bible",
        hours=[hour],
        size_m=info["size_m"],
        ground="ground(x,y) -> z",
        stand=s.stand,
        views=[dict(**s.camera, hour=hour, says=TITLES[s.root])],
        light=dict(sun=info["light"]["sun"], lamps=s.lamps),
        never=["実在の遺構の測量", "背景の山の歩行"],
        **{"from": f"assets/{s.root}.glb, procedural forms. MIT licence."},
    )
