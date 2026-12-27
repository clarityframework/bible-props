"""All modelling in metres. +Y faces into the set. Groups are actual GLB nodes."""

from pathlib import Path
import numpy as np, json, struct, math
from numpy import array as V, cos, sin, pi
from collections import defaultdict
from functools import lru_cache
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[1]
L = [
    "stone",
    "wood",
    "paint",
    "wool",
    "skin",
    "curls",
    "pottery",
    "bronze",
    "flame",
    "water",
    "marble",
    "earth",
    "bread",
    "papyrus",
]
X, Y, Z = np.eye(3)


def T(a):
    return V([[cos(a), sin(a), 0], [-sin(a), cos(a), 0], [0, 0, 1]])


def unit(p):
    return p / np.maximum(np.linalg.norm(p, axis=-1, keepdims=True), 1.0e-11)


def basis(p, side=X):
    z = unit(p)
    if abs(z @ side) > 0.98:
        side = Y if abs(z @ Y) < 0.95 else Z
    y = unit(np.cross(z, side))
    return V([np.cross(y, z), y, z])


def gl(p):
    return np.asarray(p)[..., [0, 2, 1]] * [1, 1, -1]


def camera(p, q):
    d = unit(V(q) - p)
    x = unit(np.cross(d, Z))
    return V([x, np.cross(x, d), -d])


def quat(m):
    return Rotation.from_matrix(m.T).as_quat().tolist()


def rgb(s):
    if isinstance(s, str):
        return V(list(bytes.fromhex(s))) / 255
    return np.asarray(s)


def rot(t):
    # Double knock, then ease away. Positive angle draws the hand back.
    return (
        0.26
        - 0.26 * sum(math.exp(-(((t - b) / 0.185) ** 2)) for b in (0.875, 1.625))
        + 0.27 * np.clip((t - 1.95) / 0.97, 0, 1) ** 2 * (3 - 2 * np.clip((t - 1.95) / 0.97, 0, 1))
    )


def spin(t):
    a = rot(t)
    return V([[1, 0, 0], [0, cos(a), sin(a)], [0, -sin(a), cos(a)]])


def daylight(t):
    u = np.clip(t / 5, 0, 1)
    return unit(V([0.84, 0.53 - u * 0.15, 0.325 + 0.268 * u]))


@lru_cache(None)
def rings(n, m):
    j = np.arange(n * m).reshape(m, n)
    a = j[:-1].flatten()
    b = np.roll(j, -1, axis=1)[:-1].flatten()
    i = j[0]
    k = np.roll(i, -1)
    d = (m - 1) * n
    return np.vstack(
        [
            np.stack((a, b, b + n), 1),
            np.stack((a, b + n, a + n), 1),
            np.stack((np.full(n, m * n), k, i), 1),
            np.stack((np.full(n, m * n + 1), i + d, k + d), 1),
        ]
    )


@lru_cache(None)
def circle(n):
    a = np.arange(n) * (2 * pi / n)
    return np.stack((cos(a), sin(a), a), 1)


def normals(p, f):
    a, b, c = p[f].transpose(1, 0, 2)
    N = np.cross(b - a, c - a)
    q = np.stack([np.bincount(f.ravel(), np.repeat(N[:, i], 3), minlength=len(p)) for i in range(3)], 1)
    q[np.linalg.norm(q, axis=1) < 1e-15] = Z
    return unit(q)


