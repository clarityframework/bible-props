"""Decode and test BOTH GLB scenes, using a triangle BVH."""

from shoot import *
import struct, re, ctypes as C

native = C.CDLL(str(ROOT / "work/contact.so"))
ptr = lambda a: C.c_void_p(a.ctypes.data)
native.make_tree.restype = C.c_void_p
native.make_tree.argtypes = [C.c_int, C.c_void_p]


class Tree:
    def __init__(self, parts):
        self.v, self.f = merge([(v, f) for n, v, f in parts])
        self.f = self.f.astype("i")
        self.labels = np.repeat([n for n, _, _ in parts], [len(f) for n, _, f in parts])
        self.lo = self.v.min(0)
        self.hi = self.v.max(0)
        self.obj = C.c_void_p(native.make_tree(len(self.f), ptr(self.f)))
        native.refit(self.obj, ptr(self.v))

    def release(self):
        native.release(self.obj)

    def cross(self, other):
        if (self.lo > other.hi).any() or (self.hi < other.lo).any():
            return 0, []
        result = np.empty((128, 2), "i")
        n = native.audit(self.obj, other.obj, ptr(result), len(result))
        return n, sorted(set(map(str, other.labels[result[:n, 1]])))


def read(k):
    yield from blocks(ROOT / "models" / (k+".glb"))
    yield from blocks(ROOT / "models" / ("people-"+k+".glb"))


def blocks(path):
    raw = path.read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    d = json.loads(raw[20 : 20 + length])

    def data(i):
        a = d["accessors"][i]
        v = d["bufferViews"][a["bufferView"]]
        return np.frombuffer(
            raw,
            {5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]],
            count=a["count"] * (3 if a["type"] == "VEC3" else 1),
            offset=28 + length + v["byteOffset"],
        ).reshape(-1, 3)

    def xyz(a):
        return V(a)[..., [0, 2, 1]] * V([1, -1, 1])

    assert d["scene"] == 0 and set(d["scenes"][1]["nodes"]) == set(range(len(d["nodes"])))
    main = set(d["scenes"][0]["nodes"])
    for i, node in enumerate(d["nodes"]):
        m = d["meshes"][node["mesh"]]
        name = m["name"]
        p = m["primitives"][0]
        v = xyz(data(p["attributes"]["POSITION"]))
        angle = 2 * np.arctan2(*V(node["rotation"])[[1, 3]])
        v = v * V(node["scale"])[[0, 2, 1]] @ yaw(angle) + xyz(node["translation"])
        f = data(p["indices"]).astype("i")
        yield name, v.astype("f"), f, i in main, d["materials"][p["material"]]["name"]


def geometry(k):
    layout = load(k)
    players = defaultdict(list)
    objects = []
    fluids = []
    vol = []
    for name, v, f, show, mat in read(k):
        a = re.fullmatch("[PS]([0-9]{2})", name)
        assert show == (not a or int(a[1]) <= layout["normal"])
        if name.startswith("P") and a:
            players[name].append((name, v, f))
        else:
            (fluids if mat == "water" else objects).append((name, v, f))
            vol.append([k, name, mat, int(show), *v.min(0).round(5), *v.max(0).round(5)])
    trees = {n: Tree(parts) for n, parts in players.items()}
    assert len(trees) == 20
    scene = Tree(objects)
    hits = 0
    for i, (n, t) in enumerate(trees.items()):
        for peer, other in [("scene", scene), *list(trees.items())[:i]]:
            code, names = t.cross(other)
            if code:
                print(k, n, peer, code, names, flush=True)
            hits += code
    for t in [scene, *trees.values()]:
        t.release()
    return [k, len(trees), 190, len(objects), len(fluids), hits], vol


def write(name, header, rows):
    with open(ROOT / (name + ".csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


if __name__ == "__main__":
    cases = []
    objects = []
    for k in sys.argv[1:] or CATALOG:
        row, detail = geometry(k)
        cases.append(row)
        objects.extend(detail)
    assert not sum(c[-1] for c in cases)
    if not sys.argv[1:]:
        write("collisions", "scene people pair_checks solid_parts water_parts crossings", cases)
        write("objects", "scene name material regular min_x min_y min_z max_x max_y max_z", objects)
