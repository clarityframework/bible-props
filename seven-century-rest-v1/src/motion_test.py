"""Read back the opening clip and test each open threshold in the geometry."""

import ctypes as ct
import json
import struct

import numpy as np

from build import INFO
from export import export
from render import ROOT, Stage, ptr
from views import SHOTS


def animation(shot):
    name = SHOTS[shot][0]
    export(shot, True)
    data = (ROOT / "out" / (shot + ".glb")).read_bytes()
    n = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20 : 20 + n])

    def read(index, k):
        acc = doc["accessors"][index]
        view = doc["bufferViews"][acc["bufferView"]]
        return np.frombuffer(
            data, dtype="<f4", count=acc["count"] * k, offset=28 + n + view["byteOffset"]
        ).reshape(-1, k)

    clip = doc["animations"][0]
    assert len(clip["channels"]) == (2 if name in ["gate", "quay"] else 1)
    for channel in clip["channels"]:
        i = channel["target"]["node"]
        node = doc["nodes"][i]
        assert channel["target"]["path"] == "rotation"
        assert node["name"].startswith("Leaf_")
        sampler = clip["samplers"][channel["sampler"]]
        times = read(sampler["input"], 1).ravel()
        q = read(sampler["output"], 4)
        angles = np.degrees(2 * np.arctan2(q[:, 1], q[:, 3])) * node["extras"]["hand"]
        assert np.allclose(np.linalg.norm(q, axis=1), 1)
        assert np.allclose(times, np.arange(97) / 24)
        assert np.allclose(angles, 55 * (1 - np.cos(np.arange(97) * np.pi / 48)), atol=0.0001)
        assert np.all(q[:, [0, 2]] == 0)
        assert angles.max() >= 109.999 and abs(angles.min()) < 0.0001
    return len(clip["channels"]) * len(times)


def crossing(loc):
    # The inner and outer faces of the masonry about the central opening.
    x, y, depth = dict(
        gate=(0, 2.0, 1.22),
        quay=(0, 4.421, 1.22),
        study=(0.62, -3.175, 0.4),
        loft=(0, -3.287, 0.4),
        citadel=(2.529, -0.5105, 0.642),
        prison=(-0.272, -2.108, 0.48),
        entry=(-0.34, -2.441, 0.4),
    )[loc]
    up = np.float32([0, 0, 1])
    forward = np.float32([0, 1, 0])
    stations = 0
    for angle in (0, 90, 110):
        a = Stage(loc, angle)

        def clear(p, d, dist):
            q = np.float32(p)
            return a.lib.visible(ptr(q), ptr(d), ct.c_float(dist))

        if angle == 0:
            for u in [-0.133, 0.071]:
                assert not clear((x + u, y - depth / 2 - 0.15, 1.024), forward, depth + 0.56), (
                    loc,
                    "closed",
                )
            continue
        for dy in np.arange(-depth / 2 - 0.311, depth / 2 + 0.511, 0.052):
            stations += 1
            for u in np.arange(-0.258, 0.26, 0.043):
                for v in [-0.106, 0, 0.106]:
                    assert clear((x + u, y + dy + v, 0.034), up, 1.666), (loc, angle, u, dy, v)
            assert clear((x, y + dy, 0.016), up, 1.684)
    return stations


if __name__ == "__main__":
    frames = stations = 0
    for i, loc in enumerate(INFO, 1):
        key = f"{i:02}a"
        assert SHOTS[key][0] == loc
        frames += animation(key)
        stations += crossing(loc)
    print("keyframes", frames, "walk stations", stations)
