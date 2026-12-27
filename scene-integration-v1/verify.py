"""Geometry controls, one-row registration trial and validation of run reports."""

import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from parts import ROOT, Library, read_table, save_table
from shapes import core, shoe, tablet
from stage import Assembly, contacts, relation, settle


def rejects(fn, message):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError(message)


def check(root, output):
    library = Library(root)
    # Known distances. Test both a real cut and a missed surface outside the capture band.
    base = tablet(output / "tiles/oak")
    foot = shoe(-1).place([0, 0.08, 0.044, 27])
    gap = relation(base, foot, 0.019, 0.054)[0]
    assert abs(gap + 0.025) < 0.000002, gap
    rejects(lambda: settle(base, foot.place([1, 0, 0, 0]), 0.019), "no support")
    rejects(lambda: contacts(base, foot.place([0, 0, -0.032, 0])), "12 mm cut")
    rejects(lambda: contacts(base, foot.place([0, 0, -0.0251, 0])), "0.1 mm cut")
    q = settle(base, foot, 0.019)
    contacts(base, foot)
    assert q["error_mm"] < 0.01
    assert abs(core(0.806, False).bounds[1, 2] - 1.70) < 1e-6
    # Replace a source through a data row alone. Cache identity and movement are both checked.
    sample = next(r for r in read_table(ROOT / "scenes.csv") if r["id"] == "12")
    start = perf_counter()
    extra = {
        "key": "basket",
        "path": "household-v2/near/08.glb",
        "axis": "Y",
        "scale": 1,
        "yaw": 0,
        "origin_m": "0 0 0",
        "gain": 1,
        "omit": "",
        "label": "小かご",
    }
    records = [r for r in library.index.values() if r["key"] != "H08"]
    dest = output / "trial.csv"
    save_table(dest, records + [extra])
    trial = Library(root, dest)
    combined = Assembly(
        trial,
        dict(sample, items=sample["items"].replace("cup H05 ", "cup basket ")),
        output,
    )
    basket = trial.get("basket")
    assert trial.get("basket") is basket
    assert combined.parts["cup"].source_hash == basket.source_hash
    assert max(trial.reads.values()) == 1
    assert np.linalg.norm(combined.parts["cup"].bounds[0] - basket.bounds[0]) > 0.75
    elapsed = perf_counter() - start
    assert elapsed < 600
    print(
        "contact controls passed, complete extra-row trial including assembly",
        round(elapsed, 4),
        "s",
    )
    # A door can be moved without displacing the fixed part or corrupting the prototype.
    src = library.get("Estudy")
    name = "Leaf_Door"
    leaf = src.split(name)
    rest = src.split(name, False)
    assert len(rest.f) + len(leaf.f) == len(src.f)
    assert np.allclose(
        leaf.place([0.1, 0, 0, 0]).bounds - leaf.bounds, [0.1, 0, 0], atol=2.0e-6
    )
    assert name in src.nodes and name not in rest.nodes
    for key in library.index:
        p = library.get(key)
        assert p.f.shape[1] == 4 and p.f[:, :3].max() < len(p.v)
        assert len(p.nodes) > 0 and (np.ptp(p.pos, axis=0) > 0).all()
    assert max(library.reads.values()) == 1
    print(len(library.index), "assets loaded once")
    rows = read_table(output / "scenes.csv")
    pts = read_table(output / "contacts.csv")
    doors = read_table(output / "door.csv")
    sources = read_table(output / "inputs.csv")
    assert len(rows) == len({r["id"] for r in rows}) == 20
    assert len(pts) == sum(int(r["supports"]) for r in rows)
    assert len(doors) == 18 and all(int(r["cuts"]) == 0 for r in doors)
    for r in rows:
        assert (
            float(r["assemble_s"]) <= 20
            and int(r["cuts"]) == 0
            and int(r["people"]) >= 1
        )
        assert float(r["max_error_mm"]) < 0.01 and int(r["props"]) >= 2
        assert int(r["least_prop_px"]) > 0 and int(r["least_torso_px"]) > 0
    for row in sources:
        assert (
            int(row["reads"]) == 1
            and row["sha256"] == library.get(row["key"]).source_hash
        )
    print(
        "validated",
        len(rows),
        "rooms,",
        len(pts),
        "supports,",
        len(doors),
        "gate tests",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--output", type=Path, default=ROOT / "work")
    args = p.parse_args()
    check(args.root, args.output)
