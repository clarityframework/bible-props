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
            if s["id"] == "08":
                flock = [o for o in objs.values() if o["model"] == "sheep"]
                assert (
                    len(flock) >= 15
                    and min(math.dist(o["at"], objs[v["subject"]]["at"]) for o in flock)
                    > 5
                )
            if s["id"] == "12":
                lamp = next(o for o in objs.values() if o["model"] == "lamp")
                a = math.radians(lamp["yaw_deg"])
                dx, dy, dz = [
                    v - u for u, v in zip(lamp["at"], objs[v["subject"]]["at"])
                ]
                assert dx * math.cos(a) + dy * math.sin(a) > 0.049 and 0.02 < dz < 0.04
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
