"""Small metre-scale mesh builder. +Z is up here, +Y in the packed glTF."""

import json
import struct
from collections import defaultdict
from functools import lru_cache
from math import cos, sin

import numpy as np

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATS = {}
IMAGES = {}

rng = np.random.default_rng(747211)
R = rng.uniform
V = np.asarray
parts = defaultdict(lambda: defaultdict(list))


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1.0e-12)


def spin(a):
    return V([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1.0]])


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


def save(path, lights, freeze=None):
    binfile = bytearray()
    doc = dict(
        asset=dict(version="2.0", generator="Cistern and stores"),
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
        mime, data = IMAGES[name]
        img = put("images", dict(name=name, mimeType=mime, bufferView=blob(data)))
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
            (x, y, z), track = pivots[name]
            node.update(
                translation=[x, z, -y],
                rotation=track[0 if freeze is None else freeze].tolist(),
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
                q = accessor(pivots[movable["name"]][1], False, True)
                channels.append(
                    dict(sampler=len(samplers), target=dict(node=i, path="rotation"))
                )
                samplers.append(dict(input=time, output=q, interpolation="LINEAR"))
        doc["animations"] = [
            dict(name="Head inclination", channels=channels, samplers=samplers)
        ]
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
