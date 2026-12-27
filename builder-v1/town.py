"""Terraces on a height field. Place the entrance of each house along a lane."""

from math import atan2, ceil, pi

import numpy as np

from buildings import make
from mesh import V, Z, rz
from stone import Site


def elevation(x, y):
    return (
        0.027 * x
        + 0.087 * y
        + 2.87 * np.sin(0.039 * x + 0.022 * y)
        + 1.65 * np.sin(0.083 * y - 0.015 * x)
    )


def height_grid(samples, pitch):
    if (
        samples.ndim != 2
        or min(samples.shape) < 2
        or not np.isfinite(samples).all()
        or pitch <= 0
    ):
        raise ValueError("Bad elevation grid")
    rows, cols = samples.shape

    def height(x, y):
        u = np.clip(x / pitch + (cols - 1) * 0.5, 0, cols - 1.000001)
        v = np.clip(y / pitch + (rows - 1) * 0.5, 0, rows - 1.000001)
        i = u.astype(int)
        j = v.astype(int)
        a = u - i
        b = v - j
        return (1 - b) * ((1 - a) * samples[j, i] + a * samples[j, i + 1]) + b * (
            (1 - a) * samples[j + 1, i] + a * samples[j + 1, i + 1]
        )

    return height


def street(t, line):
    return (
        line * 30.75
        + 3.72 * np.sin(t * 0.034 + line * 0.66)
        + 1.122 * np.sin(0.052 * t + line * 0.415)
    )


