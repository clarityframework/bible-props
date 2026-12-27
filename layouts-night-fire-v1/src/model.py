"""One tessellation for staging, lighting, intersection checks and temporary GLBs."""

from arrange import *
import mesh
from itertools import combinations
from functools import lru_cache

library = dict(np.load(ROOT / "forms.npz", allow_pickle=False))


def solid(m, l):
    w, d, h = m["size_m"]
    a = w / 2
    b = d / 2
    v = np.array(
        [
            [-a, -b, 0],
            [a, -b, 0],
            [a, b, 0],
            [-a, b, 0],
            [-a, -b, h],
            [a, -b, h],
            [a, b, h],
            [-a, b, h],
        ]
    )
    f = [
        [0, 3, 2, 1],
        [4, 5, 6, 7],
        [0, 1, 5, 4],
        [1, 2, 6, 5],
        [2, 3, 7, 6],
        [3, 0, 4, 7],
    ]
    if m["kind"] == "road":
        v = []
        f = []
        for i, (y, z) in enumerate(l["hill"]):
            v.extend(
                [
                    [-a, y - 25, 0],
                    [a, y - 25, 0],
                    [a, y - 25, z + 0.248],
                    [-a, y - 25, z + 0.248],
                ]
            )
            if i:
                for k in range(4):
                    t = (k + 1) % 4
                    f.append([4 * i - 4 + k, 4 * i + k, 4 * i + t, 4 * i - 4 + t])
        i = 4 * i
        f.extend([[0, 1, 2, 3], [i + 3, i + 2, i + 1, i]])
    p = V(v)[V(f)].reshape(-1, 3)
    a, b, c, d = p.reshape(-1, 4, 3).transpose(1, 0, 2)
    n = np.repeat(unit(np.cross(b - a, c - a)), 4, axis=0)
    t = colors[m["kind"]]
    return np.c_[p, n, np.tile(t, (len(p), 1)), np.zeros(len(p))], np.arange(
        len(p)
    ).reshape(-1, 4)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)


def asset(m, l):
    k = m["kind"]
    r = spin(m["yaw_deg"] * D)
    if k in forms:
        v, f = library[k + "_v"].astype(float), library[k + "_f"]
    else:
        v, f = solid(m, l)
    if "tint" in m:
        v[:, 6:9] = m["tint"]
    v[:, :3] = v[:, :3] @ r.T * m.get("scale", 1) + V(m["at_m"])
    v[:, 3:6] = unit(v[:, 3:6] @ r.T)
    return np.float32(v), np.int32(f)


def parts(l, probe=False):
    p = [(m, *asset(m, l)) for m in l["objects"]]
    if probe:
        m = dict(
            id="test",
            kind="walker",
            at_m=l["check_stand"],
            yaw_deg=0,
            scale=1.7 / forms["walker"]["size"][2],
            support="ground",
            pose="standing",
        )
        p.append((m, *asset(m, l)))
    return p


def testfile(l, path):
    mesh.parts.clear()
    for m, v, f in parts(l, True):
        k = m["kind"]

        def write(label, idx):
            ix, triangles = np.unique(idx, return_inverse=True)
            if not len(ix):
                return
            mesh.MATS[label] = (None, 1, 0.9, 0)
            mesh.parts[label + "_" + m["id"]][label].append(
                (
                    v[ix, :3],
                    v[ix, 3:6],
                    np.zeros((len(ix), 2), "f"),
                    v[ix, 6:9],
                    np.int32(triangles.reshape(-1, 3)),
                )
            )

        if "pose" in m:
            skin = v[f[:, 0], 9] == 1
            write("Body_Person", f[skin])
            write("Cloth_Robe", f[~skin])
        else:
            write("Prop_" + ("hearth" if k == "fire" else k), f)
    mesh.save(path, [])


def audit(l, verbose=False):
    from check import Surface

    p = parts(l, True)
    b = [(v[:, :3].min(0), v[:, :3].max(0)) for m, v, f in p]
    errors = []

    @lru_cache(None)
    def tree(i):
        m, v, f = p[i]
        return Surface(f).update(v[:, :3])

    gap = []
    for i, (m, v, f) in enumerate(p):
        lo, hi = b[i]
        k = m["kind"]
        if m["support"] == "datum":
            continue
        if k == "torch":
            j = int(m["support"][1:])

            def meets(t):
                off = spin(m["yaw_deg"] * D) @ V([0, t, 0.0])
                return tree(j).hits(Surface(f).update(v[:, :3] + off))[0] > 0

            if not meets(0.001):
                errors.append(("grip", m["id"]))
            continue
        if (
            m["support"] == "wall"
            or m["kind"] == "timber"
            and m["role"] == "窓の桟"
            or k in ("window", "gold")
            and lo[2] > 0
        ):
            # Fixtures must actually meet a backing piece. Probe the six
            # signed directions to allow for the join clearance at a window.
            faces = Surface(f)
            choices = [
                j
                for j, (a, c) in enumerate(b)
                if i != j and np.all(np.minimum(c, hi) + 0.0004 >= np.maximum(a, lo))
            ]
            if not any(
                tree(j).hits(faces.update(v[:, :3] + dir * 0.0004))[0]
                for j in choices
                for dir in np.vstack([np.eye(3), -np.eye(3)])
            ):
                errors.append(("fixture", m["id"]))
            continue
        if m["support"] == "ground" or l["hill"]:
            z = 0.0
            if l["hill"]:
                z = np.interp(v[:, 1], *V(l["hill"]).T)
                if np.min(v[:, 2] - z) < -0.00001:
                    errors.append(("bank", m["id"]))
        else:
            j = int(m["support"][1:])
            z = b[j][1][2]
            if not np.any(
                ((v[:, :2] >= b[j][0][:2]) & (v[:, :2] <= b[j][1][:2])).all(1)
                & (v[:, 2] < z + 0.001)
            ):
                errors.append(("base", m["id"]))
        gap.append(float(np.min(v[:, 2] - z)))
        if abs(gap[-1]) > 0.001:
            errors.append(("air", m["id"], gap[-1]))
    for i, j in combinations(range(len(p)), 2):
        m, v, f = p[i]
        n, w, g = p[j]
        overlap = np.minimum(b[i][1], b[j][1]) - np.maximum(b[i][0], b[j][0])
        if overlap.min() <= 0.000003:
            continue
        if m["kind"] == "road":
            pts = w[:, :3]
            zz = np.interp(pts[:, 1], *V(l["hill"]).T)
            if min(pts[:, 2] - zz) >= -0.000003 and np.ptp(zz) < 0.000003:
                continue
        hits, _ = tree(i).hits(tree(j))
        if hits:
            errors.append((i, m["kind"], j, n["kind"], hits))
    if errors or verbose:
        print(l["id"], len(p), round(max(map(abs, gap)), 6), errors)
    return errors, max(map(abs, gap))


if __name__ == "__main__":
    for i in range(12):
        for j in range(5):
            l = build(i, j)
            if sys.argv[1:]:
                testfile(l, Path(sys.argv[1]) / (l["id"] + ".glb"))
            else:
                audit(l)
