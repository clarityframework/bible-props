"""Small metre-scale mesh builder. +Z is up here, +Y in the packed glTF."""

import json
import struct
from collections import defaultdict
from functools import lru_cache
from math import cos, pi, sin

import numpy as np

from materials import MATS, ROOT

rng = np.random.default_rng(747211)
R = rng.uniform
V = np.asarray
parts = defaultdict(lambda: defaultdict(list))


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1.0e-12)


def spin(a):
    return V([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1.0]])


def frame(d):
    z = unit(V(d))
    x = unit(np.cross([0, 0, 1] if abs(z[2]) < 0.98 else [0, 1, 0], z))
    return V([x, np.cross(z, x), z]).T


def add(part, mat, p, f, uv, col=1.0, n=None, rot=0, pos=0):
    p = V(p, dtype="f").reshape(-1, 3)
    f = V(f, dtype=np.int32).reshape(-1, 3)
    if n is None:
        e = p[f]
        a = unit(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]))
        n = np.zeros_like(p)
        for j in range(3):
            np.add.at(n, f[:, j], a)
        n = unit(n)
    else:
        n = np.broadcast_to(n, p.shape)
    if not np.isscalar(rot) or rot:
        m = spin(rot) if np.isscalar(rot) else rot
        p = p @ m.T
        n = n @ m.T
    # offset stone by stone to avoid repeating veins
    uv = V(uv).reshape(-1, 2)
    if mat != "Jacquard":
        uv = uv / [MATS[mat][1], -MATS[mat][1]] + R(0, 1, 2)
    parts[part][mat].append(
        (
            np.float32(p + pos),
            np.float32(n),
            np.float32(uv),
            np.broadcast_to(np.float32(col), p.shape),
            f,
        )
    )


@lru_cache(None)
def grid(h, w):
    i = np.arange(w * (h - 1)).reshape(h - 1, w)[:, :-1].ravel()
    return np.stack((i, i + 1, i + w + 1, i, i + w + 1, i + w), axis=1).reshape(-1, 3)


def lathe(
    part, mat, pos, profile, col=1.0, k=24, rot=0, rough=0, flute=0, stretch=(1, 1)
):
    profile = V(profile)
    a = np.linspace(0, 2 * pi, k + 1)
    r = profile[:, 0, None] * (1 + flute * np.cos(a * 14))
    if rough:
        r = r * (1 + R(-rough, rough, r.shape))
        r[:, -1] = r[:, 0]
    p = np.stack(
        (
            r * np.cos(a) * stretch[0],
            r * np.sin(a) * stretch[1],
            np.broadcast_to(profile[:, 1, None], r.shape),
        ),
        2,
    )
    h = np.r_[0, np.cumsum(np.linalg.norm(np.diff(profile, axis=0), axis=1))]
    ds = np.roll(p, -1, axis=1) - np.roll(p, 1, axis=1)
    ds[:, 0] = ds[:, -1] = p[:, 1] - p[:, -2]
    n = unit(np.cross(ds, np.gradient(p, axis=0)))
    uv = np.stack(np.meshgrid(a * profile[:, 0].max(), h), 2)
    if mat in ("Timber", "Reed"):
        uv = uv[:, :, [1, 0]]
    add(part, mat, p, grid(len(h), k + 1), uv, col, n.reshape(-1, 3), rot, pos)


def pole(part, mat, a, b, r, col=1, k=9, r2=None):
    a, b = V(a), V(b)
    l = np.linalg.norm(b - a)
    r2 = r if r2 is None else r2
    lathe(
        part,
        mat,
        a,
        [(r * 0.01, 0), (r, 0), (r2, l), (r2 * 0.01, l)],
        col,
        k,
        frame(b - a),
    )


def tube(part, mat, path, r, col=1, k=5):
    path = V(path)
    tangent = unit(np.gradient(path, axis=0))
    x = frame(tangent[0])[:, 0]
    # Parallel transport, including on upright handles and winding cord.
    u = []
    for t in tangent:
        x = unit(x - t * np.dot(t, x))
        u.append(x)
    a = np.linspace(0, 2 * pi, k + 1)
    n = (
        V(u)[:, None, :] * np.cos(a)[None, :, None]
        + np.cross(tangent, u)[:, None, :] * np.sin(a)[None, :, None]
    )
    p = path[:, None, :] + r * n
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    uv = np.stack(np.meshgrid(a * r, s), 2)
    add(part, mat, p, grid(len(s), k + 1), uv, col, n.reshape(-1, 3))


