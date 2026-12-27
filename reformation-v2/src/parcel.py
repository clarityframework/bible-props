"""Cut hemp panels, gravity falls and a cross-lashed bale, all dimensions in metres."""

from binding import *
from objects import paste

flax = V([0.622, 0.438, 0.236])
thread = V([0.33, 0.194, 0.081])


def prism(m, o, d, c, name="padding", lash=False):
    # A stack of compacted folds. The top and bottom remain planar through the centre.
    half = V(d) * 0.5
    a, b = np.meshgrid(
        np.r_[-1.0, -0.98, -0.94, lin(-0.87, 0.87, 56), 0.94, 0.98, 1.0],
        np.r_[-1.0, -0.98, -0.94, lin(-0.87, 0.87, 38), 0.94, 0.98, 1.0],
    )
    for ax in range(3):
        i = (ax + 1) % 3
        j = (ax + 2) % 3
        for sign in [-1, 1]:
            s = a * sign
            q = xyz(a * 0, a * 0, a * 0)
            q[..., i] = s * half[i]
            q[..., j] = b * half[j]
            q[..., ax] = half[ax] * sign
            edge = min(0.028, half[2] * 0.565)
            core = np.clip(q, -half + edge, half - edge)
            p = core + unit(q - core) * edge
            x, y, z = p.transpose(2, 0, 1)
            if lash:
                # Width and length depart slightly from a box under tension.
                dist = np.minimum(abs(x - 0.027), abs(y + 0.023))
                load = np.exp(-((dist / 0.023) ** 2))
                pulse = 0.0036 * sin(24 * x + 21 * y + 22 * z) + 0.0019 * cos(
                    53 * z + 8 * y - x * 9
                )
                p = xyz(
                    x * (1 + 0.010 * cos(21 * z + 16 * y) - 0.026 * load),
                    y * (1 - 0.046 * load) + pulse * 0.55,
                    (z + half[2]) * (1 - 0.041 * load + 0.014 * cos(21 * x - 13 * y))
                    - half[2],
                )
            m.grid(name, HEMP, p + o, q[..., i], q[..., j], c)


def ridge(u, v, start, slant, width, height, curve=0):
    s = (u - start - v * slant - curve * v * v) / width
    return height * (np.exp(-s * s) - 0.36 * np.exp(-(((s - 1.17) * 0.89) ** 2)))


def hem(m, p, scale=0.0038):
    # Measured along each boundary so the stitched piping never detaches.
    tangent = unit(np.gradient(p, axis=0))
    side = unit(np.cross(tangent, V([0.18, -0.764, 0.741])))
    other = np.cross(tangent, side)
    a, b = np.meshgrid(np.arange(len(p)), lin(0, 2 * pi, 7))
    path = p[a] + scale * (cos(b)[..., None] * side[a] + sin(b)[..., None] * other[a])
    uv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    m.grid("turned-edge", HEMP, path, uv[a], b * scale, flax * 0.86)


