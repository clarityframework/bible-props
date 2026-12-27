"""All nodes come from delivered triangles except one small skiff."""

from base import *
from lightdata import L

keys = ["aula", "scribe", "shore"]
names = ["長椅子で聴く人々", "灯火と二人の読み手", "出航を待つ湖岸"]
cameras = [
    ([4.92, 9.272, 1.711], [2.452, 13.281, 1.017], 68),
    ([1.952, -1.554, 2.39], [-0.121, 0.105, 1.071], 57),
    ([-9.896, -1.52, 1.954], [-13.86, -0.22, 0.816], 67),
]


def model(id):
    with np.load(ROOT / "sources/figures" / (id + ".npz"), allow_pickle=False) as a:
        return {k: a[k] for k in a.files}


def rx(a):
    return Rotation.from_rotvec(a * X).as_matrix().T


def pose(p, a=0, scale=1):
    return (V(p), a, np.broadcast_to(scale, (3,)))


def rotation(M):
    return Rotation.from_matrix(M.T).as_quat().tolist()


def coord(M):
    return gl(M)[[0, 2, 1]] * V([1, 1, -1])[:, None]


class Room:
    def __init__(s, key, r):
        s.key = key
        s.i = keys.index(key)
        s.r = r
        s.eye, s.look, s.fov = map(np.asarray, cameras[s.i])
        s.lens = 18 / np.tan(np.radians(s.fov / 2))
        s.seats = []
        s.stands = []
        s.models = []
        s.joints = []
        s.pivots = {}
        s.parts = []
        s.hour = [0, 3, 0][s.i]
        s.lamps = V(json.loads((ROOT / "sources/lamp" / (key + ".json")).read_text()), "f").reshape(-1, 3)
        s.plumes = V(json.loads((ROOT / "sources/lamp" / (key + "-haze.json")).read_text()), "f").reshape(
            -1, 3
        )
        with np.load(ROOT / "sources" / (key + ".npz"), allow_pickle=False) as src:
            s.tex = {k[4:]: src[k].tobytes() for k in src if k.startswith("tex_")}
            for j, (name, m, poses) in enumerate(json.loads(str(src["inventory"]))):
                if r >= 2 and key == "scribe" and name == "Dittography":
                    continue
                v = src["v" + str(j)]
                f = src["f" + str(j)]
                if r >= 3 and key == "shore" and name in ("Roll 0", "Roll 1"):
                    v, f = subset(v, f[v[f, 0].max(1) < -1.4])
                    u = v[:, 0] - 0.013
                    shift = np.select(
                        [u < -2.512, u < -2.221, u < -1.931, u < -1.713],
                        [-0.021, 0.035, -0.018, 0.015],
                        -0.03,
                    )
                    v[:, 1] += shift
                s.add(name, m, v, f, [pose(*q) for q in poses])
        if r >= 2:
            for n, m, v, f, poses, b, new in s.parts:
                if key == "scribe":
                    if n == "Clean copy":
                        v[:, 0] -= 0.256
                    if n == "Archives":
                        v[:, 8:11] *= (0.68 + 0.22 * cos(12 * v[:, 0] + 6 * v[:, 2]))[:, None]
                    if n in ("Pen", "Nib"):
                        v[:, 0] += 0.274
                    if n == "Oil lamp":
                        v[:, 8:11] *= V([0.79, 0.716, 0.524])
                if key == "shore" and n in ("Roll 0", "Roll 1"):
                    poses[0][0][:2] += [-0.266, -0.041]
        if r >= 3 and key == "scribe":
            change = V([-0.671, 0.041, 0])
            s.lamps += change
            s.plumes += change
            for n, m, v, f, poses, b, new in s.parts:
                if n in ["Light", "Oil lamp"]:
                    v[:, :3] += change
                if n in ["Roll", "Ties", "Cut edge"]:
                    v[:, 0] -= 0.331
                if n == "Light":
                    v[:, 2] = 0.85 + 0.69 * (v[:, 2] - 0.85)
                    s.lamps[:, 2] -= 0.036
                if n == "Oil lamp":
                    v[:, 8:11] *= V([0.851, 0.78, 0.691])
                if n == "Clean copy":
                    v[:, 0] -= 0.068
                if n == "Archives":
                    v[:, 8:11] *= 0.603
        [s.council, s.pair, s.depart][s.i]()

    def add(s, name, m, v, f, poses, bone=None, new=False):
        assert len(f) > 0
        s.parts.append((name, m, v, f, poses, bone, new))

    def council(s):
        data = model("audience")["xyz"]
        seats = [model(f"seat{i}") for i in range(4)]
        for i in range(16):
            row, j = (i // 4, 9) if i < 12 else (0, 8)
            x = 2.38 + 1.168 * row
            y = (j - 4.5) * 3.02 + (i % 4 - 1.5) * 0.68
            if s.r >= 3:
                x += 0.015  # Put the reference point on timber, not the joint.
            s.seats.append([x, y, 0.44, 180])
            kind = [1, 3, 0, 2, 3, 1, 2, 0, 0, 2, 1, 3, 0, 1, 3, 2][i]
            sample = seats[kind]
            v = data[18 + i * 5, i]
            turn = np.arctan2(v[3, 0] - v[2, 0], v[2, 1] - v[3, 1])
            twist = np.clip(np.degrees(turn) * 0.59, -14, 14)
            extent = (0.946 if kind == 2 else 0.985) - 0.02 * sin(i * 2.39)
            height = 0.955 + 0.058 * (0.5 + 0.5 * sin(i * 3.735))
            s.models.append(
                dict(id=i, source="seat" + str(kind), audience_row=i, frame=18 + i * 5, turn_deg=twist)
            )
            for n in [k[:-2] for k in sample if k.endswith("_p")]:
                p = sample[n + "_p"].astype(float)
                f = sample[n + "_f"]
                c = sample[n + "_c"] * (0.86 + 0.23 * sin(9 * i + 1))
                if n == "mantle":
                    c = c * V(
                        [
                            0.89 + 0.28 * cos(i * 2.179),
                            1.31 + 0.27 * sin(i * 1.863),
                            1.56 + 0.43 * cos(i * 2),
                        ]
                    )
                if s.r >= 2:
                    if n == "robe":
                        c = (
                            c
                            * V(
                                [
                                    (1.16, 1.3, 1.66),
                                    (0.369, 0.348, 0.382),
                                    (0.884, 0.662, 0.576),
                                    (0.588, 0.746, 0.98),
                                    (0.701, 0.54, 0.31),
                                    (1.29, 1.47, 1.97),
                                    (0.354, 0.202, 0.142),
                                ]
                            )[(5 * i + i // 3) % 7]
                        )
                    if n == "mantle":
                        c = (
                            c
                            * V(
                                [
                                    (0.69, 0.9, 1.1),
                                    (0.265, 1.1, 2.71),
                                    (0.751, 0.71, 0.74),
                                    (0.68, 1.82, 2.81),
                                    (1.38, 3.62, 5.28),
                                ]
                            )[(i * 3 + i // 4) % 5]
                        )
                    if n.startswith("hair"):
                        c = np.minimum(
                            0.726,
                            c * (1.04 + 0.61 * sin(i * 5.328))
                            + V([0.26, 0.235, 0.186]) * (max(0, sin(i * 9.87)) ** 3),
                        )
                    # Shift around the lumbar region without moving the seat or feet.
                    u = np.maximum(0, p[:, 2] - 0.735)
                    p[:, 1] += u * (0.101 * cos(4.32 * i) - 0.06)
                    p[:, 0] += u * 0.068 * sin(1.6 * i)
                if s.r >= 3:
                    if n == "mantle":
                        q = p[:, 2].copy()
                        wave = sin(44 * p[:, 0] + 9 * q + i * 1.615)
                        p[:, 2] += (0.021 * sin(i * 5.72) + 0.012 * wave) * np.clip(
                            (1.166 - q) / 0.215, 0, 1
                        )
                        c = c * (0.933 + 0.143 * wave[:, None])
                    if n == "robe":
                        u = np.maximum(0, p[:, 2] - 0.55)
                        r = (
                            0.913
                            + 0.089 * cos(98 * p[:, 0] + 15 * p[:, 2] + 8 * p[:, 1] + sin(13 * p[:, 2]) + i)
                            + 0.049 * cos(121 * u + 32 * p[:, 1])
                        )
                        c = c * r[:, None]
                    if n in ["mantle", "robe"]:
                        c *= V([0.966, 1.04, 1.107])
                p[:, 0] *= extent
                p[:, 2] += (height - 1) * np.maximum(p[:, 2] - 0.45, 0)
                # Transfer the measured upper body turn gradually above the waist.
                phi = np.deg2rad(twist) * np.clip((p[:, 2] - 0.66) / 0.57, 0, 1)
                if s.r >= 2:
                    phi += np.deg2rad(-7 + 11 * sin(i * 1.32)) * np.clip((p[:, 2] - 1.094) / 0.193, 0, 1)
                p[:, :2] = np.c_[
                    p[:, 0] * cos(phi) - (p[:, 1] + 0.124) * sin(phi),
                    p[:, 0] * sin(phi) + (p[:, 1] + 0.124) * cos(phi) - 0.124,
                ]
                m = {
                    "body": "plaster",
                    "robe": "linen",
                    "mantle": "linen",
                    "hair": "pigment",
                    "hair2": "pigment",
                }[n]
                s.add(n + "_" + str(i), m, makeverts(p, f, c), f, [pose([x, y, 0.002], -90)])

    def figure(s, j, base, angle, bend):
        a = model("speech" + str(j))
        origin = V(base)
        M = yaw(angle)
        k = "speaker" + str(j)
        s.models.append(dict(source=k, index=j, frame=72, tilt_rad=bend))
        s.stands.append([*origin[:2], 90 + angle])

        def tr(p):
            q = p.copy()
            amt = np.clip((p[..., 2] - 0.893) / 0.49, 0, 1) * bend
            q[..., 1] = p[..., 1] * cos(amt) + (p[..., 2] - 0.893) * sin(amt)
            q[..., 2] = 0.893 - p[..., 1] * sin(amt) + (p[..., 2] - 0.893) * cos(amt)
            return q @ M + origin

        pivot = tr(a["tracking"][72, 1])
        if s.i == 1:
            s.pivots[k] = (pivot, a["bow"][:121], angle, j)
        for g in [m[:-2] for m in a if m.endswith("_p")]:
            f = a[g + "_f"]
            c = a[g + "_c"]
            local = a[g + "_p"].astype(float)
            if g == "robe16":
                hem = (local[:, 2] < 0.62) & (np.linalg.norm(local[:, :2], axis=1) > 0.169)
                local[hem, :2] *= (1 - 0.186 * np.clip((0.61 - local[hem, 2]) / 0.415, 0, 1))[:, None]
            if s.r >= 2 and g == "robe16":
                c = c * V([1.19, 1.33, 1.24] if j == 0 else [0.42, 0.59, 0.888])
            if s.r >= 3 and g == "robe16":
                # Break long regular folds at the hem without displacing the sole.
                a1, a2, h = local.T
                c = c * (0.961 + 0.081 * sin(a1 * 53 + a2 * 19 + h * 3.2) * cos(2 * h))[:, None]
                if s.i == 2:
                    c *= V([1.14, 1.23, 1.39])
                    local[:, 0] += 0.028 * sin(h * 4.78) * np.clip((0.81 - h) / 0.39, 0, 1)
            p = tr(local)
            m = "linen" if "robe" in g else ("plaster" if "body" in g else "pigment")
            b = k if g.startswith("look_") and s.i == 1 else None
            s.add(g + "_" + str(j), m, makeverts(p, f, c), f, [pose([0, 0, 0])], b)
        for n, p in zip(a["id"], tr(a["tracking"][72])):
            if n == "pelvis":
                s.joints.append(("hips_" + str(j), p))
                continue
            if n[-1] not in "LR":
                continue
            part = n[:-1]
            label = {
                "hip": "leg",
                "knee": "knee",
                "ankle": "foot",
                "sole": "toe",
                "elbow": "elbow",
                "wrist": "hand",
                "shoulder": "upperarm",
            }.get(part)
            if part[-1].isdigit() and part[:-1] in ("index", "middle", "ring", "little"):
                label = part[:-1].replace("little", "pinky") + "_" + str(int(part[-1]) + 1)
            if label:
                s.joints.append((str(j) + "_" + ("left_" if n[-1] == "L" else "right_") + label, p))

    def pair(s):
        if s.r >= 3:
            s.figure(0, [-0.447, -0.343, 0], -45, 0.35)
            s.figure(1, [1.336, -0.249, 0], 72, 0.327)
            return
        s.figure(0, [-0.553, -0.343, 0], -42, 0.187) if s.r == 1 else s.figure(
            0, [-0.536, -0.328, 0], -48, 0.305
        )
        s.figure(1, [0.609, -0.316, 0], 49, 0.268) if s.r == 1 else s.figure(
            1, [0.535, -0.558, 0], 27, 0.313
        )

    def depart(s):
        s.figure(0, [-13.66, 0.796, -0.008], 67, 0.044)
        s.skiff()

    def skiff(s):
        # Closed plank sections along the gunwale from the near taper, across the keel and back.
        section = V(
            [
                [-0.701, 0.56],
                [-0.634, 0.28],
                [-0.324, 0.013],
                [0, 0],
                [0.324, 0.013],
                [0.634, 0.28],
                [0.701, 0.56],
                [0.635, 0.56],
                [0.564, 0.315],
                [0.293, 0.081],
                [0, 0.073],
                [-0.293, 0.081],
                [-0.564, 0.315],
                [-0.635, 0.56],
            ]
        )
        n = len(section)
        p = []
        f = []
        for j, y in enumerate(np.linspace(-2.35, 2.35, 33)):
            x, z = section.T
            d = y / 2.35
            p.extend(np.c_[x * (1 - 0.921 * d**2), np.full(n, y), z + 0.24 * d**4])
            if j > 0:
                for i in range(n):
                    a = j * n + i
                    b = j * n + (i + 1) % n
                    f.extend([[a, b, a - n], [b, b - n, a - n]])
        for i in [0, 32 * n]:
            for a, b, c in [
                (0, 1, 13),
                (13, 1, 12),
                (1, 2, 12),
                (12, 2, 11),
                (2, 3, 11),
                (11, 3, 10),
                (3, 4, 10),
                (10, 4, 9),
                (4, 5, 9),
                (9, 5, 8),
                (5, 6, 8),
                (8, 6, 7),
            ]:
                f.append([i + a, i + b, i + c][:: 1 if i == 0 else -1])
        p = V(p)
        f = V(f, "i")
        c = np.broadcast_to(rgb("81502e"), p.shape).copy()
        c[(np.arange(len(p)) % n == 0) | (np.arange(len(p)) % n == 6)] = rgb("bc884f")
        if s.r >= 2:
            c[:] = rgb("62361f")
            c[np.arange(len(p)) % n == 0] = rgb("c58f4a")
            c[np.arange(len(p)) % n == 6] = rgb("c58f4a")
            c[np.arange(len(p)) % n == 10] = rgb("362b22")
            c *= 0.94 + 0.05 * cos(p[:, 1:2] * 4)
            for j in [-1.37, -0.405, 0.56, 1.45]:
                # Each thwart rests inside the curved strakes just below the rim.
                z = 0.427 + 0.24 * (j / 2.35) ** 4
                s0 = len(p)
                r = V(
                    [
                        [a * (0.619 * (1 - 0.921 * (y / 2.35) ** 2)), y, z + dz]
                        for dz in [0, 0.044]
                        for y in [j - 0.099, j + 0.099]
                        for a in [-1, 1]
                    ]
                )
                faces = V(
                    [
                        [0, 2, 3],
                        [0, 3, 1],
                        [4, 5, 7],
                        [4, 7, 6],
                        [0, 1, 5],
                        [0, 5, 4],
                        [2, 6, 7],
                        [2, 7, 3],
                        [0, 4, 6],
                        [0, 6, 2],
                        [1, 3, 7],
                        [1, 7, 5],
                    ],
                    "i",
                )
                p = np.vstack([p, r])
                f = np.vstack([f, faces + s0])
                c = np.vstack([c, np.tile(rgb("a47444"), (8, 1))])
        if s.r >= 3:
            j = np.arange(n * 33) % n
            c[: len(j)][(j == 1) | (j == 5)] = rgb("723416")
            c[: len(j)][(j == 7) | (j == 13)] = rgb("bf9a62")
            c[: len(j)][(j == 0) | (j == 6)] = rgb("edbb74")
            # The stern is lower than the bow.
            p[:, 2] -= 0.107 * np.maximum(0, p[:, 1] / 2.35) ** 4
        s.add("Skiff", "cedar", makeverts(p, f, c), f, [pose([-18.211, -1.26, -0.835], -11)], new=True)

    def move(s, b, t):
        p, track, a, j = s.pivots[b]
        v = track[int(round(t * 24))] - track[0]
        m = yaw(a)
        return p, m.T @ rx(-float(v[3]) * 0.804) @ yaw(-np.degrees(v[1]) * 0.803) @ m

    def light(s, t):
        d, w, a, zen, hz, e, h = L[s.hour]
        if s.i == 0:
            d = [1.0, -0.27 + 0.041 * t, 0.449 + 0.007 * t]
            a = [0.423, 0.539, 0.765]
        if s.i == 1:
            a = [0.142, 0.195, 0.357]
            e = 0.617
            hz = [0.026, 0.051, 0.134]
            w = [0.079, 0.119, 0.219]
        if s.i == 2:
            a = [0.46, 0.558, 0.669]
            w = [2.42, 1.564, 0.796]
            hz = [1.14, 0.85, 0.677]
        if s.i == 2:
            d = [-0.927, 0.789, 0.314]
        if s.r >= 2:
            if s.i == 0:
                d = [1.0, -0.248 + 0.017 * t, 0.514 + 0.0027 * t]
                w = [3.218, 1.742, 0.778]
                a = [0.53, 0.631, 0.805]
            if s.i == 1:
                a = [0.194, 0.29, 0.543]
                e = 0.674
                hz = [0.019, 0.026, 0.079]
            if s.i == 2:
                a = [0.416, 0.526, 0.659]
                w = [2.69, 1.698, 0.862]
                hz = [1.239, 0.835, 0.544]
        if s.r >= 3:
            if s.i == 0:
                d = [1.0, -0.228 + 0.012 * t, 0.487 + 0.004 * t]
                w = [3.782, 2.31, 1.127]
                a = [0.436, 0.531, 0.764]
            if s.i == 1:
                a = [0.127, 0.186, 0.343]
                e = 0.669
                hz = [0.021, 0.034, 0.068]
            if s.i == 2:
                d = [-0.965, 0.603, 0.259]
                w = [2.47, 1.411, 0.594]
                hz = [1.279, 0.778, 0.489]
                h = 0.00086
        return [unit(V(d)), w, a, zen, hz, e, h]

    def world(s, t):
        for n, m, v, f, poses, b, new in s.parts:
            chunks = []
            for p, angle, d in poses:
                R = yaw(angle)
                q = v.copy()
                q[:, :3] = (v[:, :3] * d) @ R + p
                q[:, 3:6] = unit(v[:, 3:6] / d) @ R
                q[:, 11:14] = v[:, 11:14] @ R
                if b:
                    o, U = s.move(b, t)
                    q[:, :3] = (q[:, :3] - o) @ U + o
                    q[:, 3:6] = q[:, 3:6] @ U
                chunks.append(q)
            yield (
                n,
                m,
                np.vstack(chunks),
                (f[None, :, :] + np.arange(len(chunks))[:, None, None] * len(v)).reshape(-1, 3).astype("i"),
            )


def rgb(c):
    return (V(list(bytes.fromhex(c))) / 255) ** 2.2