def block(
    part, mat, pos, size, col=1.0, rot=0, b=0.012, wear=0.25, detail=0, filter_fn=None
):
    # Four chipped courses per block. The top and bottom have independent UVs.
    w, d, h = V(size) * 0.5
    b = min(b, w * 0.38, d * 0.38, h * 0.55)
    sx, sy = detail, min(detail, round(detail * d / w)) if d < w else detail
    poly = []
    for j, (a, c, steps) in enumerate(
        [(-w, -d, sx), (w, -d, sy), (w, d, sx), (-w, d, sy)]
    ):
        m, l = ((w * 2, 0), (0, d * 2), (-w * 2, 0), (0, -d * 2))[j]
        uvb = b / (abs(m) + abs(l))
        start, stop = uvb * R(1, 1 + wear), 1 - uvb * R(1, 1 + wear)
        for t in np.linspace(start, stop, steps + 2):
            poly.append([a + m * t, c + l * t])
    poly = V(poly)
    k = len(poly)
    z = b * R(1 - 0.42 * wear, 1 + 0.63 * wear, (2, k))
    scale = R(0.6, 1.55, (2, k)) * wear + 1 - wear
    rings = np.tile(poly, (4, 1, 1))
    for i, j in [(0, 0), (3, 1)]:
        rings[i] *= 1 - (scale[j, :, None] * b * 0.85) / [w, d]
    rings += R(-0.41, 0.41, rings.shape) * b * wear
    p = np.concatenate(
        (
            rings,
            np.stack([-np.full(k, h), z[0] - h, h - z[1], np.full(k, h)])[:, :, None],
        ),
        2,
    )
    p[:, :, 2] += R(-0.29, 0.29, (4, k)) * wear * b
    if filter_fn:
        filter_fn(p)
    sides = np.concatenate([p, p[:, :1]], 1)
    # A small amount of edge wrap on the normals keeps the sunlit arrises narrow.
    ring_dir = unit(np.roll(poly, -1, axis=0) - poly)
    xy = unit(ring_dir + np.roll(ring_dir, 1, axis=0))[:, [1, 0]] * [1, -1]
    n = np.zeros((4, k + 1, 3))
    n[:, :k, :2] = xy
    n[:, :k, 2] = np.array([-0.99, -0.08, 0.08, 0.99])[:, None]
    n[:, -1] = n[:, 0]
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sides[1], axis=0), axis=1))]
    uv = np.stack(np.broadcast_arrays(t, sides[:, :, 2]), axis=2)
    if mat in ("Timber", "Reed") and h > max(w, d):
        uv = uv[:, :, [1, 0]]
    tint = np.broadcast_to(col, 3) * R(1 - 0.18 * wear, 1 + 0.06 * wear, (4, k + 1, 1))
    if mat in ("Lime", "Paving"):
        tint *= np.array([0.54, 0.83, 0.97, 0.82])[:, None, None]
    tint[:, -1] = tint[:, 0]
    add(
        part,
        mat,
        sides,
        grid(4, k + 1),
        uv,
        tint.reshape(-1, 3),
        unit(n).reshape(-1, 3),
        rot,
        pos,
    )
    for i, sign in [(0, -1), (3, 1)]:
        cap = p[i]
        if i == 3 and filter_fn:
            # Span the tread in parallel strips to preserve the worn hollow.
            m = sx + 2
            back = 2 * m + sy + 1
            faces = []
            for j in range(m - 1):
                faces.extend([(j, j + 1, back - j - 1), (j, back - j - 1, back - j)])
            for start, stop in [(m - 1, m + sy + 2), (back, k)]:
                faces.extend((start, q, (q + 1) % k) for q in range(start + 1, stop))
            norm = np.tile([0.0, 0.0, 1.0], (k, 1))
            norm[:, 0] = (
                -0.119 * cap[:, 0] * np.exp(-(((cap[:, 0] + 0.08) / 0.452) ** 2))
            )
            tint = np.broadcast_to(col, (k, 3)) * R(0.79, 1, (k, 1))
            add(part, mat, cap, faces, cap[:, :2], tint, unit(norm), rot, pos)
            continue
        pts = np.vstack([cap, cap.mean(axis=0)])
        faces = np.array([[k, j, (j + 1) % k] for j in range(k)])[:, ::sign]
        norm = np.tile([0.0, 0.0, sign], (k + 1, 1))
        norm[:k, :2] = xy * (0.08 if mat in ("Lime", "Paving") else 0.025)
        tint = V(col) * np.ones((k + 1, 1))
        if mat in ("Paving", "Lime"):
            tint[:k] *= R(0.57, 0.91, (k, 1)) if wear > 0.52 else 0.93
        add(part, mat, pts, faces, pts[:, :2], tint, unit(norm), rot, pos)


