"""Sewn sections, hide turned over a shaped board, and loose edges supported in the gutter."""

from builders import *


def cover(m, o, w, h, t, c, name="binding"):
    # Round the corners in plan and then turn the skin round each board edge.
    a = V([0, 0.012, 0.031, 0.141, 0.48, 0.77, 0.96, 0.989, 1.0])
    rim = min(0.0025, 0.30 * t)
    d = V([w, h, t]) * 0.5
    for axis in range(3):
        i = (axis + 1) % 3
        j = (axis + 2) % 3
        for s in [-1, 1]:
            u, v = np.meshgrid(a if s > 0 else a[::-1], a)
            q = xyz(u * 0, u * 0, u * 0)
            q[..., axis] = s * d[axis]
            q[..., i] = (u * 2 - 1) * d[i]
            q[..., j] = (v * 2 - 1) * d[j]
            r = np.minimum(d * 0.47, [rim * 1.73, rim * 1.73, rim])
            core = np.clip(q, -d + r, d - r)
            p = core + unit((q - core) / r) * r
            edge = np.maximum(0, 1 - (d - abs(q)) / 0.005)
            wear = np.partition(edge, -2, axis=-1)[..., -2]
            corner = edge[..., 0] * edge[..., 1]
            wear = np.clip(
                (0.20 * wear + 0.51 * corner) * m.r.uniform(0.38, 1.20, u.shape), 0, 1
            )[..., None]
            color = V(c) * (1 - wear) + V([0.513, 0.266, 0.105]) * wear
            m.grid(name, HIDE, p + o, q[..., i], q[..., j], color)


def gathering(m, o, w, h, t, col=1):
    # Fine longitudinal paper strata are in the texture. End surfaces recede between gatherings.
    for side in range(4):
        nx, ny = [(0, -1), (1, 0), (0, 1), (-1, 0)][side]
        tangent = V([-ny, nx, 0])
        normal = V([nx, ny, 0])
        a, b = (w, h) if ny else (h, w)
        u, v = np.meshgrid(lin(-0.5, 0.5, 12), lin(0, 1, 16))
        pos = (
            o + normal * b * 0.5 + tangent * (u * a)[..., None] + Z * (v * t)[..., None]
        )
        shift = (
            0.00036 * np.sin(v * 22 + u * 3)
            + 0.00061 * np.sin(u * 9 + v * 8)
            + 0.00018 * np.sin(u * 5 + v * 51)
        )
        pos += normal * (shift * (1 - 4 * u * u) * sin(pi * v))[..., None]
        grime = (
            1
            - 0.163 * np.abs(u * 2) ** 3
            - 0.082 * np.cos(u * 5 + v) * sin(pi * v)
            - 0.064 * cos(v * 13)
        )
        m.grid(
            "leaves", EDGES, pos, u * a, v * t * 3.05, (grime * col)[..., None] * vellum
        )


def binding(m, o, w, h, d, c, emboss=False):
    o = V(o)
    t = min(0.0067, d * 0.136)
    for z in (t / 2, d - t / 2):
        cover(m, o + Z * z, w, h, t, c)
    gathering(m, o + Z * t, w * 0.957, h * 0.935, d - 2 * t)
    # Convex spine with head and tail wear, no timber grain.
    a, b = np.meshgrid(lin(0, pi, 10), lin(-0.5, 0.5, 12))
    r = 0.048 * w
    p = xyz(-0.466 * w - r * sin(a), b * h, 0.5 * d * (1 - 0.977 * cos(a)))
    wear = (0.21 * (2 * abs(b)) ** 7)[..., None]
    m.grid(
        "spine",
        HIDE,
        p + o,
        a * 0.5 * d,
        b * h,
        c * (1 - wear) + V([0.38, 0.18, 0.069]) * wear,
    )
    for y in [-0.396, -0.219, 0.219, 0.396]:
        m.bar(
            "raised-bands",
            o + [-0.499 * w, y * h, 0.103 * d],
            o + [-0.499 * w, y * h, 0.897 * d],
            0.022 * w,
            c * 1.25,
            HIDE,
            9,
        )
    if not emboss:
        for y in (-0.314, 0.307):
            m.brick(
                "tooled",
                o + [-0.512 * w, y * h, d * 0.5],
                [0.007 * w, 0.004 * h, d * 0.36],
                gold * 0.62,
                GOLD,
            )


