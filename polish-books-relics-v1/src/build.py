"""Combine existing components and pose a single wrist. Requires the source folders."""

import argparse, sys, os, io, json
from pathlib import Path
from math import pi, cos, sin
import numpy as np
from PIL import Image
from mesh import ROOT, MATS, IMAGES, parts, save, unit, spin, collect
from readback import decode
import views

for folder in ("HAND", "TYPE", "WEAVE"):
    sys.path.append(os.environ[folder])
from export import scene
from props import furnished
import surfaces
import drape

V = np.asarray
Z = 0.063
D = pi / 180
OUT = ROOT / "out"
R = 0
table = []


def normals(p, f):
    a, b, c = p[f].transpose(1, 0, 2)
    v = np.zeros_like(p)
    raw = np.cross(b - a, c - a)
    for j in range(3):
        np.add.at(v, f[:, j], raw)
    n = unit(v)
    n[np.linalg.norm(n, axis=1) < 0.99] = [0, 0, 1]
    return n


def put(name, mat, p, n, uv, col, f):
    parts[name][mat].append(
        (*[np.asarray(x, "f") for x in (p, n, uv, col)], f.astype("i"))
    )


def png(a):
    b = io.BytesIO()
    Image.fromarray(np.uint8(np.clip(a + 0.5, 0, 255))).save(
        b, format="PNG", compress_level=3
    )
    return ("image/png", b.getvalue())


def record(group, src, keys, xyz, yaw, scale, comment=""):
    pts = []
    for k in keys:
        for items in parts[k].values():
            pts.append(collect(items)[0])
    p = np.vstack(pts).astype(float)
    lo, hi = p.min(0), p.max(0)
    table.append(
        dict(
            group=group,
            source=src,
            nodes=keys,
            anchor_m=list(xyz),
            yaw_deg=yaw,
            scale=scale,
            bounds_m=[lo.round(8).tolist(), hi.round(8).tolist()],
            size_m=(hi - lo).round(8).tolist(),
            note=comment,
        )
    )


