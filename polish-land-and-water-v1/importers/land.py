"""Read delivered GLBs and keep the original camera-side sectors and all original units."""

import sys

sys.path.insert(0, "src")
from base import *
from scipy.interpolate import RegularGridInterpolator

terrain, rocks, grove = map(Path, sys.argv[1:4])
for k, name, base, d in [
    ("galilee", "galilee", [-324.7, 925, 0], [1, 0.33]),
    ("jordan", "jordan", [129.5, 111, 0], [0.69, 1]),
    ("desert", "judean_desert", [11, 83, 174.72], [0.305, 1]),
]:
    r = Read(terrain / "examples" / (name + ".glb"))
    m, v, f = r.prim(r.j["meshes"][0]["primitives"][0])
    v[:, :3] -= base
    d = unit(V(d))
    # Keep contiguous cells close to the view. New samples interpolate the delivered grid.
    grid = v.reshape(474, 735, 15)
    x = grid[0, :, 0]
    y = grid[:, 0, 1]

    def focus(axis, radius, spacing):
        u = axis[(axis < -radius)]
        w = axis[(axis > radius)]
        u = u[(u > -139) | (np.arange(len(u)) % 2 == 0)]
        w = w[(w < 139) | (np.arange(len(w)) % 2 == 0) | (w == w[-1])]
        dense = axis[(axis >= -radius) & (axis <= radius)]
        q = np.unique(np.r_[np.arange(-radius, radius, spacing), dense])
        q = q[np.r_[True, np.diff(q) > 0.001]]
        return np.r_[u, q, w]

    ex = focus(x, 17.95, 0.174)
    ey = focus(y, 17.95, 0.174)
    a, b = np.meshgrid(ex, ey)
    p = np.stack([a, b], -1)
    samp = RegularGridInterpolator((y, x), grid[:, :, [2, 8, 9, 10]])((b, a)).reshape(-1, 4)
    v = np.c_[p.reshape(-1, 2), samp].astype("f")
    i = np.arange(a.size).reshape(a.shape)[:-1, :-1].ravel()
    w = len(ex)
    f = np.vstack([np.stack([i, i + 1, i + w], 1), np.stack([i + 1, i + w + 1, i + w], 1)]).astype("i")
    cent = v[f, :2].mean(1)
    dot = cent @ d
    side = abs(cent @ V([d[1], -d[0]]))
    mask = (dot + 77 > 0.613 * side) | (np.linalg.norm(cent, axis=1) < 150)
    if k == "desert":
        mask = (dot + 39 > 0.735 * side) | (np.linalg.norm(cent, axis=1) < 65)
    v, f = subset(v, f[mask])
    out = dict(land=v, faces=f, origin=base)
    print(k, len(v), len(f), flush=True)
    if k != "desert":
        m, v, f = r.prim(r.j["meshes"][1]["primitives"][0])
        v[:, :3] -= base
        v, f = subset(v, f[(v[f, :2].mean(1) @ d) > -246])
        out.update(water=v[:, :3], wet=f)
    np.savez_compressed(ROOT / "sources" / (k + ".npz"), **out)
for k in ["basalt", "chalk"]:
    r = Read(rocks / "assets" / k / "talus.glb")
    _, v, f = r.prim(r.j["meshes"][0]["primitives"][0])
    v[:, 8:11] = 1
    chart = r.j["nodes"][0]["extras"]["charts"]
    starts = V([row[0] for row in chart[::6]] + [len(v)])
    out = dict(v=v, f=f, starts=starts)
    for im, key in zip(r.j["images"], ["base", "normal"]):
        out[key] = np.frombuffer(r.data(im["bufferView"]), dtype="B")
    np.savez_compressed(ROOT / "sources" / (k + ".npz"), **out)
r = Read(grove / "assets/grove.glb")
root = next(n for n in r.j["nodes"] if n["name"] == "Olive 06")
placed = defaultdict(list)
for j in root["children"]:
    n = r.j["nodes"][j]
    placed[n["mesh"]].append(
        [
            ungl(n["translation"]),
            np.degrees(2 * np.arctan2(n["rotation"][1], n["rotation"][3])),
            V(n.get("scale", [1] * 3))[[0, 2, 1]],
        ]
    )
out = {}
idx = []
for i, poses in placed.items():
    for prim in r.j["meshes"][i]["primitives"]:
        name, v, f = r.prim(prim)
        if name == "Silver":
            continue
        out["v" + str(len(idx))] = v
        out["f" + str(len(idx))] = f
        idx.append([name, poses])
out["inventory"] = json.dumps(idx, default=put)
np.savez_compressed(ROOT / "sources" / "olive.npz", **out)