def opened(m, o, w=0.2, h=0.29, d=0.053):
    o = V(o)
    q = Model(218)
    for j in [-1, 1]:
        u, v = np.meshgrid(lin(0, 1, 28), lin(0, 1, 19))
        x = u if j == 1 else 1 - u
        rel = (
            0.016 * sin(pi * x * 0.934) ** 0.83
            + 0.004 * x
            + 0.0012 * sin(v * 6 + x) * x
        )
        pos = xyz(j * w * x, h * (0.5 - v), d + rel)
        cover(q, o + X * j * w / 2 + Z * 0.005, w * 1.019, h * 1.036, 0.01, burg)
        # Each section is a complete leaf in local space. Stitch the exposed edges to its neighbours.
        low = pos.copy()
        low[..., 2] = 0.010
        for i in range(1, 9):
            sheet = pos.copy()
            sheet[..., 2] = 0.010 + (d - 0.010) * i / 8 + rel * (i / 8) ** 1.29
            if i == 8:
                q.grid(
                    "text",
                    15 if j == -1 else 16,
                    sheet + o,
                    u * 0.999 + 0.0005,
                    v * 0.999 + 0.0005,
                    1.0,
                    False,
                )
            else:
                q.grid(
                    "edge", LAID, sheet + o, u * w, v * h, vellum * (0.87 + 0.018 * i)
                )
            for edge in (0, -1):
                for a, b, s in [
                    (low[edge, :], sheet[edge, :], u[edge, :] * w),
                    (low[:, edge], sheet[:, edge], v[:, edge] * h),
                ]:
                    y = V([a, b])
                    q.grid(
                        "leaves",
                        EDGES,
                        y + o,
                        np.broadcast_to(s, (2, len(s))),
                        y[..., 2] * 3,
                        vellum * (0.83 + 0.015 * i),
                    )
            low = sheet
    # Keep the random stream of surrounding architecture independent of the new detail.
    m.r.random((14, 2))
    for name, k, v, f, _ in q.items():
        m.add(name, k, (v, f))


def stack(m, x, y, z, count, seed, w=0.204, h=0.295, d=0.065):
    rng = np.random.default_rng(seed)
    for i in range(count):
        dw, dh, dd = V([w, h, d]) * rng.uniform(
            [0.95, 0.951, 0.922], [1.026, 1.04, 1.03]
        )
        q = Model(seed + 17 * i)
        c = [walnut, moss * 0.53, burg * 0.53, oak * 0.331, black * 1.4][
            (i + seed) % 5
        ] * rng.uniform(0.81, 1.11)
        binding(q, V([0, 0, 0]), dw, dh, dd, c)
        a = yaw(rng.uniform(-0.073, 0.09))
        o = [x + rng.uniform(-0.005, 0.005), y, z]
        for key, k, v, f, _ in q.items():
            v[:, :3] = v[:, :3] @ a + o
            v[:, 3:6] = v[:, 3:6] @ a
            m.add(key, k, (v, f))
        z += dd
    return z


def shelves(m, z, j):
    rng = np.random.default_rng(16272 + j)
    cursor = -0.417
    # A short stack and a row of uneven spines leaning on the same shelf.
    extra = 0.357 if j != 1 else 0.0
    if extra:
        stack(m, -0.237, 1.795, z, 3 + j, 121 + j, 0.263, 0.299, 0.054)
        cursor += extra
    idx = 0
    while cursor < 1.586:
        w = rng.uniform(0.151, 0.287)
        h = rng.uniform(0.201, 0.346)
        d = rng.uniform(0.042, 0.089)
        # Alternating pairs lean inwards, their highest exposed corners touch.
        angle = rng.uniform(0.028, 0.146) * (1 if idx % 2 == 0 else -1)
        if idx % 5 == 3:
            angle *= 1.12
        A = V([[0, 1, 0], [sin(angle), 0, cos(angle)], [cos(angle), 0, -sin(angle)]])
        q = Model(533 + j * 139 + idx)
        c = [walnut, burg * 0.49, moss * 0.64, oak * 0.34, black, cedar][
            int(rng.integers(6))
        ] * rng.uniform(0.48, 1.32)
        binding(q, V([0, 0, 0]), w, h, d, c)
        pieces = list(q.items())
        for _, _, v, _, _ in pieces:
            v[:, :3] = v[:, :3] @ A
            v[:, 3:6] = v[:, 3:6] @ A
        xyzs = np.vstack([v[:, :3] for _, _, v, _, _ in pieces])
        lo = xyzs.min(0)
        hi = xyzs.max(0)
        offset = V(
            [cursor - lo[0], 1.628 + rng.uniform(-0.019, 0.057) - lo[1], z - lo[2]]
        )
        if hi[0] + offset[0] > 1.67:
            break
        for key, k, v, f, _ in pieces:
            v[:, :3] += offset
            m.add(f"row{j + 1}_{idx:02}_{key}", k, (v, f))
        cursor += (
            hi[0] - lo[0] + (0.0003 if idx % 2 == 0 else rng.uniform(0.003, 0.022))
        )
        idx += 1