def take(group, repo, path, only, x, y, yaw, scale=1, foot=Z, rename=None):
    # AABB centre in plan, lowest point in Z, as the placement origin.
    nodes, mats, tex = decode(Path(os.environ[repo]) / path, library=True)
    if group == "Codex":
        nodes["Turning_leaf"] = decode(OUT / "turned.glb", library=True)[0][
            "Turning_leaf"
        ]
    if only:
        nodes = {k: nodes[k] for k in only.split()}
    q = np.vstack([v[:, :3] for data in nodes.values() for v, f in data.values()])
    org = (q.min(0) + q.max(0)) / 2
    org[2] = q[:, 2].min()
    keys = []
    for key, materials in nodes.items():
        name = group + "_" + (rename or key)
        keys.append(name)
        for k, (v, f) in materials.items():
            mk = group + "_" + k
            if k == "leaf":
                mk = group + "_Vellum"
            a, b, _, rough, metal = mats[k]
            if mk not in MATS:
                if R >= 1:
                    rough = {"Signet": 0.408, "Impression": 0.305, "Coin": 0.489}.get(
                        group, rough
                    )
                MATS[mk] = (mk, 1, rough, metal)
                IMAGES[mk + "_color"] = tex[a]
                IMAGES[mk + "_normal"] = tex[b]
                if R >= 3 and group == "Coin":
                    from finish import patina

                    silver, marks = patina(v)
                    IMAGES[mk + "_color"] = png(silver)
                    IMAGES[mk + "_normal"] = png(marks)
                if R >= 3 and k == "wax0_0":
                    black = np.array(
                        Image.open(io.BytesIO(tex[a][1])).convert("RGB")
                    ).astype("f")
                    y0, x0 = np.mgrid[: len(black), : black.shape[1]]
                    pigment = np.clip(1 - (black[:, :, 0] - 24) / 55, 0, 1)
                    drag = (
                        0.6
                        + 0.38 * np.sin(0.017 * x0 + 0.035 * y0)
                        + 0.21 * np.cos(0.077 * y0 - 0.012 * x0)
                    )
                    black += (
                        np.maximum(0.06, drag[:, :, None])
                        * pigment[:, :, None]
                        * [34, 21, 10]
                    )
                    black *= np.array([0.889, 0.956, 0.988])
                    IMAGES[mk + "_color"] = png(black)
            if R >= 1 and group in ("Coin", "Signet", "Impression"):
                # Retain the high curvature of the engraving and its UV seams.
                import meshoptimizer as mo
                from meshoptimizer._loader import lib
                import ctypes as ct

                P = ct.c_void_p
                S = ct.c_size_t
                lib.meshopt_simplifyWithAttributes.argtypes = [
                    P,
                    P,
                    S,
                    P,
                    S,
                    S,
                    P,
                    S,
                    P,
                    S,
                    P,
                    S,
                    ct.c_float,
                    ct.c_uint,
                    P,
                ]
                lib.meshopt_simplifyWithAttributes.restype = S
                idx = np.ascontiguousarray(f.ravel(), "I")
                out = np.empty_like(idx)
                attr = np.ascontiguousarray(v[:, [3, 4, 5, 10, 11, 12, 13, 14]], "f")
                count = mo.simplify_with_attributes(
                    out,
                    idx,
                    np.ascontiguousarray(v[:, :3], "f"),
                    attr,
                    np.float32([0.004] * 3 + [0.010] * 2 + [0.003] * 3),
                    options=mo.SIMPLIFY_LOCK_BORDER,
                    target_index_count={
                        "Coin": 14000,
                        "Signet": 26000,
                        "Impression": 23400,
                    }[group]
                    * 3,
                    target_error=0.0022,
                )
                ix, ff = np.unique(out[:count], return_inverse=True)
                v, f = v[ix], ff.reshape(-1, 3)
            p = (v[:, :3] - org) * scale @ spin(yaw * D).T + [x, y, foot + 0.000014]
            n = unit(v[:, 3:6] / scale @ spin(yaw * D).T)
            rgb = v[:, 12:15].copy()
            if R >= 3 and group == "Coin":
                v[:, 10:12] = 0.5 + v[:, :2] / [0.0265, -0.0265]
            if R >= 3 and key in ("Left", "Right", "Turning_leaf"):
                # One continuous displacement on the two skins and the edge.
                sx, sy = v[:, 0], v[:, 1]
                # Lower the two open sheets onto the gatherings and attach the
                # returning page at the inner edge of the right sheet.
                across = sx * scale
                if key == "Turning_leaf":
                    pull = 0.00111 * np.exp(-np.square(across / 0.026))
                    p[:, :2] += pull[:, None] * spin(yaw * D)[:2, 0]
                drop = {"Left": 0.002458, "Right": 0.002578, "Turning_leaf": 0.003579}[
                    key
                ]
                p[:, 2] -= drop + 0.001078 * np.exp(-np.square(across / 0.041))
                xedge = np.exp(
                    -np.square(
                        (abs(sx) - (0.071 if key == "Turning_leaf" else 0.142)) / 0.026
                    )
                )
                yedge = np.exp(-np.square((abs(sy) - 0.096) / 0.013))
                p[:, 2] += (
                    xedge * yedge * (0.00265 + 0.00184 * np.sin(148 * sx + 85 * sy))
                )
                p[:, 1] += yedge * (
                    0.00038 * np.sin(229 * sx) + 0.00019 * np.cos(581 * sx)
                )
                nn = normals(p, f)
                sign = np.where((n * nn).sum(1) < 0, -1, 1)
                n = unit(0.35 * n + 0.65 * nn * sign[:, None])
            if R >= 2 and group == "Coin":
                z = v[:, 2]
                delta = np.clip((z - 0.0024) / 0.00056, -0.06, 1.0)
                top = z > 0.00229
                # Raise the existing relief. Keep the original diameter and rim.
                p[:, 2] += np.where(top, 0.00044 * delta, 0.0)
                n2 = normals(p, f)
                n2[n2[:, 2] < 0] *= -1
                n[top] = unit(0.34 * n[top] + 0.66 * n2[top])
                wear = np.clip(
                    0.11
                    + 0.59 * np.abs(n[:, 1])
                    + 0.48 * np.abs(n[:, 0])
                    + 0.28 * delta,
                    0.09,
                    0.82,
                )
                rgb = rgb * (0.44 + 0.39 * wear[:, None])
            if R >= 2 and group == "Signet":
                rgb *= [0.46, 0.52, 0.63]
            if R >= 2 and k.startswith("codex"):
                u, w = v[:, 10], v[:, 11]
                dist = np.minimum.reduce([u, 1 - u, w, 1 - w])
                rim = np.exp(-43 * dist) * (0.74 + 0.09 * np.sin(64 * u + 71 * w))
                dirt = np.exp(-((u - 0.06) ** 2 + (w - 0.845) ** 2) / 0.013) + np.exp(
                    -((u - 0.923) ** 2 + (w - 0.102) ** 2) / 0.037
                )
                rgb *= (
                    1
                    - rim[:, None] * np.float32([0.302, 0.428, 0.57])
                    - dirt[:, None] * np.float32([0.09, 0.13, 0.201])
                )
            if R >= 1 and group == "Impression":
                rgb *= np.float32(
                    [0.908, 1.324, 1.61] if R >= 3 else [1.23, 1.59, 1.76]
                )

            put(name, mk, p, n, v[:, 10:12], rgb, f)
    record(
        group,
        repo + "/" + path,
        keys,
        [x, y, foot + 0.000014],
        yaw,
        scale,
        "local XY box centre, min Z. Codex uses the turned leaf exported at 0.31.",
    )


