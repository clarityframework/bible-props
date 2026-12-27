"""Self-contained architectural meshes. Transform to glTF Y-up, preserving metres."""

import json
import struct
import zlib
from collections import defaultdict
from functools import lru_cache

import numpy as np

from mesh import V, unit
from stone import SURF, WOOD


@lru_cache(None)
def relief(family):
    rng = np.random.default_rng(219)
    size = 1024 if family in ("stone", "wood") else 512
    y, x = np.indices((size, size))

    def noise(nx, ny):
        z = rng.normal(size=(ny, nx))
        u = x * nx / size
        v = y * ny / size
        i = u.astype(int)
        j = v.astype(int)
        a = u - i
        b = v - j
        return (1 - b) * ((1 - a) * z[j, i] + a * z[j, (i + 1) % nx]) + b * (
            (1 - a) * z[(j + 1) % ny, i] + a * z[(j + 1) % ny, (i + 1) % nx]
        )

    grit = noise(size, size)
    pores = noise(size // 2, size // 2)
    cloud = noise(23, 21)
    wear = np.clip(pores + 0.19 * cloud - 1.12, 0, 1)
    q = 0.067 * grit + 0.081 * pores + 0.063 * noise(61, 61) + 0.041 * cloud
    if family == "wood":
        drift = noise(12, 6)
        w = (x + 0.06 * y * 0 + 6 * drift).astype(int) % size
        q += (noise(221, 7) * 0.122 + noise(557, 14) * 0.089 + noise(92, 5) * 0.079)[y, w]
        q += 0.058 * np.sin(2 * np.pi * (x * 171 / size + drift * 0.516))
    elif family == "stone":
        dressed = np.cos((x * 131 + y * 164) * np.pi * 2 / size + 0.62 * noise(39, 91))
        q -= 0.384 * wear + 0.105 * (dressed.clip(0, 1) ** 6) * np.clip(noise(32, 34) + 0.5, 0, 1)
        q += 0.072 * noise(8, 6) + 0.048 * noise(196, 126)
        q -= 0.132 * np.clip(noise(57, 5) + 0.53 * noise(98, 16) - 0.54, 0, 1)
    elif family == "lime":
        q *= 0.62
    else:
        q *= 0.28
    du = np.roll(q, -1, 1) - np.roll(q, 1, 1)
    dv = np.roll(q, -1, 0) - np.roll(q, 1, 0)
    h = unit(np.stack([-du, -dv, np.ones_like(du)], 2))
    base = np.clip(218 + q * 169, 0, 255).astype("u1")
    return np.repeat(base[:, :, None], 3, 2), np.clip((h + 1) * 127.5, 0, 255).astype("u1")


def png(img):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    h, w = img.shape[:2]
    scanlines = b"".join(bytes([0]) + row.tobytes() for row in img)
    return (
        bytes.fromhex("89504e470d0a1a0a")
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(scanlines, 5))
        + chunk(b"IEND", b"")
    )


def y_up(v):
    return v[:, [0, 2, 1]] * [1.0, 1.0, -1.0]


