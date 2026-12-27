"""Check clearances against actual triangles. Cards store call data, never executable code."""

from pathlib import Path
import sys, ast, csv, json, struct
import numpy as np
from places import build, SPEC
from view import trace, pack, direction
from angles import CAM, camera
from mesh import V, X, Y, Z, rz, unit
from export import GLB
from render import schedule

TITLES = {
    "wild": "荒れ野の小道 谷 岩 乾燥 wilderness canyon",
    "via": "古代の石道 ローマ 里程標 道路 Roman road milestone",
    "passage": "岩山の峠 山道 崖 峠 mountain pass",
    "ferry": "川の渡し 川 船 いかだ 桟橋 river ferry",
    "snow": "雪の道 冬 吹きだまり 雪山 winter snow",
    "camp": "一家の天幕 野営 かまど 荷車 荷鞍 杖 水袋 camp tent cart",
    "assembly": "天幕の集落 野営 野宿 荷物 tents encampment",
    "post": "町の門 宿場 関所 列 旅人 gate inn toll queue",
    "spring": "水場 オアシス 井戸 祭壇 墓 oasis well altar grave",
}


def manifest(s, geo):
    key = s.key
    title, *words = TITLES[key].split()
    views = []
    for (name, phase), _ in schedule().items():
        if CAM[name][0] != key:
            continue
        eye, look, fov, fog = camera(name)
        h = dict(moon="night", evening="dusk").get(phase, "day")
        views.append(
            dict(
                eye=eye.tolist(),
                look=look.tolist(),
                lens=18.0 / np.tan(fov * np.pi / 360.0),
                hour=h,
                says=title + " " + name + " " + phase,
            )
        )
    return dict(
        name=key,
        kind="place",
        ja=title,
        words=[title] + words,
        module="places.py",
        call=f"build('{key}', seed=19)",
        world="bible",
        hours=["day", "dusk", "night"],
        size_m=np.ptp(geo[0][:, :3].astype(float), axis=0).tolist(),
        ground="ground(x,y) -> z",
        stand=s.stand,
        views=views,
        clear_m=0.45,
        light=dict(
            sun=direction("morning").tolist(), lamps=[p.tolist() for p in s.lights]
        ),
        never=["実在地点の測量・通行安全判定には使わない", "遠景を足場に使わない"],
        **{
            "from": "Generated geometry, terrain-v1 and plants-v2. Usage and rights in SOURCES.md."
        },
    )


def materialize(d):
    key = d["name"]
    assert d["module"] == "places.py" and key in SPEC
    q = ast.parse(d["call"], mode="eval").body
    assert (
        isinstance(q, ast.Call)
        and isinstance(q.func, ast.Name)
        and q.func.id == "build"
    )
    assert len(q.args) == 1 and ast.literal_eval(q.args[0]) == key
    assert len(q.keywords) == 1 and q.keywords[0].arg == "seed"
    return build(key, seed=ast.literal_eval(q.keywords[0].value))


def artifact(s):
    path = Path("assets") / (s.key + ".glb")
    data = path.read_bytes()
    magic, v, n, m, t = struct.unpack_from("<4s4I", data)
    assert magic == b"glTF" and v == 2 and n == len(data) and n <= 30000000
    d = json.loads(data[20 : 20 + m])
    exp = GLB(s)
    assert exp.doc == d and exp.data == data[28 + m :]
    if s.key == "assembly":
        assert (
            sum(n["name"].startswith("black-tent-") for n in d["nodes"])
            == len(s.tents)
            == 50
        )
    if s.key == "camp":
        assert len(s.tents) == 1
    if s.key == "via":
        assert " ".join(s.inscription) == "M P LIII"
    return n