def gltf(v):
    return v[:, [0, 2, 1]] * np.float32([1, 1, -1])


def tangents(p, n, uv, f):
    p0, p1, p2 = p[f].transpose(1, 0, 2)
    a, b, c = uv[f].transpose(1, 0, 2)
    u, v = b - a, c - a
    s = np.where(u[:, 0] * v[:, 1] > u[:, 1] * v[:, 0], 1.0, -1.0)[:, None]
    t = unit(((p1 - p0) * v[:, 1, None] - (p2 - p0) * u[:, 1, None]) * s)
    b = unit(((p2 - p0) * u[:, 0, None] - (p1 - p0) * v[:, 0, None]) * s)
    ts, bs = np.zeros_like(p), np.zeros_like(p)
    for j in range(3):
        np.add.at(ts, f[:, j], t)
        np.add.at(bs, f[:, j], b)
    t = unit(ts - (ts * n).sum(1, keepdims=True) * n)
    bad = np.linalg.norm(t, axis=1) < 0.99
    if bad.any():
        t[bad] = unit(np.cross(n[bad], np.eye(3)[np.argmin(abs(n[bad]), axis=1)]))
    w = np.where((np.cross(n, t) * bs).sum(1) < 0, -1.0, 1.0)
    return np.float32(np.c_[t, w])


def collect(items):
    verts, ns, uv, colors, indices = zip(*items)
    offsets = np.cumsum([0] + [len(p) for p in verts])
    return (
        *[np.concatenate(x) for x in (verts, ns, uv, colors)],
        np.concatenate([f + i for f, i in zip(indices, offsets)]),
    )


pivots = {}
markers = {}
from motion import keyframes, lean


