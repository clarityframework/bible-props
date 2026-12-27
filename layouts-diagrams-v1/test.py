"""Portable contract checks for the data and accompanying proof files."""

import json
import math
import zipfile
from collections import Counter
from pathlib import Path

from read import load, read


def check_diagram(v, objs):
    n = int(v["id"][:2])
    order = v["diagram"]["order"]
    assert v["diagram"]["idea"] and set(order) <= objs.keys()
    assert len(order) == len(set(order)) == [6, 2, 8, 2, 3, 1, 12, 2, 7, 2, 6, 3][n - 1]
    a = [objs[k] for k in order]
    kinds = [o["model"] for o in a]

    def all_of(m):
        return [o for o in objs.values() if o["model"] == m]

    if n == 1:
        assert kinds == ["stone"] * 6 and order[2] == v["subject"]
    if n == 2:
        assert all("pose" in o for o in a) and v["subject"] in v["ground"]
        assert sum(o["role"] == "日の道を残す壁" for o in objs.values()) == 2
    if n == 3:
        assert [o["cluster"] for o in a] == [1] * 3 + [2] * 5
        assert kinds == ["urn"] * 8 and all(o["size_m"] == a[0]["size_m"] for o in a)
    if n == 4:
        assert kinds == ["urn"] * 2 and all(
            math.isclose(2 * x, y) for x, y in zip(a[0]["size_m"], a[1]["size_m"])
        )
    if n == 5:
        links = [o["links"] for o in a]
        tokens = [o["id"] for o in all_of("token")]
        assert len(tokens) == 4 and links == [tokens[j : j + 2] for j in range(3)]
    if n == 6:
        assert kinds == ["map"]
    if n == 7:
        assert kinds == ["roll"] * 5 + ["volume"] * 6 + ["codex"]
    if n == 8:
        assert kinds == ["weight"] * 2 and objs[v["subject"]]["model"] == "scales"
    if n == 9:
        l = v["light"]
        assert kinds == ["lamp"] * 7 and [o["lamp"] for o in all_of("blaze")] == order
        assert len(l["wick_points"]) == 7 and l["origin"] == l["wick_points"][3]
    if n == 10:
        assert (
            all(o["role"] == "窓台" for o in a)
            and sum("pose" in o for o in objs.values()) == 2
        )
    if n == 11:
        stones = all_of("stone")
        assert len(stones) == 6 and stones[3]["id"] == v["subject"]
        for j, (tread, stone) in enumerate(zip(a, stones), 1):
            assert abs(tread["size_m"][2] - 0.198 * j) < 1e-6
            assert abs(tread["size_m"][2] - stone["at"][2]) < 1e-6
    if n == 12:
        assert kinds == ["piece0", "piece1", "piece2"]
    assert v["plane_depth_m"][0] < v["plane_depth_m"][1]


def test():
    root = Path(__file__).parent
    scene = load()
    assert (
        scene["units"] == "m"
        and scene["floor"] == 0
        and scene["up"] == "+Z"
        and len(scene["scenes"]) == 12
    )
    seen = Counter()
    keys = set()
    for s in scene["scenes"]:
        assert len(s["references"]) == 2 and s["reason"] and len(s["variants"]) == 5
        assert read(s["id"])["id"] == s["selection"]
        assert len({v["camera"]["eye_m"] for v in s["variants"]}) == 5
        assert len({v["camera"]["lens"] for v in s["variants"]}) >= 3
        for i, v in enumerate(s["variants"], 1):
            assert v["id"] == f"{s['id']}-{i}" and v["id"] not in keys
            keys.add(v["id"])
            c, l = v["camera"], v["light"]
            assert c["lens"] in (24, 35, 50, 85) and c["eye_m"] == c["eye"][2]
            d = math.dist(c["look"], c["eye"])
            assert (
                d > 0
                and math.dist(
                    c["forward"], [(a - b) / d for a, b in zip(c["look"], c["eye"])]
                )
                < 2e-5
            )
            seen[(c["eye_m"], c["lens"], tuple(l["to_source"]))] += 1
            assert abs(math.dist(l["to_source"], [0] * 3) - 1) < 1e-5
            assert (
                abs(math.sin(math.radians(l["elevation_deg"])) - l["to_source"][2])
                < 1e-5
            )
            assert (
                l["key"] > 0
                and l["fill"] > 0
                and v["motion_5s"]
                and v["camera_move"] == "locked"
            )
            objs = {o["id"]: o for o in v["objects"]}
            assert len(objs) == len(v["objects"]) and v["subject"] in objs
            assert (
                v["shadow_casters"]
                and set(v["shadow_casters"] + v["ground"]) <= objs.keys()
            )
            for o in objs.values():
                assert (
                    o["kind"] and o["role"] and o["plane"] in ("near", "middle", "far")
                )
                assert (
                    all(x > 0 for x in o["size_m"] + o["scale"]) and len(o["at"]) == 3
                )
                if "pose" in o:
                    assert 1.25 < o["standing_m"] < 2.15
            check_diagram(v, objs)
            vis = v["visibility"]
            assert vis["text_diagram"] == 0 and vis["text_people"] < 0.03
            assert (
                vis["subject_area"] > 0
                and min(vis["occupied"].values()) > 0
                and vis["occupied"]["near"] <= 1 / 3
            )
            r = v["text_rect"]
            assert r["width"] * r["height"] >= 0.25 and r["ink"] in ("light", "dark")
            for axis, dim in zip("xy", ("width", "height")):
                assert 0 <= r[axis] <= 1 - r[dim] + 1e-8
    assert len(keys) == 60 and max(seen.values()) <= 3
    assert read(1, "A") == read(1, 1)
    dest = root / "preview"
    path = dest / "layouts.zip"
    assert path.stat().st_size < 25_000_000
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None and json.loads(z.read("layouts.json")) == scene
        for f in ["sheet.jpg", "test.html"] + [
            s["id"] + ".jpg" for s in scene["scenes"]
        ]:
            assert z.read(f) == (dest / f).read_bytes()
    print(
        len(keys),
        "views,",
        len(seen),
        "camera/light tuples, max repeats",
        max(seen.values()),
    )


if __name__ == "__main__":
    test()
