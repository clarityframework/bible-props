"""Capture actual poses and coloured actor triangles from two delivered data sets."""

from pathlib import Path
import numpy as np, ctypes as C, sys
from scipy.spatial.transform import Rotation

p = Path("sources/figures")
lib = C.CDLL("./work/talk.so")


def ptr(a):
    return C.c_void_p(a.ctypes.data)


v = np.zeros((500000, 7), "f")
f = np.zeros((500000, 4), "i")
sz = np.zeros(2, "i")
phi = np.arange(64) * np.pi / 32
fold = np.array(
    [
        0.011 * np.sin(13 * phi + np.arange(17)[:, None] / 16 * 3.2 + i * 4)
        + 0.006 * np.sin(19 * phi - 5 * np.arange(17)[:, None] / 16 + i)
        for i in range(2)
    ],
    "f",
)
a = np.load(Path(sys.argv[1]) / "points/tell.npz", allow_pickle=False)
for i, j in [(0, 72), (1, 72)]:
    cast, state, mode = [np.ascontiguousarray(a[k]) for k in ("cast", "state", "modes")]
    lib.emit(ptr(cast), ptr(state[j]), ptr(fold), ptr(mode), i, ptr(v), ptr(f), ptr(sz))
    assert sz.max() < 500000
    t = f[: sz[1]]
    out = {}
    for mat in np.unique(t[:, 3]):
        if mat in [18, 19]:
            continue
        faces = t[t[:, 3] == mat, :3]
        faces = faces[v[faces[:, 0], 6] != 6]
        for head in [False, True]:
            ishead = (v[faces[:, 0], 6] == 0) & (mat != 16) & (v[faces, 2].mean(1) > 1.35)
            sel = faces[ishead == head]
            if not len(sel):
                continue
            ids, fs = np.unique(sel.ravel(), return_inverse=True)
            g = (
                ("look_" if head else "")
                + {14: "body", 15: "hair", 16: "robe", 17: "sandal", 23: "robe_trim", 24: "eye"}.get(
                    mat, "robe"
                )
                + str(mat)
            )
            out[g + "_p"] = v[ids, :3].copy()
            out[g + "_c"] = v[ids, 3:6].copy()
            out[g + "_f"] = fs.reshape(-1, 3).astype("i")
            print(g, len(sel), v[ids, :3].min(0).round(3), v[ids, :3].max(0).round(3))
    q = a["points"][:, i] - [*cast[i, :2], 0]
    out["tracking"] = q @ Rotation.from_euler("z", cast[i, 2]).as_matrix().T
    out["id"] = a["labels"]
    out["bow"] = state[:, i, :4]
    np.savez_compressed(p / f"speech{i}.npz", **out)
z = np.load(Path(sys.argv[2]) / "points/hall80.npz")
np.savez_compressed(p / "audience.npz", xyz=z["xyz"][:121, :24, :8])
