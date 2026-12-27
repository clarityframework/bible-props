"""Read back glTF rotation curves and actual local positions in the moving meshes."""

from atrium import *


def clip(k):
    raw = (ROOT / "scenes" / (k + ".glb")).read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    j = json.loads(raw[20 : 20 + size])
    data = memoryview(raw)[28 + size :]

    def array(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        assert a["componentType"] == 5126
        return (
            np.frombuffer(data, "<f", v["byteLength"] // 4, v["byteOffset"])
            .reshape(a["count"], -1)
            .astype(float)
        )

    (anim,) = j["animations"]
    (link,) = anim["channels"]
    (sam,) = anim["samplers"]
    t = array(sam["input"]).ravel()
    r = Rotation.from_quat(array(sam["output"]))
    node = j["nodes"][link["target"]["node"]]
    assert link["target"]["path"] == "rotation" and len(t) == 121 and np.allclose(t, np.arange(121) / 24)
    if k == "door":
        (child,) = [j["nodes"][u] for u in node["children"] if "mesh" in j["nodes"][u]]
        (part,) = j["meshes"][child["mesh"]]["primitives"]
        v = array(part["attributes"]["POSITION"])
        (boards,) = [x for x in j["nodes"] if x["name"] == "boards"]
        plane = array(j["meshes"][boards["mesh"]]["primitives"][0]["attributes"]["POSITION"])[:, 2].max()
        frames = V([x.apply(v) + node["translation"] for x in r])
        dist = frames[:, :, 2].min(1) - plane
        contacts = np.flatnonzero(dist < 0.001)
        assert dist.min() >= 0 and contacts.tolist() == [21, 39] and dist[-1] > 0.119
        reversal = np.linalg.norm(frames[1:-1] - 0.5 * (frames[2:] + frames[:-2]), axis=2).max()
        assert reversal < 0.012
        return dict(
            knock_ticks=contacts,
            closest_mm=1000 * dist.min(),
            withdrawal_mm=1000 * dist[-1],
            max_midpoint_deviation_mm=1000 * reversal,
        )
    s = nave()
    target = V([gl(s.sun(ti)) for ti in t])
    got = r.apply([0.0, 0.0, 1.0])
    err = np.linalg.norm(target - got, axis=1).max()
    assert err < 1e-6 and (np.diff(got[:, 1]) > 0).all()
    return dict(max_dir_error=err, alt_deg=np.degrees(np.arcsin(got[[0, -1], 1])))


if __name__ == "__main__":
    a = {k: clip(k) for k in ("door", "nave")}
    print(a)
    write(ROOT / "results" / "curves.json", a)
