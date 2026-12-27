"""Dry limestone valley, bottle reservoir and beaten caravan road."""

from objects import *


def basin():
    # Single meridian from the dry floor through the neck into the open ground.
    profile = [
        (0.001, -4.526),
        (1.162, -4.526),
        (1.659, -4.51),
        (1.891, -4.435),
        (2.028, -4.164),
        (2.114, -3.63),
        (2.044, -2.774),
        (1.97, -1.982),
        (1.761, -1.617),
        (1.121, -1.123),
        (0.698, -0.833),
        (0.631, -0.651),
        (0.603, -0.284),
        (0.628, -0.076),
        (0.652, 0),
        (0.794, 0),
        (1.026, 0),
        (2.96, 0),
        (8, 0),
        (16, 0),
        (26, 0),
    ]
    radius, zs = V(profile).T
    # Insert chisel lines between the controls. The opening stays continuous.
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(profile, axis=0), axis=1))]
    q = np.unique(np.r_[s, np.linspace(0, s[14], 48)])
    a, u = np.meshgrid(np.linspace(0, tau, 86), q)
    rr = np.interp(u, s, radius)
    z = np.interp(u, s, zs)
    ring = R(-0.024, 0.027, rr.shape)
    ring[:, -1] = ring[:, 0]
    rock = (
        ring
        + 0.027 * np.cos(a * 9 + z)
        + 0.035 * np.sin(a * 5 + z * 0.7)
        + 0.018 * np.cos(19 * a - 5 * z)
    )
    rr += rock * np.minimum(1, rr)
    c = (
        0.758
        + 0.089 * np.sin(z * 9.745)
        + 0.074 * np.cos(z * 5.37 + a * 2)
        + 0.068 * np.sin(a * 17 + z * 6)
    )
    c[z >= 0] = 0.626
    p = np.stack([rr * np.cos(a), rr * np.sin(a), z], 2)
    uv = p[:, :, [0, 1]] * 0.57 + np.stack([a * 0.425, u], 2)
    uv[z >= 0] = p[:, :, :2][z >= 0]
    hull("Bottle", "Lime", p, V(c).reshape(-1, 1) * [1, 0.825, 0.593], uv)
    # Cut upper lip, dry loose fragments and a worn line descending from the rim.
    for j in range(17):
        t = tau * j / 17
        box(
            "Rim",
            (0.837 * cos(t), 0.837 * sin(t), 0.071),
            (0.347, 0.295, R(0.138, 0.19)),
            "Lime",
            R(0.643, 0.998),
            0.042,
            t,
            0.737,
        )
    for j in range(90):
        t = tau * j / 90
        r = R(1.02, 1.67)
        w = R(0.011, 0.087)
        ell(
            "Chips",
            (r * cos(t), r * sin(t), -4.499),
            (w, w * 0.676, w * 0.53),
            "Lime",
            R(0.491, 0.84),
            t,
            6,
        )
    tube(
        "Line",
        "Reed",
        [
            [1.73, 0.193, 0.014],
            [1.14, 0.17, 0.028],
            [0.919, 0.137, 0.159],
            [0.683, 0.096, 0.179],
            [0.501, 0.056, 0.021],
            [0.49, 0.057, -0.526],
            [0.501, 0.05, -2.58],
            [0.479, 0.062, -4.251],
        ],
        0.0167,
        0.694,
        9,
    )
    for j in range(8):
        loop("Line", [0.479, 0.062, -4.163 - j * 0.022], 0.018, 0.0072, "Reed", 0.657)


