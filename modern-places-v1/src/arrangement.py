"""Compare the actual bedroom buffers after removing only their rigid motions."""

import numpy as np
from mesh import ROOT, spin, pi
from readback import read_file


def load(name):
    result = {}
    read_file(ROOT / "models" / (name + ".glb"), result, {}, [], {})
    return result


base = load("north")
stationary = []
for name in ["south", "west"]:
    second = load(name)
    assert second.keys() == base.keys()
    i = name == "west"
    changes = 0
    for key, group in base.items():
        assert group.keys() == second[key].keys()
        a = (
            [pi, pi / 2][i]
            if key
            in [
                "Bedstead",
                "Sheet",
                "Pillow",
                "Quilt",
                "Turnback",
                "FootThrow",
                "Bedside",
                "Phone",
                "Water",
                "Book",
                "Specs",
            ]
            else [3.016, 1.947][i]
            if key in ["Chair", "Jacket", "Sleeves", "BedShoes"]
            else [pi, 0][i]
            if key == "Frame"
            else 0
        )
        shift = None
        for mat, (v, f) in group.items():
            b, t = second[key][mat]
            assert np.array_equal(t, f)
            assert np.array_equal(v[:, 10:], b[:, 10:])
            d = b[:, :3] - v[:, :3] @ spin(a).T
            if shift is None:
                shift = d[0]
            assert np.max(abs(d - shift)) < 0.00001, (name, key)
            if a == 0 and key != "Frame":
                assert np.max(abs(shift)) < 1e-6
            assert np.max(abs(v[:, 3:6] @ spin(a).T - b[:, 3:6])) < 1e-5
        if np.linalg.norm(shift) > 0.01:
            changes += 1
    print(name, len(second), changes)
    assert changes >= 15
