"""Read the frozen JSON independently, exercise every card and compare GLBs."""

import csv, hashlib, json, ast
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image
from foot import test_contact
from model import draw, export
from src.geometry import unit
from measure import masks
from read import get
from touches import check, grips


def main():
    from design import layout
    from model import matrix

    with open("checks/physical.csv", encoding="utf8") as file:
        expected = {row["code"]: row for row in csv.DictReader(file)}
    book = json.loads(Path("layouts.json").read_text())
    variants = book["layouts"]
    keys = {row["code"] for row in variants}
    assert len(keys) == len(variants) == 60 and set(expected) == keys
    hit = Counter()
    z = []
    cards = set()
    for path in Path(".").glob("*.part.json"):
        card = json.loads(path.read_text(encoding="utf8"))
        call = ast.parse(card["call"], mode="eval").body
        assert call.func.id == "get" and card["module"] == "read.py"
        d = get(ast.literal_eval(call.args[0]))
        assert (
            card["views"][0]["eye"] == d["camera"]["eye_m"]
            and card["views"][0]["look"] == d["camera"]["look_m"]
        )
        assert (
            card["views"][0]["lens"] == d["camera"]["lens_mm"]
            and card["light"]["sun"] == d["light"]["toward_sun"]
        )
        assert d["selected"] and card["ja"] == d["name"]
        assert card["light"]["lamps"] == ([d["light"]["lamp_m"]] if "lamp_m" in d["light"] else [])
        cards.add(d["code"])
    assert len(cards) == 12
    for i in range(1, 13):
        shots = [d for d in variants if d["scene"] == f"{i:02}"]
        assert len(shots) == 5 and sum(d["selected"] for d in shots) == 1
        assert len({tuple(d["camera"]["eye_m"]) for d in shots}) == 5
        for d in shots:
            key = d["code"]
            c = d["camera"]
            l = d["light"]
            generated = layout(i, "ABCDE".index(key[-1]))
            assert all(d[k] == v for k, v in generated.items()), key
            assert d == get(key) and (key in cards) == d["selected"]
            assert abs(np.linalg.norm(l["toward_sun"]) - 1) < 1e-5
            assert np.linalg.norm(unit(np.subtract(c["look_m"], c["eye_m"])) - c["axis"]) < 1e-5
            assert c["lens_mm"] in [24, 35, 50, 85]
            hit[c["height_class"], c["lens_mm"], l["direction_sector_deg"]] += 1
            obs = d["objects"]
            assert len({q["id"] for q in obs}) == len(obs)
            assert d["casters"] == [q["id"] for q in obs if q["material"] not in (1, 7)]
            v = d["view_test"]
            assert 0 < v["foreground_pct"] < 100 / 3 and v["subject_pct"] > 0 and v["edge_delta_y95"] > 0
            layers = {q["layer"] for q in obs if q["id"] in v["visible"]}
            if v["sky_pct"] > 0:
                layers.add(d["backdrop"]["layer"])
            assert layers == {"手前", "中景", "奥"}, key
            z.extend(test_contact(d))
            assert max(map(abs, z)) < 0.01
            q = d["text_area"]
            x, y, w, h = q["xywh_px"]
            assert (
                x >= 0
                and y >= 0
                and x + w <= 640
                and y + h <= 360
                and w * h >= 640 * 360 // 4
                and q["overlaps_px"] == 0
            )
            # Recast every view to detect stale thumbnail measurements and walls.
            rgb, ids = draw(d, 640, 4)
            assert np.array_equal(ids, np.load("work/mini/" + key + ".npz")["ids"]), key
            y8 = np.asarray(Image.open("work/mini/" + key + ".jpg")) @ [0.2126, 0.7152, 0.0722]
            focus, people, fore = masks(d, ids, y8)
            assert (
                focus.any() and fore.mean() < 1 / 3 and not (focus | people)[y : y + h, x : x + w].any()
            )
            assert not list(check(d)), key
            grips(d)
            assert all(np.any(ids == n) for n, p in enumerate(obs) if p["is_subject"] and "pose" in p), (
                key
            )
            # Test central ray against all stone and wooden walls in local coordinates.
            axis = np.asarray(c["axis"])
            eye = np.asarray(c["eye_m"])
            reach = np.linalg.norm(np.subtract(c["look_m"], eye))
            for wall in obs:
                if wall["asset"] != "box":
                    continue
                rot = matrix(wall).T
                corner = (eye - wall["at_m"]) @ rot
                sizes = np.asarray(wall["dimensions"])
                corner[:2] += sizes[:2] / 2
                with np.errstate(divide="ignore", invalid="ignore"):
                    a = -corner / (axis @ rot)
                    b = (sizes - corner) / (axis @ rot)
                enter = np.minimum(a, b).max()
                leave = np.maximum(a, b).min()
                assert leave < 0 or enter > leave or enter >= min(1.2, 0.32 * reach), (
                    key,
                    wall["role"],
                    enter,
                )
            assert len(np.unique(ids)) >= 3, key
            f = Path("work/verify") / (key + ".glb")
            f.parent.mkdir(exist_ok=True, parents=True)
            export(d, f)
            report = expected[key]
            assert report["sha256"] == hashlib.sha256(f.read_bytes()).hexdigest(), key
            assert all(
                int(report[name]) == 0 for name in ("floating", "coplanar", "depth", "not_checked")
            )
    assert max(hit.values()) <= 3
    print(
        len(variants),
        "views,",
        len(cards),
        "cards,",
        len(z),
        "shoe patches, max gap mm",
        max(map(abs, z)) * 1000,
        "most repeated",
        max(hit.values()),
    )


if __name__ == "__main__":
    main()
