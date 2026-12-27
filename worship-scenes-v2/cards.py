"""Part discovery, support probes and sight-line tests, all against exported geometry."""

from assembly import *
from audit import read, write
import importlib, ast

EN = {
    "洗礼": "baptism",
    "パンと杯": "bread and cup",
    "礼拝": "worship",
    "葬り": "burial",
    "結婚": "marriage",
    "朗読": "scripture reading",
}
subjects = {
    "Stream",
    "Baptismal water",
    "Font",
    "Cushion",
    "Open codex",
    "Bread",
    "Table top",
    "Cup",
    "White linen",
    "Shroud",
    "Binding",
    "Pall",
    "Pall cross",
    "Flowers",
    "Petals",
    "Scroll",
    "Lectern",
    "Ruling",
    "Wine",
    "Paten",
    "Wafer",
    "Ring cushion",
    "Ring",
    "Coffin",
}


def build_card(k):
    scene = make(k)
    meta = scene["case"]
    hour = "night" if scene["mode"] == 3 else "day"
    ads = []
    for j, (eye, target, fov) in enumerate(scene["cameras"]):
        direction = unit(V(target) - eye)
        name, hit_m = hit(eye, direction)
        ads.append(
            dict(
                eye=eye,
                look=(eye + direction * min(hit_m, np.linalg.norm(V(target) - eye))).round(6).tolist(),
                hour=hour,
                lens=round(float(18 / np.tan(np.radians(fov * 0.5))), 6),
                says=meta["name"] + ("の並び" if not j else "の近景"),
            )
        )
    illumination = dict(lamps=scene["lamps"])
    if hour == "day":
        illumination["sun"] = unit(V(view.L[1][0])).tolist()
    card = dict(
        name="assembly-" + k,
        kind="place",
        ja=meta["name"],
        words=[meta["kind"], meta["setting"], EN[meta["kind"]], k],
        module="assembly.py",
        call=f"make('{k}')",
        world=meta["world"],
        hours=[hour],
        size_m=scene["size_m"],
        ground="ground(x,y) -> z",
        stand=scene["stand"],
        views=ads,
        light=illumination,
        never=["全教派に共通する規定", "式次第の指導", "実在する人物の再現"],
        **{"from": "Original procedural geometry. Historical sources and usage in 資料.md and catalog.psv."},
    )
    if scene["seat"]:
        card["seat"] = scene["seat"]
    return card


def support(tris, x, y):
    a = tris[:, 0]
    b = tris[:, 1] - a
    c = tris[:, 2] - a
    u = x - a[:, 0]
    v = y - a[:, 1]
    d = b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0]
    nonzero = abs(d) > 1e-11
    d = np.where(nonzero, d, 1)
    i = (u * c[:, 1] - v * c[:, 0]) / d
    j = (v * b[:, 0] - u * b[:, 1]) / d
    mask = nonzero & (i >= -1e-6) & (j >= -1e-6) & (i + j <= 1.000001)
    assert mask.any(), (x, y)
    return float((a[:, 2] + i * b[:, 2] + j * c[:, 2])[mask].max())


@lru_cache(None)
def proxy(sit):
    def mesh(pose):
        return np.vstack([v[:, :3] for _, v, _ in figure("guest", "fold", pose, False, 1, "bible")]).astype(
            float
        )

    stand = mesh("stand")
    factor = 1.70 / stand[:, 2].max()
    assert abs((stand * factor)[:, 2].max() - 1.70) < 1e-6
    if not sit:
        return stand * factor
    return mesh("sit") * factor


def check():
    seen = set()
    probes = []
    shots = []
    actual = []
    for path in sorted(ROOT.glob("*.part.json")):
        info = json.loads(path.read_text())
        assert info["module"] == "assembly.py"
        mod = importlib.import_module(Path(info["module"]).stem)
        call = ast.parse(info["call"], mode="eval").body
        assert call.func.id == "make"
        k = ast.literal_eval(call.args[0])
        scene = getattr(mod, "make")(k)
        assert info == build_card(k) and k not in seen
        seen.add(k)
        floors = []
        chairs = []
        by_id = {}
        for name, v, f, regular, mat in read(k):
            if name.startswith("P") and name[1:].isdigit():
                by_id[name] = min(by_id.get(name, 100), float(v[:, 2].min()))
            if name in ["Floor", "Boards", "Dais", "Stair"]:
                floors.append(v[f])
            if name.startswith("S") and name[1:].isdigit() and regular:
                chairs.append(v[f])
        for row in scene["people"]:
            expect = row["base"][2] + (0.028 if row["pose"] == "recline" else 0.0)
            err = abs(by_id[row["id"]] - expect)
            assert err < 0.01, (k, row, err)
            actual.append([k, row["id"], row["pose"], round(err * 1000, 5)])
        g = np.vstack(floors).astype(float)
        for mode in ("stand", "seat"):
            for i, marker in enumerate(info.get(mode, [])):
                x, y, *height, deg = marker
                z = mod.ground(x, y)
                model = proxy(bool(height)).copy()
                seat_error = 0.0
                if height:
                    h = height[0] - z
                    seat_error = abs(support(np.vstack(chairs).astype(float), x, y) - height[0])
                    assert seat_error < 0.001
                    # Lower the flexed leg to the actual seat. Foot size and torso do not shrink.
                    dz = h - 0.44
                    model[:, 2] += dz * np.clip((model[:, 2] - 0.08) / 0.36, 0, 1)
                gaps = []
                for sign in [-1, 1]:
                    leg = model[model[:, 1] * sign > 0.043]
                    foot = leg[leg[:, 2].argmin()] @ yaw(np.radians(deg)) + [x, y, z]
                    above = foot[2] - support(g, *foot[:2])
                    assert abs(above) <= 0.01, (k, marker, foot, above)
                    gaps.append(round(above * 1000, 5))
                probes.append([k, mode, i, 1.70, *gaps, round(seat_error * 1000, 5)])
        for i, camera in enumerate(info["views"]):
            eye = V(camera["eye"])
            delta = V(camera["look"]) - eye
            name, distance = hit(eye, delta)
            assert name in subjects or (name.startswith("P") and name[1:].isdigit()), (k, i, name)
            assert distance > 0.70 and distance >= np.linalg.norm(delta) - 0.002, (k, i, distance)
            shots.append([k, i, name, round(distance, 6), round(float(np.linalg.norm(delta)), 6)])
    assert seen == set(CATALOG) and len(seen) == 24
    write("supports", "scene pose index height_m left_mm right_mm seat_error_mm", probes)
    write("cast_check", "scene id pose support_error_mm", actual)
    write("sight", "scene index subject first_hit_m target_m", shots)
    print(
        len(seen),
        "cards",
        len(probes),
        "proxies",
        len(shots),
        "views",
        max(abs(x) for row in probes for x in row[-3:]),
        "mm",
    )


if __name__ == "__main__":
    if "--make" in sys.argv:
        for k in CATALOG:
            a = build_card(k)
            (ROOT / (a["name"] + ".part.json")).write_text(json.dumps(a, indent=2, ensure_ascii=False) + "\n")
    check()
