"""Route stations, uncertainty, wind drift and an invertible journey clock."""


import numpy as np
from .legacy import TOWNS

places = {
    **TOWNS,
    "Sinai": (33.97, 28.54),
    "Shore": (32.47, 30.12),
    "Troas": (26.16, 39.75),
    "Philippi": (24.285, 41.01),
    "Iconium": (32.49, 37.87),
    "Aleppo": (37.15, 36.20),
    "Samaria": (35.266, 32.214),
}
exile = [
    "Babylon",
    (44.1, 32.79),
    (43.7, 33.31),
    (42.84, 33.63),
    (41.91, 34.16),
    (40.95, 34.44),
    (40.12, 35.29),
    (39, 35.91),
    (38.15, 35.95),
    "Aleppo",
    (36.74, 35.68),
    (36.59, 34.7),
    "Damascus",
    (35.86, 32.91),
    (35.68, 32.51),
    (35.56, 32.23),
    "Jericho",
    "Jerusalem",
]
galilee = [
    "Jerusalem",
    "Bethel",
    (35.29, 32.123),
    "Samaria",
    (35.32, 32.47),
    (35.27, 32.63),
    "Nazareth",
    (35.402, 32.77),
    (35.49, 32.808),
    (35.484, 32.885),
    "Capernaum",
]
