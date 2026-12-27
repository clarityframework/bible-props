"""Cross-object triangle measurements, plus card checks on generated scene geometry."""

import ast, ctypes as C, csv
from scenes import *


def cuts(parts):
    names = list(parts)
    T = np.ascontiguousarray(np.concatenate(list(parts.values())), "d")
    offsets = np.array([0] + list(np.cumsum([len(v) for v in parts.values()])), "i")
    n = len(parts)
    hits = np.zeros((n, n), "i")
    fn = C.CDLL(str(ROOT / "libsun.so")).pairs
    fn.argtypes = [C.c_void_p, C.c_void_p, C.c_int, C.c_void_p]
    fn.restype = None
    fn(T.ctypes.data, offsets.ctypes.data, n, hits.ctypes.data)
    return [(names[i], names[j]) for i, j in zip(*np.nonzero(hits))]


def collision(s):
    pieces = {
        k: np.concatenate([p.p[p.f] for p in s.parts if p.node == k]) for k in s.groups
    }
    pairs = len(pieces) * (len(pieces) - 1) // 2
    return pairs, cuts(pieces)


def detect():
    a = Stage("probe")
    with a.item("pot"):
        a.box([0, 0, 0.5], [0.2, 0.2, 0.2], "clay")
    with a.item("figure", role="person"):
        a.oval([0.094, 0.01, 0.44], [0.051, 0.084, 0.048], "skin")
    assert collision(a)[1] == [("pot", "figure")]
    a.parts[-1].p[:, 0] += 0.2
    assert not collision(a)[1]


def test_card(name):
    d = json.loads((ROOT / (name + ".part.json")).read_text())
    call = ast.parse(d["call"], mode="eval").body
    assert d["module"] == "scenes.py" and call.func.id == "make"
    s = make(*map(ast.literal_eval, call.args))
    assert clean(card(s)) == d and d["ground"] == "ground(x,y) -> z" and "seat" not in d
    assert json.loads((ROOT / (name + ".json")).read_text()) == s.layout()
    geo = view.pack(s)
    for x, y, deg in d["stand"]:
        z = ground(x, y)
        probe = V(
            [[a, b, 0] for a in [-0.08, 0.144] for b in [-0.104, 0.104]]
            + [[0, 0, 0.82], [0, 0, 1.7]]
        )
        body = probe @ rz(np.deg2rad(deg)).T + [x, y, z]
        contact = view.trace(geo, [[p + Z * 0.219, p - Z * 0.061] for p in body[:4]])
        assert np.all(contact[:, 1] >= 0) and abs(contact[:, 0] - 0.219).max() < 0.01
        assert view.trace(geo, [[body[-2], body[-1]]])[0, 1] < 0
    cam = d["views"][0]
    p = V(cam["eye"])
    hit = view.trace(geo, [[p, p + unit(V(cam["look"]) - p) * 200]])[0]
    assert hit[1] < 0 or hit[0] > 0.25
    return s, float(hit[0]) if hit[1] >= 0 else None


if __name__ == "__main__":
    detect()
    rows = []
    for name in SETTINGS:
        s, dist = test_card(name)
        pairs, hits = collision(s)
        print(name, pairs, hits, dist, flush=True)
        rows.append([name, len(s.groups), pairs, len(hits), len(s.stand), dist])
    assert not any(row[3] for row in rows)
    with open("assembly.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("place objects pairs crossings stands view_depth_m".split())
        w.writerows(rows)


def near_contact(s, left, right, delta):
    # No penetration at rest. A displacement below a millimetre must produce
    # a proper crossing at the working edge or at the seat.
    def shape(k):
        return np.concatenate([p.p[p.f] for p in s.parts if p.node == k])

    a, b = shape(left), shape(right)

    def meets(t):
        return bool(cuts({left: a + t * delta, right: b}))

    assert not meets(0) and meets(0.00075), (s.root, left, right)
    low, high = 0, 0.00075
    for _ in range(10):
        mid = 0.5 * (low + high)
        if meets(mid):
            high = mid
        else:
            low = mid
    return [s.root, left, right, round(high * 1000, 5)]


if __name__ == "__main__":
    probes = []
    for name in ["study", "cell"]:
        s = make(name)
        probes.append(near_contact(s, "quill", "writer", -Y))
        probes.append(near_contact(s, "stool", "writer", Z))
    probes.append(near_contact(make("workshop"), "lifted-sheet", "printer", -Y))
    probes.append(near_contact(make("parcel"), "bundle", "packer", -X))
    with open("contact.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["scene", "moved", "fixed", "first_crossing_within_mm"])
        w.writerows(probes)
