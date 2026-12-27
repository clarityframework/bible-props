from forms import *
from layout import *

SALT = V([0.79, 0.62, 0.37])


def ramp(a, b, x):
    v = np.clip((x - a) / (b - a), 0, 1)
    return v * v * (3 - 2 * v)


def bed(s, name, x, y, z, base, colour, k=SOIL):
    # Closed ground with a common perimeter for the bed, sides and lid.
    p = xyz(x, y, z)
    s.grid(name, k, p, x, y, colour)
    b = p.copy()
    b[:, :, 2] = base
    s.grid(name, k, b[::-1], x[::-1], y[::-1], dark)
    for edge in (p[0], p[-1, ::-1], p[::-1, 0], p[:, -1]):
        q = edge.copy()
        q[:, 2] = base
        strip = np.stack([edge, q], 0)
        s.grid(name, k, strip, strip[:, :, 0], strip[:, :, 2], dark)


def rock(s, p, d, k=LEDGE, hue=V([0.237, 0.152, 0.086]), name="Outcrop", n=3):
    s.solid(name, k, p, d, s.r.uniform(-0.46, 0.46), hue * s.r.uniform(0.71, 1.12), 0.39, 0.098, n)


def shelf(s, level, k):
    a = dict(deep=(-2.061, -5.258, 1.552), glass=(-4.318, -10.031, 0), city=(1.901, -3.026, 0))[k]
    x, y, h = a
    w, d = (4.53, 4.526) if k == "deep" else (4.1, 4.719) if k == "glass" else (13.741, 7.32)
    t = h + 3.5 if k == "deep" else h + 1.3 if k == "glass" else 18.677
    m, n = np.meshgrid(lin(-1, 1, 53), lin(-1, 1, 41))
    rim = ramp(0.56, 1, np.maximum(abs(m), abs(n)))
    rough = 0.04 * s.r.normal(0, 1, m.shape) + 0.094 * sin(m * 17) * cos(n * 12)
    top = h + rim * (rough - 0.11)
    X0 = m * w / 2 + x
    Y0 = n * d / 2 + y
    bed(
        s,
        "Promontory",
        X0,
        Y0,
        top,
        h - t,
        V([0.157, 0.119, 0.091]) * (1 + rough[:, :, None] * 1.762),
        LEDGE,
    )
    for i in range(16 * level):
        b = s.r.uniform(0, 2 * pi)
        u, v = cos(b), sin(b)
        scale = 1 / max(abs(u), abs(v))
        e = s.r.uniform(0.351, 1.357)
        rock(
            s,
            [x + 0.5 * w * u * scale, y + 0.5 * d * v * scale, h - 0.464 * e - 0.19],
            [0.914 * e, 1.23 * e, e],
            hue=dark * 0.94,
            n=3,
        )
    if k == "glass":
        s.brick("Sea of glass", [0, 17, -0.607], [193.1, 159.52, 1.044], [0.044, 0.174, 0.178], 15)


def swell(x, y):
    r = np.random.default_rng(5466)
    v = 0.313 * sin(0.401 * y + 0.092 * x + 1.22) + 0.233 * sin(0.842 * y - 0.376 * x)
    # Deep water spectrum, fixed sampling instant.
    for i in range(19):
        wave = 18.9 * 0.817**i * r.uniform(0.91, 1.127)
        k = 2 * pi / wave
        d = r.uniform(-2.36, -0.782)
        w = np.sqrt(9.81 * k + 0.000072 * k**3)
        v += (
            0.126
            * r.uniform(0.66, 1.14)
            * np.cos(k * (cos(d) * x + sin(d) * y) + r.random() * 2 * pi - w * 1.68)
            / k
        )
    return v + np.maximum(v, 0) ** 2 * 0.36