def fibres():
    plan = json.loads((OUT / "flax.maps/plan.json").read_text())
    t = np.array(Image.open(OUT / "flax.maps/yarn.png")).astype("f") / 255
    off = (t[:, :, :2] - 0.5) * 0.75
    off[:, :, 1] *= -1
    n = np.dstack((off, np.sqrt(1 - (off**2).sum(2))))
    img = np.tile((0.73 + t[:, :, 2:] * 0.29), (1, 1, 3))
    IMAGES["Yarn_color"] = png(255 * img)
    IMAGES["Yarn_normal"] = png(127.5 + 127.5 * n)
    return plan, plan["pitch"] * 0.001 * 40


def ground(job):
    m = scene("write")
    g = furnished(m)
    plan, pitch = fibres()
    top = g.merged("desk")
    # Existing grained board and three traces of chalk.
    board = decode(Path(os.environ["SCRIBE"]) / "assets/wax.glb")[2][0]
    a = np.array(Image.fromarray(board).resize((1024, 512)))
    a = np.uint8(np.clip(12 + a.astype(float) * 0.58, 0, 255))
    y, x = np.mgrid[:1024, :2048]
    mask = np.zeros_like(x, dtype="f")
    for j in range(3):
        mask += (abs(x - 307 - 21 * j - 0.25 * y) < 1.7) * (abs(y - 687) < 38) * 0.3
    data = surfaces.wood(a, mask, 0)
    if R >= 2:
        data = data * 0.645 + 0.355 * data.mean(2, keepdims=True)
        data = (data - data.mean((0, 1))) * 0.697 + data.mean((0, 1))
    IMAGES["Grain_color"] = png(data.astype(float))
    base = np.array(
        Image.fromarray(
            decode(Path(os.environ["SCRIBE"]) / "assets/wax.glb")[2][1]
        ).resize((1024, 512))
    )
    IMAGES["Grain_normal"] = png(127.5 + (base.astype(float) - 127.5) * [0.16, 0.16, 1])
    MATS["Planks"] = ("Grain", 1, 0.71, 0.01)
    p, f, c, k = top
    q = p[:120, [0, 2, 1]] * [-1.0, 1.0, 1.0] + [-0.134, 0.078, 0.0645]
    q[:, 1] -= np.repeat(np.arange(-2, 3), 24) * 0.00187
    uv = q[:, :2] / ([0.234, 0.088] if R >= 1 else [0.508, 0.203]) + [0.54, 0.717]
    put(
        "Desk",
        "Planks",
        q,
        normals(q, f[:60]),
        uv,
        np.ones_like(q)
        * ([0.69, 0.96, 1] if R == 1 else ([0.586, 0.822, 0.917] if R >= 2 else 1)),
        f[:60],
    )
    record(
        "Desk",
        "HAND/props.py",
        ["Desk"],
        [-0.134, 0.078, Z],
        180,
        1,
        "5 top boards, reduced gaps",
    )
    # Near edge of the same flax cloth, folded back clear of the work.
    a = drape.grid(plan, 0)[::2, ::2]
    v, h = a.shape[:2]
    inds = np.arange(h * v).reshape(v, h)[:-1, :-1].ravel()
    tri = np.vstack(
        (np.c_[inds, inds + 1, inds + h], np.c_[inds + 1, inds + 1 + h, inds + h])
    )
    p = a.reshape(-1, 3)[:, [0, 2, 1]].copy()
    w = {"book": 0.124, "tablet": 0.091, "seal": 0.049}[job]
    p = p * [w, w * 0.7, w * 0.51]
    p[:, 2] -= p[:, 2].min()
    pos, yaw = {
        "book": ([-0.006, 0.151, Z + 0.00005], -4),
        "tablet": ([-0.002, 0.095, Z + 0.00005], -5),
        "seal": ([0, 0.025, Z + 0.00005], -4),
    }[job]
    q = p @ spin(yaw * D).T + pos
    uv = p[:, :2] / pitch
    color = np.ones_like(p) * [0.435, 0.304, 0.183]
    if R >= 2:
        along = p[:, 1] / w
        u = p[:, 0] / w
        dye = np.clip(
            1.2 - np.minimum(abs(along - 0.079) * 42, abs(along - 0.145) * 105), 0, 1
        )
        color = (
            color * (1 - dye[:, None]) + np.array([0.018, 0.036, 0.059]) * dye[:, None]
        )
        color *= (
            1
            + (
                0.109 * np.sin(29 * u + 1.3 * np.sin(20 * along))
                + 0.082 * np.sin(93 * u + 31 * along)
            )[:, None]
        )
        edge = (np.abs(u) > 0.93) | (along < 0.017)
        if R == 2:
            q[edge, 1] += 0.00074 * np.sin(u[edge] * 181.0) + 0.00021 * np.cos(
                91 * u[edge]
            )
        else:
            wav = (
                0.00034 * np.sin(31 * u)
                + 0.000155 * np.sin(91 * u)
                + 0.000086 * np.cos(103 * u)
            )
            q[:, 1] += np.exp(-np.maximum(0, along) * 21) * wav
            damage = (
                1 - 0.32 * np.exp(-(((u + 0.314) / 0.34) ** 2)) - 0.141 * np.sin(u * 11)
            )
            color *= 1 - np.exp(-np.maximum(0, along) * 13.0)[:, None] * np.array(
                [0.097, 0.17, 0.21]
            )
            color += (
                dye[:, None]
                * np.maximum(0.0, 1 - damage)[:, None]
                * [0.076, 0.083, 0.091]
            )
        q[edge, 0] += 0.00013 * np.sin(102 * along[edge])
    MATS["Flax"] = ("Yarn", 1, 0.89, 0)
    put("Cloth", "Flax", q, normals(q, tri), uv, color, tri)
    record(
        "Cloth",
        "WEAVE/drape.py",
        ["Cloth"],
        pos,
        yaw,
        [w, w * 0.7, w * 0.51],
        "flax rest grid in X depth height order",
    )
    hand(g, m, pitch, job)


