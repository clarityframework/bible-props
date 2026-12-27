"""Test the saved cards against real triangles, with no mock floors."""

import ast, importlib, csv, hashlib, itertools
from lake import *
import view, ink
from PIL import Image


def table(name, columns, rows):
    with (ROOT / f"checks/{name}.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(columns.split())
        writer.writerows(rows)


def invoke(a):
    assert a["module"] == "lake.py"
    m = importlib.import_module(Path(a["module"]).stem)
    call = ast.parse(a["call"], mode="eval").body
    assert call.func.id == "make" and len(call.args) == 1 and not call.keywords
    return getattr(m, call.func.id)(ast.literal_eval(call.args[0]))


def points(q, n=13):
    return q * V([[cos(t), sin(t), 0] for t in np.arange(n) * 2 * pi / n] + [[0, 0, 0]])


def person(h=None):
    # +Y forward. Fixed 444 mm shins and 432 mm thighs flex in the sagittal plane.
    foot = 0.08
    knee = foot + 0.444
    hip = knee + 0.432 if h is None else h + 0.09
    stride = 0 if h is None else np.sqrt(0.432**2 - (knee - hip) ** 2)
    torso = 0.744
    s = Model()
    for d in (-0.103, 0.103):
        ankle = V([d, stride, foot])
        joint = V([d, stride, knee])
        origin = V([d, 0.0, hip])
        s.brick("Sole", [d, stride + 0.041, 0.035], [0.106, 0.246, 0.07])
        s.bar("Shin", ankle - 0.021 * Z, joint, 0.04, TUFA, FLAT, 10, 0.058)
        s.bar("Thigh", joint, origin, 0.059, TUFA, FLAT, 10, 0.087)
        s.bar("Arm", [d * 2, 0, hip + 0.51], [d * 1.72, 0.135, hip + 0.132], 0.043, TUFA, FLAT)
    s.profile("Torso", [0, 0, hip], [(0.134, -0.09), (0.156, 0), (0.171, 0.426), (0.085, 0.547)], TUFA)
    s.ball("Head", [0, 0, hip + torso - 0.126], [0.108, 0.117, 0.126], TUFA, 18)
    v = np.vstack([v[:, :3] for _, _, v, _, _ in s.items()])
    assert abs(v[:, 2].min()) < 1e-7 and abs(v[:, 2].max() - (hip + torso)) < 1e-5
    feet = V(
        [
            [x + dx, stride + y, 0]
            for x in (-0.103, 0.103)
            for dx in (-0.053, 0, 0.053)
            for y in (-0.082, -0.026, 0.041, 0.105, 0.164)
        ]
    )
    return v, feet, hip + torso


def placement(key, row, sitting, a):
    x, y, *q = row
    angle = q[-1]
    base = ground(x, y)
    h = q[0] - base if sitting else None
    pos = V([x, y, base])
    R = yaw(-np.radians(angle))
    v, feet, high = person(h)
    body = pos + v @ R
    soles = pos + feet @ R
    assert np.isfinite(body).all() and abs(body[:, 2].min() - base) < 1.0e-6
    shoe = np.abs(0.065 - cast(soles + 0.065 * Z, -Z)[0])
    assert max(shoe) <= 0.01, (key, row, shoe)
    # Check vertical paths through both lower legs and the torso of each proxy.
    clearance = points(a["clear_m"], 24) if h is None else points(0.223, 24)
    z0 = 0.019 if h is None else h + 0.016
    limit = cast(pos + clearance + z0 * Z, Z)[0].min()
    assert limit + z0 > high, (key, row, limit)
    if sitting:
        t, i = cast(
            pos + V([[dx, dy, h + 0.068] for dx in (-0.102, 0, 0.102) for dy in (-0.045, 0.049)]) @ R, -Z
        )
        support = abs(t - 0.068).max()
        assert support < 0.004 and all(
            "Jointed planks" in view.labels[j][1] or "Seat pad" in view.labels[j][1] for j in i
        ), (key, row, t, i)
        assert cast(soles + 0.028 * Z, Z)[0].min() > 0.52, (key, row)
    else:
        support = 0
    return [
        key,
        x,
        y,
        round(base, 6),
        q[0] if sitting else "",
        angle,
        round(1000 * max(shoe), 4),
        round(support * 1000, 4),
        round(high, 5),
    ]


def inspect(a, key):
    item = invoke(a)
    assert a == card(key)
    assert a.get("seat", []) == item["seat"]
    f = item["files"][0]
    assert f.stat().st_size <= 30_000_000 and min(a["size_m"]) > 0
    raw = f.read_bytes()
    gltf = json.loads(raw[20 : 20 + struct.unpack_from("<I", raw, 12)[0]])
    nbench = 0
    for i, m in enumerate(gltf["meshes"]):
        assert not any(
            x in m["name"].lower()
            for x in (
                "ogive",
                "pointed",
                "mitre",
                "crozier",
                "iconostasis",
                "dome",
                "cross pendant",
                "throne",
                "crown",
            )
        )
        if m["name"] == "Bench / Jointed planks":
            nbench += sum(n["mesh"] == i for n in gltf["nodes"])
    if key == "aula":
        assert nbench == 60 and 200 <= len(item["seat"]) == nbench * 4 + 1 <= 300
        for i, (x, y, z, a0) in enumerate(item["seat"][:-1]):
            assert np.sign(x) * a0 == -90 and abs(z - 0.44) < 1e-5
        assert item["seat"][-1][0] == 0 and item["seat"][-1][2] < 0.4
    if key == "scribe":
        assert {"Dittography", "Clean copy", "Wax", "Stylus"} <= {m["name"] for m in gltf["meshes"]}
        for im in gltf["images"]:
            b = gltf["bufferViews"][im["bufferView"]]
            start = 28 + struct.unpack_from("<I", raw, 12)[0] + b["byteOffset"]
            assert (
                raw[start : start + b["byteLength"]]
                == (ROOT / "textures" / (im["name"] + ".jpg")).read_bytes()
            )
    for sitting, rows in enumerate((item["stand"], item["seat"])):
        for row in rows:
            (seats if sitting else stands).append(placement(key, row, sitting, a))
        if sitting:
            for x, y in itertools.combinations(rows, 2):
                assert np.linalg.norm(V(x[:2]) - y[:2]) > 0.58
    for shot, (n, spec) in zip(a["views"], item["shots"].items(), strict=True):
        ray = V(shot["look"]) - shot["eye"]
        t, i = cast(shot["eye"], ray)
        target = np.linalg.norm(ray)
        hit = view.labels[i[0]][1] if i[0] >= 0 else "sky"
        assert t[0] > 0.24 and t[0] + 0.001 >= target, (key, n, hit, t, target)
        assert abs(np.degrees(2 * np.arctan(18 / shot["lens"])) - spec[3]) < 0.0001
        views.append([key, n, round(target, 5), round(t[0], 5), hit])
    glbs.append(
        [
            key,
            f.stat().st_size,
            len(item["stand"]),
            len(item["seat"]),
            len(item["shots"]),
            nbench,
            hashlib.sha256(raw).hexdigest(),
        ]
    )
    print(glbs[-1][:-1], flush=True)


def light():
    # Same camera at all three times. Project the low seat and both rear piers
    # to avoid scoring the bright windows or the foreground instead of the back.
    from itertools import combinations

    s = make("aula")
    imgs = []
    for tag in ("dawn", "day", "dusk"):
        _, eye, look, fov, h, _ = s["shots"][tag]
        path = ROOT / f"work/stills/aula-{tag}-{h}.jpg"
        img = np.asarray(Image.open(path)).astype(float)
        assert img.shape == (1080, 1920, 3)
        imgs.append(img)
        y = img @ V([0.2126, 0.7152, 0.0722])
        f = unit(V(look) - eye)
        r = unit(np.cross(f, Z))
        u = np.cross(r, f)
        size = 960 / np.tan(np.radians(fov / 2))
        for x, depth, z, w, title in [
            (0.0, 15.0, 0.285, 10, "seat"),
            (-2.46, 17.36, 2.338, 22, "left"),
            (2.46, 17.36, 2.338, 22, "right"),
        ]:
            v = V([x, depth, z]) - eye
            dx, dy = np.rint([960 + size * (v @ r) / (v @ f), 540 - size * (v @ u) / (v @ f)]).astype(int)
            patch = y[dy - w : dy + w, dx - w : dx + w]
            lo, hi = np.percentile(patch, [5, 95])
            assert patch.mean() > 16 and hi - lo > 14 and (patch < 5).mean() < 0.05, (tag, title, lo, hi)
            lightrows.append([tag, title, dx, dy, round(patch.mean(), 2), round(lo, 2), round(hi, 2)])
    for a, b in combinations(imgs, 2):
        assert abs(a - b).mean() > 5
    table("rear", "time test x y avg p05 p95", lightrows)


if __name__ == "__main__":
    assert not sys.flags.optimize
    assert abs(person()[2] - 1.70) < 1e-7
    assert len(list(ROOT.glob("*.part.json"))) == len(SETS)
    stands, seats, views, glbs, lightrows = [], [], [], [], []
    for key in SETS:
        inspect(json.loads((ROOT / f"nicaea-{key}.part.json").read_text()), key)
    assert len(ink.D) == 24 and set(ink.letters(325) + ink.letters(381)) <= set(ink.D)
    for word, year in [
        ("ΤΟΥΤΕΣΤΙΝΕΚΤΗΣΟΥΣΙΑΣ", 325),
        ("ΑΝΑΘΕΜΑΤΙΖΕΙ", 325),
        ("ΠΡΟΠΑΝΤΩΝΤΩΝΑΙΩΝΩΝ", 381),
        ("ΖΩΟΠΟΙΟΝ", 381),
    ]:
        assert word in ink.letters(year) and word not in ink.letters(706 - year)
    assert "ΚΑΙΤΟΥΥΙΟΥΕΚΠΟΡΕΥΟΜΕΝΟΝ" not in ink.letters(381)
    for label, rows in [("seats", seats), ("stands", stands)]:
        table(label, "set x_m y_m floor_m seat_z_m yaw_deg shoe_mm support_mm head_m", rows)
        print(label, len(rows), max(r[6] for r in rows))
    table("views", "set shot aim_m nearest_m first_mesh", views)
    table("models", "set bytes stand seat views benches sha256", glbs)
    light()
