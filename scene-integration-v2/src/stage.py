from repairs import repair
from plan import *


# A weighted field shared by every layer, so sleeves follow the forearm
# and textile seams stay registered. Contact vertices all have zero weight.
def motion(v):
    p = v[:, :3]
    x, y, z = p.T

    def curve(a, b):
        t = np.clip((z - a) / (b - a), 0, 1)[:, None]
        return t * t * (3 - 2 * t)

    waist = curve(0.60, 1.28)
    neck = curve(1.29, 1.51)
    return [
        waist * np.cross(Z, p),
        waist * np.cross(X, p - [0, 0, 0.79]),
        waist * X,
        neck * np.cross(X, p - [0, 0, 1.42]),
        neck * np.cross(Z, p),
        waist * Z,
    ]


def driver(act, j, i, r):
    raw = np.load(ROOT / "sources" / (act + ".npz"))["state"]
    offset = (i * 7) % 110
    p = raw[offset : offset + 121, j]
    w = np.column_stack(
        [
            p[:, 22] * 0.54 + p[:, 1] * 0.24,
            p[:, 20] * 1.18 + 0.17 * p[:, 3],
            p[:, 4] + p[:, 17] * 0.038,
            p[:, 3] * 0.81,
            p[:, 1] * 0.74,
            p[:, 5],
        ]
    )
    return np.ascontiguousarray((w - w.mean(0)) * (1 if r == 1 else 1.25), "f")


class Player:
    def __init__(s, o, floor, i, j, act, r):
        s.o = o
        s.track = driver(act, j, i, r)
        source, *_ = load_asset(o["key"])
        gesture = r >= 3 and o["key"] == "speech0"
        if gesture:
            a = np.load(ROOT / "sources/figures/speech0.npz")
            b = a["tracking"]
            u = b[:, list(a["id"]).index("wristR")] - b[:, list(a["id"]).index("elbowR")]
            # Rotate the exposed forearm about the delivered elbow, using
            # the original signed elevation, including pauses between phrases.
            phi = np.unwrap(np.arctan2(u[:, 2], u[:, 1]))
            a0 = (i * 7) % 110
            angle = -0.38 * (phi[a0 : a0 + 121] - phi[72])
            s.track = np.column_stack([s.track, np.sin(angle), np.cos(angle) - 1]).astype("f")
        s.parts = []
        s.gaps = []
        s.deltas = []
        s.anchors = []
        t = V(o["position_m"])
        sign = -1 if o["axis_offset"] == 180 else 1
        for role, m, tag, v, f in source:
            v = v.copy()
            v[:, :3] *= o["scale"]
            p = v[:, :3]
            if sign == -1:
                p[:, :2] *= -1
                v[:, 3:5] *= -1
                v[:, 11:13] *= -1
            if r >= 2 and m == "robe16":
                hem = p[:, 2] < 0.63
                p[hem, :2] *= (1 - 0.235 * np.clip((0.63 - p[hem, 2]) / 0.395, 0, 1))[:, None]
                # Vary the dye and value while preserving woven highlights
                dye = [
                    [0.87, 0.66, 0.48],
                    [0.78, 0.96, 1.4],
                    [0.96, 0.81, 0.64],
                    [0.61, 1, 1.36],
                    [1, 0.68, 0.54],
                    [0.81, 1.09, 1.14],
                    [0.81, 0.83, 1.18],
                    [0.86, 1.03, 0.8],
                    [0.91, 0.92, 0.88],
                ][i - 5]
                v[:, 8:11] = np.clip(v[:, 8:11] * dye, 0, 1)
            rot = yaw(o["yaw_deg"])
            nn = motion(v)
            if gesture:
                elbow = p - [-0.24, -0.104, 1.037]
                delta = elbow.copy()
                delta[:, 0] = 0
                bend = np.clip((-p[:, 0] - 0.011) / 0.087, 0, 1) * np.clip((-p[:, 1] - 0.071) / 0.081, 0, 1)
                bend *= np.clip((1.243 - p[:, 2]) / 0.20, 0, 1)
                bend *= int(m == "body14")
                bend = (bend**2 * (3 - 2 * bend))[:, None]
                nn.extend([bend * np.cross(X, delta), bend * delta])
            delta = np.array([b @ rot for b in nn], "f")
            s.deltas.append(delta)
            s.parts.append((role + str(j), m, tag, v, f))
            xloc = p[:, 0].copy()
            p[:] = p @ rot + t
            v[:, 3:6] = v[:, 3:6] @ rot
            v[:, 11:14] = v[:, 11:14] @ rot
            # A shallow sole conformer, anchored at the ankle.
            ii = p[:, 2] - t[2] < 0.16
            if ii.any():
                z = p[ii, 2] - t[2]
                hh, _ = floor.ground(p[ii, :2], t[2] + 0.19)
                dz = np.clip(hh - t[2], -0.026, 0.026)
                p[ii, 2] += dz * np.clip(1 - z / 0.16, 0, 1)
                low = z < 0.003
                ids = np.flatnonzero(ii)[low]
                if len(ids):
                    s.gaps.extend(np.column_stack((xloc[ids], p[ids, 2] - hh[low])))
                    s.anchors.extend(np.column_stack((xloc[ids], p[ids])))
        s.gaps = np.array(s.gaps)
        s.anchors = np.array(s.anchors)

    def posed(s, f):
        out = []
        for d, (k, m, t, v, b) in zip(s.deltas, s.parts):
            w = v.copy()
            w[:, :3] += (s.track[f] @ d.reshape(len(d), -1)).reshape(-1, 3)
            out.append((k, m, t, w, b))
        return out

    def markers(s):
        t = V(s.o["position_m"])
        out = []
        for direction, side in [(-1, "left"), (1, "right")]:
            a = s.anchors[s.anchors[:, 0] * direction > 0, 1:]
            xy = a[:, :2] @ yaw(-s.o["yaw_deg"])[:2, :2]
            for role, idx in [("foot", np.argmax(xy[:, 1])), ("toe", np.argmin(xy[:, 1]))]:
                out.append((side + "_" + role, np.broadcast_to(a[idx], (121, 3))))
        v = np.concatenate([v[:, :3] for *_, v, f in s.parts])
        for name, where, rule in [
            ("hips", 0.51, "core"),
            ("left_hand", 0.60, "left"),
            ("right_hand", 0.60, "right"),
            ("left_upperarm", 0.80, "left"),
            ("right_upperarm", 0.80, "right"),
            ("head", 0.92, "core"),
        ]:
            delta = np.concatenate(s.deltas, axis=1) if name == "hips" else delta
            a = (v - t) @ yaw(-s.o["yaw_deg"])
            h = a[:, 2].max()
            score = abs(a[:, 2] - where * h) * 2 + (
                0.45 * np.abs(a[:, 0]) if rule == "core" else a[:, 0] * (1 if rule == "left" else -1)
            )
            idx = score.argmin()
            out.append((name, v[idx] + s.track @ delta[:, idx]))
        return out


