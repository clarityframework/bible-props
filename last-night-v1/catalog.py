"""Camera tuples: eye, look point, horizontal angle, air density."""

from rooms import DECK
from mesh import V, Z
from view import draw, pack

VIEWS = {
    "upper": ("upper", (0, -5.36, DECK + 2.44), (0, -0.327, DECK + 0.69), 105),
    "street": ("upper", (6.98, -10.865, 1.342), (2.173, -6.253, 2.478), 86),
    "hall": ("court", (-0.53, -2.962, DECK + 1.454), (0.171, 1.21, DECK + 1.358), 88),
    "lower": ("court", (-0.289, -2.875, 1.353), (0.111, 1.5, 1.328), 91),
    "door": ("shutter", (-0.762, -2.051, 1.444), (0.044, 1.717, 1.021), 79),
    "basin": (
        "upper",
        (-3.24, -5.209, DECK + 1.222),
        (-3.607, -4.397, DECK + 0.555),
        67,
    ),
    "cup": ("service", (0.30, -0.235, 0.235), (0.232, 0.122, 0.061), 47),
    "loaf": ("service", (0.042, -0.201, 0.265), (-0.004, 0.166, 0.02), 46),
    "leaf": ("service", (-0.31, -0.077, 0.231), (-0.274, 0.238, 0.044), 47),
    "lamp": ("service", (-0.132, 0.254, 0.136), (-0.06, 0.425, 0.024), 45),
    "pour": ("service", (0.489, 0.062, 0.251), (0.181, 0.39, 0.102), 57),
    "bolt": ("shutter", (0.834, 0.192, 1.374), (0.29, 2.409, 1.114), 59),
    "place": ("upper", (1.558, -4.317, DECK + 1.073), (1.885, -2.615, DECK + 0.31), 72),
    "people": (
        "upper",
        (0.025, -5.136, DECK + 2.618),
        (0.05, -0.412, DECK + 0.652),
        109,
    ),
    "faces": (
        "upper",
        (0.082, -0.456, DECK + 0.853),
        (-0.655, 1.229, DECK + 0.491),
        69,
    ),
}


def shot(name):
    who, eye, target, fov = VIEWS[name]
    return V(eye), V(target), fov, 0.0025


def render(scene, geo, name, phase, width=1920, aa=2, rays=4):
    return draw(geo, shot(name), phase, width, aa, rays, scene.lights)
