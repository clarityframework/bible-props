"""Static glTF 2.0 assembly in metres. Arrays use Z up and linear colour."""

import csv
import hashlib
import json
import struct
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parent
UP = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)


def read_table(path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save_table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def vector(v):
    if isinstance(v, str):
        v = [float(x) for x in v.split()]
    return np.asarray(v, float)


def serial(v):
    return " ".join(f"{j:.7g}" for j in v)


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-10)


def yaw(a):
    return Rotation.from_euler("z", a, degrees=True).as_matrix()


@dataclass
class Surface:
    label: str
    color: object = None
    bump: object = None
    gain: float = 1.0
    rough: float = 0.66
    metal: float = 0.0
    glow: float = 0.0


@dataclass
class Part:
    name: str
    v: np.ndarray  # XYZ, normal, UV, colour, tangent, handedness
    f: np.ndarray  # point indices and surface index
    surfaces: list
    nodes: dict  # name -> (first triangle, end triangle)
    lamps: list
    size_bytes: int = 0
    source_hash: str = ""

    @property
    def pos(self):
        return self.v[:, :3]

    @property
    def bounds(self):
        return np.array([self.pos.min(0), self.pos.max(0)])

    def place(self, xyzh, name=None):
        x, y, z, h = xyzh
        a = yaw(h)
        v = self.v.copy()
        v[:, :3] = v[:, :3] @ a.T + [x, y, z]
        for j in (3, 11):
            v[:, j : j + 3] = v[:, j : j + 3] @ a.T
        return replace(
            self,
            name=name or self.name,
            v=v,
            lamps=[(a @ p + [x, y, z]).tolist() for p in self.lamps],
        )

    def region(self, name):
        start, end = self.nodes[name]
        return self.pos[np.unique(self.f[start:end, :3])]

    def names(self, index):
        for name, (start, end) in self.nodes.items():
            if start <= index < end:
                return name
        raise KeyError(index)

    def offset(self, xyz):
        self.pos[:] += np.array(xyz)
        self.lamps = [(vector(q) + xyz).tolist() for q in self.lamps]

    def split(self, name, keep=True):
        # Independent indexed copy. The original file and the cached prototype are untouched.
        if name not in self.nodes:
            raise KeyError(name)
        filt = {}
        faces = []
        total = 0
        for k, (a, b) in self.nodes.items():
            if (k == name) == keep:
                faces.append(self.f[a:b])
                filt[k] = (total, total + b - a)
                total += b - a
        ff = np.concatenate(faces)
        ids, ff[:, :3] = np.unique(ff[:, :3], return_inverse=True)
        return replace(
            self,
            name=name if keep else self.name,
            v=self.v[ids],
            f=ff,
            nodes=filt,
            lamps=[] if keep else self.lamps,
        )


def local_matrix(node):
    if "matrix" in node:
        return vector(node["matrix"]).reshape(4, 4).T
    a = np.eye(4)
    if "rotation" in node:
        a[:3, :3] = Rotation.from_quat(node["rotation"]).as_matrix()
    a[:3, :3] *= node.get("scale", [1, 1, 1])
    a[:3, 3] = node.get("translation", [0, 0, 0])
    return a