class Set:
    def __init__(s, i, v):
        s.i = i
        s.v = v
        s.r = np.random.default_rng(413 + i)
        s.data = defaultdict(list)
        s.lamps = []
        s.figures = []
        s.stand = []
        s.seat = []
        s.joints = []
        s.pivot = None
        s.dir = V([0.0, 0.0, 0.0])
        s.power = 0
        s.env = V([0.27, 0.26, 0.23])
        s.haze = 0

    def add(s, name, k, c, p, f, N=None):
        if N is None:
            N = normals(p, f)
        s.data[name, k].append((np.c_[p, N, np.broadcast_to(rgb(c), p.shape)].astype("f"), f))

    def tube(s, name, k, c, p):
        m, n = p.shape[:2]
        s.add(name, k, c, np.vstack((p.reshape(-1, 3), p[0].mean(0), p[-1].mean(0))), rings(n, m))

    def turn(s, name, k, c, p, prof, n=20, M=None, fold=0, scale=(1, 1, 1)):
        x, y, a = circle(n).T
        h, r = V(prof).T
        u = h[:, None]
        r = r[:, None]
        if fold:
            r = r * (
                1
                + fold * (0.66 * sin(9 * a + u * 2) + 0.45 * cos(15 * a - u * 3) + 0.6 * sin(6 * a - u * 2))
            )
        w = np.stack(np.broadcast_arrays(x * r, y * r, u), 2) * scale
        s.tube(name, k, c, (w if M is None else w @ M) + p)

    def egg(s, name, k, c, p, r, n=14, M=None):
        a = np.linspace(-1.535, 1.535, n // 2 + 1)
        s.turn(name, k, c, p, list(zip(sin(a), cos(a))), n, M, scale=r)

    def rod(s, name, k, c, a, b, r, d=None, n=10, fold=0):
        a, b = V(a), V(b)
        h = np.linalg.norm(b - a)
        d = d or r
        s.turn(
            name,
            k,
            c,
            a,
            [(0, r * 0.87), (0.07 * h, r), (0.91 * h, d), (h, 0.91 * d)],
            n,
            basis(b - a),
            fold,
        )

    def block(s, name, k, c, p, sz, e=0.006, M=None):
        a, b, h = V(sz) / 2
        e = min(a * 0.48, b * 0.48, h * 0.47, e)
        xy = V(
            [
                [a - e, b],
                [-a + e, b],
                [-a, b - e],
                [-a, -b + e],
                [-a + e, -b],
                [a - e, -b],
                [a, -b + e],
                [a, b - e],
            ]
        )
        m = np.sign(xy) * [a - e, b - e] + (xy - np.sign(xy) * [a - e, b - e]) * 0.13
        w = np.vstack([np.c_[q, np.full(8, z)] for q, z in [(m, -h), (xy, -h + e), (xy, h - e), (m, h)]])
        w = np.vstack((w, [0, 0, -h], [0, 0, h]))
        f = rings(8, 4)
        no = np.vstack(
            [unit(np.c_[xy - np.sign(xy) * [a - e, b - e], np.full(8, z)]) for z in [-12 * e, 0, 0, 12 * e]]
            + [-Z, Z]
        )
        if M is not None:
            w = w @ M
            no = no @ M
        s.add(name, k, c, w + p, f, no)

    def beam(s, name, k, c, p, q, w, d):
        p, q = V(p), V(q)
        s.block(name, k, c, (p + q) / 2, [w, d, np.linalg.norm(q - p)], 0.004, basis(q - p))

    def group(s):
        out = []
        for (name, k), chunks in s.data.items():
            off = 0
            tri = []
            for v, f in chunks:
                tri.append(f + off)
                off += len(v)
            out.append((name, k, np.vstack([v for v, f in chunks]), np.vstack(tri).astype("i")))
        return out

    def at(s, groups, t):
        for name, k, w, f in groups:
            if name.startswith("strike_"):
                w = w.copy()
                w[:, :3] = (w[:, :3] - s.pivot) @ spin(t) + s.pivot
                w[:, 3:6] = w[:, 3:6] @ spin(t)
            yield name, k, w, f

    def sun(s, t):
        if s.v >= 4:
            t = 1.13 + 0.774 * t
        return (
            (unit(V([0.84, 0.39 - t * 0.021, 0.541 + t * 0.055])) if s.v >= 2 else daylight(t))
            if s.i == 6
            else s.dir
        )

    def record(s, groups):
        parts = []
        for name, k, w, f in s.at(groups, 0):
            lo = w[:, :3].min(0).astype(float)
            hi = w[:, :3].max(0).astype(float)
            parts.append(
                dict(
                    node=name,
                    material=L[k],
                    position=(lo + hi) / 2,
                    yaw_deg=0,
                    size_m=hi - lo,
                    triangles=len(f),
                )
            )
        return dict(
            unit_m=1,
            up="Z",
            space="assembled, t=0, world-aligned bounds. orientation baked. people face +X at 0 degrees",
            parts=parts,
            people=s.figures,
            view=s.view,
            light=dict(sun=s.sun(0), power=s.power, fill=s.env, haze=s.haze, lamps=s.lamps),
            pivot=s.pivot,
        )


def native(o):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, np.generic):
        return o.item()
    raise ValueError(o)


def write(p, x):
    Path(p).write_text(json.dumps(x, default=native, ensure_ascii=False, indent=2) + "\n")