def ocean(s, l):
    shelf(s, l, "deep")
    u = lin(-1, 1, 341)
    v = lin(0, 1, 294)
    x, y = np.meshgrid(26 * u + 43 * u**5, -12 + 32 * v + 96 * v**5)
    a = swell(x, y)
    if l > 1:
        radius = np.hypot((x - 2.0) * 0.921, y - 15.3)
        a += 0.973 * np.sin(1.85 * radius) * np.exp(-0.032 * (radius - 4.8) ** 2)
    bed(s, "Billows", x, y, a, -3.332, xyz(0.047 + 0.042 * a, 0.138 + 0.044 * a, 0.153 + 0.046 * a), 17)
    # A dark, never fully readable mass rising from spray. No identifying head or face.
    t, w = np.meshgrid(lin(0, 2 * pi, 76), lin(0, 1, 66))
    h = 8.19 if l == 1 else 7.634
    z = -1.676 + h * w + 0.063 * (np.sin(11 * t + 12 * w) + 0.55 * np.sin(4 * t)) * np.sin(pi * w)
    diameter = ((1.00000001 - w) ** 0.433) * (
        1.0 + 0.146 * np.sin(w * 11 + 1.2 * np.sin(t * 3)) + 0.051 * np.sin(7 * t + 23 * w)
    )
    diameter *= 1 + 0.104 * sin(13 * t + 2.9 * w) + 0.037 * sin(24 * t - 24 * w)
    p = xyz(
        0.961 + 4.607 * diameter * np.cos(t) + 1.472 * np.sin(4 * w),
        15.15 + 3.51 * diameter * np.sin(t),
        z,
    )
    s.grid("Shape", DARK, p, t, w, [0.018, 0.028, 0.036])
    for i in range(16):
        q = V([s.r.uniform(-0.34, 2.0), 15.6, s.r.uniform(0.136, 1.432)])
        b = s.r.uniform(0.881, 1.993)
        q += V([s.r.uniform(-2.6, 3.15), s.r.uniform(-1, 2), 0.92])
        Scene.ball(s, "Rising mass", DARK, q, [b, 0.86 * b, b * 1.179], [0.019, 0.038, 0.051], n=20)
    if l > 1:
        for sign in [-1, 1]:
            for i in range(24):
                xx = sign * s.r.uniform(6.618, 27.183)
                hh = s.r.uniform(0.7, 6.833)
                rock(s, [xx, 36 + abs(xx) * 0.46, hh * 0.37 - 1.42], [6, 6, hh + 4], hue=dark)


def crags(s, city=False):
    # The meandering centre and quadratic relief are adapted to a short valley.
    x, y = np.meshgrid(lin(-1, 1, 171), lin(0, 1, 167))
    if city:
        x = 438 * x
        y = y * 269 - 14
        z = -8.6 + 11 * (0.31 * np.sin(x * 0.062 + y * 0.065) + 0.34 * cos(x * 0.102 - y * 0.016)) ** 2
    else:
        x = x * (26 + 109 * y**2)
        y = y * (33 + 124 * y**2) - 10
        z = 0.0
    a = x - 1.91 * np.sin(y * 0.178) - 5.3 * np.sin(y * 0.046)
    m = abs(a)
    ridge = abs(
        0.49 * sin(0.106 * x + 0.044 * y)
        + 0.283 * cos(0.256 * x - 0.19 * y)
        + 0.133 * sin(0.436 * x + 0.284 * y)
    )
    hills = (137 if city else 34) * (0.43 + 0.46 * ridge + 0.091 * sin(0.21 * y)) ** 2
    z += (
        hills
        * ramp(31 if city else 4.8, 140 if city else 17, m + 1.4 * ridge)
        * ramp(-9, 56 if city else 3, y)
    )
    if not city:
        z += (
            (0.31 * ridge + 0.179 * sin(x * 1.32 + y * 0.35) + 0.041 * sin(2.7 * x + 2.43 * y))
            * ramp(9, 23, y)
        ) + 0.07 * s.r.normal(0, 1, x.shape) * ramp(7, 16, y)
        z += ramp(47, 133, y) * 9
    if not city:
        z *= 1 - 0.47 * ramp(27, 63, y)
        z *= 1 - 0.33 * ramp(21, 77, abs(x))
        z *= np.maximum(ramp(11.1, 17.72, y), ramp(4.91, 7.84, abs(x)))
    else:
        z = np.maximum(-11, z * 0.351 + 1.91 * sin(0.051 * x + 1.784))
        z -= 0.18 * x * ramp(-235, -97, x) * ramp(4, -49, x) * ramp(-9, 21, y)

    # Interpolate the actual facets, including the diagonal of each cell.
    def surface_z(a, b):
        j = np.clip(np.searchsorted(y[:, 0], b) - 1, 0, len(y) - 2)
        f = (b - y[j, 0]) / (y[j + 1, 0] - y[j, 0])
        row = x[j] * (1 - f) + x[j + 1] * f
        i = np.clip(np.searchsorted(row, a) - 1, 0, len(row) - 2)
        diag = x[j, i + 1] * (1 - f) + x[j + 1, i] * f
        z0 = z[j, i + 1] * (1 - f) + z[j + 1, i] * f
        t = j + (a > diag)
        return float(z0 + (a - diag) * (z[t, i + 1] - z[t, i]) / (x[t, i + 1] - x[t, i]))

    s.surface_z = surface_z
    bed(
        s,
        "Valley bed",
        x,
        y,
        z,
        -18 if city else -2.332,
        (V([0.231, 0.138, 0.109]) if city else V([0.464, 0.269, 0.127]))
        * (0.968 + 0.22 * ridge[:, :, None]),
        SOIL,
    )


