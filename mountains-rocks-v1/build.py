"""Generate self-contained metric GLBs. Open the same files again for rendering."""

import ctypes as C
import io
import json
import struct
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

from land import KINDS, generate


@lru_cache(1)
def native():
    d = C.CDLL(str(Path(__file__).resolve().with_name("libstrata.so")))
    p, i = C.c_void_p, C.c_int
    d.bake.argtypes = [p, p, i, i, i, i, i, p, p]
    d.bake.restype = None
    return d


def texture(part, v, charts, kind, seed):
    W, H = part.atlas
    a = np.full((H, W, 3), 128, "u1")
    b = a.copy()
    b[:, :, 2] = 255
    for off, h, w, x, y, r, s in charts:
        if (
            min(x, y) < 4
            or min(h, w, r, s) < 2
            or x + r + 4 > W
            or y + s + 4 > H
            or off < 0
            or off + w * h > len(v)
        ):
            raise ValueError("chart")
    v = np.ascontiguousarray(v, "f")
    native().bake(
        v.ctypes.data,
        charts.ctypes.data,
        len(charts),
        KINDS.index(kind),
        part.scale,
        seed,
        W,
        a.ctypes.data,
        b.ctypes.data,
    )
    if part.name == "range":
        from land import mass, unit

        dem = mass(kind, seed)
        sy, sx = np.gradient(dem[:, :, 2], 2.0)
        n = unit(np.stack([-sx, -sy, np.ones_like(sx)], axis=-1))
        h, w = dem.shape[:2]
        xv, yv = np.meshgrid(np.arange(w) / 12, np.arange(h) / 12)
        j = np.minimum(yv.astype(int), 92)
        i = np.minimum(xv.astype(int), 159)
        row = j * 161 + i
        u = (xv - i)[..., None]
        l = (yv - j)[..., None]
        flat = np.where(
            (u + l) <= 1,
            v[row, 3:9] * (1 - u - l) + v[row + 1, 3:9] * u + v[row + 161, 3:9] * l,
            v[row + 162, 3:9] * (u + l - 1)
            + v[row + 161, 3:9] * (1 - u)
            + v[row + 1, 3:9] * (1 - l),
        )
        normal = unit(flat[:, :, :3])
        dir0 = flat[:, :, 3:6]
        t = unit(dir0 - normal * (normal * dir0).sum(-1, keepdims=True))
        local = np.stack(
            [
                (t * n).sum(-1),
                (np.cross(normal, t) * n).sum(-1),
                np.maximum(0.14, (n * normal).sum(-1)) * 0.675,
            ],
            -1,
        )
        local[:, :, :2] += 0.488 * (b[4:-4, 4:-4, :2] / 127.5 - 1.0)
        coded = np.clip(127.5 * (unit(local) + 1) + 0.5, 0, 255).astype("u1")
        b = np.pad(coded, ((4, 4), (4, 4), (0, 0)), mode="edge")
        if kind == "alpine":
            rng = (
                np.clip((dem[:, :, 2] - 575) / 229, 0, 1)
                * np.clip((n[:, :, 2] - 0.208) / 0.495, 0, 1)
            )[..., None]
            core = a[4:-4, 4:-4]
            base = core * 0.48
            core[:] = np.minimum(
                250, base * (1 - rng) + rng * np.array([239, 243, 249])
            )

    def encode(im):
        data = io.BytesIO()
        Image.fromarray(im).save(
            data, "JPEG", quality=92, subsampling=0, optimize=False
        )
        return data.getvalue()

    return encode(a), encode(b)


def convert(a):
    return np.column_stack([a[:, 0], a[:, 2], -a[:, 1]])


def restore(a):
    return np.column_stack([a[:, 0], -a[:, 2], a[:, 1]])


