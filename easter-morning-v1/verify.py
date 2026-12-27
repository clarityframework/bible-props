"""Read back the exported assets. Ground and clearance use the actual triangle buffers."""

from shoot import *
from forms import Model
from tomb import pieces
import parts, csv, ast

Z = V([0.0, 0.0, 1.0])
STEP = 0.025
labels = {
    "garden": ("夜明け前の園", "園 道 露 灯 歩く garden dew women path"),
    "road": ("夕方近くの道", "道 道連れ エマオ 夕方 road travellers late"),
    "opening": ("入口と空の岩室", "墓 石 亜麻布 朝日 tomb opening light linen"),
    "unfolded": ("亜麻布と巻布", "亜麻布 巻布 linen cloth roll"),
    "meal": ("夕食の卓", "家 夕方 食卓 パン supper table bread"),
    "shore": ("湖の朝ごはん", "朝もや 舟 炭火 魚 パン lake fish boat coals"),
}
walk = {
    "garden": [[4.6, -1.56, 0], [16.6, -1.56, 0]],
    "road": [[4.6, -1.56, 0], [16.6, -1.56, 0]],
    "opening": [[3, -1.56, 0], [11, -1.56, 0]],
    "shore": [[-2.15, -6, 90], [-2.15, 6, 90]],
}


def stations(key):
    if key == "unfolded":
        return []
    if key == "meal":
        return [[-1.5, -0.61, 0], [-1.3, 0.86, -30], [0.86, -1.31, 118]]
    return [[float(x), float(y), walk[key][0][2]] for x, y in lanes(key)[:, 0]] + (
        [[-2.56, -0.941, 0], [-1.27, -0.816, 180]] if key == "opening" else []
    )


def lanes(key):
    a, b = walk[key]
    along = unit(V(b[:2]) - a[:2])
    across = V([-along[1], along[0]])
    distance = np.linalg.norm(V(b[:2]) - a[:2])
    return np.round(
        V(a[:2])
        + np.arange(5)[:, None, None] * 0.78 * across
        + lin(0, distance, round(distance / STEP))[None, :, None] * along,
        6,
    )


def rays(p, d):
    p, d = np.broadcast_arrays(p, d)
    a, b = [np.ascontiguousarray(x, "f") for x in (p, d)]
    out = np.empty(p.shape[:-1], "f")
    lib.distances(out.size, ptr(a), ptr(b), ptr(out))
    return out


