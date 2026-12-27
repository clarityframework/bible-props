import ctypes as C, sys, time, subprocess, io, os
from PIL import Image
from form import *

from math import radians

lib = C.CDLL(str(ROOT / "work/light.so"))


def ptr(a):
    return C.c_void_p(a.ctypes.data)


bank = []
extents = {}
labels = []
meshes = []
parts = []


def send(k, v, f):
    v = np.ascontiguousarray(v, dtype="f")
    f = np.ascontiguousarray(f, dtype="i")
    meshes.append((v, f))
    bank.extend((v, f))
    lib.geometry(len(v), len(f), k, ptr(v), ptr(f))


def load(file, pose=0, omit=()):
    lo = np.full(3, np.inf)
    hi = -lo
    raw = (ROOT / "models" / (file + ".glb")).read_bytes()
    L = struct.unpack_from("<I", raw, 12)[0]
    d = json.loads(raw[20 : 20 + L])

    def view(i):
        b = d["bufferViews"][i]
        off = 28 + L + b["byteOffset"]
        return memoryview(raw)[off : off + b["byteLength"]]

    def read(i):
        a = d["accessors"][i]
        b = np.frombuffer(
            view(a["bufferView"]), dtype={5126: "f", 5123: "H", 5125: "I", 5121: "B"}[a["componentType"]]
        )
        return b.reshape(a["count"], -1)

    for im in d.get("images", []):
        a = np.asarray(Image.open(io.BytesIO(view(im["bufferView"]))))
        bank.append(a)
        typ, end = im["name"].split("_")
        lib.texture((MAPS + NAMES[17:]).index(typ) * 2 + (end == "normal"), len(a), ptr(a))
    allnodes = defaultdict(list)
    for n in d["nodes"]:
        allnodes[n["mesh"]].append(n)
    for i, m in enumerate(d["meshes"]):
        if m["name"] in omit:
            continue
        pr = m["primitives"][0]
        a = pr["attributes"]
        k = NAMES.index(d["materials"][pr["material"]]["name"])
        if k == 16:
            continue
        p = read(a["POSITION"])
        nv = len(p)
        v = np.zeros((nv, 15), "f")

        def ungl(q):
            return q[:, [0, 2, 1]] * [1, -1, 1]

        v[:, :3] = ungl(p)
        v[:, 3:6] = ungl(read(a["NORMAL"]))
        if "targets" in pr:
            seq = pr["targets"]
            t = pose * len(seq)
            for j in [int(t), int(t) + 1]:
                if j > 0 and j <= len(seq):
                    for field, b in [("POSITION", 0), ("NORMAL", 3)]:
                        v[:, b : b + 3] += ungl(read(seq[j - 1][field])) * (1 - abs(j - t))
            v[:, 3:6] = unit(v[:, 3:6])
        v[:, 8:11] = read(a["COLOR_0"])[:, :3] / 255.0
        if k < 4 or k >= 17:
            v[:, 6:8] = read(a["TEXCOORD_0"])
            t = read(a["TANGENT"])
            v[:, 11:14] = ungl(t)
            v[:, 14] = t[:, 3]
        f = read(pr["indices"]).reshape(-1, 3)
        nodes = allnodes[i]
        # One rotation matrix per placement. Batched transforms avoid a
        # second copy per individual roof, tree and courtyard visitor.
        rot = np.array([n["rotation"] for n in nodes])
        theta = 2 * np.arctan2(rot[:, 1], rot[:, 3])
        R = np.broadcast_to(np.eye(3), (len(nodes), 3, 3)).copy()
        R[:, 0, 0] = R[:, 1, 1] = np.cos(theta)
        R[:, 0, 1] = np.sin(theta)
        R[:, 1, 0] = -R[:, 0, 1]
        scale = np.array([n["scale"] for n in nodes])[:, None, [0, 2, 1]]
        trans = ungl(np.array([n["translation"] for n in nodes]))
        buf = np.broadcast_to(v, (len(nodes), *v.shape)).copy()
        buf[:, :, :3] = (v[:, :3] * scale) @ R + trans[:, None, :]
        buf[:, :, 3:6] = unit(v[:, 3:6] / scale) @ R
        if k < 4 or k >= 17:
            buf[:, :, 11:14] = v[:, 11:14] @ R
        faces = (
            f.astype("i")[None, :, :] + nv * np.arange(len(nodes), dtype="i")[:, None, None]
        ).reshape(-1, 3)
        verts = buf.reshape(-1, 15)
        labels.append((file, m["name"]))
        parts.append((file, m["name"], k, v, f, nodes))
        lo = np.minimum(lo, verts[:, :3].min(0))
        hi = np.maximum(hi, verts[:, :3].max(0))
        send(k, verts, faces)
    extents[file] = (hi - lo).round(6).tolist()


