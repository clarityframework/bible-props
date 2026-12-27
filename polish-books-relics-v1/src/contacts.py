"""Test contact on the assembled GLB, including cloth and thin sheets."""

from itertools import combinations
from pathlib import Path
import json, sys
import numpy as np
from readback import decode
from check import Surface


def group(nodes, keys):
    pv = []
    fv = []
    offset = 0
    for k in keys:
        for v, f in nodes[k].values():
            pv.append(v[:, :3])
            fv.append(f + offset)
            offset += len(v)
    return Surface(np.vstack(fv)).update(np.vstack(pv))


def audit(file):
    nodes = decode(file, library=True)[0]
    layout = json.loads(
        (file.parent.parent / "layouts" / file.with_suffix(".json").name).read_text()
    )
    groups = {o["group"]: group(nodes, o["nodes"]) for o in layout["parts"]}
    if file.stem == "book":
        for moving, rests in [
            ("Left", "Gatherings"),
            ("Right", "Gatherings"),
            ("Turning_leaf", "Right"),
        ]:
            page = group(nodes, ["Codex_" + moving])
            base = group(nodes, ["Codex_" + rests])
            v = page.v.astype(float)
            assert page.hits(base, 1)[0] == 0
            page.update(v - [0, 0, 0.00005])
            assert page.hits(base, 1)[0] > 0, (moving, "gap > 0.05 mm")
        other = group(
            nodes,
            [k for k in nodes if k.startswith("Codex_") and k != "Codex_Turning_leaf"],
        )
        assert group(nodes, ["Codex_Turning_leaf"]).hits(other, 1)[0] == 0
        print("Three page contacts within 0.05 mm")
    groups.pop("Wrist")
    groups["Body"] = group(nodes, [k for k in nodes if "_Body_" in k])
    groups["Clothing"] = group(nodes, [k for k in nodes if "_Robe_" in k])
    tests = hits = 0
    for a, b in combinations(groups, 2):
        x, y = groups[a], groups[b]
        num, ix = x.hits(y, 1500)
        tests += 1
        if num:
            q = x.v[x.faces[ix[:, 0]]].reshape(-1, 3)
            print(a, b, num, q.min(0).round(5), q.max(0).round(5))
            hits += num
    print(file.name, tests, "pairs", hits, "intersecting triangles")
    return hits


if __name__ == "__main__":
    assert not sum(audit(Path(file)) for file in sys.argv[1:])
