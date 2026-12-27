"""Bake six poses and four sets of local assets. No remote resources."""

from base import *
import subprocess, sys
from scipy.spatial import cKDTree
import fast_simplification as fs


def store(key, blocks, maps=None):
    d = dict(maps or {})
    m = []
    for j, (v, f, t) in enumerate(blocks):
        d[f"v{j}"] = v.astype("f")
        d[f"f{j}"] = f.astype("i")
        m.append(t)
    d["info"] = json.dumps(m)
    np.savez_compressed("data/" + key + ".npz", **d)
    pts = np.vstack([v[:, :3] for v, f, t in blocks])
    print(key, sum(len(f) for v, f, t in blocks), pts.min(0).round(4), pts.max(0).round(4))


def actors(folder):
    text = (folder / "src/actor.hpp").read_text()
    mark = "V end=wrist+unit(wrist-elbow)*.059f;"
    assert text.count(mark) == 1
    text = text.replace(
        mark,
        """if ((a.seed==233 && side<0)||(a.seed==241 && side>0)){
       elbow={.201f*side,.235f,1.207f-(a.female?.088f:0.f)};
       wrist={.073f*side,.482f,1.121f-(a.female?.036f:0.f)};
    }
    """
        + mark,
    )
    Path("work/actor.hpp").write_text(text)
    subprocess.run(
        ["c++", "-O2", "-std=c++17", "-Iwork", "-I" + str(folder / "src"), "src/pose.cpp", "-o", "work/pose"],
        check=True,
    )
    subprocess.run(["work/pose"], check=True)
    for i, key in enumerate(["walk", "left", "right", "still", "away", "sit"]):
        u = np.fromfile(f"work/actor{i}.dat", dtype="f").reshape(-1, 3, 11)
        # Let the weight fall on the two creases, with a slight lift towards the outer edges.
        if i == 5:
            contact = (u[:, :, 10] == 1) & (np.abs(u[:, :, 2] - 0.445) < 0.00001)
            x, y, z = u[contact, :3].T
            lift = (np.abs(x) - 0.077) ** 2 + (y + 0.059) ** 2
            u[contact, 2] = 0.445 + np.minimum(0.004, 0.19 * np.maximum(0, lift - 0.000045))
        # The last 324 triangles are the new leg and torso volumes.
        from clearance import intersections

        assert not len(intersections(u[-324:, :, :3], u[u[:, 0, -1] == 1, :, :3]))
        groups = []
        for cloth in [False, True]:
            a = u[np.isin(u[:, 0, 9], [16, 23]) == cloth].reshape(-1, 11)
            p, n = np.unique(a[:, :9], axis=0, return_inverse=True)
            v = makeverts(p[:, :3], n.reshape(-1, 3), p[:, 6:9], unit(p[:, 3:6]))
            # The original renderer uses two-sided shells. Match winding to outward vertex normals.
            f = n.reshape(-1, 3)
            a, b, c = v[f, :3].transpose(1, 0, 2)
            # Radial normals along a tube end give no orientation for a flat cap.
            # Keep cap winding at those junctions.
            flip = (unit(np.cross(b - a, c - a)) * v[f, 3:6].mean(1)).sum(1) < -0.5
            f[flip] = f[flip, ::-1]
            groups.append((v, f, [-1, -1, 0.85, 0, 13 if cloth else 12]))
        store("body_" + key, groups)


def readmesh(file, key, part=None):
    g = Read(file)
    data = {}

    def tex(q):
        if not q:
            return -1
        k = g.j["textures"][q["index"]]["source"]
        data["i" + str(k)] = np.frombuffer(g.data(g.j["images"][k]["bufferView"]), dtype="u1")
        return k

    parts = []
    for node in g.j["nodes"]:
        if "mesh" not in node or (part and node.get("name") != part):
            continue
        if not part:
            assert not any(t in node for t in ["rotation", "scale", "translation"])
        for q in g.j["meshes"][node["mesh"]]["primitives"]:
            mat = g.j["materials"][q["material"]]
            p = mat.get("pbrMetallicRoughness", {})
            attrs = {k: g.array(i) for k, i in q["attributes"].items()}
            f = g.array(q["indices"]).reshape(-1, 3).astype("i")
            v = makeverts(
                ungl(attrs["POSITION"]), f, p.get("baseColorFactor", [1] * 4)[:3], ungl(attrs["NORMAL"])
            )
            if "COLOR_0" in attrs:
                c = attrs["COLOR_0"][:, :3]
                v[:, 8:11] *= c / (np.iinfo(c.dtype).max if c.dtype.kind == "u" else 1)
            if "TEXCOORD_0" in attrs:
                v[:, 6:8] = attrs["TEXCOORD_0"]
            if "TANGENT" in attrs:
                v[:, 11:14] = ungl(attrs["TANGENT"][:, :3])
                v[:, 14] = attrs["TANGENT"][:, 3]
            if key in ("wheel", "ridge", "boulder"):
                _, id, idx = np.unique(v[:, :3].round(5), axis=0, return_index=True, return_inverse=True)
                v = v[id]
                f = idx.reshape(-1)[f].astype("i")
                f = f[(np.diff(np.sort(f, axis=1), axis=1) > 0).all(1)]
                new, f = fs.simplify(
                    v[:, :3].astype("d"), f, target_count=dict(wheel=4800, ridge=1800, boulder=336)[key]
                )
                v = v[cKDTree(v[:, :3]).query(new)[1]]
                v[:, :3] = new
                v[:, 8:11] = dict(
                    wheel=[0.39, 0.32, 0.23], ridge=[0.146, 0.14, 0.116], boulder=[0.25, 0.185, 0.103]
                )[key]
                a, b, c = v[f, :3].transpose(1, 0, 2)
                keep = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-14
                v, f = subset(v, f[keep])
                t = [-1, -1, 0.86, 0, 3]
            else:
                t = [
                    tex(p.get("baseColorTexture")),
                    tex(mat.get("normalTexture")),
                    p.get("roughnessFactor", 0.7),
                    p.get("metallicFactor", 0),
                    0,
                ]
            parts.append((v, f, t))
    store(key, parts, data)


def lights(path):
    import csv

    rows = {r["local"]: r for r in csv.DictReader((path / "qa/eight.csv").open())}
    records = []
    for t, src in [("06-16", "sun"), ("17-59", "sun"), ("00-00", "moon"), ("06-16", "sun"), ("08-56", "sun")]:
        a = rows[t]
        records.append(
            dict(
                sample=t,
                source=src,
                alt_deg=float(a[src + "_alt_deg"]),
                az_deg=float(a[src + "_az_deg"]),
                beam=[float(a[src + "_" + c]) for c in "rgb"],
                angular_span_rad=np.arctan(float(a[src + "_penumbra_mm_at_1m"]) * 0.001),
            )
        )
    save("data/angles.json", records)


if __name__ == "__main__":
    a, b, c, d, e = map(Path, sys.argv[1:])
    lights(e)
    actors(a)
    for k, i in dict(jar=4, flask=5, cup=7, bread=12, lamp=15, stool=21, bag=32, amphora=61).items():
        readmesh(b / "far" / f"{i:02}.glb", k)
    readmesh(c / "scenes/garden.glb", "wheel", "Wheel")
    for k, n in [("ridge", "range"), ("boulder", "seat")]:
        readmesh(d / "assets/chalk" / (n + ".glb"), k)