def hills(k):
    # Layered shelf rock undulates below the ridge. No rectangular backdrops.
    t, a = np.meshgrid(np.linspace(0, 1, 31), np.linspace(0, tau, 115))
    t, a = t.T, a.T
    r = 15 + 141 * t
    z = -0.675 + (1 - np.exp(-4 * t)) * (
        7.6
        + 6.48 * np.sin(4 * a + t * 9) ** 2
        + 3.19 * np.cos(11 * a + 23 * t)
        + 5.81 * np.cos(21 * t + a * 5)
        + 2.307 * np.sin(34 * a + 11 * t)
        + 6 * t
    )
    z += R(-0.449, 0.449, z.shape)
    z[:, -1] = z[:, 0]
    z *= 0.516 if k == "road" else 0.617
    col = np.stack(
        [
            0.941 + 0.059 * np.cos(1.8 * z),
            0.728 + 0.101 * np.sin(z * 1.27),
            0.507 + 0.102 * np.sin(z * 0.919),
        ],
        2,
    )
    hull(
        "Ridges",
        "Crag",
        np.stack([r * np.cos(a), r * np.sin(a), z], 2),
        (0.447 * col).reshape(-1, 3),
        np.stack([a * 21, t * 125], 2),
    )
    for i in range(115):
        t = R(-0.5, pi + 0.4)
        d = R(10, 19.6)
        x = d * cos(t)
        y = d * sin(t)
        if k == "road" and abs(x) < 2.7:
            continue
        w = R(0.38, 1.96)
        lathe(
            "Karst",
            "Lime",
            (x, y, -0.19 * w),
            w
            * V(
                [
                    (0.73, 0),
                    (0.78, 0.164),
                    (0.731, 0.36),
                    (0.583, 0.472),
                    (0.421, 0.591),
                    (0.12, 0.611),
                    (0.002, 0.626),
                ]
            ),
            R(0.308, 0.676),
            13,
            t,
            0.186,
            stretch=(1, 0.79),
        )
    for i in range(258):
        x, y = R(-11, 11), R(-6, 12)
        if k == "road" and abs(x - 0.1 * y) < 1.71:
            continue
        if k == "camp" and (x * x + y * y < 1.46 or y > 1):
            continue
        if i % 3:
            w = R(0.017, 0.171)
            ell(
                "Loose",
                [x, y, w * 0.154],
                [w, 0.73 * w, 0.412 * w],
                "Lime",
                R(0.4, 0.972),
                R(-2, 2),
                6,
            )
        else:
            for _ in range(8):
                a = R(0, tau)
                t = R(0.1, 0.23)
                pole(
                    "Brush",
                    "Reed",
                    (x, y, 0),
                    (x + t * cos(a), y + t * sin(a), R(0.09, 0.332)),
                    0.0089,
                    [0.48, 0.64, 0.185],
                    4,
                    0.001,
                )


