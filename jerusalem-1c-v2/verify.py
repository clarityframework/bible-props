"""Test exported geometry, not just the authoring parameters."""

from city import *
from pathlib import Path
import importlib.util, ast, json, csv, struct, hashlib

ORIGINAL = {
    "precinct": "2ca0a58e32671650d0ec142e093e92e58b0fa7188a91cfe35aca158c951894d7",
    "courts": "8285308cca50d92aabd594eb05adbf11e3dea1852b26d8750d4157205882c33b",
}
LABELS = {
    "city": ("丘を囲む都", ["エルサレム", "上の町", "下の町", "谷", "城壁", "Jerusalem", "ridge", "city"]),
    "ascent": ("池から上る階段道", ["池", "石段", "市", "市場", "pilgrimage road", "market", "pool"]),
    "lane": ("下の町の坂", ["路地", "坂", "小さい家", "外階段", "alley", "stairs", "lower town"]),
    "court": ("上の町の中庭", ["中庭", "大きな家", "平らな屋根", "mansion", "upper town"]),
    "gate": ("北の門", ["門", "城門", "城壁", "north gate", "ramparts"]),
    "camp": (
        "祭りの天幕",
        ["幕営", "天幕", "つなぎ場", "煙", "festival", "tents", "tethering", "cook fire"],
    ),
}


def write(name, header, rows):
    with (ROOT / (name + ".csv")).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