def save(path, lights, freeze=None):
    binfile = bytearray()
    doc = dict(
        asset=dict(version="2.0", generator="Limestone and linen"),
        scene=0,
        scenes=[dict(nodes=[])],
        meshes=[],
        nodes=[],
        materials=[],
        accessors=[],
        bufferViews=[],
        textures=[],
        images=[],
        extensionsUsed=[],
    )

    def put(k, v):
        doc[k].append(v)
        return len(doc[k]) - 1

    def blob(data, target=None):
        b = dict(buffer=0, byteOffset=len(binfile), byteLength=len(data))
        if target:
            b["target"] = target
        binfile.extend(data)
        binfile.extend(b"\0" * (-len(binfile) % 4))
        return put("bufferViews", b)

    def accessor(x, pos=False, anim=False):
        t = {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4"}[x.shape[1]]
        a = dict(
            bufferView=blob(
                x.tobytes(), None if anim else (34963 if t == "SCALAR" else 34962)
            ),
            componentType={"f": 5126, "H": 5123, "I": 5125, "B": 5121}[x.dtype.char],
            count=len(x),
            type=t,
        )
        if x.dtype.char == "B":
            a["normalized"] = True
        if pos:
            a.update(min=x.min(0).tolist(), max=x.max(0).tolist())
        return put("accessors", a)

    @lru_cache(None)
    def texture(name):
        data = (ROOT / "maps" / (name + ".jpg")).read_bytes()
        img = put(
            "images", dict(name=name, mimeType="image/jpeg", bufferView=blob(data))
        )
        return put("textures", dict(source=img))

    @lru_cache(None)
    def mat(name):
        base, _, rough, metal = MATS[name]
        m = dict(
            name=name,
            pbrMetallicRoughness=dict(metallicFactor=metal, roughnessFactor=rough),
            doubleSided=True,
        )
        if base:
            m["pbrMetallicRoughness"]["baseColorTexture"] = dict(
                index=texture(base + "_color")
            )
            m["normalTexture"] = dict(index=texture(base + "_normal"))
        if name in ("Ember", "WickLight"):
            if not doc["extensionsUsed"]:
                doc["extensionsUsed"].append("KHR_materials_emissive_strength")
            m.update(
                emissiveFactor=[1, 0.32, 0.055],
                extensions={
                    "KHR_materials_emissive_strength": dict(
                        emissiveStrength=2.7 if base else 12
                    )
                },
            )
            if base:
                m.update(emissiveTexture=dict(index=texture("carbon_glow")))
        return put("materials", m)

    nv = nf = 0
    for name, mats in parts.items():
        primitives = []
        for key, data in mats.items():
            p, n, uv, rgb, f = collect(data)
            if name in pivots:
                p = p - np.float32(pivots[name][0])
            p, n = gltf(p), unit(gltf(n))
            nv += len(p)
            nf += len(f)
            assert np.min(np.linalg.norm(n, axis=1)) > 0.99, (name, key)
            a = dict(
                POSITION=accessor(p, True),
                NORMAL=accessor(n),
                COLOR_0=accessor(
                    np.uint8(np.clip(np.c_[rgb, np.ones(len(rgb))] * 255 + 0.5, 0, 255))
                ),
            )
            if MATS[key][0]:
                a.update(
                    TEXCOORD_0=accessor(uv), TANGENT=accessor(tangents(p, n, uv, f))
                )
            idx = accessor(f.reshape(-1, 1).astype("H" if len(p) < 65535 else "I"))
            primitives.append(dict(attributes=a, material=mat(key), indices=idx))
        mesh = put("meshes", dict(name=name, primitives=primitives))
        node = dict(name=name, mesh=mesh)
        if name in pivots:
            (x, y, z), a, sign = pivots[name]
            a = lean(name, 0 if freeze is None else freeze)
            node.update(
                translation=[x, z, -y],
                rotation=[sin(a / 2), 0, 0, cos(a / 2)],
            )
        doc["scenes"][0]["nodes"].append(put("nodes", node))
    for name, (x, y, z) in markers.items():
        doc["scenes"][0]["nodes"].append(
            put("nodes", dict(name=name, translation=[x, z, -y]))
        )
    if pivots and freeze is None:
        channels = []
        samplers = []
        time = accessor(np.float32(np.arange(121) / 24).reshape(-1, 1), True, True)
        for i, movable in enumerate(doc["nodes"]):
            if movable["name"] in pivots:
                q = accessor(keyframes(movable["name"]), False, True)
                channels.append(
                    dict(sampler=len(samplers), target=dict(node=i, path="rotation"))
                )
                samplers.append(dict(input=time, output=q, interpolation="LINEAR"))
        doc["animations"] = [dict(name="Breeze", channels=channels, samplers=samplers)]
    if lights:
        doc["extensionsUsed"].append("KHR_lights_punctual")
        ls = []
        doc["extensions"] = {"KHR_lights_punctual": dict(lights=ls)}
        for i, l in enumerate(lights):
            x, y, z = l["xyz"]
            ls.append(
                dict(
                    name=l["part"],
                    type="point",
                    color=[1, 0.46, 0.16],
                    intensity=2 * l["power"],
                    range=12,
                )
            )
            node = dict(
                name="Point_%03d" % i,
                translation=[x, z, -y],
                extensions={"KHR_lights_punctual": dict(light=i)},
            )
            doc["scenes"][0]["nodes"].append(put("nodes", node))
    if not doc["extensionsUsed"]:
        del doc["extensionsUsed"]
    for name in ("images", "textures"):
        if not doc[name]:
            del doc[name]
    doc["buffers"] = [dict(byteLength=len(binfile))]
    raw = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode()
    raw += b" " * (-len(raw) % 4)
    length = 28 + len(raw) + len(binfile)
    path.write_bytes(
        struct.pack("<4sIII4s", b"glTF", 2, length, len(raw), b"JSON")
        + raw
        + struct.pack("<I4s", len(binfile), b"BIN\0")
        + binfile
    )
    print(
        path.name, len(parts), "nodes", nv, "vertices", nf, "triangles", length, "bytes"
    )