def load_glb(
    path,
    name,
    *,
    origin=(0, 0, 0),
    scale=1,
    heading=0,
    light=1,
    omit=(),
    basis="Y",
    raw=None,
):
    if raw is None:
        raw = path.read_bytes()
    magic, version, size, n, typ = struct.unpack_from("<5I", raw)
    if (magic, version, size, typ) != (0x46546C67, 2, len(raw), 0x4E4F534A):
        raise ValueError(path)
    data = json.loads(raw[20 : 20 + n])
    buf = memoryview(raw)[28 + n :]
    if scale <= 0 or basis not in ("Y", "Z") or light <= 0:
        raise ValueError(name)
    if any("uri" in b for b in data["buffers"]):
        raise ValueError("embedded data required")

    def view(i):
        v = data["bufferViews"][i]
        o = v.get("byteOffset", 0)
        return buf[o : o + v["byteLength"]]

    def acc(i):
        a = data["accessors"][i]
        if "sparse" in a:
            raise ValueError("sparse")
        k = a["bufferView"]
        b = data["bufferViews"][k]
        dtype = np.dtype(
            {
                5126: "<f4",
                5125: "<u4",
                5123: "<u2",
                5121: "u1",
                5120: "i1",
                5122: "<i2",
            }[a["componentType"]]
        )
        m = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        t = np.ndarray(
            (a["count"], m),
            dtype,
            view(k),
            offset=a.get("byteOffset", 0),
            strides=(b.get("byteStride", m * dtype.itemsize), dtype.itemsize),
        )
        if a.get("normalized"):
            return np.maximum(t.astype("f") / np.iinfo(dtype).max, -1)
        return t

    images = {}

    def img(ref):
        if not ref:
            return None
        i = data["textures"][ref["index"]]["source"]
        if i not in images:
            info = data["images"][i]
            images[i] = bytes(view(info["bufferView"]))
        return images[i]

    mats = []
    base = []
    for m in data.get("materials", []) + [{}]:
        p = m.get("pbrMetallicRoughness", {})
        bump = m.get("normalTexture", {})
        mats.append(
            Surface(
                m.get("name", "plain"),
                img(p.get("baseColorTexture")),
                img(bump),
                bump.get("scale", 1.0),
                p.get("roughnessFactor", 1.0),
                p.get("metallicFactor", 1.0),
                max(m.get("emissiveFactor", [0])),
            )
        )
        base.append(
            np.array(p.get("baseColorFactor", [1.0, 1.0, 1.0, 1.0])[:3]) * light
        )
    cache = {}

    def mesh(j):
        if j in cache:
            return cache[j]
        vs = []
        fs = []
        nv = 0
        for pr in data["meshes"][j]["primitives"]:
            if pr.get("mode", 4) != 4:
                raise ValueError("triangles required")
            a = pr["attributes"]
            idx = pr.get("material", len(mats) - 1)
            pos = acc(a["POSITION"])
            v = np.zeros((len(pos), 15), "f")
            v[:, :3] = pos
            for key, col, dim in [
                ("NORMAL", 3, 3),
                ("TEXCOORD_0", 6, 2),
                ("COLOR_0", 8, 3),
                ("TANGENT", 11, 4),
            ]:
                if key in a:
                    v[:, col : col + dim] = acc(a[key])[:, :dim]
            if "COLOR_0" not in a:
                v[:, 8:11] = 1
            v[:, 8:11] *= base[idx]
            ind = (
                acc(pr["indices"]).reshape(-1, 3)
                if "indices" in pr
                else np.arange(len(v)).reshape(-1, 3)
            )
            if not len(ind) or ind.max() >= len(v):
                raise ValueError(j)
            f = np.empty((len(ind), 4), "i")
            f[:, :3] = ind.astype("i") + nv
            f[:, 3] = idx
            vs.append(v)
            fs.append(f)
            nv += len(v)
        cache[j] = (np.vstack(vs), np.vstack(fs))
        return cache[j]

    init = np.eye(4)
    init[:3, :3] = scale * yaw(heading) @ (UP if basis == "Y" else np.eye(3))
    init[:3, 3] = -vector(origin)
    nv = nf = 0
    nodes = []
    lamps = []
    seen = set()

    def visit(i, t):
        nonlocal nv, nf
        if i in seen:
            raise ValueError("duplicate node")
        seen.add(i)
        nd = data["nodes"][i]
        key = nd.get("name", f"node_{i}")
        if key in omit or any(q.endswith("*") and key.startswith(q[:-1]) for q in omit):
            return
        m = t @ local_matrix(nd)
        if "KHR_lights_punctual" in nd.get("extensions", {}):
            lamps.append(m[:3, 3].tolist())
        if "mesh" in nd:
            a, b = mesh(nd["mesh"])
            nodes.append((key, a, b, nv, nf, m))
            nv += len(a)
            nf += len(b)
        for child in nd.get("children", []):
            visit(child, m)

    for j in data["scenes"][data.get("scene", 0)]["nodes"]:
        visit(j, init)
    v = np.empty((nv, 15), "f")
    f = np.empty((nf, 4), "i")
    keys = {}
    for i, (k, a, b, iv, it, m) in enumerate(nodes):
        target = v[iv : iv + len(a)]
        target[:] = a
        rot = m[:3, :3]
        target[:, :3] = a[:, :3] @ rot.T + m[:3, 3]
        target[:, 3:6] = unit(a[:, 3:6] @ np.linalg.inv(rot))
        target[:, 11:14] = unit(a[:, 11:14] @ rot.T)
        faces = f[it : it + len(b)]
        faces[:] = b
        faces[:, :3] += iv
        if np.linalg.det(rot) < 0:
            faces[:, [0, 1]] = faces[:, [1, 0]]
            target[:, 14] *= -1
        if k in keys:
            k += f"#{i}"
        keys[k] = (it, it + len(b))
    if not nf or not np.isfinite(v).all():
        raise ValueError(path)
    return Part(
        name, v, f, mats, keys, lamps, len(raw), hashlib.sha256(raw).hexdigest()
    )


class Library:
    def __init__(self, root, table=ROOT / "adapters.csv"):
        self.root = Path(root)
        self.cache = {}
        self.reads = {}
        self.index = {}
        self._bytes = {}
        for row in read_table(table):
            k = row["key"]
            if k in self.index:
                raise ValueError(k)
            self.index[k] = row

    def get(self, key):
        r = self.index[key]
        path = (self.root / r["path"]).resolve()
        spec = (
            path,
            *[r[k] for k in ["origin_m", "scale", "yaw", "gain", "omit", "axis"]],
        )
        if spec not in self.cache:
            if path not in self._bytes:
                self._bytes[path] = path.read_bytes()
                self.reads[path] = self.reads.get(path, 0) + 1
            p = load_glb(
                path,
                key,
                raw=self._bytes[path],
                origin=r["origin_m"],
                scale=float(r["scale"]),
                heading=float(r["yaw"]),
                light=float(r["gain"]),
                omit=set(r["omit"].split("|")),
                basis=r["axis"],
            )

            self.cache[spec] = p
        p = self.cache[spec]
        return p if p.name == key else replace(p, name=key)