def bones(s, l):
    crags(s)
    rng = s.r
    white = V([0.811, 0.717, 0.526])
    for i in range(120):
        a = rng.uniform(0, 2 * pi)
        x, y = rng.uniform(-4.53, 4.53), rng.uniform(-5.81, 11.22)
        if -2.78 < y < -1.57 and -3.39 < x < -1.216:
            continue
        h = rng.uniform(0.016, 0.109)
        s.ball(
            "Gravel",
            [x, y, 0.041 * h],
            [h, 0.79 * h, 0.324 * h],
            SALT * rng.uniform(0.259, 0.662),
            8,
            SOIL,
        )
    for j in range(89 * l):
        x = rng.uniform(-1, 1)
        y = rng.uniform(-5.1, 10.6)
        if -0.6 < y + 2.05 < 0.6 and (abs(x * 5 + 1.82) < 0.67 or abs(x * 5 + 2.86) < 0.67):
            continue
        h = rng.uniform(0.071, 0.382) if abs(x) < 0.75 else rng.uniform(0.46, 1.277)
        rock(s, [x * 5, y, -0.094 * h], [h * 0.886, h * 0.574, h * 0.581], hue=SALT * 0.53, n=3)

    def femur(o, d, r, c):
        a = o + d * r * 0.448
        b = o - d * r * 0.448
        s.bar("Long bones", a, b, 0.027 * r, c, CLAY, 10, 0.029 * r)
        s.bar(
            "Long bones", a - Z * 0.008 * r, b - Z * 0.009 * r, 0.024 * r, c * 0.79, CLAY, 9, 0.021 * r
        )
        for v in (-1, 1):
            f = o + d * (0.411 * r * v)
            for j in [-1, 1]:
                p = f + 0.023 * j * r * np.cross(d, Z)
                s.ball("Condyle", p, [0.049 * r, 0.035 * r, 0.034 * r], c * 0.926, 9, CLAY)

    for j in range(53 + l * 46):
        a = rng.uniform(-pi, pi)
        if j < 6:
            x, y = [
                (0.802, -4.411),
                (-0.54, -3.386),
                (0.735, -2.74),
                (-1.31, -3.1),
                (0.396, -4.133),
                (-0.434, -4.612),
            ][j]
        else:
            y = rng.uniform(-3.61, 9.73)
            x = rng.uniform(-4.62, 4.637)
            if -2.753 < y < -1.42 and -3.43 < x < -1.181:
                continue
        r = rng.uniform(0.351, 0.568)
        d = V([cos(a), sin(a), 0.012])
        femur(V([x, y, 0.023 * r]), d, r, white * rng.uniform(0.761, 1.027))
    for j in range(13 + 6 * l):
        x, y = rng.uniform(-3.9, 4), rng.uniform(0.33, 9.5)
        if j < 4:
            x, y = [(0.42, -3.556), (-0.92, -2.841), (1.72, -1.031), (0.79, 0.014)][j]
        p = V([x, y, rng.uniform(0.059, 0.084)])
        a = 0.981 if j == 0 else rng.uniform(-2.213, 2.486)
        u = V([cos(a), sin(a), 0])
        fw = np.cross(u, Z)
        m = yaw(a)
        ivory = white * rng.uniform(0.721, 0.968)

        def ellipse(n, pos, r, col):
            Scene.ball(s, n, CLAY, pos, r, col, m, n=16)

        ellipse("Cranium", p, [0.088, 0.118, 0.093], ivory)
        ellipse("Temporal", p - 0.029 * Z, [0.095, 0.087, 0.072], ivory * 0.858)
        ellipse("Maxilla", p + fw * 0.077 - 0.044 * Z, [0.06, 0.077, 0.041], ivory * 0.836)
        if l > 1 or j < 8:
            for sign in [-1, 1]:
                ellipse(
                    "Cheek",
                    p + fw * 0.091 + u * 0.062 * sign - Z * 0.023,
                    [0.026, 0.046, 0.022],
                    ivory * 0.751,
                )
                ellipse("Orbit", p + fw * 0.104 + u * 0.041 * sign, [0.029, 0.016, 0.026], void * 0.71)
                ellipse(
                    "Brow ridge",
                    p + fw * 0.094 + u * 0.04 * sign + 0.026 * Z,
                    [0.034, 0.013, 0.011],
                    ivory * 0.827,
                )
                for i in range(4):
                    ellipse(
                        "Incisor",
                        p + fw * (0.149 - 0.0023 * i * i) + u * (0.006 + 0.011 * i) * sign - 0.064 * Z,
                        [0.0054, 0.009, 0.014],
                        ivory * 0.92,
                    )
            ellipse("Nasal", p + fw * 0.143 - 0.032 * Z, [0.012, 0.012, 0.018], void * 0.771)
        if j < 3 or l >= 3:
            p0 = V([x, y, 0]) - fw * 0.52
            for n in range(8):
                ang, t = np.meshgrid(lin(0, 2 * pi, 7), lin(-1.745, 1.756, 17))
                r = 0.076 + 0.037 * sin(n * 0.414) + rng.uniform(-0.006, 0.01)
                line = (
                    p0
                    - n * 0.024 * fw
                    + (r + 0.006 * cos(ang))[..., None]
                    * (np.sin(t)[..., None] * u + np.cos(t)[..., None] * Z)
                    + 0.009 * sin(ang)[..., None] * fw
                )
                s.grid("Ribs", CLAY, line, ang, t, white)
    for j in range(79):
        y = rng.uniform(-4.96, 22)
        x = (6.701 + rng.uniform(-2.0, 4.4)) * (1 if j % 2 else -1)
        rock(
            s,
            [x, y, s.surface_z(x, y) + 0.026],
            [rng.uniform(0.714, 2.49), rng.uniform(0.581, 1.442), rng.uniform(0.462, 1.667)],
            hue=SALT * 0.58,
            n=4,
        )
    for j in range(84):
        y = rng.uniform(2, 49)
        x = (1 if j % 2 else -1) * rng.uniform(7, 15) + 1.91 * sin(y * 0.178) + 5.3 * sin(y * 0.046)
        h = rng.uniform(1.494, 7.201)
        rock(
            s, [x, y, s.surface_z(x, y) + h * 0.212], [4.9, 6.377, h], hue=V([0.403, 0.201, 0.094]), n=5
        )
