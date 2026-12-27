"""Optional flat GLB export. Preserve independent source nodes and each new instance."""

import json
import math
import struct

import numpy as np
from scipy.spatial.transform import Rotation

from parts import UP, unit


def export(scene, target):
    buf = bytearray()
    doc = {
        "asset": {"version": "2.0", "generator": "Scene assembly"},
        "scene": 0,
        "scenes": [{"nodes": []}],
        "nodes": [],
        "meshes": [],
        "bufferViews": [],
        "accessors": [],
        "materials": [],
        "textures": [],
        "images": [],
    }

    def add(section, val):
        a = doc[section]
        a.append(val)
        return len(a) - 1

    def pad():
        buf.extend(bytes(-len(buf) % 4))

    def block(raw):
        pad()
        view = add(
            "bufferViews", {"buffer": 0, "byteOffset": len(buf), "byteLength": len(raw)}
        )
        buf.extend(raw)
        return view

    def data(array, *, points=False):
        idx = array.ndim == 1
        elem = {
            "bufferView": block(
                array.astype("<u4" if idx else "<f4", copy=False).tobytes()
            ),
            "componentType": 5125 if idx else 5126,
            "count": len(array),
            "type": "SCALAR" if idx else "VEC" + str(array.shape[1]),
        }
        if points:
            elem.update(min=array.min(0).tolist(), max=array.max(0).tolist())
        return add("accessors", elem)

    def node(**fields):
        n = add("nodes", fields)
        doc["scenes"][0]["nodes"].append(n)

    maps = {}

    def tex(raw):
        if raw not in maps:
            i = add(
                "images",
                {
                    "bufferView": block(raw),
                    "mimeType": "image/png"
                    if raw.startswith(b"\x89PNG")
                    else "image/jpeg",
                },
            )
            maps[raw] = add("textures", {"source": i})
        return maps[raw]

    for label, part in scene.parts.items():
        indices = {}

        def material(j, indices=indices, part=part, label=label):
            if j not in indices:
                mat = part.surfaces[j]
                pbr = {"metallicFactor": mat.metal, "roughnessFactor": mat.rough}
                spec = {
                    "name": label + "/" + mat.label,
                    "doubleSided": True,
                    "pbrMetallicRoughness": pbr,
                }
                if mat.color:
                    pbr["baseColorTexture"] = {"index": tex(mat.color)}
                if mat.bump:
                    spec["normalTexture"] = {"index": tex(mat.bump), "scale": mat.gain}
                if mat.glow:
                    spec["emissiveFactor"] = [min(1.0, mat.glow)] * 3
                indices[j] = add("materials", spec)
            return indices[j]

        first = len(doc["nodes"])
        for name, (start, end) in part.nodes.items():
            batch = part.f[start:end]
            runs = []
            for k in np.unique(batch[:, 3]):
                ids, inv = np.unique(
                    batch[batch[:, 3] == k, :3].ravel(), return_inverse=True
                )
                v = part.v[ids]
                p = (v[:, :3] @ UP).astype("f")
                normal = unit(v[:, 3:6] @ UP)
                if np.any(np.linalg.norm(normal, axis=1) < 0.9):
                    bad = np.linalg.norm(normal, axis=1) < 0.9
                    tris = inv.reshape(-1, 3)
                    q = p[tris]
                    face = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
                    accum = np.zeros_like(normal)
                    for i in range(3):
                        np.add.at(accum, tris[:, i], face)
                    normal[bad] = unit(accum[bad])
                    normal[np.linalg.norm(normal, axis=1) < 0.9] = [0, 1, 0]
                attrs = {
                    "POSITION": data(p, points=True),
                    "NORMAL": data(normal),
                    "COLOR_0": data(v[:, 8:11].clip(0, 1)),
                }
                mat = part.surfaces[k]
                if mat.color or mat.bump:
                    attrs["TEXCOORD_0"] = data(v[:, 6:8])
                if mat.bump:
                    t = v[:, 11:14] @ UP
                    t = t - normal * np.sum(normal * t, axis=1)[:, None]
                    bad = np.linalg.norm(t, axis=1) < 0.01
                    if bad.any():
                        tri = inv.reshape(-1, 3)
                        q = p[tri]
                        s = v[tri, 6:8]
                        u = s[:, 1] - s[:, 0]
                        w = s[:, 2] - s[:, 0]
                        tangent = (
                            (q[:, 1] - q[:, 0]) * w[:, 1:2]
                            - (q[:, 2] - q[:, 0]) * u[:, 1:2]
                        ) * np.sign(u[:, 0] * w[:, 1] - w[:, 0] * u[:, 1])[:, None]
                        alt = np.zeros_like(t)
                        for i in range(3):
                            np.add.at(alt, tri[:, i], tangent)
                        t[bad] = (alt - normal * np.sum(normal * alt, axis=1)[:, None])[
                            bad
                        ]
                        fail = np.linalg.norm(t, axis=1) < 1.0e-10
                        t[fail] = np.cross(
                            normal[fail],
                            np.eye(3)[np.argmin(abs(normal[fail]), axis=1)],
                        )
                    attrs["TANGENT"] = data(
                        np.column_stack([unit(t), np.where(v[:, 14] < 0, -1.0, 1.0)])
                    )
                runs.append(
                    {"attributes": attrs, "indices": data(inv), "material": material(k)}
                )
            node(name=label + "/" + name, mesh=add("meshes", {"primitives": runs}))
        if label in scene.motion:
            assert len(doc["nodes"]) == first + 1
            time, translation, rotation, scale = scene.motion[label]
            if "animations" not in doc:
                doc["animations"] = [
                    {"name": "Five seconds", "samplers": [], "channels": []}
                ]
            clip = doc["animations"][0]

            def keys(a):
                a = np.asarray(a, dtype="<f")
                return add(
                    "accessors",
                    {
                        "bufferView": block(a.tobytes()),
                        "componentType": 5126,
                        "count": len(a),
                        "type": "SCALAR" if a.ndim == 1 else "VEC" + str(a.shape[1]),
                        "min": np.atleast_1d(a.min(0)).tolist(),
                        "max": np.atleast_1d(a.max(0)).tolist(),
                    },
                )

            ti = keys(time)
            for key, values in [
                ("translation", translation @ UP),
                ("rotation", Rotation.from_matrix(UP.T @ rotation @ UP).as_quat()),
                ("scale", scale[:, [0, 2, 1]]),
            ]:
                k = len(clip["samplers"])
                clip["samplers"].append({"input": ti, "output": keys(values)})
                clip["channels"].append(
                    {"sampler": k, "target": {"node": first, "path": key}}
                )
                doc["nodes"][first][key] = values[0].tolist()
    for name, p in scene.joints.items():
        root = name.split("_")[0]
        hand = name.startswith(root + "_right_") and name.split("_")[-1].startswith(
            ("hand", "index", "middle", "ring", "pinky", "elbow")
        )
        parent = root + "_gesture"
        if hand and parent in scene.motion:
            nd = next(n for n in doc["nodes"] if n["name"].startswith(parent + "/"))
            nd.setdefault("children", []).append(
                add("nodes", {"name": name, "translation": (p @ UP).tolist()})
            )
        else:
            node(name=name, translation=(p @ UP).tolist())
    z = unit(scene.eye - scene.look)
    x = unit(np.cross([0, 0, 1], z))
    rot = UP.T @ np.stack([x, np.cross(z, x), z], axis=1)
    doc["cameras"] = [
        {
            "type": "perspective",
            "perspective": {
                "aspectRatio": 16 / 9,
                "yfov": 2 * math.atan(10.125 / float(scene.row["lens"])),
                "znear": 0.015,
            },
        }
    ]
    node(
        name="Shot",
        translation=(scene.eye @ UP).tolist(),
        rotation=Rotation.from_matrix(rot).as_quat().tolist(),
        camera=0,
    )
    doc["scenes"][0]["extras"] = {
        "lamps_z_up": scene.lamps,
        "sun_z_up": scene.row["sun"],
        "preset": scene.row["light"],
    }
    if not maps:
        del doc["textures"], doc["images"]
    pad()
    doc["buffers"] = [{"byteLength": len(buf)}]
    meta = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode()
    meta += b" " * (-len(meta) % 4)
    with target.open("wb") as out:
        out.write(
            struct.pack(
                "<4sIII4s", b"glTF", 2, len(meta) + len(buf) + 28, len(meta), b"JSON"
            )
        )
        out.write(meta)
        out.write(struct.pack("<I4s", len(buf), b"BIN\0"))
        out.write(buf)
