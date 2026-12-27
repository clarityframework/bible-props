"""Import static triangle primitives without changing their physical scale."""

from base import *
import sys
from scipy.spatial import cKDTree


def load(path, key):
    g = Read(path)
    mats = []
    data = {}

    def tex(r):
        if not r:
            return -1
        tex = g.j["textures"][r["index"]]
        k = tex["source"]
        name = f"i{k}"
        if name not in data:
            raw = g.j["images"][k]["bufferView"]
            data[name] = np.frombuffer(g.data(raw), dtype="u1")
        return k

    for node in g.j["nodes"]:
        if "mesh" not in node:
            continue
        assert not any(a in node for a in ["rotation", "translation", "matrix", "scale"])
        for q in g.j["meshes"][node["mesh"]]["primitives"]:
            m = g.j["materials"][q["material"]]
            p = m.get("pbrMetallicRoughness", {})
            a = {k: g.array(t) for k, t in q["attributes"].items()}
            f = g.array(q["indices"]).reshape(-1, 3).astype("i")
            n = len(a["POSITION"])
            v = np.zeros((n, 15), "f")
            v[:, :3] = ungl(a["POSITION"])
            v[:, 3:6] = ungl(a["NORMAL"])
            v[:, 6:8] = a.get("TEXCOORD_0", 0)
            v[:, 8:11] = p.get("baseColorFactor", [1] * 4)[:3]
            if "COLOR_0" in a:
                c = a["COLOR_0"][:, :3]
                v[:, 8:11] *= c / (np.iinfo(c.dtype).max if c.dtype.kind == "u" else 1)
            if "TANGENT" in a:
                v[:, 11:14] = ungl(a["TANGENT"][:, :3])
                v[:, 14] = a["TANGENT"][:, 3]
            if key in ["coin", "stamp", "print"] and len(f) > 2400:
                import fast_simplification as fs

                xyz, F = fs.simplify(
                    v[:, :3].astype("d") * 1000,
                    f,
                    target_count={"coin": 2900, "stamp": 11500, "print": 13400}[key],
                )
                v = v[cKDTree(v[:, :3]).query(xyz * 0.001)[1]]
                v[:, :3] = xyz * 0.001
                f = F.astype("i")
            if key == "dish":
                # Fold the entire wall cross-section back to the fracture so the two
                # surfaces stay joined. The foot and the flat base remain unchanged.
                x, y, z = v[:, :3].copy().T
                bite = np.clip((0.038 - np.abs(x + 0.0017 * np.sin(x * 316))) / 0.019, 0, 1)
                edge = bite * np.clip((-y - 0.049) / 0.031, 0, 1)
                v[:, 1] += 0.018 * edge
                v[:, 2] -= np.maximum(0, z - 0.022) * edge * 0.82
                chip = edge * np.clip((z - 0.024) / 0.007, 0, 1)
                v[:, 8:11] += (np.array([0.54, 0.235, 0.071]) - v[:, 8:11]) * (chip[:, None] * 0.8)
                from base import makeverts

                v[:, 3:6] = unit(
                    v[:, 3:6] * (1 - edge[:, None]) + makeverts(v[:, :3], f, [1, 1, 1])[:, 3:6] * edge[:, None]
                )
            if key == "print":
                v[:, 8:11] = [0.39, 0.128, 0.047]
            if key == "shoe":
                u = np.clip((v[:, 0] + 0.14) / 0.25, 0, 1)
                v[:, 2] *= 0.57 + 0.43 * np.sin(u * 3.14)
                worn = (u > 0.82) & (v[:, 1] > 0.002)
                v[worn, 8:11] = v[worn, 8:11] * 0.56 + [0.116, 0.064, 0.021]
                v[:, 8:11] *= (0.84 + 0.32 * u)[:, None]
            k = str(len(mats))
            data["v" + k] = v
            data["f" + k] = f
            mats.append(
                [
                    tex(p.get("baseColorTexture")),
                    tex(m.get("normalTexture")),
                    p.get("roughnessFactor", 0.6),
                    p.get("metallicFactor", 0),
                    m.get("name", ""),
                ]
            )
    data["info"] = json.dumps(mats)
    np.savez_compressed("data/" + key + ".npz", **data)
    print(key, sum(len(v) for x, v in data.items() if x[0] == "f"), flush=True)


if __name__ == "__main__":
    a, b, c = map(Path, sys.argv[1:4])
    for key, n in dict(
        jar="04",
        flask="05",
        dish="06",
        cup="07",
        lamp="15",
        chisel="24",
        shoe="34",
        bag="55",
        weight="31",
        spoon="09",
    ).items():
        load(a / "near" / (n + ".glb"), key)
    for key, n in dict(codex="codex", letter="letter").items():
        load(b / "assets" / (n + ".glb"), key)
    for key, n in dict(coin="denarius", stamp="matrix", print="wax").items():
        load(c / "models" / (n + ".glb"), key)
