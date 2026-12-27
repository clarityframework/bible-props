"""Extract exactly the glTF primitives and texture payloads used for each view."""

import sys

sys.path.insert(0, "src")
from base import *

lake, house, pen = map(Path, sys.argv[1:])
for file in ("aula", "scribe", "shore"):
    book = Read(lake / "models" / (file + ".glb"))
    out = {}
    items = []
    indices = set()

    def add(name, material, v, f, poses):
        i = len(items)
        items.append([name, material, poses])
        out["v" + str(i)] = v
        out["f" + str(i)] = f
        indices.add(material)

    for i, m in enumerate(book.j["meshes"]):
        name = m["name"]
        poses = []
        for nd in book.j["nodes"]:
            if nd["mesh"] != i:
                continue
            x, y, z = ungl(nd["translation"])
            a = np.degrees(2 * np.arctan2(nd["rotation"][1], nd["rotation"][3]))
            if file == "shore":
                # Water-facing set. Keep the original banks and baggage, omit palace and the far side of the road.
                if not (i <= 4 or 25 <= i <= 39):
                    continue
                if 36 <= i <= 38 and (not -6 < y < 13 or -1.52 < y < 1.58):
                    continue
                if 25 <= i <= 35:
                    x -= 9.96
                    y -= 6.34
            if file == "aula" and name.startswith("Bench") and y < 7:
                continue
            if file == "scribe" and i in (4, 5, 6, 7, 8, 44, 45):
                x += 1.42
                y -= 0.37
            poses.append([[x, y, z], a, V(nd["scale"])[[0, 2, 1]]])
        if not poses:
            continue
        mat, v, f = book.prim(m["primitives"][0])
        if file == "aula":
            # Break coplanar end faces of wall and applied mouldings by setting the moulded members back.
            if i in [2, 11, 13]:
                v[:, 1] *= {2: 0.998, 11: 0.997, 13: 0.995}[i]
            if name == "Lintel":
                v[:, 1] = -18 + (v[:, 1] + 18) * 1.037
        name = (
            name.replace("Turned legs", "Turned supports")
            .replace("Bossed feet", "Bossed bases")
            .replace("Table legs", "Table supports")
        )
        if file == "shore" and name == "Hills":
            # The far shore is an open circular backdrop. Cut it to the western sector behind the lake.
            v, f = subset(v, f[v[f, 0].max(1) < -23])
        if file == "shore" and name == "Head":
            name = "Reed tip"
        if file == "scribe" and name == "Cheek":
            name = "Rack support"
        add(name, mat, v, f, poses)
    if file == "scribe":
        book2 = Read(pen / "assets/tools.glb")
        for m in book2.j["meshes"][:7]:
            k, v, f = book2.prim(m["primitives"][0])
            v[:, 8:11] = V([0.46, 0.263, 0.089]) if k == "reed" else [0.146, 0.074, 0.028]
            add("Tools " + m["name"], "cedar", v, f, [[[0.827, 0.264, 0.771], 68, [1, 1, 1]]])
    if file == "shore":
        d = Read(house / "models/Domus.glb")
        obj = next(k for k in d.j["meshes"] if k["name"] == "Rolls")
        for i, prim in enumerate(obj["primitives"]):
            k, v, f = d.prim(prim)
            print(k, len(f), v[:, :3].min(0), v[:, :3].max(0))
            f = f[v[f, 2].mean(1) < 0.39]
            if not len(f):
                continue
            v, f = subset(v, f)
            add(
                "Roll " + str(i),
                "linen" if k == "Wool" else "cedar",
                v,
                f,
                [[[-11.217, -11.515, -0.254], 0, [1, 1, 1]]],
            )
    for im in book.j["images"]:
        if im["name"].split("_")[0] in indices:
            out["tex_" + im["name"]] = np.frombuffer(book.data(im["bufferView"]), dtype="u1")
    out["inventory"] = json.dumps(items, default=put)
    print(file, len(items), sum(len(out["f" + str(i)]) * len(q[2]) for i, q in enumerate(items)), indices)
    np.savez_compressed(ROOT / "sources" / (file + ".npz"), **out)
