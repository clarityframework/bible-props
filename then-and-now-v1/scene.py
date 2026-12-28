"""Small read-only loader for the bundled static GLBs. Public frame is +Z up."""

from pathlib import Path
import json, struct
import numpy as np

ROOT = Path(__file__).resolve().parent


def load(name):
    if not isinstance(name, str) or "/" in name or "\\" in name:
        raise ValueError("Local part name required")
    path = ROOT / "models" / (name + ".glb")
    raw = path.read_bytes()
    magic, ver, size, n, tag = struct.unpack_from("<4sIII4s", raw)
    if magic != b"glTF" or ver != 2 or size != len(raw) or tag != b"JSON":
        raise ValueError("GLB 2 required")
    meta = json.loads(raw[20 : 20 + n])

    def read(a):
        v = meta["accessors"][a]
        b = meta["bufferViews"][v["bufferView"]]
        p = np.frombuffer(
            raw, "<f4", count=v["count"] * 3, offset=28 + n + b["byteOffset"]
        ).reshape(-1, 3)
        return p[:, [0, 2, 1]] * np.float32([1, -1, 1])

    items = []
    for mesh in meta["meshes"]:
        for prim in mesh["primitives"]:
            assert "indices" not in prim
            items.append(
                (
                    meta["materials"][prim["material"]]["name"],
                    read(prim["attributes"]["POSITION"]).reshape(-1, 3, 3),
                )
            )
    return dict(name=name, path=path, triangles=items, meta=meta)


def ground(part, x, y):
    """Highest ground at a designated standing patch. Not a pathfinding function."""
    z = -np.inf
    for key, tr in part["triangles"]:
        if key.split("_")[-1] in {"Field", "Stone", "Soil", "Marble", "Brick"}:
            xy = tr[:, :, :2]
            test = (
                (xy[:, :, 0].min(1) <= x)
                & (xy[:, :, 0].max(1) >= x)
                & (xy[:, :, 1].min(1) <= y)
                & (xy[:, :, 1].max(1) >= y)
            )
            for a, b, c in tr[test]:
                ab = b - a
                ac = c - a
                M = np.stack((ab[:2], ac[:2]), 1)
                if abs(np.linalg.det(M)) < 1e-11:
                    continue
                u, v = np.linalg.solve(M, [x - a[0], y - a[1]])
                if min(u, v, 1 - u - v) >= -1.0e-6:
                    z = max(z, float(a[2] + u * ab[2] + v * ac[2]))
    if not np.isfinite(z):
        raise ValueError("No supporting face here")
    return z
