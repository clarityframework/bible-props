"""Rebuild the three independent sets from metric construction parameters."""

from forms import *
import sys, os

R = 0.75
CX = 0.1505
CY = -1.36
CZ = 0.65
DOOR = 0.315
SILL = 1.30
FRONT = -0.52
ARCH = -1.84
RAD = 1.025
SLAB = 0.375


def door(s, x, inside):
    # One cut-out surface, with shared coordinates all the way around the opening.
    a, b, lo, hi = (-1.92, 0.475, -0.21, 1.76) if inside else (-2.50, 1.68, -0.12, 2.14)

    def knots(ks):
        return np.unique(np.concatenate([lin(l, h, ceil((h - l) / 0.031)) for l, h in zip(ks, ks[1:])]))

    y = knots([a, -DOOR, DOOR, b])
    z = knots([lo, 0, SILL, hi])
    y, z = np.meshgrid(y, z)
    d = np.maximum(abs(y) - DOOR, abs(z - 0.65) - 0.65)
    e = np.clip(d / 0.115, 0, 1)
    w = np.maximum(abs(y) - 0.47, abs(z - 0.65) - 0.79)
    rng = s.r

    def sculpt():
        cuts = np.maximum(0, 1.0 - abs(w) * 65)
        relief = 0.004 * sin(15 * y + 2 * z) + 0.003 * cos(z * 44 + y) + rng.normal(0, 0.002, y.shape)
        if inside:
            return x + relief * 1.7 * e
        face = (relief - 0.005) * e - 0.011 * cuts
        face -= (0.019 + 0.04 * rng.random(y.shape) ** 4) * np.maximum(0, 1 - (hi - z) * 13)
        return x + np.minimum(0, face)

    u = sculpt()
    chip = rng.random(y.shape) ** 4 * 0.026
    bevel = (1 - np.clip(abs(d) * 30, 0, 1)) * (chip + 0.006)
    u += bevel * (1 if inside else -1)
    p = xyz(u, y, z)
    tone = 0.98 - 0.30 * np.exp(-np.abs(w) * 65) - 0.27 * np.exp(-abs(z) * 4) + 0.05 * sin(y * 5 + z * 8)
    if not inside:
        runoff = 0.5 + 0.21 * sin(y * 17) + 0.16 * sin(y * 73) + 0.12 * sin(y * 199 + z)
        tone -= (0.13 + 0.315 * runoff) * np.exp(-abs(hi - z) * 2.45)
        tone -= 0.08 * np.clip((z - 1.2) * runoff * 3 - 1.0, 0, 1)
    v, f = surface(p, xyz(y, z) / 1.7, tone[..., None])
    f = f[d.ravel()[f].min(1) > -1.0e-6]
    if inside:
        v[:, 3:6] *= -1
        f = f[:, ::-1]
    used, ix = np.unique(f.ravel(), return_inverse=True)
    s.add("Inner jamb" if inside else "Scarp", 0, (v[used], ix.reshape(-1, 3)))


def wheel(s):
    # Parallel faces, slightly eased rim. The axle is the local X axis.
    for sign in [-1, 1]:
        a, t = np.meshgrid(lin(0, 2 * pi, 176), lin(0.0000005, 0.727, 36))
        y = t * cos(a)
        z = t * sin(a)
        x = sign * (
            0.149 + (0.001 * cos(13 * y) * sin(25 * z) + 0.001 * sin(32 * y + 5 * z)) * (1 - t / 0.73)
        )
        if sign < 0:
            x = -0.15 + 0 * y
        tone = 0.763 + 0.089 * cos(7 * y + 3 * z) - 0.145 * np.exp(-abs(t - 0.719) * 52)
        v, f = surface(xyz(x, y, z), xyz(y, z) / 1.7 + 0.3, tone[..., None] * [1, 0.988, 0.951])
        if sign == 1:
            f = f[:, ::-1]
            v[:, 3:6] *= -1
        s.add("Wheel", 0, (v, f))
    a, x = np.meshgrid(
        lin(0, 2 * pi, 176), [-0.15, -0.143, -0.13, -0.105, -0.05, 0.0, 0.09, 0.125, 0.145, 0.149]
    )
    r = np.interp(x, [-0.15, -0.142, -0.13, 0.125, 0.145, 0.149], [0.727, 0.743, 0.75, 0.75, 0.74, 0.727])
    r -= 0.0018 * (0.8 + 0.5 * cos(38 * a) + 0.3 * cos(119 * a)) * (abs(x) < 0.149)
    r -= (
        0.012
        * np.maximum(0, cos(15 * a + 0.7) + sin(47 * a) - 1.36)
        * np.exp(-(0.147 - abs(x)) * 40)
        * (abs(x) < 0.149)
    )
    r[x == 0] = R
    s.grid("Wheel", 0, xyz(x, r * cos(a), r * sin(a)), a * 0.75, x, 0.76)
    s.at("Wheel", (CX, CY, CZ))


