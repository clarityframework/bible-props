"""Individually framed street fronts. Z up. Front is -Y in each local frame."""

from builders import *
from objects import paste

# Widths, total storeys, number of bays from ground up, and timber pattern. Design values.
MARKET = [
    (4.18, 2, [2, 3], 0),
    (5.33, 3, [3, 2, 3], 1),
    (4.76, 2, [3, 2], 4),
    (5.67, 2, [3, 4], 2),
    (4.36, 3, [2, 3, 2], 0),
    (4.19, 2, [3, 3], 3),
    (5.27, 2, [2, 4], 4),
    (5.91, 3, [3, 4, 3], 3),
    (4.62, 3, [2, 2, 3], 1),
    (6.32, 2, [4, 3], 0),
]
BANK = [
    (4.35, 2, [3, 2], 1),
    (5.02, 3, [3, 2, 3], 0),
    (4.13, 2, [2, 3], 2),
    (5.94, 2, [3, 4], 4),
    (4.41, 3, [2, 2, 3], 3),
    (5.17, 2, [3, 3], 1),
    (5.88, 3, [4, 3, 4], 2),
]


def houses(key):
    row = MARKET if key == "market" else BANK
    left = -sum(x[0] for x in row[:6]) * 0.5 if key == "market" else -9.87
    end = 3.04
    for j, (w, n, bays, pattern) in enumerate(row):
        code = j + (10 if key == "wharf" else 0)
        rng = np.random.default_rng(20832 + code)
        heights = rng.uniform(2.34, 2.805, n)
        heights[0] += rng.uniform(0.24, 0.56)
        offsets = np.round(rng.uniform(0.308, 0.489, n - 1), 4)
        yaw0 = 0.0
        if j < 6 or key == "wharf":
            x = left + w / 2
            left += w + 0.073
            y = (4.856 if key == "market" else 6.531) + 0.101 * sin(j * 4.32)
        else:
            s = -1 if j < 8 else 1
            if j == 8:
                end = 3.04
            x = s * (8.942 + 0.08 * sin(j))
            y = end - w / 2
            end -= w + 0.109
            yaw0 = -s * pi / 2
        yield dict(
            key=f"{key}{j + 1:02}",
            code=code,
            x=x,
            y=y,
            yaw_rad=yaw0,
            width=w,
            heights=heights.round(4).tolist(),
            bays=bays,
            braces=pattern,
            jetty=offsets.tolist(),
            painted=code in (4, 12),
            pitch=round(rng.uniform(0.426, 0.797), 4),
            door=int(rng.integers(0, bays[0])),
            shutters=(j + 1) % 4,
        )


