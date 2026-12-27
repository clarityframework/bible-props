"""Tabletop scale in six northern European interiors and exteriors."""

from objects import *
from people import figure

view.TIMES.update(
    candle=(18, 242, 2, (0.164, 0.246, 0.481), (0.142, 0.162, 0.246)),
    window=(17, 243, 0, (2.317, 1.632, 1.181), (0.413, 0.47, 0.625)),
    afternoon=(34, 202, 0, (1.317, 1.05, 0.79), (0.437, 0.479, 0.583)),
    ironlight=(12, 248, 1, (1.253, 1.056, 1.026), (0.262, 0.305, 0.383)),
    supper=(9, 232, 2, (0.421, 0.249, 0.149), (0.18, 0.199, 0.229)),
)


def writer(s, study):
    interior(s, not study)
    desk(s, study)
    figure(
        s, "writer", [0, 0, 0], 0, 1, "kersey", "felt" if study else "cloak", "write"
    )
    s.stand = [[-1.14, 0.24, 90]]


def study(s):
    writer(s, True)
    stacks(s)
    s.shot([-1.051, -0.306, 1.794], [-0.149, 0.618, 0.827], 38, "candle", 0.232, 0.006)


def workshop(s):
    interior(s)
    press(s)
    drying(s)
    figure(s, "printer", [0, 0, 0], 0, 1, "oat", "madder", "press")
    s.stand = [[-1.326, 0.284, 0]]
    s.shot([-2.116, -1.031, 1.49], [0.084, 0.73, 1.243], 29, "window", 0.4, 0.017)


def door(s):
    church(s)
    for j in range(4):
        figure(
            s,
            "reader" + str(j),
            [
                [-1.46, -0.43, 0],
                [-0.478, -0.123, 0],
                [0.791, -0.816, 0],
                [1.736, -0.151, 0],
            ][j],
            [-36, -29, 15, 34][j],
            [0.988, 1.03, 0.947, 0.973][j],
            ["madder", "kersey", "cloak", "bluecloth"][j],
            ["felt", "kersey", "flax", "wool"][j],
            "veil" if j == 2 else "reader",
        )
    s.stand = [[-1.78, -1.939, 90]]
    s.shot([-0.572, -3.972, 1.419], [0.13, 0.72, 1.623], 32, "afternoon", 0.25, 0.011)


def parcel(s):
    interior(s)
    cargo(s)
    figure(s, "packer", [-0.70273, 0.61, 0], -90, 0.961, "velvet", "felt", "reader")
    s.stand = [[1.758, 0.513, 180]]
    s.shot([0.663, -0.989, 1.514], [-0.117, 0.621, 0.987], 41, "window", 0.32, 0.011)


def cell(s):
    writer(s, False)
    s.stand = [[1.411, 1.076, 180]]
    s.shot([2.526, -0.304, 1.432], [-0.376, 0.502, 1.087], 37, "ironlight", 0.218, 0.01)


def kitchen(s):
    interior(s)
    table(s)
    pantry(s)
    figure(s, "reader", [0, 0, 0], 0, 0.99, "kersey", "wool", "reader")
    for j in range(3):
        figure(
            s,
            "listener" + str(j),
            [[0.944, 1.537, 0], [-0.161, 1.528, 0], [-1.433, 0.202, 0]][j],
            [153, -170, -89][j],
            [1.027, 0.709, 0.946][j],
            ["oat", "cloak", "madder"][j],
            ["felt", "bluecloth", "linen"][j],
            "veil" if j == 2 else "reader",
        )
    s.stand = [[1.16, -0.216, 156]]
    s.shot([2.415, -2.117, 1.584], [-0.158, 0.825, 1.185], 31, "supper", 0.569, 0.013)


SETTINGS = {f.__name__: f for f in (study, workshop, door, parcel, cell, kitchen)}
TITLES = dict(
    study="夜の筆記とギリシャ語の本",
    workshop="版から紙をはがす",
    door="戸口で掲示を読む",
    parcel="布の中の本",
    cell="格子の下での筆記",
    kitchen="食卓の朗読",
)


def make(name="study"):
    s = Stage(name)
    SETTINGS[name](s)
    return s


def ground(x, y):
    return 0.0


def card(s):
    info = s.layout()
    hour = "night" if s.wave else "day"
    return dict(
        name=s.root,
        kind="place",
        ja=TITLES[s.root],
        words=[TITLES[s.root], s.root],
        module="scenes.py",
        call=f"make('{s.root}')",
        world="medieval",
        hours=[hour],
        size_m=info["size_m"],
        ground="ground(x,y) -> z",
        stand=s.stand,
        views=[dict(**s.camera, hour=hour, says=TITLES[s.root])],
        light=dict(sun=info["light"]["sun"], lamps=s.lamps),
        never=["実在の遺構の測量", "年代を確定する用途"],
        **{"from": f"assets/{s.root}.glb, procedural forms. MIT licence."},
    )