L = [
    [
        [1.0, -0.423, 0.354],
        [3.82, 1.773, 0.572],
        [0.278, 0.383, 0.61],
        [0.19, 0.234, 0.421],
        [1.317, 0.814, 0.619],
        0.68,
        0.00047,
    ],
    [
        [0.73, -0.716, 1.043],
        [3.16, 2.88, 2.42],
        [0.402, 0.513, 0.624],
        [0.049, 0.182, 0.397],
        [0.529, 0.713, 0.916],
        0.568,
        0.00039,
    ],
    [
        [-1.0, 0.136, 0.254],
        [3.29, 1.33, 0.467],
        [0.469, 0.45, 0.562],
        [0.102, 0.105, 0.251],
        [1.294, 0.564, 0.264],
        0.573,
        0.00068,
    ],
    [
        [0.224, -1, 0.479],
        [0.264, 0.375, 0.539],
        [0.091, 0.121, 0.202],
        [0.007, 0.012, 0.04],
        [0.077, 0.128, 0.23],
        0.715,
        0.000589,
    ],
    [
        [0.675, -0.462, 0.231],
        [1.786, 0.579, 0.178],
        [0.341, 0.318, 0.281],
        [0.037, 0.044, 0.07],
        [0.95, 0.687, 0.452],
        0.65,
        0.017,
    ],
]
shots = {}
active = None


def setshot(names, t=0):
    global active
    if (names, t) == active:
        return
    lib.start()
    bank.clear()
    labels.clear()
    meshes.clear()
    parts.clear()
    for file in names:
        load(file, t)
    lib.commit()
    active = names, t
    pts = []
    for file in names:
        path = ROOT / "lamps" / (file + ".json")
        if path.exists():
            pts.extend(json.loads(path.read_text()))
    sources = V(pts, "f")
    lib.lamps(len(sources), ptr(sources))
    plumes = V(
        [p for file in names for p in json.loads((ROOT / "lamps" / (file + "-haze.json")).read_text())],
        "f",
    )
    lib.plumes(len(plumes), ptr(plumes))
    lib.gallery(0)


def picture(key, w=768, aa=1, ao=5, t=0, mode=None):
    files, eye, target, fov, k = shots[key]
    setshot(files, t)
    if mode is not None:
        k = mode
    h = w * 9 // 16
    camera = V([*eye, *target, fov], "f")
    lib.prepare(w, h, ao, aa, 0, ptr(camera))
    return paint(w, k, aa)


def paint(w, k, aa):
    h = w * 9 // 16
    # Minimize air in the foreground, preserve aerial perspective beyond it.
    sun, solar, ambient, zen, horizon, exposure, haze = L[k]
    data = V([*unit(V(sun)), *solar, *ambient, *zen, *horizon, exposure, haze, k, 0, 18, 0.013], "f")
    out = np.empty((h, w, 3), "B")
    lib.render(ptr(data), 2 if aa < 3 else 4, ptr(out))
    return out


if __name__ == "__main__":
    for key in sys.argv[1:]:
        im = picture(key)
        Image.fromarray(im).save(ROOT / "work" / (key + ".jpg"), quality=95)
        print(key, flush=True)
