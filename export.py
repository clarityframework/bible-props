"""Uncompressed, self-contained glTF 2.0. The on-disk maps match the embedded bytes."""

import argparse
import csv
import json
import math
import struct
from collections import defaultdict
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from mesh import V, Z, normals, rgb, unit
from site_model import LIGHTS, WARM, building, car, grounds

ASSETS = {"site": grounds, "building": building, "car": car}
MARKS = [
    ("driver", -0.383, -0.185, 0.51, 0, "seat"),
    ("passenger", 0.383, -0.185, 0.51, 0, "seat_occupied"),
    ("pavement", -1.61, -0.46, 0.004, 90, "stand"),
    ("rear", 0, -2.79, 0.004, 0, "stand"),
    ("cart", -5.902, 7.04, 0.004, 180, "stand"),
    ("lamp", 9.86, 6.76, 0.004, 260, "stand"),
    ("approach", 2.65, 15.79, 0.004, 0, "stand"),
    ("entrance", 2.65, 20.4, 0.135, 180, "stand"),
    ("bench", 6.65, 25.66, 0.636, 180, "seat"),
]


def texture_maps():
    # Periodic height fields, central differences in the tangent plane.
    size = 512
    y, x = np.indices((size, size), dtype=float)
    rng = np.random.default_rng(3477)

    def octave(n):
        a = rng.normal(size=(n, n))
        p = x * n / size
        q = y * n / size
        i = p.astype(int)
        j = q.astype(int)
        s = p - i
        t = q - j
        s = s * s * (3 - 2 * s)
        t = t * t * (3 - 2 * t)
        b = a[j, i] * (1 - s) + a[j, (i + 1) % n] * s
        c = a[(j + 1) % n, i] * (1 - s) + a[(j + 1) % n, (i + 1) % n] * s
        return b * (1 - t) + c * t

    large, medium, small, fine, grain = [octave(k) for k in [4, 13, 49, 147, 512]]

    def make(key, h, c):
        a = (np.roll(h, 1, axis=1) - np.roll(h, -1, axis=1)) * 0.5
        b = (np.roll(h, 1, axis=0) - np.roll(h, -1, axis=0)) * 0.5
        n = unit(np.stack([a, b, np.ones_like(h)], 2))
        for suffix, img in [
            ("color", np.repeat(c[..., None], 3, 2)),
            ("normal", (n + 1) * 127.5),
        ]:
            out = BytesIO()
            Image.fromarray(np.clip(img, 0, 255).astype("uint8")).save(
                out, "JPEG", quality=91, subsampling=0
            )
            maps[key + "_" + suffix] = out.getvalue()

    maps = {}
    aggregate = 0.63 * grain + 0.42 * fine + 0.14 * small
    pits = np.maximum(-1.27 - aggregate, 0)
    cracks = np.exp(-((medium + 0.164 * small + 0.047 * fine) ** 2) * 70) * np.clip(
        large + 0.365, 0, 1
    )
    make(
        "grit",
        0.48 * aggregate - 0.73 * cracks - 0.61 * pits,
        211 + 37 * aggregate - 82 * cracks - 80 * pits + medium * 11,
    )
    make(
        "cast",
        0.134 * aggregate - 0.35 * pits,
        232 + 12 * aggregate + 6 * large + 5 * medium - 41 * pits,
    )
    scratch = np.exp(
        -((np.sin(np.pi * 2 * (y * 6 + x * 1) / size) + 0.037 * medium) ** 2) * 421
    ) * np.clip(large - 0.169, 0, 1)
    dust = np.maximum(grain - 1.51, 0) + 0.328 * scratch
    make(
        "coat",
        0.02 * grain + 0.072 * dust - 0.13 * scratch,
        244 - 31 * dust + 4.6 * large + 2.1 * grain - 36 * scratch,
    )
    yarn = np.sin(2 * np.pi * x / 4 + 0.322 * small) * np.cos(
        2 * np.pi * y / 4 + 0.375 * medium
    )
    make("weave", yarn * 0.27 + grain * 0.062, 225 + 21 * yarn + 11 * grain + 4 * large)
    return maps


def y_up(v):
    return v[:, [0, 2, 1]] * V([1.0, 1.0, -1.0])


