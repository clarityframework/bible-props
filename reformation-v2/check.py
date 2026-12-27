"""Read the public files back. Reject discontinuous motion, upside-down type or bad framing."""

from pathlib import Path
import sys, struct, json, csv, collections
from scipy.spatial.transform import Rotation
import numpy as np

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "src"))


def require(cond, *msg):
    if not cond:
        raise ValueError(msg)


def open_scene(name):
    path = root / "scenes" / (name + ".glb")
    raw = path.read_bytes()
    require(len(raw) <= 30_000_000, name, "bytes", len(raw))
    L = struct.unpack_from("<I", raw, 12)[0]
    d = json.loads(raw[20 : 20 + L])

    def read(i):
        a = d["accessors"][i]
        b = d["bufferViews"][a["bufferView"]]
        q = np.frombuffer(
            memoryview(raw)[28 + L + b["byteOffset"] :][: b["byteLength"]],
            dtype={5126: "f", 5125: "I", 5123: "H", 5121: "B"}[a["componentType"]],
        )
        return q.reshape(a["count"], -1)

    for part in d["meshes"]:
        pr = part["primitives"][0]
        v = read(pr["attributes"]["POSITION"])
        f = read(pr["indices"])
        require(np.isfinite(v).all() and f.max() < len(v), name, part["name"])
    return d, read


def inspect():
    d, read = open_scene("press")
    clip = d["animations"][0]
    tracks = collections.defaultdict(dict)
    for q in clip["channels"]:
        k = q["target"]
        s = clip["samplers"][q["sampler"]]
        require(np.allclose(read(s["input"]).ravel(), np.arange(193) / 24), "keys")
        tracks[k["node"]][k["path"]] = read(s["output"]).reshape(193, -1)
    records = []
    samples = {}
    for j, v in tracks.items():
        node = d["nodes"][j]
        name = node["name"]
        pr = d["meshes"][node["mesh"]]["primitives"][0]
        pos = read(pr["attributes"]["POSITION"])
        shift = v["translation"]
        rots = Rotation.from_quat(v["rotation"]) if "rotation" in v else None
        delta = [read(q["POSITION"]) for q in pr.get("targets", [])]
        prev = step = None
        peak = back = 0
        for i in range(193):
            p = pos
            if delta:
                p = pos + sum(d * w for d, w in zip(delta, v["weights"][i]))
            if rots:
                p = rots[i].apply(p)
            p = p + shift[i]
            if name in ("platen", "tympan", "bed", "impression", "leaf", "frisket"):
                samples[name, i] = (
                    np.vstack([samples[name, i], p])
                    if (name, i) in samples
                    else p.copy()
                )
            if i:
                inc = p - prev
                if i > 1:

                    def dist(q):
                        return np.linalg.norm(q, axis=1)

                    err = 500 * dist(inc - step).max()
                    ret = 500 * (dist(inc) + dist(step) - dist(inc + step)).max()
                    records.append((name, j, i - 1, round(err, 5), round(ret, 5)))
                    peak = max(peak, err)
                    back = max(back, ret)
                step = inc
            prev = p
        print(name, round(peak, 3), round(back, 3))
    with open(root / "motion.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["part", "node", "frame", "midpoint_mm", "reversal_mm"])
        writer.writerows(records)
    require(not any(q[3] > 18 or q[4] > 6 for q in records), "single-frame excursion")
    for i in range(193):
        # Gap between underside and packing must close on contact only.
        p = samples["platen", i][:, 1].min()
        f = samples["tympan", i]
        if 48 <= i <= 144:
            require(
                p >= f[:, 1].max() - 0.00015,
                "platen cuts the frame",
                i,
                p,
                f[:, 1].max(),
            )
        if 94 <= i <= 98:
            require(abs(p - f[:, 1].max()) < 0.00016, "pressure", i)
    print("motion OK")

    # Closed frame before the bed moves. Full contact, release, withdrawal and peel.
    def z(name, i):
        return samples[name, i][:, 1]

    def bed(i):
        return samples["bed", i][:, 2].mean()

    require(bed(0) - bed(72) > 0.958 and abs(bed(0) - bed(144)) < 0.0001, "bed travel")
    require(z("tympan", 0).max() > 1.36 and z("tympan", 48).max() < 1.001, "close")
    require(z("tympan", 144).max() < 1.001 and z("tympan", 168).max() > 1.36, "open")
    require(abs(z("impression", 168) - z("leaf", 168)).max() < 0.001, "backing")
    require(
        np.linalg.norm(
            samples["impression", 192] - samples["impression", 168], axis=1
        ).max()
        > 0.14,
        "peel",
    )
    with open(root / "grips.csv") as file:
        groups = list(csv.DictReader(file))
    require(
        len(groups) == 8 * 193
        and all(np.isfinite(float(r[k])) for k in "xyz" for r in groups),
        "grips",
    )
    from street import ITEMS, ROOMS, EXT

    for s in ITEMS + ROOMS + EXT + ["desk", "pages", "parcel"]:
        open_scene(s)
    from typecase import EN, DE

    for name, lines in [("en", EN), ("de", DE)]:
        require((root / (name + ".txt")).read_text().splitlines() == lines, name)
    print("21 models, 8 grips, two transcriptions OK")


if __name__ == "__main__":
    inspect()
