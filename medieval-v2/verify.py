"""Read public cards as data. Place standing and seated scale figures."""

from pathlib import Path
import importlib, ast, json, sys
import numpy as np
from build import make, YEARS, check
from view import pack
from review import reference
from visit import card, Floor, TITLES
from inspect_glb import table
from mesh import V, rz, Z, X, Y
from math import pi
from harvest import MARKET, HERBS
from quill import lines, text_for


def invoke(data):
    assert data["module"] == "build.py"
    module = importlib.import_module(Path(data["module"]).stem)
    call = ast.parse(data["call"], mode="eval").body
    assert isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == "make"
    return getattr(module, call.func.id)(
        *[ast.literal_eval(t) for t in call.args],
        **{kw.arg: ast.literal_eval(kw.value) for kw in call.keywords},
    )


def figure(floor, where, sitting=False):
    x, y, *rest = where
    a = rest[-1]
    z = rest[0] if sitting else floor.height(x, y)
    c = V([x, y, 0 if sitting else z])
    r = rz(a * pi / 180)
    v = reference([0.0, 0.0, 0.0])
    if sitting:
        # The same 1.70 m figure, flexed at hip and knee.
        from stone import Site

        v2 = Site("Seated", 3, 0, 0, 1)
        v2.parts = [v.parts[i] for i in [0, 1, 2, 3, 7, 8, 12, 13]]
        for p in v2.parts:
            p.p[:, 2] += z - 0.749
        for sign in (-1, 1):
            hip = V([sign * 0.096, 0, z + 0.103])
            knee = V([sign * 0.096, 0.326, 0.477])
            v2.rod(hip, knee, 0.086, "figure")
            v2.rod(knee, [sign * 0.096, 0.326, 0.067], 0.059, "figure")
            v2.oval([sign * 0.096, 0.385, 0.04], [0.061, 0.143, 0.04], "figure")
        v = v2
    for p in v.parts:
        p.p[:] = c + p.p @ r.T
    shoe = [p for p in v.parts if abs(float(p.p[:, 2].min()) - c[2]) < 1e-5]
    assert len(shoe) == 2
    errors = []
    for p in shoe:
        b = p.p[p.p[:, 2].argmin()].astype(float)
        errors.extend(
            abs(b[2] - floor.height(*(b + r @ [dx, dy, 0])[:2]))
            for dx in [-0.046, 0, 0.046]
            for dy in [-0.105, 0, 0.105]
        )
    if sitting:
        assert abs(floor.height(x, y, 0.512) - z) < 0.001 and abs(z - 0.44) < 0.007
    else:
        assert floor.clear(c)
    assert max(errors) <= 0.01, (where, max(errors))
    return max(errors)


def routes(s):
    floor = s.walkable()
    out = []
    for tag, (x, y, z, q) in getattr(s, "routes", {}).items():
        r = rz(q * pi / 2)
        if tag == "gate":
            continue
        c = V([x, y, z])
        # 52.2 cm wide, 1.7 m tall swept corridor on both sides of the threshold.
        v = abs(r @ V([0.261, 1.489, 1.7]))
        lo = c - v
        lo[2] = 0.014
        mask = np.all((floor.top > lo) & (floor.bottom < c + v), axis=1)
        if mask.any():
            bad = int(floor.owner[np.flatnonzero(mask)[0]])
            raise ValueError((s.root, tag, bad, s.parts[bad].node))
        gaps = [abs(s.ground(*(c + r @ [0, u, 0])[:2])) for u in np.linspace(-1.48, 1.48, 31)]
        assert max(gaps) <= 0.01, (s.root, tag, max(gaps))
        out.append([s.root, tag, x, y, q * 90, len(gaps), round(max(gaps) * 1000, 6)])
    return out


def verify(k, write):
    path = Path(k + ".part.json")
    if write:
        s = make(k)
        d = card(s)
        path.write_text(json.dumps(d, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
        del s
    d = json.loads(path.read_text())
    s = invoke(d)
    assert d == card(s)
    check(s, pack(s))
    floor = s.walkable()
    positions = []
    views = []
    for key in ("stand", "seat"):
        for where in d.get(key, []):
            highest = figure(floor, where, key == "seat")
            z = where[2] if key == "seat" else s.ground(*where[:2])
            positions.append([k, key, *where[:2], z, where[-1], round(highest * 1000, 6)])
    for key, v in zip(TITLES[k][2].split(), d["views"], strict=True):
        eye = V(v["eye"])
        aim = V(v["look"])
        n = aim - eye
        a = np.cross(n, Z)
        a /= np.linalg.norm(a)
        b = np.cross(a, n)
        b /= np.linalg.norm(b)
        rays = [
            floor.ray(eye, aim + np.linalg.norm(n) * (u * a + w * b))
            for u in [-0.065, 0, 0.065]
            for w in [-0.052, 0, 0.052]
        ]
        assert min(rays) > 0.3, (k, key, rays)
        assert abs(np.degrees(2 * np.arctan(18 / v["lens"])) - s.shots[key][2]) < 1.0e-6
        views.append([k, key, len(rays), round(min(rays), 6), round(rays[4], 6)])
    if k == "market":
        assert s.crops == [tag for group in MARKET for tag in group]
        assert set(s.crops) == {"apple", "pear", "turnip", "onion", "beans", "cabbage"}
    if k == "cloister":
        assert set(HERBS) == {"sage", "lavender", "fennel", "leek"}
        assert {p.node.split(".")[-1] for p in s.parts if p.node.startswith("cloister.herbs.")} == set(
            HERBS
        )
    if k == "ward":
        assert not any(p.mat in ("rouge", "red") for p in s.parts)
    if k == "bridge":
        courses = [r for r in s.joints if r[0] == "bridge.drum_tower"]
        assert len(courses) == 36 * 23 * 2
        assert len({round(c[1], 6) for c in courses[: 36 * 23]}) == 36
        assert len({round(c[1], 6) for c in courses[36 * 23 :]}) == 36
    j = np.array([r[1:] for r in s.joints])
    layers = []
    if j.size:
        assert j[:, 2].min() >= 0.003 and j[:, 2].max() <= 0.008
        layers = [
            [
                k,
                len(j),
                j[:, 0].min(),
                j[:, 0].max(),
                round(j[:, 2].min() * 1000, 3),
                round(j[:, 2].max() * 1000, 3),
            ]
        ]
    print(k, len(positions), len(views), flush=True)
    return positions, views, routes(s), layers


def main(write, names):
    tables = [[], [], [], []]
    for k in names or YEARS:
        for t, r in zip(tables, verify(k, write)):
            t.extend(r)
    if not names:
        table("figures", "stage type x_m y_m z_m angle_deg max_sole_mm", tables[0])
        table("sights", "stage view rays min_hit_capped_5m centre_hit_capped_5m", tables[1])
        table("passages", "stage door x_m y_m angle_deg floor_samples max_error_mm", tables[2])
        table("stone", "stage cut_blocks course_min_m course_max_m bed_min_mm bed_max_mm", tables[3])
        assert len(tables[2]) == 16
    for i in (0, 1):
        assert len(lines(i)) == 20
        assert text_for(i) == text_for(i)[0] + " ".join(lines(i))


if __name__ == "__main__":
    main("--write" in sys.argv, [k for k in sys.argv[1:] if k != "--write"])
