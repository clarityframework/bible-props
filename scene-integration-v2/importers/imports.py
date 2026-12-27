"""Freeze local delivered inputs in small, instanced assets. No remote I/O."""

from base import *
import hashlib, sys, shutil
from io import BytesIO
from PIL import Image

base = Path(sys.argv[1])
store = ROOT / "sources"
(store / "m").mkdir(exist_ok=True)
meta = {}


def image(g, t):
    if not t:
        return None
    i = g.j["textures"][t["index"]]["source"]
    raw = g.data(g.j["images"][i]["bufferView"])
    nm = hashlib.sha256(raw).hexdigest()[:20]
    p = store / "m" / (nm + (".jpg" if bytes(raw[:2]) == bytes([255, 216]) else ".png"))
    if not p.exists():
        p.write_bytes(raw)
    return nm


def ingest(key, path, kind, other=None):
    parts = []
    data = {}
    mats = []
    entries = {}
    labels = {}
    removed = []

    def load(p, prefix):
        g = Read(p)
        j = g.j
        ids = {}

        def visit(i, M):
            node = j["nodes"][i]
            if "matrix" in node:
                A = V(node["matrix"]).reshape(4, 4).T
            else:
                A = np.eye(4)
                A[:3, :3] = Rotation.from_quat(node.get("rotation", [0, 0, 0, 1])).as_matrix() * node.get(
                    "scale", [1, 1, 1]
                )
                A[:3, 3] = node.get("translation", [0, 0, 0])
            H = M @ A
            for c in node.get("children", []):
                visit(c, H)
            if "mesh" not in node:
                return
            name = node["name"]
            if kind == "place" and (
                name.lower().startswith(("scale", "guest", "walker"))
                or key == "galilee"
                and name in "body14 look_body14 look_hair15 robe16 sandal17 look_eye24".split()
            ):
                removed.append(name.split("-")[0])
                return
            for jx, pr in enumerate(j["meshes"][node["mesh"]]["primitives"]):
                token = node["mesh"], jx
                if token not in ids:
                    mat = j["materials"][pr["material"]]
                    name_m = mat["name"]
                    q = mat.get("pbrMetallicRoughness", {})
                    rgba = q.get("baseColorFactor", [1, 1, 1, 1])
                    a = {n: g.array(s) for n, s in pr["attributes"].items()}
                    pos = a["POSITION"]
                    nv = len(pos)
                    uv = a.get("TEXCOORD_0", np.zeros((nv, 2), "f"))
                    col = a.get("COLOR_0", np.ones((nv, 3), "f"))[:, :3]
                    if col.dtype.kind == "u":
                        col = col / np.iinfo(col.dtype).max
                    col = np.clip(col * rgba[:3], 0, 1)
                    rgb = image(g, q.get("baseColorTexture"))
                    nm = image(g, mat.get("normalTexture"))
                    t = a.get("TANGENT", np.zeros((nv, 4), "f"))
                    n = a["NORMAL"]
                    for x in [n, t]:
                        if x.dtype.kind != "f":
                            raise ValueError(str(p))
                    F = g.array(pr["indices"]).reshape(-1, 3)
                    # Only distant repetitions. Keep UV and normal seams on foreground meshes.
                    if (
                        len(F) > 3300
                        and key in ("susa", "babylon", "garden")
                        and (
                            "-ox-" in name
                            or "gateway-brick-" in name
                            or name.startswith(("olive7", "fig7", "dry_grass7", "spring_grass7"))
                        )
                    ):
                        import fast_simplification as fs
                        from scipy.spatial import cKDTree

                        target = (
                            3300
                            if key == "susa"
                            else 6400
                            if key == "babylon"
                            else 10500
                            if "grass" not in name
                            else 640
                        )
                        new, F2 = fs.simplify(pos.astype("d"), F.astype("i"), target_count=target)
                        ids2 = cKDTree(pos).query(new)[1]
                        n, t, col, uv = n[ids2], t[ids2], col[ids2], uv[ids2]
                        pos, F, nv = new.astype("f"), F2, len(new)
                    k = str(len(entries))
                    ids[token] = k
                    data[k + "p"] = pos.T.copy()
                    data[k + "n"] = np.rint(np.c_[n, t] * 127).T.copy().astype("i1")
                    data[k + "u"] = uv.T.copy()
                    data[k + "c"] = np.rint(col * 255).T.copy().astype("u1")
                    data[k + "f"] = F.astype("u2" if nv < 65536 else "u4")
                    typ = (
                        ("body" if name.startswith(("form-", "Body")) else "robe")
                        if kind == "person"
                        else "solid"
                    )
                    entries[k] = [name_m, typ]
                    labels[name_m] = dict(
                        base=rgb,
                        normal=nm,
                        rough=q.get("roughnessFactor", 1),
                        metal=q.get("metallicFactor", 1),
                        alpha=rgba[3],
                    )
                if key == "garden" and "grass7-" in name and int(name.split("-")[-1]) % 4:
                    continue
                parts.append([name, ids[token], H[:3].tolist()])

        for i in j["scenes"][j.get("scene", 0)]["nodes"]:
            visit(i, np.eye(4))

    load(path, "")
    if other:
        load(other, "fit")
    if key == "garden":
        load(path.with_name("chamber.glb"), "hall")
    if key == "Kitchen":
        load(path.with_name("Hall.glb"), "side")
    d = dict(entries=entries, parts=parts, materials=labels, removed=sorted(set(removed)))
    data["layout"] = json.dumps(d, separators=(",", ":"))
    np.savez_compressed(store / (key + ".npz"), **data)
    print(
        key,
        len(parts),
        len(entries),
        sum(data[k + "p"].shape[1] for k in entries),
        len(removed),
        flush=True,
    )


seen = set()
for r in rows():
    k = r["kind"]
    key = ref(r)
    s = root(r)
    if not k in ["place", "person", "sky", "wave", "act"] or key in seen:
        continue
    if len(sys.argv) > 2 and key not in sys.argv[2:]:
        continue
    seen.add(key)
    p = base / s / r["input"].removeprefix(s + "/")
    if k in ("sky", "wave"):
        shutil.copyfile(p, store / p.name)
    elif k == "act":
        state = np.load(p)["state"]
        np.savez_compressed(store / p.name, state=state)
    else:
        ingest(key, p, k, ROOT / "work" / (key + "_fit.glb") if s.startswith("robe-") else None)