def finish(chunks, centres, j):
    # The source uses sticks of constant radius and hemispherical ends.
    # Resample that envelope through the same four joint centres.
    from scipy.interpolate import CubicSpline

    radius = float(np.max(np.linalg.norm(chunks[3][0] - centres[3], axis=1)))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(centres, axis=0), axis=1))]
    along = CubicSpline(s, centres, bc_type="natural")
    steps, cols = 20, 28
    a = np.linspace(-pi / 2 + 0.015, 0, 8)
    b = np.linspace(0.01, pi / 2 - 0.015, 13)
    t = np.r_[
        radius * np.sin(a[:-1]),
        np.linspace(0, s[1], steps, endpoint=False),
        np.linspace(s[1], s[2], steps, endpoint=False),
        np.linspace(s[2], s[3], steps),
        s[3] + radius * np.sin(b),
    ]
    z = t[:, None]
    u = np.linspace(-pi, pi, cols, endpoint=False)[None, :]
    mid = along(t)
    v = unit(along(t, 1))
    lateral = unit(np.cross(v, [0, 0, 1]))
    up = np.cross(lateral, v)
    rad = np.sqrt(1 - (np.maximum(-z, np.maximum(0, z - s[3])) / radius) ** 2)
    rad *= 1.10 - 0.14 * np.clip(z / s[3], 0, 1)
    for centre in s[1:3]:
        rad += 0.061 * np.exp(-(((z - centre) / 0.005) ** 2))
    length = z - s[3]
    height = rad * np.cos(u)
    side = rad * np.sin(u)
    height = height - 0.126 * np.maximum(height, 0) ** 2 * np.clip(
        (length + 0.014) / 0.006, 0, 1
    )
    finger = mid[:, None, :] + radius * (
        lateral[:, None, :] * side[:, :, None] + up[:, None, :] * height[:, :, None]
    )
    base = chunks[-1][2].mean(0)
    col = np.ones_like(finger) * base
    col *= 1 + np.clip(0.43 + length / 0.072, 0, 0.43)[:, :, None] * [
        0.05,
        -0.12,
        -0.04,
    ]
    # Short matte nail, in the same skin mesh.
    nail = (side / 0.646) ** 4 + ((length + 0.0013) / 0.0062) ** 4
    paint = np.clip((1.14 - nail) * 6, 0, 1) * (height > 0.36)
    col = col * (1 - paint[:, :, None]) + paint[:, :, None] * [0.692, 0.339, 0.205]
    if R >= 3:
        wave = 0.37 * side + 0.77 * np.sin(0.57 * side)
        line1 = np.exp(-(((length - 0.0039 + 0.0009 * wave**2) / 0.00083) ** 2))
        streak = np.cos(87 * side + length * 154) * 0.027
        col += (paint * (line1 * 0.131 + streak))[:, :, None] * [0.87, 1, 1.02]
        col *= (
            1
            - (
                0.038 * np.sin(6.1 * side + z * 171.0)
                + 0.031 * np.sin(14.4 * side - 247 * z)
            )[:, :, None]
        )
        for centre in s[1:3]:
            band = z - centre + 0.00065 * wave
            lines = np.exp(-(((band - 0.001) / 0.00058) ** 2)) + 0.6 * np.exp(
                -(((band + 0.00165) / 0.000475) ** 2)
            )
            col *= 1 - (np.maximum(0, height) * lines * 0.151)[:, :, None]
    seam = 0.093 * np.exp(-(((nail - 1) * 2.3) ** 2)) * (height > 0.32)
    col *= 1 - seam[:, :, None]
    for h in s[1:3]:
        col *= 1 - 0.123 * np.exp(-(((z - h) / 0.00068) ** 2))[:, :, None]
    result = []
    for k, (lo, hi) in enumerate(
        zip([0, *np.searchsorted(t, s[1:])], [*np.searchsorted(t, s[1:]), len(t) - 1])
    ):
        i, r = np.mgrid[: hi - lo, :cols]
        a = (i * cols + r).ravel()
        b = (i * cols + (r + 1) % cols).ravel()
        faces = np.vstack((np.c_[a, b + cols, b], np.c_[a, a + cols, b + cols]))
        if k == 0:
            faces = np.vstack(
                [
                    faces,
                    np.c_[
                        np.zeros(cols - 2, int),
                        np.arange(1, cols - 1),
                        np.arange(2, cols),
                    ],
                ]
            )
        if k == 3:
            faces = np.vstack(
                [
                    faces,
                    np.c_[
                        np.zeros(cols - 2, int),
                        np.arange(2, cols),
                        np.arange(1, cols - 1),
                    ]
                    + (hi - lo) * cols,
                ]
            )
        result.append(
            (
                finger[lo : hi + 1].reshape(-1, 3),
                faces,
                col[lo : hi + 1].reshape(-1, 3),
                np.zeros(len(faces), "i"),
            )
        )
    return result