def write(name, header, rows):
    with open(name + ".csv", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([header.split(), *rows])


def card(key):
    init(key)
    ja, words = labels[key]
    g = "opening_ground" if key == "opening" else "ground"
    views = []
    for j, (a, b, f, h, t) in enumerate(frames[key]):
        if (
            j
            not in {
                "garden": [0, 1],
                "road": [0],
                "opening": [0, 2, 3, 5],
                "meal": [0, 1],
                "shore": [0, 2, 4, 6, 8],
                "unfolded": [0],
            }[key]
        ):
            continue
        views.append(dict(eye=a, look=b, lens=f, hour=h, says=t))
    o = dict(
        name=key,
        kind="prop" if key == "unfolded" else "place",
        ja=ja,
        words=words.split(),
        module="parts.py",
        call=f"part('{key}')",
        world="bible",
        hours=list(dict.fromkeys(v["hour"] for v in views)),
        size_m=extents[key],
        views=views,
    )
    if stations(key):
        o.update(ground=g + "(x,y) -> z", stand=stations(key), clear_m=0.3)
    if key != "unfolded":
        o["light"] = dict(sun=lighting(views[0]["hour"])[0], lamps=sources(key))
    o.update(never=["地理・時刻の確定や個人の特定には使わない"])
    o["from"] = "Code geometry, see 資料.md" + (
        " + MIT numeric linen (data/LICENSE)" if key in ["opening", "unfolded"] else ""
    )
    return o


def Figure(x, y, z, yaw):
    # 1.700 m proxy, both sole patches and a full-height conservative clearance cylinder.
    m = Model()
    for sign in [-1, 1]:
        m.brick("Foot", [0.021, sign * 0.094, 0.041], [0.236, 0.102, 0.082])
        m.bar("Leg", [0, sign * 0.094, 0.057], [0, sign * 0.091, 0.91], 0.067, [0.4, 0.3, 0.2])
    m.ball("Head", [0, 0, 1.559], [0.109, 0.096, 0.141], n=16)
    m.bar("Body", [0, 0, 0.79], [0, 0, 1.424], 0.167, [0.4, 0.3, 0.2])
    m.bar("Arms", [0, -0.229, 1.331], [0, 0.229, 1.331], 0.065, [0.4, 0.3, 0.2])
    q = np.vstack([v[:, :3] for _, _, v, _, _ in m.items()]) @ globals()["yaw"](np.deg2rad(yaw)) + [x, y, z]
    assert abs(np.ptp(q[:, 2]) - 1.7) < 1e-5
    return q[q[:, 2] <= z + 0.00001]


def gap_and_clear(p):
    bottom = rays(p + 0.077 * Z, -Z)
    up = rays(p + 0.013 * Z, Z) + 0.013
    return abs(bottom - 0.077).max() * 1000, float(up.min())


def check():
    checks = []
    photos = []
    walks = []
    for file in sorted(ROOT.glob("*.part.json")):
        o = json.loads(file.read_text())
        key = o["name"]
        assert o["module"] == "parts.py" and o["call"] == f"part('{key}')"
        path = getattr(parts, "part")(ast.literal_eval(o["call"][5:-1]))
        assert path.is_file() and path.stat().st_size <= 30000000
        init(path.stem)
        assert np.allclose(extents[key], o["size_m"], atol=1e-5)
        if "stand" in o:
            g = getattr(parts, o["ground"].split("(")[0])
            assert not o.get("seat")
            for x, y, yaw_deg in o["stand"]:
                z = g(x, y)
                contact = Figure(x, y, z, yaw_deg)
                a = lin(0, 2 * pi, 36)
                r = xyz(x + 0.3 * cos(a), y + 0.3 * sin(a), z)
                mm, free = gap_and_clear(np.vstack([r, contact, [x, y, z]]))
                checks.append([key, x, y, z, yaw_deg, float(mm), free])
        for j, v in enumerate(o["views"]):
            p = V(v["eye"])
            d = V(v["look"]) - p
            t = np.linalg.norm(d)
            right = unit(np.cross(d, Z))
            up = np.cross(right, unit(d))
            probes = V(
                [unit(unit(d) + 0.081 * (i * right + k * up)) for i in [-1, 0, 1] for k in [-1, 0, 1]]
            )
            hits = rays(p, probes)
            photos.append([key, j, t, float(hits[4]), float(hits.min())])
        if key in walk:
            init(key, 1)
            a = lin(0, 2 * pi, 24)[:-1]
            offsets = np.vstack(
                [[0, 0, 0], xyz(0.30 * cos(a), 0.30 * sin(a), 0), xyz(0.152 * cos(a), 0.152 * sin(a), 0)]
            )
            for lane, points in enumerate(lanes(key)):
                p = V([[x, y, g(x, y)] for x, y in points])
                q = p[:, None, :] + offsets[None, :, :]
                mm, free = gap_and_clear(q)
                walks.append(
                    [
                        key,
                        lane + 1,
                        *p[0, :2],
                        *p[-1, :2],
                        len(points),
                        np.prod(q.shape[:2]),
                        np.ptp(p[:, 2]),
                        mm,
                        free,
                    ]
                )
    write("soles", "part x y z yaw max_abs_gap_mm min_clear_m", checks)
    write("views", "part camera target_m centre_m min9_m", photos)
    write("walk", "part lane x0 y0 x1 y1 stations probes height_range_m gap_mm clear_m", walks)
    print(len(checks), "stands", len(photos), "views", sum(r[7] for r in walks), "probes")
    assert len(checks) == 25 and len(photos) == 15 and len(walks) == 20
    for row in checks + walks:
        assert row[-2] <= 10 and row[-1] >= 1.70, row
    for row in photos:
        _, j, d, c, n = row
        assert c >= 0.79 * d and n >= 0.57 * d and n > 0.094, row


def cloth():
    init("opening")
    # Sunlit length and area on the front of the actual folded sheet.
    source = pieces()
    init("unfolded")
    meshes = [v for v in bank if v.ndim == 2 and v.shape[1] == 15]
    assert len(meshes) == 2
    for a, b in zip(meshes, source):
        assert np.max(abs(a[:, :3] - b.reshape(-1, 3))) < 0.000001
    init("opening")
    sheet, roll = [v[:, :3] for v in bank if v.ndim == 2 and v.shape[1] == 15 and len(v) in [24255, 4521]]
    sep = sheet[:, 0].min() - roll[:, 0].max()
    print("roll gap", sep)
    assert sep > 0.10 and min(sheet[:, 2].min(), roll[:, 2].min()) > 0.379
    x, y = np.meshgrid(lin(-2.401, -1.024, 160), lin(0.123, 1.062, 90))
    p = xyz(x, y, 0.908)
    p = p - rays(p, -Z)[..., None] * Z + 0.0021 * Z
    rows = []
    for i, t in enumerate(lin(0, 1, 20)):
        v = unit(V(lighting("beam", t)[0]))
        lit = rays(p, v) > 3.3
        rows.append(
            [
                round(19 * t, 4),
                lit.mean(),
                np.max(lit.sum(0)) * (y[1, 0] - y[0, 0]),
                np.max(lit.sum(1)) * (x[0, 1] - x[0, 0]),
            ]
        )
    write("beam", "second direct_fraction max_lit_depth_m max_lit_width_m", rows)
    print(rows[0], rows[-1])
    assert rows[-1][1] > rows[0][1] + 0.23 and rows[-1][2] > rows[0][2] + 0.26


if __name__ == "__main__":
    if "--cards" in sys.argv:
        for key in frames:
            (ROOT / (key + ".part.json")).write_text(
                json.dumps(card(key), ensure_ascii=False, indent=2) + "\n"
            )
    check()
    cloth()
