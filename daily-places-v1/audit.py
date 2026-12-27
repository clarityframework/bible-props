"""Check the transferred GLBs, period rules and face and hand visibility."""

import ctypes as C
import json, csv, struct
from pathlib import Path
import numpy as np
from objects import ALLOWED, PERIODS
from stages import KEYS
from mesh import V, X, Y, Z, unit
from stone import Site
from view import pack, draw


def read(p):
    file = p.read_bytes()
    tag, ver, size, n, j = struct.unpack("<4s4I", file[:20])
    assert (tag, ver, size, j) == (b"glTF", 2, len(file), 0x4E4F534A) and size <= 30000000
    d = json.loads(file[20 : 20 + n])
    blob = file[28 + n :]

    def section(i):
        v = d["bufferViews"][i]
        s = v.get("byteOffset", 0)
        return memoryview(blob)[s : s + v["byteLength"]]

    def val(i):
        a = d["accessors"][i]
        v = np.frombuffer(
            section(a["bufferView"]), {5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        )
        assert np.isfinite(v).all()
        return v.reshape(a["count"], -1)

    for im in d["images"]:
        assert section(im["bufferView"])[:8] == b"\x89PNG\r\n\x1a\n"
    parts = []
    for node in d["nodes"]:
        for pr in d["meshes"][node["mesh"]]["primitives"]:
            for i in pr["attributes"].values():
                val(i)
            v = val(pr["attributes"]["POSITION"])[:, [0, 2, 1]] * [1.0, -1.0, 1.0]
            f = val(pr["indices"]).reshape(-1, 3)
            assert f.max() < len(v)
            parts.append((node["name"], v, f))
    return parts


def raycast(parts, orig, dest):
    lib = C.CDLL(str(Path(__file__).with_name("query.so")))
    p = C.c_void_p
    i = C.c_int
    lib.hits.argtypes = [p, i, p, i, p, p, i, p, p]
    v = np.ascontiguousarray(np.concatenate([p for _, p, _ in parts]), "f")
    offsets = np.cumsum([0] + [len(p) for _, p, _ in parts])
    f = np.ascontiguousarray(np.vstack([q + base for base, (_, _, q) in zip(offsets, parts)]), "i")
    orig = np.ascontiguousarray(orig, "f")
    dest = np.ascontiguousarray(dest, "f")
    assert orig.shape == dest.shape == (len(orig), 3)
    out = np.empty(len(orig), "i")
    depth = np.empty(len(orig), "f")
    assert (
        lib.hits(
            v.ctypes.data,
            len(v),
            f.ctypes.data,
            len(f),
            orig.ctypes.data,
            dest.ctypes.data,
            len(orig),
            out.ctypes.data,
            depth.ctypes.data,
        )
        == 0
    )
    names = [key for key, _, _ in parts] + ["-"]
    result = np.searchsorted(np.cumsum([len(q) for _, _, q in parts]), out, side="right")
    result[out < 0] = -1
    return np.array(names)[result], depth


def group(origin, seed=591):
    model = Site("Gauge", seed, 0.4, 0.42, 0)
    tests = []
    for row in range(3):
        for j in range(5):
            a = V(origin) + [(j - 2) * 1.231 + 0.26 * (row % 2), 1.113 * (row - 1), 0]
            n = f"{row + 1}-{j + 1}"
            mat = "figure"
            model.node = n + "/Body"
            for x in [-0.105, 0.105]:
                model.rod(a + x * X, a + x * X + 0.936 * Z, 0.078, mat, 9)
            model.oval(a + Z * 1.139, [0.222, 0.141, 0.349], mat, n=11, b=8, power=0.82)
            model.rod(a + Z * 1.365, a + Z * 1.514, 0.076, mat)
            model.node = n + "/Head"
            c = a + Z * 1.58
            model.oval(c, [0.094, 0.109, 0.12], "honey", n=20, b=12)
            for offset in [0, 0.055 * X, -0.055 * X, 0.06 * Z, -0.06 * Z]:
                tests.append((model.node, c + offset))
            for side in [-1, 1]:
                arm = a + X * 0.192 * side
                elbow = arm + 0.125 * X * side - 0.096 * Y + 1.041 * Z
                palm = arm + 0.093 * X * side - 0.321 * Y + 1.178 * Z
                model.node = n + "/Arm"
                model.rod(arm + Z * 1.349, elbow, 0.057, mat, 10, end=0.049)
                model.rod(elbow, palm, 0.046, mat, 10, end=0.039)
                model.node = n + "/Hand" + str(side)
                model.oval(palm, [0.057, 0.078, 0.067], "chalk", n=15, b=10)
                for offset in [0, 0.029 * X, -0.029 * X, 0.035 * Z, -0.035 * Z]:
                    tests.append((model.node, palm + offset))
    return model, tests


def stations(origin, parts):
    marker, tests = group(origin)
    pieces = parts + [(p.node, p.p, p.f) for p in marker.parts]
    points = np.array([p for _, p in tests])
    targets = np.array([n for n, _ in tests])
    shots = []
    for z in (4.81, 5.62, 6.674, 7.66, 3.64, 3.4, 3.87, 4.15, 4.46, 4.631):
        for x in (
            -2.37,
            1.81,
            0.0,
            -0.89,
            1.04,
            2.81,
            -1.741,
            -1.233,
            -0.515,
            0.497,
            1.478,
            2.184,
            3.493,
            -3.253,
        ):
            eye = V(origin) + [x, -6.82, z]
            at = V(origin) + Z * 1.164
            d = unit(at - eye)
            right = unit(np.cross(d, Z))
            offset = points - eye
            uv = (offset @ V([right, np.cross(right, d)]).T) / (offset @ d)[:, None]
            fov = np.degrees(2 * np.arctan(np.max(abs(uv) * [1, 16 / 9]) * 1.112))
            shots.append([eye, at, fov])
    names, _ = raycast(
        pieces, np.repeat([s[0] for s in shots], len(tests), axis=0), np.tile(points, (len(shots), 1))
    )
    n = (names.reshape(len(shots), -1) == targets).sum(1)
    good = [s for s, a in zip(shots, n) if a == len(tests)]
    return good, marker, int(n.max())


def audit(root, report):
    report.mkdir(exist_ok=True, parents=True)
    records = []
    for era in PERIODS:
        counts = {}
        for key in KEYS:
            p = root / era / (key + ".glb")
            d = json.loads(p.with_suffix(".json").read_text())
            assert d["kind"] == key and d["era"] == era and d["bytes"] == p.stat().st_size
            parts = read(p)
            used = [i[1] for i in d["objects"]]
            violations = [i for i in used if era[0] not in ALLOWED[i]]
            assert not violations
            assert (16 if era == "east" else 15) in used
            for i in used:
                counts[i] = counts.get(i, 0) + 1
            if key == "house":
                assert len(d["cushions"]) == 20
                centers = V(d["cushions"])
                assert np.min(np.linalg.norm(centers[:, None] - centers, axis=-1) + np.eye(20)) > 0.89
            if key == "market":
                x0, x1, y0, y1 = d["walk"][0]
                points = np.array(
                    [[x, y, 0.05] for x in np.linspace(x0, x1, 110) for y in np.linspace(y0, y1, 40)]
                )
                names, _ = raycast(parts, points, points + 1.8 * Z)
                assert np.all(names == "-"), set(names)
            n = 0
            if d["group"]:
                good, m, best = stations(d["group"], parts)
                n = len(good)
                print(key, "best", best, "cameras", n, flush=True)
                assert n >= 4
                dest = report / era
                dest.mkdir(exist_ok=True)
                name = dest / (key + ".json")
                name.write_text(json.dumps(good, default=lambda v: v.tolist(), indent=1))
                if era == "east":
                    from stages import build

                    a = build(key, era, d["seed"])
                    image, _ = draw(pack(a, m), good[0], a.hour, 960, 1, 8)
                    image.save(dest / (key + ".jpg"), quality=91)
            records.append(
                [
                    era,
                    key,
                    len(used),
                    len(violations),
                    n,
                    p.stat().st_size,
                    sum(len(f) for _, _, f in parts),
                ]
            )
        print(era, counts, flush=True)
    with open(report / "checks.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "era",
                "place",
                "dated_instances",
                "out_of_range",
                "clear_group_views",
                "bytes",
                "triangles",
            ]
        )
        w.writerows(records)


if __name__ == "__main__":
    audit(Path("assets"), Path("reports"))