def hand(g, m, pitch, job):
    with np.load(
        Path(os.environ["HAND"]) / "motion/write.npz", allow_pickle=False
    ) as d:
        qlist = []
        i = 34
        a = -0.168 if R >= 1 else -0.119
        tilt = V([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]])
        x, y, yaw = {
            "book": (-0.219, -0.086, -63),
            "tablet": (-0.104, -0.030, -56),
            "seal": (-0.041, -0.004, -67),
        }[job]
        for j in range(34, 56):
            p, f, c, k = g.merged(j)
            q = p * m.m.scale @ d["r"][i, j].T + d["p"][i, j] - d["desk_p"][i]
            q = q[:, [0, 2, 1]] * [-1, 1, 1] @ tilt.T @ spin(yaw * D).T
            if j == 34:
                centre = (
                    (d["p"][i, 34] - d["desk_p"][i])[[0, 2, 1]]
                    * [-1, 1, 1]
                    @ tilt.T
                    @ spin(yaw * D).T
                )
                axis = unit(
                    (d["p"][i, 35] - d["p"][i, 34])[[0, 2, 1]]
                    * [-1, 1, 1]
                    @ tilt.T
                    @ spin(yaw * D).T
                )
                # Open the hidden inner hemisphere of the elbow guard where
                # it would cut through the arm inside the sleeve.
                cloth = np.unique(f[k == 2])
                sphere = cloth[: -20 * 7]
                mask = np.isin(f, sphere).all(1) & (
                    ((q[f] - centre) @ axis).max(1) > 0.023
                )
                f, k = f[~mask], k[~mask]
                for kind in [0, 1, 2]:
                    idx = np.unique(f[k == kind])
                    diff = q[idx] - centre
                    forward = (diff @ axis)[:, None] * axis
                    q[idx] = (
                        centre
                        + forward
                        + (diff - forward) * [0.858, 1.136, 1.106][kind]
                    )
            qlist.append((q, f, c, k))
        if R >= 1:
            centres = (
                (d["p"][i, 36:56] - d["desk_p"][i])[:, [0, 2, 1]]
                * [-1, 1, 1]
                @ tilt.T
                @ spin(yaw * D).T
            )
            for j in range(5):
                start = 2 + 4 * j
                qlist[start : start + 4] = finish(
                    qlist[start : start + 4], centres[4 * j : 4 * j + 4], j
                )
    allq = np.vstack([q for q, f, c, k in qlist])
    anchor = V([x, y, Z + 0.000075])
    org = V([allq[:, 0].max(), qlist[13][0][:, 1].mean(), allq[:, 2].min()])
    keys = []
    for j, (q, f, c, k) in enumerate(qlist, 34):
        for t in np.unique(k):
            idx, faces = np.unique(f[k == t], return_inverse=True)
            faces = faces.reshape(-1, 3)
            p = q[idx] + anchor - org
            col = c[idx].copy()
            if t == 0 and R >= 1:
                col *= [0.896, 0.846, 0.798]
            n = normals(p, faces)
            key = ["Body", "Robe_edge", "Robe_sleeve"][t]
            name = "Actor_L_" + key + "_" + str(j)
            keys.append(name)
            MATS[key] = ("Yarn" if t else None, 1, 0.91 if t else 0.68, 0)
            put(name, key, p, n, p[:, :2] / pitch, col, faces)
    record(
        "Wrist",
        "HAND/motion/write.npz",
        keys,
        anchor.tolist(),
        yaw,
        1,
        "frame 34. Joints 34..55, local tilt -0.168 radians about X. Origin = max X, middle fingertip Y, min Z.",
    )