def exterior():
    s = Model(132)
    door(s, 0, False)
    wheel(s)
    for y in [-DOOR, DOOR]:
        s.plane("Reveal", 0, (FRONT - 0.044, y, -0.003), (0.564, 0, 0), (0, 0, 1.309), 0.021, 0.003, 0.88)
    for z in [0, SILL]:
        s.plane(
            "Reveal",
            0,
            (FRONT - 0.044, -DOOR - 0.007, z),
            (0.564, 0, 0),
            (0, 2 * DOOR + 0.014, 0),
            0.018,
            0.003,
            0.93,
        )
    # The header and rebate are cut from the cliff, not masonry.
    s.plane("Channel", 0, (-0.008, -2.29, -0.1), (0.40, 0, 0), (0, 3.24, 0), 0.029, 0.001, 0.56)
    s.plane("Channel", 0, (0.353, 0.96, -0.11), (0, -3.28, 0), (0, 0, 0.127), 0.029, 0.003, 0.68)
    for y in [-2.29, 0.95]:
        s.plane("Channel", 0, (-0.023, y, -0.12), (0.414, 0, 0), (0, 0, 0.162), 0.029, 0.004, 0.65)
    s.plane("Apron", 0, (0.353, -2.46, 0.007), (1.6, 0, 0), (0, 3.82, 0), 0.035, 0.011, 0.69, 0.005)
    s.plane("Lip", 0, (1.942, -2.47, -0.18), (0, 3.84, 0), (0, 0, 0.191), 0.023, 0.006, 0.68)
    for y in [-2.444, 1.349]:
        s.plane("Lip", 0, (0.334, y, -0.18), (1.616, 0, 0), (0, 0, 0.19), 0.033, 0.008, 0.74)
    for y, w in [(-2.54, 0.249), (0.955, 0.795)]:
        s.plane("Apron", 0, (-0.005, y, 0.014), (0.48, 0, 0), (0, w, 0), 0.027, 0.015, 0.87)
    # Spalled kerbs on both sides of the guide slot.
    for y, d in [(-1.142, 1.53), (0.7, 0.59)]:
        s.solid("Runner", 0, (0.417, y, 0.046), (0.139, d, 0.103), 0, 0.72, 0.14, 0.032, 6)
    crag(s)
    room(s)
    return s


