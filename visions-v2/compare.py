"""Rebuild the original files from code and compare the emitted GLB primitives."""

import hashlib, struct, tempfile
from build import *
import motion
import itertools

CHANGED = {
    "visit": ("Epiphany",),
    "court": (
        "Flank",
        "Arch of light",
        "Bright ground",
        "Glory",
        "Tongues",
        "Torrent",
        "Sparks",
        "Light shafts",
        "Burning wheel",
        "Wheel fire",
        "Rivulets",
        "Cascade",
    ),
    "doors": ("Falling",),
    "deep": ("Wild",),
    "six": ("Roundel", "Seraph"),
    "four": ("Creature", "Rims"),
}


def objects(path):
    raw = path.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    d = json.loads(raw[20 : 20 + size])

    def buf(idx):
        spec = d["accessors"][idx]
        b = d["bufferViews"][spec["bufferView"]]
        start = 28 + size + b.get("byteOffset", 0)
        data = raw[start : start + b["byteLength"]]
        return spec["count"], data

    res = {}
    for node in d["nodes"]:
        m = d["meshes"][node["mesh"]]
        p = m["primitives"][0]
        mat = d["materials"][p["material"]]
        parts = {k: buf(v) for k, v in p["attributes"].items()}
        count, f = buf(p["indices"])
        digest = hashlib.sha256()
        digest.update(
            json.dumps(
                [mat, {k: v for k, v in node.items() if k != "mesh"}], sort_keys=True
            ).encode()
        )
        for k, v in sorted(parts.items()):
            digest.update(v[1])
        digest.update(f)
        pos = np.frombuffer(parts["POSITION"][1], "<f4").reshape(-1, 3).astype(float)
        shift = np.array(node["translation"])
        angle = np.arctan2(node["rotation"][1], node["rotation"][3]) * 2
        size3 = np.array(node["scale"])
        xyz = (pos * size3 + 0.0)[:, [0, 2, 1]] * [1, -1, 1] @ yaw(angle) + shift[
            [0, 2, 1]
        ] * [1, -1, 1]
        key = (node["name"], mat["name"])
        assert key not in res
        res[key] = (
            [len(pos), count // 3, *np.round(np.ptp(xyz, axis=0), 6)],
            digest.hexdigest(),
        )
    return res


def audit(key, filename):
    motion.RISE = 6.45
    try:
        s = Plate(key)
        CASES[key](s)
        s.finish()
        s.save(key, filename.parent)
    finally:
        motion.RISE = 5.656
    assert hashlib.sha256(filename.read_bytes()).hexdigest() == hashes[key + ".glb"], (
        key
    )
    old = objects(filename)
    new = objects(ROOT / "models" / (key + ".glb"))
    rows = []
    for k in sorted(set(old) | set(new)):
        approved = k[0].startswith(CHANGED[key])
        a = old.get(k, ([0, 0, "", "", ""], ""))
        b = new.get(k, ([0, 0, "", "", ""], ""))
        if not approved:
            assert a == b, (key, k)
        rows.append([key, *k, "edited" if approved else "unchanged", *a[0], *b[0]])
    return rows


if __name__ == "__main__":
    hashes = {
        row.split()[1]: row.split()[0]
        for row in Path("baseline.sha256").read_text().splitlines()
    }
    with tempfile.TemporaryDirectory() as tmp:
        table = list(
            itertools.chain.from_iterable(
                audit(k, Path(tmp) / (k + ".glb")) for k in CASES
            )
        )
    write(
        "comparison",
        "file node material status old_vertices old_triangles old_x_m old_y_m old_z_m new_vertices new_triangles new_x_m new_y_m new_z_m",
        table,
    )
    print(sum(r[3] == "unchanged" for r in table), "unchanged from", len(table), "rows")
