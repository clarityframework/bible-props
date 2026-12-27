import ctypes as C, sys, time, io, os
from PIL import Image
from form import *

from math import radians

lib = (
    C.CDLL(str(ROOT / "work/light.so")) if (ROOT / "work/light.so").is_file() else None
)


def ptr(a):
    return C.c_void_p(a.ctypes.data)


bank = []


def send(k, v, f):
    v = np.ascontiguousarray(v, dtype="f")
    f = np.ascontiguousarray(f, dtype="i")
    bank.extend((v, f))
    lib.geometry(len(v), len(f), k, ptr(v), ptr(f))


def load(file, pose=0):
    raw = (ROOT / "scenes" / (file + ".glb")).read_bytes()
    L = struct.unpack_from("<I", raw, 12)[0]
    d = json.loads(raw[20 : 20 + L])

    def view(i):
        b = d["bufferViews"][i]
        off = 28 + L + b["byteOffset"]
        return memoryview(raw)[off : off + b["byteLength"]]

    def read(i):
        a = d["accessors"][i]
        b = np.frombuffer(
            view(a["bufferView"]),
            dtype={5126: "f", 5123: "H", 5125: "I", 5121: "B"}[a["componentType"]],
        )
        return b.reshape(a["count"], -1)

    for im in d.get("images", []):
        a = np.asarray(Image.open(io.BytesIO(view(im["bufferView"]))))
        bank.append(a)
        typ, end = im["name"].split("_")
        lib.texture(
            MAPS.index(typ) * 2 + (end == "normal")
            if typ in MAPS
            else (
                NAMES.index(typ) * 2 + (end == "normal")
                if typ in EXTRA
                else NAMES.index(typ)
            ),
            len(a),
            ptr(a),
        )
    for seq in d.get("animations", []):
        for ch in seq["channels"]:
            out = seq["samplers"][ch["sampler"]]["output"]
            d["nodes"][ch["target"]["node"]][ch["target"]["path"]] = read(out).reshape(
                193, -1
            )[pose]
    allnodes = defaultdict(list)
    for n in d["nodes"]:
        allnodes[n["mesh"]].append(n)
    for i, m in enumerate(d["meshes"]):
        pr = m["primitives"][0]
        a = pr["attributes"]
        k = NAMES.index(d["materials"][pr["material"]]["name"])
        p = read(a["POSITION"])
        nv = len(p)
        v = np.zeros((nv, 15), "f")

        def ungl(q):
            return q[:, [0, 2, 1]] * [1, -1, 1]

        v[:, :3] = ungl(p)
        v[:, 3:6] = ungl(read(a["NORMAL"]))
        if "targets" in pr:
            seq = pr["targets"]
            weights = allnodes[i][0]["weights"]
            for it, wt in zip(seq, weights):
                if abs(wt) > 1e-7:
                    for field, b in [("POSITION", 0), ("NORMAL", 3)]:
                        v[:, b : b + 3] += ungl(read(it[field])) * wt
            v[:, 3:6] = unit(v[:, 3:6])
        v[:, 8:11] = read(a["COLOR_0"])[:, :3] / 255.0
        if 15 <= k <= 17:
            v[:, 6:8] = read(a["TEXCOORD_0"])
        if k < 4 or k >= 19:
            v[:, 6:8] = read(a["TEXCOORD_0"])
            t = read(a["TANGENT"])
            v[:, 11:14] = ungl(t)
            v[:, 14] = t[:, 3]
        f = read(pr["indices"]).reshape(-1, 3)
        vv = []
        for n in allnodes[i]:
            b = v.copy()
            from scipy.spatial.transform import Rotation

            x, z, ny, q = n["rotation"]
            R = Rotation.from_quat([x, -ny, z, q]).as_matrix().T
            scale = V(n["scale"])[[0, 2, 1]]
            b[:, :3] = (v[:, :3] * scale) @ R + ungl(V([n["translation"]]))
            b[:, 3:6] = unit(v[:, 3:6] / scale) @ R
            b[:, 11:14] = v[:, 11:14] @ R
            vv.append(b)
        faces = (
            f.astype("i")[None, :, :]
            + nv * np.arange(len(vv), dtype="i")[:, None, None]
        ).reshape(-1, 3)
        send(k, np.vstack(vv), faces)


L = [
    [
        [0.972, -0.39, 0.16],
        [3.35, 1.74, 0.631],
        [0.326, 0.362, 0.528],
        [0.141, 0.291, 0.49],
        [1.27, 0.856, 0.572],
        0.619,
        0.000149,
    ],
    [
        [0.62, -0.98, 1.53],
        [1.79, 1.56, 1.294],
        [0.375, 0.475, 0.631],
        [0.062, 0.201, 0.479],
        [0.66, 0.79, 0.959],
        0.52,
        0.000146,
    ],
    [
        [-1, 0.314, 0.153],
        [3.71, 1.626, 0.499],
        [0.277, 0.276, 0.449],
        [0.109, 0.111, 0.319],
        [1.703, 0.651, 0.248],
        0.69,
        0.000191,
    ],
    [
        [0.215, -0.76, 1.83],
        [0.217, 0.245, 0.29],
        [0.049, 0.069, 0.132],
        [0.007, 0.012, 0.053],
        [0.125, 0.16, 0.233],
        0.624,
        0.000331,
    ],
    [
        [1, -0.19, 0.41],
        [1.7, 1.31, 0.989],
        [0.22, 0.187, 0.173],
        [0.064, 0.154, 0.287],
        [0.658, 0.68, 0.736],
        0.463,
        0.000704,
    ],
    [
        [0.974, -0.41, 0.456],
        [2.43, 1.983, 1.43],
        [0.341, 0.414, 0.584],
        [0.072, 0.193, 0.425],
        [0.74, 0.868, 0.943],
        0.672,
        0.000498,
    ],
]
L[4] = [
    [-1, 0.39, 0.32],
    [3.05, 2.51, 1.65],
    [0.541, 0.493, 0.473],
    [0.152, 0.233, 0.346],
    [1.83, 1.78, 1.53],
    0.737,
    0.008,
]
shots = {}
active = None


def setshot(names, t=0):
    if lib is None:
        raise RuntimeError("Run sh compile.sh for local rendering")
    global active
    if (names, t) == active:
        return
    lib.start()
    bank.clear()
    for file in names:
        load(file, t)
    lib.commit()
    active = names, t


def picture(key, w=768, aa=1, ao=5, t=0, mode=None):
    files, eye, target, fov, k = shots[key]
    setshot(files, t)
    if mode is not None:
        k = mode
    h = w * 9 // 16
    camera = V([*eye, *target, fov], "f")
    lib.prepare(w, h, ao, aa, int(k == 4), ptr(camera))
    return paint(w, k, aa)


def paint(w, k, aa):
    h = w * 9 // 16
    # Minimize air in the foreground, preserve aerial perspective beyond it.
    sun, solar, ambient, zen, horizon, exposure, haze = L[k]
    data = V(
        [
            *unit(V(sun)),
            *solar,
            *ambient,
            *zen,
            *horizon,
            exposure,
            haze,
            k,
            0,
            124 if k < 4 else 7,
            0.013,
        ],
        "f",
    )
    out = np.empty((h, w, 3), "B")
    lib.render(ptr(data), 2 if aa < 3 else 4, ptr(out))
    return out


if __name__ == "__main__":
    for key in sys.argv[1:]:
        im = picture(key)
        Image.fromarray(im).save(ROOT / "work" / (key + ".jpg"), quality=95)
        print(key, flush=True)
