from models import *


class Writer:
    def __init__(s):
        s.b = bytearray()
        s.nodes = []
        s.mats = {}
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

    def put(s, name, **attrs):
        i = s.add("nodes", dict(name=name, **attrs))
        s.nodes.append(i)
        return i

    def geometry(s, info, d=None, w=None):
        role, m, t, v, f = info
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
        s.put(nm, mesh=s.add("meshes", mesh))

    def write(s, p):
        s.j["buffers"] = [dict(byteLength=len(s.b))]
        raw = json.dumps(s.j, default=put, separators=(",", ":")).encode()
        raw += b" " * ((-len(raw)) % 4)
        with open(p, "wb") as f:
            f.write(struct.pack("<4sIII4s", b"glTF", 2, len(raw) + len(s.b) + 28, len(raw), b"JSON"))
            f.write(raw)
            f.write(struct.pack("<I4s", len(s.b), b"BIN\0"))
            f.write(s.b)


def export(p, file):
    w = Writer()
    for j, o in enumerate(p["objects"]):
        for k, (v, f, t) in enumerate(expand(o)):
            nm = ("robe_" if t[4] == 13 else "") + o["asset"] + str(j)
            w.geometry((nm, str(k), dict(rough=t[2], metal=t[3]), v, f))
    w.write(file)