def facade(house):
    code = house["code"]
    w = house["width"]
    n = house["key"]
    m = Model(4601 + code)
    rng = m.r
    tint = [
        V([0.635, 0.574, 0.465]),
        V([0.731, 0.634, 0.491]),
        V([0.829, 0.796, 0.687]),
        V([0.66, 0.631, 0.571]),
        V([0.695, 0.58, 0.413]),
    ]
    timber = [
        V([0.141, 0.079, 0.043]),
        V([0.093, 0.078, 0.066]),
        V([0.076, 0.048, 0.027]),
        V([0.141, 0.124, 0.095]),
        V([0.048, 0.039, 0.037]),
    ]
    plaster = tint[(code * 3 + 1) % 5] * rng.uniform(0.79, 1.064)
    wood = timber[(code * 2 + 3) % 5] * rng.uniform(0.83, 1.14)
    if house["painted"]:
        wood = V([0.182, 0.064, 0.036])

    def panel(label, x, y, z, dx, dy, dz, c=None, mat=OAK):
        color = wood if c is None else c
        m.brick(
            n + "_" + label,
            [x, y, z],
            [dx, dy, dz],
            color * rng.uniform(0.866, 1.078),
            mat,
        )

    def brace(p, q, k=0.087):
        m.beam(n + "_brace", p, q, k, k * 1.18, wood * rng.uniform(0.81, 1.11))

    def window(x, y, z, span, height, num, floor):
        col = wood * 1.21
        # Depth between the dark casement, glass, frame and overhanging sill.
        panel("reveal", x, y - 0.051, z, span + 0.102, 0.111, height + 0.15, void, FLAT)
        count = 2 if span < 1.14 else 3
        if (code + num + floor) % 5 == 0:
            count = 1
        dy = span / count
        for k in range(count):
            xx = x + dy * (k - (count - 1) / 2)
            pane = V([0.134, 0.172, 0.174]) * rng.uniform(0.44, 1.12)
            if rng.uniform() < 0.28:
                pane *= 0.10
            panel(
                "light", xx, y - 0.108, z, dy - 0.044, 0.014, height - 0.018, pane, FLAT
            )
            if count == 1 or (num + floor + code) % 2 == 0:
                # Leaded lights, individual diagonals clipped to the pane.
                for sign in (-1, 1):
                    for off in np.arange(
                        -height / 2 - dy * 0.43, height / 2 + dy * 0.38, 0.347
                    ):
                        a = max(-0.5 * dy, (-0.5 * height - off) * 0.73)
                        b = min(0.5 * dy, (0.5 * height - off) * 0.73)
                        if b - a < 0.022:
                            continue
                        m.beam(
                            n + "_lead",
                            [xx + sign * a, y - 0.125, z + off + a / 0.73],
                            [xx + sign * b, y - 0.125, z + off + b / 0.73],
                            0.012,
                            0.011,
                            lead * 0.51,
                            FLAT,
                        )
        for a in lin(-0.5, 0.5, count):
            panel(
                "mullion", x + span * a, y - 0.128, z, 0.044, 0.088, height + 0.083, col
            )
        for b in [-0.5, 0.5, 0.12 if floor % 2 else 0.176]:
            panel("rail", x, y - 0.137, z + height * b, span + 0.118, 0.091, 0.058, col)
        panel(
            "sill",
            x,
            y - 0.116,
            z - height / 2 - 0.041,
            span + 0.224,
            0.285,
            0.083,
            wood * 1.37,
        )
        mode = (house["shutters"] + num + floor) % 4
        if mode in [1, 2]:
            for s in (-1, 1):
                # Open shutters have iron straps and planks of different widths.
                half = min(0.26 * span, 0.253)
                loc = x + s * (span * 0.5 + half * 0.52 + 0.061)
                for i in (-1, 1):
                    panel(
                        "shutter",
                        loc + i * half * 0.245,
                        y - 0.108,
                        z,
                        half * 0.467,
                        0.061,
                        height,
                        col * 1.45,
                    )
                for i in (-1, 1):
                    panel(
                        "strap",
                        loc,
                        y - 0.141,
                        z + i * height * 0.315,
                        half,
                        0.024,
                        0.026,
                        iron * 0.48,
                        BRONZE,
                    )
        if mode == 3:
            panel(
                "hood",
                x,
                y - 0.155,
                z + height * 0.557,
                span + 0.272,
                0.345,
                0.063,
                wood,
            )

    z = 0
    front = 0
    for j, h in enumerate(house["heights"]):
        if j:
            step = house["jetty"][j - 1]
            for xx in np.linspace(-w * 0.454, w * 0.454, round(w / 0.55)):
                panel(
                    "joist",
                    xx,
                    front - step * 0.52,
                    z - 0.067,
                    0.119,
                    step + 0.26,
                    0.154,
                    wood * 1.24,
                )
                brace(
                    [xx, front - 0.016, z - 0.346], [xx, front - step, z - 0.116], 0.093
                )
            front -= step
        panel("render", 0, front + 1.957, z + h / 2, w - 0.079, 3.914, h, plaster, CUT)
        panel("plate", 0, front - 0.043, z + 0.086, w, 0.188, 0.172)
        panel("plate", 0, front - 0.055, z + h - 0.082, w, 0.169, 0.164)
        count = house["bays"][j]
        pitch = w / count
        borders = lin(-0.496, 0.496, count) * w
        for xx in borders:
            panel("upright", xx, front - 0.047, z + h * 0.5, 0.126, 0.152, h - 0.194)
        for i in range(count):
            x = (borders[i] + borders[i + 1]) / 2
            if j == 0 and i == house["door"]:
                dh = rng.uniform(1.925, 2.229)
                dw = min(pitch * 0.79, rng.uniform(0.94, 1.337))
                panel(
                    "frame",
                    x,
                    front - 0.075,
                    z + dh * 0.5,
                    dw + 0.18,
                    0.158,
                    dh + 0.174,
                    wood * 0.57,
                )
                cuts = 6 + code % 4
                for l in range(cuts):
                    panel(
                        "door",
                        x + dw * ((l + 0.5) / cuts - 0.5),
                        front - 0.173,
                        z + dh * 0.5,
                        dw / cuts - 0.007,
                        0.073,
                        dh - 0.042,
                        wood * 2.2,
                    )
                for rate in [0.212, 0.746]:
                    panel(
                        "iron",
                        x - 0.129,
                        front - 0.215,
                        z + dh * rate,
                        dw * 0.68,
                        0.025,
                        0.052,
                        iron * 0.33,
                        BRONZE,
                    )
                panel(
                    "escutcheon",
                    x + dw * 0.295,
                    front - 0.228,
                    z + 1.05,
                    0.068,
                    0.063,
                    0.093,
                    iron,
                    BRONZE,
                )
                m.loop(
                    n + "_ring",
                    [x + dw * 0.295, front - 0.252, z + 1.0],
                    X * 0.054,
                    Z * 0.058,
                    0.011,
                    lead,
                    BRONZE,
                    15,
                    5,
                )
                panel(
                    "lintel", x, front - 0.13, z + dh + 0.114, dw + 0.275, 0.26, 0.139
                )
                if code % 3 == 0:
                    panel(
                        "visor",
                        x,
                        front - 0.278,
                        z + dh + 0.274,
                        dw + 0.448,
                        0.602,
                        0.109,
                    )
                continue
            base = z + (0.973 if j else rng.uniform(0.869, 1.132))
            height = min(h - (base - z) - 0.398, rng.uniform(0.863, 1.383))
            wid = min(pitch * 0.631, rng.uniform(0.815, 1.486))
            if house["braces"] == 4 and j and i == 0:
                brace(
                    [x - pitch * 0.412, front - 0.076, z + 0.168],
                    [x + pitch * 0.437, front - 0.076, z + h - 0.142],
                    0.132,
                )
                brace(
                    [x + pitch * 0.423, front - 0.076, z + 0.168],
                    [x + 0.025, front - 0.076, z + h * 0.491],
                    0.115,
                )
                continue
            window(x, front, base + height / 2, wid, height, i, j)
            panel("rail", x, front - 0.041, base - 0.138, pitch, 0.153, 0.095)
            style = house["braces"]
            if style == 3:
                for k in (-1, 0, 1):
                    panel(
                        "short",
                        x + pitch * 0.211 * k,
                        front - 0.034,
                        z + 0.481,
                        0.092,
                        0.145,
                        0.645,
                    )
            else:
                for s in [-1, 1]:
                    if style in (1, 4) and s != (-1 if (i + j) % 2 else 1):
                        continue
                    a = s * pitch * 0.398
                    b = -a if style in (1, 2) else 0
                    brace(
                        [x + a, front - 0.054, z + 0.165],
                        [x + b, front - 0.054, base - 0.162],
                        0.094,
                    )
        z += h
    g = w * house["pitch"]
    # A continuous triangular plaster gable and the two sloping roof planes.
    verts = V([[-w * 0.5, front, z], [w * 0.5, front, z], [0, front, z + g]])
    v = np.column_stack(
        [verts, np.tile(-Y, (3, 1)), verts[:, [0, 2]] / 1.7, np.tile(plaster, (3, 1))]
    )
    m.add(n + "_gable", CUT, (v, V([[0, 1, 2]])))
    # Close the rear gable and the roof return, including the space below the ridge tile.
    back = v.copy()
    back[:, 1] += 3.914
    back[:, 3:6] = Y
    m.add(n + "_gable", CUT, (back, V([[2, 1, 0]])))
    panel("ridge", 0, front + 1.96, z + g + 0.04, 0.162, 4.295, 0.222, wood)
    panel("king", 0, front - 0.061, z + g / 2, 0.144, 0.182, g)
    for f in [0.04, 0.42, 0.732]:
        width = w * (1 - f)
        panel("tie", 0, front - 0.044, z + f * g, width, 0.19, 0.137)
        if f < 0.6:
            for s in (-1, 1):
                if code % 3 == 1:
                    brace(
                        [s * width * 0.415, front - 0.067, z + g * f],
                        [0, front - 0.067, z + g * (0.42 if f < 0.1 else 0.732)],
                        0.086,
                    )
                else:
                    panel(
                        "gable-post",
                        s * width * 0.21,
                        front - 0.043,
                        z + g * (f + (0.193 if f < 0.1 else 0.159)),
                        0.077,
                        0.113,
                        g * (0.388 if f < 0.1 else 0.319),
                    )
    for s in (-1, 1):
        m.beam(
            n + "_bargeboard",
            [0, front - 0.205, z + g + 0.089],
            [s * w * 0.509, front - 0.205, z - 0.088],
            0.214,
            0.194,
            wood * 1.16,
        )
        slope = unit(V([s * 0.5 * w, 0, -g]))
        normal = unit(np.cross(slope, Y * s))
        pattern = V([0.291, 0.117, 0.059]) if code % 4 else V([0.113, 0.121, 0.133])
        rows = round(g / 0.169)
        for step in range(rows):
            dim = np.hypot(w * 0.5, g) / rows
            pos = (
                V([0, front + 1.893, z + g])
                + slope * dim * (step + 0.47)
                + normal * 0.081
            )
            m.brick(
                n + "_tile",
                pos,
                [dim * 1.129, 4.33, 0.125],
                pattern * rng.uniform(0.784, 1.14),
                TAR,
                axes=V([slope, s * Y, normal]),
            )
        m.beam(
            n + "_cap",
            [0, front - 0.295, z + g + 0.17],
            [s * w * 0.507, front - 0.295, z + 0.013],
            0.132,
            0.113,
            wood,
        )
    xx = w * (0.243 if code % 2 else -0.194)
    high = 0.677 * g
    panel("flue", xx, 1.655, z + high, 0.398, 0.463, g * 0.726, stone * 0.538, CUT)
    panel(
        "pot", xx, 1.655, z + high + 0.364 * g, 0.524, 0.522, 0.136, roof * 0.763, CUT
    )
    return m


def street_fronts(m, key):
    for a in houses(key):
        paste(m, facade(a), [a["x"], a["y"], 0], a["yaw_rad"])
