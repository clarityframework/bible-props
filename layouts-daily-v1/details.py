"""Small scale cues. XY origin at centre, on the floor."""

import numpy as np

from geometry import combine


def stock(k, box, turn, spin):
    rng = np.random.default_rng(291)

    def piece(g, position, scale, rot, col, m):
        v, f = g
        r = spin(rot)
        v[:, :3] = (v[:, :3] * scale) @ r.T + position
        v[:, 3:6] = v[:, 3:6] @ r.T
        v[:, 6:9] = col
        f[:, 3] = m
        return v, f

    straw = [0.821, 0.526, 0.172]
    chips = [0.732, 0.437, 0.174]
    groups = []
    if k == "chips":
        for j in range(105):
            x, y = rng.normal(0, [0.311, 0.084])
            z = rng.uniform(0.003, 0.016)
            groups.append(
                piece(
                    box(),
                    [x, y, z / 2],
                    [rng.uniform(0.017, 0.118), rng.uniform(0.005, 0.019), z],
                    rng.uniform(0, 360),
                    np.multiply(chips, rng.uniform(0.57, 1.4)),
                    2,
                )
            )
    if k == "field":
        for j in range(347):
            x, y = rng.uniform(-1, 1, 2)
            z = rng.uniform(0.059, 0.264)
            v, f = piece(
                box(),
                [x * 2.25, y, z / 2],
                [0.011, 0.014, z],
                rng.uniform(0, 360),
                np.multiply(straw, rng.uniform(0.37, 0.96)),
                3,
            )
            v[:, 0] += v[:, 2] * rng.uniform(-0.08, 0.65)
            groups.append((v, f))
    if k == "ear":
        for i in range(9):
            x, y = rng.uniform(-0.389, 0.389), rng.uniform(-0.12, 0.12)
            rot = rng.uniform(-61, 61)
            r = spin(rot)
            groups.append(
                piece(box(), [x, y, 0.0045], [0.335, 0.006, 0.009], rot, straw, 2)
            )
            for j in range(9):
                groups.append(
                    piece(
                        box(),
                        np.array([x, y, 0])
                        + r @ [0.119 + j * 0.012, (-1) ** j * 0.007, 0.007],
                        [0.031, 0.011, 0.014],
                        rot + (-1) ** j * 31,
                        straw,
                        2,
                    )
                )
    if k == "fabric":
        for i in range(8):
            v, f = piece(
                box(),
                [0, 0, (i + 0.5) * 0.009],
                [0.531, 0.281, 0.009],
                i * 1.3,
                [0.13, 0.244, 0.258] if i != 6 else straw,
                7,
            )
            groups.append((v, f))
    if k == "mesh":
        # Diamond openings on a slanted rack. Rotate square threads around the local normal.
        for side in [-1, 1]:
            for j in range(-16, 17):
                intercept = j * 0.094
                lo = max(-0.86, -0.649 - intercept)
                hi = min(0.86, 0.649 - intercept)
                if hi - lo < 0.027:
                    continue
                v, f = box()
                t = (v[:, 0] + 0.5) * (hi - lo) + lo
                z = side * (t + intercept) + 0.649
                v[:, 0] = t
                v[:, 1] = v[:, 1] * 0.012 - 0.38 * z
                v[:, 2] = v[:, 2] * 0.015 + z
                v[:, 6:9] = [0.336, 0.222, 0.118]
                f[:, 3] = 2
                groups.append((v, f))
        for x in [-0.884, 0.884]:
            groups.append(
                piece(
                    box(),
                    [x, -0.234, 0.65],
                    [0.053, 0.586, 1.3],
                    0,
                    [0.204, 0.097, 0.041],
                    2,
                )
            )
    v, f = combine(groups)
    v[:, :2] -= (v[:, :2].max(0) + v[:, :2].min(0)) * 0.5
    return v, f
