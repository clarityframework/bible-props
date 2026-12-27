from render import *
from collections import Counter


def check_wings():
    b = json.loads((ROOT / "bones.json").read_text())
    with (ROOT / "feathers.csv").open() as f:
        quills = list(csv.DictReader(f))
    groups = []
    for x in b:
        label = (x["file"], x["node"], x["wing"], "-1" if x["side"] == "R" else "1")
        group = [
            u
            for u in quills
            if tuple(u[k] for k in ("file", "node", "pair", "side")) == label
        ]
        assert Counter(u["row"] for u in group) == dict(
            primary=10,
            secondary=13,
            tertial=7,
            alula=3,
            cover0=23,
            cover1=23,
            cover2=23,
        )
        assert len({(u["row"], u["index"]) for u in group}) == len(group)
        for row in group:
            root = np.array([row["root_" + k] for k in "xyz"], float)
            tip = np.array([row["tip_" + k] for k in "xyz"], float)
            assert (
                np.linalg.norm(tip - root) > 0.03 and float(row["half_width_m"]) > 0.0
            )
            k = row["row"]
            if k in ["primary", "secondary", "tertial"]:
                a, c = {
                    "primary": ("wrist", "digit"),
                    "secondary": ("elbow", "wrist"),
                    "tertial": ("shoulder", "elbow"),
                }[k]
                u = float(row["station"])
                origin = V(x[a]) * (1 - u) + V(x[c]) * u
                # Stations follow the skeleton. Stratification is along the local depth axis.
                assert np.linalg.norm((root - origin)[[0, 2]]) < 1.0e-5
                assert np.linalg.norm(root - origin) < 0.099
        groups.append([*label, len(group)])
    assert len(b) == 30 and len(quills) == 3060
    write("wings", "file node wing side blades", groups)
    print("wings", len(b), "feathers", len(quills))


def audit(k):
    raw = (ROOT / "models" / (k + ".glb")).read_bytes()
    L = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + L])

    def acc(i):
        d = doc["accessors"][i]
        b = doc["bufferViews"][d["bufferView"]]
        assert d["componentType"] == 5126
        return np.frombuffer(
            raw, "<f4", offset=L + 28 + b["byteOffset"], count=b["byteLength"] // 4
        ).reshape(d["count"], -1)

    assert len(doc.get("animations", [])) == int(
        k in ("visit", "court", "deep", "doors")
    )
    seq = {}
    times = lin(0, 6, N)
    for a in doc.get("animations", []):
        for c in a["channels"]:
            t = c["target"]
            s = a["samplers"][c["sampler"]]
            assert (
                s["interpolation"] == "LINEAR"
                and abs(acc(s["input"]).ravel() - times).max() < 1e-6
            )
            seq[t["node"], t["path"]] = acc(s["output"])
    dynamic = 0
    worst = step = accel = rot = 0
    for i, node in enumerate(doc["nodes"]):
        name = node["name"]
        if track(name, 0) is None:
            continue
        dynamic += 1
        tr, ang, size = zip(*(track(name, t) for t in times))
        angles = V(ang) / 2
        rotation = np.column_stack(
            (np.zeros(len(times)), sin(angles), np.zeros(len(times)), cos(angles))
        )
        expected = dict(
            translation=gl(tr),
            rotation=rotation,
            scale=np.broadcast_to(V(size)[:, None], (len(times), 3)),
        )

        def field(prop):
            return seq.get((i, prop), np.tile(node[prop], (len(times), 1))).astype(
                float
            )

        for key, truth in expected.items():
            val = field(key)
            assert val.shape == truth.shape and np.isfinite(val).all()
            worst = max(worst, abs(val - truth).max())
        p = field("translation")
        a = np.unwrap(np.arctan2(field("rotation")[:, 1], field("rotation")[:, 3])) * 2
        step = max(step, np.linalg.norm(np.diff(p, axis=0), axis=1).max())
        accel = max(accel, np.linalg.norm(np.diff(p, 2, axis=0), axis=1).max())
        rot = max(rot, abs(np.diff(a)).max())
        assert np.max(np.abs(np.diff(a, 2))) < 0.002
    assert worst < 2.0e-6 and step < 0.35 and accel < 0.03 and rot < 0.03
    return [
        k,
        dynamic,
        len(seq),
        round(float(worst), 10),
        round(float(step), 7),
        round(float(accel), 7),
        round(float(rot), 7),
    ]


if __name__ == "__main__":
    check_wings()
    table = [audit(key) for key in KEYS]
    for row in table:
        print(*row)
    write(
        "samples",
        "file moving_nodes channels max_component_error max_m_per_frame max_m_per_frame2 max_rad_per_frame",
        table,
    )