def open_bale(m):
    q = Model(210)
    base = 0.041
    prism(q, [0, 0, base / 2], [1.061, 0.608, base], flax * 0.78)
    heights = []
    for i, (x, number, t) in enumerate(
        [(-0.254, 3, 0.058), (0.0, 3, 0.067), (0.254, 2, 0.078)]
    ):
        heights.append(stack(q, x, 0, base, number, 165 + i, 0.207, 0.316, t))
    # Use the actual top plane of each group. Transitions lie between the boards.
    u, v = np.meshgrid(lin(-0.607, 0.604, 158), lin(0, 1, 93))
    lip = (
        -0.399
        + 0.32 * np.exp(-(((u - 0.075) / 0.333) ** 2))
        + 0.067 * np.exp(-(((u - 0.342) / 0.145) ** 2))
    )
    lip += 0.043 * np.exp(-(((u + 0.337) / 0.076) ** 2)) - 0.028 * np.exp(
        -(((u - 0.221) / 0.068) ** 2)
    )
    t = lip + (0.391 + 0.017 * sin(u * 14) - lip) * v
    # A broad diagonal along the pulled corner and three local load paths of different lengths.
    load = (
        ridge(u, t, -0.216, -0.43, 0.037, 0.019, 1.82)
        * np.exp(-(((t + 0.107) / 0.178) ** 2))
        + ridge(u, t, 0.169, 0.26, 0.025, 0.008, -0.684)
        * np.exp(-(((t - 0.068) / 0.174) ** 2))
        + ridge(u, t, 0.345, -0.79, 0.032, 0.032, 0.51)
        * np.exp(-(((t + 0.116) / 0.106) ** 2))
        + ridge(u, t, -0.388, 0.224, 0.015, 0.009)
        * np.exp(-(((t - 0.06) / 0.174) ** 2))
        + ridge(t, u, 0.158, 0.13, 0.028, 0.021, -0.33)
        + ridge(t, u, -0.206, -0.177, 0.023, 0.015, -0.45)
    )
    load += 0.00211 * sin(21 * u - 16 * t + 0.67 * sin(t * 14)) + 0.00183 * sin(
        36 * t + 7 * u
    )

    def smooth(x):
        w = np.clip(x, 0, 1)
        return w * w * (3 - 2 * w)

    top = (
        heights[0]
        + (heights[1] - heights[0]) * smooth((u + 0.148) / 0.036)
        + (heights[2] - heights[1]) * smooth((u - 0.12) / 0.028)
    )
    side = np.maximum(0, abs(u) - 0.384)
    end = np.maximum(0, abs(t) - 0.182)
    fall = np.hypot(side, end)
    f = smooth(fall / 0.149)
    tilt = np.sign(u)
    bulge = 0.017 * (1 - np.exp(-side / 0.025)) + 0.45 * np.maximum(0, side - 0.161)
    x = np.clip(u, -0.384, 0.384) + tilt * bulge
    x += f * (0.012 * sin(16 * t + 3 * u) + 0.0045 * cos(43 * t + 3 * u) + load * 0.39)
    y = np.clip(t, -0.182, 0.182) + np.sign(t) * (
        0.018 * (1 - np.exp(-end / 0.023)) + 0.38 * np.maximum(0, end - 0.125)
    )
    y += f * (0.007 * cos(32 * u + 4 * t) - 0.017 * sin(16 * u - 4 * t) + load * 0.61)
    # Drape over the topmost point then pool residual length on the folded underlay.
    top = top + 0.002 + np.maximum(0, load) + 0.003 * abs(t)
    height = top - (fall - 0.010 * (1 - np.exp(-fall / 0.011)))
    contact = base + 0.003 + 0.0028 * (1 + sin(36 * u + 17 * t))
    gather = np.maximum(0, contact - height)
    height = (
        np.maximum(contact, height)
        + np.minimum(0.012, 0.15 * gather) * (1 + sin(19 * t + 12 * u)) * 0.43
    )
    x += tilt * np.minimum(0.071, gather * 0.46)
    panel = xyz(x, y, height)
    msk = fall < 0.000001
    # Let a broad central bearing patch touch the binding itself.
    seat = msk & (abs(u) < 0.101) & (abs(t) < 0.137)
    panel[..., 2] -= np.min(panel[..., 2][seat] - heights[1])
    assert panel[..., 2][seat].min() >= heights[1] - 1.0e-7
    q.grid(
        "flap",
        HEMP,
        panel,
        u,
        t,
        flax * (0.924 + 0.081 * cos(9 * t + 5 * u))[..., None],
    )
    hem(q, panel[0])
    hem(q, panel[:, -1])
    hem(q, panel[:, 0])
    # One returned edge on the table, folded outward on the uncovered side.
    s, v = np.meshgrid(lin(-0.505, 0.51, 138), lin(0, 1, 32))
    rise = (
        0.053
        + 0.097 * np.exp(-(((s - 0.313) / 0.122) ** 2))
        + 0.046 * np.exp(-(((s + 0.061) / 0.081) ** 2))
    )
    ridge1 = ridge(s, v, -0.32, 0.067, 0.031, 0.019) + ridge(
        s, v, 0.15, -0.08, 0.019, 0.012
    )
    y = (
        -0.293
        + 0.091 * sin(2.19 * v)
        + 0.008 * v
        + 0.012 * sin(14 * s) * v
        + 0.18 * ridge1
    )
    z = base - 0.001 + v * (rise + ridge1 + 0.004 * sin(29 * s)) - 0.009 * v**8
    toe = xyz(s + 0.015 * v * sin(9 * s + 0.82), y, z)
    q.grid("selvage", HEMP, toe, s, v * 0.184, flax * 0.8)
    hem(q, toe[-1], 0.0031)
    paste(m, q, [0.485, 1.305, 0.81])


def cord(m, pts, diam=0.010):
    # Three laid strands following a smooth closed section.
    delta = np.gradient(pts, axis=0)
    unitv = unit(delta)
    normal = unit(np.cross(unitv, [0.215, 0.982, 0.314]))
    outward = np.cross(unitv, normal)
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    for j in range(3):
        phase = (
            length / max(0.01, length[-1]) * 2 * pi * round(length[-1] / 0.049)
            + 2 * pi * j / 3
        )
        path = pts + 0.248 * diam * (
            normal * cos(phase)[:, None] + outward * sin(phase)[:, None]
        )
        i, a = np.meshgrid(np.arange(len(pts)), lin(0, 2 * pi, 6))
        p = path[i] + 0.27 * diam * (
            normal[i] * cos(a)[..., None] + outward[i] * sin(a)[..., None]
        )
        m.grid("cord", HEMP, p, length[i], a * diam * 0.27, thread * (1 + 0.15 * j))


