"""Compare every node family with the original GLB payload, including instances."""

from pathlib import Path
from collections import defaultdict
import hashlib, struct, csv, json, sys
import numpy as np

# Model geometry which must retain the same local vertex/index values, placement and quantity.
FIXED = {
    "camp": "botany-acacia goat-hair hearth-1 flame-1 wood tether loads saddle staff water carry cart",
    "post": "botany-spring_grass wayhouse gate inspection loaded-cart "
    + " ".join("queue-" + str(j) for j in range(1, 10)),
    "ferry": "jetty ferry",
    "via": "botany-spring_grass ground pavement far-pavement milestone verge",
    "spring": "empty-well heaped-stones grave",
    "wild": "strata botany-acacia",
    "assembly": "botany-dry_grass",
    "passage": "",
    "snow": "",
}


def inventory(path):
    b = path.read_bytes()
    meta = struct.unpack_from("<I", b, 12)[0]
    doc = json.loads(b[20 : 20 + meta])

    def get(num):
        a = doc["accessors"][num]
        v = doc["bufferViews"][a["bufferView"]]
        offset = 28 + meta + v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(
            b,
            {5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]],
            count=a["count"] * (3 if a["type"] == "VEC3" else 1),
            offset=offset,
        )

    poses = defaultdict(list)
    for k in doc["nodes"]:
        if "mesh" in k:
            poses[k["mesh"]].append([k["translation"], k["rotation"], k["scale"]])
    data = {}
    for idx, m in enumerate(doc["meshes"]):
        tag = m["name"]
        n = 0
        geom = hashlib.sha256()
        lo = np.full(3, np.inf)
        hi = -lo
        parts = []
        for prim in m["primitives"]:
            p = get(prim["attributes"]["POSITION"]).reshape(-1, 3)
            f = get(prim["indices"])
            n += len(f) // 3
            for raw in (p, f):
                geom.update(raw.tobytes())
            parts.append(p)
        p = np.concatenate(parts)[:, [0, 2, 1]] * [1, -1, 1]
        for pos, q, scale in poses[idx]:
            angle = 2 * np.arctan2(q[1], q[3])
            c, s = np.cos(angle), np.sin(angle)
            loc = p * np.array(scale)[[0, 2, 1]] @ np.array(
                [[c, s, 0], [-s, c, 0], [0, 0, 1]]
            ) + np.array(pos)[[0, 2, 1]] * [1, -1, 1]
            lo = np.minimum(lo, loc.min(0))
            hi = np.maximum(hi, loc.max(0))
        data[tag] = [
            len(poses[idx]),
            n * len(poses[idx]),
            *np.round(hi - lo, 6),
            geom.hexdigest(),
            hashlib.sha256(json.dumps(poses[idx]).encode()).hexdigest(),
        ]
    return data


def compare(base=None):
    if base:
        root = Path(base)
        assert (root / "angles.py").read_bytes() == Path("angles.py").read_bytes()
        old = {k: inventory(root / "assets" / (k + ".glb")) for k in FIXED}
        Path("original.json").write_text(json.dumps(old, indent=1, sort_keys=True) + "\n")
    else:
        old = json.loads(Path("original.json").read_text())
    rows = []
    for key in FIXED:
        first = old[key]
        second = inventory(Path("assets") / (key + ".glb"))
        required = set(FIXED[key].split())
        assert required <= first.keys() & second.keys()
        for name in sorted(first.keys() | second.keys()):
            x = first.get(name, [""] * 7)
            y = second.get(name, [""] * 7)
            status = (
                "identical"
                if x == y
                else "moved"
                if x[5] == y[5]
                else "added"
                if not x[0]
                else "removed"
                if not y[0]
                else "modified"
            )
            if name in required and status != "identical":
                print("FAIL", key, name, status, x[:5], y[:5])
            rows.append([key, name, int(name in required), status, *x[:5], *y[:5]])
    with open("compare.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            "scene group fixed result old_nodes old_triangles old_x old_y old_z new_nodes new_triangles new_x new_y new_z".split()
        )
        out.writerows(rows)
    print(
        sum(row[2] for row in rows),
        "fixed,",
        sum(row[3] == "identical" for row in rows),
        "identical, total",
        len(rows),
    )
    assert all(r[3] == "identical" for r in rows if r[2])


if __name__ == "__main__":
    compare(*sys.argv[1:])
