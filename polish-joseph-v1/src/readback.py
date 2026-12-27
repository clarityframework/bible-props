"""Read the actual glTF buffers, including the embedded images."""

import io
import json
import struct

import numpy as np
from PIL import Image


def decode(path, angle=None, library=None):
    data = path.read_bytes()
    magic, version, total, n, typ = struct.unpack_from("<4sIII4s", data)
    assert magic == b"glTF" and version == 2 and len(data) == total and typ == b"JSON"
    doc = json.loads(data[20 : 20 + n])
    binary = memoryview(data)[28 + n :]

    def view(i):
        v = doc["bufferViews"][i]
        a = v.get("byteOffset", 0)
        return binary[a : a + v["byteLength"]]

    def read(i):
        a = doc["accessors"][i]
        x = np.frombuffer(
            view(a["bufferView"]),
            dtype={5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[
                a["componentType"]
            ],
        )
        return x.reshape(a["count"], -1)

    tracks = {}
    if angle is not None:
        for seq in doc.get("animations", []):
            for ch in seq["channels"]:
                assert ch["target"]["path"] == "rotation"
                sm = seq["samplers"][ch["sampler"]]
                times = read(sm["input"]).ravel()
                q = read(sm["output"])
                tracks[ch["target"]["node"]] = np.array(
                    [np.interp(angle, times, v) for v in q.T]
                )
    textures = []
    for tex in doc.get("textures", []):
        img = doc["images"][tex["source"]]
        b = view(img["bufferView"])
        if library is None:
            im = Image.open(io.BytesIO(b)).convert("RGB")
            assert im.width == im.height
            textures.append(np.array(im))
        else:
            textures.append((img["mimeType"], b))
    materials = {}
    for m in doc["materials"]:
        pbr = m["pbrMetallicRoughness"]

        def index(obj, key):
            return obj.get(key, {}).get("index", -1)

        materials[m["name"]] = (
            index(pbr, "baseColorTexture"),
            index(m, "normalTexture"),
            -2 if m["name"] == "WickLight" else index(m, "emissiveTexture"),
            pbr["roughnessFactor"],
            pbr["metallicFactor"],
        )

    def zup(p):
        return p[:, [0, 2, 1]] * [1, -1, 1]

    nodes = {}
    for idx, node in enumerate(doc["nodes"]):
        if "mesh" not in node:
            continue
        name = node["name"]
        assert name not in nodes
        nodes[name] = {}
        for item in doc["meshes"][node["mesh"]]["primitives"]:
            d = {k: read(v) for k, v in item["attributes"].items()}
            mat = doc["materials"][item["material"]]["name"]
            p = zup(d["POSITION"])
            n = zup(d["NORMAL"])
            colors = d["COLOR_0"][:, :3]
            rgb = colors / (255.0 if colors.dtype == np.uint8 else 1.0)
            color = doc["materials"][item["material"]]["pbrMetallicRoughness"].get(
                "baseColorFactor", [1] * 4
            )
            rgb = rgb * color[:3]
            uv = d.get("TEXCOORD_0", np.zeros((len(p), 2)))
            t = d.get("TANGENT", np.tile([1, 0, 0, 1], (len(p), 1)))
            v = np.float32(np.c_[p, n, zup(t), t[:, 3], uv, rgb])
            assert not ({"scale", "matrix", "children"} & node.keys())
            if "rotation" in node:
                q = tracks.get(idx, np.array(node["rotation"]))
                x, z, y, w = q / np.linalg.norm(q)
                y = -y
                r = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
                rot = np.eye(3) + 2 * (w * r + r @ r)
                for j in (0, 3, 6):
                    v[:, j : j + 3] = v[:, j : j + 3] @ rot.T
            if "translation" in node:
                v[:, :3] += zup(np.array([node["translation"]]))
            f = read(item["indices"]).astype(np.int32).reshape(-1, 3)
            if mat in nodes[name]:
                v0, f0 = nodes[name][mat]
                v, f = np.vstack([v0, v]), np.vstack([f0, f + len(v0)])
            nodes[name][mat] = (v, f)
    return nodes, materials, textures