def town(
    where="jerusalem",
    when=30,
    rich=0.41,
    age=0.62,
    seed=8,
    count=100,
    terrain=elevation,
):
    if not 1 <= count <= 100:
        raise ValueError("Count must be 1..100")
    sc = Site("Town", seed, age, rich, 2)
    rng = sc.rng
    sc.lots = []
    sc.lights = []
    sc.corners = []
    sc.entries = []
    coord = np.r_[-540, -350, -230, np.linspace(-146, 146, 170), 230, 350, 540]
    x, y = np.meshgrid(coord, coord)
    sc.panel(np.stack((x, y, terrain(x, y) - 0.068), axis=2), "soil")
    cols = int(ceil(np.sqrt(count)))
    lanes = int(ceil(count / (2 * cols)))
    for line in range(lanes):
        lane = line - (lanes - 1) / 2
        if where == "bethlehem":
            lane *= 1.41
        left = {s: -cols * 5.37 + rng.uniform(-4, 4) for s in (-1, 1)}
        x, dy = np.meshgrid(
            np.linspace(-6.72 * cols, 7.05 * cols, 132), np.linspace(-1.74, 1.74, 5)
        )
        y = street(x, lane) + dy
        sc.node = "Lane"
        sc.panel(np.stack((x, y, terrain(x, y) + 0.009), axis=2), "chalk")
        for col in range(cols):
            for sign in (-1, 1):
                ix = len(sc.lots)
                if ix >= count:
                    break
                seed_i = int(seed * 1001 + ix + 1)
                kind = "insula" if where == "rome" and ix % 5 == 0 else "house"
                rooms = int(rng.integers(1, 4))
                if kind == "insula":
                    rooms *= 2
                val = float(np.clip(rich + rng.uniform(-0.47, 0.41), 0, 0.93))
                s = make(kind, where, when, rooms, val, age, seed_i, "far")
                x0, x1, y0, y1 = s.bound
                if kind == "insula":
                    y0 = min(y0, -7.61)
                if where == "bethlehem":
                    x0 -= 1.32
                    x1 += 1.32
                    y1 += 0.46
                # Leave a few wider lanes amongst the closely spaced lots.
                gap = (
                    rng.uniform(2.84, 4.66) if ix % 7 == 1 else rng.uniform(0.36, 1.18)
                )
                cx = left[sign] + gap - x0
                for trial in range(8):
                    cy = street(cx, lane)
                    t = atan2(street(cx + 1, lane) - street(cx - 1, lane), 2)
                    R = rz(t if sign == 1 else t + pi)
                    pos = V([cx, cy, float(terrain(cx, cy)) + 0.097]) + R @ V(
                        [0, 2.14 - y0, 0]
                    )
                    q = (
                        np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]) @ R[:2, :2].T
                        + pos[:2]
                    )
                    miss = left[sign] + gap - min(q[:, 0])
                    if miss < 0.001:
                        break
                    cx += miss + 0.021
                left[sign] = max(q[:, 0])
                sc.corners.append(q)
                levels = terrain(q[:, 0], q[:, 1])
                pos[2] = max(pos[2], float(max(levels)) + 0.105)
                dz = pos[2] - min(levels) + 0.372
                origin = pos + R @ V([0, (y0 + y1) * 0.5, -dz * 0.5 - 0.11])
                sc.node = "Lot_" + str(ix + 1).zfill(3)
                sc.block(origin, [x1 - x0, y1 - y0, dz], "stone", 0, R)
                for p in s.parts:
                    p.p = (p.p @ R.T + pos).astype("f")
                    p.n = (p.n @ R.T).astype("f")
                    p.node = sc.node
                    sc.parts.append(p)
                # Connect the threshold to the locally sampled road.
                run = 2.19
                mid = pos + R @ V([0, y0, 0])
                foot = mid - R[:, 1] * run
                base = float(terrain(foot[0], foot[1]))
                delta = pos[2] - base
                steps = max(1, ceil(delta / 0.176))
                for j in range(steps):
                    a = (j + 0.5) / steps
                    top = delta * (j + 1) / steps + 0.26
                    sc.block(
                        [*(foot * (1 - a) + mid * a)[:2], base - 0.26 + top / 2],
                        [1.97, run / steps, top],
                        "stone",
                        0,
                        R,
                    )
                # Building up a small roof chamber is independent of the plan.
                if kind == "house" and where != "bethlehem" and ix % 4 == 2:
                    zmax = max(p.p[:, 2].max() for p in s.parts)
                    corner = pos + R @ V([(x1 - x0) * 0.16, 2.17, 0])
                    corner[2] = zmax + 0.466
                    sc.block(
                        corner,
                        [2.08, 2.27, 1.85],
                        "lime" if val > 0.41 else s.wallmat,
                        0,
                        R,
                    )
                    sc.block(corner + Z * 0.977, [2.32, 2.51, 0.184], "chalk", 0, R)
                    sc.block(
                        corner - R[:, 1] * 1.146, [0.38, 0.038, 0.65], "cedar", 0, R
                    )
                if gap > 2.6:
                    tree = V([min(q[:, 0]) - 0.86, cy + sign * 4.4, 0])
                    tree[2] = float(terrain(tree[0], tree[1])) - 0.23
                    h = rng.uniform(3.45, 5.821)
                    sc.rod(tree, tree + Z * h * 0.56, 0.103, "cedar", 6)
                    for _ in range(7):
                        sc.oval(
                            tree + Z * 0.718 * h + rng.normal(size=3) * 0.425,
                            [0.58, 0.61, h * 0.319],
                            rng.choice(["olive", "green"]),
                            n=7,
                            b=4,
                        )
                sc.lots.append(
                    (
                        ix + 1,
                        seed_i,
                        kind,
                        rooms,
                        *pos,
                        R[0, 0],
                        R[1, 0],
                        x1 - x0,
                        y1 - y0,
                        val,
                    )
                )
                if ix % 3 != 1:
                    sc.lights.append(mid + Z * 1.54 - R[:, 1] * 0.78)
                for x, y, z in s.drains:
                    sc.drains.append(pos + R @ V([x, y, z]))
                for along, c, axis, z, sill, width, head, depth in s.openings:
                    point = pos + R @ V([axis, c, z] if along else [c, axis, z])
                    sc.entries.append(
                        (
                            ix + 1,
                            *point,
                            np.rad2deg(t)
                            + (180 if sign < 0 else 0)
                            + (90 if along else 0),
                            sill,
                            width,
                            head,
                            depth,
                        )
                    )
                for role, x, y, z, w, d, yaw in s.places:
                    q = pos + R @ V([x, y, z])
                    sc.places.append(
                        (
                            sc.node + "_" + role,
                            *q,
                            w,
                            d,
                            yaw + np.rad2deg(t) + (180 if sign < 0 else 0),
                        )
                    )
    sc.centre = (0, 1, 0)
    sc.view = (66, -160, 72)
    return sc
