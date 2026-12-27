"""Run with ordinary Python. Check the placement records and the actual calls."""

from collections import Counter
from math import dist, isclose
import json
from pathlib import Path

import reader

root = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text())


def tests():
    shots = reader.records()
    assert len(shots) == len(set(x["id"] for x in shots)) == 60
    assert len({x["scene"] for x in shots}) == 12
    keys = Counter()
    for scene in set(x["scene"] for x in shots):
        group = [x for x in shots if x["scene"] == scene]
        assert len(group) == 5 and sum(x["chosen"] for x in group) == 1
        assert len(set(x["camera"]["height_m"] for x in group)) == 5
        assert set(x["camera"]["lens_mm"] for x in group) == {24, 35, 50, 85}
        assert len(set(tuple(x["camera"]["eye"]) for x in group)) == 5
    for x in shots:
        c = x["camera"]
        a = x["light"]
        keys[c["height_m"], c["lens_mm"], a["direction"]] += 1
        assert (
            isclose(c["eye"][2], c["height_m"])
            and c["hold"]
            and x["motion"]
            and x["hold_s"] == 5
        )
        assert abs(dist(c["forward"], [0, 0, 0]) - 1) < 2e-6
        assert abs(dist(a["key_to_source"], [0, 0, 0]) - 1) < 2e-6
        assert isclose(a["ratio_key_fill"], a["key"] / a["fill"], abs_tol=0.000051)
        ids = set(m["id"] for m in x["objects"])
        assert len(ids) == len(x["objects"])
        assert x["hero"] and set(x["hero"]) <= ids
        assert x["shadow_casters"] and set(x["shadow_casters"]) <= ids
        assert {k["from_id"] for k in x["emitters"] + a["locals"]} <= ids
        assert set(m["layer"] for m in x["objects"]) == {"front", "middle", "back"}
        for m in x["objects"]:
            assert (
                min(m["size_m"]) > 0 and len(m["at_m"]) == 3 and m["role"] and m["word"]
            )
            if "pose" in m:
                if m["kind"] == "child":
                    assert m["stature_m"] == 1.19
                else:
                    assert m["stature_m"] > 1.3
        u, v = c["focus_uv"]
        X, Y, W, H = x["title_safe"]
        assert W * H == 0.25 and X >= 0 and Y >= 0 and X + W <= 1 and Y + H <= 1
        assert not (X <= u <= X + W and Y <= v <= Y + H)
    assert max(keys.values()) <= 3
    cards = list(root.glob("writing-*.part.json"))
    assert len(cards) == 12
    for p in cards:
        m = read(p)
        k = m["name"].split("-")[-1]
        assert m["call"] == f'load("{k}")' and p.name == m["name"] + ".part.json"
        row = reader.load(k)
        assert row["chosen"] and row["why"] and row["revision"]
        for x, y, yaw in m["stand"]:
            assert abs(reader.level(row, x, y) - row["check_stand"][2]) < 0.000001
    assert reader.level(reader.load("04a"), 0, 0) == -0.19
    try:
        reader.load("missing")
    except KeyError:
        pass
    else:
        raise AssertionError("unknown key")
    print(
        len(shots),
        "layouts",
        len(keys),
        "triples, max",
        max(keys.values()),
        len(cards),
        "cards",
    )


if __name__ == "__main__":
    tests()
