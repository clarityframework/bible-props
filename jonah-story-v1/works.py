"""Metres, +Z up. Surface colour, grain and pitting are independent of light."""

import io
from functools import lru_cache
from types import SimpleNamespace

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

from mesh import Form, strip
from parts import unit, yaw

A = np.asarray
tau = 2 * np.pi
earth = A([0.515, 0.335, 0.176])
chalk = A([0.731, 0.599, 0.431])
basalt = A([0.207, 0.154, 0.111])
cedar = A([0.282, 0.128, 0.055])
flax = A([0.647, 0.438, 0.195])
clay = A([0.567, 0.223, 0.082])


def jpeg(a):
    b = io.BytesIO()
    Image.fromarray(np.uint8(np.clip(a * 255, 0, 255))).save(
        b, format="JPEG", quality=94, subsampling=0
    )
    return b.getvalue()


@lru_cache(None)
def grain(name):
    seed = sum((i + 5) * ord(k) for i, k in enumerate(name))
    rng = np.random.default_rng(seed)
    n = 640
    y, x = np.mgrid[0:n, 0:n] / n

    def weave(u, v=None, bend=0):
        v = v or u
        return map_coordinates(
            rng.normal(size=(v, u)), [v * (y + bend), u * x], mode="grid-wrap", order=1
        )

    chips = weave(256)
    w = weave(7)
    patches = 0.4 * weave(22) + 0.33 * weave(48) + 0.23 * weave(101)
    d = 0.03 * w + 0.065 * patches + 0.036 * chips
    if name in ("wood", "plank", "reed"):
        grain = 0.004 * w + 0.002 * weave(5, 25)
        d += (
            0.066 * weave(4, 162, grain)
            + 0.051 * weave(11, 29, grain)
            + 0.017 * np.cos(tau * 233 * (y + grain))
        )
    if name in ("linen", "cord", "mat"):
        d += 0.061 * np.sin(148 * tau * x) * np.cos(149 * tau * y) + 0.023 * weave(
            14, 279
        )
    if name == "wet":
        d += 0.077 * weave(27, 4, 0.006 * w) + 0.057 * weave(45, 11, 0.004 * w)
    if name in ("stone", "loam", "lime", "brick", "chalk"):
        d -= 0.197 * np.maximum(-1.08 - chips - 0.38 * w, 0)
    h = d * 0.64 + 0.033 * weave(529)
    dx = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * 1.88
    dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * 1.88
    base = np.clip(0.793 + d, 0.31, 0.997)
    rgb = np.stack([base, base * 0.994, base * (0.98 - 0.028 * w)], 2)
    return jpeg(rgb), jpeg(0.5 + unit(np.stack([dx, dy, np.ones_like(dx)], 2)) * 0.5)


def uv(part, key):
    v = part.v
    n = v[:, 3:6]
    p = v[:, :3]
    # Orthogonal tilts keep all three axes visible on rounded patches.
    a = np.array([1, 0.29, -0.033])
    b = np.array([-0.25, 0.41, 0.91])
    if key in ("wood", "plank", "reed"):
        a = np.array([0.82, 0.72, 0.34])
        b = np.array([-0.071, 0.209, 0.745])
    if key == "plank":
        a = np.array([0.06, 1, 0.252])
        b = np.array([0.959, 0.018, 0.516])
    if key in ("loam", "sand", "mat", "sea"):
        a = np.array([1, -0.174, 0.14])
        b = np.array([0.18, 1, 0.63])
    q = np.cross(n, b)
    sign = np.where(q @ a < 0, 1.0, -1.0)
    v[:, 11:14] = unit(sign[:, None] * q)
    v[:, 14] = sign
    v[:, 6:8] = np.stack([p @ a, p @ b], 1) / (
        1.74 if key in ("loam", "brick", "stone", "lime") else 1.019
    )
    return part


def scene():
    return SimpleNamespace(
        parts={},
        joints={},
        motion={},
        lamps=[],
        stands=[],
        seats=[],
        views=[],
        seconds=0.0,
    )


def add(s, key, f, texture=True, gain=0.66):
    assert key not in s.parts
    p = f.part(key)
    if texture:
        f.mat.color, f.mat.bump = grain(f.label)
        f.mat.gain = gain
        uv(p, f.label)
    s.parts[key] = p
    return p


def grid(f, p, c, reverse=False):
    b = strip(*p.shape[:2], False)
    f.add(p, b[:, ::-1] if reverse else b, c)