def room(s):
    s.r = np.random.default_rng(9917)
    door(s, FRONT, True)
    s.plane("West", 0, (-3.23, -1.95, -0.205), (0, 3.41, 0), (0, 0, 2.03), 0.034, 0.022, 0.82)
    s.plane("South", 0, (-3.28, -1.89, -0.21), (2.81, 0, 0), (0, 0, 2.01), 0.033, 0.016, 0.84)
    s.plane("Floor", 0, (-3.29, -1.98, -0.18), (2.79, 0, 0), (0, 2.52, 0), 0.031, 0.009, 0.706)
    s.plane("Ceiling", 0, (-3.27, -1.93, 1.729), (2.81, 0, 0), (0, 3.3, 0), 0.033, 0.017, 0.74)
    s.plane("Step", 0, (FRONT - 0.011, -0.349, -0.204), (0, 0.699, 0), (0, 0, 0.21), 0.015, 0.006, 0.76)
    for x, L in [(-3.26, 0.395), (-0.815, 0.345)]:
        s.plane("Spandrel", 0, (x, 0.453, -0.21), (L, 0, 0), (0, 0, 1.99), 0.021, 0.009, 0.88)
    a, h = np.meshgrid(lin(0, pi, 130), lin(0, 1, 60))
    # Carry the arch into a rectangle, avoiding pole singularities.
    x = ARCH + RAD * (cos(a) * (1 - h) + h * (1 - 2 * a / pi) * 1.027)
    z = SLAB + (1 - h) * RAD * sin(a) + h * (1.78 - SLAB)
    y = 0.453 + s.r.normal(0, 0.002, a.shape) + 0.009 * sin(24 * x + z * 2)
    s.grid("Spandrel", 0, xyz(x, y, z), -x, z, 0.89)
    a, y = np.meshgrid(lin(0, pi, 133), lin(0.437, 1.153, 40))
    rad = RAD + 0.004 * cos(y * 30 + 3 * a) + 0.008 * cos(a * 17) + s.r.normal(0, 0.002, a.shape)
    s.grid("Arcosolium", 0, xyz(ARCH + rad * cos(a), y, SLAB + rad * sin(a)), a * RAD, y, 0.81)
    s.plane("Recess", 0, (-2.91, 1.118, 0.34), (2.155, 0, 0), (0, 0, 1.13), 0.026, 0.015, 0.77)
    for x in [-2.862, -0.818]:
        s.plane("Bench", 0, (x, 0.086, -0.21), (0, 0.39, 0), (0, 0, 0.585), 0.017, 0.006, 0.8)
    s.plane("Bench", 0, (-2.868, 0.101, -0.21), (2.058, 0, 0), (0, 0, 0.584), 0.02, 0.014, 0.86, 0.004)
    s.plane("Bench", 0, (-2.875, 0.085, SLAB), (2.073, 0, 0), (0, 1.065, 0), 0.014, 0.004, 0.98, 0.007)
    # Solid leading edge below the threshold.
    s.plane("Sill", 0, (FRONT - 0.018, -0.353, -0.20), (0, 0.707, 0), (0, 0, 0.207), 0.014, 0.002, 0.69)
    s.plane("Sill", 0, (FRONT - 0.02, -0.35, 0.006), (0.046, 0, 0), (0, 0.70, 0), 0.012, 0.002, 0.74)
    textile(s, True)
    return s


def crag(s):
    r = s.r
    # A scar where the foot of the bluff was squared back.
    for ya, yb in [(-8.7, -2.46), (1.629, 8.7)]:
        y, z = np.meshgrid(lin(ya, yb, 137), lin(-0.21, 2.19, 59))
        setback = np.minimum(abs(y - (-2.46 if yb < 0 else 1.629)), 1)
        profile = (
            0.36
            + 0.13 * sin(y * 3)
            + 0.07 * cos(y * 6 - z)
            + 0.08 * sin(z * 8 - 2 * y)
            + 0.034 * cos(22 * z + 3 * y)
        )
        x = 0.08 + setback**0.37 * profile + 0.20 * np.tanh((abs(y) - 3.36) * 4) + 0.41
        x += 0.04 * sin(13 * y + 7 * z) + r.normal(0, 0.016, x.shape)
        for h in [0.27, 0.82, 1.19, 1.84]:
            x -= 0.095 * np.exp(-abs(z - h + 0.052 * sin(y * 3) - y * 0.031) * 29)
        p = xyz(x, y, z)
        s.grid(
            "Outcrop",
            1,
            p,
            y,
            z,
            (0.87 + 0.086 * cos(10 * z + 4 * y) - 0.2 * np.exp(-abs(z) * 4))[..., None],
        )
        edge = p[:, -1 if yb < 0 else 0]
        t = lin(0, 1, 14)[None, :, None]
        p = (1 - t) * edge[:, None, :] + t * xyz(-0.11, edge[:, 1], edge[:, 2])[:, None, :]
        p[:, :, 1] += sin(t[:, :, 0] * pi) * r.normal(0, 0.017, p.shape[:2])
        s.grid("Returns", 0, p, p[:, :, 0], p[:, :, 2], 0.87)
    y, v = np.meshgrid(lin(-9, 9, 294), lin(0, 1, 65))
    top = (
        2.74
        + 0.41 * sin(y * 1.36 + 0.5)
        + 0.23 * sin(2.74 * y + 0.2)
        + 0.3 * cos(0.46 * y - 1)
        + 0.044 * cos(14 * y)
    )
    top = np.maximum(top, 2.29 + 0.062 * cos(y * 6))
    x = 0.077 + 0.985 * np.clip((abs(y + 0.31) - 1.66) * 1.56, 0, 1) + 0.15 * sin(y * 2.3) * v - v**5 * 0.7
    z = 2.055 + (top - 2.055) * v
    x += (
        0.081 * cos(8 * z - 1.94 * y)
        + 0.073 * sin(19 * z + y)
        + 0.05 * cos(33 * z + y * 3)
        + 0.031 * sin(31 * y)
        + r.normal(0, 0.022, x.shape)
    )
    x -= 0.20 * np.exp(-abs(z - 2.27 + 0.073 * sin(y * 3)) * 21)
    z += 0.051 * cos(6 * y) + 0.025 * sin(21 * y + 8 * x) + r.normal(0, 0.013, x.shape)
    p = xyz(x, y, z)
    s.grid(
        "Bedding",
        1,
        p,
        y,
        z,
        (0.86 + 0.096 * cos(13 * z - y) - 0.22 * np.exp(-abs(z - 2.09) * 8))[..., None],
    )
    for k, base in [(-1, (-6.0, 0, 0.24)), (0, (-0.26, 0, -0.159))]:
        a = lin(0, 1, 38 if k else 7)[:, None, None]
        b = p[k][None, :, :]
        q = b + V(base) * a
        q[:, :, 2] += a[..., 0] * (0.2 * cos(q[:, :, 1] * 2 + q[:, :, 0] * 5) + 0.4) if k else 0
        s.grid("Cap", 1, q, q[:, :, 1], q[:, :, 0], 0.85)
    for i in range(41):
        y0 = r.uniform(-7, 7)
        h = np.interp(y0, y[0], z[-1])
        s.solid(
            "Shale",
            1,
            (-0.48 + r.uniform(-0.65, 0.26), y0, h - 0.04),
            (r.uniform(0.62, 1.5), r.uniform(0.44, 1.45), r.uniform(0.15, 0.58)),
            r.uniform(-0.33, 0.33),
            r.uniform(0.65, 1.0),
            0.28,
            0.133,
            6,
        )


