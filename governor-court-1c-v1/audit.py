"""Decode actual exported nodes and rotations. Test the full sweep with triangle BVHs."""

from build import *
import struct
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion


def read(root):
    file = (root / "court.glb").read_bytes()
    tag, ver, size, n, j = struct.unpack("<4s4I", file[:20])
    assert (tag, ver, size, j) == (b"glTF", 2, len(file), 0x4E4F534A) and size <= 45000000
    d = json.loads(file[20 : 20 + n])
    blob = file[28 + n :]

    def section(i):
        v = d["bufferViews"][i]
        return memoryview(blob)[v.get("byteOffset", 0) : v.get("byteOffset", 0) + v["byteLength"]]

    def val(i):
        a = d["accessors"][i]
        v = np.frombuffer(
            section(a["bufferView"]), {5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        )
        assert np.isfinite(v).all()
        return v.reshape(a["count"], -1)

    for im in d["images"]:
        filename = im["name"].replace("_surface", "_color") + ".png"
        assert (root / "maps" / filename).read_bytes() == section(im["bufferView"])
    geometry = {}
    for node in d["nodes"]:
        pts = []
        idx = []
        count = 0
        for primitive in d["meshes"][node["mesh"]]["primitives"]:
            v = val(primitive["attributes"]["POSITION"])
            f = val(primitive["indices"]).astype(int).reshape(-1, 3)
            assert f.max() < len(v)
            idx.append(f + count)
            pts.append(v)
            count += len(v)
        geometry[node["name"]] = np.vstack(pts), np.vstack(idx)
    animation = d["animations"][0]
    channels = {}
    for channel in animation["channels"]:
        sampler = animation["samplers"][channel["sampler"]]
        node = d["nodes"][channel["target"]["node"]]
        angles = val(sampler["output"])
        assert np.allclose(val(sampler["input"]).ravel(), np.arange(73) / 24)
        assert np.allclose(np.linalg.norm(angles, axis=1), 1)
        channels[node["name"]] = V(node["translation"]), angles
    assert len(channels) == 2
    return geometry, channels


def back(v):
    return v[:, [0, 2, 1]] * [1, -1, 1]


def tree(pts, ix):
    return BVHTree.FromPolygons(pts, ix, all_triangles=True)


def audit(folder="assets"):
    root = directory(folder)
    g, channels = read(root)
    meta = json.loads((root / "layout.json").read_bytes())
    s = make(meta["seed"])
    assert set(g) == {p.node for p in s.parts}
    total = sum(len(f) for v, f in g.values())
    pts = []
    idx = []
    n = 0
    for name, (v, f) in g.items():
        if name not in channels:
            pts.append(back(v))
            idx.append(f + n)
            n += len(v)
    static = tree(np.vstack(pts), np.vstack(idx))

    def level(x, y, above):
        hit = static.ray_cast((x, y, above), (0, 0, -1), 3)
        assert hit[0] is not None
        return hit[0].z

    marks = json.loads((root / "places.json").read_bytes())
    xyz = V([p["xyz_m"] for p in marks])
    distances = np.linalg.norm(xyz[:, None, :2] - xyz[None, :, :2], axis=2) + np.eye(len(xyz)) * 100
    assert len(xyz) == 60 and distances.min() > 0.65
    gaps = []
    for p in marks:
        x, y, z = p["xyz_m"]
        assert -7 < x < 6.59 and -13.7 < y < -4.543 and abs(x) > 1.1
        ground = level(x, y, z + 0.014)
        gaps.append(abs(z - ground))
        for u in (-0.212, 0, 0.212):
            assert level(x + u, y, 1.706) < 0.014
    assert max(gaps) < 0.00001
    steps = [level(CHAIR[0], -4.029 + 0.373 * k, 1.74) for k in range(4)]
    assert np.max(abs(np.diff(steps) - 0.158)) < 0.012
    height = level(*CHAIR[:2], 1.101) - CHAIR[2]
    assert 0.442 < height < 0.462
    heights = [level(x, -0.531, 0.28) for x in np.linspace(-1.51, 1.51, 61)]
    assert min(heights) > 0.131 and max(heights) < 0.155
    sweep = []
    worst = 0
    for j in range(73):
        leaves = []
        for name, (origin, qs) in channels.items():
            x, y, z, w = qs[j]
            rotation = V(Quaternion((w, x, y, z)).to_matrix())
            v, f = g[name]
            pos = back(origin + v @ rotation.T)
            leaf = tree(pos, f)
            hits = static.overlap(leaf)
            if hits:
                raise AssertionError((j, name, len(hits), pos[f[hits[0][1]]]))
            leaves.append(leaf)
            if j == 72:
                assert (np.abs(pos[:, 0]) > 0.94).all(), name
            expected = s.angles[name] * (j / 72) ** 2 * (3 - 2 * j / 72)
            worst = max(worst, abs(2 * atan2(y, w) - expected))
        assert not leaves[0].overlap(leaves[1]), j
        sweep.append(0)
    assert worst < 0.000002
    for seed in [2, 917, 9090]:
        other = make(seed)
        places = V([p["xyz_m"] for p in standing(other)])
        assert (
            np.min(np.linalg.norm(places[:, None, :2] - places[None, :, :2], axis=2) + np.eye(60) * 100)
            > 0.65
        )
    result = dict(
        triangles=total,
        nodes=len(g),
        samples=len(sweep),
        intersections=sum(sweep),
        max_angle_error_rad=worst,
        marks=len(xyz),
        min_separation_m=float(distances.min()),
        max_floor_error_m=max(gaps),
        tread_heights_m=steps,
        seat_height_m=float(height),
        sill_extent_m=[min(heights), max(heights)],
    )
    print(result)
    (directory("reports") / "tests.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    audit()
