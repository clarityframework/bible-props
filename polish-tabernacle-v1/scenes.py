"""Independent human-scale views of textile, metalwork and masonry."""

from objects import *
from people import figure

view.TIMES.update(
    desert=(11, 19, 1, (2.369, 1.439, 0.813), (0.491, 0.472, 0.436)),
    lamps=(15, 168, 1, (0.281, 0.145, 0.078), (0.101, 0.119, 0.163)),
    sanctuary=(12, 163, 2, (0.815, 0.488, 0.267), (0.133, 0.139, 0.178)),
    clerestory=(27, 71, 0, (2.796, 2.061, 1.255), (0.371, 0.408, 0.415)),
    gate=(26, 127, 0, (2.025, 1.753, 1.245), (0.462, 0.503, 0.642)),
)


def camp(s):
    floor(s, 340, 145, 25, "dune")
    distant(s, 83)
    encampment(s)
    for i in range(44):
        x = (-1) ** i * (16.53 + 6.24 * ((i // 2) % 3))
        y = -4.328 + 8.291 * (i // 6)
        roof(s, x, y, 22 * sin(i * 0.84), i)
    for i in range(3):
        figure(
            s,
            "camp" + str(i),
            [-1.237 + i * 0.825, -4.0 + i * 1.08, 0],
            -4 + i * 3,
            0.89 + i * 0.052,
            "oat",
            ["bluecloth", "madder", "kersey"][i],
            "veil" if i == 1 else "road",
        )
    s.stand = [[0, -6.03, 90]]
    s.shot([22.138, -24.316, 13.784], [0.467, 15.98, 1.132], 33, "desert", 0.49, 0.0024)


def bread(s):
    chamber(s)
    lampstand(s, "lampstand", [-1.298, 4.53, 0], -19)
    tray(s)
    figure(s, "attendant", [0.621, 6.421, 0], -63, 1.003, "linen", "flax", "wait")
    s.stand = [[0, 2.22, 90]]
    s.shot([0.231, 1.245, 1.269], [0.016, 4.819, 0.974], 29, "lamps", 0.221, 0.011)


def veil(s):
    chamber(s)
    lampstand(s, "lampstand", [-1.628, 4.231, 0], -66)
    tray(s)
    figure(s, "officiant", [0, 6.381, 0], 0, 1.029, "linen", "linen", "priest")
    s.stand = [[0.807, 4.112, 90]]
    s.shot([0.42, 3.061, 1.316], [-0.009, 6.701, 1.083], 36, "lamps", 0.247, 0.006)


def hall(s):
    sanctuary(s)
    figure(s, "keeper", [0.423, 11.714, 0], 27, 0.998, "linen", "flax", "wait")
    s.stand = [[0.127, 4.197, 90]]
    s.shot([-0.943, 0.087, 1.307], [0.005, 10.537, 1.829], 29, "sanctuary", 0.29, 0.011)


def columns(s):
    palace(s)
    for i in range(2):
        figure(
            s,
            "visitor" + str(i),
            [(-1) ** i * 0.506, 4.064 + i * 0.587, 0],
            (-1) ** i * 9,
            1 - i * 0.043,
            ["oat", "bluecloth"][i],
            ["kersey", "madder"][i],
            "wait",
        )
    figure(s, "ruler", [0, 17.763, 1.18], 171, 1.031, "linen", "gold", "royal")
    s.stand = [[0.412, 2.176, 90]]
    s.shot([-2.014, -1.883, 1.42], [0.342, 11.71, 3.416], 26, "clerestory", 0.4, 0.007)


def gate(s):
    portal(s)
    for i in range(10):
        x = (-1) ** i * (0.745 + 0.71 * sin(2.616 * i))
        figure(
            s,
            "traveller" + str(i),
            [x, -4.392 + 1.16 * i, 0],
            15 * sin(i * 1.961),
            0.932 + 0.071 * cos(i * 2.18),
            ["kersey", "madder", "oat", "goat"][i % 4],
            ["cloak", "oat", "bluecloth"][i % 3],
            "road" if i % 3 else "veil",
            (-1) ** i,
        )
    s.stand = [[-1.741, -6.048, 90]]
    s.shot([-3.01, -13.412, 1.459], [0.411, 0, 4.269], 21, "gate", 0.3, 0.009)


SETTINGS = {f.__name__: f for f in (camp, bread, veil, hall, columns, gate)}
TITLES = dict(
    camp="荒れ野の天幕と囲い",
    bread="燭台とパンの机",
    veil="幕の前の亜麻の衣",
    hall="金の灯の二列",
    columns="柱の広間と遠い高座",
    gate="釉薬の門を抜ける列",
)


def make(name="camp"):
    s = Stage(name)
    SETTINGS[name](s)
    return s


def ground(x, y):
    return 0.0


def card(s):
    info = s.layout()
    hour = "day"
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