def shelter(tag, x, y, scale=1):
    # Multiple tension poles, supported ridge, goat-hair stripes and hanging screens.
    for u in [-1, 0, 1]:
        for v in [-1, 1]:
            p = V([x + u * 1.99 * scale, y + 1.397 * v * scale, 0])
            pole(
                tag,
                "Timber",
                p,
                p + [0, 0, (2.69 - 0.728 * abs(u)) * scale],
                0.051,
                0.721,
                9,
                0.035,
            )
            if u:
                q = p + V([u * 0.884, v * 0.536, 0]) * scale
                pole(tag, "Timber", q, q + [u * 0.137, 0, 0.247], 0.036, 0.642)
                pole(
                    tag,
                    "Reed",
                    p + [0, 0, 1.878 * scale],
                    q + [u * 0.115, 0, 0.166],
                    0.0146,
                    0.826,
                )
    u, v = np.meshgrid(np.linspace(-1, 1, 59), np.linspace(-1, 1, 39))
    z = (
        2.571
        - 0.692 * abs(u)
        - 0.102 * (1 - v * v)
        - 0.144 * abs(np.sin(u * pi))
        + 0.02 * np.sin(24 * u - 2 * v)
    )
    p = np.stack([u * 2.083, v * 1.451, z], 2) * scale + [x, y, 0]
    c = np.where(abs(np.sin(8 * pi * u)) < 0.275, 0.631, 0.174) + 0.063 * np.cos(
        11 * pi * u
    )
    hull(tag, "Wool", p, c.reshape(-1, 1) * [0.796, 0.634, 0.485])
    for s in [-1, 1]:
        tube(tag, "Wool", p[0 if s < 0 else -1], 0.019, RED, 5)
        u, v = np.meshgrid(np.linspace(-1, 1, 29), np.linspace(0, 1, 15))
        X = s * (2.02 + 0.061 * np.cos(u * 21.46 + v))
        h = 0.081 + v * 1.88
        color = np.where((v > 0.3) & (v < 0.45), 0.503, 0.183)
        hull(
            tag,
            "Wool",
            np.stack([X, u * 1.413, h], 2) * scale + [x, y, 0],
            color.reshape(-1, 1) * [0.721, 0.59, 0.437],
        )
    box(
        tag,
        [x, y + 1.369 * scale, 1.036 * scale],
        [4.0 * scale, 0.061, 2.056 * scale],
        "Wool",
        0.141,
    )
    pad(tag, x, y, 0.004, 2.644 * scale, 2.313 * scale, RED)
    for j in range(3):
        vase(
            tag,
            [x + scale * (1.441 - j * 0.338), y + 0.283, 0.026],
            R(0.419, 0.638),
            handles=False,
        )


def camp():
    basin()
    hills("camp")
    shelter("Family", -2.657, 4.254)
    shelter("Annex", 3.146, 4.978, 0.836)
    for j in range(14):
        a = tau * j / 14
        ell(
            "Hearth",
            [2.142 + 0.484 * cos(a), 1.958 + 0.417 * sin(a), 0.047],
            [0.133, 0.107, 0.116],
            "Lime",
            R(0.365, 0.701),
            a,
            7,
        )
    disk("Hearth", [2.142, 1.958, 0], 0.392, 0.016, "Road", 0.193)
    for j in range(7):
        t = tau * j / 7
        pole(
            "Hearth",
            "Timber",
            (2.142 + 0.371 * cos(t), 1.958 + 0.276 * sin(t), 0.048),
            (2.142 - 0.142 * cos(t), 1.958 - 0.212 * sin(t), 0.072 + 0.017 * j),
            0.035,
            0.275,
        )
    for x in (-3.767, -2.467):
        pole("Rack", "Timber", (x, 2.312, 0), (x, 2.312, 1.911), 0.034, 0.727)
    pole("Rack", "Timber", (-3.897, 2.312, 1.853), (-2.343, 2.312, 1.853), 0.028, 0.783)
    coat("Sleeved", [-3.117, 2.239, 0.375])
    for j in [-1, 1]:
        pole(
            "Rack",
            "Reed",
            [-3.117 + 0.071 * j, 2.239, 1.821],
            [-3.117 + 0.081 * j, 2.314, 1.896],
            0.011,
        )
    vase("WaterJar", [-2.127, 1.485, 0], 0.672)
    sack("Bundle", [-1.531, 2.11, 0], tied=True)


