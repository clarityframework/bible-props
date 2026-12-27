import csv, hashlib, ast, importlib.util, struct
from rome import *
from forms import yaw, Z, Model, figure
from tituli import ATTIC, BRIDGE, APPROVAL, BAKER
from collections import Counter


def write(name, header, table):
    with open(ROOT / (name + ".csv"), "w", newline="") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(header.split())
        out.writerows(table)


def scale_person():
    person = Model(25)
    figure(person)
    point = np.vstack([v[:, :3] for _, _, v, _, _ in person.items()]).astype(float)
    point[:, 2] -= point[:, 2].min()
    point *= 1.7 / point[:, 2].max()
    return point


MANNEQUIN = scale_person()


def check(a):
    spec = importlib.util.spec_from_file_location("setfile", ROOT / a["module"])
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    expr = ast.parse(a["call"], mode="eval").body
    assert expr.func.id == "make"
    k, year = (ast.literal_eval(arg) for arg in expr.args)
    scene = getattr(module, expr.func.id)(k, year)
    assert a == module.card(k, year)
    assert not a.get("seat") and a["stand"]
    for x, y, ang in a["stand"]:
        z = module.ground(x, y)
        body = V([x, y, z])
        vertices = MANNEQUIN @ yaw(np.radians(ang + 180)) + body
        assert abs(vertices[:, 2].max() - z - 1.7) < 0.000001
        sole = vertices[vertices[:, 2] < z + 0.00001]
        # Both shoes end in a small ring, not a single pole. Check all contacts.
        lateral = (sole - body) @ yaw(-np.radians(ang + 180))
        assert (
            len(sole) == 18
            and np.count_nonzero(lateral[:, 1] < -0.09) == 9
            and np.count_nonzero(lateral[:, 1] > 0.09) == 9
        )
        feet = np.vstack([sole, body + V([[0, -0.098, 0], [0, 0.098, 0]]) @ yaw(np.radians(ang))])
        footprints = V(
            [
                [i, j + k, 0]
                for i in (-0.07, 0, 0.06, 0.134)
                for j in (-0.091, 0.091)
                for k in (-0.047, 0, 0.047)
            ]
        )
        feet = np.vstack([feet, body + footprints @ yaw(np.radians(ang))])
        gaps = np.abs(0.136 - cast(feet + 0.136 * Z, -Z)[0])
        theta = np.arange(24) * np.pi / 12
        ring = np.column_stack([np.cos(theta), np.sin(theta), np.zeros(len(theta))]) * 0.3
        points = body + np.vstack([ring, ring * 0.52, [0, 0, 0]])
        height = (cast(points + 0.045 * Z, Z)[0] + 0.045).min()
        assert max(gaps) <= 0.01 and height >= 1.7, (a["name"], x, y, gaps, height)
        stands.append(
            [
                a["name"],
                x,
                y,
                ang,
                round(z, 6),
                1.70,
                round(float(gaps.max() * 1000), 4),
                round(float(height), 4),
            ]
        )
    assert len(a["views"]) == len(scene["shots"]) > 0
    for viewinfo, (key, shot) in zip(a["views"], scene["shots"].items()):
        eye = V(viewinfo["eye"])
        ray = V(viewinfo["look"]) - eye
        t, i = cast(eye, ray)
        target = np.linalg.norm(ray)
        name = view.labels[i[0]][1] if i[0] >= 0 else "sky"
        assert t[0] > 0.63 and t[0] + 0.003 >= target, (a["name"], key, name, t, target)
        assert abs(36 / (2 * np.tan(np.radians(shot[3] / 2))) - viewinfo["lens"]) < 0.000001
        focus.append([a["name"], key, round(float(t[0]), 5), round(float(target), 5), name])
    raw = scene["files"][0].read_bytes()
    assert len(raw) <= 30_000_000
    n = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + n])
    names = {m["name"] for m in doc["meshes"]}
    assert np.isfinite(np.array(a["size_m"])).all()
    if k == "forum":
        assert ("Arch attic" in names) == (year == 312)
        assert ("Relief leg" in names) == (year == 312)
    if k == "arena":
        assert any(m.startswith("Flavian bay") for m in names) == (year == 312)
        assert any(m.startswith("Circus bay") for m in names) == (year == 64)
        assert "Passage end" in names
    if k == "road":
        assert ("City wall" in names) == (year == 312)
    lines = [q[0] for q in scene["inscriptions"]]
    expected = {
        "forum": [ATTIC] if year == 312 else [],
        "road": [BAKER],
        "river": [BRIDGE, BRIDGE, APPROVAL],
    }.get(k, [])
    assert lines == expected
    for text, p, w, h in scene["inscriptions"]:
        assert any("Incised letters" in x for x in names)
        assert h >= 0.30
        letters.append([a["name"], text, *p, w, h])
    dates = {q["tag"]: q for q in csv.DictReader(open(ROOT / "periods.csv"))}
    assert scene["structures"] and all(dates[x]["y" + str(year)] == "1" for x in scene["structures"])
    for tag in scene["structures"]:
        used.add((tag, year))
    assert all(
        np.isfinite(v).all() and len(f) and f.min() >= 0 and f.max() < len(v) for v, f in view.meshes
    )
    models.append(
        [
            k,
            year,
            len(raw),
            len(doc["nodes"]),
            sum(len(f) for v, f in view.meshes),
            *a["size_m"],
            " ".join(scene["structures"]),
            hashlib.sha256(raw).hexdigest(),
        ]
    )
    print(k, year, len(raw), flush=True)


if __name__ == "__main__":
    if "--make" in sys.argv:
        for k in SETS:
            for y in YEARS:
                a = card(k, y)
                (ROOT / (a["name"] + ".part.json")).write_text(
                    json.dumps(a, indent=2, ensure_ascii=False) + "\n"
                )
    stands, focus, models, letters = [], [], [], []
    used = set()
    for file in sorted(ROOT.glob("*.part.json")):
        check(json.loads(file.read_text()))
    assert {(r[0], r[1]) for r in models} == {(k, y) for k in SETS for y in YEARS}
    assert used == {
        (r["tag"], y)
        for r in csv.DictReader(open(ROOT / "periods.csv"))
        for y in YEARS
        if r["y" + str(y)] == "1"
    }
    write("stands", "name x y yaw_deg z height_m foot_mm overhead_m", stands)
    write("focus", "name view hit_m focus_m first_object", focus)
    write("models", "place year bytes nodes triangles width_m depth_m height_m structures sha256", models)
    write("inscriptions", "name latin x y z width_m cap_height_m", letters)
    print(len(models), len(stands), len(focus), max(r[-2] for r in stands))
