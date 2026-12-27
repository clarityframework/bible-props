from build import *
from motion import *
from PIL import Image
import ctypes as C, struct, time

lib = C.CDLL(str(ROOT / "work" / "light.so"))


def ptr(a):
    return C.c_void_p(a.ctypes.data)


KEYS = list(CASES)


def read(key):
    raw = (ROOT / "models" / (key + ".glb")).read_bytes()
    top = struct.unpack_from("<I", raw, 12)[0]
    d = json.loads(raw[20 : 20 + top])

    def acc(i):
        a = d["accessors"][i]
        view = d["bufferViews"][a["bufferView"]]
        typ = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[a["componentType"]]
        size = {"VEC3": 3, "VEC4": 4, "SCALAR": 1}[a["type"]]
        return np.frombuffer(
            raw, typ, offset=28 + top + view["byteOffset"], count=a["count"] * size
        ).reshape(-1, size)

    def metric(a):
        return V(a)[..., [0, 2, 1]] * [1, -1, 1]

    for n in d["nodes"]:
        m = d["meshes"][n["mesh"]]
        p = m["primitives"][0]
        a = p["attributes"]
        v = np.column_stack(
            [
                metric(acc(a["POSITION"])),
                metric(acc(a["NORMAL"])),
                acc(a["COLOR_0"])[:, :3] / 255,
            ]
        ).astype("f")
        f = acc(p["indices"]).reshape(-1, 3).astype("i")
        ang = 2 * np.arctan2(*V(n["rotation"])[[1, 3]])
        k = NAMES.index(d["materials"][p["material"]]["name"])
        origin = metric(n["translation"])
        if track(m["name"], 0) is None:
            v[:, :3] = v[:, :3] * V(n["scale"])[[0, 2, 1]] @ yaw(ang) + origin
            v[:, 3:6] = v[:, 3:6] @ yaw(ang)
        yield m["name"], v, f, k


def lamps(key, t):
    a = shimmer(t) if key == "visit" else opening(t) if key == "doors" else 1.0
    base = json.loads((ROOT / "data" / (key + ".json")).read_text())["lights"]
    lamp = {
        "visit": [
            [0.0, 2.307, 5.818, 1.0, 0.778, 0.39, 49 * a],
            [-2.6, -3.51, 5.27, 1.0, 0.789, 0.475, 5 + a * 9],
        ],
        "court": [
            [0, 3.08, 6.238, 1.0, 0.748, 0.416, 152],
            [-5.85, -5.0, 9.4, 1, 0.726, 0.368, 75],
            [0.07, -2.735, 0.626, 1, 0.174, 0.019, 3.91],
        ],
        "deep": [
            [-8.421, 22.0, 15.41, 1.0, 0.772, 0.475, 833],
            [9.74, 20.104, 12.411, 0.816, 0.867, 1.0, 302],
        ],
        "doors": [
            [0, 6.41, 7.37, 1, 0.717, 0.376, 833 * a],
            [-6.85, -6.0, 8.76, 0.822, 0.932, 1.0, 48],
        ],
        "six": [
            [-2.1, -3.61, 4.871, 1.0, 0.636, 0.212, 27.0],
            [0.41, 2.29, 5.473, 1, 0.69, 0.38, 40],
        ],
        "four": [
            [-3.628, -3.0, 5.97, 1, 0.576, 0.233, 22.612],
            [1.0, -0.84, 4.773, 1.0, 0.819, 0.54, 17.913],
        ],
    }
    return V(base + lamp[key], "f"), a


