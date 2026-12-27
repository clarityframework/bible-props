"""Read local plant assets, keeping the source faces, normals, placement and vertex colour."""

import json
import struct
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "models"
RIVER = ["west", "fig", "plane", "east"]
BASIS = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], "f")
NAMES = [
    "Bark",
    "Leaf",
    "Olive",
    "Fruit",
    "Scale",
    "Grass",
    "Bloom",
    "Fibre",
    "Stone",
    "Soil",
    "Water",
    "Serpent",
    "Impression",
    "Thorn",
    "Litter",
]


def layers(path):
    b = path.read_bytes()
    n = struct.unpack_from("<I", b, 12)[0]
    g = json.loads(b[20 : 20 + n])
    data = memoryview(b)[28 + n :]

    def arr(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        t = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        w = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        p = np.frombuffer(
            data, t, a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)
        ).reshape(-1, w)
        return p.astype("f") / 255 if a.get("normalized") else p

    def visit(i, parent, rot, off):
        row = g["nodes"][i]
        name = row.get("name", str(i))
        t = rot @ row.get("translation", [0, 0, 0]) + off
        m = (
            rot
            @ Rotation.from_quat(row.get("rotation", [0, 0, 0, 1])).as_matrix()
            * row.get("scale", [1, 1, 1])
        )
        if "mesh" in row:
            mats = {}
            for p in g["meshes"][row["mesh"]]["primitives"]:
                label = g["materials"][p["material"]]["name"]
                if label == "Silver":
                    continue  # back of the same leaf, evaluated on a two-sided material
                a = p["attributes"]
                mats[label] = arr(p["indices"]).reshape(-1, 3).astype("i")
            u = np.column_stack(
                (
                    arr(a["POSITION"]) @ m.T + t,
                    arr(a["NORMAL"]) @ (m / np.linalg.norm(m[:, 0])).T,
                    arr(a["COLOR_0"])[:, :3],
                )
            ).astype("f")
            yield parent or name, name, u, mats
        for c in row.get("children", []):
            yield from visit(c, parent or name, m, t)

    for i in g["scenes"][0]["nodes"]:
        yield from visit(i, None, BASIS, np.zeros(3))


def compact(v, f):
    idx, rev = np.unique(f[:, :3].ravel(), return_inverse=True)
    return v[idx], np.column_stack((rev.reshape(-1, 3), f[:, 3])).astype("i")


def faces(f):
    return np.vstack(
        [
            np.column_stack((t, np.full(len(t), NAMES.index(k), "i")))
            for k, t in f.items()
        ]
    )


def combine(groups):
    count = 0
    vv = []
    ff = []
    for v, f in groups:
        ff.append(f + np.array([count, count, count, 0], "i"))
        vv.append(v)
        count += len(v)
    return np.vstack(vv), np.vstack(ff)


def export(path, layers):
    j = {
        "asset": {"version": "2.0", "generator": "Riparian light study"},
        "scenes": [{"nodes": []}],
        "scene": 0,
        "nodes": [],
        "meshes": [],
        "materials": [],
        "accessors": [],
        "bufferViews": [],
    }
    stream = bytearray()

    def add(k, a):
        j[k].append(a)
        return len(j[k]) - 1

    def array(v, indices=False, bounds=False):
        stream.extend(b"\0" * (-len(stream) % 4))
        b = add(
            "bufferViews",
            {
                "buffer": 0,
                "byteOffset": len(stream),
                "byteLength": v.nbytes,
                "target": 34963 if indices else 34962,
            },
        )
        stream.extend(v.tobytes())
        a = {
            "bufferView": b,
            "componentType": {"f": 5126, "H": 5123, "B": 5121, "I": 5125}[v.dtype.char],
            "count": len(v),
            "type": "SCALAR" if indices else "VEC" + str(v.shape[1]),
        }
        if v.dtype == np.uint8:
            a["normalized"] = True
        if bounds:
            a.update(min=v.min(0).tolist(), max=v.max(0).tolist())
        return add("accessors", a)

    mats = {}
    for name, (v, f) in layers.items():
        assert np.isfinite(v).all() and f[:, :3].max() < len(v)
        c = np.full((len(v), 4), 255, "u1")
        c[:, :3] = np.rint(np.clip(v[:, 6:9], 0, 1) * 255)
        a = {
            "POSITION": array(v[:, :3] @ BASIS, False, True),
            "NORMAL": array(v[:, 3:6] @ BASIS),
            "COLOR_0": array(c),
        }
        prim = []
        for i in np.unique(f[:, 3]):
            if i not in mats:
                mats[i] = add(
                    "materials",
                    {
                        "name": NAMES[i],
                        "doubleSided": True,
                        "pbrMetallicRoughness": {
                            "roughnessFactor": 0.148 if i == 10 else 0.84,
                            "metallicFactor": 0,
                        },
                    },
                )
            q = f[f[:, 3] == i, :3].astype("<u2" if len(v) < 65535 else "<u4")
            prim.append(
                {
                    "attributes": a,
                    "material": mats[i],
                    "indices": array(q.ravel(), True),
                }
            )
        node = add(
            "nodes",
            {"name": name, "mesh": add("meshes", {"name": name, "primitives": prim})},
        )
        j["scenes"][0]["nodes"].append(node)
    stream.extend(b"\0" * (-len(stream) % 4))
    j["buffers"] = [{"byteLength": len(stream)}]
    meta = json.dumps(j, separators=(",", ":"), allow_nan=False).encode()
    meta += b" " * (-len(meta) % 4)
    blob = (
        struct.pack(
            "<4sIII4s", b"glTF", 2, 28 + len(meta) + len(stream), len(meta), b"JSON"
        )
        + meta
        + struct.pack("<I4s", len(stream), b"BIN\0")
        + stream
    )
    path.write_bytes(blob)
    return len(blob)


def read(name, folder=DATA):
    for file in ["laneW", "laneE", "coppice"] if name == "path" else RIVER:
        for _, n, v, f in layers(folder / (file + ".glb")):
            yield n, v, faces(f)
