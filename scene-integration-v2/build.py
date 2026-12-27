"""Write the expanded geometry, colour and animated morph offsets. Renderer owns textile textures."""

import sys

sys.path.insert(0, "src")
from stage import *


class Writer:
    def __init__(s):
        s.b = bytearray()
        s.nodes = []
        s.mats = {}
        s.animation = {"name": "exchange", "samplers": [], "channels": []}
        s.j = dict(
            asset=dict(version="2.0"),
            scene=0,
            scenes=[dict(nodes=s.nodes)],
            nodes=[],
            meshes=[],
            materials=[],
            bufferViews=[],
            accessors=[],
        )

    def add(s, k, d):
        a = s.j[k]
        a.append(d)
        return len(a) - 1

    def accessor(s, v, target=None, limits=False):
        a = np.ascontiguousarray(v)
        t = {np.dtype(k): c for k, c in zip(("B", "H", "I", "f"), (5121, 5123, 5125, 5126))}[a.dtype]
        n = len(s.b)
        s.b.extend(a.tobytes())
        s.b.extend(bytes((-len(s.b)) % 4))
        q = dict(buffer=0, byteOffset=n, byteLength=a.nbytes)
        if target:
            q.update(target=target)
        d = dict(
            bufferView=s.add("bufferViews", q),
            count=len(a),
            componentType=t,
            type="SCALAR" if a.ndim == 1 else "VEC" + str(a.shape[1]),
        )
        if t == 5121:
            d.update(normalized=True)
        if limits:
            d.update(min=np.atleast_1d(a.min(0)), max=np.atleast_1d(a.max(0)))
        return s.add("accessors", d)

    def channel(s, n, path, values):
        if not s.animation["samplers"]:
            s.times = s.accessor(np.arange(121, dtype="f") / 24, limits=True)
        a = s.animation
        a["channels"].append(dict(sampler=len(a["samplers"]), target=dict(node=n, path=path)))
        a["samplers"].append(dict(input=s.times, output=s.accessor(values.astype("f"))))

    def put(s, name, **attrs):
        i = s.add("nodes", dict(name=name, **attrs))
        s.nodes.append(i)
        return i

    def geometry(s, info, d=None, w=None):
        role, m, t, v, f = info
        if role == "solid" and m in ("Coat", "leaves", "calf", "linen", "cloth"):
            m = (
                "surface_"
                + dict(Coat="jacketfabric", leaves="pages", calf="hide", linen="woven", cloth="sack")[m]
            )
        nm = role + "_" + m
        if nm not in s.mats:
            s.mats[nm] = s.add(
                "materials",
                dict(
                    name=nm,
                    pbrMetallicRoughness=dict(metallicFactor=t["metal"], roughnessFactor=t["rough"]),
                    doubleSided=True,
                ),
            )
        p = s.accessor(gl(v[:, :3]).astype("f"), 34962, True)
        col = s.accessor(
            np.uint8(np.clip(np.column_stack([v[:, 8:11], np.ones(len(v))]) * 255 + 0.5, 0, 255)), 34962
        )
        q = dict(
            attributes=dict(POSITION=p, COLOR_0=col),
            indices=s.accessor(f.ravel().astype("u2" if len(v) < 65535 else "u4"), 34963),
            material=s.mats[nm],
        )
        mesh = dict(primitives=[q])
        if d is not None:
            q["targets"] = [dict(POSITION=s.accessor(gl(x).astype("f"), 34962, True)) for x in d]
            mesh.update(weights=[0.0] * len(d))
        n = s.put(nm, mesh=s.add("meshes", mesh))
        if w is not None:
            s.channel(n, "weights", w.ravel())

    def write(s, p):
        if s.animation["channels"]:
            s.j["animations"] = [s.animation]
        s.j["buffers"] = [dict(byteLength=len(s.b))]
        raw = json.dumps(s.j, default=put, separators=(",", ":")).encode()
        raw += b" " * ((-len(raw)) % 4)
        with open(p, "wb") as f:
            f.write(struct.pack("<4sIII4s", b"glTF", 2, len(raw) + len(s.b) + 28, len(raw), b"JSON"))
            f.write(raw)
            f.write(struct.pack("<I4s", len(s.b), b"BIN\0"))
            f.write(s.b)


def export(s, path, at=None):
    a = Writer()
    if not hasattr(s, "batches"):
        s.batches = []
        for item in s.place:
            role, material, props, v, f = item
            if s.d["id"] in [5, 10] and material in ("soil", "ledge"):
                # Keep room-sized and distant components separate without cutting a surface.
                from scipy.sparse.csgraph import connected_components
                from scipy.sparse import coo_matrix

                edge = f[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2)
                groups, part = connected_components(
                    coo_matrix((np.ones(len(edge)), edge.T), shape=(len(v), len(v))), directed=False
                )
                block = part[f[:, 0]]
                ids = np.where(np.bincount(block)[block] > 2400, block, -1)
                for index in np.unique(ids):
                    s.batches.append((role, material, props, *subset(v, f[ids == index])))
            else:
                s.batches.append(item)
    for item in s.batches:
        a.geometry(item)
    for c in s.cast:
        if at is None:
            for item, d in zip(c.parts, c.deltas):
                a.geometry(item, d, c.track)
            for label, xyz in c.markers():
                q = gl(xyz)
                a.channel(a.put(label, translation=q[0]), "translation", q)
        else:
            for item in c.posed(at):
                a.geometry(item)
    a.write(path)


if __name__ == "__main__":
    folder = Path(sys.argv[2])
    folder.mkdir(exist_ok=True, parents=True)
    extra = Path(sys.argv[3])
    extra.mkdir(exist_ok=True, parents=True)
    for i in list(map(int, sys.argv[4:])) or range(1, 21):
        room = make(i, int(sys.argv[1]))
        file = folder / f"{i:02}.glb"
        export(room, file)
        for f in [0, 30, 60, 90, 120]:
            export(room, extra / f"{i:02}-{f:03}.glb", f)
        print(
            i,
            round(file.stat().st_size / 1e6, 2),
            [
                (np.max(abs(c.gaps[:, 1])).round(6), np.ptp(c.track, axis=0).max().round(2))
                for c in room.cast
            ],
            flush=True,
        )
