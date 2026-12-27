from pathlib import Path
import numpy as np, json, struct
from numpy import array as V, sin, cos, pi
from scipy.spatial.transform import Rotation
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
MAPS = ["cut", "ledge", "gravel", "flax"]
NAMES = (
    MAPS
    + "plaster foliage wick basalt gold cedar clay bronze shade linen pigment water smoke lateres stucco tegula calcite mortar leaf draft soil".split()
)
X, Y, Z = np.eye(3)


def gl(p):
    return np.asarray(p)[..., [0, 2, 1]] * [1, 1, -1]


def ungl(p):
    return np.asarray(p)[..., [0, 2, 1]] * [1, -1, 1]


def unit(p):
    return p / np.maximum(np.linalg.norm(p, axis=-1, keepdims=True), 1e-12)


def yaw(angle):
    a = np.deg2rad(angle)
    return V([[cos(a), sin(a), 0], [-sin(a), cos(a), 0], [0, 0, 1]])


def put(p):
    if isinstance(p, np.ndarray):
        return p.tolist()
    if isinstance(p, np.generic):
        return p.item()
    raise TypeError(p)


def save(p, d):
    Path(p).write_text(json.dumps(d, indent=1, ensure_ascii=False, default=put) + "\n")


def makeverts(p, f, c, n=None):
    if n is None:
        a, b, d = p[f].transpose(1, 0, 2)
        m = np.cross(b - a, d - a)
        n = np.stack([np.bincount(f.ravel(), np.repeat(v, 3), minlength=len(p)) for v in m.T], 1)
        n = unit(n)
        n[(n * n).sum(1) < 0.5] = Z
    v = np.zeros((len(p), 15), "f")
    v[:, :3] = p
    v[:, 3:6] = n
    v[:, 8:11] = c
    return v


def subset(v, f):
    ids, order = np.unique(f.ravel(), return_inverse=True)
    return v[ids], order.reshape(-1, 3).astype("i")


class Read:
    def __init__(s, path):
        s.raw = Path(path).read_bytes()
        s.n = struct.unpack_from("<I", s.raw, 12)[0]
        s.j = json.loads(s.raw[20 : 20 + s.n])

    def data(s, i):
        r = s.j["bufferViews"][i]
        start = 28 + s.n + r.get("byteOffset", 0)
        return memoryview(s.raw)[start : start + r["byteLength"]]

    def array(s, i):
        q = s.j["accessors"][i]
        return np.frombuffer(
            s.data(q["bufferView"]),
            dtype={5126: "f", 5125: "I", 5123: "H", 5121: "B"}[q["componentType"]],
            offset=q.get("byteOffset", 0),
        ).reshape(q["count"], -1)

    def prim(s, pr):
        m = s.j["materials"][pr["material"]]
        a = {n: s.array(j) for n, j in pr["attributes"].items()}
        p = ungl(a["POSITION"])
        n = ungl(a["NORMAL"])
        f = s.array(pr["indices"]).reshape(-1, 3).astype("i")
        c = (
            a["COLOR_0"][:, :3] / np.iinfo(a["COLOR_0"].dtype).max
            if "COLOR_0" in a
            else V([0.401, 0.221, 0.075])
        )
        v = makeverts(p, f, c, n)
        if "TANGENT" in a:
            v[:, 6:8] = a["TEXCOORD_0"]
            v[:, 11:14] = ungl(a["TANGENT"][:, :3])
            v[:, 14] = a["TANGENT"][:, 3]
        return m["name"], v, f