def glb(s, groups, path, snapshot=None):
    motion = s.i in (1, 6) and snapshot is None
    nodes = []
    roots = []
    meshes = []
    views = []
    acc = []
    buf = bytearray()
    lights = []

    def node(q, parent=None):
        ix = len(nodes)
        nodes.append(q)
        (roots if parent is None else nodes[parent].setdefault("children", [])).append(ix)
        return ix

    def arr(a, bounds=False, norm=False):
        a = np.ascontiguousarray(a)
        while len(buf) % 4:
            buf.append(0)
        j = dict(
            bufferView=len(views),
            componentType={"f": 5126, "B": 5121, "I": 5125}[a.dtype.char],
            count=len(a),
            type={1: "SCALAR", 3: "VEC3", 4: "VEC4"}[1 if a.ndim == 1 else a.shape[1]],
        )
        if bounds:
            j.update(min=a.min(0).reshape(-1).tolist(), max=a.max(0).reshape(-1).tolist())
        if norm:
            j.update(normalized=True)
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes))
        buf.extend(a.tobytes())
        acc.append(j)
        return len(acc) - 1

    t = snapshot or 0
    mats = []
    material = {}
    parent = None
    if motion and s.i == 1:
        parent = node(
            dict(
                name="knock",
                translation=gl(s.pivot),
                rotation=quat(gl(spin(0))[[0, 2, 1]] * V([1, 1, -1])[:, None]),
            )
        )
    for name, k, w, f in groups if motion else s.at(groups, t):
        moving = motion and name.startswith("strike_")
        p = gl(w[:, :3] - (s.pivot if moving else 0))
        if k not in material:
            material[k] = len(mats)
            mat = dict(
                name=L[k],
                pbrMetallicRoughness=dict(
                    metallicFactor=0.62 if k == 7 else 0,
                    roughnessFactor={7: 0.35, 6: 0.42, 9: 0.11, 10: 0.39}.get(k, 0.84),
                ),
            )
            if k == 8:
                mat["emissiveFactor"] = [1.0, 0.52, 0.12]
            mats.append(mat)
        a = dict(
            POSITION=arr(p.astype("f"), True),
            NORMAL=arr(gl(unit(w[:, 3:6])).astype("f")),
            COLOR_0=arr(
                np.c_[np.rint(255 * w[:, 6:9].clip(0.01, 1) ** 2.2), np.full(len(w), 255)].astype("B"),
                norm=True,
            ),
        )
        meshes.append(
            dict(
                name=name,
                primitives=[dict(attributes=a, indices=arr(f.flatten().astype("I")), material=material[k])],
            )
        )
        node(dict(name=name, mesh=len(meshes) - 1), parent if moving else None)
    if motion:
        for name, p, m in s.joints:
            node(dict(name=name, translation=gl(p - (s.pivot if m else 0))), parent if m else None)
    eye, look, lens = s.view
    node(dict(name="frame", camera=0, translation=gl(eye), rotation=quat(gl(camera(eye, look)))))

    def lamp(kind, c, strength, p, rot=None):
        j = dict(
            name=kind + str(len(lights)),
            translation=gl(p),
            extensions=dict(KHR_lights_punctual=dict(light=len(lights))),
        )
        if rot is not None:
            j["rotation"] = rot
        lights.append(dict(type=kind, intensity=strength, color=c))
        return node(j)

    for p, c, w in s.lamps:
        lamp("point", c, w * 17, p)

    def sun(t):
        return quat(gl(camera(V([0.0, 0.0, 0.0]), -s.sun(t))))

    if s.power:
        sun_id = lamp("directional", [1, 0.77, 0.51], s.power * 3, [0, 0, 9], sun(t))
    j = dict(
        asset=dict(version="2.0", generator="Atrium"),
        nodes=nodes,
        meshes=meshes,
        materials=mats,
        bufferViews=views,
        accessors=acc,
        scene=0,
        scenes=[dict(nodes=roots)],
        cameras=[
            dict(
                type="perspective",
                perspective=dict(
                    yfov=2 * np.arctan(10.125 / lens), aspectRatio=16 / 9, znear=0.025, zfar=150.0
                ),
            )
        ],
    )
    if lights:
        j.update(
            extensionsUsed=["KHR_lights_punctual"], extensions=dict(KHR_lights_punctual=dict(lights=lights))
        )
    if motion:
        times = np.arange(121, dtype="f") / 24
        qs = V([sun(t) if s.i == 6 else [sin(rot(t) / 2), 0.0, 0.0, cos(rot(t) / 2)] for t in times], "f")
        j.update(
            animations=[
                dict(
                    name="five",
                    samplers=[dict(input=arr(times, True), output=arr(qs))],
                    channels=[
                        dict(sampler=0, target=dict(node=parent if s.i == 1 else sun_id, path="rotation"))
                    ],
                )
            ]
        )
    while len(buf) % 4:
        buf.append(0)
    j["buffers"] = [dict(byteLength=len(buf))]
    js = json.dumps(j, default=native, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    raw = (
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(js) + len(buf), len(js), b"JSON")
        + js
        + struct.pack("<I4s", len(buf), b"BIN\0")
        + buf
    )
    assert len(raw) < 30000000
    Path(path).write_bytes(raw)
