"""Repose source figures in a common local frame."""

import numpy as np
from scipy.spatial.transform import Rotation


def extend(bag, root, add, mesh, load_glb):
    raw = np.load(root / "listening-crowd-v1/points/stand200.npz")
    for i, j in enumerate([6, 25, 64]):
        for state in [
            "bow",
            "turn",
            "hush",
            "reach",
            "laugh",
            "shock",
            "withdraw",
            "leave",
        ]:
            a = raw["profiles"][j].copy()
            pose = raw["keys"][0, j].copy()
            a[34] = 0
            a[45] = 0
            pose[1:10] = [0, 0, 0, 0, 0, 0, 0, 0.11, 0]
            pose[16:] = 0
            if state == "bow":
                pose[3] = 0.476
                pose[20] = 0.077
                pose[2] = 0.091
                a[34] = 2
            if state == "turn":
                pose[1] = -0.883
                pose[3] = 0.175
                pose[22] = -0.164
                pose[20] = -0.026
            if state == "hush":
                pose[1] = 0.212
                pose[2] = -0.093
                pose[3] = 0.193
                a[34] = 3
                pose[7] = 1.0
            if state == "reach":
                pose[1] = 0.640
                pose[2] = 0.031
                pose[3] = 0.142
                pose[22] = -0.153
                a[9] = 4
                pose[16] = 0.679
                pose[6] = 0.391
            if state == "laugh":
                pose[1] = 0.091
                pose[2] = 0.156 * (-1) ** i
                pose[3] = -0.324
                pose[18] = 1.0
                pose[6] = 0.76 + 0.164 * i
                pose[20] = -0.047
            if state == "shock":
                pose[1] = -0.151
                pose[2] = 0.074
                pose[25] = 0.978
                pose[3] = 0.177
                pose[24] = 0.798
            if state == "withdraw":
                pose[1] = -0.383
                pose[3] = 0.327
                pose[20] = -0.059
                pose[4] = -0.044
                pose[2] = 0.075
            if state == "leave":
                pose[1] = 0.356
                pose[3] = 0.215
                pose[20] = 0.052
                pose[11] -= 0.204
                pose[14] += 0.204
                pose[16] = 0.46
            v, f, p = mesh(a, pose, 1, 1, 1)
            v[:, 6:9] = v[:, 6:9] ** 0.82
            if state == "reach":
                arm = (v[:, 11] == 3) | ((v[:, 11] == 5) & (v[:, 0] > 0))
                pivot = p[7]
                u = p[11] - pivot
                vdir = np.array([0.21, 0.964, -0.154])
                r = Rotation.align_vectors(
                    vdir / np.linalg.norm(vdir), u / np.linalg.norm(u)
                )[0].as_matrix()
                v[arm, :3] = (v[arm, :3] - pivot) @ r.T + pivot
                v[arm, 3:6] = v[arm, 3:6] @ r.T
            add(state + str(i), v, f, 0.022)
    # Preserve the fold, cut and writing. Sample existing colour only at vertices.
    import io

    from PIL import Image

    g = load_glb(root / "writing-v1/assets/letter.glb", "letter")
    v = g.v[:, :9].copy()
    f = g.f.copy()
    for index in np.unique(f[:, 3]):
        p = np.unique(f[f[:, 3] == index, :3])
        tex = (
            np.asarray(Image.open(io.BytesIO(g.surfaces[index].color)).convert("RGB"))
            / 255
        )
        if index == 0:
            bag["letter_front"] = np.ascontiguousarray(np.rint(tex * 255), dtype="u1")
            bag["letter_uv"] = np.c_[v[:, 6:8], np.zeros(len(v))].astype("f")
            bag["letter_uv"][p, 2] = 1
        h, w = tex.shape[:2]
        uv = np.rint(np.clip(v[p, 6:8], 0, 1) * [w - 1, h - 1]).astype(int)
        v[p, 6:9] = tex[uv[:, 1], uv[:, 0]] ** 1.66
    f[:, 3] = 4
    add("letter", v, f, 0, False)
