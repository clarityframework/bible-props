"""Resolve an asset using just the standard library. Floor reads exported triangles with NumPy."""

from functools import lru_cache, partial
from pathlib import Path
import json, struct

root = Path(__file__).resolve().parent
floors = dict(
    arc=["Plan"],
    column=["Stone footing", "Cell floor"],
    red=["Plan"],
    white=["Plan"],
    bank=["House"],
    field=["Threshold"],
    cross=["Stepped plinth"],
    cone=["Podium"],
    gulf=["Courtyard bounds", "Chapel"],
    oasis=["House"],
    tablet=["Terrace"],
    river=["Plan"],
)


def part(name="arc"):
    if name not in {k + suffix for k in floors for suffix in ("", "-man", "-woman")}:
        raise KeyError(name)
    return root / "assets" / (name + ".glb")


@lru_cache(1)
def floor_triangles(name):
    import numpy as np

    blob = part(name).read_bytes()
    (n,) = struct.unpack_from("<I", blob, 12)
    doc = json.loads(blob[20 : 20 + n])

    def data(index):
        a = doc["accessors"][index]
        v = doc["bufferViews"][a["bufferView"]]
        return np.frombuffer(
            blob,
            dtype={5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]],
            offset=28 + n + v["byteOffset"],
            count=a["count"] * (3 if a["type"] == "VEC3" else 1),
        ).reshape(-1, 3)

    triangles = []
    for node in doc["nodes"]:
        if "mesh" not in node:continue
        mesh = doc["meshes"][node["mesh"]]
        if mesh["name"] not in ["Terrain", *floors[name]]:
            continue
        assert (
            node["scale"] == [1, 1, 1]
            and node["translation"] == [0, 0, 0]
            and node["rotation"] == [0, 0, 0, 1]
        )
        prim = mesh["primitives"][0]
        p = data(prim["attributes"]["POSITION"])[:, [0, 2, 1]] * [1, -1, 1]
        f = data(prim["indices"])
        xyz = p[f]
        if mesh["name"] == "House":
            xyz = xyz[(abs(xyz[:, :, 2]) < 1e-5).all(axis=1)]
        triangles.append(xyz)
    t = np.vstack(triangles)
    return t, t[:, :, :2].min(axis=1), t[:, :, :2].max(axis=1)


def ground(key, x, y):
    """Upper surface of terrain and walkable foundations only. Check walls separately."""
    import numpy as np

    t, lo, hi = floor_triangles(key)
    p = np.array([x, y])
    possible = ((lo <= p) & (hi >= p)).all(1)
    z = []
    for a, b, c in t[possible]:
        A = np.column_stack((b[:2] - a[:2], c[:2] - a[:2]))
        if abs(np.linalg.det(A)) < 1e-10:
            continue
        u, v = np.linalg.solve(A, p - a[:2])
        if min(u, v, 1 - u - v) >= -1e-7:
            z.append(float(a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])))
    if not z:
        raise ValueError("Outside terrain")
    return max(z)


for k in floors:
    globals()[k + "_ground"] = partial(ground, k)