def road():
    box("Bed", (0, 0, -0.123), (42, 42, 0.122), "Road", 0.732, 0.001, wear=0)
    hills("road")
    # Dense enough to put impressions below the actual track, fading to a rough verge.
    xx = np.r_[
        np.linspace(-21, -1.64, 35),
        np.linspace(-1.61, 1.61, 189),
        np.linspace(1.64, 21, 35),
    ]
    yy = np.r_[
        np.linspace(-16, -5.76, 15),
        np.linspace(-5.72, 8.64, 676),
        np.linspace(8.68, 20, 29),
    ]
    u, q = np.meshgrid(xx, yy)
    x = u + q * 0.146 + 0.217 * np.sin(0.765 * q)
    noise = (
        0.078 * np.sin(x * 9.7 + q * 4.71)
        + 0.048 * np.sin(33 * x - 41 * q)
        + 0.054 * np.sin(x * 1.4 + q * 10.7)
    )
    c = np.clip((1.71 + 0.104 * np.sin(3 * q) + noise - abs(u)) * 1.064, 0.0, 1.0)
    z = (
        0.026
        + 0.008 * np.cos(q * 5.41 + u * 6.51)
        + 0.009 * np.cos(u * 10 - q * 0.924)
        + 0.0008 * noise
    )
    z += 0.037 * (1 - c) * noise + 0.019 * np.clip(abs(u) - 1.21, 0, 1)
    shade = 0.428 + 0.304 * c + 0.043 * np.sin(u * 9 + q * 0.77) + noise * 0.218
    for j in range(3):
        for i in range(22):
            y = -4.28 + i * 0.591 + j * 0.167 + R(-0.106, 0.106)
            b = -0.947 + j * 0.718 + (-1) ** i * 0.121 + R(-0.086, 0.086)
            xs = np.nonzero(abs(xx - b) < 0.185)[0]
            ys = np.nonzero(abs(yy - y) < 0.19)[0]
            local = np.ix_(ys, xs)
            X = u[local] - b
            Y = q[local] - y
            a = R(-0.237, 0.267)
            X, Y = X * cos(a) + Y * sin(a), -X * sin(a) + Y * cos(a)
            rho = np.sqrt((X / 0.066) ** 2 + (Y / 0.083) ** 2)
            d = np.clip(1.41 - rho * 1.34, 0, 1)
            edge = np.exp(-(((rho - 1.019) / 0.217) ** 2))
            heel = np.exp(-((X / 0.019) ** 2 + ((Y + 0.025) / 0.033) ** 2))
            z[local] += -0.031 * d + 0.009 * edge + 0.016 * heel
            shade[local] *= 1 - 0.753 * d - 0.441 * edge + 0.227 * heel
    p = np.stack([x, q, z], 2)
    hull(
        "Path",
        "Stucco",
        p,
        shade.reshape(-1, 1) * [0.908, 0.647, 0.389],
        p[:, :, :2] * 1.934,
    )
    for i in range(2):
        x = 2.396 + i * 0.542
        n = "Harness" + str(i)
        box(n, (x, 1.736, 0.154), (0.472, 0.861, 0.217), "Wool", 0.337)
        for j in [-1, 1]:
            pole(
                n,
                "Timber",
                [x - 0.193, 1.736 + j * 0.27, 0.183],
                [x + 0.201, 1.736 + j * 0.27, 0.717],
                0.036,
            )
            pole(
                n,
                "Timber",
                [x + 0.193, 1.736 + j * 0.27, 0.183],
                [x - 0.201, 1.736 + j * 0.27, 0.717],
                0.036,
            )
            for b in range(3):
                loop(n, [x, 1.736 + j * 0.27, 0.431 + 0.024 * b], 0.059, 0.009)
        for j in [-1, 1]:
            pole(
                n,
                "Timber",
                [x + 0.139 * j, 1.315, 0.631],
                [x + 0.139 * j, 2.178, 0.631],
                0.032,
            )
    for x, y, k in [
        (1.574, 0.147, "spice"),
        (2.182, 0.012, "incense"),
        (2.823, 0.174, "myrrh"),
    ]:
        sack(k, [x, y, 0.031], k)
    for i in range(2):
        sack("Closed" + str(i), [1.728 + 0.623 * i, 0.857, 0.044], tied=True)
    pad("Wrapping", 3.672, 1.012, 0.043, 1.072, 1.267, BLUE)
    for i in range(3):
        vase("Jars", [3.386 + i * 0.311, 0.713 + i * 0.12, 0.065], 0.452, handles=False)
    for i in range(5):
        loop("Coil", [3.612, 1.325, 0.081 + i * 0.021], 0.171, 0.015, k=31)
