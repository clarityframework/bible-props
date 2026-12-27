"""Read the cards independently, create 1.70 m substitutes and probe real triangles."""

import atrium as A
from atrium import *
import time, tempfile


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


def check(path):
    a = json.loads(path.read_text())
    i = ids.index(a["name"]) + 1
    assert a["module"] == "atrium.py" and a["call"] == a["name"] + "()"
    start = time.perf_counter()
    s = getattr(A, a["call"][:-2])()
    g = s.group()
    from render import prepare

    w = list(s.at(g, 0))
    prepare(w)
    sec = time.perf_counter() - start
    assert sec <= 60
    assert json.loads(json.dumps(card(i, s), default=native)) == a
    with tempfile.TemporaryDirectory() as tmp:
        check = Path(tmp) / "test.glb"
        glb(s, g, check)
        raw = (ROOT / "scenes" / (a["name"] + ".glb")).read_bytes()
        assert raw == check.read_bytes() and len(raw) <= 30000000

    def triangles(names):
        return np.vstack([v[f, :3] for n, _, v, f in w if n in names]).astype(float)

    ground = triangles(["flags", "paving", "dais", "stairs", "steps", "platform", "border"])
    solid = triangles(
        [
            "walls",
            "portal",
            "boards",
            "returns",
            "aisle",
            "column",
            "pier",
            "seal",
            "ceiling",
            "end",
            "plinth",
            "rear",
            "rock",
            "apse",
            "roof",
            "vault",
            "paving",
            "shelf",
            "flags",
            "font",
            "platform",
        ]
    )
    view = []
    for b in a["views"]:
        p, q = V(b["eye"]), V(b["look"])
        depth = ray(solid, p, q - p)
        assert depth > 0.52 * np.linalg.norm(q - p), (path, depth)
        view.append(round(depth, 4))
    zfun = getattr(A, a["ground"].split("(")[0])
    gaps = []
    for kind in ["stand", "seat"]:
        for slot in a.get(kind, []):
            x, y, *rest, yaw = slot
            z = zfun(x, y)
            if rest:
                pos = V([x, y, rest[0] + 0.062])
                assert abs(ray(triangles(["stool"]), pos, -Z) - 0.062) < 0.003
            standin = Set(i, 4)
            person(standin, [x, y, z], yaw, 1.70, 0, seated=bool(rest))
            # Probe both sole centres and the front/back of each contact patch.
            for j in (1, -1):
                for r in (-0.058, 0, 0.058):
                    pos = V([x, y, z]) + V([0.121 * j, (0.48 if rest else 0.077) + r, 0]) @ T(
                        np.radians(yaw - 90)
                    )
                    ground_z = z + 0.132 - ray(ground, pos + 0.132 * Z, -Z)
                    gaps.append(abs(ground_z - z))
            sole = min(v[:, 2].min() for n, k, v, f in standin.group() if n.startswith("sandal"))
            assert abs(sole - z) < 0.002
    assert max(gaps) < 0.01
    return dict(
        name=a["name"],
        slots=len(gaps) // 6,
        max_mm=round(max(gaps) * 1000, 6),
        view_m=view,
        prep_s=round(sec, 5),
        bytes=len(raw),
        triangles=sum(len(f) for _, _, w, f in g),
    )


if __name__ == "__main__":
    paths = sorted(ROOT.glob("*.part.json"))
    assert len(paths) == 6
    test = [check(path) for path in paths]
    print(test)
    write("results/cards.json", test)
