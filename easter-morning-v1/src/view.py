import ctypes as C, sys, time, subprocess, io, os
from PIL import Image
from form import *

from math import radians

lib = C.CDLL(str(ROOT / "work/light.so"))


def ptr(a):
    return C.c_void_p(a.ctypes.data)


bank = []
extents = {}


def send(k, v, f):
    v = np.ascontiguousarray(v, dtype="f")
    f = np.ascontiguousarray(f, dtype="i")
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
        lib.texture(MAPS.index(typ) * 2 + (end == "normal"), len(a), ptr(a))
    allnodes = defaultdict(list)
    for ani in d.get("animations", []):
        for ch in ani["channels"]:
            if ch["target"]["path"] == "translation":
                samples = read(ani["samplers"][ch["sampler"]]["output"])
                d["nodes"][ch["target"]["node"]]["translation"] = samples[round((len(samples) - 1) * pose)]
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
        if k < 4:
            v[:, 6:8] = read(a["TEXCOORD_0"])
            t = read(a["TANGENT"])
            v[:, 11:14] = ungl(t)
            v[:, 14] = t[:, 3]
        f = read(pr["indices"]).reshape(-1, 3)
        vv = []
        for n in allnodes[i]:
            b = v.copy()
            a = 2 * np.arctan2(n["rotation"][1], n["rotation"][3])
            R = yaw(a)
            scale = V(n["scale"])[[0, 2, 1]]
            b[:, :3] = (v[:, :3] * scale) @ R + ungl(V([n["translation"]]))
            b[:, 3:6] = unit(v[:, 3:6] / scale) @ R
            b[:, 11:14] = v[:, 11:14] @ R
            vv.append(b)
        faces = (f.astype("i")[None, :, :] + nv * np.arange(len(vv), dtype="i")[:, None, None]).reshape(
            -1, 3
        )
        verts = np.vstack(vv)
        lo = np.minimum(lo, verts[:, :3].min(0))
        hi = np.maximum(hi, verts[:, :3].max(0))
        send(k, verts, faces)
    extents[file] = (hi - lo).round(6).tolist()