class World:
    """Serial renderer. Restore the C++ buffers when switching between scenes."""

    active = None

    def __init__(self, key, omit_witness=False):
        self.key = key
        self.data = [
            m for m in read(key) if not (omit_witness and m[0] == "Witness_170")
        ]
        self.time = 0.0

    def activate(self):
        if World.active is self:
            return
        lib.reset(KEYS.index(self.key))
        self.first = True
        for name, v, f, k in self.data:
            lib.object(
                k,
                len(v),
                ptr(v),
                len(f),
                ptr(f),
                int(name.startswith("Epiphany"))
                + 2 * int(name.startswith(("Flank", "Creature", "Seraph", "Wild")))
                + 4 * int(name == "Wild2"),
            )
        World.active = self

    def set(self, t):
        self.activate()
        self.time = t
        tf = []
        for name, v, f, k in self.data:
            pose = track(name, t)
            tf.append([*pose[0], *pose[1:]] if pose else [0, 0, 0, 0, -1.0])
        lights, a = lamps(self.key, t)
        table = V(tf, "f")
        lib.update(
            int(self.first),
            ptr(table),
            C.c_float(t),
            C.c_float(a),
            len(lights),
            ptr(lights),
        )
        self.first = False

    def render(self, t, eye, look, angle, gain, w=720, aa=1):
        if len(eye) != 3 or len(look) != 3 or not 0 < angle < 180 or w < 16 or aa < 1:
            raise ValueError("Invalid camera")
        self.set(t)
        lens = V([*eye, *look, angle], "f")
        out = np.empty((w * 9 // 16, w, 3), "B")
        lib.paint(w, w * 9 // 16, aa, ptr(lens), C.c_float(gain), ptr(out))
        return out

    def probe(self, eye, dir, solid=False):
        if World.active is not self:
            self.set(self.time)
        o = V(eye, "f")
        d = V(dir, "f")
        r = np.zeros(1, "f")
        fn = lib.solid_probe if solid else lib.probe
        idx = fn(ptr(o), ptr(d), ptr(r))
        return self.data[idx][0] if idx >= 0 else "sky", float(r[0])


def camera(k, t):
    u = fade(t / 6.0)
    return {
        "visit": (
            [0.137 - 0.062 * u, -10.089 + 0.119 * u, 1.879],
            [0, 1.82, 2.928],
            58,
            0.719,
        ),
        "court": (
            [-0.051 + 0.102 * u, -20.978 + 0.242 * u, 3.654 + 0.061 * u],
            [0, 2.0, 4.995],
            65,
            0.667,
        ),
        "deep": (
            [0.119 - 0.35 * u, -31.84 + 0.437 * u, 4.561 + 0.066 * u],
            [0, 0, 3.172],
            65,
            0.776,
        ),
        "doors": (
            [0.037, -19.865 + 0.097 * u, 2.387 + 0.038 * u],
            [0, 2.1, 6.023],
            72,
            0.646,
        ),
        "six": ([0.244, -14.392, 2.411], [0, 0, 2.71], 58, 0.693),
        "four": ([-3.447, -15.72, 2.73], [0, 0, 2.484], 56, 0.811),
    }[k]


def test():
    for key in sys.argv[1:] or KEYS:
        begin = time.perf_counter()
        obj = World(key)
        t = 4.82 if key in ("deep", "doors") else 3.0
        for f in [0.0, t] if key in ("doors", "deep", "visit") else [t]:
            im = obj.render(f, *camera(key, f))
            Image.fromarray(im).save(
                ROOT / "work" / (key + ("0" if not f else "") + ".jpg"), quality=94
            )
        print(key, round(time.perf_counter() - begin, 4), flush=True)


def at_rest(key):
    return 5.482 if key in ("doors", "deep") else 3.0


def make(key="visit"):
    obj = World(key)
    obj.set(at_rest(key))
    return obj


def ground(key, x, y):
    """Return the load-bearing surface at a standing mark, in metres."""
    bases = {
        "visit": "Tiles",
        "court": "Shore",
        "doors": "Steps",
        "deep": "Witness ledge",
        "six": "Bed",
        "four": "Pavement",
    }
    heights = []
    for n, v, f, _ in read(key):
        if n != bases[key]:
            continue
        pts = v[f, :3].astype(float)
        p = pts[:, 0]
        a, b = pts[:, 1] - p, pts[:, 2] - p
        den = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
        good = abs(den) > 1e-10
        den[~good] = 1
        u = ((x - p[:, 0]) * b[:, 1] - (y - p[:, 1]) * b[:, 0]) / den
        w = ((y - p[:, 1]) * a[:, 0] - (x - p[:, 0]) * a[:, 1]) / den
        select = good & (u >= -1e-7) & (w >= -1e-7) & (u + w <= 1 + 1e-7)
        heights.extend((p[:, 2] + u * a[:, 2] + w * b[:, 2])[select])
    if not heights:
        raise ValueError("No supporting surface here")
    return float(max(heights))


if __name__ == "__main__":
    test()
