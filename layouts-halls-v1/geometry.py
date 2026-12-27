"""Read local static meshes, keeping the source faces, normals, placement and vertex colour."""

import json
import struct
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "models"
BASIS = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], "f")
NAMES = "Soil Stone Wood Leaf Ceramic Flame Plaster Textile Skin Hair Robe Sandal Sash Eye Water".split()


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


def export(path, layers, tracks=None, actors=None):
    j = {
        "asset": {"version": "2.0", "generator": "Hillside assembly"},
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
        pivot = tracks[name][0][0] if tracks and name in tracks else np.zeros(3, "f")
        a = {
            "POSITION": array((v[:, :3] @ BASIS - pivot).astype("f"), False, True),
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
                            "roughnessFactor": 0.46 if i == 4 else 0.84,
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
        if tracks and name in tracks:
            j["nodes"][node]["translation"] = pivot.tolist()
        j["scenes"][0]["nodes"].append(node)
    if actors:
        # Named attachment locators are measured on the actual baked pose.
        for k, q in enumerate(actors):
            pts = np.array(q["joints"]) @ BASIS
            pins = {"hips": 0, "neck": 18}
            for i, side in enumerate(["left", "right"]):
                pins.update(
                    {
                        side + "_arm": 6 + i,
                        side + "_elbow": 8 + i,
                        side + "_hand": 10 + i,
                        side + "_foot": 14 + i,
                    }
                )
                if len(pts) > 19:
                    pins[side + "_knee"] = 51 + i
                    pins[side + "_hip"] = 53 + i
                    for b, label in enumerate(["index", "middle", "ring", "pinky"]):
                        for h in range(4):
                            pins[side + "_" + label + "_" + str(h + 1)] = (
                                19 + i * 16 + b * 4 + h
                            )
            for label, i in pins.items():
                item = add(
                    "nodes",
                    dict(
                        name=label + f"_{k:03}"
                        if label == "hips"
                        else f"{k:03}_" + label,
                        translation=pts[i].tolist(),
                    ),
                )
                j["scenes"][0]["nodes"].append(item)
    if tracks:
        off = len(j["bufferViews"])
        time = array(np.arange(121, dtype="f") / 24, True, True)
        j["accessors"][time].update(min=[0], max=[5])
        anim = dict(name="Attention", channels=[], samplers=[])
        for idx, node in enumerate(j["nodes"]):
            if node["name"] not in tracks:
                continue
            t, q = tracks[node["name"]]
            for ch, value in (("translation", t), ("rotation", q)):
                r = len(anim["samplers"])
                anim["samplers"].append(
                    dict(
                        input=time,
                        output=array(value.astype("f")),
                        interpolation="LINEAR",
                    )
                )
                anim["channels"].append(dict(sampler=r, target=dict(node=idx, path=ch)))
        j["animations"] = [anim]
        for b in j["bufferViews"][off:]:
            b.pop("target", None)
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