def ring(x, y, yaw):
    # A thick signet hoop with a level seat for the supplied intaglio.
    count, width = 144, 24
    phi, beta = np.mgrid[:count, :width] * 2 * pi / V([count, width])[:, None, None]
    upper = np.maximum(np.cos(phi), 0) ** 10
    rr = 0.0103 + (0.00135 + 0.00066 * upper) * np.cos(beta)
    p = np.stack(
        [
            rr * np.sin(phi),
            (0.00184 + 0.003 * upper) * np.sin(beta),
            np.minimum(0.01165, rr * np.cos(phi)),
        ],
        2,
    ).reshape(-1, 3)
    i, j = np.mgrid[:count, :width]

    def at(a, b):
        return (((a + i) % count) * width + (j + b) % width).ravel()

    a, b, c, d = at(0, 0), at(1, 0), at(1, 1), at(0, 1)
    f = np.vstack((np.c_[a, b, c], np.c_[a, c, d]))
    p[:, 2] = np.maximum(p[:, 2], -0.01137)
    pos = [x, y, Z + 0.01137 + 0.000014]
    q = p @ spin(yaw * D).T + pos
    MATS["Gold"] = (None, 1, 0.267, 0.933)
    put(
        "Band",
        "Gold",
        q,
        normals(q, f),
        p[:, :2],
        np.ones_like(p) * [0.88, 0.511, 0.153],
        f,
    )
    record("Band", "procedural", ["Band"], pos, yaw, 1)
    take(
        "Signet",
        "RELIC",
        "models/matrix.glb",
        "",
        x,
        y,
        yaw,
        [1, 1, 0.35],
        foot=Z + 0.02302 + 0.000014,
        rename="Intaglio",
    )


