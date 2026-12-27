"""Build the machine-readable index, then test the exported GLBs via that index."""

from shoot import *
from setting import keys, ja, dates, region, Model, Z
import parts, csv, ast

regions = ["シリア", "エジプト", "エチオピア", "アルメニア", "ペルシアから中国", "ヌビア"]
tags = [
    "三廊 アーチ Qalb Loze basilica Syria",
    "柱 修道士 Syria pillar ascetic",
    "煉瓦 修道院 Egypt red monastery",
    "白 修道院 Egypt white monastery",
    "船 ナイル Nile Egypt",
    "石柱 アクスム Aksum stele",
    "岩 十字 ラリベラ Lalibela rock church",
    "石の十字 ハチュカル Armenia khachkar",
    "湾 島 ペルシア 東方教会 Persian church Kharg",
    "絹の道 高昌 土壁 Gaochang oasis silk",
    "長安 景教 碑 Tang stele China",
    "壁画 スーダン Faras mural Nubia",
]
details = [
    "入口の大アーチ",
    "柱上の修道者",
    "二層の壁龕",
    "身廊の柱列",
    "帆と対岸",
    "石柱の窓形",
    "屋根に残した十字",
    "彫刻石",
    "内陣の十字",
    "土城の門",
    "縦書きの碑文抄",
    "指を唇へ寄せる壁画",
]
# Focus distances in front of the visible face, independent of collision checks.
focus = dict(
    arc=[38, None, 66],
    column=[37, None, 66, 6],
    red=[34, None, 84],
    white=[54, None, 130, 8.9],
    field=[42, None, 63, 3.52],
    cross=[12, None, 35, 9.94],
    cone=[19, None, 32],
    gulf=[27, None, 118],
    tablet=[11],
    river=[37, None, 54],
)


def get(folder, key):
    return json.loads((ROOT / folder / (key + ".json")).read_text())


def make_card(name):
    init(name)
    key, _, who = name.partition("-")
    j = keys.index(key)
    caption = ja[j] + dict(man="の男の服", woman="の女の服").get(who, "")
    desc = [caption + "の外観", caption + "の灯火", caption + "と周辺", details[j], "男女の装い"]
    words = [regions[region[j]], *tags[j].split()]
    if who:
        cams = [([0, -4, 1.1], [0, -0.223, 0.91], 41, 1)]
        words.extend(("服 " + who + " costume").split())
    else:
        cams = get("cameras", key)
    views = []
    for i, (eye, look, f, h) in enumerate(cams):
        distances = focus.get(key, [])
        if not who and i < len(distances) and distances[i]:
            look = (eye + unit(V(look) - eye) * distances[i]).round(7).tolist()
        views.append(
            dict(
                eye=eye,
                look=look,
                lens=f,
                hour=["day", "day", "dusk", "night"][h],
                says=caption if who else desc[i],
            )
        )
    o = dict(
        name=name,
        kind="person" if who else "place",
        ja=caption,
        words=words,
        module="parts.py",
        call=f"part('{name}')",
        world="medieval" if dates[j] >= 1000 else "7c",
        hours=list(dict.fromkeys(v["hour"] for v in views)),
        size_m=extents[name],
        views=views,
    )
    if not who:
        o.update(
            ground=key + "_ground(x,y) -> z",
            stand=get("positions", key),
            clear_m=0.3,
            light=dict(sun=unit(V(L[cams[0][3]][0])).round(8).tolist(), lamps=get("lamps", key)),
        )
    o["never"] = ["個人の同定や服の年代判定" if who else "測量・経緯度の決定、全時代への流用"]
    o["from"] = "Generated geometry and procedural textures, project tools, terms and references in 資料.md"
    (ROOT / (name + ".part.json")).write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n")


def cards():
    for k in keys:
        for suffix in ("", "-man", "-woman"):
            make_card(k + suffix)