def pieces():
    with np.load(ROOT / "data/dawn.npz") as a:
        scale = int(a["ticks_per_metre"])
        weights = np.arange(len(a["acceleration"]), 0, -1, dtype="i8")
        last = (a["base"] + np.einsum("i,ijk->jk", weights, a["acceleration"])) / scale
        i = int(a["offsets"][1])
        return last[:i].reshape(441, 55, 3), last[i:].reshape(137, 33, 3)


def textile(s, stack=False):
    sheet, roll = pieces()
    for index, (name, P) in enumerate(zip(("Long linen", "Separate roll"), (sheet, roll))):
        u, v = np.indices(P.shape[:2])
        u = u * (0.619 / 136 if index else 0.01)
        v = v * (0.432 / 32 if index else 1 / 54)
        if stack:
            # Bend a material coordinate through two half circles. Surface relief is
            # eased at each turn and shallower on the two lower courses.
            if not index:
                x, y, z = P.transpose(2, 0, 1)
                radius = 0.028
                L = (x.max() - 2 * pi * radius) / 3
                a = np.clip((x - L) / radius, 0, pi)
                b = np.clip((x - 2 * L - pi * radius) / radius, 0, pi)
                x1 = (
                    np.clip(x, 0, L)
                    - np.clip(x - L - pi * radius, 0, L)
                    + np.clip(x - 2 * L - 2 * pi * radius, 0, L)
                    + radius * (sin(a) - sin(b))
                )
                z1 = radius * (2 - cos(a) - cos(b))
                d = np.maximum.reduce(
                    (
                        L - x,
                        np.minimum(x - L - pi * radius, 2 * L + pi * radius - x),
                        x - 2 * L - 2 * pi * radius,
                    )
                )
                gain = np.where(x > 2 * L + 2 * pi * radius, 1, 0.55)
                z1 += z * gain * np.clip(d / 0.070, 0.0, 1.0) ** 1.25
                P = xyz(x1, y, z1)
            P = P + [-2.42, 0.598, 0.380]
        tone = 0.96 - 0.115 * (np.minimum(v, v.max() - v) < 0.025) + 0.039 * np.sin(117 * v + 2 * u)
        s.grid(
            name,
            FLAX,
            P,
            u,
            v,
            tone[..., None] * ([0.984, 0.899, 0.785] if index else [1, 1, 0.964]),
            False,
        )
    return s