def build(job, folder):
    MATS.clear()
    IMAGES.clear()
    parts.clear()
    table.clear()
    ground(job)
    if job == "book":
        take("Codex", "SCRIBE", "assets/codex.glb", "", 0, 0, -3, 1.25)
        take(
            "Reed",
            "SCRIBE",
            "assets/tools.glb",
            "Calamus Wet_nib Bands",
            0.226,
            -0.037,
            73,
        )
        take(
            "Pot",
            "SCRIBE",
            "assets/tools.glb",
            "Inkwell Inlay Liquid",
            0.238,
            0.086,
            -21,
        )
    elif job == "tablet":
        take("Board", "SCRIBE", "assets/wax.glb", "", 0, 0, -4)
        take("Stylus", "SCRIBE", "assets/tools.glb", "Point Grip", 0.115, -0.005, 81)
    else:
        take(
            "Impression",
            "RELIC",
            "models/wax.glb",
            "",
            0.001,
            -0.012,
            -37,
            rename="Flower",
        )
        take(
            "Coin",
            "SILVER",
            "models/silver.glb",
            "",
            0.031,
            0.006,
            12 if R >= 3 else 29,
        )
        ring(-0.021, 0.009, 12)
    _, eye, look, lens, hour = views.SHOTS[job]
    lamp = views.lightspec(job, R)
    lit = views.lights(hour, R, 0, job)
    layout = dict(
        name=job,
        version=R,
        metre=1,
        up="Z",
        parts=table,
        camera=dict(eye=eye, look=look, lens=lens, gate_mm=36, hour=hour),
        sun=lit[0].tolist(),
        key=lit[1],
        base=lit[2],
        sky=lit[3],
        exposure=lit[7],
        lamps=lamp,
        rate_hz=24,
    )
    (folder / "layouts" / (job + ".json")).write_text(
        json.dumps(layout, indent=2, ensure_ascii=False) + "\n"
    )
    save(folder / "models" / (job + ".glb"), lamp)
    if args.freeze and lamp:
        args.freeze.mkdir(exist_ok=True, parents=True)
        for k in [0, 16, 33, 51, 68, 85, 102, 119]:
            save(args.freeze / (job + "_%03d.glb" % k), lamp, k)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--version", type=int, default=3)
    a.add_argument("--root", type=Path, default=ROOT)
    a.add_argument("--freeze", type=Path)
    a.add_argument("jobs", nargs="*")
    args = a.parse_args()
    R = args.version
    for k in ("models", "layouts"):
        (args.root / k).mkdir(exist_ok=True, parents=True)
    for k in args.jobs or views.SHOTS:
        build(k, args.root)
