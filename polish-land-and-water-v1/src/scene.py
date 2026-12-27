"""Three local ground patches cut from the delivered terrain and viewed in Z-up metres."""

from base import *
from scipy.interpolate import LinearNDInterpolator

keys = ["galilee", "jordan", "desert"]
names = ["夜明けの湖岸", "葦の間を流れる川", "昼の枯れ谷"]
cams = [
    ([-4.89, -2.24, 1.87], [3.182, 4.64, 0.751], 68),
    ([-4.7, -3.97, 2.22], [0.156, 2.35, 0.808], 67),
    ([8.917, -5.3, 4.179], [9.486, 3.13, 1.978], 64),
]
slots = [[-0.64, 4.21, 0.213, 9], [-0.491, 4.722, 0.322, 37], [7.182, 4.129, 0.109, 72]]


def rotation(M):
    return Rotation.from_matrix(M.T).as_quat().tolist()


def pose(p=(0, 0, 0), a=0, scale=1):
    return (V(p), a, np.broadcast_to(scale, (3,)))


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def model(key):
    with np.load(ROOT / "sources" / "figures" / (key + ".npz"), allow_pickle=False) as a:
        return {m: a[m] for m in a}


class Room:
    def __init__(s, key, r):
        s.key = key
        s.i = keys.index(key)
        s.r = r
        s.eye, s.look, s.fov = map(np.asarray, cams[s.i])
        s.lens = 18 / np.tan(np.radians(s.fov / 2))
        s.tex = {}
        s.pivots = {}
        s.parts = []
        s.seats = []
        s.models = []
        s.joints = []
        s.lamps = []
        s.slot = V(slots[s.i])
        s.stands = [s.slot[[0, 1, 3]]]
        with np.load(ROOT / "sources" / (key + "-sky.npz")) as sky:
            s.dome = np.ascontiguousarray(sky["dome"], "f")
            s.sun, s.beam, s.ambient = [sky[n] for n in ("direction", "rgb", "ambient")]
            s.hour = sky["hour"].item()
        s.earth()
        s.actor(int(s.i == 1))
        if s.i != 1:
            s.stones(["basalt", "", "chalk"][s.i])
        if s.i == 1:
            s.tree(-2.06, 10.552, 0.855)
            s.plants()

    def add(s, name, m, v, f, poses=None, new=False):
        assert np.isfinite(v).all() and len(f) > 0
        s.parts.append((name, m, v, f, poses or [pose()], None, new))

    def earth(s):
        with np.load(ROOT / "sources" / (s.key + ".npz")) as d:
            s.origin = d["origin"]
            land = d["land"]
            f = d["faces"]
            p = land[:, :3].copy()
            c = land[:, 3:].copy()
            x, y, z = p.T
            i = s.i
            dist = np.hypot(x, y)
            blend = 1 - smooth((dist - 9) / 16)
            fine = (
                sin(x * 3.43 + cos(y * 4.23)) * 0.016
                + sin(y * 7.21 + 2.5 * cos(3 * x)) * 0.013
                + sin(y * 1.38 + x * 1.21) * 0.032
            )
            if i == 1:
                z[:] = z * (1 - 0.781 * blend)
                c[:] *= (1 - blend[:, None]) + V([0.536, 0.743, 0.751]) * blend[:, None]
            elif i == 0:
                c[:] = (1 - blend[:, None]) * c + blend[:, None] * V([0.142, 0.109, 0.08])
            z += blend * fine
            if s.r >= 2:
                z += (
                    0.015 * sin(x * 18.716 + sin(y * 41.2)) + 0.011 * cos(31.1 * y + sin(x * 7.46))
                ) * blend
                if i == 1:
                    c[:] *= V([0.78, 0.844, 0.889])
                    z[:] += 0.088 * sin(x * 0.87 + sin(y * 0.64)) * blend
                elif i == 2:
                    z += 0.69 * (1 - blend) * sin(x * 0.7 + y * 0.29) * cos(z * 3.08 - y * 0.861)
                    if s.r >= 3:
                        z += (
                            smooth((dist - 17) / 94)
                            * np.clip(dist * 0.024, 0, 7.5)
                            * sin(0.052 * y + 0.114 * x)
                            * cos(0.391 * z + 0.122 * y)
                        )
                        z -= 0.146 * blend * cos(0.98 * y + sin(x * 0.73))
                    c[:] *= V([0.931, 1.019, 1.146])
                else:
                    z += (
                        blend
                        * (0.057 * sin(y * 2.34 + x * 0.921) + 0.038 * sin(4.46 * x + 2.45 * y))
                        * np.clip(1.0 - abs(z), 0, 1)
                    )
                    c[:] *= V([1.001, 1.092, 1.206])
            # Only a small footrest is flat. Blend the perimeter back into the existing gradient.
            j, k, h, _ = s.slot
            t = smooth((np.hypot(x - j, y - k) - 0.56) / 1.174)
            z[:] = h + (z - h) * t
            if i == 1:
                t = smooth((np.hypot(x + 2.06, y - 10.552) - 0.82) / 1.887)
                z[:] = 1.145 + (z - 1.145) * t
            near = (np.abs(x) < 17) & (np.abs(y) < 17)
            s.height = LinearNDInterpolator(p[near, :2], z[near])
            # Split the local footpath from the four background relief sheets along existing edges.
            # Its underside closes below ground so the walkable patch is a volume.
            g = makeverts(p, f, c)
            mid = p[f, :2].mean(1)
            tile = np.select(
                [mid[:, 0] < j - 2, mid[:, 0] > j + 2, mid[:, 1] < k - 2, mid[:, 1] > k + 2],
                [1, 2, 3, 4],
                0,
            )
            for region in range(5):
                v, t = subset(g, f[tile == region])
                if region == 0:
                    edges = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
                    _, at, num = np.unique(
                        np.sort(edges, axis=1), axis=0, return_index=True, return_counts=True
                    )
                    rim = edges[at[num == 1]]
                    q = np.vstack([v, np.mean(v, 0)])
                    q[-1, 2] = v[:, 2].min() - 1.5
                    q[-1, 3:6] = [0, 0, -1]
                    v = q
                    t = np.vstack([t, np.c_[rim[:, ::-1], np.full(len(rim), len(v) - 1, "i")]])
                s.add("Footpath" if region == 0 else "Land" + str(region), "soil", v, t)
            if i != 2:
                water = d["water"]
                indices = d["wet"]
                wc = [[0.037, 0.175, 0.219], [0.279, 0.164, 0.073]][i]
                s.add(
                    "Water",
                    "water",
                    makeverts(water, indices, wc, np.broadcast_to(Z, water.shape)),
                    indices,
                )

    def actor(s, j):
        a = model("speech" + str(j))
        x, y, h, angle = s.slot
        s.models.append(dict(source="tell", actor=j, frame=72))
        for n in [q[:-2] for q in a if q.endswith("_p")]:
            p = a[n + "_p"].copy()
            f = a[n + "_f"]
            c = a[n + "_c"].copy()
            if n == "robe16":
                hem = (p[:, 2] < 0.62) & (np.linalg.norm(p[:, :2], axis=1) > 0.169)
                p[hem, :2] *= (1 - 0.186 * np.clip((0.61 - p[hem, 2]) / 0.415, 0, 1))[:, None]
            m = "linen" if "robe" in n else ("plaster" if "body" in n else "pigment")
            if s.r >= 2 and m == "linen":
                c *= V([[1.213, 1.23, 1.264], [0.778, 1.14, 1.52], [0.974, 1.293, 1.54]][s.i])
            s.add(n, m, makeverts(p, f, c), f, [pose([x, y, h], angle - 90)])
        M = yaw(angle - 90)
        for n, p in zip(a["id"], a["tracking"][72] @ M + [x, y, h]):
            if n == "pelvis":
                s.joints.append(("hips", p))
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
                s.joints.append((("left_" if n[-1] == "L" else "right_") + label, p))

    def stones(s, kind):
        with np.load(ROOT / "sources" / (kind + ".npz")) as a:
            v = a["v"]
            f = a["f"]
            idx = a["starts"]
            for t in ["base", "normal"]:
                s.tex["cut_" + t] = a[t].tobytes()
        rng = np.random.default_rng(472)
        include = np.ones(len(v), bool)
        taken = []
        initial = v.copy()
        for j, k in zip(idx, idx[1:]):
            u = v[j:k, :3]
            c = u.mean(0)
            u[:] -= c
            scale = 0.69 if s.i == 0 else 1.035
            u *= scale
            diameter = np.ptp(u, axis=0)
            R = max(diameter[0], diameter[1]) * 0.515
            if s.i == 0:
                x, y = c[1] - 0.694, c[0] * 0.74 + 2.81
            else:
                x, y = c[0] + 5.411, c[1] + 3.64
            if s.r >= 2:
                if s.i == 2:
                    x, y = x + 0.75 * sin(c[1] * 1.6), y + 1.31 * sin(1.44 * c[0]) + 0.59 * cos(c[1] * 2.67)
                else:
                    x += 0.27 * cos(y * 1.525)
                    y += 0.49 * sin(x * 1.31)
            if (
                max(abs(x), abs(y)) > 15.87
                or np.hypot(x - s.slot[0], y - s.slot[1]) < 0.843 + R
                or any((x - b) ** 2 + (y - d) ** 2 < (r + R) ** 2 for b, d, r in taken)
            ):
                include[j:k] = False
                continue
            taken.append((x, y, R))
            u[:, :2] += [x, y]
            gap = np.min(u[:, 2] - s.height(u[:, 0], u[:, 1]))
            u[:, 2] -= gap + diameter[2] * 0.32 + 0.008
        if s.r >= 3:
            chips = []
            tri = []
            start = 0
            for count in range(394):
                i = int(rng.integers(0, len(idx) - 1))
                j, k = idx[i : i + 2]
                u = initial[j:k].copy()
                r = u[:, :3]
                r -= r.mean(0)
                span = max(np.ptp(r, 0))
                if span > 0.194:
                    continue
                scale = rng.uniform(0.36, 0.921)
                r *= scale
                R = scale * span * 0.571
                if s.i == 0:
                    x = rng.uniform(-3.95, 0.48)
                    y = rng.uniform(-4.32, 5.317) + 0.349 * sin(1.24 * x)
                else:
                    x = rng.uniform(4.08, 13.54)
                    y = rng.uniform(-3.5, 8.3)
                if np.hypot(x - s.slot[0], y - s.slot[1]) < 0.8 or any(
                    (x - b) ** 2 + (y - d) ** 2 < (r0 + R) ** 2 for b, d, r0 in taken
                ):
                    continue
                r[:, :2] += [x, y]
                r[:, 2] -= np.min(r[:, 2] - s.height(r[:, 0], r[:, 1])) + 0.32 * np.ptp(r[:, 2]) + 0.004
                taken.append((x, y, R))
                chips.append(u)
                tri.append(f[(f[:, 0] >= j) & (f[:, 0] < k)] - j + start)
                start += len(u)
            s.add("Chips", "cut", np.vstack(chips), np.vstack(tri))
        v, f = subset(v, f[include[f[:, 0]]])
        s.add("Talus", "cut", v, f)

    def tree(s, x, y, factor):
        with np.load(ROOT / "sources/olive.npz") as d:
            for j, (name, pp) in enumerate(json.loads(str(d["inventory"]))):
                v = d["v" + str(j)]
                f = d["f" + str(j)]
                m = "cedar" if name == "Wood" else "foliage"
                poses = [pose(V(q) * factor + [x, y, 1.14], a, V(size) * factor) for q, a, size in pp]
                s.add(("Bough" if m == "cedar" else "Leaf") + str(j), m, v, f, poses)

    def plants(s):
        rng = np.random.default_rng(3385)
        p = []
        f = []
        c = []

        def ribbon(q, normal, width, col):
            a = len(p)
            for j, o in enumerate(q):
                w = width[j] * normal
                p.extend([o - w, o + w])
                c.extend([col * (0.73 + 0.28 * j / len(q)), col])
                i = a + 2 * j
                if j:
                    f.extend([[i - 2, i - 1, i], [i, i - 1, i + 1]])

        clusters = [
            (-0.382, 0.6, 1.441, 148),
            (0.464, 6.94, 1.07, 164),
            (2.54, 12, 2.07, 240),
            (0.842, -3.03, 0.63, 112),
        ]
        if s.r >= 2:
            clusters = [
                (-0.53, 0.41, 1.124, 107),
                (0.99, 8.19, 1.403, 136),
                (2.54, 12, 2.07, 179),
                (-1.367, -2.62, 0.696, 70),
                (-0.047, 2.076, 0.613, 41),
            ]
        for x, y, extent, num in clusters:
            for j in range(num):
                theta = rng.uniform(0, 2 * pi)
                X = x + rng.normal() * 0.386
                Y = y + rng.normal() * 0.609 * extent
                if abs(Y) > 16 or np.hypot(X - s.slot[0], Y - s.slot[1]) < 1.2:
                    continue
                h = float(s.height(X, Y))
                if not -0.387 < h < 0.72:
                    continue
                drift = V([cos(theta), sin(theta), 0])
                side = V([-sin(theta), cos(theta), 0])
                length = rng.uniform(0.65, 1.54)
                lean = rng.uniform(0.022, 0.25)
                if s.r >= 2:
                    length *= 0.86 + 0.388 * sin(0.82 * Y + 1.61 * X) ** 2
                    lean += 0.18 * cos(Y * 0.57)
                stem = V([X, Y, h - 0.06])
                if s.r >= 3:
                    lean *= 1.191
                    if Y < -0.97:
                        length *= 0.776
                v = V([stem + drift * lean * u * u + Z * length * u for u in np.linspace(0, 1, 6)])
                tint = V([0.138, 0.231, 0.038]) * rng.uniform(0.68, 1.24)
                if s.r >= 2:
                    tint = tint * V([1.26, 1.13, 1.19]) if j % 4 else V([0.418, 0.259, 0.094])
                if s.r >= 3:
                    tint = tint * V([0.91, 1.143, 1.668])
                ribbon(v, side, np.linspace(0.006, 0.002, 6), tint)
                for i in [1, 2, 3, 4]:
                    a = v[i]
                    d = drift * (1 if i % 2 else -1)
                    q = [
                        a + d * 0.296 * u + Z * length * (0.423 * u - 0.304 * u * u)
                        for u in np.linspace(0, 1, 6)
                    ]
                    ribbon(q, side, [0.004, 0.016, 0.019, 0.014, 0.009, 0.0003], tint)
                if s.r >= 3 and j % 4 == 0:
                    # Panicle side branches follow a spiral around the finer stem.
                    q = [v[-1] + Z * u * 0.239 + drift * 0.11 * u for u in [0, 0.27, 0.52, 0.76, 1]]
                    ribbon(q, side, [0.0024, 0.0021, 0.0017, 0.0012, 0.00036], V([0.49, 0.346, 0.14]))
                    for m in range(11):
                        a = (m + 0.31) / 12
                        start = v[-1] + Z * 0.239 * a + drift * 0.11 * a
                        tip = drift * 0.048 + V([cos(m * 2.399), sin(m * 2.399), 1.42]) * (
                            0.068 - 0.036 * a
                        )
                        ribbon(
                            [start, start + tip * 0.53 + Z * 0.016, start + tip],
                            side,
                            [0.0008, 0.006, 0.00036],
                            V([0.593, 0.424, 0.184]) * (0.641 + 0.34 * a),
                        )
                elif j % 4 == 0:
                    q = [v[-1] + Z * u * 0.222 + drift * 0.057 * u for u in [0, 0.18, 0.6, 1]]
                    ribbon(q, side, [0.005, 0.024, 0.027, 0.001], V([0.38, 0.214, 0.062]))
        f = V(f, "i")
        s.add("River reeds", "foliage", makeverts(V(p), f, V(c)), f, new=True)

    def light(s, t):
        d = s.sun.copy()
        d[2] += (0.00079 if s.i == 0 else 0.00034) * t
        return [unit(d), s.beam, s.ambient, s.hour, s.key + "-sky.npz"]

    def world(s, t):
        for n, m, v, f, poses, b, new in s.parts:
            if (
                len(poses) == 1
                and poses[0][1] == 0
                and not np.any(poses[0][0])
                and np.all(poses[0][2] == 1)
            ):
                yield n, m, v, f
                continue
            vv = []
            for p, a, d in poses:
                R = yaw(a)
                q = v.copy()
                q[:, :3] = v[:, :3] * d @ R + p
                q[:, 3:6] = unit(v[:, 3:6] / d) @ R
                q[:, 11:14] = v[:, 11:14] @ R
                vv.append(q)
            yield (
                n,
                m,
                np.vstack(vv),
                (f[None, :, :] + np.arange(len(vv))[:, None, None] * len(v)).reshape(-1, 3).astype("i"),
            )
