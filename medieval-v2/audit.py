"""Inspect exported geometry, named joints, human clearance and reproducibility."""

import argparse, hashlib, tempfile, struct
from build import *


def same(s, glb):
    with tempfile.TemporaryDirectory(dir=path_in_project("tests")) as folder:
        other = Path(folder) / "test.glb"
        GLB(s).write(other)
        assert glb.read_bytes() == other.read_bytes(), glb


def run(k, root, full):
    s = make(k)
    geo = pack(s)
    count = check(s, geo)
    data = (root / (k + ".glb")).read_bytes()
    magic, ver, size, js, label = struct.unpack("<4s4I", data[:20])
    assert magic == b"glTF" and ver == 2 and size == len(data) <= 30000000 and label == 0x4E4F534A
    obj = json.loads(data[20 : 20 + js])
    assert all("TANGENT" not in p["attributes"] for m in obj["meshes"] for p in m["primitives"])
    names = [o["name"] for o in obj["nodes"]]
    assert sorted(names) == sorted(set(p.node for p in s.parts))
    for uid in obj["accessors"]:
        assert uid["count"] > 0
    # The indexed export omits zero-area poles and the collapsed edges of conical caps.
    a, b, c = geo[0][geo[1], :3].transpose(1, 0, 2)
    exported = int((np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-11).sum())
    assert 0 < exported <= count
    assert (
        sum(
            obj["accessors"][p["indices"]]["count"] for mesh in obj["meshes"] for p in mesh["primitives"]
        )
        == exported * 3
    )
    if full:
        same(s, root / (k + ".glb"))
    doors = [o for o in s.portals if o[1] == "door"]
    assert doors
    return [
        k,
        exported,
        size,
        len(names),
        len(s.springs),
        len(doors),
        min(o[6] for o in doors),
        min(o[7] for o in doors),
        sum(o[0] for o in s.stairs),
        hashlib.sha256(data).hexdigest(),
    ]


def sweep():
    for when in (1020, 1100, 1250):
        s = make("church", when=when, seed=127, lod=1, age=0.92, rich=0.77)
        check(s, pack(s))
    for kind in ["gothic", "market", "ward", "bridge", "scriptorium"]:
        s = make(kind, seed=211, lod=2)
        check(s, pack(s))
    for q in (
        dict(seed=-1),
        dict(when=1550),
        dict(age=1.4),
        dict(rich=-0.9),
        dict(where=""),
        dict(lod=9),
    ):
        try:
            make("church", **q)
        except ValueError:
            continue
        raise ValueError("Accepted invalid input " + str(q))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", default="glb")
    parser.add_argument("--full", action="store_true")
    a = parser.parse_args()
    root = path_in_project(a.folder)
    with (path_in_project("tests") / "results.csv").open("w", encoding="utf8", newline="") as stream:
        tab = csv.writer(stream, lineterminator="\n")
        tab.writerow(
            "kind triangles bytes nodes arch_feet doors min_width_m min_clear_m steps sha256".split()
        )
        for k in YEARS:
            row = run(k, root, a.full)
            tab.writerow(row)
            print(*row[:-1], flush=True)
    if a.full:
        sweep()
    print("OK")
