"""Compound windshield, clear centre, dew, rivulets and a wet forecourt."""

from vehicle import car
from cabmesh import rgb
from street import *


def windshield(u, t):
    v = np.sin(pi * t)
    x = (0.666 + 0.145 * t + 0.019 * v) * u
    y = 0.526 + 0.661 * t + 0.038 * (1 - u * u) * v
    z = 1.337 - 0.528 * t + (1 - u * u) * (0.043 + 0.028 * v)
    return np.stack([x, y, z], -1)


def weather():
    u, t = np.meshgrid(np.linspace(-1, 1, 84), np.linspace(0.008, 0.994, 61))
    p = windshield(u, t) - [0, 0.006, 0.005]
    frost = np.clip(
        0.31
        + u * u * 0.483
        + 0.501 * t**5
        + 0.158 * np.sin(t * 19 + 5 * u) * u
        - 0.317 * np.exp(-7.71 * ((u + 0.21) ** 2 + (t - 0.443) ** 2)),
        0.02,
        0.84,
    )
    fabric("Fog", p, "Condensate", frost[:, :, None] * [0.914, 0.979, 1.0], 0.7)
    for i in range(674):
        u = R(-0.98, 0.98)
        t = R(0.024, 0.943)
        r = R(0.0019, 0.0063)
        if i % 11 == 0:
            tau = np.linspace(t, min(0.98, t + R(0.041, 0.311)), 13)
            pos = windshield(u + 0.004 * np.sin(tau * R(19, 57)) + tau * 0.036, tau)
            tube("Trail", "Glass", pos + [0, 0.002, 0.002], r * 0.549, lightblue, 5)
        q = windshield(u, t)
        lathe(
            "Drops",
            "Dew",
            q,
            [(r * 0.074, -r), (r, 0), (0.71 * r, r * 0.55), (0.01 * r, r)],
            (0.286, 0.425, 0.494),
            7,
            axis(-0.696),
            stretch=(1, 1.417),
        )
    for i in range(764):
        p = R([-5, 2, 0.323], [5, 11.74, 4])
        v = V([0.144, 0.116, -1]) * R(0.021, 0.121)
        pts = [p, p + v, p + [0.003, 0, 0]]
        add("Rain", "Rain", pts, [[0, 1, 2]], V(pts)[:, [0, 2]], lightblue)


def make_sedan():
    vehicle = car()
    for it in vehicle.parts:
        n = it.node
        m = it.mat
        mat = {
            1: "Enamel",
            2: "Steel",
            3: "Lamp",
            4: "Coat",
            6: "Ink",
            7: "Glass",
            8: "Glass",
            13: "Mirror",
            14: "Ink",
        }.get(m.mode, "Enamel")
        c = V(rgb(m.color)) ** 1.637
        p = it.p
        normal = it.n
        uv = np.stack([p[:, 0] + 0.33 * p[:, 1], p[:, 2] + p[:, 1] * 0.763], 1)
        if np.any(np.linalg.norm(normal, axis=1) < 0.01):
            fix = np.linalg.norm(normal, axis=1) < 0.01
            normal[fix] = unit(p[fix] - p.mean(0))
        add(n, mat, p, it.f, uv, c, normal)
    weather()
    tissue((0.34, 0.847, 0.864), -0.038)
    book((-0.294, -0.923, 0.593), 0.193)
    pen((-0.302, -0.947, 0.632), 0.351)
    keys((0.028, -0.921, 0.594), 0.187)
    bag((0.394, -0.906, 0.591), -0.157)
    bottle((0.465, -0.572, 0.2445))
    details.extend(
        ["On_seat", "Tissue", "Reader", "Pen", "Keys", "Tote", "Bottle", "Drops"]
    )
    gbox("Lot", (0, 0, -0.103), (55, 48, 0.206), (0.158, 0.178, 0.206), "Earth")
    for x in [-4.116, -1.372, 1.372, 4.116]:
        gbox("Stripe", (x, -0.382, 0.003), (0.099, 5.447, 0.006), ivory, "White")
    for x in [-5.967, 6.119]:
        post((x, 6.771, 0))
        lights[-1][3:7] = [85, 0.848, 0.934, 1]
        lights[-1][7:] = [1.562, 0.011]
        tree((x * 0.697, 9.011, 0), 5.912, 26)
    gbox("Foyer", (0, 11.804, 2.03), (25, 1, 4.06), blueblack, "Earth")
    for x in range(-10, 10, 2):
        gbox(
            "Lobby",
            (x, 11.259, 1.51),
            (1.764, 0.156, 2.582),
            blueblack if x % 4 else (0.126, 0.158, 0.171),
            "Ink" if x % 4 else "Lamp",
        )
        for j in [-0.762, 0.763]:
            gbox("Mullion", (x + j, 11.164, 1.51), (0.071, 0.09, 2.624), ink, "Steel")
    for x in [-6.143, 6.143]:
        light((x, 10.028, 2.418), 25, (1, 0.654, 0.379), 1.351, 0.046)
    light((0, 0.182, 1.283), 0.298, (0.921, 0.826, 0.68), 0.237, 0.127)
    light((-0.233, 0.454, 0.94), 0.116, cool, 0.178, 0.179)
    light((0.027, -0.562, 1.191), 0.177, cool, 0.353, 0.33)
    stands.extend([[-1.653, -0.644, -90], [1.723, -0.17, 90]])
    seats.append([-0.383, -0.059, 0.508, 180])


def carpet(x, y):
    return 0.2445 if abs(x) < 0.643 and -0.58 < y < 0.61 else 0.0
