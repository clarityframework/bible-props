"""Read the static ancestors, or sample the day clip. Z up in memory. Linear RGB."""

import json
import struct
import io
from pathlib import Path
import numpy as np
from PIL import Image


def metric(a):
    return a[:, [0, 2, 1]] * [1, -1, 1]


def gl(a):
    return a[:, [0, 2, 1]] * [1, 1, -1]


def unit(a):
    return a / np.maximum(1e-12, np.linalg.norm(a, axis=-1, keepdims=True))


def track(motion, to_table):
    """Exchange (x,y,z) between Y-up file and Z-up shot. Leave quaternion w intact."""
    out = {}
    for k, v in motion.items():
        a = np.asarray(v, dtype=float)
        b = a.copy()
        b[:, :3] = (metric(a) if to_table else gl(a)) if k != "scale" else a[:, [0, 2, 1]]
        out[k] = b.tolist()
    return out


def spin(deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


def decode(path, second=None, only=None, local=False):
    data = Path(path).read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20 : 20 + size])
    b = memoryview(data)[28 + size :]

    def view(i):
        v = g["bufferViews"][i]
        start = v.get("byteOffset", 0)
        assert not v.get("byteStride")
        return b[start : start + v["byteLength"]]

    def read(i):
        a = g["accessors"][i]
        t = {5121: "B", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        d = np.frombuffer(view(a["bufferView"]), t, offset=a.get("byteOffset", 0)).reshape(
            a["count"], -1
        )
        if a.get("normalized"):
            return d.astype("f") / np.iinfo(t).max
        return d

    pose = {}
    textures = {}
    if second is not None:
        from scipy.spatial.transform import Rotation

        anim = next(a for a in g["animations"] if a["name"] == "storm")
        for ch in anim["channels"]:
            k = ch["target"]
            s = anim["samplers"][ch["sampler"]]
            t = read(s["input"]).ravel()
            y = read(s["output"]).reshape(len(t), -1)
            j = int(np.argmin(abs(t - second)))
            pose[k["node"], k["path"]] = y[j]
        parent = g["scenes"][0]["nodes"][0]
        R = Rotation.from_quat(pose[parent, "rotation"]).as_matrix().T
        trans = pose[parent, "translation"]
    for i, q in enumerate(g["nodes"]):
        if "mesh" not in q:
            continue
        if only is not None and q["name"] not in only:
            continue
        from scipy.spatial.transform import Rotation

        rot = Rotation.from_quat(q.get("rotation", [0, 0, 0, 1])).as_matrix().T
        zoom = np.array(q.get("scale", [1, 1, 1]))
        for pr in g["meshes"][q["mesh"]]["primitives"]:
            mat = g["materials"][pr["material"]]
            key = mat["name"]
            m = mat["pbrMetallicRoughness"]
            att = pr["attributes"]
            p = read(att["POSITION"])
            n = read(att["NORMAL"])
            if second is not None:
                if "targets" in pr:
                    for w, a in zip(pose[i, "weights"], pr["targets"], strict=True):
                        if w:
                            p = p + w * read(a["POSITION"])
                            if "NORMAL" in a:
                                n = n + w * read(a["NORMAL"])
                p = p @ R + trans
                n = n @ R
            c = np.ones((len(p), 3), "f") * m.get("baseColorFactor", [1, 1, 1, 1])[:3]
            if "COLOR_0" in att:
                c *= read(att["COLOR_0"])[:, :3]
            if "baseColorTexture" in m:
                k = m["baseColorTexture"]["index"]
                if k not in textures:
                    img = g["images"][g["textures"][k]["source"]]
                    textures[k] = (
                        np.array(Image.open(io.BytesIO(view(img["bufferView"]))).convert("RGB")) / 255.0
                    ) ** 2.2
                tex = textures[k]
                uv = read(att["TEXCOORD_0"]) % 1
                x, y = np.floor(uv * tex.shape[:2][::-1]).astype(int).T
                c *= tex[y % len(tex), x % tex.shape[1]]
            if not local:
                p = (p * zoom) @ rot + q.get("translation", [0, 0, 0])
                n = unit((n / zoom) @ rot)
            v = np.c_[metric(p), metric(n), c].astype("f")
            yield q["name"], key, v, read(pr["indices"]).reshape(-1, 3).astype("i")


def write(path, objects, landmarks, motion=None):
    blob = bytearray()
    doc = dict(
        asset=dict(version="2.0", generator="Upright studies"),
        buffers=[],
        scenes=[dict(nodes=[])],
        scene=0,
        nodes=[],
        meshes=[],
        materials=[],
        bufferViews=[],
        accessors=[],
    )

    def acc(a, t, pos=False, motion=False):
        a = np.ascontiguousarray(a, {5126: "<f4", 5123: "<u2", 5125: "<u4"}[t])
        scalar = a.ndim == 1
        item = dict(
            bufferView=len(doc["bufferViews"]),
            componentType=t,
            type="SCALAR" if scalar else "VEC" + str(a.shape[1]),
            count=len(a),
        )
        if not scalar and t == 5123:
            item["normalized"] = True
        if pos:
            item.update(
                min=a.reshape(len(a), -1).min(0).tolist(), max=a.reshape(len(a), -1).max(0).tolist()
            )
        doc["bufferViews"].append(
            dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=34963 if scalar else 34962)
        )
        if motion:
            doc["bufferViews"][-1].pop("target")
        blob.extend(a.tobytes())
        blob.extend(bytes(-len(blob) % 4))
        doc["accessors"].append(item)
        return len(doc["accessors"]) - 1

    mats = {}
    for name, mat, v, f in objects:
        if mat not in mats:
            mats[mat] = len(mats)
            doc["materials"].append(
                dict(
                    name=mat,
                    doubleSided=True,
                    pbrMetallicRoughness=dict(roughnessFactor=0.89, metallicFactor=0),
                )
            )
        normals = unit(v[:, 3:6])
        normals[np.linalg.norm(normals, axis=1) < 0.95] = [0, 0, 1]
        attrs = {
            "POSITION": acc(gl(v[:, :3]), 5126, True),
            "NORMAL": acc(gl(normals), 5126),
            "COLOR_0": acc(np.rint(np.c_[np.clip(v[:, 6:], 0, 1), np.ones(len(v))] * 65535), 5123),
        }
        idx = acc(f.ravel(), 5123 if len(v) < 65535 else 5125)
        i = len(doc["nodes"])
        doc["nodes"].append(dict(name=name, mesh=i))
        doc["scenes"][0]["nodes"].append(i)
        doc["meshes"].append(
            dict(name=name, primitives=[dict(attributes=attrs, indices=idx, material=mats[mat])])
        )
    for name, loc in landmarks.items():
        doc["scenes"][0]["nodes"].append(len(doc["nodes"]))
        doc["nodes"].append(dict(name=name, translation=gl(np.asarray([loc]))[0].tolist()))
    if motion:
        from src.action import animate

        animate(doc, acc, motion)
    doc["buffers"].append(dict(byteLength=len(blob)))
    head = json.dumps(doc, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    Path(path).write_bytes(
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(head) + len(blob), len(head), b"JSON")
        + head
        + struct.pack("<I4s", len(blob), b"BIN\0")
        + blob
    )
