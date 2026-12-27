"""Compare every mesh, including transparent geometry, with the immutable source."""

from collections import defaultdict
from pathlib import Path
import csv
import json
import struct
import sys
import hashlib
import numpy as np
from compare import baseline
from verify import FILES, ROOT, write


def inspect(folder):
    groups = {}
    flock = set()
    for key in FILES:
        raw = (folder / "models" / (key + ".glb")).read_bytes()
        size = struct.unpack_from("<I", raw, 12)[0]
        g = json.loads(raw[20 : 20 + size])
        nodes = defaultdict(list)
        for n in g["nodes"]:
            nodes[n["mesh"]].append(n)

        def arr(i):
            a = g["accessors"][i]
            b = g["bufferViews"][a["bufferView"]]
            start = 28 + size + b.get("byteOffset", 0) + a.get("byteOffset", 0)
            dim = {"SCALAR": 1, "VEC3": 3}[a["type"]]
            dtype = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
            return np.frombuffer(raw, dtype, a["count"] * dim, offset=start).reshape(-1, dim)

        for i, m in enumerate(g["meshes"]):
            (p,) = m["primitives"]
            kind = g["materials"][p["material"]]["name"]
            uid = key, m["name"], kind
            assert uid not in groups
            vertices = arr(p["attributes"]["POSITION"])
            indices = arr(p["indices"])
            h = hashlib.sha256(vertices.tobytes())
            h.update(indices.tobytes())
            poses = []
            for n in nodes[i]:
                poses.append([*n["translation"], *n["scale"], *n["rotation"]])
                if key == "camp" and m["name"].startswith("Wool"):
                    x, z, y = n["translation"]
                    a = 2 * np.arctan2(n["rotation"][1], n["rotation"][3])
                    flock.add(tuple(np.round([x, -y, z, np.degrees(a), n["scale"][0]], 5)))
            poses = np.array(poses)
            h.update(poses.tobytes())
            lo = np.full(3, np.inf)
            hi = -lo
            # Bounded memory even for thousands of tree instances.
            for j in range(0, len(poses), 128):
                q = poses[j : j + 128]
                a = 2 * np.arctan2(q[:, 7], q[:, 9])
                co, si = np.cos(a)[:, None], np.sin(a)[:, None]
                x, z, y = np.moveaxis(vertices[None, :, :] * q[:, None, 3:6], -1, 0)
                world = [
                    x * co + y * si + q[:, 0, None],
                    x * si - y * co - q[:, 2, None],
                    z + q[:, 1, None],
                ]
                lo = np.minimum(lo, [v.min() for v in world])
                hi = np.maximum(hi, [v.max() for v in world])
            groups[uid] = (h.hexdigest(), len(poses), len(poses) * len(indices) // 3, *np.round(hi - lo, 6))
    return groups, flock


def compare(folder):
    baseline(folder)
    old, animals = inspect(folder)
    new, now = inspect(ROOT)
    assert not now
    with open(ROOT / "animal_stand.csv") as f:
        expected = {
            tuple(np.round([float(r[k]) for k in ("x", "y", "ground_z", "yaw_deg", "scale")], 5))
            for r in csv.DictReader(f)
        }
    print("former positions", len(animals), "matched", len(expected & animals))
    assert len(animals) == 14 and animals == expected
    rows = []
    for uid in sorted(old.keys() | new.keys()):
        a = old.get(uid, ["", 0, 0, "", "", ""])
        b = new.get(uid, ["", 0, 0, "", "", ""])
        tag = "same" if a[0] == b[0] else "added" if not a[0] else "removed" if not b[0] else "changed"
        rows.append([*uid, tag, *a[1:], *b[1:]])
    write(
        "changes",
        "part mesh material geometry nodes_v1 triangles_v1 w1 d1 h1 nodes_v2 triangles_v2 w2 d2 h2",
        rows,
    )
    locked = dict(
        hills="Watershed",
        precinct="Stoa canopy",
        courts="Inner enclosure",
        ascent="Water",
        lane="Steep lane",
        court="Adjacent roof",
        camp="Camp level",
        gate="Gate leaves",
    )
    for key in FILES:
        same = {row[1] for row in rows if row[0] == key and row[3] == "same"}
        assert locked[key] in same
        print(key, len(same), ", ".join(sorted(same)[:14]))
        for tab, version in [("baseline", old), ("geometry", new)]:
            with (ROOT / (tab + ".csv")).open() as f:
                entry = next(r for r in csv.DictReader(f) if r["glb"] == key)
            assert int(entry["triangles"]) == sum(v[2] for k, v in version.items() if k[0] == key)
    print(len(rows), sum(r[3] == "same" for r in rows), "identical")


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
