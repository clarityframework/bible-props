"""Check the public GLB files without loading the procedural scene or a renderer."""

import argparse
import csv
import json
import struct
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image


def unpack(path):
    buf = path.read_bytes()
    magic, version, length, size, kind = struct.unpack_from("<4s4I", buf)
    assert (
        magic == b"glTF"
        and version == 2
        and length == len(buf) <= 45_000_000
        and kind == 0x4E4F534A
    )
    doc = json.loads(buf[20 : 20 + size])
    n, kind = struct.unpack_from("<II", buf, 20 + size)
    data = buf[28 + size :]
    assert kind == 0x004E4942 and n == len(data) == doc["buffers"][0]["byteLength"]
    assert all("uri" not in x for x in doc["buffers"] + doc["images"])
    return doc, data


def check(path):
    doc, data = unpack(path)

    def block(index):
        view = doc["bufferViews"][index]
        offset = view["byteOffset"]
        assert (
            offset % 4 == 0 and offset >= 0 and offset + view["byteLength"] <= len(data)
        )
        return data[offset : offset + view["byteLength"]]

    def attr(i):
        item = doc["accessors"][i]
        a = np.frombuffer(
            block(item["bufferView"]),
            dtype={5126: "<f4", 5123: "<u2", 5125: "<u4"}[item["componentType"]],
        )
        assert np.isfinite(a).all()
        return a.reshape(
            item["count"], {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[item["type"]]
        )

    for img in doc["images"]:
        buf = block(img["bufferView"])
        im = Image.open(BytesIO(buf))
        assert not im.getexif()
        if im.format == "JPEG":
            assert buf == (path.parent / "maps" / (img["name"] + ".jpg")).read_bytes()
            assert im.size == (512, 512)
        else:
            assert im.format == "PNG" and img["name"] == "Condensation"
        Image.open(BytesIO(buf)).verify()
    verts = tris = 0
    bounds = []
    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        for prim in doc["meshes"][node["mesh"]]["primitives"]:
            a = prim["attributes"]
            p = attr(a["POSITION"])
            n = attr(a["NORMAL"])
            f = attr(prim["indices"]).reshape(-1, 3)
            assert len(p) == len(n) and np.allclose(
                np.linalg.norm(n, axis=1), 1, atol=1e-5
            )
            assert len(f) > 0 and f.max() < len(p)
            mat = doc["materials"][prim["material"]]
            if "normalTexture" in mat:
                tangent = attr(a["TANGENT"])
                assert np.allclose(np.sum(tangent[:, :3] * n, 1), 0, atol=1.0e-5)
                assert np.isin(tangent[:, 3], [-1, 1]).all()
                assert len(attr(a["TEXCOORD_0"])) == len(p)
            bounds.append(p + np.array(node.get("translation", [0, 0, 0])))
            verts += len(p)
            tris += len(f)
    nodes = {n["name"]: n for n in doc["nodes"]}
    b = np.concatenate(bounds)
    size = np.ptp(b, 0)
    if path.stem == "car":
        hinges = {k for k in nodes if k.startswith("Door_")}
        assert hinges == {
            "Door_" + side + "_" + door
            for side in ("L", "R")
            for door in ("front", "back")
        }
        for key in hinges:
            t = nodes[key]["translation"]
            assert np.isclose(abs(t[0]), 0.809) and np.isclose(t[1], 0.479)
            assert np.isclose(t[2], -0.972 if "front" in key else 0.205)
        assert 4.1 < size[2] < 4.8 and 1.38 < size[1] < 1.59
        assert any(m["name"] == "Inner_mist" for m in doc["materials"])
    if path.stem == "site":
        assert (
            len([k for k in nodes if k.startswith("Area_")]) == 4
            and "Distant_car" in nodes
        )
    if path.stem == "building":
        assert "Intake" in nodes and "Canopy" in nodes and 18 < size[1] < 22
    return [
        path.stem,
        path.stat().st_size,
        verts,
        tris,
        len(doc["images"]),
        len(doc["nodes"]),
        *np.round(size[[0, 2, 1]], 4),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?", type=Path, default=Path("assets"))
    ap.add_argument("--output", type=Path)
    a = ap.parse_args()
    rows = [check(a.folder / (stem + ".glb")) for stem in ("site", "building", "car")]
    for row in rows:
        print(*row)
    if a.output:
        with a.output.open("x") as dest:
            out = csv.writer(dest, lineterminator="\n")
            out.writerow(
                [
                    "asset",
                    "bytes",
                    "vertices",
                    "triangles",
                    "images",
                    "nodes",
                    "x_extent_m",
                    "y_extent_m",
                    "z_extent_m",
                ]
            )
            out.writerows(rows)


if __name__ == "__main__":
    main()
