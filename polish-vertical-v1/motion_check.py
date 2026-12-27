"""Read raw glTF sampler arrays independently and check all displayed poses."""

from pathlib import Path
import csv, struct, json
import numpy as np
from scipy.spatial.transform import Rotation
from stage import make
from src.geometry import metric, gl


def run(k):
    st = make(k)
    b = Path("models", k + ".glb").read_bytes()
    n = struct.unpack_from("<I", b, 12)[0]
    g = json.loads(b[20 : 20 + n])

    def read(ix):
        a = g["accessors"][ix]
        v = g["bufferViews"][a["bufferView"]]
        assert a["componentType"] == 5126 and "byteStride" not in v
        return np.frombuffer(
            b, offset=28 + n + v["byteOffset"], count=v["byteLength"] // 4, dtype="<f4"
        ).reshape(a["count"], -1)

    i, raw = st.runner
    (anim,) = g["animations"]
    node = g["nodes"][i]
    prop = node["name"]
    assert prop == st.mesh[i][0]
    pose = {}
    for channel in anim["channels"]:
        target = channel["target"]
        assert target["node"] == i
        sampler = anim["samplers"][channel["sampler"]]
        assert sampler.get("interpolation", "LINEAR") == "LINEAR"
        assert np.allclose(read(sampler["input"]).ravel(), np.arange(120) / 24, rtol=0, atol=1e-6)
        pose[target["path"]] = read(sampler["output"])
    for attr, target in st.anim.items():
        if attr not in pose:
            pose[attr] = np.tile(node[attr], (120, 1))
        np.testing.assert_allclose(pose[attr], target, atol=1e-6)
    human = np.vstack([v[:, :3] for n, m, v, f in st.mesh if n.startswith(("Body.", "robe."))]).copy()
    xyz = gl(raw[:, :3])
    bounds = []
    control = []
    poses = []
    for j in range(120):
        st.set(j)
        v = st.mesh[i][2][:, :3]
        rot = Rotation.from_quat(pose["rotation"][j])
        scale = pose["scale"][j] if "scale" in pose else 1.0
        np.testing.assert_allclose(metric(rot.apply(xyz * scale) + pose["translation"][j]), v, atol=1e-6)
        delta = np.maximum(human.min(0) - v.max(0), v.min(0) - human.max(0))
        bounds.append(np.linalg.norm(delta.clip(0)))
        control.append(v[v[:, 2].argmax()].copy() if k == "candle" else v.mean(0))
        poses.append(v.copy())
    assert min(bounds) > 0.01
    human_after = np.vstack([v[:, :3] for n, m, v, f in st.mesh if n.startswith(("Body.", "robe."))])
    assert np.array_equal(human, human_after)
    vel = np.linalg.norm(np.diff(poses, axis=0), axis=-1)
    err = np.linalg.norm(np.diff(poses, n=2, axis=0), axis=-1)
    assert np.ptp(control, axis=0).max() > 0.006
    assert err.max() < 0.003
    return [
        k,
        prop,
        len(control),
        round(float(min(bounds)), 6),
        round(float(np.max(vel)), 6),
        round(float(err.max()), 6),
        0,
    ]


if __name__ == "__main__":
    with open("checks/motion.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "scene moving frames min_figure_box_clearance_m max_step_m max_second_diff_m max_stationary_vertex_change_m".split()
        )
        for k in ("tomb", "candle"):
            row = run(k)
            w.writerow(row)
            print(*row)