def parcel():
    m = Model(1637)
    prism(m, [0, 0, 0.123], [0.621, 0.388, 0.246], flax, "bale", True)
    # Fold the projecting ends inwards; the two top flaps overlap longitudinally.
    for j in (-1, 1):
        s, t = np.meshgrid(lin(-1, 1, 76), lin(0, 1, 48))
        x = s * 0.276 * (1 - 0.081 * t) + 0.004 * sin(s * 14 + t)
        y = j * (0.197 - 0.262 * t - 0.013 * s)
        load = np.exp(-(((x - 0.027) / 0.018) ** 2)) + 0.28 * np.exp(
            -(((y + 0.023) / 0.032) ** 2)
        )
        z = 0.245 + 0.006 * j + 0.014 * t - 0.041 * np.exp(-17 * t) - 0.011 * load
        z += (
            0.009 * np.exp(-(((s + 0.617 - t * 0.32) / 0.14) ** 2))
            + 0.005 * sin(s * 8 + t * 3.6)
            + 0.004 * cos(s * 16 - t)
        )
        # Continue over the shoulder without projecting through the lower fold.
        mask = np.exp(-(((y + 0.023) / 0.030) ** 2)) + np.exp(
            -(((x - 0.027) / 0.029) ** 2)
        )
        z = z - 0.014 * np.minimum(1, mask)
        p = xyz(x, y, z)
        m.grid("overlap", HEMP, p, s * 0.28, t * 0.276, flax * (0.86 + 0.064 * j))
        hem(m, p[-1], 0.0026)
    for sign in (-1, 1):
        for b in (-1, 1):
            s, t = np.meshgrid(lin(0, 1, 26), lin(0, 1, 15))
            z = 0.024 + 0.203 * s
            y = b * (0.151 - 0.146 * t * (1 - abs(2 * s - 1)) - 0.008 * s)
            x = sign * (
                0.311
                + 0.006 * t
                + 0.004 * sin(s * 6.1 + t * 1.4)
                - 0.011 * (2 * s - 1) ** 6
                - 0.013 * (1 - t) ** 6
                - 0.009 * np.exp(-(((y + 0.023) / 0.027) ** 2))
            )
            q = xyz(x, y, z)
            m.grid("tucked", HEMP, q, s * 0.237, t * 0.142, flax * 0.863)
            hem(m, q[:, -1], 0.0026)
    # Low return is flattened under the weight. The lashing actually turns under the load.
    from scipy.interpolate import CubicSpline

    for j, r in enumerate((0.313, 0.199)):
        rect = V(
            [
                [-r, 0.035],
                [-r, 0.176],
                [-r + 0.006, 0.215],
                [-r + 0.021, 0.243],
                [-r + 0.066, 0.251],
                [-r * 0.41, 0.257],
                [0.009, 0.269],
                [0.095, 0.26],
                [r - 0.035, 0.248],
                [r, 0.215],
                [r, 0.16],
                [r, 0.066],
                [r - 0.009, 0.018],
                [r - 0.034, 0.005],
                [0, 0.005],
                [-r + 0.034, 0.005],
                [-r, 0.035],
            ]
        )
        rect[:, 1] = np.clip(rect[:, 1] + j * 0.004, 0, None)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rect, axis=0), axis=1))]
        a, z = CubicSpline(d, rect, bc_type="periodic")(lin(0, d[-1], 360)).T
        z = np.maximum(z, 0.0053)
        # Lift the rope smoothly over the tucked top, keep it outside both layers at the sides.
        along = np.abs(a) / r
        on_top = z > 0.205
        active = on_top & (along < 0.94)
        land = 0.255 - 0.009 * along**2 + 0.004 * sin(a * 49) + 0.005 * j
        z = np.where(
            active,
            np.maximum(
                z - 0.008, land - (np.maximum(0, along - 0.79) * 0.25) ** 0.91 * 0.29
            ),
            z,
        )
        z = np.maximum(0.00520, z)
        pts = xyz(a, -0.023, z) if not j else xyz(0.027, a, z)
        cord(m, pts)
    for k in range(3):
        a = lin(0, 2 * pi, 128)
        cord(
            m,
            xyz(
                0.027 + 0.018 * sin(a) + 0.004 * k,
                -0.023 + 0.011 * sin(a * 2) + 0.004 * k,
                0.274 + 0.009 * cos(a) + k * 0.004,
            ),
            0.0084,
        )
    s = lin(0, 1, 70)
    for sign in (-1, 1):
        cord(
            m,
            xyz(
                0.027 + 0.122 * sign * s,
                -0.023 + 0.038 * s + 0.013 * sin(s * 4 * sign),
                0.277 - 0.010 * s + 0.006 * sin(5 * s),
            ),
            0.008,
        )
    return m
