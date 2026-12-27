"""Local metric grid, tied to the southwest corner of the precinct."""

from outer import corners
from forms import *
from functools import lru_cache
from math import hypot

CITADEL = (-776, -72)
GATE = (-402, 478, 19.0)
LANE = (-42, -505, -37.0)
COURT = (-392, -254, 7.0)
CAMP = (-357, 551, 20.5)
PADS = {"lane": (LANE, 25, 38), "court": (COURT, 30, 29), "gate": (GATE, 46, 32), "camp": (CAMP, 43, 35)}
WALL = V(
    [
        CITADEL,
        (-798, -190),
        (-778, -335),
        (-748, -559),
        (-682, -652),
        (-551, -749),
        (-386, -845),
        (-272, -865),
        (-180, -872),
        (-102, -793),
        (-11, -678),
        (48, -565),
        (91, -409),
        (140, -255),
    ],
    float,
)
FIRST = V([CITADEL, (-668, -71), (-570, -61), (-463, -70), (-311, -81), (-200, -77), (-152.35, -81)], float)
SECOND = V(
    [
        (-463, -70),
        (-453, 58),
        (-470, 211),
        (-472, 382),
        (-439, 478),
        (-365, 478),
        (-277, 389),
        (-229, 310),
        (-198, 258),
    ],
    float,
)
# Horizontal projection in plan, station 0 at the southwestern overpass.
twist = -0.138
E, NORTH, _ = yaw(twist)
ORIGIN = V([-149.0, -243.0, 0.0])


def tick(t, u=0, h=0):
    return ORIGIN - t * NORTH + u * E + h * Z


def address(x, y):
    a = x - ORIGIN[0]
    b = y - ORIGIN[1]
    return -a * NORTH[0] - b * NORTH[1], a * E[0] + b * E[1]


RISER = 0.186
# Four steps, intervals 4.50, 5.10 and 5.40 m in a 15 m sample.
MARKS = np.r_[
    np.linspace(0, 60, 16)[:-1],
    np.linspace(60, 116, 25)[:-1],
    116.0,
    120.5,
    125.6,
    131.0,
    np.linspace(134, 211, 49)[:-1],
    (np.arange(211.0, 518.0, 2.25)[:, None] + [0, 0.59]).ravel(),
    (np.arange(520.0, 600.0, 1.36)[:, None] + [0, 0.431]).ravel(),
    600.0,
]


def stepz(t):
    return -17.21 - RISER * (np.searchsorted(MARKS, t, side="right") - 1)


def width(t):
    return 8.1 + 21.9 * np.clip((t - 558) / 42, 0, 1)


def ease(x):
    a = np.clip(x, 0, 1)
    return a * a * (3 - 2 * a)


def blend(a, b, q):
    return a + (b - a) * q


def hill(x, y):
    x = np.asarray(x)
    y = np.asarray(y)
    dry = sin(0.013 * x + 0.005 * y) * 8 + 4 * cos(0.036 * y + 0.021 * x) + 1.6 * sin(0.079 * x - 0.061 * y)
    valley = 300 + 0.19 * y + 58 * sin((y + 191) * 0.0042)
    # The high western district drops to a central gully, then rises on the east spur.
    western = 27 + 12 * sin((x + 702) * 0.004) - np.maximum(0, -y - 180) * 0.083 + 6 * tanh2(y / 274)
    central = western - 43 * np.exp(-(((x + 178 - 0.065 * y) / 118) ** 2)) - 0.016 * np.maximum(0, -y - 100)
    crest = central - 20 * ease((x + 550) / 418) + 6 * tanh2(y / 137)
    h = crest + dry * 0.66 - 13
    h -= 58 * np.exp(-(((x + 919 + 95 * sin(y * 0.0029)) / 88) ** 2)) * ease((241 - y) / 443)
    h -= (
        82
        * np.exp(-(((y + 911 - 0.00104 * (x + 354) ** 2) / 124) ** 2))
        * ease((-x + 135) / 198)
        * ease((x + 980) / 197)
    )
    h -= 24 * ease((-y - 283) / 407) * ease((x + 440) / 302)
    kid = -104.0 + 47 * tanh2((y + 179) / 481) + dry * 0.352
    h = blend(h, kid, ease(1 - abs(x - valley) / 245))
    ridge = 84 + dry * 1.458 - 33 * ease((-y - 141) / 520) + 12 * sin((y - 59) / 166)
    h = blend(h, ridge, ease((x - valley) / 422))
    h += ease((np.maximum(abs(x), abs(y)) - 943) / 662) * (
        15
        + 43 * sin(0.004 * x + 0.006 * y) * cos(0.005 * y)
        + 28 * sin(x * 0.00278 - y * 0.008)
        + dry * 1.78
    )
    # Four-sided bench and the supports for the existing 22 m retaining walls.
    distance = np.maximum(np.maximum(x - 155, -184 - x), np.maximum(y - 241, -300 - y))
    h = blend(-22.8 + 0.32 * cos(x * 0.012 + y * 0.006), h, ease(distance / 105))
    t, u = address(x, y)
    base = -17.21 - RISER * np.interp(t, MARKS, np.arange(len(MARKS)))
    # Reconstruct both shoulders of the central valley from the level of each flight.
    foot = base - 1.18 - np.maximum(0, t - 600) * 0.134
    side = foot + (22 + 0.42 * dry) * ease((u - 8) / 115)
    side = blend(side, kid, ease((u - 131) / np.maximum(71, valley - x + u - 131)))
    west_edge = foot + np.clip(np.maximum(0, -u - 7) * 0.373, 0, 55) + dry * 0.289 * ease((-u - 15) / 95)
    left = blend(west_edge, western + dry * 0.355 - 8, ease((-u - 123) / 203))
    cross = np.where(u > 0, side, left)
    hollow = -921 + 0.00095 * np.maximum(0, -x - 223) ** 2
    cross = blend(cross, kid + 14 + dry * 0.38, ease((hollow - y + 134) / 173))
    weight = (
        ease((t + 27) / 92) * ease((x + 881) / 155) * ease((valley + 21 - x) / 45) * ease((y + 1325) / 310)
    )
    h = blend(h, cross, weight)
    q = np.maximum(abs(u) - 13 - ease((t - 510) / 95) * 13, np.maximum(-t, t - 629))
    h = blend(base - 1.12, h, ease(q / 44))
    # Seat the southern stairs on the original -20.75 m apron. No earth through paving.
    apron = np.maximum(np.maximum(abs(x) - 172, -y - 307), y - 246)
    h = blend(-22.86, h, ease(apron / 55))
    # A hollow below the southern pool. Keep the road above its bedding.
    h -= 5.37 * ease((t - 593) / 9) * ease((631 - t) / 10) * ease((36 - abs(u)) / 13)
    for key, (o, a, b) in PADS.items():
        slope = 0.104 if key == "lane" else 0.0
        d = np.maximum(abs(x - o[0]) - a, abs(y - o[1]) - b)
        transition = ease(d / 38)
        if key == "camp":
            transition = np.maximum(transition, ease((516 - y) / 12))
        h = blend(o[2] - 0.19 + (y - o[1]) * slope, h, transition)
    return h


