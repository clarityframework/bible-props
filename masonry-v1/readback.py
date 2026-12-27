"""Read the generator's glTF subset without executing anything from a file."""

import struct, json, io
import numpy as np
from PIL import Image


def load(path):
    raw = path.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + size])

    def view(i):
        block = doc["bufferViews"][i]
        off = block["byteOffset"] + 28 + size
        return memoryview(raw)[off : off + block["byteLength"]]

    def read(i):
        a = doc["accessors"][i]
        return np.frombuffer(
            view(a["bufferView"]), dtype="f" if a["componentType"] == 5126 else "I"
        ).reshape(a["count"], -1)

    def pos(v):
        return v[:, [0, 2, 1]] * [1, -1, 1]

    ims = [np.asarray(Image.open(io.BytesIO(view(img["bufferView"])))) for img in doc["images"]]
    parts = []
    for pr in doc["meshes"][0]["primitives"]:
        x = pr["attributes"]
        p, n, t, uv = (read(x[k]) for k in ("POSITION", "NORMAL", "TANGENT", "TEXCOORD_0"))
        vertices = np.column_stack([pos(p), pos(n), uv, np.ones_like(p), pos(t), t[:, 3]]).astype("f")
        parts.append((vertices, read(pr["indices"]).reshape(-1, 3)))
    return ims, parts
