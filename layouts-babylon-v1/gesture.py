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
            "up",
            "run",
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
            if state == "up":
                pose[1] = 0.091
                pose[2] = 0.156 * (-1) ** i
                pose[3] = -0.324
                pose[18] = 0.0
                pose[6] = 0.27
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
            if state == "run":
                pose[1] = 0.084
                pose[20] = 0.119
                pose[11] -= 0.309
                pose[14] += 0.269
                pose[16] = 0.886
                pose[3] = 0.197
                a[34] = 7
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
            if state == "run":
                for side in (-1, 1):
                    u = int(side == 1)
                    pivot = p[6 + u]
                    mask = (v[:, 11] == u + 2) | (
                        (v[:, 11] == 5) & (v[:, 0] * side > 0)
                    )
                    delta = p[10 + u] - pivot
                    towards = np.array(
                        [0.23 * side, side * 0.742, -0.89 if side == -1 else -0.167]
                    )
                    r = Rotation.align_vectors(
                        towards / np.linalg.norm(towards), delta / np.linalg.norm(delta)
                    )[0].as_matrix()
                    v[mask, :3] = (v[mask, :3] - pivot) @ r.T + pivot
                    v[mask, 3:6] = v[mask, 3:6] @ r.T
                v[:, 1] += 0.047 * v[:, 2] - 0.052
                v[:, 1] *= 1 + 0.063 * np.clip((0.834 - v[:, 2]) / 0.66, 0, 1)
            if state == "up":
                v[np.unique(f[f[:, 3] == 9, :3]), 6:9] = [0.421, 0.399, 0.366]
            add(state + str(i), v, f, 0.022)
