"""Check scale, view, support, spatial separation and screen-space occupancy for every option."""

from read import *
import sys, csv, itertools

sys.path.insert(0, "src")
from collections import Counter
from math3d import *


def separation(objects, p, a, b):
    x, y = objects[a], objects[b]
    # Intervals on world Z include intentional support on the map.
    if y["support"] == a:
        return p[b][:, 2].min() - p[a][:, 2].max()
    # The excavation is an annulus with radial edges at equal angular intervals.
    if (x["asset"], y["asset"]) == ("jar", "soil"):
        return (
            np.linalg.norm(p[b][:, :2], axis=1).min() * cos(pi / 192)
            - np.linalg.norm(p[a][:, :2], axis=1).max()
        )
    if x["asset"] == y["asset"] == "coin":
        v = unit(V(y["base_m"][:2]) - x["base_m"][:2])
        return (p[b][:, :2] @ v).min() - (p[a][:, :2] @ v).max()
    return space(x, y)


def near(mask, radius):
    # Count pixels satisfying the predicate inside each square, including its centre.
    n = 2 * radius + 1
    summed = np.pad(mask, ((radius + 1, radius), (radius + 1, radius))).cumsum(0).cumsum(1)
    return (summed[n:, n:] + summed[:-n, :-n] > summed[:-n, n:] + summed[n:, :-n])


def test(g, d, folder):
    n = g["number"]
    o = d["objects"]
    cam = d["camera"]
    assert cam["eye"][2] == cam["eye_height_m"] and cam["lens_mm"] in [24, 35, 50, 85]
    assert np.allclose(frame(cam)[0], cam["direction"])
    assert d["five_seconds"] and d["caster"]["what"] and d["light"]["key_fill_ratio"] > 1
    p = [points(x) for x in o]
    gaps = []
    for i, t in enumerate(o):
        j = t["support"]
        assert (j is None and i == 0) or 0 <= j < i
        h = 0 if j is None else p[j][:, 2].max()
        gaps.append(abs(p[i][:, 2].min() - h))
        actual = np.ptp((p[i] - t["base_m"]) @ yaw(-t["yaw_deg"]), 0)
        assert np.allclose(actual, t["size_m"], atol=0.000001)
        if j is not None:
            u = (p[i] - o[j]["base_m"]) @ yaw(-o[j]["yaw_deg"])
            assert np.all(abs(u[:, :2]) <= V(o[j]["size_m"])[:2] / 2 + 1e-6), (i, "outside")
    assert max(gaps) < 1e-6
    pair = [(separation(o, p, a, b), a, b) for a, b in itertools.combinations(range(1, len(p)), 2)]
    assert min(pair)[0] >= -1e-6, min(pair)
    root = folder / (f"{n:02}" + d["variant"])
    tag = np.load(root.with_suffix(".npz"))["label"]
    assert tag.shape == (360, 640)
    hero = [i for i, t in enumerate(o) if t["role"] == "主役"]
    assert all((tag == i).sum() > 0 for i in hero)
    if n == 4:
        assert len(hero) == 30 and all(o[i]["asset"] == "coin" for i in hero)
    areas = [
        np.isin(tag, [i for i, t in enumerate(o) if t["plane"] == k and i]).mean() for k in ["手前", "中", "奥"]
    ]
    assert 0 < areas[0] <= 1 / 3 and min(areas) > 0, areas
    x, y, w, h = d["caption_xywh"]
    assert w * h >= 0.25 and 0 <= x <= 1 - w and 0 <= y <= 1 - h
    ix = np.s_[round(y * 360) : round((y + h) * 360), round(x * 640) : round((x + w) * 640)]
    assert not np.isin(tag[ix], hero).any()
    pix = np.asarray(Image.open(root.with_suffix(".jpg")).convert("L")).astype(float)
    dark, bright = np.quantile(pix, [0.05, 0.95])
    border = np.count_nonzero(np.isin(tag, hero) & near(pix <= dark, 5) & near(pix >= bright, 5))
    assert bright > dark and border > 0, (dark, bright, border)
    a = pix[ix]
    edge = np.maximum(abs(np.diff(a, axis=0))[:, :-1], abs(np.diff(a, axis=1))[:-1, :])
    busy = (edge >= 32).mean()
    assert busy < 0.05, busy
    return [
        n,
        d["variant"],
        *np.round(100 * V(areas), 4),
        round(100 * busy, 5),
        len(p),
        len(pair),
        round(float(max(gaps) * 1000), 6),
        round(float(min(pair)[0] * 1000), 5),
        round(cam["eye"][2], 5),
        cam["lens_mm"],
        d["light"]["type"],
        dark,
        bright,
        border,
    ]


if __name__ == "__main__":
    data = layouts()
    assert len(data["scenes"]) == 12 and data["up"] == "+Z" and data["floor"] == 0 and data["unit_m"] == 1
    results = []
    counts = Counter()
    bad = 0
    for g in data["scenes"]:
        assert len(g["options"]) == 5 and g["selected"] in "ABCDE" and g["reason"]
        for d in g["options"]:
            try:
                results.append(test(g, d, Path(sys.argv[1])))
                counts[(round(d["camera"]["eye"][2], 1), d["camera"]["lens_mm"], d["light"]["type"])] += 1
            except AssertionError as err:
                print(g["number"], d["variant"], err, flush=True)
                bad += 1
    assert bad == 0
    assert max(counts.values()) <= 3, counts.most_common(3)
    with open("checks.csv", "w") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            "scene variant near_pct middle_pct back_pct text_edge_pct objects pairs gap_mm sep_mm height_m lens_mm source dark_05 bright_95 hero_border_px".split()
        )
        out.writerows(results)
    a = V([r[2:11] for r in results])
    print(len(results), a.min(0), a.max(0), a.sum(0), counts.most_common(2))