class Stage:
    def __init__(s, d, r=3):
        s.d = d
        s.r = r
        s.place = repair(cut(load_asset(d["place"])[0], d["origin"]), d["id"], r)
        floor = Rays(s.place)
        s.cast = [Player(o, floor, d["id"], j, d["act"], r) for j, o in enumerate(d["actors"])]
        s.view = d["view"]
        s.light = d["light"]

    def world(s, f):
        return s.place + sum([c.posed(f) for c in s.cast], [])


def make(i, r=3):
    if r not in [1, 2, 3]:
        raise ValueError("revision")
    d = read(ROOT / f"scenes/{i:02}.json")
    if r < 3:
        d.update(read(ROOT / f"history/round{r}.json")[str(i)])
    return Stage(d, r)


def draw(s, f=48, width=640, aa=1, ao=3):
    items = s.world(f)
    ray = Rays(items, s.r, True)
    if s.r >= 2:
        lib.revision(s.r, s.d["id"])
        if s.d["id"] == 10:
            if not hasattr(s, "dome"):
                s.dome = np.ascontiguousarray(np.load(ROOT / "sources/galilee-sky.npz")["dome"], "f")
                s.waves = np.ascontiguousarray(np.loadtxt(ROOT / "sources/waves.txt"), "f")
            lib.set_env(ptr(s.dome), s.dome.shape[1], ptr(s.waves))
    c = s.view
    l = s.light
    H = width * 9 // 16
    a = V([*c["eye"], *c["look"], np.degrees(2 * np.arctan(18 / c["lens"]))], "f")
    lib.prepare(width, H, ao, aa, int(l["indoor"]), ptr(a))
    b = V(
        [
            *l["sun"],
            *l["rgb"],
            *l["fill"],
            l["exposure"],
            float(l["indoor"]),
            *l["lamp"],
            *l["color"],
            l["power"],
            f / 24,
        ],
        "f",
    )
    out = np.empty((H, width, 3), "u1")
    lib.render(ptr(b), min(aa, 4), ptr(out))
    count = np.zeros(len(items), "i")
    lib.counts(ptr(count))
    return out, [
        int(sum(n for (role, *_), n in zip(items, count) if role.endswith(str(k))) / aa) for k in range(2)
    ]
