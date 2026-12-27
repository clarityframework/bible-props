"""Place books, tools and household furniture with their base at Z=0."""

from binding import *


def paste(m, obj, o, a=0, s=1):
    for name, k, v, f, places in obj.items():
        for p, b, d in places:
            q = v.copy()
            q[:, :3] = ((v[:, :3] * d) @ yaw(b) + p) * s @ yaw(a) + o
            q[:, 3:6] = v[:, 3:6] @ yaw(b + a)
            m.add(name, k, (q, f))


def book(m, o=(0, 0, 0), w=0.147, h=0.21, d=0.057, c=burg, k=15):
    o = V(o)
    binding(m, o, w, h, d, c, True)
    for x in [-1, 1]:
        for y in [-1, 1]:
            m.brick(
                "fillet",
                o + [0.427 * w * x, 0.428 * h * y, d + 0.00024],
                [w * 0.091, h * 0.068, 0.001],
                gold,
                GOLD,
                0.785,
            )
            m.ball(
                "boss",
                o + [0.427 * w * x, 0.428 * h * y, d + 0.00089],
                [0.031 * w] * 3,
                gold,
                12,
                GOLD,
            )
        m.brick(
            "fillet",
            o + [0.413 * w * x, 0, d + 0.00011],
            [0.009 * w, 0.8 * h, 0.00022],
            gold,
            GOLD,
        )
        m.brick(
            "fillet",
            o + [0, 0.388 * h * x, d + 0.00011],
            [0.825 * w, 0.008 * h, 0.00022],
            gold,
            GOLD,
        )
    m.brick(
        "foil",
        o + [0, 0, d + 0.00024],
        [0.22 * w, 0.22 * w, 0.00042],
        gold,
        GOLD,
        pi / 4,
    )
    m.brick(
        "foil", o + [0, 0, d + 0.00052], [0.18 * w, 0.18 * w, 0.00019], c, FLAT, pi / 4
    )
    for dx, dy in [(0.113, 0.013), (0.016, 0.127)]:
        m.brick("foil", o + Z * (d + 0.00076), [dx * w, dy * h, 0.0002], gold, GOLD)
    for y in [-0.217, 0.217]:
        m.brick(
            "fore-edge",
            o + [w * 0.49, y * h, d / 2],
            [0.071 * w, 0.071 * h, 0.998 * d],
            gold,
            BRONZE,
        )
    if k:
        m.paper(
            "front-leaf",
            o + [-0.47 * w, 0.461 * h, 0.899 * d],
            0.93 * w * X,
            -0.922 * h * Y,
            k,
        )


