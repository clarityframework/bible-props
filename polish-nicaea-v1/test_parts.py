import lake as A
from lake import *
from draw import prepare, lib, ptr
import tempfile


def ray(tris, origin, direction):
    d = unit(V(direction, dtype=float))
    a, b, c = tris.transpose(1, 0, 2)
    q = origin - a
    u = b - a
    v = c - a

    def dot(x, y):
        return np.sum(x * y, axis=1)

    r = np.cross(d, v)
    det = dot(u, r)
    ok = abs(det) > 1e-11
    det[~ok] = 1
    x = dot(q, r) / det
    j = np.cross(q, u)
    y = (j @ d) / det
    t = dot(v, j) / det
    return t[ok & (x >= -1e-7) & (y >= -1e-7) & (x + y <= 1.0000001) & (t > 0.0001)].min(initial=1e5)


def substitute(seated, angle, place):
    # 1.79 m standing reference, rotated into the 44 cm seated pose by the original garment package.
    data = model("seat1" if seated else "speech0")
    shape = {n[:-2]: p.astype(float) for n, p in data.items() if n.endswith("_p")}
    h = 1.79 if seated else shape["look_body14"][:, 2].max() - shape["sandal17"][:, 2].min()
    ratio = 1.70 / h
    for v in shape.values():
        v[:, :2] *= ratio
        if seated:
            z = v[:, 2]
            v[:, 2] = np.where(z < 0.44, z, 0.44 + (z - 0.44) * ratio)
        else:
            v[:, 2] *= ratio
        v[:] = v @ yaw(angle + (90 if seated else -90)) + place
    assert abs(ratio * h - 1.7) < 1e-6
    return shape


def check(path):
    a = json.loads(path.read_text())
    name = a["name"]
    assert name in keys and a["module"] == "lake.py" and a["call"] == name + "()"
    start = time.perf_counter()
    s = getattr(A, a["call"][:-2])()
    prepare(s, 1280, 4, 9)
    prep = time.perf_counter() - start
    assert prep <= 60 and json.loads(json.dumps(card(s), default=put)) == a
    w = list(s.world(0))
    targets = [new for _, m, *_, new in s.parts if NAMES.index(m) != 16]
    counts = np.zeros(len(targets), "i")
    lib.counts(ptr(counts))
    inherited = 1 - counts[np.array(targets)].sum() / counts.sum()
    assert inherited > 0.8
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "scene.glb"
        glb(s, copy)
        raw = (ROOT / "scenes" / (name + ".glb")).read_bytes()
        assert copy.read_bytes() == raw and len(raw) < 30000000
        assert json.loads((ROOT / "scenes" / (name + ".json")).read_text()) == json.loads(
            json.dumps(layout(s), default=put)
        )

    def triangles(names):
        return np.vstack([v[f, :3] for n, _, v, f in w if n in names]).astype(float)

    ground = triangles(("Paving", "Inlay", "Cut lozenge", "Ground", "Mortar"))
    solid = triangles(
        (
            "Bay / Flank",
            "Bay / Inset revetment",
            "Bay / Clerestory pier",
            "Bay / Spandrel",
            "Peristyle / Order",
            "Order",
            "Tympanum",
            "Tile roof",
            "Paving",
            "Core",
            "Frame",
            "Header",
            "Pier",
            "Border",
            "Paint",
            "Stucco",
            "Sill",
            "Roof",
            "Window bars",
            "Mortar",
            "Hills",
            "Ground",
            "Lake",
            "Rack",
            "Archives",
        )
    )
    views = []
    for item in a["views"]:
        p = V(item["eye"])
        dest = V(item["look"])
        depth = ray(solid, p, dest - p)
        assert depth > np.linalg.norm(dest - p) * 0.52, (name, depth)
        views.append(round(depth, 4))
    zfun = getattr(A, a["ground"].split("(")[0])
    gaps = []
    for seat in [False, True]:
        for x, y, *height, angle in a.get("seat" if seat else "stand", []):
            point = V([x, y, zfun(x, y)])
            if seat:
                p = V([x, y, height[0] + 0.062])
                assert abs(0.062 - ray(triangles(["Bench / Jointed planks"]), p, -Z)) < 0.003, (
                    x,
                    y,
                    height,
                )
                for dx in [-0.07, 0.07]:
                    assert abs(0.062 - ray(triangles(["Bench / Jointed planks"]), p + X * dx, -Z)) < 0.003
            mesh = substitute(seat, angle, point)
            soles = mesh["body" if seat else "sandal17"]
            for sign in [-1, 1]:
                mask = (soles - point) @ yaw(angle)[1] * sign > 0.028
                shoe = soles[mask]
                base = shoe[:, 2].min()
                contact = shoe[shoe[:, 2] < base + 0.006]
                u = (contact - point) @ yaw(angle)[0]
                for q in (contact.mean(0), contact[u.argmin()], contact[u.argmax()]):
                    p = V([q[0], q[1], base + 0.045])
                    error = abs(ray(ground, p, -Z) - 0.045)
                    assert error <= 0.01, (x, y, point, p, error)
                    gaps.append(error)
    return dict(
        key=name,
        load_s=round(prep, 3),
        bytes=len(raw),
        slots=len(gaps) // 6,
        sole_tests=len(gaps),
        max_gap_mm=round(1000 * max(gaps), 4),
        wall_depth_m=views,
        visible_meshes=int(sum(counts > 0)),
        new_meshes=int(sum((counts > 0) & targets)),
        input_share=round(float(inherited), 7),
        instances=len(layout(s)["parts"]),
    )


if __name__ == "__main__":
    rows = []
    for k in keys:
        r = check(Path(k + ".part.json"))
        print(r, flush=True)
        rows.append(r)
    save("results/parts.json", rows)