class GLB:
    def __init__(self, scene):
        self.data = bytearray()
        self.doc = d = {
            "asset": {"version": "2.0", "generator": "Built surfaces 1"},
            "scene": 0,
            "scenes": [{"nodes": []}],
            "accessors": [],
            "bufferViews": [],
            "meshes": [],
            "materials": [],
            "nodes": [],
            "textures": [],
            "images": [],
        }
        self.materials = {}
        self.maps = {}
        self.far = scene.lod == 2
        grouped = defaultdict(lambda: defaultdict(list))
        for p in scene.parts:
            grouped[p.node][p.mat].append(p)
        for name, groups in grouped.items():
            primitives = []
            for material, parts in groups.items():
                p, n = [np.concatenate([getattr(i, k) for i in parts]) for k in ["p", "n"]]
                offsets = np.cumsum([0] + [len(i.p) for i in parts])
                idx = np.concatenate([i.f + offset for i, offset in zip(parts, offsets)])
                a, b, c = p[idx].transpose(1, 0, 2)
                idx = idx[np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1.0e-11]
                used, inv = np.unique(idx, return_inverse=True)
                idx = inv.reshape(-1, 3)
                p = p[used]
                n = unit(n[used])
                bad = np.linalg.norm(n, axis=1) < 0.3
                n[bad] = [0, 0, 1]
                tint = np.repeat(np.array([item.tint for item in parts]), np.diff(offsets))[used]
                attrs = {
                    "POSITION": self.attr(y_up(p - scene.hinges.get(name, np.zeros(3))), "VEC3", True),
                    "NORMAL": self.attr(y_up(n), "VEC3"),
                }
                attrs["COLOR_0"] = self.attr(
                    np.repeat(np.minimum(1.0, (tint[:, None] * 0.886) ** 2), 3, axis=1),
                    "VEC3",
                )
                if not self.far:
                    gu = V([1.0, 0.579, 0.093])
                    gv = V([-0.027, -0.511, 1.0])
                    if material in WOOD:
                        gu = V([1.0, 0.38, 0.006])
                        gv = V([-0.012, -0.117, 1.0])
                    if material in ("pave", "edge"):
                        gu = V([0.951, 0.159, 0.37])
                        gv = V([-0.106, 1.0, 0.693])
                    t = np.cross(gv, n)
                    t = unit(t) * np.where(t @ gu < 0, -1, 1)[:, None]
                    flip = np.where(np.cross(n, t) @ gv < 0, -1.0, 1.0)
                    uv = np.column_stack((p @ gu, p @ gv)) / SURF[material][2]
                    # Offset every dressed stone independently without creating UV seams inside it.
                    phi = np.arange(len(parts), dtype=float) * 0.754877666
                    shift = np.column_stack((phi % 1, (phi * 1.41421356) % 1))
                    uv += np.repeat(shift, np.diff(offsets), axis=0)[used]
                    attrs["TEXCOORD_0"] = self.attr(uv, "VEC2")
                    attrs["TANGENT"] = self.attr(np.column_stack((y_up(t), flip)), "VEC4")
                primitives.append(
                    {
                        "attributes": attrs,
                        "indices": self.attr(idx.ravel(), "SCALAR"),
                        "material": self.material(material),
                    }
                )
            d["scenes"][0]["nodes"].append(len(d["nodes"]))
            d["nodes"].append({"name": name, "mesh": len(d["meshes"])})
            d["meshes"].append({"name": name, "primitives": primitives})
        # Local vertices rotate about the actual stone bearing, not the centre of the leaf.
        times = np.linspace(0, 3, 73, dtype="f")
        seconds = self.curve(times, "SCALAR", True)
        motion = {"name": "Open", "samplers": [], "channels": []}
        for j, node in enumerate(d["nodes"]):
            name = node["name"]
            if name not in scene.hinges:
                continue
            node["translation"] = y_up(scene.hinges[name][None, :])[0].tolist()
            t = times / 3
            theta = 0.5 * scene.angles[name] * t * t * (3 - 2 * t)
            q = np.stack([0 * t, np.sin(theta), 0 * t, np.cos(theta)], axis=1)
            index = self.curve(q, "VEC4")
            motion["channels"].append(
                dict(sampler=len(motion["samplers"]), target=dict(node=j, path="rotation"))
            )
            motion["samplers"].append(dict(input=seconds, output=index, interpolation="LINEAR"))
        d["animations"] = [motion]
        self.pad()
        d["buffers"] = [{"byteLength": len(self.data)}]

    def pad(self):
        self.data.extend(b"\0" * (-len(self.data) % 4))

    def block(self, data, target=None):
        self.pad()
        views = self.doc["bufferViews"]
        item = {"buffer": 0, "byteOffset": len(self.data), "byteLength": len(data)}
        if target:
            item["target"] = target
        views.append(item)
        self.data.extend(data)
        return len(views) - 1

    def curve(self, a, kind, bounds=False):
        view = self.block(np.asarray(a, dtype="<f4").tobytes())
        spec = dict(bufferView=view, componentType=5126, count=len(a), type=kind)
        if bounds:
            spec.update(min=[float(a.min())], max=[float(a.max())])
        self.doc["accessors"].append(spec)
        return len(self.doc["accessors"]) - 1

    def attr(self, a, kind, bounds=False):
        if kind == "SCALAR":
            code, dt = (5123, "<u2") if a.max() < 65535 else (5125, "<u4")
        else:
            code, dt = 5126, "<f4"
        a = np.ascontiguousarray(a, dtype=dt)
        if not np.isfinite(a).all():
            raise ValueError("Invalid coordinate")
        spec = {
            "componentType": code,
            "count": len(a),
            "type": kind,
            "bufferView": self.block(a.tobytes(), 34963 if kind == "SCALAR" else 34962),
        }
        if bounds:
            spec.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        self.doc["accessors"].append(spec)
        return len(self.doc["accessors"]) - 1

    def material(self, m):
        if m in self.materials:
            return self.materials[m]
        i = len(self.materials)
        self.materials[m] = i
        hue, rough, pitch = SURF[m]
        albedo = np.minimum(1, V(tuple(bytes.fromhex(hue))) / (224 if self.far else 200)) ** 2.2
        pbr = {
            "baseColorFactor": [*albedo.tolist(), 1.0],
            "roughnessFactor": rough,
            "metallicFactor": 0.73 if m in ("iron", "forge") else 0,
        }
        spec = {"name": m, "doubleSided": True, "pbrMetallicRoughness": pbr}
        if not self.far:
            family = (
                "wood"
                if m in WOOD
                else "lime"
                if m in ("lime", "chalk", "cream")
                else "metal"
                if rough < 0.5
                else "stone"
            )
            if family not in self.maps:
                self.maps[family] = len(self.doc["images"])
                for key, im in zip(("surface", "normal"), relief(family)):
                    index = len(self.doc["images"])
                    self.doc["images"].append(
                        {
                            "name": family + "_" + key,
                            "mimeType": "image/png",
                            "bufferView": self.block(png(im)),
                        }
                    )
                    self.doc["textures"].append({"source": index})
            pbr["baseColorTexture"] = {"index": self.maps[family]}
            spec["normalTexture"] = {"index": self.maps[family] + 1, "scale": 0.918}
        self.doc["materials"].append(spec)
        return i

    def write(self, path):
        data = json.dumps(self.doc, separators=(",", ":"), allow_nan=False).encode()
        data += b" " * (-len(data) % 4)
        length = 28 + len(data) + len(self.data)
        if length > 45_000_000:
            raise ValueError("GLB size limit exceeded")
        with open(path, "xb") as fp:
            fp.write(struct.pack("<4s4I", b"glTF", 2, length, len(data), 0x4E4F534A))
            fp.write(data)
            fp.write(struct.pack("<2I", len(self.data), 0x004E4942))
            fp.write(self.data)
        print(path.name, length, len(self.doc["meshes"]), flush=True)