def object_model(name):
    m = Model(300)
    B = m.brick
    if name == "pocket":
        book(m)
    if name == "chain":
        book(m, w=0.283, h=0.406, d=0.107, c=walnut, k=16)
        m.loop("ring", [0.149, 0, 0.056], X * 0.023, Z * 0.023, 0.0048, iron, BRONZE)
        for i in range(19):
            a = i / 18
            pos = [
                0.17 + 0.603 * a,
                0.034 * sin(2 * pi * a),
                0.014 + 0.041 * max(0, 1 - a * 3) ** 2,
            ]
            m.loop(
                "chain",
                pos,
                X * 0.023,
                (Y if i % 2 else Z) * 0.011,
                0.0036,
                iron,
                BRONZE,
                18,
                6,
            )
        m.loop("terminal", [0.803, 0, 0.033], X * 0.032, Z * 0.028, 0.005, iron, BRONZE)
        B("anchor", [0.842, 0, 0.034], [0.012, 0.086, 0.068], iron, BRONZE)
    if name == "spectacles":
        for x in [-1, 1]:
            p = V([0.032 * x, 0, 0.004])
            m.loop("frame", p, X * 0.026, Y * 0.026, 0.0023, oak * 0.86, OAK, 64, 9)
            m.loop("wire", p, X * 0.0238, Y * 0.0238, 0.00083, gold, BRONZE, 64)
            m.ball("lens", p, [0.024, 0.024, 0.00296], marble, 40, 18)
            m.beam(
                "bridge",
                p + [-x * 0.011, 0.023, 0.001 * x],
                [0, 0.046, 0.004 + 0.001 * x],
                0.0058,
                0.0022,
                pine,
                OAK,
            )
        m.ball("rivet", [0, 0.046, 0.007], [0.0039, 0.0039, 0.003], gold, 18, GOLD)
    if name == "glass":
        for z in [0.008, 0.265]:
            m.profile(
                "disc",
                [0, 0, z],
                [
                    (0.0001, -0.008),
                    (0.093, -0.008),
                    (0.096, -0.002),
                    (0.096, 0.006),
                    (0.088, 0.011),
                    (0.0001, 0.011),
                ],
                walnut,
                OAK,
                40,
            )
            m.profile(
                "inlay", [0, 0, z], [(0.0962, -0.001), (0.0962, 0.003)], gold, GOLD, 40
            )
        for a in np.arange(4) * pi / 2 + pi / 4:
            m.profile(
                "post",
                [0.078 * cos(a), 0.078 * sin(a), 0],
                [
                    (0.012, 0.013),
                    (0.011, 0.034),
                    (0.008, 0.045),
                    (0.006, 0.2),
                    (0.012, 0.232),
                    (0.012, 0.261),
                ],
                oak,
                OAK,
                16,
            )
        m.profile(
            "bulb",
            [0, 0, 0],
            [
                (0.002, 0.02),
                (0.044, 0.021),
                (0.053, 0.037),
                (0.056, 0.06),
                (0.048, 0.088),
                (0.007, 0.128),
                (0.005, 0.137),
                (0.007, 0.146),
                (0.048, 0.184),
                (0.056, 0.212),
                (0.054, 0.238),
                (0.042, 0.254),
                (0.002, 0.255),
            ],
            marble,
            18,
            42,
        )
        m.profile(
            "sand",
            [0, 0, 0],
            [
                (0.049, 0.03),
                (0.052, 0.043),
                (0.048, 0.055),
                (0.0013, 0.085),
                (0.0013, 0.146),
                (0.033, 0.173),
                (0.041, 0.181),
                (0.001, 0.182),
            ],
            ochre * 1.83,
            FLAT,
            38,
        )
    if name == "quill":
        m.profile(
            "pot",
            [0, 0, 0],
            [
                (0.032, 0),
                (0.045, 0.006),
                (0.048, 0.037),
                (0.026, 0.058),
                (0.025, 0.073),
                (0.018, 0.073),
                (0.019, 0.054),
            ],
            moss,
            BRONZE,
            20,
            flute=0.045,
        )
        m.ball("ink", [0, 0, 0.064], [0.0175, 0.0175, 0.003], black * 0.133)
        axis = unit(V([0.37, 0.076, 1.0]))
        side = unit(np.cross(Y, axis))
        m.bar(
            "shaft",
            Z * 0.041,
            Z * 0.041 + axis * 0.323,
            0.00264,
            vellum,
            FLAT,
            10,
            0.0004,
        )
        for j in [-1, 1]:
            for i in range(55):
                a = i / 55
                root = Z * 0.041 + axis * (0.104 + 0.215 * a)
                r = 0.0226 * (0.58 + 0.42 * sin(a * 3)) * (1 - a**7)
                end = (
                    root
                    + side * j * r
                    + axis * (0.004 + 0.021 * sin(pi * (a * 0.85 + 0.015))) * (1 - a**8)
                )
                p = V(
                    [
                        [root, root + (end - root) * 0.52 - Y * 0.002, end],
                        [
                            root + 0.0041 * axis,
                            (end + root) * 0.5 + 0.0045 * axis - Y * 0.002,
                            end + 0.0042 * axis,
                        ],
                    ]
                )
                m.grid(
                    "vanes",
                    FLAT,
                    p,
                    *np.meshgrid([0, 1, 2], [0, 1]),
                    marble * m.r.uniform(0.67, 1.0),
                )
    if name == "candle":
        m.profile(
            "base",
            [0, 0, 0],
            [
                (0.001, 0.001),
                (0.083, 0),
                (0.093, 0.011),
                (0.09, 0.02),
                (0.079, 0.022),
                (0.026, 0.012),
                (0.016, 0.062),
                (0.027, 0.084),
                (0.032, 0.10),
            ],
            gold,
            BRONZE,
            42,
        )
        m.loop("loop", [0.089, 0, 0.038], X * 0.028, Z * 0.029, 0.005, gold, BRONZE, 29)
        m.profile(
            "wax",
            [0, 0, 0],
            [(0.024, 0.097), (0.021, 0.251), (0.022, 0.267), (0.005, 0.258)],
            vellum,
            FLAT,
            32,
            flute=0.053,
        )
        for i in range(7):
            a = i * 2 * pi / 7
            m.ball(
                "drip",
                [0.021 * sin(a), 0.021 * cos(a), 0.249],
                [0.003, 0.003, 0.01 + 0.031 * sin(2 * a) ** 2],
                vellum * 0.82,
            )
        m.bar("wick", [0, 0, 0.257], [0.003, 0, 0.279], 0.0016, black)
        m.profile(
            "light",
            [0, 0, 0],
            [(0.001, 0.27), (0.008, 0.284), (0.007, 0.292), (0.0002, 0.311)],
            ochre,
            WICK,
            18,
        )
    if name == "seal":
        # Tangent elliptical crown, tighter waist, foot captured by the brass ferrule.
        t = lin(0, 1, 34)
        r = (
            0.0094
            + 0.0088 * np.exp(-(((t - 0.05) / 0.20) ** 2))
            + 0.0117 * (t**3 * (10 - 15 * t + 6 * t * t))
        )
        a = lin(0, pi / 2 - 0.0001, 23)[1:]
        h = np.r_[0.016 + t * 0.057, 0.073 + 0.025 * sin(a)]
        r = np.r_[r, 0.0211 * cos(a)]
        t, z = np.meshgrid(lin(0, 2 * pi, 88), h)
        m.grid(
            "handle",
            OAK,
            xyz(r[:, None] * cos(t), r[:, None] * sin(t), z),
            0.049 * t + z * 0.39,
            z * 0.91,
            walnut,
        )
        m.profile(
            "die",
            [0, 0, 0],
            [
                (0.00001, 0),
                (0.012, 0),
                (0.013, 0.001),
                (0.013, 0.006),
                (0.011, 0.008),
                (0.0104, 0.014),
                (0.014, 0.015),
                (0.016, 0.019),
            ],
            gold * 0.91,
            GOLD,
            64,
        )
        m.profile(
            "ferrule",
            [0, 0, 0],
            [
                (0.0164, 0.017),
                (0.0185, 0.018),
                (0.019, 0.023),
                (0.0168, 0.026),
                (0.0152, 0.027),
            ],
            gold * 0.93,
            GOLD,
            64,
        )
    if name == "letter":
        from post import folded

        folded(m)
    return m


ITEMS = ["spectacles", "glass", "quill", "candle", "seal", "letter", "pocket", "chain"]
if __name__ == "__main__":
    for key in ITEMS:
        object_model(key).save(key)
