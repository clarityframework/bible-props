"""Read the public file again. Measure transforms and the moving surfaces after export."""

from atelier import *
from verify import cuts


def read(s):
    raw = (ROOT / "assets" / (s.root + ".glb")).read_bytes()
    magic, ver, size, n, typ = struct.unpack_from("<4sIII4s", raw)
    assert (magic, ver, size, typ) == (
        b"glTF",
        2,
        len(raw),
        b"JSON",
    ) and size < 30000000
    d = json.loads(raw[20 : 20 + n])

    def get(i):
        attr = d["accessors"][i]
        v = d["bufferViews"][attr["bufferView"]]
        return np.frombuffer(
            raw,
            dtype="<f4" if attr["componentType"] == 5126 else "<u4",
            offset=28 + n + v["byteOffset"],
            count=v["byteLength"] // 4,
        )

    pieces = {}

    def vector(p):
        return V(p)[..., [0, 2, 1]] * V([1, -1, 1])

    for node in d["nodes"]:
        if "mesh" not in node:
            continue
        k = node["name"]
        g = s.groups[k]
        angle = 2 * np.arctan2(node["rotation"][1], node["rotation"][3])
        basis = rz(angle)
        assert np.allclose(basis, rz(np.deg2rad(g["yaw_deg"])))
        org = vector(node["translation"])
        assert np.allclose(org, g["at"])
        src = [a for a in s.parts if a.node == k]
        surface = []
        for p in d["meshes"][node["mesh"]]["primitives"]:
            m = d["materials"][p["material"]]["name"]
            q = get(p["attributes"]["POSITION"]).reshape(-1, 3)
            expected = np.concatenate([a.p for a in src if a.mat == m])
            actual = vector(q * node["scale"]) @ basis.T + org
            assert np.max(abs(expected - actual)) < 0.00001
            surface.append(actual[get(p["indices"]).reshape(-1, 3)])
        pieces[k] = np.concatenate(surface)
    landmarks = [n for n in d["nodes"] if "mesh" not in n]
    for mark, (key, p) in zip(landmarks, s.points, strict=True):
        assert mark["name"] == key and np.allclose(vector(mark["translation"]), p)
    assert set(s.groups) == set(pieces) and not cuts(pieces)
    if not s.wave:
        assert not d.get("animations")
        return 0
    a = d["animations"][0]
    assert {d["nodes"][c["target"]["node"]]["name"] for c in a["channels"]} == set(
        s.wave
    )
    t = get(a["samplers"][0]["input"])
    v = get(a["samplers"][0]["output"]).reshape(-1, 3)
    assert len(t) == len(v) == 121 and np.allclose(t, np.arange(121) / 24)
    bounds = {k: (p.min((0, 1)), p.max((0, 1))) for k, p in pieces.items()}

    def intersects(a, b):
        return np.all(a[0] <= b[1]) and np.all(b[0] <= a[1])

    for i, scale in enumerate(v):
        assert np.allclose(scale, [1, 1 + 0.126 * pulse(i), 1])
        pose = pieces.copy()
        for k in s.wave:
            origin = s.groups[k]["at"]
            pose[k] = (pieces[k] - origin) * scale[[0, 2, 1]] + origin
            bounds[k] = (pose[k].min((0, 1)), pose[k].max((0, 1)))
        for k in s.wave:
            for other in pose:
                if other != k and intersects(bounds[k], bounds[other]):
                    assert not cuts({k: pose[k], other: pose[other]}), (i, k, other)
    return len(t)


if __name__ == "__main__":
    from scenes import SETTINGS, make

    for name in SETTINGS:
        print(name, read(make(name)), flush=True)
