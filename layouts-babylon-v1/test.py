"""Portable contract checks for the data and accompanying proof files."""

import json
import math
import zipfile
from collections import Counter
from pathlib import Path

from read import load, read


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
            if s["id"] == "05":
                assert sum(o["role"] == "炉前の三人" for o in objs.values()) == 3
            if s["id"] == "07":
                assert abs(objs[v["subject"]]["yaw_deg"] - 93.118) < 0.01
            if s["id"] == "08":
                assert any(o["at"][2] == -6.15 and "pose" in o for o in objs.values())
            if s["id"] == "09":
                assert {o["model"] for o in objs.values()} >= {"seal", "seal2"}
            if s["id"] in ("03", "10", "11"):
                cap = next(o for o in objs.values() if o["model"] == "cap")
                assert (
                    abs(cap["at"][2] + 0.066 - objs[v["subject"]]["size_m"][2])
                    < 0.00001
                )
            vis = v["visibility"]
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
