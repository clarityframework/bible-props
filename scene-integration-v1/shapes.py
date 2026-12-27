"""Jointed grey gauges, and an optional removable writing board with a baked surface."""

import json
import math

import numpy as np

from parts import Part, Surface, unit, vector


class Mesh:
    def __init__(self):
        self.v = []
        self.f = []
        self.nodes = {}
        self.nv = self.nf = 0

    def rings(
        self,
        label,
        profile,
        width=24,
        color=(0.334, 0.34, 0.347),
        expo=1.0,
        transform=None,
    ):
        # Each row is z, radius x, radius y, x, y. All joints use closed end rings.
        z, a, b, x, y = np.array(profile).T[:, :, None]
        phase = np.linspace(0, math.tau, width + 1)

        def wave(v):
            return np.sign(v) * np.abs(v) ** expo

        p = np.stack(
            [x + a * wave(np.cos(phase)), y + b * wave(np.sin(phase)), z + phase * 0],
            -1,
        )
        if transform is not None:
            p = p @ transform[0].T + transform[1]
        dx = np.gradient(p, axis=1)
        dz = np.gradient(p, axis=0)
        dx[:, 0] = dx[:, -1] = (dx[:, 0] + dx[:, -1]) * 0.5
        n = unit(np.cross(dx, dz))
        d = np.zeros((*p.shape[:2], 15), "f")
        d[:, :, :3] = p
        d[:, :, 3:6] = n
        d[:, :, 6:8] = p[:, :, :2]
        d[:, :, 8:11] = color
        d[:, :, 11:14] = unit(dx)
        d[:, :, 14] = 1
        i = (
            np.arange(p.shape[0] * (width + 1)).reshape(-1, width + 1)[:-1, :-1].ravel()
            + self.nv
        )
        j = i + width + 1
        faces = np.vstack(
            [np.stack([i, i + 1, j + 1, i * 0], 1), np.stack([i, j + 1, j, i * 0], 1)]
        )
        self.v.append(d.reshape(-1, 15))
        self.f.append(faces)
        self.nodes[label] = (self.nf, self.nf + len(faces))
        self.nv += d.size // 15
        self.nf += len(faces)

    def limb(self, key, p, q, r, s, depth=1.0):
        axis = unit(vector(q) - p)
        x = unit(np.cross([0, 1, 0], axis))
        y = np.cross(axis, x)
        h = np.linalg.norm(vector(q) - p)
        prof = [
            (-0.42 * r, 0.001),
            (-0.31 * r, 0.58 * r),
            (0, r),
            (0.255 * h, 1.026 * r),
            (0.65 * h, 0.28 * r + 0.72 * s),
            (0.91 * h, 0.976 * s),
            (h, 0.88 * s),
            (h + 0.31 * s, 0.63 * s),
            (h + 0.47 * s, 0.001),
        ]
        self.rings(
            key,
            [(z, t, t * depth, 0, 0) for z, t in prof],
            16,
            transform=(np.array([x, y, axis]).T, vector(p)),
        )

    def done(self, label):
        return Part(
            label,
            np.vstack(self.v),
            np.vstack(self.f).astype("i"),
            [Surface("grey")],
            self.nodes,
            [],
        )


def shoe(sign, x=0):
    m = Mesh()
    m.rings(
        "sole",
        [
            (z, a, b, x + s, 0.092 * sign)
            for z, a, b, s in [
                (0, 0.0001, 0.0001, 0.037),
                (0, 0.105, 0.041, 0.047),
                (0.006, 0.119, 0.047, 0.048),
                (0.019, 0.126, 0.049, 0.05),
                (0.043, 0.118, 0.048, 0.046),
                (0.063, 0.08, 0.041, 0.016),
                (0.092, 0.039, 0.034, 0),
                (0.099, 0.0001, 0.0001, 0),
            ]
        ],
        20,
        expo=0.78,
    )
    return m.done("foot")