class GLB:
    def __init__(self, kind, seed):
        self.kind = kind
        self.seed = seed
        self.blob = bytearray()
        self.doc = {
            "asset": {"version": "2.0", "generator": "Strata"},
            "scene": 0,
            "scenes": [{"name": kind, "nodes": []}],
            "nodes": [],
            "meshes": [],
            "bufferViews": [],
            "accessors": [],
            "textures": [],
            "materials": [],
            "images": [],
            "samplers": [
                {"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}
            ],
        }

    def block(self, raw, **kw):
        n = len(self.doc["bufferViews"])
        self.doc["bufferViews"].append(
            dict(buffer=0, byteLength=len(raw), byteOffset=len(self.blob), **kw)
        )
        self.blob.extend(raw)
        self.blob.extend(b"\x00" * (-len(self.blob) % 4))
        return n

    def attr(self, a, coords=False):
        index = a.ndim == 1
        typ = "SCALAR" if index else "VEC" + str(a.shape[1])
        a = np.ascontiguousarray(
            a, dtype=("<u2" if a.max() < 65535 else "<u4") if index else "<f4"
        )
        v = self.block(a.tobytes(), target=34963 if index else 34962)
        d = {
            "bufferView": v,
            "componentType": (5123 if a.itemsize == 2 else 5125) if index else 5126,
            "count": len(a),
            "type": typ,
        }
        if coords:
            d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        self.doc["accessors"].append(d)
        return len(self.doc["accessors"]) - 1

    def image(self, raw, name):
        n = len(self.doc["images"])
        self.doc["images"].append(
            {"bufferView": self.block(raw), "mimeType": "image/jpeg", "name": name}
        )
        self.doc["textures"].append({"sampler": 0, "source": n})
        return n

    def insert(self, part):
        d = self.doc
        v, f, charts = part.mesh()
        if len(f) > (30000 if part.name == "range" else 150000):
            raise ValueError("faces")
        a, b = texture(part, v, charts, self.kind, self.seed)
        name = self.kind + "_" + part.name
        base = self.image(a, name + "_color")
        normal = self.image(b, name + "_normal")
        i = len(d["nodes"])
        d["materials"].append(
            {
                "name": name,
                "pbrMetallicRoughness": {
                    "metallicFactor": 0.0,
                    "roughnessFactor": 0.847,
                    "baseColorTexture": {"index": base},
                },
                "normalTexture": {"index": normal, "scale": 0.61},
                "doubleSided": True,
            }
        )
        attrs = {
            "POSITION": self.attr(convert(v[:, :3]), True),
            "NORMAL": self.attr(convert(v[:, 3:6])),
            "TANGENT": self.attr(
                np.column_stack([convert(v[:, 6:9]), np.ones(len(v))])
            ),
            "TEXCOORD_0": self.attr(v[:, 9:11]),
        }
        d["meshes"].append(
            {
                "name": name,
                "primitives": [
                    {
                        "attributes": attrs,
                        "indices": self.attr(f.ravel()),
                        "material": i,
                    }
                ],
            }
        )
        d["nodes"].append(
            {
                "name": part.name,
                "mesh": i,
                "extras": {"seed": self.seed, "charts": charts.tolist()},
            }
        )
        d["scenes"][0]["nodes"].append(i)

    def save(self, path):
        self.doc["buffers"] = [{"byteLength": len(self.blob)}]
        data = json.dumps(self.doc, separators=(",", ":"), allow_nan=False).encode()
        data += b" " * (-len(data) % 4)
        size = len(data) + len(self.blob) + 28
        if size > 30000000:
            raise ValueError("file size")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("wb") as fd:
            fd.write(struct.pack("<4sIII4s", b"glTF", 2, size, len(data), b"JSON"))
            fd.write(data)
            fd.write(struct.pack("<I4s", len(self.blob), b"BIN\0"))
            fd.write(self.blob)
        print(path, size, flush=True)


def read(path):
    data = path.read_bytes()
    j = struct.unpack_from("<I", data, 12)[0]
    d = json.loads(data[20 : 20 + j])

    def block(index):
        q = d["bufferViews"][index]
        a = q["byteOffset"] + 28 + j
        return data[a : a + q["byteLength"]]

    def attr(k):
        a = d["accessors"][k]
        return np.frombuffer(
            block(a["bufferView"]),
            {5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]],
        ).reshape(a["count"], -1)

    def image(i):
        return np.array(Image.open(io.BytesIO(block(d["images"][i]["bufferView"]))))

    for node in d["nodes"]:
        i = node["mesh"]
        p = d["meshes"][i]["primitives"][0]
        u = p["attributes"]
        vs = [restore(attr(u[k])) for k in ["POSITION", "NORMAL", "TANGENT"]]
        f = attr(p["indices"]).astype("i").reshape(-1, 3)
        yield (
            node["name"],
            np.column_stack([*vs, attr(u["TEXCOORD_0"]), np.full(len(vs[0]), i, "f")]),
            f,
            image(2 * i),
            image(2 * i + 1),
            node["extras"],
        )


def build(kind, seed=37, folder="assets"):
    root = Path(folder) / kind
    for part in generate(kind, seed):
        asset = GLB(kind, seed)
        asset.insert(part)
        asset.save(root / (part.name + ".glb"))


if __name__ == "__main__":
    import sys

    for name in sys.argv[1:] or KINDS:
        build(name)