tanh2 = np.tanh


def inside(x, y, boundary):
    yes = np.zeros(x.shape, "?")
    for (a, b), (c, d) in zip(boundary, np.roll(boundary, -1, axis=0)):
        if d != b:
            yes ^= ((y > b) != (y > d)) & (x < (c - a) * (y - b) / (d - b) + a)
    return yes


def avoid(x, y, q, line):
    a = np.full(x.shape, False)
    for p, r in zip(line, line[1:]):
        u, v = r - p
        t = np.clip(((x - p[0]) * u + (y - p[1]) * v) / (u * u + v * v), 0, 1)
        a |= (x - p[0] - u * t) ** 2 + (y - p[1] - v * t) ** 2 < q * q
    return a


def terrain(s):
    # Finer grid within the walls. Outlying ridges require fewer samples.
    x, y = np.meshgrid(
        np.r_[lin(-4100, -1120, 36)[:-1], lin(-1120, 930, 260), lin(950, 4100, 39)],
        np.r_[lin(-3650, -1070, 30)[:-1], lin(-1070, 816, 265), lin(837, 3550, 38)],
    )
    h = hill(x, y)
    a = (
        s.r.normal(0, 0.124, x.shape)
        + 0.166 * sin(0.096 * x + 1.3 * sin(0.052 * y))
        + 0.291 * sin(0.017 * y - x * 0.0177)
        + 0.37 * cos(x * 0.035 + y * 0.013)
    )
    b = ease(0.274 - 0.64 * a + 0.2 * cos(y * 0.013))
    tint = blend(V([0.518, 0.363, 0.202]), V([0.109, 0.154, 0.052]), b[..., None]) * (
        0.868 + 0.219 * a[..., None]
    )
    s.grid("Watershed", FLAT, xyz(x, y, h), x, y, tint)
    for p, q in zip(corners, corners[1:] + corners[:1]):
        e = q - p
        s.brick(
            "Bedrock",
            (p + q) * 0.5 + np.cross(Z, unit(e)) * 1.61 - Z * 40,
            [np.linalg.norm(e), 3.0, 37.21],
            stone * 0.722,
            FLAT,
            atan2(e[1], e[0]),
        )
    s.brick("Terrace foot", [0, -274, -30], [319.95, 45.96, 16.74], stone * 0.65)
    # Two staggered retaining courses on the eastern slope.
    for j in range(10):
        y = np.linspace(-860, 707, 165)
        x = 167 + 15.33 * j + 0.222 * y + 47 * sin(y * 0.0036 + 0.4) + 10.4 * cos(0.014 * y + j * 0.165)
        X0 = x[None, :] + V([-0.4, 0.04, 0.04, 1.082])[:, None]
        Y0 = y[None, :] + X0 * 0
        z = hill(X0, Y0) + V([-0.3, -1.0, 1.25, 1.31])[:, None]
        s.grid("Olive terraces", FLAT, xyz(X0, Y0, z), X0, Y0, stone * s.r.uniform(0.4, 0.72))


def land(x, y):
    """Height on the two actual triangles in each watershed grid cell."""
    ax, ay, z = mesh_heights()
    i = np.clip(np.searchsorted(ax, x) - 1, 0, len(ax) - 2)
    j = np.clip(np.searchsorted(ay, y) - 1, 0, len(ay) - 2)
    u = (x - ax[i]) / (ax[i + 1] - ax[i])
    v = (y - ay[j]) / (ay[j + 1] - ay[j])
    w = np.minimum(u, v)
    return (
        z[j, i] * (1 - np.maximum(u, v))
        + w * z[j + 1, i + 1]
        + (u - w) * z[j, i + 1]
        + (v - w) * z[j + 1, i]
    )


@lru_cache(None)
def mesh_heights():
    x = np.r_[lin(-4100, -1120, 36)[:-1], lin(-1120, 930, 260), lin(950, 4100, 39)]
    y = np.r_[lin(-3650, -1070, 30)[:-1], lin(-1070, 816, 265), lin(837, 3550, 38)]
    return x, y, hill(*np.meshgrid(x, y))
