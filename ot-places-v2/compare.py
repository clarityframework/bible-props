"""Reconstruct the reference from code. Verify old GLBs and every retained piece."""

import csv, hashlib, sys, tempfile
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from build import build, GLB, SCENES
from shots import PAIRS
from audit import compare, check


def signature(p):
    h = hashlib.sha256()
    h.update(repr((p.node, p.mat, p.tint)).encode())
    for arr in [p.p, p.n, p.f, getattr(p, "uv", np.empty(0))]:
        h.update(arr.tobytes())
    return h.digest()


def stats(parts):
    if not parts:
        return [0, 0, "", "", ""]
    box = np.vstack([(p.p.min(0), p.p.max(0)) for p in parts])
    return [
        len(parts),
        sum(len(p.f) for p in parts),
        *(f"{x:.6f}" for x in np.ptp(box.astype(float), axis=0)),
    ]


def model(name, ref):
    before = build(name, revision=1)
    with tempfile.TemporaryDirectory() as td:
        filename = Path(td) / (name + ".glb")
        GLB(before).write(filename)
        check(
            hashlib.sha256(filename.read_bytes()).hexdigest() == ref,
            (name, "v1 digest"),
        )
    after = build(name)
    for key in PAIRS[name]:
        check(
            all(
                np.array_equal(a, b)
                for a, b in zip(before.shots[key], after.shots[key])
            ),
            key,
        )
    check(np.array_equal(before.lights, after.lights), "lighting")
    output = []
    retained = defaultdict(list)
    changed = defaultdict(list)
    for p in before.parts:
        (changed if hasattr(p, "job") or p.node == "canopy-1" else retained)[
            p.node
        ].append(p)
    matching = Counter(signature(p) for parts in retained.values() for p in parts)
    stable = defaultdict(list)
    added = defaultdict(list)
    for p in after.parts:
        if (
            p.node in retained
            and not hasattr(p, "cast")
            and matching[h := signature(p)]
        ):
            matching[h] -= 1
            stable[p.node].append(p)
        else:
            added[p.node].append(p)
    check(not any(matching.values()), (name, "outside scope"))
    for group, left, right in [
        ("unchanged", retained, stable),
        ("edited", changed, added),
    ]:
        for k in sorted(set(left) | set(right)):
            a, b = stats(left[k]), stats(right[k])
            if group == "unchanged":
                check(a == b, (name, group, k))
            output.append([name, k, group, *a, *b])
    # A changed scene must not create extra pieces outside this list.
    allowed = {
        "tent": {
            "ark-trim",
            "cloth-east-entry",
            "woven",
            "canopy-1",
            "screen-veil",
            "screen-front",
        },
        "temple": {"pavement", "twelve-oxen", "ark-trim"},
        "susa": {"central-36", "porches-36"},
        "babylon": {"gateway", "hall", "procession"},
    }
    diff = (set(changed) | set(added)) - allowed.get(
        name, {"hypostyle", "reading-life"}
    )
    check(not diff, (name, "unexpected", diff))
    print(name, "unchanged", sum(map(len, stable.values())), flush=True)
    return output


if __name__ == "__main__":
    reference = {
        r["scene"]: r["sha256"]
        for r in csv.DictReader(Path("baseline.csv").read_text().splitlines())
    }
    result = []
    for key in SCENES:
        result.extend(model(key, reference[key]))
    compare(
        "comparison.csv",
        "site section status old_pieces old_triangles old_width_m old_depth_m old_height_m new_pieces new_triangles new_width_m new_depth_m new_height_m",
        result,
        "--record" in sys.argv,
    )