def dimensions(key):
    # Component, exported node, width/depth/height, reference in m.
    plans = {
        "arc": ("Plan", (18, 32)),
        "red": ("Plan", (23, 44)),
        "white": ("Aisle limits", (23.1648, 52.4256)),
        "cross": ("Arm ceiling", (11, 11)),
        "cone": ("Arm ceiling", (5.969, 7.4676)),
        "gulf": ("Courtyard bounds", (96, 85)),
        "river": ("Plan", (24, 24.5)),
    }
    facts = []
    if key in plans:
        label, dims = plans[key]
        facts.extend((label, i, v) for i, v in enumerate(dims))
    facts.extend(
        dict(
            cross=[("Stepped plinth", 0, 14), ("Stepped plinth", 1, 14), ("Roof crosses", 5, 11)],
            column=[("Platform", 5, 18)],
            field=[("Crest", 5, 24)],
            oasis=[("Earth wall", 1, 12), ("Earth wall", 2, 11.5)],
            tablet=[
                ("Inscribed block", 0, 1.02),
                ("Inscribed block", 2, 1.97),
                ("Inscribed block", 5, 2.79),
                ("Cap", 0, 0.925),
            ],
            river=[("Tempera", 0, 0.685), ("Tempera", 2, 0.69)],
        ).get(key, [])
    )
    for label, i, want in facts:
        b = bounds[label]
        value = (b[1] - b[0])[i] if i < 3 else b[1, i - 3]
        yield [
            key,
            label,
            ["width", "depth", "height", "max_X", "max_Y", "max_Z"][i],
            want,
            round(value, 7),
            round(abs(value - want) * 1000, 4),
        ]


def rays(p, d):
    p, d = np.broadcast_arrays(p, d)
    a, b = [np.ascontiguousarray(x, "f") for x in (p, d)]
    out = np.empty(p.shape[:-1], "f")
    lib.distances(out.size, ptr(a), ptr(b), ptr(out))
    return out


def write(name, header, rows):
    with open(name + ".csv", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([header.split(), *rows])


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
    sizes = []
    metrics = []
    expected = {k + suffix for k in keys for suffix in ("", "-man", "-woman")}
    assert {a.name.split(".")[0] for a in ROOT.glob("*.part.json")} == expected
    for file in sorted(ROOT.glob("*.part.json")):
        o = json.loads(file.read_text())
        key = o["name"]
        assert file.name == key + ".part.json" and key in expected
        assert o["module"] == "parts.py" and o["call"] == f"part('{key}')"
        path = getattr(parts, "part")(ast.literal_eval(o["call"][5:-1]))
        assert path.is_file() and path.stat().st_size <= 30000000
        init(path.stem)
        assert np.allclose(extents[key], o["size_m"], atol=1e-5)
        sizes.append([key, path.stat().st_size, *extents[key]])
        assert not o.get("seat")
        if key in keys:
            metrics.extend(dimensions(key))
            assert o["stand"] == get("positions", key) and o["light"]["lamps"] == get("lamps", key)
            g = getattr(parts, o["ground"].split("(")[0])
            for x, y, yaw_deg in o["stand"]:
                z = g(x, y)
                contact = Figure(x, y, z, yaw_deg)
                a = lin(0, 2 * pi, 36)
                r = xyz(x + o["clear_m"] * cos(a), y + o["clear_m"] * sin(a), z)
                mm, free = gap_and_clear(np.vstack([r, contact, [x, y, z]]))
                checks.append([key, x, y, z, yaw_deg, float(mm), free])
            assert len(o["views"]) == len(get("cameras", key)) == 5
        else:
            assert len(o["views"]) == 1 and "stand" not in o
        for j, v in enumerate(o["views"]):
            p = V(v["eye"])
            d = V(v["look"]) - p
            if key in keys:
                eye, look, lens, h = get("cameras", key)[j]
                assert np.allclose(eye, p) and np.allclose(unit(d), unit(look - p)) and v["lens"] == lens
            t = np.linalg.norm(d)
            right = unit(np.cross(d, Z))
            up = np.cross(right, unit(d))
            probes = V(
                [unit(unit(d) + 0.081 * (i * right + k * up)) for i in [-1, 0, 1] for k in [-1, 0, 1]]
            )
            hits = rays(p, probes)
            photos.append([key, j, t, float(hits[4]), float(hits.min())])
    write("soles", "part x y z yaw max_abs_gap_mm min_clear_m", checks)
    write("views", "part camera target_m centre_m min9_m", photos)
    write("sizes", "part bytes width_m depth_m height_m", sizes)
    write("dimensions", "part mesh dimension design_m GLB_m delta_mm", metrics)
    assert (ROOT / "inscription.txt").read_text().splitlines() == [
        "大秦景教流行中國碑",
        "粵若常然真寂先先而无元窅然靈虗後後而妙有",
    ]
    print(len(expected), "parts", len(checks), "stands", len(photos), "views", len(metrics), "dimensions")
    assert len(checks) == sum(len(get("positions", k)) for k in keys)
    assert len(photos) == len(keys) * 7
    errors = [c for c in checks if c[-2] > 10 or c[-1] < 1.7]
    errors += [v for v in photos if v[-2] + 0.001 < v[2] or v[-1] < 0.57 * v[2] or v[-1] < 0.5]
    errors += [m for m in metrics if m[-1] > 0.1]
    assert not errors, errors


if __name__ == "__main__":
    if "--cards" in sys.argv:
        cards()
    check()
