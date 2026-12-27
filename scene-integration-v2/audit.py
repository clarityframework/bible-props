"""Independent placements, geometric support, visibility and motion on every displayed frame."""

from test_parts import *

import csv


def compare(d, w):
    bad = []
    if d["unit_m"] != 1 or d["up"] != "+Z" or d["front"] != "-Y":
        bad.append("axes")
    if d["era"] != w["era"] or d["place"] != w["place"]:
        bad.append("period")
    if d["fps"] != 24 or d["seconds"] != 5:
        bad.append("duration")
    if len(d["actors"]) < 2:
        bad.append("pair")
    for x, y in zip(d["actors"], w["actors"]):
        if x["key"] != y["key"]:
            bad.append("period")
        if (
            abs((x["yaw_deg"] + x["axis_offset"] - y["yaw_deg"] - y["axis_offset"] + 180) % 360 - 180)
            > 0.001
        ):
            bad.append("facing")
        if abs(x["scale"] - y["scale"]) > 1e-5:
            bad.append("size")
        if np.linalg.norm(V(x["position_m"]) - y["position_m"]) > 0.01:
            bad.append("support")
    if (
        len(d["actors"]) > 1
        and np.linalg.norm(V(d["actors"][0]["position_m"]) - d["actors"][1]["position_m"]) < 0.68
    ):
        bad.append("overlap")
    return bad


def motion_errors(feet, hands):
    bad = []
    if np.max(np.linalg.norm(feet - feet[:1], axis=-1)) > 0.003:
        bad.append("slip")
    if np.max(np.linalg.norm(np.diff(hands, n=2, axis=0), axis=-1)) * 0.5 > 0.012:
        bad.append("jump")
    return bad


def faults():
    d = arrange(ROOT / "cards", 13)
    s = Stage(d)
    a = dict(s.cast[0].markers())
    count = 0
    for case in (
        "facing",
        "size",
        "support",
        "axes",
        "period",
        "overlap",
        "duration",
        "pair",
        "slip",
        "jump",
    ):
        w = copy.deepcopy(d)
        o = w["actors"][0]
        feet = a["left_toe"].copy()
        hand = a["right_hand"].copy()
        if case == "facing":
            o["yaw_deg"] += 180
        if case == "size":
            o["scale"] *= 100
        if case == "support":
            o["position_m"][2] += 0.05
        if case == "axes":
            w["up"] = "+Y"
        if case == "period":
            o["key"] = "nursing"
        if case == "overlap":
            o["position_m"] = w["actors"][1]["position_m"]
        if case == "duration":
            w["fps"] = 25
        if case == "pair":
            w["actors"].pop()
        if case == "slip":
            feet[:, 0] += np.linspace(0, 0.055, len(feet))
        if case == "jump":
            hand[58, 2] += 0.06
        actual = compare(w, d) + motion_errors(feet, hand)
        assert case in actual, (case, actual)
        count += 1
        print(case, ",".join(actual))
    return count


def measure(i, r):
    d = read(ROOT / f"scenes/{i:02}.json")
    plan = arrange(ROOT / "cards", i)
    assert not compare(d, plan)
    s = Stage(plan, r) if r == 3 else make(i, r)
    d = s.d
    traces = []
    gaps = []
    moves = []
    slip = []
    jump = []
    width = []
    for c in s.cast:
        a = dict(c.markers())
        gaps.append(abs(c.gaps[:, 1]).max())
        for k in ("left_foot", "right_foot", "left_toe", "right_toe"):
            slip.append(np.linalg.norm(np.diff(a[k], axis=0), axis=1).sum())
        for k, v in a.items():
            jump.append(np.linalg.norm(np.diff(v, n=2, axis=0), axis=1).max() / 2)
        # bound every vertex over time without selecting just the landmarks
        w = np.abs(c.track).max(0)
        second = np.abs(np.diff(c.track, n=2, axis=0)).max(0) * 0.5
        p = []
        b = []
        for delta, (_, m, _, v, f) in zip(c.deltas, c.parts):
            p.append(v[:, :3])
            amp = np.linalg.norm(delta, axis=2)
            b.append(w @ amp)
            jump.append((second @ amp).max())
        xyz = np.concatenate(p)
        rad = np.concatenate(b)
        traces.append((xyz, rad))
        moves.append(
            max(
                np.linalg.norm(a[k] - a[k].mean(0), axis=1).max()
                for k in ("head", "left_hand", "right_hand")
            )
        )
        width.append(len(xyz))
    v, radius = traces[0]
    other, r2 = traces[1]
    axis = unit(v.mean(0) - other.mean(0))
    gap = (v @ axis - radius).min() - (other @ axis + r2).max()
    assert (
        max(gaps) <= 0.01 and max(slip) <= 0.003 and min(moves) > 0.005 and max(jump) <= 0.012 and gap > 0
    ), (i, gaps, slip, moves, jump, gap)
    ray = Rays(s.place)
    wall = sight(ray, d["view"])
    return [
        i,
        d["era"],
        d["place"],
        *width,
        *(round(float(n) * 1000, 3) for n in [max(gaps), max(slip), max(jump), min(moves), gap]),
        round(wall, 3),
    ]


if __name__ == "__main__":
    if faults() != 10:
        raise RuntimeError("faults")
    r = int(sys.argv[1])
    out = Path(f"round{r}")
    with open(out / "contacts.csv", "w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            "scene era asset points_A points_B sole_max_mm slip_mm jump_bound_mm min_peak_mm separation_lower_mm view_ratio".split()
        )
        for i in range(1, 21):
            rec = measure(i, r)
            writer.writerow(rec)
            stream.flush()
            print(*rec, flush=True)