def inspect(d, s, geo):
    key = d["name"]
    rays = []

    def add(a, b):
        rays.append((a, b))

    assert len(d["stand"]) == 10
    coords = []
    for x, y, yaw in d["stand"]:
        p = V([x, y, s.ground(x, y)])
        R = rz(np.deg2rad(yaw))
        for side in (-1, 1):
            heel = p + R[:, 0] * side * 0.089
            add(heel + 0.073 * Z, heel - 0.073 * Z)
            add(heel + 0.031 * Z, heel + 0.905 * Z)
            shoulder = p + R[:, 0] * side * 0.211
            add(shoulder + Z * 0.82, shoulder + Z * 1.466)
        add(p + 0.012 * Z, p + 1.70 * Z)
        coords.append(p)
    assert np.min(np.linalg.norm(np.diff(coords, axis=0), axis=1)) > 2
    nfig = len(rays)
    for view in d["views"]:
        a = V(view["eye"])
        b = V(view["look"])
        add(a, b + unit(b - a) * 5400)
    ncam = len(rays)
    # Along each of 13 parallel traces, inspect both ground and overhead space.
    ys = np.linspace(coords[0][1], coords[-1][1], 201)
    columns = np.linspace(-d["clear_m"], d["clear_m"], 13)
    routes = []
    for y in ys:
        row = []
        for lateral in columns:
            p = V([s.axis(y) + lateral, y, 0.0])
            row.append(p)
            add(p + Z * 0.102, p - Z * 0.102)
            add(p + Z * 0.011, p + Z * 1.70)
        routes.append(row)
    nvert = len(rays)
    for previous, following in zip(routes, routes[1:]):
        for a, b in zip(previous, following):
            for h in (0.06, 0.313, 0.92, 1.36, 1.676):
                add(a + Z * h, b + Z * h)
    for row in routes:
        for h in (0.06, 0.313, 0.92, 1.36, 1.676):
            add(row[0] + Z * h, row[-1] + Z * h)
    out = trace(geo, rays)
    poses = []
    views = []
    for i, entry in enumerate(d["stand"]):
        group = out[i * 7 : (i + 1) * 7]
        assert np.all(group[[0, 3], 1] >= 0)
        err = abs(group[[0, 3], 0] - 0.073)
        assert np.max(err) <= 0.01 and (group[[1, 2, 4, 5, 6], 1] < 0).all(), (
            key,
            "pose",
            i,
            group,
        )
        poses.append([key, i + 1, *entry, coords[i][2], *err])
    tags = []
    ends = [0]
    for part in s.expanded():
        tags.append(part.node)
        ends.append(ends[-1] + len(part.f))
    for view, (dist, index) in zip(d["views"], out[nfig:ncam]):
        tag = (
            tags[np.searchsorted(ends, int(index), side="right") - 1]
            if index >= 0
            else "sky"
        )
        target = np.linalg.norm(V(view["look"]) - V(view["eye"]))
        assert dist > min(target * 0.32, 0.68) and not (
            tag in ("wayhouse", "gate") and dist < target * 0.66
        ), (key, view["says"], tag, dist, target)
        views.append([key, view["says"], target, dist, tag])
    floor = out[ncam:nvert:2]
    ht = 0.102 - floor[:, 0]
    assert np.all(floor[:, 1] >= 0) and np.max(abs(ht)) <= 0.01, (
        key,
        "floor",
        min(ht),
        max(ht),
    )
    assert np.all(out[ncam + 1 : nvert : 2, 1] < 0) and np.all(out[nvert:, 1] < 0), (
        key,
        "clearance",
    )
    length = np.linalg.norm(np.diff(V(routes)[:, 6], axis=0), axis=1).sum()
    return (
        poses,
        views,
        [
            key,
            s.width,
            columns[-1] * 2,
            length,
            len(ys),
            len(columns),
            len(rays) - ncam,
            np.min(ht),
            np.max(ht),
            len(s.tents),
            len(s.lights),
        ],
    )


def table(name, header, rows):
    with Path(name + ".csv").open("w", newline="", encoding="utf-8") as f:
        t = csv.writer(f, lineterminator="\n")
        t.writerow(header.split())
        for row in rows:
            t.writerow(
                [
                    round(float(x), 7) if isinstance(x, (float, np.floating)) else x
                    for x in row
                ]
            )


def test(key, write=False):
    path = Path(key + ".part.json")
    if write:
        initial = build(key)
        path.write_text(
            json.dumps(manifest(initial, pack(initial)), ensure_ascii=False, indent=2)
            + "\n",
            encoding="utf-8",
        )
    d = json.loads(path.read_text(encoding="utf-8"))
    assert d["name"] == key
    s = materialize(d)
    n = artifact(s)
    geo = pack(s)
    assert manifest(s, geo) == d
    p, v, t = inspect(d, s, geo)
    t.extend([n, len(geo[1])])
    print(
        key,
        "size",
        n,
        "max heel error",
        max(max(i[-2:]) for i in p),
        "height",
        t[7:9],
        flush=True,
    )
    return p, v, t


if __name__ == "__main__":
    poses = []
    views = []
    trails = []
    for key in SPEC:
        p, v, t = test(key, "--write" in sys.argv)
        poses.extend(p)
        views.extend(v)
        trails.append(t)
    if "--write" in sys.argv:
        table(
            "feet", "scene index x y yaw_deg floor_z left_error_m right_error_m", poses
        )
        table("sights", "scene view focus_m hit_m node", views)
        table(
            "lanes",
            "scene design_width_m sampled_width_x_m length_m rows columns rays low_m high_m tents lights bytes triangles",
            trails,
        )