# Rounded solids batched into one vertex array per material.
def blocks(f, items):
    if not items:
        return
    pos, size, color, bend, rot = zip(*items)
    pos = A(pos)[:, None, :]
    size = A(size)[:, None, :] * 0.5
    rot = A(rot)
    n = len(rot)
    b = np.minimum(A(bend)[:, None, None], size.min(2, keepdims=True) * 0.94)
    c = A(color)[:, None, :]
    t = np.arange(16).reshape(4, 4)
    ii = t[:3, :3].flatten()
    ff = np.vstack(
        [np.stack([ii, ii + 1, ii + 5], 1), np.stack([ii, ii + 5, ii + 4], 1)]
    )
    ids = (ff[None] + np.arange(n)[:, None, None] * 16).reshape(-1, 3)
    for dim in range(3):
        for sign in (-1, 1):
            order = [dim, (dim + 1) % 3, (dim + 2) % 3]
            ring = np.zeros((n, 16, 3))
            ring[:, :, order[0]] = sign * size[:, :, order[0]]
            for j in (1, 2):
                h = size[:, :, order[j]]
                ring[:, :, order[j]] = np.concatenate(
                    [-h, b[:, :, 0] - h, h - b[:, :, 0], h], 1
                )[:, (t % 4 if j == 1 else t // 4).flatten()]
            core = np.clip(ring, -size + b, size - b)
            normal = unit(ring - core)

            def apply(x):
                return np.einsum("nji,nki->nkj", rot, x)

            f.add(
                pos + apply(core + normal * b),
                ids if sign > 0 else ids[:, ::-1],
                np.broadcast_to(c, ring.shape),
                apply(normal),
            )


def box(q, p, d, c, r=0.017, angle=0):
    q.append((p, d, c, r, yaw(angle) if np.ndim(angle) == 0 else angle))


def wall(s, key, q, kind="stone", rough=0.85):
    f = Form(kind, rough)
    blocks(f, q)
    return add(s, key, f)


def path(f, points, r, c, n=8):
    p = A(points)
    d = unit(np.gradient(p, axis=0))
    axes = np.eye(3)
    start = axes[np.argmin(np.max(abs(d), axis=0))]
    u = unit(np.cross(d, start))
    v = np.cross(d, u)
    t = np.arange(n) * tau / n
    f.rings(
        p[:, None, :]
        + (
            np.cos(t)[None, :, None] * u[:, None]
            + np.sin(t)[None, :, None] * v[:, None]
        )
        * np.broadcast_to(r, (len(p),))[:, None, None],
        c,
    )


def jar(f, p, h, tint):
    a = np.arange(32) * tau / 32
    z, r = A(
        [
            [0, 0.125],
            [0.02, 0.145],
            [0.073, 0.146],
            [0.145, 0.19],
            [0.38, 0.287],
            [0.592, 0.323],
            [0.713, 0.288],
            [0.785, 0.202],
            [0.836, 0.128],
            [0.933, 0.131],
            [0.943, 0.166],
            [0.985, 0.172],
            [1, 0.164],
            [1, 0.113],
            [0.973, 0.103],
            [0.846, 0.098],
            [0.746, 0.192],
            [0.67, 0.266],
            [0.529, 0.281],
            [0.31, 0.16],
            [0.2, 0.099],
        ]
    ).T
    v = np.stack(
        np.broadcast_arrays(r[:, None] * np.cos(a), r[:, None] * np.sin(a), z[:, None]),
        2,
    )
    f.rings(v * h + p, tint)
    for j in (-1, 1):
        b = np.linspace(0, np.pi, 13)
        path(
            f,
            A(p)
            + np.stack(
                [
                    j * (0.168 + 0.089 * np.sin(b) - 0.067 * np.cos(b)),
                    0 * b,
                    0.809 + 0.104 * np.cos(b),
                ],
                1,
            )
            * h,
            0.031 * h,
            tint,
            9,
        )


def bundle(f, p, h, c, seed):
    a = np.arange(27) * tau / 27
    z, r = A(
        [
            (0, 0.22),
            (0.032, 0.348),
            (0.18, 0.407),
            (0.41, 0.423),
            (0.695, 0.333),
            (0.86, 0.155),
            (0.903, 0.076),
            (0.98, 0.156),
            (1, 0.14),
        ]
    ).T
    t = 0.077 * np.sin(a * 9 + seed) + 0.04 * np.sin(5 * a + z[:, None] * 4)
    r = r[:, None] * (1 + t)
    f.rings(
        np.stack(
            np.broadcast_arrays(r * np.cos(a), r * 0.823 * np.sin(a), z[:, None]), 2
        )
        * h
        + p,
        c,
    )


def coil(f, p, r, loops=6):
    t = np.linspace(0, tau * loops, loops * 43)
    rr = r * (0.618 + 0.373 * t / t[-1])
    path(
        f,
        A(p)
        + np.stack(
            [
                rr * np.cos(t),
                rr * np.sin(t),
                0.019 + 0.003 * np.sin(t * 3) + 0.016 * t / t[-1],
            ],
            1,
        ),
        0.018,
        flax,
        8,
    )


def shot(s, eye, look, lens, light, sun, hour, says):
    s.views.append(
        dict(eye=eye, look=look, lens=lens, light=light, sun=sun, hour=hour, says=says)
    )


def aim(s, index):
    s.row = s.views[index]
    s.eye = A(s.row["eye"], float)
    s.look = A(s.row["look"], float)
    return s
