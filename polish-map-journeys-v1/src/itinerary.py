"""Route knots are longitude, latitude. Elapsed playback is not historical time."""

from .tracks import places, exile, galilee
from .relief import Grid, km
import numpy as np

# The mainland and sea legs of Acts 27 and 28. North of Cyprus, south of Crete.
ports = {
    "Caesarea": "カイサリア",
    "Sidon": "シドン",
    "Myra": "ミラ",
    "Fair Havens": "良い港",
    "Malta": "マルタ",
    "Syracuse": "シラクサ",
    "Rhegium": "レギオン",
    "Puteoli": "プテオリ",
    "Rome": "ローマ",
}
ports_xy = dict(
    places,
    Sidon=(35.36, 33.56),
    Myra=(29.96, 36.22),
    Malta=(14.4, 35.94),
    Syracuse=(15.29, 37.06),
    Rhegium=(15.65, 38.10),
    Puteoli=(14.12, 40.82),
)
ports_xy["Fair Havens"] = (24.8, 34.93)
voyage = [
    "Caesarea",
    (34.81, 32.86),
    "Sidon",
    (35.43, 34.28),
    (35.55, 35.57),
    (35.06, 36.01),
    (33.4, 36.37),
    (31.33, 36.10),
    "Myra",
    (28.5, 36.37),
    (27.4, 36.53),
    (26.54, 36.52),
    (26.44, 35.26),
    (26.2, 34.89),
    "Fair Havens",
    (24.1, 34.84),
    (23.83, 34.62),
    (22.35, 34.79),
    (20.4, 34.72),
    (17.31, 35.39),
    "Malta",
    (15.43, 36.62),
    "Syracuse",
    "Rhegium",
    (15.56, 38.25),
    (15.13, 38.49),
    (14.80, 39.42),
    (13.93, 40.47),
    "Puteoli",
    (13.58, 41.26),
    (12.92, 41.45),
    "Rome",
]
routes = {"sea": voyage, "ascent": galilee[::-1], "exile": exile}
place_text = {
    "Babylon": "バビロン",
    "Jerusalem": "エルサレム",
    "Capernaum": "カペナウム",
    "Nazareth": "ナザレ",
    "Samaria": "サマリア",
    "Bethel": "ベテル",
    "Aleppo": "アレッポ",
    "Damascus": "ダマスコ",
    "Jericho": "エリコ",
    **ports,
}
title = {"sea": "ローマへの船旅", "ascent": "エルサレムへの上り", "exile": "バビロンへの道"}
era = {"sea": "1世紀", "ascent": "1世紀", "exile": "紀元前6世紀"}
area = {"sea": ((24.1, 37.21), 31.3), "ascent": ((35.28, 32.337), 3.39), "exile": ((39.65, 34), 15.65)}
# Approximate elevations, separate from the synthetic hillshade.
meters = np.array([-210, -142, -38, 96, 365, 92, 452, 628, 701, 879, 750])


def path(key):
    xy = np.array([ports_xy[p] if isinstance(p, str) else p for p in routes[key]])
    d = np.r_[0, km(xy[:-1], xy[1:]).cumsum()]
    return xy, d


def grid(key):
    return Grid(*area[key], 918, 440)