def geometry():
    with (ROOT / "baseline.csv").open() as fp:
        sha = {r["glb"]: r["sha256"] for r in csv.DictReader(fp)}
    assert all(sha[key] == digest for key, digest in ORIGINAL.items())
    expected = json.loads((ROOT / "checksums.json").read_text())
    assert set(expected) == set(FILES)
    geo = []
    details = {}
    kept = {
        "Stone grade",
        "Earth grade",
        "SouthSteps",
        "Second",
        "Circuit",
        "Inner",
        "Terrace foot",
        "Plateau",
        "Overpass",
        "Podium cap",
        "Drain lid",
        "Barrel entry",
        "Lower terrace",
        "Roof stair",
        "Flame",
    }
    for key in FILES:
        raw = (ROOT / "models" / (key + ".glb")).read_bytes()
        assert len(raw) <= 30_000_000
        match = hashlib.sha256(raw).hexdigest()
        assert match == expected[key], key
        header = struct.unpack_from("<I", raw, 12)[0]
        d = json.loads(raw[20 : 20 + header])

        def positions(i, node):
            acc = d["accessors"][i]
            b = d["bufferViews"][acc["bufferView"]]
            v = (
                np.frombuffer(raw, "<f4", count=acc["count"] * 3, offset=28 + header + b["byteOffset"])
                .reshape(-1, 3)
                .astype(float)
            )
            u = lambda x: np.asarray(x)[..., [0, 2, 1]] * [1, -1, 1]
            theta = 2 * np.arctan2(node["rotation"][1], node["rotation"][3])
            return u(v) * V(node["scale"])[[0, 2, 1]] @ yaw(theta) + u(node["translation"])

        counts = []
        house = []
        codes = set()
        for node in d["nodes"]:
            m = d["meshes"][node["mesh"]]
            nm = m["name"]
            p = m["primitives"][0]
            counts.append(d["accessors"][p["indices"]]["count"] // 3)
            if nm in kept:
                details[key, nm] = positions(p["attributes"]["POSITION"], node)
            if key == "hills" and nm.startswith(("Atrium", "Terrace")) and nm[-1].isdigit():
                house.append(counts[-1])
                codes.add(nm)
        if key == "hills":
            assert len(house) > 2000 and len(codes) == 56
            assert max(house) < 900
        geo.append(
            [
                key,
                len(raw),
                len(d["meshes"]),
                len(counts),
                sum(counts),
                len(house),
                len(codes),
                max(house, default=0),
                match,
            ]
        )
    write("geometry", "glb bytes meshes nodes triangles houses variants max_house_triangles sha256", geo)
    return details


def dimensions(p):
    rows = []

    def log(label, a, b, tolerance):
        diff = abs(float(a - b))
        print(label, round(a, 6), round(diff, 6), flush=True)
        rows.append([label, round(float(a), 7), round(float(b), 7), round(diff, 7), tolerance])
        assert diff <= tolerance

    # Inverse-transform the measured top faces to width and road station.
    raw = np.vstack([p["ascent", j] for j in ["Stone grade", "Earth grade"]])
    station, u = address(*raw.T[:2])
    t = station.reshape(-1, 24)
    u = u.reshape(-1, 24)
    order = np.argsort(t.mean(1))
    ranges = t[order]
    w = np.ptp(u[order], axis=1)
    z = raw[:, 2].reshape(-1, 24).max(1)[order]
    assert len(z) == len(MARKS) - 1
    log("road_plan_m", np.ptp(t), 600.0, 0.0002)
    log("road_width_m", w.min(), 8.1, 0.0001)
    log("road_south_m", w[-1], 30.0, 0.0001)
    assert min(np.diff(MARKS)) > 0
    log("step_rise_max_error_m", np.max(abs(np.diff(z) + 0.186)), 0, 0.00002)
    sample = ranges.min(1)
    sample = sample[(sample > 115.9) & (sample < 131.1)]
    assert len(sample) == 4
    for i, (a, b) in enumerate(zip(np.diff(sample), (4.5, 5.1, 5.4))):
        log("pitch_" + str(i), a, b, 0.0001)
    log("east_lid_m", np.ptp(address(*p["ascent", "Drain lid"].T[:2])[1]), 0.53, 0.0001)
    log("podium_cap_m", np.ptp(p["ascent", "Podium cap"][:, 2]), 0.25, 0.0001)
    top = p["precinct", "SouthSteps"][:, 2].reshape(-1, 24).max(1)
    idx = np.rint((-15 - top) / 0.186).astype("i")
    levels = np.array([np.median(top[idx == i]) for i in range(30)])
    log("south_rise_m", np.mean(-np.diff(levels)), 0.186, 0.0004)
    log("south_variation_m", np.max(abs(-np.diff(levels) - 0.186)), 0, 0.006)
    plateau = p["precinct", "Plateau"]
    for i, c in enumerate(corners):
        log("corner_" + str(i), np.min(np.linalg.norm(plateau - c, axis=1)), 0, 0.00003)
    loc = p["hills", "Overpass"].mean(0)
    log("overpass_north_of_SW_m", loc[1] - corners[0][1], 12, 0.00005)
    for label, line in [("Circuit", WALL), ("Inner", FIRST), ("Second", SECOND)]:
        pts = p["hills", label].reshape(-1, 24, 3).mean(1)
        assert avoid(*pts.T[:2], 0.0002, line).all()
        errors = []
        for u, v in zip(line, line[1:]):
            off = pts[:, :2] - u
            e = v - u
            point = off - np.clip((off @ e) / (e @ e), 0, 1)[:, None] * e
            errors.append(np.linalg.norm(point, axis=1))
        log(label + "_max_axis_offset_m", np.min(errors, axis=0).max(), 0, 0.0002)
    log("gate_centre_x_m", p["gate", "Barrel entry"][:, 0].mean(), GATE[0], 0.0004)
    log("gate_centre_y_m", p["gate", "Barrel entry"][:, 1].mean(), GATE[1], 0.0004)
    write("measure", "metric seen model delta tolerance", rows)


def card(k):
    obj = make(k)
    title, words = LABELS[k]
    views = []
    for region, caption, eye, target, angle, mode in obj["views"].values():
        # The look direction and horizontal field angle match the render. Put focus
        # on the first visible surface for this line, rather than behind the city.
        d = unit(V(target) - eye)
        hit = rays(eye, d)[0]
        aim = V(eye) + d * min(hit, np.linalg.norm(V(target) - eye))
        views.append(
            dict(
                eye=eye,
                look=aim.round(6).tolist(),
                lens=round(float(18 / np.tan(pi * angle / 360)), 6),
                hour=("day", "day", "dusk", "night", "day")[mode],
                says=caption,
            )
        )
    lamps = json.loads((ROOT / "lamps" / (("hills" if k == "city" else k) + ".json")).read_text())
    return dict(
        name="jerusalem-" + k,
        kind="place",
        ja=title,
        words=words,
        module="city.py",
        call=f"make('{k}')",
        world="bible",
        hours=["day", "dusk", "night"],
        size_m=obj["size_m"],
        ground="ground(x,y) -> z",
        stand=obj["stand"],
        views=views,
        clear_m=0.3,
        light=dict(sun=unit(V(L[1][0])).tolist(), lamps=lamps),
        never=["測量地図", "年代を特定した全戸の考証", "第三城壁を含む時代"],
        **{
            "from": "Procedural geometry in jerusalem-1c-v2, derived from jerusalem-1c-v1, aligned with temple-1c-v1. No third-party asset. See 資料.md."
        },
    )


def save_cards():
    for k in KEYS:
        a = card(k)
        (ROOT / (a["name"] + ".part.json")).write_text(json.dumps(a, ensure_ascii=False, indent=2) + "\n")


def walks():
    rows = []
    for k, length in [("gate", 30), ("lane", 60), ("ascent", 95)]:
        dist, cross = np.meshgrid(lin(0, length, length * 20), lin(-0.30, 0.30, 12))
        dist = dist.ravel()
        cross = cross.ravel()
        if k == "ascent":
            t = dist + 85.013
            pts = ORIGIN - t[:, None] * NORTH + cross[:, None] * E + stepz(t)[:, None] * Z
        elif k == "lane":
            pts = LANE + xyz(cross, dist - 30, 0.104 * (dist - 30))
        else:
            pts = GATE + xyz(cross, dist - 15, 0)
        dz = 0.32 - rays(pts + Z * 0.32, -Z)
        clear = 0.059 + rays(pts + Z * 0.059, Z)
        print(k, min(dz), max(dz), min(clear), flush=True)
        assert abs(dz).max() < 0.05 and clear.min() >= 1.75, (k, pts[abs(dz).argmax()], pts[clear.argmin()])
        rows.append(
            [k, length, 0.60, len(pts), round(float(abs(dz).max()), 6), round(float(min(clear)), 5)]
        )
    write("walk", "part length_m width_m samples max_grade_delta_m min_clear_m", rows)


def check():
    samples = []
    lines = []
    seen = set()
    for path in sorted(ROOT.glob("*.part.json")):
        a = json.loads(path.read_text())
        assert a["module"] == "city.py" and a["kind"] == "place"
        spec = importlib.util.spec_from_file_location("asset", ROOT / a["module"])
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        call = ast.parse(a["call"], mode="eval").body
        assert call.func.id == "make"
        k = ast.literal_eval(call.args[0])
        obj = getattr(module, call.func.id)(k)
        seen.add(k)
        assert obj["stand"] == a["stand"] and a["size_m"] == obj["size_m"] and a == card(k)
        assert not a.get("seat")
        for x, y, theta in a["stand"]:
            z = getattr(module, "ground")(x, y)
            # Standing height, shoulder span, foot separation and headroom in metres.
            body = V([x, y, z])
            local = yaw(np.radians(theta))
            soles = body + V([[0, -0.098, 0], [0, 0.098, 0]]) @ local
            feet = np.abs(0.17 - rays(soles + 0.17 * Z, -Z))
            crown = body + Z * 1.70
            q = lin(0, 2 * pi, 24)
            probes = np.vstack([body, body + xyz(cos(q), sin(q), 0) * a["clear_m"]])
            lift = 0.059
            free = rays(probes + Z * lift, Z)
            assert max(feet) <= 0.01 and free.min() + lift >= 1.7, (k, x, y, z, feet, free.min())
            samples.append(
                [
                    k,
                    x,
                    y,
                    round(z, 6),
                    1.70,
                    round(float(max(feet) * 1000), 6),
                    round(float(free.min() + lift), 4),
                ]
            )
        for i, v in enumerate(a["views"]):
            eye = V(v["eye"])
            delta = V(v["look"]) - eye
            d = rays(eye, delta)[0]
            span = np.linalg.norm(delta)
            assert d >= span - 0.002 and d >= 0.7 and d < 4900, (k, i, d, span)
            lines.append([k, i, v["says"], round(float(d), 4), round(float(span), 4)])
    assert seen == set(KEYS)
    write("standing", "part x y z height_m max_foot_gap_mm clearance_m", samples)
    write("focus", "part view title first_hit_m focus_m", lines)
    print("cards", len(seen), "people", len(samples), "views", len(lines), flush=True)


if __name__ == "__main__":
    dims = geometry()
    dimensions(dims)
    a = make()
    print("cold load", a["seconds"], flush=True)
    assert a["seconds"] < 20
    if "--make" in sys.argv:
        save_cards()
    check()
    walks()
