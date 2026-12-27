"""Load one GLB for the CPU renderer, cards, posed export and inspection."""

from build import *
from motion import step
import ctypes as C, struct, time
from PIL import Image

lib = C.CDLL(str(ROOT / "src/light.so"))


def ptr(a):
    return C.c_void_p(a.ctypes.data)


def metric(a):
    return V(a)[..., [0, 2, 1]] * [1, -1, 1]


class World:
    active = None

    def __init__(self, k, l=3):
        self.key = k
        self.revision = l
        start = time.perf_counter()
        self.info = desc(k)
        self.file = ROOT / "models" / (k + ".glb")
        raw = self.file.read_bytes()
        size = struct.unpack_from("<I", raw, 12)[0]
        self.doc = d = json.loads(raw[20 : 20 + size])
        self.tail = raw[20 + size :]

        def acc(i):
            a = d["accessors"][i]
            m = d["bufferViews"][a["bufferView"]]
            typ = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[a["componentType"]]
            width = {"VEC3": 3, "VEC4": 4, "SCALAR": 1}[a["type"]]
            return np.frombuffer(
                self.tail, typ, offset=8 + m["byteOffset"], count=a["count"] * width
            ).reshape(-1, width)

        tracks = self.tracks = {}
        for anim in d.get("animations", []):
            for c in anim["channels"]:
                target = c["target"]
                s = anim["samplers"][c["sampler"]]
                assert np.max(abs(acc(s["input"]).reshape(-1) - np.arange(121) / 24)) < 1e-6
                tracks[target["node"]] = (target["path"], acc(s["output"]))
        self.data = []
        self.joints = {}
        self.items = []
        self.tf = []
        lo = []
        hi = []
        for i, n in enumerate(d["nodes"]):
            if "mesh" not in n:
                self.joints[n["name"]] = metric(n["translation"])
                continue
            m = d["meshes"][n["mesh"]]
            p = m["primitives"][0]
            a = p["attributes"]
            v = np.column_stack(
                (metric(acc(a["POSITION"])), metric(acc(a["NORMAL"])), acc(a["COLOR_0"])[:, :3] / 255)
            ).astype("f")
            f = acc(p["indices"]).reshape(-1, 3).astype("i")
            ang = 2 * np.arctan2(*V(n["rotation"])[[1, 3]])
            origin = metric(n["translation"])
            mt = d["materials"][p["material"]]["name"]
            key = NAMES.index(mt)
            assert n["scale"] == [1, 1, 1]
            q = v[:, :3] @ yaw(ang) + origin
            lo.append(q.min(0))
            hi.append(q.max(0))
            self.items.append(
                dict(
                    name=n["name"],
                    material=mt,
                    origin_m=origin.tolist(),
                    yaw_deg=np.degrees(ang),
                    scale=n["scale"],
                    size_m=np.ptp(q, 0).round(6).tolist(),
                    center_m=((lo[-1] + hi[-1]) * 0.5).round(6).tolist(),
                )
            )
            self.data.append((n["name"], v, f, key))
            self.tf.append([*origin, ang, 1 if i in tracks else -1])
        self.tf = V(self.tf, "f")
        self.size = (np.max(hi, 0) - np.min(lo, 0)).round(6).tolist()
        self.set(None)
        self.load_s = time.perf_counter() - start

    def set(self, i):
        first = World.active is not self
        if first:
            lib.reset(KEYS.index(self.key))
            for name, v, f, k in self.data:
                lib.object(k, len(v), ptr(v), len(f), ptr(f), 0)
            World.active = self
        t = 4.29 if i is None else i / 24
        tf = self.tf.copy()
        if i is not None:
            for j, (mode, v) in self.tracks.items():
                if mode == "translation":
                    tf[j, :3] = metric(v[i])
                else:
                    tf[j, 3] = 2 * np.arctan2(v[i, 1], v[i, 3])
        lights = V(self.info["lamps"], "f")
        lib.update(first, ptr(tf), C.c_float(t), C.c_float(self.revision), len(lights), ptr(lights))

    def probe(self, o, d):
        p, q = V(o, "f"), V(d, "f")
        a = np.zeros(1, "f")
        idx = lib.probe(ptr(p), ptr(q), ptr(a))
        return (self.data[idx][0] if idx >= 0 else "sky", float(a[0]))

    def draw(self, w=1280, samples=3, i=None):
        self.set(i)
        a = self.info
        lens = V([*a["eye"], *a["look"], np.degrees(2 * np.arctan(18 / a["lens"]))], "f")
        out = np.empty((w * 9 // 16, w, 3), "B")
        beam = V(sun(self.key), "f")
        lib.paint(w, len(out), samples, ptr(lens), C.c_float(a["gain"]), ptr(beam), ptr(out))
        return Image.fromarray(out)

    def freeze(self, i, out):
        from copy import deepcopy

        d = deepcopy(self.doc)
        d.pop("animations")
        for j, (mode, v) in self.tracks.items():
            d["nodes"][j][mode] = v[i].tolist()
        q = json.dumps(d, separators=(",", ":")).encode()
        q += b" " * (-len(q) % 4)
        out.mkdir(parents=True, exist_ok=True)
        (out / f"{self.key}-{i:03}.glb").write_bytes(
            struct.pack("<4sIII4s", b"glTF", 2, 20 + len(q) + len(self.tail), len(q), b"JSON")
            + q
            + self.tail
        )


def make(name="doors"):
    return World(name)


def ground(x, y):
    w = World.active
    start = w.info["person"][0][2] + 0.052
    node, r = w.probe([x, y, start], -Z)
    if r > 0.189:
        raise ValueError("outside platform")
    return start - r


if __name__ == "__main__":
    for name in DYNAMIC:
        w = World(name)
        for i in (0, 20, 40, 60, 80, 100, 119):
            w.freeze(i, Path(sys.argv[1]))
