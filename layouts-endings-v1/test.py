"""Screen-space and metric checks for all five options in each group."""

from test_parts import *
from scipy.ndimage import maximum_filter, minimum_filter
from collections import Counter
from itertools import combinations
import csv


def seat_check(a, b):
    # Entire triangles, including their edges, must be above the seat or in front of it.
    assert b["asset"] == "body_sit"
    q = (triangles(b) - a["base_m"]) @ yaw(-a["yaw_deg"])
    low = q[(q[:, :, 2] < a["size_m"][2] - 1.0e-6).any(1)]
    assert low[:, :, 1].min() > a["size_m"][1] / 2
    if a["role"] == "着席点":
        inside = np.max(abs(q[:, :, :2]), axis=2) < min(a["size_m"][:2]) * 0.5
        assert abs(q[inside][:, 2].min() - a["size_m"][2]) < 1.0e-6


def positions(d):
    o = d["objects"]
    count = 0
    foot = 0
    support = []
    floor = floor_mesh(d) if any("mark_m" in a for a in o) else None
    for j, a in enumerate(o):
        x = points(a)
        assert np.allclose(np.ptp((x - a["base_m"]) @ yaw(-a["yaw_deg"]), 0), a["size_m"], atol=0.00002)
        if not j:
            assert a["role"] == "支え" and abs(x[:, 2].max()) < 1.0e-6
            continue
        assert 0 <= a["support"] < j
        base = o[a["support"]]
        h = base["base_m"][2] + base["size_m"][2]
        support.append(abs(h - x[:, 2].min()))
        assert space(a, base) < 0
        assert np.max(abs(x[:, :2] - o[0]["base_m"][:2]) - V(o[0]["size_m"][:2]) / 2) < 0.00002
        if "mark_m" in a:
            foot = max(foot, measure_floor(floor, a))
            assert np.allclose(a["forward"], Y @ yaw(a["yaw_deg"]))
    assert max(support) < 1.0e-5
    for i, j in combinations(range(1, len(o)), 2):
        a, b = o[i], o[j]
        count += 1
        if (
            min(
                a["base_m"][2] + a["size_m"][2] - b["base_m"][2],
                b["base_m"][2] + b["size_m"][2] - a["base_m"][2],
            )
            <= 1e-7
        ):
            continue
        if space(a, b) >= -1.0e-6:
            continue
        assert (a["asset"] == "stool" or a["role"] == "着席点") and b["asset"] == "body_sit", (i, j)
        seat_check(a, b)
    return count, round(1000 * max(support), 6), round(1000 * foot, 6)


def report(n, take, folder):
    o = take["objects"]
    key = f"{n:02}" + take["variant"]
    shot = folder / key
    pic = np.asarray(Image.open(shot.with_suffix(".jpg")).convert("L")).astype(float)
    tag = np.load(shot.with_suffix(".npz"))["label"]
    assert tag.shape == pic.shape == (360, 640)
    c = take["camera"]
    l = take["light"]
    assert c["eye_height_m"] == c["eye"][2] > 0 and c["lens_mm"] in (24, 35, 50, 85)
    assert np.allclose(c["direction"], frame(c)[0])
    assert np.isclose(np.linalg.norm(l["to_light"]), 1) and np.isclose(
        l["key_fill_ratio"], max(l["rgb"]) / max(l["fill"])
    )
    assert take["five_seconds"] and take["caster"]["what"] and l["reference_height_m"] > 0
    ids = [i for i, t in enumerate(o) if t["role"] == "主役"] if n != 12 else [-1]
    assert ids and all((tag == i).any() for i in ids)
    hero = np.isin(tag, ids)
    levels = [
        np.isin(tag, [i for i, x in enumerate(o) if i and x["plane"] == s]).mean() for s in ("手前", "中", "奥")
    ]
    assert min(levels) > 0 and levels[0] <= 1 / 3
    x, y, w, h = take["caption_xywh"]
    assert min(x, y) >= 0 and x + w <= 1.00000001 and y + h <= 1.00000001 and w * h >= 0.25 - 1.0e-9
    box = np.s_[round(y * 360) : round((y + h) * 360), round(x * 640) : round((x + w) * 640)]
    assert hero[box].all() if n == 12 else not hero[box].any()
    detail = pic[box]
    edge = np.maximum(abs(np.diff(detail, axis=1))[:-1, :], abs(np.diff(detail, axis=0))[:, :-1])
    busy = (edge >= 32).mean()
    assert busy < 0.05
    delta = (maximum_filter(pic, 31) - minimum_filter(pic, 31))[hero].max()
    spread = np.diff(np.quantile(pic, [0.05, 0.95])).item()
    assert delta >= 0.7 * spread and spread > 0
    if n == 1:
        k = take["opening"]["move_index"]
        earlier = dict(o[k], base_m=take["opening"]["base_m"])
        assert all(
            space(earlier, a) > 0 for i, a in enumerate(o) if i != k and a["support"] == earlier["support"]
        )
    if n == 8:
        assert len(take["lit_order"]) == 3 and set(take["lit_order"]) == set(ids)
    return [
        key,
        c["eye"][2],
        c["lens_mm"],
        l["type"],
        *[round(100 * z, 5) for z in levels],
        round(100 * hero.mean(), 5),
        round(100 * w * h, 6),
        round(100 * busy, 5),
        int(delta),
        round(spread, 3),
        *positions(take),
    ]


if __name__ == "__main__":
    values = []
    d = layouts()
    assert len(d["scenes"]) == 12 and d["unit_m"] == 1 and d["up"] == "+Z" and d["floor"] == 0
    for n, g in enumerate(d["scenes"], 1):
        assert (
            g["number"] == n
            and g["reason"]
            and g["selected"] in "ABCDE"
            and [p["variant"] for p in g["options"]] == list("ABCDE")
        )
        for take in g["options"]:
            try:
                values.append(report(n, take, Path(sys.argv[1])))
            except Exception:
                print(n, take["variant"])
                raise
    a = Counter((round(t[1], 1), t[2], t[3]) for t in values)
    assert len(values) == 60 and max(a.values()) <= 3
    with open("checks.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "id eye_m lens_mm light near_pct mid_pct back_pct hero_pct text_pct detail_pct local_delta q95_q05 pairs contact_mm foot_mm".split()
        )
        w.writerows(values)
    print(len(values), max(a.values()))
    q = V([u[4:] for u in values])
    print(q.min(0), q.max(0), q.sum(0))