def core(hip, seated):
    m = Mesh()

    def shell(label, profile, expo=1):
        m.rings(label, [(hip + z, a, b, x, 0) for z, a, b, x in profile], 28, expo=expo)

    shell(
        "pelvis",
        [
            (0, 0.001, 0.001, 0),
            (0, 0.071, 0.102, 0),
            (0.019, 0.092, 0.14, 0),
            (0.067, 0.105, 0.161, 0),
            (0.121, 0.104, 0.158, 0),
            (0.19, 0.089, 0.128, 0.004),
            (0.197, 0.005, 0.005, 0),
        ],
        0.81,
    )
    lean = 0.028 if seated else 0.003
    shell(
        "ribcage",
        [
            (0.133, 0.002, 0.002, 0),
            (0.152, 0.088, 0.127, 0.004),
            (0.244, 0.086, 0.131, 0.009),
            (0.302, 0.097, 0.143, 0.013),
            (0.42, 0.112, 0.17, lean + 0.011),
            (0.491, 0.109, 0.182, lean + 0.008),
            (0.554, 0.091, 0.19, lean),
            (0.587, 0.073, 0.162, lean),
            (0.631, 0.056, 0.068, lean),
            (0.65, 0.002, 0.002, lean),
        ],
        0.9,
    )
    shell(
        "neck",
        [
            (0.591, 0.052, 0.058, lean),
            (0.664, 0.054, 0.052, lean + 0.013),
            (0.746, 0.048, 0.049, lean + 0.018),
        ],
    )
    shell(
        "head",
        [
            (0.652, 0.003, 0.014, lean + 0.078),
            (0.671, 0.054, 0.059, lean + 0.045),
            (0.702, 0.079, 0.071, lean + 0.034),
            (0.745, 0.09, 0.079, lean + 0.026),
            (0.781, 0.096, 0.084, lean + 0.02),
            (0.828, 0.089, 0.081, lean + 0.016),
            (0.867, 0.068, 0.059, lean + 0.016),
            (0.886, 0.04, 0.037, lean + 0.015),
            (0.894, 0.001, 0.003, lean + 0.015),
        ],
    )
    for s in [-1, 1]:
        sh = [lean, 0.183 * s, hip + 0.527]
        el = [
            0.047 if seated else -0.031,
            (0.158 if seated else 0.214) * s,
            hip + (0.304 if seated else 0.265),
        ]
        hand = (
            [0.275, 0.11 * s, hip + 0.224]
            if seated
            else [0.061, 0.198 * s, hip + 0.061]
        )
        m.limb(f"shoulder{s}", sh, el, 0.061, 0.044, 0.962)
        m.limb(f"elbow{s}", el, hand, 0.044, 0.032)
        end = [
            hand[0] + (0.083 if seated else 0.008),
            hand[1],
            hand[2] - (0.013 if seated else 0.121),
        ]
        m.limb(f"hand{s}", hand, end, 0.037, 0.031, 0.71)
    return m.done("core")


def legs(hip, feet, seated):
    m = Mesh()
    for s, z in zip([-1, 1], feet):
        k = [
            0.365 if seated else 0.012,
            0.092 * s,
            (hip + 0.097 if seated else z + 0.476),
        ]
        bottom = [0.373 if seated else 0.0, 0.092 * s, z + 0.061]
        m.limb(f"thigh{s}", [0.024, 0.086 * s, hip + 0.091], k, 0.078, 0.059, 0.89)
        m.limb(f"calf{s}", k, bottom, 0.058, 0.032, 0.86)
    return m.done("legs")


def tablet(folder):
    tile = json.loads((folder / "tile.json").read_text())
    m = Mesh()
    m.rings(
        "edge",
        [
            (0, 0.001, 0.001, 0, 0),
            (0, 0.265, 0.152, 0, 0),
            (0.002, 0.268, 0.155, 0, 0),
            (0.015, 0.268, 0.155, 0, 0),
            (0.019, 0.264, 0.151, 0, 0),
            (0.019, 0.001, 0.001, 0, 0),
        ],
        64,
        (1.0, 1.0, 1.0),
        0.12,
    )
    b = m.done("board")
    b.v[:, 6:8] /= tile["tile_m"]
    b.v[:, 11:14] = [1, 0, 0]
    b.surfaces = [
        Surface(
            tile["material"]["label"],
            (folder / "color.png").read_bytes(),
            (folder / "normal.png").read_bytes(),
            0.5,
            tile["material"]["rough"],
        )
    ]
    return b