class BinaryScene:
    def __init__(self, model, maps, opening=0, fog=0):
        self.data = bytearray()
        self.doc = d = {
            "asset": {"version": "2.0", "generator": "Site geometry 1"},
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
        self.images = {}
        self.materials = {}
        self.maps = maps
        nodegroups = defaultdict(lambda: defaultdict(list))
        for obj in model.parts:
            nodegroups[obj.node][obj.mat].append(obj)
        for name, groups in nodegroups.items():
            node = {"name": name, "mesh": len(d["meshes"])}
            pivot = np.zeros(3)
            if name in model.pivots:
                pivot, sign = model.pivots[name]
                a = math.radians(sign * opening) * 0.5
                node.update(
                    translation=y_up(pivot[None])[0].tolist(),
                    rotation=[0, math.sin(a), 0, math.cos(a)],
                    extras={"hinge": "Y", "outwardSign": sign, "limitDegrees": 62},
                )
            primitives = []
            for m, items in groups.items():
                p = np.concatenate([i.p for i in items])
                n = np.concatenate([i.n for i in items])
                offsets = np.cumsum([0] + [len(i.p) for i in items])
                idx = np.concatenate(
                    [item.f + offset for item, offset in zip(items, offsets[:-1])]
                )
                a, b, c = p[idx].transpose(1, 0, 2)
                idx = idx[np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1.0e-11]
                if not len(idx):
                    continue
                # Discard unused lathe poles. Give every vertex a unit normal.
                ids, inv = np.unique(idx, return_inverse=True)
                idx = inv.reshape(-1, 3)
                p = p[ids]
                n = n[ids]
                weak = np.linalg.norm(n, axis=1) < 0.01
                if weak.any():
                    n[weak] = normals(p, idx)[weak]
                n[np.linalg.norm(n, axis=1) < 0.01] = Z
                n = unit(n)
                a = {
                    "POSITION": self.attr(y_up(p - pivot), "VEC3", True),
                    "NORMAL": self.attr(y_up(n), "VEC3"),
                }
                if m.tile:
                    # Oblique projection is continuous across the body seams.
                    uv = (
                        np.column_stack(
                            (
                                p[:, 0] + 0.417 * p[:, 1] - 0.057 * p[:, 2],
                                -p[:, 1] + 0.867 * p[:, 2] + 0.103 * p[:, 0],
                            )
                        )
                        / m.pitch
                    )
                    a["TEXCOORD_0"] = self.attr(uv, "VEC2")
                    # The projection is linear. Its V gradient and the normal
                    # determine the constant-V tangent on the local plane.
                    gu = V([1.0, 0.417, -0.057])
                    gv = V([0.103, -1.0, 0.867])
                    t = np.cross(gv, n)
                    pole = np.linalg.norm(t, axis=1) < 1e-6
                    t[pole] = np.cross(gu, n[pole])
                    t = unit(t) * np.where(t @ gu < 0, -1, 1)[:, None]
                    flip = np.where(np.cross(n, t) @ gv < 0, -1.0, 1.0)
                    a["TANGENT"] = self.attr(np.column_stack((y_up(t), flip)), "VEC4")
                primitive = {
                    "attributes": a,
                    "indices": self.attr(idx.ravel(), "SCALAR"),
                    "material": self.material(m),
                }
                primitives.append(primitive)
                if m.mode == 8 and model.root == "Compact":
                    # A second shell just inside the glass. The centre and
                    # coverage use windshield coordinates, independent of camera.
                    x, y, z = p.T
                    uv = np.column_stack((x * 0.55 + 0.5, (y - 0.412) / 0.89))
                    q = p.copy()
                    q[:, 1] -= 0.0016
                    q[:, 2] -= 0.0016
                    alpha = self.condensation(fog)
                    aa = {
                        "POSITION": self.attr(y_up(q - pivot), "VEC3", True),
                        "NORMAL": a["NORMAL"],
                        "TEXCOORD_0": self.attr(uv, "VEC2"),
                    }
                    primitives.append(
                        {
                            "attributes": aa,
                            "indices": primitive["indices"],
                            "material": alpha,
                        }
                    )
            d["meshes"].append({"name": name, "primitives": primitives})
            self.node(node)
        if model.root == "Parking" or model.root == "Centre":
            outside = model.root == "Parking"
            for i, (x, y, z) in enumerate(LIGHTS if outside else WARM):
                self.spot(
                    "Area_" + str(i + 1) if outside else "Foyer_" + str(i + 1),
                    x,
                    y,
                    z,
                    outside,
                )
        self.pad()
        d["buffers"] = [{"byteLength": len(self.data)}]

    def node(self, spec):
        self.doc["scenes"][0]["nodes"].append(len(self.doc["nodes"]))
        self.doc["nodes"].append(spec)

    def spot(self, name, x, y, z, cold):
        kind = "KHR_lights_punctual"
        d = self.doc
        d["extensionsUsed"] = [kind]
        records = d.setdefault("extensions", {kind: {"lights": []}})[kind]["lights"]
        self.node(
            {
                "name": name,
                "translation": [x, z - 0.081, -y],
                "rotation": [-0.70710678, 0, 0, 0.70710678],
                "extensions": {kind: {"light": len(records)}},
            }
        )
        records.append(
            {
                "type": "spot",
                "color": [0.824, 0.92, 1.0] if cold else [1.0, 0.724, 0.48],
                "name": name,
                "intensity": 1550 if cold else 467,
                "range": 23 if cold else 11,
                "spot": {"innerConeAngle": 0.396, "outerConeAngle": 1.384},
            }
        )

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

    def image(self, key, png=None):
        if key not in self.images:
            img = self.doc["images"]
            i = len(img)
            img.append(
                {
                    "name": key,
                    "mimeType": "image/png" if png else "image/jpeg",
                    "bufferView": self.block(png or self.maps[key]),
                }
            )
            self.doc["textures"].append({"source": i})
            self.images[key] = i
        return self.images[key]

    def condensation(self, fog):
        y, x = np.indices((256, 512), dtype="f")
        x = ((x + 0.5) / 512 - 0.5) / 0.55
        y = (y + 0.5) / 256 * 0.89 + 0.412
        small = (
            np.sin(x * 72.61 + np.sin(y * 31.82)) * 0.027
            + np.cos(x * 38.21 + y * 52.3) * 0.028
        )
        d = np.hypot((x + 0.38) * 0.82, (y - 1.014) * 1.56) + small
        alpha = np.clip((1.223 * fog - np.maximum(0, d)) / 0.232, 0, 1)
        alpha = alpha * alpha * (3 - 2 * alpha)
        img = np.full((256, 512, 4), [192, 206, 216, 0], dtype="uint8")
        img[:, :, 3] = np.clip(
            alpha * (186 + np.random.default_rng(421).normal(size=d.shape) * 13), 0, 255
        )
        stream = BytesIO()
        Image.fromarray(img).save(stream, format="PNG")
        tex = self.image("Condensation", stream.getvalue())
        self.doc["materials"].append(
            {
                "name": "Inner_mist",
                "alphaMode": "BLEND",
                "doubleSided": True,
                "extras": {"coverage": float(fog)},
                "pbrMetallicRoughness": {
                    "baseColorTexture": {"index": tex},
                    "metallicFactor": 0,
                    "roughnessFactor": 0.91,
                },
            }
        )
        return len(self.doc["materials"]) - 1

    def material(self, m):
        if m in self.materials:
            return self.materials[m]
        base = V(rgb(m.color)) ** 2.2
        i = len(self.doc["materials"])
        self.materials[m] = i
        pbr = {
            "baseColorFactor": [*base.tolist(), {7: 0.194, 8: 0.103}.get(m.mode, 1.0)],
            "metallicFactor": m.metal,
            "roughnessFactor": m.rough,
        }
        mat = {
            "pbrMetallicRoughness": pbr,
            "name": ("Windshield" if m.mode == 8 else "Surface_" + str(i)),
            "doubleSided": True,
        }
        if m.tile:
            pbr["baseColorTexture"] = {"index": self.image(m.tile + "_color")}
            mat["normalTexture"] = {
                "index": self.image(m.tile + "_normal"),
                "scale": 0.74,
            }
        if m.glow:
            mat["emissiveFactor"] = np.minimum(base * m.glow, 1).tolist()
        if m.mode in (7, 8):
            mat["alphaMode"] = "BLEND"
        self.doc["materials"].append(mat)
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("directory", type=Path)
    ap.add_argument("--open", type=float, default=0.0)
    ap.add_argument("--fog", type=float, default=0.0)
    ap.add_argument("--only", choices=list(ASSETS))
    a = ap.parse_args()
    if not 0 <= a.open <= 62 or not 0 <= a.fog <= 1:
        ap.error("Door range 0..62, mist range 0..1")
    dest = a.directory
    dest.mkdir(parents=True, exist_ok=True)
    maps = texture_maps()
    (dest / "maps").mkdir(exist_ok=True)
    for key, buf in maps.items():
        with open(dest / "maps" / (key + ".jpg"), "xb") as f:
            f.write(buf)
    for stem, factory in ASSETS.items():
        if not a.only or stem == a.only:
            BinaryScene(factory(), maps, a.open, a.fog).write(dest / (stem + ".glb"))
    with open(dest / "positions.csv", "x") as f:
        csvout = csv.writer(f, lineterminator="\n")
        csvout.writerow(
            ["mark", "x_m", "y_m", "z_m", "clockwise_from_forward_deg", "anchor"]
        )
        csvout.writerows(MARKS)


if __name__ == "__main__":
    main()
