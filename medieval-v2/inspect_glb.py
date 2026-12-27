"""Re-read each stage, including the binary index buffers, after export."""

from pathlib import Path
import json, struct, hashlib, csv
import numpy as np
from build import YEARS
from joints import audit


def extract(path):
    data = path.read_bytes()
    magic, v, n, size, label = struct.unpack_from("<4s4I", data)
    assert magic == b"glTF" and v == 2 and n == len(data)
    obj = json.loads(data[20 : 20 + size])

    def get(a):
        acc = obj["accessors"][a]
        view = obj["bufferViews"][acc["bufferView"]]
        width = {"VEC3": 3, "SCALAR": 1}[acc["type"]]
        fmt = {5123: "<u2", 5125: "<u4", 5126: "<f4"}[acc["componentType"]]
        assert "byteStride" not in view
        start = size + 28 + view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        return np.frombuffer(data, fmt, count=acc["count"] * width, offset=start).reshape(-1, width)

    groups = {}
    verts = []
    tangents = 0
    materials = set()
    for node in obj["nodes"]:
        assert set(node) == {"name", "mesh"}
        group = []
        for pr in obj["meshes"][node["mesh"]]["primitives"]:
            aa = pr["attributes"]
            tangents += int("TANGENT" in aa)
            name = obj["materials"][pr["material"]]["name"]
            materials.add(name)
            pos = get(aa["POSITION"])[:, [0, 2, 1]].copy()
            pos[:, 1] *= -1
            tri = pos[get(pr["indices"]).reshape(-1, 3)]
            assert len(tri)
            group.append(tri)
            verts.append(tri)
        groups[node["name"]] = signature(np.concatenate(group))
    return np.concatenate(verts), groups, tangents, materials


def signature(t):
    p = t.reshape(-1, 3)
    return dict(
        faces=len(t),
        bounds=[float(q) for q in [*p.min(0), *p.max(0)]],
        digest=hashlib.sha256(t.tobytes()).hexdigest(),
    )


def table(name, header, rows):
    with Path("reports", name + ".csv").open("w", encoding="utf-8", newline="") as f:
        tab = csv.writer(f, lineterminator="\n")
        tab.writerow(header.split())
        tab.writerows(rows)


def sizes(a):
    if not a:
        return [""] * 4
    p = a["bounds"]
    return [a["faces"], *[round(p[j + 3] - p[j], 6) for j in range(3)]]


def baseline(folder):
    records = {}
    for k in YEARS:
        t, g, _, _ = extract(Path(folder, "glb", k + ".glb"))
        ids, pairs, _ = audit(t)
        meta = json.load(open(Path(folder, "glb", k + ".json")))
        records[k] = [signature(t), g, len(pairs), len(np.unique(ids[ids >= 0])) - 1, meta["cameras"]]
        print(k, "previous", len(pairs), records[k][3], flush=True)
    return records


def compare(root=None):
    ref = Path("reports/before.json")
    if root:
        b = baseline(root)
        if ref.exists():
            assert json.loads(ref.read_text()) == b
        else:
            ref.write_text(json.dumps(b, sort_keys=True, indent=1) + "\n")
    old = json.loads(ref.read_text())
    stages = []
    groups = []
    for k in YEARS:
        file = Path("glb", k + ".glb")
        t, g, tangents, palette = extract(file)
        assert not tangents and file.stat().st_size <= 30000000
        ids, pairs, _ = audit(t)
        components = len(np.unique(ids[ids >= 0]))
        assert len(pairs) == 0 and components == 1, (k, components, len(pairs))
        cfg = json.loads(file.with_suffix(".json").read_text())
        if k == "ward":
            assert "rouge" not in palette and "red" not in palette
        if k in ("cloister", "scriptorium", "refectory", "dormitory"):
            assert {"scriptorium.walls", "refectory.walls", "dormitory.walls", "chapel.nave"} <= set(g)
            assert {"leaf0", "leaf1"} <= palette
        if k in ("school", "merchant"):
            assert {"leaf2", "leaf3"} <= palette
        prev, prior, pairs0, free0, cameras = old[k]
        if k == "scriptorium":
            from details import SHOTS

            assert cfg["cameras"]["outside"] == list(next(t[3:] for t in SHOTS if t[1] == "east"))
            assert list(cfg["registration"]) == ["outside"]
        else:
            assert "registration" not in cfg
        for view, (eye, look, angle, setting) in cameras.items():
            a, b, c, d = cfg.get("registration", {}).get(view, cfg["cameras"][view])
            assert np.allclose([*eye, *look, angle, setting], [*a, *b, c, d], rtol=0, atol=1.0e-10), (
                k,
                view,
            )
        stages.append(
            [
                k,
                len(prior),
                len(g),
                *sizes(prev),
                *sizes(signature(t)),
                pairs0,
                len(pairs),
                free0,
                components - 1,
                file.stat().st_size,
                tangents,
            ]
        )
        for name in sorted(prior.keys() | g.keys()):
            a = prior.get(name)
            b = g.get(name)
            delta = ""
            if not a:
                status = "added"
            elif not b:
                status = "removed"
            elif a == b:
                status = "identical"
            else:
                delta = round(float(np.max(abs(np.subtract(a["bounds"], b["bounds"])))) * 1000, 6)
                status = "retained" if delta <= 1 and a["faces"] == b["faces"] else "revised"
            groups.append([k, name, status, *sizes(a), *sizes(b), delta])
        print(k, len(t), components, len(pairs), len(cameras), flush=True)
    dims = "old_faces old_w old_d old_h new_faces new_w new_d new_h "
    table(
        "comparison",
        "stage old_nodes new_nodes " + dims + "old_pairs new_pairs old_loose new_loose bytes new_tangents",
        stages,
    )
    table("parts", "stage node state " + dims + "max_extent_change_mm", groups)
    assert len(stages) == 15 and any(g[2] == "identical" for g in groups)


if __name__ == "__main__":
    import sys

    compare(*sys.argv[1:])
